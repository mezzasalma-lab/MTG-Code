#!/usr/bin/env python3
"""Mercado do Ur-Dragon (2026-12-16): quais TERRENOS e ARTEFATOS DE MANA as listas da internet usam e a lista atual nao tem.

Fontes (todas arquivadas em ../dados/): EDHREC (pagina geral e pagina "bracket-3"; `num_decks / potential_decks`) e 40 listas publicas
do Archidekt (as mais vistas, atualizadas desde 2025-06-01). Tipo e texto da carta: `scryfall-cache/oracle-cache.json` e, para o que
estava fora do cache antes desta rodada, `dados/scryfall_fora_do_cache_antes.json.xz`. Game Changer: so a lista VIGENTE de 2026-12-14
(`game-changers/lista-vigente.json`), nunca o `is:gamechanger` do Scryfall (Regra 24).

Uso: python3 -I mercado_ur.py <raiz-do-repo> <pasta-da-rodada>   ->  grava resumos/mercado_ur_dragon.{md,json}
"""
import json, lzma, os, re, sys
from collections import Counter

raiz, rod = sys.argv[1], sys.argv[2]
cache = json.load(open(os.path.join(raiz, "scryfall-cache", "oracle-cache.json")))
fora = json.load(lzma.open(os.path.join(rod, "dados", "scryfall_fora_do_cache_antes.json.xz")))
gc = {c["nome"] for c in json.load(open(os.path.join(raiz, "game-changers", "lista-vigente.json")))["cartas"]}
pfm = {c["nome"] for c in json.load(open(os.path.join(raiz, "game-changers", "lista-vigente.json")))["cartas"]
       if "Permanent Fast Mana" in str(c.get("categoria"))}
lista = {m.group(1).strip() for l in open(os.path.join(raiz, "ur-dragon-wurbg", "lista.md"))
         for m in [re.match(r"^1 (.+?)\s*$", l)] if m}


def tipo(n):
    e = cache.get(n)
    if e and e.get("type_line"):
        return e["type_line"]
    e = fora.get(n)
    return e["type_line"] if e else None


def oraculo(n):
    e = cache.get(n) or fora.get(n) or {}
    return e.get("oracle_text") or ""


def edhrec(arq):
    d = json.load(lzma.open(os.path.join(rod, "dados", arq)))
    out = {}
    for cl in d["container"]["json_dict"]["cardlists"]:
        for cv in cl["cardviews"]:
            out[cv["name"]] = (cv["num_decks"], cv["potential_decks"], cv.get("synergy"))
    return out


g, b3 = edhrec("edhrec_the-ur-dragon.json.xz"), edhrec("edhrec_the-ur-dragon_bracket-3.json.xz")
decks = json.load(open(os.path.join(rod, "dados", "archidekt_listas.json")))
arch = Counter()
for dk in decks:
    for c in dk["cartas"]:
        if c.get("cat") not in ("Sideboard", "Maybeboard"):
            arch[c["n"]] += 1
N = len(decks)

nomes = set(g) | set(b3) | set(arch)
linhas = []
for n in sorted(nomes):
    t = tipo(n)
    if t is None:
        linhas.append({"nome": n, "tipo": None})
        continue
    eh_terreno = "Land" in t
    eh_mana_art = "Artifact" in t and re.search(r"\{T\}[^.]*: Add |Add (one|\{)", oraculo(n)) is not None and "Creature" not in t
    if not (eh_terreno or eh_mana_art):
        continue
    pg = g.get(n); pb = b3.get(n)
    linhas.append({
        "nome": n, "tipo": t, "classe": "terreno" if eh_terreno else "artefato de mana",
        "na_lista_atual": n in lista, "game_changer_vigente": n in gc, "pfm_vigente": n in pfm,
        "edhrec_pct": round(100 * pg[0] / pg[1], 1) if pg else None,
        "edhrec_sinergia": round(pg[2], 2) if pg and pg[2] is not None else None,
        "edhrec_b3_pct": round(100 * pb[0] / pb[1], 1) if pb else None,
        "archidekt_n": arch.get(n, 0), "archidekt_pct": round(100 * arch.get(n, 0) / N, 1),
    })
sem_tipo = [l["nome"] for l in linhas if l.get("tipo") is None]
linhas = [l for l in linhas if l.get("tipo")]
json.dump({"n_decks_archidekt": N, "sem_tipo": sem_tipo, "linhas": linhas}, open(os.path.join(rod, "resumos", "mercado_ur_dragon.json"), "w"),
          ensure_ascii=False, indent=1)


def key(l):
    return -max(l["edhrec_pct"] or 0, l["edhrec_b3_pct"] or 0, l["archidekt_pct"])


out = [f"# Mercado do Ur-Dragon: terrenos e artefatos de mana (2026-12-16)\n",
       f"EDHREC (geral e bracket-3) e {N} listas do Archidekt. Game Changer = lista vigente de 2026-12-14. {len(sem_tipo)} nomes sem tipo conhecido "
       f"(nao entram): {', '.join(sem_tipo[:10]) or 'nenhum'}.\n"]
for cls in ("terreno", "artefato de mana"):
    out.append(f"\n## {cls.capitalize()}s fora da lista atual, nao Game Changer\n")
    out.append("| Carta | EDHREC | EDHREC b3 | Sinergia | Archidekt (n/%d) | Obs |\n|---|---|---|---|---|---|" % N)
    for l in sorted([x for x in linhas if x["classe"] == cls and not x["na_lista_atual"]], key=key):
        if max(l["edhrec_pct"] or 0, l["edhrec_b3_pct"] or 0, l["archidekt_pct"]) < 8:
            continue
        obs = "GAME CHANGER" if l["game_changer_vigente"] else ""
        out.append(f"| {l['nome']} | {l['edhrec_pct'] or '-'} | {l['edhrec_b3_pct'] or '-'} | {l['edhrec_sinergia'] if l['edhrec_sinergia'] is not None else '-'} "
                   f"| {l['archidekt_n']} ({l['archidekt_pct']}) | {obs} |")
open(os.path.join(rod, "resumos", "mercado_ur_dragon.md"), "w").write("\n".join(out) + "\n")
print("\n".join(out))
