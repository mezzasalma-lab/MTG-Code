#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bateria de testes do hook rules_gate.py.

Roda o hook como o Claude Code roda (subprocesso, JSON em stdin) contra
transcripts sintéticos no formato REAL do transcript (campos conferidos no
transcript desta sessão: userType/promptId/isMeta/isCompactSummary,
system.compact_boundary, assistant.tool_use, user.tool_result + toolUseResult.file
{startLine,numLines,totalLines}). Cada caso positivo tem um controle negativo.

Uso: python3 -I .claude/hooks/test_rules_gate.py [caminho-de-um-transcript-real]
Saída: uma linha por teste (OK/FALHA) e o total; código de saída 1 se algo falhar.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HOOK = Path(__file__).resolve().parent / "rules_gate.py"
REAL_ROOT = Path(__file__).resolve().parents[2]
STAND, SIM = "references/user-standing-rules.md", "references/goldfish-sim-card-rules.md"
SID = "sessao-de-teste"

results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond), detail))
    print(("OK    " if cond else "FALHA ") + name + ("" if cond else f"  -> {detail}"))


# ----------------------------------------------------------------------------- construtor de transcript
class T:
    def __init__(self):
        self.rows, self.n = [], 0

    def _add(self, obj):
        self.n += 1
        obj.setdefault("uuid", f"u{self.n}")
        obj.setdefault("isSidechain", False)
        self.rows.append(obj)
        return len(self.rows) - 1

    def noise(self):  # linha que o hook deve ignorar (attachment)
        self._add({"type": "attachment", "attachment": {"type": "date"}})

    def prompt(self, text="oi", pid=None):
        return self._add({"type": "user", "userType": "external", "promptId": pid or f"p{self.n}",
                          "message": {"role": "user", "content": text}})

    def meta(self, text):  # feedback de Stop hook / skill: NÃO é prompt
        return self._add({"type": "user", "isMeta": True, "message": {"role": "user", "content": text}})

    def raw_user(self, text):  # task-notification, interrupção: sem userType
        return self._add({"type": "user", "message": {"role": "user", "content": text}})

    def interrupted(self):
        return self._add({"type": "user", "userType": "external", "promptId": "x",
                          "message": {"role": "user", "content": "[Request interrupted by user]"}})

    def compact(self):
        self._add({"type": "system", "subtype": "compact_boundary", "content": "Conversation compacted"})
        self._add({"type": "user", "isCompactSummary": True, "userType": "external", "promptId": "c",
                   "message": {"role": "user", "content": "This session is being continued ..."}})

    def tool(self, name, inp, result=True, error=False, tur=None):
        tid = f"t{self.n}"
        self._add({"type": "assistant", "message": {"role": "assistant", "content": [
            {"type": "tool_use", "id": tid, "name": name, "input": inp}]}})
        if result:
            self._add({"type": "user", "toolUseResult": tur,
                       "message": {"role": "user", "content": [
                           {"type": "tool_result", "tool_use_id": tid, "content": "x", **({"is_error": True} if error else {})}]}})
        return tid

    def read(self, rel, start=1, n=100, total=100, error=False, result=True, root="/home/user/MTG-Code", **kw):
        inp = {"file_path": f"{root}/{rel}", **kw}
        tur = {"type": "text", "file": {"filePath": inp["file_path"], "content": "...", "numLines": n,
                                         "startLine": start, "totalLines": total}}
        return self.tool("Read", inp, result=result, error=error, tur=tur)

    def write(self, path):
        with open(path, "w", encoding="utf-8") as fh:
            for r in self.rows:
                fh.write(json.dumps(r, separators=(",", ":")) + "\n")


# ----------------------------------------------------------------------------- ambiente de teste
TMP = Path(tempfile.mkdtemp(prefix="rules-gate-test-"))
ROOT = TMP / "repo"
(ROOT / "references").mkdir(parents=True)
(ROOT / STAND).write_text("\n".join(["# t"] + [f"## {i}. Titulo da regra {i}" for i in range(1, 6)] + ["x"] * 94), encoding="utf-8")
(ROOT / SIM).write_text("\n".join(["# s"] + ["y"] * 59), encoding="utf-8")
(ROOT / "CLAUDE.md").write_text("## Regra #1 (obrigatória, sem exceção): TODA habilidade\n## Regra #2 (obrigatória): nunca marcar\n", encoding="utf-8")
STATE = TMP / "state"


def run(ev, payload, tr=None, env_extra=None, fresh_state=True):
    if fresh_state and STATE.exists():
        shutil.rmtree(STATE)
    env = dict(os.environ, MTG_RULES_HOOK_ROOT=str(ROOT), MTG_RULES_HOOK_STATE=str(STATE), PYTHONIOENCODING="utf-8")
    env.pop("MTG_RULES_HOOK_MODE", None)
    env.update(env_extra or {})
    p = dict(payload)
    p.setdefault("session_id", SID)
    if tr is not None:
        path = TMP / "tr.jsonl"
        tr.write(path)
        p["transcript_path"] = str(path)
    r = subprocess.run([sys.executable, "-I", str(HOOK), ev], input=json.dumps(p), capture_output=True, text=True, env=env)
    out = json.loads(r.stdout) if r.stdout.strip() else None
    return r.returncode, out, r.stderr


def denied(out):
    return bool(out) and out.get("hookSpecificOutput", {}).get("permissionDecision") == "deny"


def blocked(out):
    return bool(out) and out.get("decision") == "block"


def pre(tr, tool="Bash", tin=None, **kw):
    rc, out, err = run("pre", {"tool_name": tool, "tool_input": tin if tin is not None else {"command": "ls"}}, tr, **kw)
    assert rc == 0, (rc, err)
    return out


def stop(tr, **kw):
    rc, out, err = run("stop", {"stop_hook_active": False}, tr, **kw)
    assert rc == 0, (rc, err)
    return out


def full_read(t, rel=STAND, total=100):
    t.read(rel, 1, 60, total)
    t.read(rel, 61, 40, total)


# ----------------------------------------------------------------------------- PRE
t = T(); t.prompt()
check("PRE sem leitura: Bash é NEGADO", denied(pre(t)))
check("PRE sem leitura: o motivo cita o arquivo e diz Read", "user-standing-rules.md" in json.dumps(pre(t)) and "Read" in json.dumps(pre(t)))

t = T(); t.prompt()
rc, out, _ = run("pre", {"tool_name": "Read", "tool_input": {"file_path": f"{ROOT}/{STAND}"}}, t)
check("PRE escotilha: o Read das regras NUNCA é negado", rc == 0 and out is None)
rc, out, _ = run("pre", {"tool_name": "Read", "tool_input": {"file_path": f"{ROOT}/{SIM}"}}, t)
check("PRE escotilha: o Read das regras de simulador NUNCA é negado", rc == 0 and out is None)
rc, out, _ = run("pre", {"tool_name": "Edit", "tool_input": {"file_path": f"{ROOT}/.claude/settings.json"}}, t)
check("PRE escotilha: Edit em .claude/ nunca é negado (conserto do próprio hook)", rc == 0 and out is None)
rc, out, _ = run("pre", {"tool_name": "Read", "tool_input": {"file_path": f"{ROOT}/outro/arquivo.md"}}, t)
check("PRE controle da escotilha: Read de OUTRO arquivo é negado", denied(out))
rc, out, _ = run("pre", {"tool_name": "Read", "tool_input": {"file_path": f"{ROOT}/outro/references/user-standing-rules.md.bak"}}, t)
check("PRE controle: nome parecido (.bak) não passa pela escotilha", denied(out))

t = T(); t.prompt(); full_read(t)
check("PRE leitura completa em 2 partes (1-60 + 61-100): Bash liberado", pre(t) is None)

t = T(); t.prompt(); t.read(STAND, 1, 60, 100)
o = pre(t)
check("PRE leitura PARCIAL (1-60 de 100): negado", denied(o))
check("PRE leitura parcial: a mensagem mostra a cobertura real", "1-60" in json.dumps(o) and "100" in json.dumps(o))

t = T(); t.prompt(); t.read(STAND, 61, 40, 100)
check("PRE só o fim (61-100), sem o começo: negado (buraco no início)", denied(pre(t)))

t = T(); t.prompt(); t.read(STAND, 1, 100, 100, error=True)
check("PRE Read com is_error: não conta", denied(pre(t)))

t = T(); t.prompt(); t.read(STAND, 1, 100, 100, result=False)
check("PRE Read ainda sem resultado (em paralelo): não conta", denied(pre(t)))

t = T(); t.prompt(); t.tool("Read", {"file_path": f"{ROOT}/x/user-standing-rules.md"}, tur={"type": "text", "file": {"numLines": 100, "startLine": 1, "totalLines": 100}})
check("PRE Read de arquivo de outro caminho com mesmo basename (sem 'references/'): não conta", denied(pre(t)))

t = T(); t.prompt(); t.tool("Bash", {"command": f"cat {ROOT}/{STAND}"})
check("PRE cat via Bash: não conta (a saída do Bash é truncada)", denied(pre(t)))

# janela: prompt novo / compactação / mensagens que não são prompt
t = T(); t.prompt("a"); full_read(t); t.prompt("b")
check("PRE leitura de um turno ANTERIOR não vale no seguinte (per_turn)", denied(pre(t)))
t = T(); t.prompt("a"); full_read(t); t.prompt("b")
check("PRE controle: o MESMO caso em per_context libera", pre(t, env_extra={"MTG_RULES_HOOK_MODE": "per_context"}) is None)

t = T(); t.prompt("a"); full_read(t); t.compact()
check("PRE compactação zera a leitura (per_turn)", denied(pre(t)))
t = T(); t.prompt("a"); full_read(t); t.compact()
check("PRE compactação zera a leitura (per_context também)", denied(pre(t, env_extra={"MTG_RULES_HOOK_MODE": "per_context"})))
t = T(); t.prompt("a"); t.compact(); full_read(t)
check("PRE ler DEPOIS da compactação libera", pre(t) is None)

t = T(); t.prompt("a"); full_read(t); t.meta("Stop hook feedback:\n[command hook]: commit"); t.raw_user("<task-notification>\n<task-id>x</task-id>"); t.interrupted()
check("PRE feedback de hook, task-notification e interrupção NÃO abrem turno novo", pre(t) is None)
t = T(); t.prompt("a"); full_read(t); t.raw_user("<command-name>/autocompact</command-name>")
check("PRE comando local (/autocompact) não abre turno novo", pre(t) is None)
t = T(); t.prompt("a"); full_read(t); t.noise(); t.prompt("de verdade");
check("PRE controle: prompt real de verdade abre turno novo", denied(pre(t)))
t = T(); t.prompt("a"); full_read(t); t.rows.append({"type": "user", "uuid": "z", "isSidechain": True, "userType": "external", "promptId": "s", "message": {"role": "user", "content": "prompt de subagente"}})
check("PRE entrada de sidechain não abre turno", pre(t) is None)

# simulador
t = T(); t.prompt(); full_read(t)
o = pre(t, "Edit", {"file_path": "/r/tam-the-possibility-wubrg/tam_goldfish_v1.py"})
check("PRE Edit de .py de simulador com só as regras gerais lidas: NEGADO", denied(o))
check("PRE a mensagem do simulador cita goldfish-sim-card-rules.md", "goldfish-sim-card-rules.md" in json.dumps(o))
t = T(); t.prompt(); full_read(t); full_read(t, SIM, 60)
check("PRE controle: com as duas lidas, o mesmo Edit passa", pre(t, "Edit", {"file_path": "/r/tam_goldfish_v1.py"}) is None)
t = T(); t.prompt(); full_read(t)
check("PRE Edit de .md de log do goldfish NÃO é trabalho de simulador", pre(t, "Edit", {"file_path": "/r/tam/goldfish-log.md"}) is None)
check("PRE Edit de teste dirigido (.py em /testes/) é trabalho de simulador", denied(pre(t, "Write", {"file_path": "/r/tam/testes/t_manual7.py"})))
check("PRE Bash 'python3 -I tam_goldfish_v1.py' é trabalho de simulador", denied(pre(t, "Bash", {"command": "cd x && python3 -I tam_goldfish_v1.py --n 10"})))
check("PRE Bash 'git add goldfish-log.md' NÃO é trabalho de simulador", pre(t, "Bash", {"command": "git add tam/goldfish-log.md"}) is None)

# escopo e falha aberta
t = T(); t.prompt()
rc, out, _ = run("pre", {"tool_name": "Bash", "tool_input": {"command": "ls"}, "agent_id": "sub1"}, t)
check("PRE subagente (agent_id) fica fora do escopo", rc == 0 and out is None)
rc, out, _ = run("pre", {"tool_name": "Bash", "tool_input": {"command": "ls"}}, t, env_extra={"MTG_RULES_HOOK_MODE": "off"})
check("PRE modo off desliga", rc == 0 and out is None)
rc, out, _ = run("pre", {"tool_name": "Bash", "tool_input": {"command": "ls"}, "transcript_path": str(TMP / "nao-existe.jsonl")})
check("PRE transcript inexistente: fail-open com exit 0", rc == 0 and out is None)
(TMP / "lixo.jsonl").write_text("não é json\nnem isto\n", encoding="utf-8")
rc, out, _ = run("pre", {"tool_name": "Bash", "tool_input": {"command": "ls"}, "transcript_path": str(TMP / "lixo.jsonl")})
check("PRE transcript sem entradas reconhecíveis: fail-open (não nega às cegas)", rc == 0 and out is None)
check("PRE o erro fica no log de eventos", "ERROR-fail-open" in (STATE / "events.log").read_text(encoding="utf-8"))

# teto de negativas (anti-trava)
t = T(); t.prompt()
shutil.rmtree(STATE, ignore_errors=True)
vistos = [denied(pre(t, fresh_state=False)) for _ in range(12)]
o13 = pre(t, fresh_state=False)
check("PRE as 12 primeiras negativas valem", all(vistos))
check("PRE a 13ª libera (teto anti-trava) com aviso visível", o13 is not None and "systemMessage" in o13 and not denied(o13))

# ----------------------------------------------------------------------------- STOP
t = T(); t.prompt(); t.noise()
o = stop(t)
check("STOP turno sem leitura (só texto): BLOQUEIA", blocked(o))
check("STOP o motivo manda reler e reavaliar a resposta", "reavalie" in json.dumps(o) and "Read" in json.dumps(o))
t = T(); t.prompt(); full_read(t)
check("STOP leitura completa: libera", stop(t) is None)
t = T(); t.prompt(); t.read(STAND, 1, 60, 100)
check("STOP leitura parcial: bloqueia", blocked(stop(t)))
t = T(); t.prompt(); full_read(t); t.tool("Edit", {"file_path": "/r/tam_goldfish_v1.py"})
check("STOP turno que mexeu em simulador sem ler as regras de simulador: bloqueia", blocked(stop(t)))
t = T(); t.prompt(); full_read(t); full_read(t, SIM, 60); t.tool("Edit", {"file_path": "/r/tam_goldfish_v1.py"})
check("STOP controle: com as duas lidas, libera", stop(t) is None)
t = T(); t.prompt(); full_read(t); t.tool("Edit", {"file_path": "/r/tam/goldfish-log.md"})
check("STOP editar só o log .md não exige as regras de simulador", stop(t) is None)

t = T(); t.prompt(); t.noise()
shutil.rmtree(STATE, ignore_errors=True)
saidas = [stop(t, fresh_state=False) for _ in range(3)]
check("STOP bloqueia 2 vezes por turno", blocked(saidas[0]) and blocked(saidas[1]))
check("STOP o 3º fim de turno libera (teto) com aviso visível", saidas[2] is not None and "systemMessage" in saidas[2] and not blocked(saidas[2]))
t2 = T(); t2.prompt("a"); t2.noise(); t2.prompt("novo turno")
check("STOP o contador zera em turno novo", blocked(stop(t2, fresh_state=False)))

rc, out, _ = run("stop", {}, None)
check("STOP sem transcript_path: fail-open com aviso visível", rc == 0 and out and "falhou" in out.get("systemMessage", ""))
t = T(); t.prompt()
rc, out, _ = run("stop", {"agent_id": "sub"}, t)
check("STOP subagente fora do escopo", rc == 0 and out is None)

# ----------------------------------------------------------------------------- PROMPT
rc, out, _ = run("prompt", {"prompt": "oi"})
ctx = (out or {}).get("hookSpecificOutput", {}).get("additionalContext", "")
check("PROMPT devolve additionalContext no formato do UserPromptSubmit",
      rc == 0 and out["hookSpecificOutput"]["hookEventName"] == "UserPromptSubmit" and ctx)
check("PROMPT o índice tem as 5 regras do arquivo de teste (extraídas na hora)", ctx.count("Titulo da regra") == 5)
check("PROMPT o índice tem as 2 regras do CLAUDE.md de teste", "Regra #1 (CLAUDE.md)" in ctx and "Regra #2 (CLAUDE.md)" in ctx)
check("PROMPT cita os caminhos absolutos e as contagens de linhas", f"{ROOT}/{STAND}" in ctx and "(100 linhas)" in ctx)
(ROOT / STAND).write_text("# t\n## 1. So uma\n", encoding="utf-8")
rc, out, _ = run("prompt", {"prompt": "oi"})
check("PROMPT controle de corte: arquivo com 1 regra gera índice com 1 regra", out["hookSpecificOutput"]["additionalContext"].count("So uma") == 1
      and "Titulo da regra" not in out["hookSpecificOutput"]["additionalContext"])
rc, out, _ = run("prompt", {"prompt": "oi"}, env_extra={"MTG_RULES_HOOK_MODE": "off"})
check("PROMPT modo off não injeta nada", rc == 0 and out is None)

# ----------------------------------------------------------------------------- TRANSCRIPT REAL (formato do Claude Code)
real = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("MTG_REAL_TRANSCRIPT", "")
if real and Path(real).exists():
    lines = Path(real).read_text(encoding="utf-8").splitlines()
    rows = [(i, json.loads(l)) for i, l in enumerate(lines)]
    last_c = max(i for i, r in rows if r.get("type") == "system" and r.get("subtype") == "compact_boundary")
    # (índice da linha do tool_use, tool_use_id) de cada Read das regras permanentes depois da última compactação
    read_blocks = [(i, b["id"]) for i, r in rows if i > last_c and r.get("type") == "assistant"
                   for b in (r["message"]["content"] if isinstance(r["message"]["content"], list) else [])
                   if b.get("type") == "tool_use" and b.get("name") == "Read" and "user-standing-rules" in json.dumps(b.get("input"))]
    reads = [i for i, _ in read_blocks]

    def idx_resultado(tid):
        # linha do tool_result que responde a esse tool_use_id (nunca "N linhas depois": a harness pode
        # separar Reads paralelos em linhas distantes; achado de 2026-12-11, 59/60 depois da 2ª compactação)
        return min(i for i, r in rows if i > last_c and r.get("type") == "user" and isinstance(r["message"]["content"], list)
                   and any(b.get("type") == "tool_result" and b.get("tool_use_id") == tid for b in r["message"]["content"]))
    if reads:
        # sem controle de cópia do ambiente: usa o repositório REAL e o transcript REAL, truncado
        def real_run(upto, tool="Bash", tin=None):
            p = TMP / "real.jsonl"
            p.write_text("\n".join(lines[:upto]) + "\n", encoding="utf-8")
            env = dict(os.environ, MTG_RULES_HOOK_STATE=str(TMP / "state-real"))
            env.pop("MTG_RULES_HOOK_ROOT", None)
            env.pop("MTG_RULES_HOOK_MODE", None)
            pay = {"session_id": "real", "transcript_path": str(p), "tool_name": tool, "tool_input": tin or {"command": "ls"}}
            r = subprocess.run([sys.executable, "-I", str(HOOK), "pre"], input=json.dumps(pay), capture_output=True, text=True, env=env)
            return json.loads(r.stdout) if r.stdout.strip() else None
        ult_resultado = max(idx_resultado(t) for _, t in read_blocks)
        primeiro_resultado = idx_resultado(read_blocks[0][1])
        check("REAL antes de qualquer Read depois da última compactação: NEGA", denied(real_run(reads[0])))
        check("REAL depois das leituras das regras permanentes (todas as linhas, em N Reads): LIBERA",
              real_run(ult_resultado + 1) is None)
        # o corte "só o 1º Read" só vale se o 1º Read sozinho for parcial (neste transcript: 1-400 de 847)
        res1 = rows[primeiro_resultado][1].get("toolUseResult", {}).get("file", {})
        if res1 and res1.get("numLines", 0) < res1.get("totalLines", 0) - 1:
            check(f"REAL só o 1º Read ({res1.get('numLines')} de {res1.get('totalLines')} linhas): NEGA",
                  denied(real_run(primeiro_resultado + 1)))
        else:
            check("REAL só o 1º Read (controle de corte)", True, "pulado: o 1º Read já cobre o arquivo todo")
        check("REAL com as leituras mas Edit de simulador (regras de sim não lidas): NEGA",
              denied(real_run(ult_resultado + 1, "Edit", {"file_path": "/x/tam_goldfish_v1.py"})))
    else:
        check("REAL (sem Read das regras depois da última compactação neste transcript)", True, "pulado")
else:
    print("(transcript real não informado/encontrado: bloco REAL pulado)")

# ----------------------------------------------------------------------------- resumo
shutil.rmtree(TMP, ignore_errors=True)
falhas = [r for r in results if not r[1]]
print(f"\n{len(results) - len(falhas)}/{len(results)} testes passaram")
sys.exit(1 if falhas else 0)
