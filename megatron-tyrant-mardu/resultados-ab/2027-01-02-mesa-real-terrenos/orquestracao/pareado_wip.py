#!/usr/bin/env python3
"""Efeito PAREADO (mesma semente) da politica WIP `T1_TAPPED_LAND_FIRST` (commit 21e0315, NAO validada): `atual` - `pre_wip`.
Uso (da raiz da pasta de resultados): python3 -I orquestracao/pareado_wip.py"""
import json, lzma, os, statistics as st
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
def carrega(v, m):
    d = json.load(lzma.open(os.path.join(RAIZ, "dados", "sim", "sim_%s_%s.json.xz" % (v, m)), "rt"))
    return d["jogos"], {c: i for i, c in enumerate(d["campos_turno"])}
def metricas(j, C):
    L = lambda t: j["turnos"][t - 1]
    cc = j["cmd_cast"] if j["cmd_cast"] is not None else 11
    return {
        "comandante ate o T3 (0/1)": 1.0 if cc <= 3 else 0.0,
        "comandante ate o T4 (0/1)": 1.0 if cc <= 4 else 0.0,
        "terrenos em campo no T2": L(2)[C["lands_bf"]],
        "terrenos em campo no T4": L(4)[C["lands_bf"]],
        "mana disponivel na 1a main do T3": L(3)[C["avail_tot"]],
        "mana disponivel na 1a main do T4": L(4)[C["avail_tot"]],
        "falta de land drop ate o T4 (0/1)": 1.0 if any(not L(t)[C["drop"]] for t in range(1, 5)) else 0.0,
        "cartas na mao no fim do T4": L(4)[C["hand"]],
    }
for m in ("std", "resil"):
    A, CA = carrega("atual", m); B, CB = carrega("pre_wip", m)
    assert [a["seed"] for a in A] == [b["seed"] for b in B]
    n = len(A)
    ma = [metricas(j, CA) for j in A]; mb = [metricas(j, CB) for j in B]
    iguais = sum(1 for a, b in zip(A, B) if a["turnos"] == b["turnos"] and a["mull"] == b["mull"])
    print("## modo %s | N=%d | partidas com tabela por turno IDENTICA entre as duas variantes: %.1f%%" % (m, n, 100 * iguais / n))
    print("| indicador | pre_wip | atual (WIP) | atual - pre_wip (IC95%) |\n|---|---|---|---|")
    for k in ma[0]:
        d = [x[k] - y[k] for x, y in zip(ma, mb)]
        es = 100 if "(0/1)" in k else 1
        un = " pontos" if "(0/1)" in k else ""
        print("| %s | %.3f | %.3f | %+.3f ±%.3f%s |" % (k, es * st.mean(y[k] for y in mb), es * st.mean(x[k] for x in ma), es * st.mean(d), es * 1.96 * st.stdev(d) / n ** 0.5, un))
    print()
