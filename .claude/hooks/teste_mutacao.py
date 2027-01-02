#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Teste de MUTAÇÃO da bateria do hook de regras (Regra #10, item 4 do CLAUDE.md:
verificação que passa sem nunca ter falhado é vácua).

Para cada mutação: copia rules_gate.py + test_rules_gate.py para uma pasta
temporária, troca UM trecho do hook por uma versão quebrada (o trecho original tem
de existir EXATAMENTE uma vez: mutação que não se aplica é ela mesma vácua), roda a
bateria SEM transcript real e exige pelo menos 1 teste em FALHA. O controle é a
versão sem mutação: tem de passar inteira (e com mais de 0 testes).

Uso: python3 -I .claude/hooks/teste_mutacao.py
Saída: tabela mutação | testes que falharam; código 1 se alguma mutação sobreviver.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC_HOOK = (HERE / "rules_gate.py").read_text(encoding="utf-8")

MUTACOES = [
    ("M01 cobertura sempre OK (trecho conta como leitura inteira)",
     "    return (total > 0 and upto >= total), upto, total, spans",
     "    return True, upto, total, spans"),
    ("M02 compactação ignorada (leitura de antes da compactação vale)",
     '    start = max(last_compact, last_prompt) if mode == "per_turn" else last_compact',
     '    start = last_prompt if mode == "per_turn" else -1'),
    ("M03 nenhum prompt é 'real' (a janela nunca abre turno novo)",
     "def is_real_prompt(e):\n",
     "def is_real_prompt(e):\n    return False\n"),
    ("M04 Stop nunca bloqueia",
     '    if not missing:\n        log("stop", session, "allow", f"key={key}")\n        return',
     '    if True:\n        log("stop", session, "allow", f"key={key}")\n        return'),
    ("M05 PreToolUse nunca nega",
     '    if not missing:\n        log("pre", session, "allow", f"tool={name} key={key}")\n        return',
     '    if True:\n        log("pre", session, "allow", f"tool={name} key={key}")\n        return'),
    ("M06 trechos adjacentes (1-400 + 401-847) não se juntam",
     "        if a > upto + 1:\n            break",
     "        if a > upto:\n            break"),
    ("M07 trabalho de simulador nunca é reconhecido",
     "def is_sim_work(name, tin):\n",
     "def is_sim_work(name, tin):\n    return False\n"),
    ("M08 Read com erro conta como leitura",
     "        if is_err:\n            continue\n",
     "        if False:\n            continue\n"),
    ("M09 Read ainda sem resultado conta como leitura",
     "        if r is None:\n            continue  # chamada ainda sem resultado: não conta\n        is_err, tur = r",
     "        is_err, tur = r or (False, None)"),
    ("M10 sem a escotilha: o próprio Read das regras é negado (trava)",
     '    if name == "Read" and (matches_rel(fp, STANDING_REL) or matches_rel(fp, SIM_REL)):\n        return\n',
     "    if False:\n        return\n"),
    ("M11 sem o teto de negativas por turno (pode travar a sessão)",
     '    if st["pre"] >= MAX_PRE_DENIALS:',
     "    if False:"),
    ("M12 subagente também é barrado no PreToolUse",
     '    if inp.get("agent_id"):  # subagente: fora do escopo (declarado no LEIAME)\n        return\n',
     ""),
    ("M13 modo 'off' ignorado",
     '    return m if m in ("per_turn", "per_context", "off") else "per_turn"',
     '    return "per_turn"'),
    ("M14 falha interna sem aviso visível",
     '        if ev != "pre":\n',
     "        if False:\n"),
    ("M15 teto de bloqueios do Stop removido (loop infinito)",
     '    if st["stop"] >= MAX_STOP_BLOCKS:',
     "    if False:"),
    ("M16 edição de .claude/ também é negada (trava a correção do próprio hook)",
     '    if name in ("Read", "Edit", "Write", "NotebookEdit") and "/.claude/" in fp:\n        return\n',
     ""),
]


def roda(hook_src, tmp):
    d = Path(tempfile.mkdtemp(prefix="mut-", dir=tmp))
    (d / "rules_gate.py").write_text(hook_src, encoding="utf-8")
    shutil.copy(HERE / "test_rules_gate.py", d / "test_rules_gate.py")
    env = {k: v for k, v in os.environ.items() if not k.startswith("MTG_")}
    r = subprocess.run([sys.executable, "-I", str(d / "test_rules_gate.py")], capture_output=True, text=True, env=env, timeout=300)
    falhas = [ln for ln in r.stdout.splitlines() if ln.startswith("FALHA")]
    m = re.search(r"(\d+)/(\d+) testes passaram", r.stdout)
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0), falhas, r


def main():
    tmp = tempfile.mkdtemp(prefix="mutacao-")
    ok = True
    try:
        (passou, total), falhas, r = roda(SRC_HOOK, tmp)
        print(f"CONTROLE (sem mutação): {passou}/{total} testes passaram, {len(falhas)} falhas")
        if total == 0 or passou != total or falhas:
            print("  -> o controle tem de passar inteiro e com mais de 0 testes; abortando")
            print(r.stdout[-2000:], r.stderr[-1000:])
            return 1
        print(f"{'mutação':<75} {'falharam':>9}  veredito")
        for nome, old, new in MUTACOES:
            n = SRC_HOOK.count(old)
            if n != 1:
                print(f"{nome:<75} {'-':>9}  INVÁLIDA: o trecho original aparece {n}x (tem de ser 1x)")
                ok = False
                continue
            (p, t), fl, _ = roda(SRC_HOOK.replace(old, new), tmp)
            pegou = len(fl) > 0 and t > 0
            print(f"{nome:<75} {len(fl):>9}  {'PEGA' if pegou else 'SOBREVIVEU'}")
            if not pegou:
                ok = False
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("\n" + ("todas as mutações foram pegas" if ok else "HÁ mutação sobrevivente ou inválida"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
