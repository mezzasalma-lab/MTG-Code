#!/usr/bin/env python3
"""Estrutura de mana do Megatron a partir de `lista.md` + `scryfall-cache/oracle-cache.json` (so' leitura; sem rede).
Uso (da raiz do repositorio):  python3 -I megatron-tyrant-mardu/resultados-ab/2027-01-02-mesa-real-terrenos/orquestracao/estrutura_deck.py
Enumera POR SCRIPT (Regra #4, adendo, item 4): terrenos, terrenos que entram virados, geradores de mana fora de terreno, curva."""
import collections, json, os, re, statistics as st

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
cache = json.load(open(os.path.join(RAIZ, "scryfall-cache", "oracle-cache.json"), encoding="utf-8"))
frente = {}
for k in cache:
    frente.setdefault(k.split(" // ")[0], k)
res = lambda n: n if n in cache else frente.get(n)

sec, cartas = None, []
for l in open(os.path.join(RAIZ, "megatron-tyrant-mardu", "lista.md"), encoding="utf-8"):
    l = l.rstrip("\n")
    if l.startswith("## "):
        sec = l[3:].strip(); continue
    m = re.match(r"(\d+) (.+)", l.strip())
    if m and sec in ("Comandante", "Deck", "Terrenos"):
        cartas.append((sec, m.group(2), int(m.group(1))))
nao_res = [c[1] for c in cartas if not res(c[1])]
print("copias na lista:", sum(c[2] for c in cartas), "| nomes nao resolvidos no cache:", nao_res)

ter, mag = [], []
for s, n, q in cartas:
    e = cache[res(n)]
    tl = e["type_line"].split(" // ")[0]
    (ter if re.search(r"\bLand\b", tl) else mag).append((n, q, e))
print("terrenos (copias):", sum(q for n, q, e in ter), "| linhas nao-terreno:", len(mag))

virados = []
for n, q, e in ter:
    t = (e.get("oracle_text") or "")
    if re.search(r"enters(?: the battlefield)? tapped(?! unless)", t) or re.search(r"enters tapped", t):
        cond = re.search(r"enters(?: the battlefield)? tapped unless[^.\n]*", t)
        virados.append((n, q, "condicional: " + cond.group(0) if cond else "sempre"))
print("\nterrenos com 'enters tapped' no oraculo (%d copias):" % sum(v[1] for v in virados))
for v in virados: print("  -", v[0], "x%d" % v[1], "|", v[2])

busca = [(n, q) for n, q, e in ter if re.search(r"onto the battlefield tapped", e.get("oracle_text") or "")]
print("terrenos que entram desvirados mas BUSCAM outro terreno que entra virado (oraculo: 'onto the battlefield tapped'):", busca)

print("\nGeradores de mana que NAO sao terreno (oraculo tem 'Add {' ou 'add ... mana'), MV, tipo:")
ger = []
for n, q, e in mag:
    t = e.get("oracle_text") or ""
    if n.startswith("Megatron, Tyrant"): continue
    if re.search(r"\{T\}[^.\n]*: Add|Add \{|adds? [^.\n]*mana", t) and not re.search(r"^Add\b", n):
        ger.append((e["cmc"], n, e["type_line"].split(" // ")[0]))
ger.sort()
for c, n, tl in ger: print("  MV %d  %-34s %s" % (c, n, tl))
print("total:", len(ger), "| MV<=2:", sum(1 for g in ger if g[0] <= 2), "| MV<=3:", sum(1 for g in ger if g[0] <= 3))
print("(triagem por regex sobre o oraculo INTEIRO, versos incluidos; leitura a mao em 2027-01-02: Tarrian's Journal e Brass's Tunnel-Grinder so' geram mana no VERSO, depois de virar; rochas reais desde a frente: Sol Ring, Arcane Signet, Fellwar Stone, Mind Stone, 3 Talismans (MV<=2), Cursed Mirror (MV 3), The Eternity Elevator (MV 5))")

nl = [(n, e["cmc"]) for n, q, e in mag if not n.startswith("Megatron, Tyrant")]
mv = [c for n, c in nl]
print("\nCurva das %d magias (sem o comandante): soma MV %d, media %.3f" % (len(nl), sum(mv), st.mean(mv)))
dist = collections.Counter(int(c) for c in mv)
print("distribuicao MV:", dict(sorted(dist.items())))
print("MV>=6: %d | MV>=8: %d | MV<=2: %d | MV 3: %d" % (sum(1 for c in mv if c >= 6), sum(1 for c in mv if c >= 8), sum(1 for c in mv if c <= 2), dist[3]))
print("MV>=6:", ", ".join("%s (%d)" % (n, c) for n, c in sorted(nl, key=lambda x: -x[1]) if c >= 6))
cmd = cache[res("Megatron, Tyrant")]
print("comandante: custo cheio {3}{R}{W}{B} (MV 6) ou 'More Than Meets the Eye' {1}{R}{W}{B} (4 de mana, entra convertido como Veiculo): oraculo do cache")
