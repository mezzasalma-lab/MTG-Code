#!/usr/bin/env python3
"""Mercado de substitutos (2026-12-16): cartas que as listas da internet usam no comandante e a lista atual NAO tem, por CLASSE de funcao.

Fontes (todas arquivadas em <pasta-da-rodada>/dados/): EDHREC (pagina geral e "bracket-3"; num_decks / potential_decks) e as listas publicas do Archidekt
(`archidekt_listas.json`, cartas fora do deck ja descartadas na coleta). Tipo e texto da carta: `scryfall-cache/oracle-cache.json`; carta que nao esta no cache e'
buscada no Scryfall (POST /cards/collection via `scry.busca`; nome nao achado e' procurado por flavor_name, Regra #2) e entra no cache no mesmo passo (Regras 14 e 15).
Game Changer / Permanent Fast Mana: so' a lista VIGENTE de 2026-12-14 (`game-changers/lista-vigente.json`), nunca `is:gamechanger` do Scryfall (Regra 24).

Classes (regex sobre o oraculo REAL, nao de memoria):
  artefato_mana  : Artifact (nao criatura, nao terreno) com "Add" no texto
  criatura_mana  : Creature com "{T}...: Add" (ou "Add {" em ETB nao conta)
  contramagia    : Instant/Sorcery/Enchantment com "Counter target" (ou "counter that spell")
  terreno        : Land
Uso: python3 -I mercado_geral.py <raiz-do-repo> <pasta-da-rodada> <pasta-do-deck> <slug-edhrec> <titulo> <classe,classe,...> [limite-pct]
Grava resumos/mercado_<slug>.{md,json}.
"""
import json, lzma, os, re, sys
from collections import Counter

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
raiz, rod, deckdir, slug, titulo, classes = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6].split(",")
LIM = float(sys.argv[7]) if len(sys.argv) > 7 else 8.0
CACHE = os.path.join(raiz, "scryfall-cache", "oracle-cache.json")
cache = json.load(open(CACHE))
vig = json.load(open(os.path.join(raiz, "game-changers", "lista-vigente.json")))
gc = {c["nome"] for c in vig["cartas"]}
pfm = {c["nome"] for c in vig["cartas"] if "Permanent Fast Mana" in str(c.get("categoria"))}
lista = {m.group(1).strip() for l in open(os.path.join(raiz, deckdir, "lista.md")) for m in [re.match(r"^1 (.+?)\s*$", l)] if m}


def edhrec(arq):
    p = os.path.join(rod, "dados", arq)
    if not os.path.exists(p):
        return {}
    d = json.load(lzma.open(p))
    out = {}
    for cl in d["container"]["json_dict"]["cardlists"]:
        for cv in cl["cardviews"]:
            out[cv["name"]] = (cv["num_decks"], cv["potential_decks"], cv.get("synergy"))
    return out


g, b3 = edhrec(f"edhrec_{slug}.json.xz"), edhrec(f"edhrec_{slug}_bracket-3.json.xz")
decks = json.load(open(os.path.join(rod, "dados", "archidekt_listas.json")))
arch = Counter()
for dk in decks:
    for c in dk["cartas"]:
        if c.get("cat") not in ("Sideboard", "Maybeboard"):
            arch[c["n"]] += 1
N = len(decks)
assert N > 0 and g, "coleta vazia: verificacao vacua"

nomes = set(g) | set(b3) | set(arch)
# Regra 14/15: o que nao esta no cache (ou esta sem oraculo) e' buscado ao vivo e gravado no cache no mesmo passo.
faltam = sorted(n for n in nomes if not (cache.get(n) or {}).get("oracle_text"))
sem_achar = []
if faltam:
    import scry
    achadas, sem_achar = scry.busca(faltam)
    novas = scry.grava_no_cache(achadas)
    cache = json.load(open(CACHE))
    print(f"fora do cache: {len(faltam)}; achadas {len(achadas)}; gravadas {novas}; nao achadas {len(sem_achar)}")


def e(n):
    return cache.get(n) or {}


def classe(n):
    t, o = e(n).get("type_line") or "", e(n).get("oracle_text") or ""
    if not t:
        return None
    if "Land" in t:
        return "terreno"
    if "Artifact" in t and "Creature" not in t and re.search(r"\bAdd\b", o):
        return "artefato_mana"
    if "Creature" in t and re.search(r"\{T\}[^.\n]*: Add", o):
        return "criatura_mana"
    if re.search(r"[Cc]ounter target|[Cc]ounter that spell|[Cc]ounter (it|them|the spell)", o) and re.search(r"Instant|Sorcery|Enchantment|Creature", t):
        return "contramagia"
    return None


linhas = []
for n in sorted(nomes):
    c = classe(n)
    if c is None or c not in classes:
        continue
    pg, pb = g.get(n), b3.get(n)
    linhas.append({"nome": n, "tipo": e(n).get("type_line"), "classe": c, "custo": e(n).get("mana_cost"), "na_lista_atual": n in lista,
                   "game_changer_vigente": n in gc, "pfm_vigente": n in pfm,
                   "edhrec_pct": round(100 * pg[0] / pg[1], 1) if pg and pg[1] else None,
                   "edhrec_sinergia": round(pg[2], 2) if pg and pg[2] is not None else None,
                   "edhrec_b3_pct": round(100 * pb[0] / pb[1], 1) if pb and pb[1] else None,
                   "archidekt_n": arch.get(n, 0), "archidekt_pct": round(100 * arch.get(n, 0) / N, 1)})
json.dump({"n_decks_archidekt": N, "nao_achadas_no_scryfall": sem_achar, "linhas": linhas}, open(os.path.join(rod, "resumos", f"mercado_{slug}.json"), "w"), ensure_ascii=False, indent=1)


def key(l):
    return -max(l["edhrec_pct"] or 0, l["edhrec_b3_pct"] or 0, l["archidekt_pct"])


out = [f"# Mercado de substitutos: {titulo} (2026-12-16)\n",
       f"EDHREC (geral e bracket-3) e {N} listas do Archidekt. Game Changer / PFM = lista vigente de 2026-12-14. Nomes que o Scryfall nao achou: {', '.join(sem_achar) or 'nenhum'}. "
       f"Corte de exibicao: >= {LIM}% em alguma das tres fontes.\n"]
for cls in classes:
    out.append(f"\n## {cls}: fora da lista atual\n")
    out.append("| Carta | Custo | EDHREC | EDHREC b3 | Sinergia | Archidekt (n/%d) | Obs |\n|---|---|---|---|---|---|---|" % N)
    for l in sorted([x for x in linhas if x["classe"] == cls and not x["na_lista_atual"]], key=key):
        if max(l["edhrec_pct"] or 0, l["edhrec_b3_pct"] or 0, l["archidekt_pct"]) < LIM:
            continue
        obs = ("GAME CHANGER" if l["game_changer_vigente"] else "") + (" PFM" if l["pfm_vigente"] else "")
        out.append(f"| {l['nome']} | {l['custo'] or '-'} | {l['edhrec_pct'] or '-'} | {l['edhrec_b3_pct'] or '-'} | "
                   f"{l['edhrec_sinergia'] if l['edhrec_sinergia'] is not None else '-'} | {l['archidekt_n']} ({l['archidekt_pct']}) | {obs.strip()} |")
open(os.path.join(rod, "resumos", f"mercado_{slug}.md"), "w").write("\n".join(out) + "\n")
print("\n".join(out))
