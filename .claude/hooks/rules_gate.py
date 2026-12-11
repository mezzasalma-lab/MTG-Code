#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hook de consulta OBRIGATÓRIA às regras permanentes (Regra 11, Regra 22 de
references/user-standing-rules.md).

Um subcomando por evento do Claude Code; o JSON do evento chega em stdin:

  prompt   UserPromptSubmit  injeta lembrete + índice das regras (extraído dos
                             arquivos NA HORA, nunca de cópia que envelhece).
  pre      PreToolUse        nega QUALQUER ferramenta até as regras terem sido
                             lidas INTEIRAS com a ferramenta Read na janela atual
                             (a própria leitura das regras e a edição de .claude/
                             nunca são negadas: é a escotilha contra trava).
  stop     Stop              bloqueia o fim do turno se as regras não foram lidas
                             inteiras na janela atual (pega o turno sem ferramenta).

"Janela atual" (modo per_turn, padrão): desde o último prompt REAL do usuário ou
a última compactação de contexto, o que vier depois. Compactar apaga as regras do
contexto, então a leitura anterior deixa de valer. Modo per_context: só a
compactação zera (mais barato; a Regra 11 pede por turno, por isso não é o padrão).

Leitura inteira = união das linhas devolvidas pelas chamadas Read (campo
toolUseResult.file.startLine/numLines do transcript) cobre 1..totalLines, sem
resultado de erro. Ler só um trecho NÃO conta.

O arquivo goldfish-sim-card-rules.md também é exigido quando o turno mexe em
simulador (Edit/Write de .py de simulador/teste/A-B, ou python rodando um deles).

Falha ABERTA: erro interno, transcript ilegível ou limite de negativas por turno
liberam a ferramenta (nunca travam a sessão) e deixam registro em .state/events.log.
Isso NÃO é "regra aplicada": o hook garante CONSULTA, não que eu aplique a regra.

Configuração: env MTG_RULES_HOOK_MODE ou arquivo rules-gate.mode (per_turn |
per_context | off). Variáveis de teste: MTG_RULES_HOOK_ROOT, MTG_RULES_HOOK_STATE.
"""
import json
import os
import re
import sys
import time
from pathlib import Path

HOOK_DIR = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("MTG_RULES_HOOK_ROOT") or HOOK_DIR.parents[1])
STATE_DIR = Path(os.environ.get("MTG_RULES_HOOK_STATE") or (HOOK_DIR / ".state"))

STANDING_REL = "references/user-standing-rules.md"
SIM_REL = "references/goldfish-sim-card-rules.md"
MAX_STOP_BLOCKS = 2      # bloqueios de Stop por turno antes de liberar
MAX_PRE_DENIALS = 12     # negativas de PreToolUse por turno antes de liberar

SIM_PATH_RE = re.compile(r"(goldfish|/testes/|/abgen|/orquestracao/|varredura-[^/]*/scripts/)", re.I)
SIM_CMD_RE = re.compile(r"python3?\s[^|;&\n]*(goldfish|abgen|rodar_testes|t_manual|det_check|audit_)", re.I)
NOT_A_PROMPT_PREFIXES = ("<task-notification>", "<command-name>", "<local-command", "[Request interrupted",
                         "Stop hook feedback", "<system-reminder>")


# ----------------------------------------------------------------------------- util
def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def norm(p):
    return str(p).replace("\\", "/")


def matches_rel(fp, rel):
    fp = norm(fp)
    return fp == rel or fp.endswith("/" + rel)


def log(event, session, decision, detail=""):
    try:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        f = STATE_DIR / "events.log"
        if f.exists() and f.stat().st_size > 1_000_000:
            f.rename(STATE_DIR / "events.log.old")
        with open(f, "a", encoding="utf-8") as fh:
            fh.write(f"{now()}\t{event}\t{session}\t{decision}\t{detail}\n")
    except OSError:
        pass


def get_mode():
    m = os.environ.get("MTG_RULES_HOOK_MODE")
    if not m:
        f = HOOK_DIR / "rules-gate.mode"
        if f.exists():
            m = f.read_text(encoding="utf-8").strip()
    m = (m or "per_turn").lower()
    return m if m in ("per_turn", "per_context", "off") else "per_turn"


def emit(obj):
    sys.stdout.write(json.dumps(obj))
    sys.stdout.flush()


def disk_lines(rel):
    try:
        return len((ROOT / rel).read_text(encoding="utf-8").splitlines())
    except OSError:
        return 0


# ----------------------------------------------------------------------------- transcript
_LINE_RE = re.compile(rb'"type"\s*:\s*"(?:user|assistant)"|compact_boundary')


def load(path):
    """[(índice_da_linha, objeto)] só das linhas que importam. Levanta erro se o
    arquivo existe mas nenhuma entrada foi reconhecida (hook vácuo = falha visível)."""
    out, total = [], 0
    with open(path, "rb") as fh:
        for i, line in enumerate(fh):
            total += 1
            if _LINE_RE.search(line):
                try:
                    out.append((i, json.loads(line)))
                except ValueError:
                    continue
    if total and not out:
        raise ValueError(f"transcript com {total} linhas e nenhuma entrada user/assistant reconhecida")
    return out


def user_text(e):
    c = (e.get("message") or {}).get("content")
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return "\n".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
    return ""


def is_real_prompt(e):
    if e.get("type") != "user" or e.get("isMeta") or e.get("isCompactSummary") or e.get("isSidechain"):
        return False
    if e.get("userType") not in (None, "external"):
        return False
    c = (e.get("message") or {}).get("content")
    if isinstance(c, list) and not any(isinstance(b, dict) and b.get("type") in ("text", "image") for b in c):
        return False  # só tool_result
    text = user_text(e).lstrip()
    if text.startswith(NOT_A_PROMPT_PREFIXES):
        return False
    if not text and not isinstance(c, list):
        return False
    return True


def find_window(entries, mode):
    last_prompt = last_compact = -1
    key = None
    for idx, e in entries:
        if e.get("isSidechain"):
            continue
        t = e.get("type")
        if t == "system" and e.get("subtype") == "compact_boundary":
            last_compact = idx
        elif t == "user":
            if e.get("isCompactSummary"):
                last_compact = max(last_compact, idx)
            elif is_real_prompt(e):
                last_prompt, key = idx, (e.get("promptId") or e.get("uuid") or str(idx))
    start = max(last_compact, last_prompt) if mode == "per_turn" else last_compact
    return start, f"{start}:{key}"


def collect(entries, start):
    uses, results = {}, {}
    for idx, e in entries:
        if idx <= start or e.get("isSidechain"):
            continue
        t = e.get("type")
        c = (e.get("message") or {}).get("content")
        if t == "assistant" and isinstance(c, list):
            for b in c:
                if isinstance(b, dict) and b.get("type") == "tool_use":
                    uses[b.get("id")] = (b.get("name"), b.get("input") or {}, idx)
        elif t == "user" and isinstance(c, list):
            for b in c:
                if isinstance(b, dict) and b.get("type") == "tool_result":
                    results[b.get("tool_use_id")] = (bool(b.get("is_error")), e.get("toolUseResult"))
    return uses, results


def coverage(rel, uses, results):
    """(lido_inteiro, linhas_lidas_contíguas_desde_1, total, trechos_lidos)"""
    ivs, total = [], None
    for uid, (name, inp, _i) in uses.items():
        if name != "Read" or not matches_rel(inp.get("file_path", ""), rel):
            continue
        r = results.get(uid)
        if r is None:
            continue  # chamada ainda sem resultado: não conta
        is_err, tur = r
        if is_err:
            continue
        f = tur.get("file") if isinstance(tur, dict) else None
        if isinstance(f, dict) and isinstance(f.get("startLine"), int) and isinstance(f.get("numLines"), int):
            s, n = f["startLine"], f["numLines"]
            if isinstance(f.get("totalLines"), int):
                total = max(total or 0, f["totalLines"])
        else:  # resultado sem metadados (stub "arquivo inalterado" etc.): usa o pedido
            try:
                s = max(int(inp.get("offset") or 1), 1)
                n = int(inp.get("limit") or 2000)
            except (TypeError, ValueError):
                continue
        if n > 0:
            ivs.append((s, s + n - 1))
    if total is None:
        total = disk_lines(rel)
    ivs.sort()
    upto = 0
    for a, b in ivs:
        if a > upto + 1:
            break
        upto = max(upto, b)
    spans = ", ".join(f"{a}-{b}" for a, b in ivs) or "nenhum"
    return (total > 0 and upto >= total), upto, total, spans


def is_sim_work(name, tin):
    if name in ("Edit", "Write", "NotebookEdit"):
        fp = norm(tin.get("file_path", ""))
        return fp.endswith(".py") and bool(SIM_PATH_RE.search(fp))
    if name == "Bash":
        return bool(SIM_CMD_RE.search(tin.get("command", "") or ""))
    return False


# ----------------------------------------------------------------------------- estado por turno
def state_file(session):
    return STATE_DIR / (re.sub(r"[^A-Za-z0-9_.-]", "_", session or "sem-sessao") + ".json")


def load_state(session, key):
    try:
        st = json.loads(state_file(session).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        st = {}
    if st.get("key") != key:
        st = {"key": key, "pre": 0, "stop": 0}
    return st


def save_state(session, st):
    try:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        state_file(session).write_text(json.dumps(st), encoding="utf-8")
    except OSError:
        pass


# ----------------------------------------------------------------------------- mensagens
def need_text(missing):
    parts = []
    for rel, upto, total, spans in missing:
        if spans == "nenhum":
            parts.append(f"{ROOT / rel} (não lido; {total} linhas)")
        else:
            parts.append(f"{ROOT / rel} (trechos lidos: {spans}; contíguo desde a linha 1 só até {upto} de {total})")
    return "; ".join(parts)


def how_to_read(missing):
    return ("Use a ferramenta Read nesse(s) arquivo(s), INTEIRO (se um Read só não couber, leia em partes com "
            "offset/limit até cobrir todas as linhas). Trecho, grep ou cat via Bash NÃO contam. Depois repita a "
            "ferramenta que você ia usar. Compactação de contexto zera a leitura.")


def rule_index():
    rows, claude_rows = [], []
    try:
        for ln in (ROOT / STANDING_REL).read_text(encoding="utf-8").splitlines():
            m = re.match(r"^## (\d+)\. (.+)$", ln)
            if m:
                t = m.group(2).strip()
                rows.append(f"  Regra {m.group(1)}: {t[:115]}{'…' if len(t) > 115 else ''}")
    except OSError:
        pass
    try:
        for ln in (ROOT / "CLAUDE.md").read_text(encoding="utf-8").splitlines():
            m = re.match(r"^## (Regra #\d+)\b[^:]*: (.+)$", ln)
            if m:
                t = m.group(2).strip()
                claude_rows.append(f"  {m.group(1)} (CLAUDE.md): {t[:115]}{'…' if len(t) > 115 else ''}")
    except OSError:
        pass
    return rows, claude_rows


# ----------------------------------------------------------------------------- handlers
def handle_prompt(inp):
    mode = get_mode()
    if mode == "off":
        return
    rows, crows = rule_index()
    n_standing, n_sim = disk_lines(STANDING_REL), disk_lines(SIM_REL)
    escopo = ("a cada prompt do usuário e depois de cada compactação de contexto" if mode == "per_turn"
              else "depois de cada compactação de contexto")
    ctx = [
        "[HOOK DE REGRAS — Regra 11 / Regra 22 — acionado por este prompt]",
        f"ANTES de qualquer ferramenta ou resposta, leia INTEIRO com a ferramenta Read ({escopo}):",
        f"  1. {ROOT / STANDING_REL} ({n_standing} linhas)",
        f"  2. {ROOT / SIM_REL} ({n_sim} linhas): exigido também se este turno mexer em simulador/goldfish/testes/A-B.",
        "Um hook PreToolUse NEGA qualquer outra ferramenta até a leitura completa, e um hook Stop BLOQUEIA o fim do "
        "turno sem ela. Trecho, grep e cat via Bash não contam. Se um Read só não couber, leia em partes (offset/limit).",
        "Ler não basta: depois de ler, aplique. Antes de responder, confira quais destas regras valem para ESTE pedido "
        "(oráculo/cache e rulings ao vivo, ler a documentação do deck, arquivar resultados, nunca escrever 'completo', "
        "perguntar dúvidas antes de compilar goldfish manual, etc.).",
        "Índice (extraído dos arquivos agora; o texto integral está nos arquivos, não aqui):",
    ] + rows + crows
    emit({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "\n".join(ctx)}})
    log("prompt", inp.get("session_id"), "injected", f"mode={mode} regras={len(rows)} claude={len(crows)}")


def evaluate(inp):
    """Devolve (mode, key, uses, results) ou None se o hook estiver desligado."""
    mode = get_mode()
    if mode == "off":
        return None
    tpath = inp.get("transcript_path")
    if not tpath:
        raise ValueError("evento sem transcript_path")
    ents = load(tpath)
    start, key = find_window(ents, mode)
    uses, results = collect(ents, start)
    return mode, key, uses, results


def handle_pre(inp):
    session = inp.get("session_id")
    if inp.get("agent_id"):  # subagente: fora do escopo (declarado no LEIAME)
        return
    name, tin = inp.get("tool_name", ""), inp.get("tool_input") or {}
    fp = norm(tin.get("file_path", ""))
    # Escotilhas: ler as regras e editar o próprio .claude/ nunca são negados.
    if name == "Read" and (matches_rel(fp, STANDING_REL) or matches_rel(fp, SIM_REL)):
        return
    if name in ("Read", "Edit", "Write", "NotebookEdit") and "/.claude/" in fp:
        return
    ev = evaluate(inp)
    if ev is None:
        return
    mode, key, uses, results = ev
    need = [STANDING_REL] + ([SIM_REL] if is_sim_work(name, tin) else [])
    missing = []
    for rel in need:
        ok, upto, total, spans = coverage(rel, uses, results)
        if not ok:
            missing.append((rel, upto, total, spans))
    if not missing:
        log("pre", session, "allow", f"tool={name} key={key}")
        return
    st = load_state(session, key)
    if st["pre"] >= MAX_PRE_DENIALS:
        log("pre", session, "CAP-fail-open", f"tool={name} key={key} negativas={st['pre']}")
        emit({"systemMessage": f"Hook de regras: {MAX_PRE_DENIALS} negativas neste turno sem a leitura completa; "
                               "liberando a ferramenta (fail-open). As regras continuam NÃO lidas."})
        return
    st["pre"] += 1
    save_state(session, st)
    reason = ("HOOK DE REGRAS (Regra 11): esta ferramenta foi NEGADA porque as regras permanentes não foram lidas "
              f"inteiras neste turno ({mode}). Faltam: {need_text(missing)}. {how_to_read(missing)}")
    log("pre", session, "DENY", f"tool={name} key={key} faltam={[m[0] for m in missing]}")
    emit({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                 "permissionDecisionReason": reason}})


def handle_stop(inp):
    session = inp.get("session_id")
    if inp.get("agent_id"):
        return
    ev = evaluate(inp)
    if ev is None:
        return
    mode, key, uses, results = ev
    need = [STANDING_REL]
    if any(is_sim_work(n, t) for (n, t, _i) in uses.values()):
        need.append(SIM_REL)
    missing = []
    for rel in need:
        ok, upto, total, spans = coverage(rel, uses, results)
        if not ok:
            missing.append((rel, upto, total, spans))
    if not missing:
        log("stop", session, "allow", f"key={key}")
        return
    st = load_state(session, key)
    if st["stop"] >= MAX_STOP_BLOCKS:
        log("stop", session, "CAP-fail-open", f"key={key} bloqueios={st['stop']}")
        emit({"systemMessage": f"Hook de regras: o turno terminou {MAX_STOP_BLOCKS} vezes sem a leitura completa das "
                               "regras; liberado (fail-open). As regras continuam NÃO lidas neste turno."})
        return
    st["stop"] += 1
    save_state(session, st)
    reason = ("HOOK DE REGRAS (Regra 11): você ia encerrar o turno sem ter lido INTEIRAS as regras permanentes "
              f"({mode}). Faltam: {need_text(missing)}. {how_to_read(missing)} "
              "Depois de ler, reavalie a resposta que ia dar à luz das regras (ela pode estar errada) e só então encerre.")
    log("stop", session, "BLOCK", f"key={key} faltam={[m[0] for m in missing]}")
    emit({"decision": "block", "reason": reason})


HANDLERS = {"prompt": handle_prompt, "pre": handle_pre, "stop": handle_stop}


def main():
    ev = sys.argv[1] if len(sys.argv) > 1 else ""
    session = None
    try:
        raw = sys.stdin.read()
        inp = json.loads(raw) if raw.strip() else {}
        session = inp.get("session_id")
        HANDLERS[ev](inp)
    except Exception as ex:  # fail-open, mas VISÍVEL: hook vácuo é pior que hook ausente
        log(ev, session, "ERROR-fail-open", repr(ex))
        if ev != "pre":
            emit({"systemMessage": f"Hook de regras ({ev}) falhou e liberou (fail-open): {ex!r}"})
    sys.exit(0)


if __name__ == "__main__":
    main()
