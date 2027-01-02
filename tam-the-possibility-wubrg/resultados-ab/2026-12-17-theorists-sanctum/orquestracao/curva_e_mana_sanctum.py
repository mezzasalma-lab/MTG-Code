"""Curva de mana, contagens estruturais e probabilidade de ver a carta (Regra 10 do usuario: levantar curva/mana ANTES de recomendar; 2026-12-17). Tudo lido do `scryfall-cache/oracle-cache.json` e de `lista.md`. Uso: python3 curva_e_mana_sanctum.py <raiz>"""
import json, os, re, sys, collections, math
R = sys.argv[1]
C = json.load(open(os.path.join(R, "scryfall-cache/oracle-cache.json"), encoding="utf-8"))
sec, deck, secs = None, [], {}
for l in open(os.path.join(R, "tam-the-possibility-wubrg/lista.md"), encoding="utf-8").read().splitlines():
    if l.startswith("#"):
        sec = l.lstrip("# ").strip().lower(); continue
    m = re.match(r"^(\d+)\s+(.+)$", l)
    if m and sec and not sec.startswith("sideboard") and not sec.startswith("comandante"):
        deck.append(m.group(2).strip()); secs[m.group(2).strip()] = sec
assert len(deck) == 99
tl = lambda n: C[n].get("type_line", "")
nl = [n for n in deck if "Land" not in tl(n)]
lands = [n for n in deck if "Land" in tl(n)]
print(f"terrenos {len(lands)} | nao terrenos {len(nl)}")
cur = collections.Counter(int(C[n].get("cmc", 0)) for n in nl)
print("curva dos nao terrenos (MV: quantidade):", dict(sorted(cur.items())), "| MV medio", round(sum(int(C[n].get('cmc', 0)) for n in nl) / len(nl), 2))
print("categorias do usuario (secoes do lista.md):", dict(collections.Counter(secs[n].split("(")[0].strip() for n in deck)))
virado = [n for n in lands if re.search(r"enters tapped", C[n].get("oracle_text") or "")]
print(f"terrenos que mencionam 'enters tapped' no oraculo: {len(virado)} {sorted(virado)}")
print("Theorist's Sanctum: MV", C["Theorist's Sanctum"]["cmc"], "| Misty Rainforest alcanca a Sanctum (Island)")
N = 99
for T, cartas in ((2, 8), (4, 10), (6, 12), (8, 14), (10, 16), (12, 18)):
    # 7 cartas iniciais + 1 compra por turno (Commander multiplayer: compra no T1; CR 103.8a so' pula no 1x1) = 7 + T cartas vistas ate o fim do turno T, sem mulligan e sem compra extra
    vistas = 7 + T
    print(f"  P(ver a Sanctum ate o turno {T:2d}) com {vistas} cartas vistas: {100 * vistas / N:5.1f}% (hipergeometrica, 1 copia em {N}; sem mulligan/compra extra)")
