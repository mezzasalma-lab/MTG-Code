#!/usr/bin/env python3
"""Conta as fontes de W/B/R entre os terrenos de `lista.md` lendo o oraculo e o type_line do `scryfall-cache/oracle-cache.json` (nao de memoria) e compara com a tabela
`LAND_COLORS` do simulador e com o que o site mostrou ("Land sources": W 15, B 22, R 18). Regra 6 do usuario: Command Tower / Exotic Orchard = as 3 cores da identidade.
Uso: python3 -I fontes_cor.py"""
import importlib.util, json, os, re, sys
from collections import Counter
HERE = os.path.abspath(os.path.dirname(__file__)); DECK = os.path.abspath(os.path.join(HERE, "..", "..", "..")); REPO = os.path.abspath(os.path.join(DECK, ".."))
cache = json.load(open(os.path.join(REPO, "scryfall-cache", "oracle-cache.json"), encoding="utf-8"))
body = open(os.path.join(DECK, "lista.md"), encoding="utf-8").read().split("## Lista completa")[1]
rows = [(int(m.group(1)), m.group(2)) for l in body.splitlines() for m in [re.match(r"^(\d+) (.+)$", l.strip())] if m]
ID = {"W", "B", "R"}; tot = Counter(); nl = 0
print("linhas %d, cartas %d (fora o comandante)" % (len(rows), sum(q for q, _ in rows)))
for q, n in rows:
    e = cache[n]; tl = (e.get("type_line") or "").split("//")[0]
    if "Land" not in tl:
        continue
    ot = e.get("oracle_text") or ""; prod = set()
    for m in re.finditer(r"Add ([^.]*)\.", ot):
        seg = m.group(1)
        if re.search(r"any color|any one color|any type", seg): prod |= ID
        prod |= set(re.findall(r"\{([WBR])\}", seg))
    for b, col in (("Plains", "W"), ("Swamp", "B"), ("Mountain", "R")):
        if b in tl: prod.add(col)
    prod &= ID; nl += q
    for c in prod: tot[c] += q
    print("  %-42s x%d  %s" % (n, q, "".join(sorted(prod)) or "(so' incolor)"))
print("terrenos: %d | fontes por script (oraculo): W %d, B %d, R %d" % (nl, tot["W"], tot["B"], tot["R"]))
os.chdir(DECK)
s = importlib.util.spec_from_file_location("v", os.path.join(DECK, "vihaan_goldfish_v1.py")); m = importlib.util.module_from_spec(s); sys.modules["v"] = m; s.loader.exec_module(m)
cnt = Counter(m.BASE_LIBRARY); t2 = Counter()
for n, q in cnt.items():
    if n in m.LAND_NAMES:
        for c in (m.LAND_COLORS.get(n) or ""):
            if c in ID: t2[c] += q
print("fontes pela tabela LAND_COLORS do simulador: W %d, B %d, R %d" % (t2["W"], t2["B"], t2["R"]))
print("site (secao 'Colors', 'Land sources', nas 4 rodadas com o relatorio c, d1, d2, d3; as 4 iguais): W 15, B 22, R 18  -> diferenca para o script: W +1, B +1, R +1 (causa NAO identificada)")
