#!/usr/bin/env python3
"""Mercado do Daydream e da Teferi's Protection no Hei Bai (2026-12-17). NAO baixa nada novo: le os dados de mercado JA ARQUIVADOS pela rodada de 2026-12-16
(`../2026-12-16-substitutos-gc/dados/`: EDHREC geral e "bracket-3" do comandante, e 40 listas publicas do Archidekt coletadas em 2026-12-16) e conta, por carta:
  - EDHREC: num_decks / potential_decks (geral e bracket-3) e synergy;
  - Archidekt: em quantas das 40 listas a carta aparece.
O dia da coleta (2026-12-16) e' o dia anterior ao A/B; nao e' refeito aqui. A inclusao em EDHREC/Archidekt e' SINAL DE MERCADO, nao prova de que a carta e' melhor nesta lista (Regra #5).
Uso: python3 -I mercado_daydream.py > ../resumos/mercado_daydream.txt
"""
import json, lzma, os
AQUI = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(AQUI, "..", "..", "2026-12-16-substitutos-gc", "dados")
CARTAS = ["Daydream", "Teferi's Protection", "Cloudshift", "Flicker of Fate", "Ephemerate", "Fellwar Stone", "Jukai Naturalist"]


def edhrec(arq):
    d = json.load(lzma.open(os.path.join(D, arq)))
    out, pot = {}, 0
    for cl in d["container"]["json_dict"]["cardlists"]:
        for cv in cl["cardviews"]:
            if "num_decks" in cv:
                out[cv["name"]] = (cv["num_decks"], cv["potential_decks"], round(cv.get("synergy", 0) or 0, 3))
                pot = max(pot, cv["potential_decks"])
    return out, pot


print("Mercado (dados arquivados em 2026-12-16): EDHREC do comandante Hei Bai e 40 listas do Archidekt\n")
for rot, arq in (("geral", "edhrec_hei-bai-forest-guardian.json.xz"), ("bracket-3", "edhrec_hei-bai-forest-guardian_bracket-3.json.xz")):
    g, pot = edhrec(arq)
    print(f"EDHREC {rot}: {pot} decks potenciais; {len(g)} cartas com contagem")
    for c in CARTAS:
        if c in g:
            n, p, s = g[c]
            print(f"  {c:22s} {n:6d} / {p} = {100 * n / p:5.1f}%  synergy {s:+.3f}")
        else:
            print(f"  {c:22s} (nao listada)")
    print()
listas = json.load(open(os.path.join(D, "archidekt_listas.json")))
print(f"Archidekt: {len(listas)} listas publicas; cartas por lista = campo `cartas` (n = nome)")
for c in CARTAS:
    n = sum(1 for l in listas if any(x["n"] == c for x in l["cartas"]))
    print(f"  {c:22s} em {n:2d} de {len(listas)} listas")
