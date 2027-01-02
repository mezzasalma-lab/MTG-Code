#!/usr/bin/env python3
"""Diferenca PAREADA por semente entre dois brutos de `comparar_site.py` (B - A): quanto a politica de terreno do T1 (commit 21e0315, chave T1_TAPPED_LAND_FIRST) mexe nas metricas.
Uso: python3 -I pareado.py <A.json.xz> <B.json.xz>      (A = pre_wip, B = atual). IC95% = 1,96 * dp / sqrt(n) das diferencas por semente."""
import json, lzma, math, statistics as st, sys

def carrega(p):
    d = json.load(lzma.open(p, "rt")); return d, {j["seed"]: j for j in d["jogos"]}

A, ja = carrega(sys.argv[1]); B, jb = carrega(sys.argv[2])
assert ja.keys() == jb.keys(), "sementes diferentes"
C = {c: i for i, c in enumerate(A["campos_turno"])}
seeds = sorted(ja)

def dif(f):
    xs = [f(jb[s]) - f(ja[s]) for s in seeds]
    m = st.mean(xs); e = 1.96 * st.stdev(xs) / math.sqrt(len(xs))
    return m, e, sum(1 for x in xs if x != 0)

def linha(nome, f, escala=1.0, un=""):
    m, e, nd = dif(f)
    sig = "*" if abs(m) > e else " "
    print("| %s | %+.2f ±%.2f%s %s | %d |" % (nome, m * escala, e * escala, un, sig, nd))

print("Pareado por semente: %s (A) -> %s (B) | modo %s | N=%d | partidas que diferem em algum contador: ver coluna" % (A["variante"], B["variante"], A["modo"], A["N"]))
print("| metrica (B - A) | diferenca ±IC95% (* = alem do IC) | partidas em que a metrica difere |\n|---|---|---|")
for k in (2, 3, 4, 5, 6):
    linha("comandante conjurado ate o T%d (pontos)" % k, lambda j, k=k: 1.0 if (j["cmd_cast"] is not None and j["cmd_cast"] <= k) else 0.0, 100, " pts")
for t in range(1, 7):
    linha("mana gasta no T%d" % t, lambda j, t=t: j["turnos"][t - 1][C["spent"]] if len(j["turnos"]) >= t else 0)
for t in (1, 2, 3, 4):
    linha("terreno jogado no T%d (pontos)" % t, lambda j, t=t: j["turnos"][t - 1][C["drop"]] if len(j["turnos"]) >= t else 0, 100, " pts")
linha("terrenos em campo no fim do T3", lambda j: j["turnos"][2][C["lands_bf"]])
linha("magias conjuradas ate o T4", lambda j: sum(l[C["ncasts"]] for l in j["turnos"][:4]))
linha("conjuracoes com cor inviavel ate o T5 (diagnostico)", lambda j: sum(l[C["ncor_ruim"]] for l in j["turnos"][:5]))
linha("Revel in Riches ate o T12 (pontos)", lambda j: 1.0 if j["revel"] is not None else 0.0, 100, " pts")
linha("respostas conjuradas (partida toda)", lambda j: sum(l[C["respostas"]] for l in j["turnos"]))
