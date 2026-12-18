"""audit_spree.py (2026-12-10) — classe "custo adicional OBRIGATORIO nao cobrado": cartas com SPREE (o ruling de 2024-04-12 manda escolher ao menos um modo e pagar o custo adicional dele; o custo minimo real e'
o custo de mana impresso + o MENOR custo de modo). Achada na Requisition Raid do Vihaan ({W} cobrado como 1, real >= 2).
Para cada deck com `lista.md` e simulador `*_goldfish_v1.py`: lista as cartas Spree (oraculo em `scryfall-cache/oracle-cache.json`), o custo minimo real calculado do oraculo e as linhas do simulador que
registram a carta (`add("Nome", ...)` ou `"Nome":`). Sao so' CANDIDATOS: o que o simulador de fato cobra tem de ser lido a mao (ha' simuladores com mana por string, por pips ou modos modelados).
Uso: python3 -I audit_spree.py [RAIZ_DO_REPOSITORIO]"""
import glob
import json
import os
import re
import sys

RAIZ = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.getcwd()
cache = json.load(open(os.path.join(RAIZ, "scryfall-cache", "oracle-cache.json"), encoding="utf-8"))


def texto(v):
    return (v.get("oracle_text") or "") + "\n" + "\n".join((f.get("oracle_text") or "") for f in v.get("card_faces", []))


def mv_de(custo):
    n = 0
    for s in re.findall(r"\{([^}]+)\}", custo or ""):
        n += int(s) if s.isdigit() else (0 if s == "X" else 1)
    return n


spree = {}
for k, v in cache.items():
    t = texto(v)
    if re.search(r"\bSpree\b", t):
        modos = [mv_de("{" + m + "}") if False else sum(int(x) if x.isdigit() else 1 for x in re.findall(r"\{([^}]+)\}", m)) for m in re.findall(r"^\+ ((?:\{[^}]+\})+) —", t, re.M)]
        spree[k] = (v.get("mana_cost"), min(modos) if modos else None, sorted(modos))
print("cartas Spree no cache: %d" % len(spree))
total = 0
for lista in sorted(glob.glob(os.path.join(RAIZ, "*", "lista.md"))):
    deck = os.path.basename(os.path.dirname(lista))
    txt = open(lista, encoding="utf-8").read()
    achadas = sorted(n for n in spree if re.search(r"^\s*\d*\s*" + re.escape(n) + r"\s*$", txt, re.M))
    if not achadas:
        continue
    sims = glob.glob(os.path.join(RAIZ, deck, "*_goldfish_v1.py"))
    print("\n%s | simulador: %s" % (deck, [os.path.basename(s) for s in sims] or "NENHUM"))
    for n in achadas:
        mana, minimo, modos = spree[n]
        total += 1
        print("  %-24s custo impresso %s (MV %d) | modos custam %s | MINIMO REAL = %d" % (n, mana, mv_de(mana), modos, mv_de(mana) + (minimo or 0)))
        for s in sims:
            for i, ln in enumerate(open(s, encoding="utf-8").read().splitlines(), 1):
                if re.search(r"add\(\s*[\"']" + re.escape(n) + r"[\"']", ln) or ('"%s":' % n) in ln:
                    print("      %s:%d  %s" % (os.path.basename(s), i, ln.strip()[:170]))
print("\nTOTAL de (deck, carta Spree): %d" % total)
