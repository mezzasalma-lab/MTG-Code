#!/usr/bin/env python3
"""Mercado de substitutos do Hei Bai (2026-12-16): o que as listas da internet usam e a lista atual NAO tem, e quanto cada Game Changer da lista atual e' usado.

Fontes (arquivadas em ../dados/): EDHREC (pagina geral e "bracket-3": num_decks / potential_decks) e 40 listas publicas do Archidekt (`archidekt_listas.json`).
Tipo/texto/MV: `scryfall-cache/oracle-cache.json`; carta fora do cache e' buscada no Scryfall (scry.busca) e gravada no cache no mesmo passo (Regras 14/15).
Game Changer / Permanent Fast Mana: so' a lista VIGENTE de 2026-12-14 (`game-changers/lista-vigente.json`), nunca `is:gamechanger` (Regra 24).
Uso: python3 -I mercado_hei_bai.py <raiz-do-repo> <pasta-da-rodada> [limite-pct]
Grava resumos/mercado_hei-bai.{md,json}.
"""
import json, lzma, os, re, sys
from collections import Counter

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
raiz, rod = sys.argv[1], sys.argv[2]
LIM = float(sys.argv[3]) if len(sys.argv) > 3 else 6.0
SLUG = "hei-bai-forest-guardian"
CACHE = os.path.join(raiz, "scryfall-cache", "oracle-cache.json")
cache = json.load(open(CACHE))
vig = json.load(open(os.path.join(raiz, "game-changers", "lista-vigente.json")))
gc = {c["nome"]: c for c in vig["cartas"]}
lista = {m.group(1).strip() for l in open(os.path.join(raiz, "hei-bai-wurbg", "lista.md")) for m in [re.match(r"^1 (.+?)\s*$", l)] if m}


def edhrec(arq):
    p = os.path.join(rod, "dados", arq)
    d = json.load(lzma.open(p))
    out, pot = {}, 0
    for cl in d["container"]["json_dict"]["cardlists"]:
        for cv in cl["cardviews"]:
            if "num_decks" in cv:
                out[cv["name"]] = (cv["num_decks"], cv["potential_decks"], round(cv.get("synergy", 0) or 0, 3))
                pot = max(pot, cv["potential_decks"])
    return out, pot


g, pot_g = edhrec(f"edhrec_{SLUG}.json.xz")
b3, pot_b3 = edhrec(f"edhrec_{SLUG}_bracket-3.json.xz")
decks = json.load(open(os.path.join(rod, "dados", "archidekt_listas.json")))
arch = Counter()
for dk in decks:
    for c in dk["cartas"]:
        if c.get("cat") not in ("Sideboard", "Maybeboard"):
            arch[c["n"]] += 1
N = len(decks)
assert N > 0 and g and pot_g > 0, "coleta vazia: verificacao vacua"

nomes = set(g) | set(b3) | set(arch)
faltam = sorted(n for n in nomes if not (cache.get(n) or {}).get("oracle_text"))
if faltam:
    import scry
    achadas, sem_achar = scry.busca(faltam)
    novas = scry.grava_no_cache(achadas)
    cache = json.load(open(CACHE))
    print(f"fora do cache: {len(faltam)}; achadas {len(achadas)}; gravadas {novas}; nao achadas {len(sem_achar)}: {sem_achar[:10]}")


def e(n):
    return cache.get(n) or {}


def pct(par):
    return round(100 * par[0] / par[1], 1) if par and par[1] else None


linhas = []
for n in sorted(nomes):
    if n in lista:
        continue
    t = e(n).get("type_line") or "?"
    if "Land" in t and "Creature" not in t:
        continue
    gp, bp = pct(g.get(n)), pct(b3.get(n))
    ap = round(100 * arch[n] / N, 1) if arch[n] else 0.0
    if max(gp or 0, bp or 0, ap) < LIM:
        continue
    linhas.append(dict(nome=n, tipo=t, mv=e(n).get("cmc"), custo=e(n).get("mana_cost"), gc=(n in gc), gc_cat=(gc[n].get("categoria") if n in gc else None),
                       edhrec_pct=gp, edhrec_b3_pct=bp, edhrec_synergy=(g.get(n) or (0, 0, None))[2], archidekt_pct=ap, archidekt_n=arch[n],
                       texto=(e(n).get("oracle_text") or "").replace("\n", " / ")))
linhas.sort(key=lambda x: -(max(x["edhrec_pct"] or 0, x["archidekt_pct"])))

gc_lista = []
for n in sorted(lista):
    if n in gc:
        gc_lista.append(dict(nome=n, categoria=gc[n].get("categoria"), edhrec_pct=pct(g.get(n)), edhrec_b3_pct=pct(b3.get(n)),
                             archidekt_pct=round(100 * arch[n] / N, 1), archidekt_n=arch[n]))

json.dump(dict(edhrec_decks_geral=pot_g, edhrec_decks_b3=pot_b3, archidekt_decks=N, gc_da_lista=gc_lista, candidatas=linhas), open(os.path.join(rod, "resumos", "mercado_hei-bai.json"), "w"), ensure_ascii=False, indent=1)
md = [f"# Mercado do Hei Bai (2026-12-16)\n", f"EDHREC geral: {pot_g} decks; bracket-3: {pot_b3} decks; Archidekt: {N} listas (atualizadas desde 2025-06-01).\n",
      "## Game Changers da lista atual: quanto as listas da internet os usam\n", "| carta | categoria GC | EDHREC geral % | EDHREC b3 % | Archidekt % (n) |", "|---|---|---|---|---|"]
for x in gc_lista:
    md.append(f"| {x['nome']} | {x['categoria']} | {x['edhrec_pct']} | {x['edhrec_b3_pct']} | {x['archidekt_pct']} ({x['archidekt_n']}) |")
md += ["", f"## Cartas fora da lista usadas em >= {LIM}% (EDHREC geral, b3 ou Archidekt), sem terrenos\n",
       "| carta | GC? | tipo | custo | EDHREC % | b3 % | sinergia | Archidekt % (n) |", "|---|---|---|---|---|---|---|---|"]
for x in linhas:
    md.append(f"| {x['nome']} | {'**GC** ' + str(x['gc_cat']) if x['gc'] else ''} | {x['tipo']} | {x['custo']} | {x['edhrec_pct']} | {x['edhrec_b3_pct']} | {x['edhrec_synergy']} | {x['archidekt_pct']} ({x['archidekt_n']}) |")
open(os.path.join(rod, "resumos", "mercado_hei-bai.md"), "w").write("\n".join(md) + "\n")
print(len(linhas), "candidatas; GC da lista:", len(gc_lista))
