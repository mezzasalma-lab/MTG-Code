#!/usr/bin/env python3
"""(1) Hipergeometrica pura: 34 terrenos em 99 cartas, 7 + t cartas vistas (compra no T1, CR 103.8a de 3+ jogadores), SEM mulligan e sem ramp.
(2) Do bruto do simulador (`dados/sim/sim_atual_std.json.xz`): P(>=1 / >=2 land drops perdidos ate o Tt) numa partida e, assumindo as duas partidas
independentes, em AS DUAS. A independencia e' premissa minha (duas partidas do mesmo jogador com o mesmo criterio de mulligan podem nao ser independentes).
Uso (da raiz da pasta de resultados): python3 -I orquestracao/hiper_e_duas_partidas.py"""
import collections, json, lzma, os
from math import comb

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
H = lambda N, K, n, k: comb(K, k) * comb(N - K, n - k) / comb(N, n)
print("Hipergeometrica pura (99 cartas, 34 terrenos, sem mulligan, sem ramp): P(nenhum land drop perdido ate o Tt) = P(>= t terrenos em 7+t cartas)")
for t in range(1, 9):
    n = 7 + t
    print("  T%d: %.1f%%" % (t, 100 * sum(H(99, 34, n, k) for k in range(t, min(34, n) + 1))))
print("  (o simulador e o site parecem MELHORES que isso porque o mulligan so' devolve maos ruins; a diferenca e' o efeito do mulligan e do ramp/fetch)")

for arq in ("sim_atual_std", "sim_atual_resil", "sim_atual_std_mao_dois_terrenos", "sim_atual_std_mao_sempre"):
    caminho = os.path.join(RAIZ, "dados", "sim", arq + ".json.xz")
    d = json.load(lzma.open(caminho, "rt")); J = d["jogos"]; C = {c: i for i, c in enumerate(d["campos_turno"])}
    N = len(J)
    print("\n## %s (N=%d)" % (arq, N))
    for T in (4, 5, 6, 8):
        f = [sum(1 for t in range(1, T + 1) if not j["turnos"][t - 1][C["drop"]]) for j in J]
        c = collections.Counter(min(x, 3) for x in f)
        p1 = 1 - c[0] / N; p2 = (c[2] + c[3]) / N
        print("  ate T%d: 0 faltas %.1f%% | >=1 falta %.1f%% | >=2 faltas %.1f%% || nas DUAS partidas (independentes): >=1 em ambas %.1f%% | >=2 em ambas %.2f%%" % (
            T, 100 * c[0] / N, 100 * p1, 100 * p2, 100 * p1 * p1, 100 * p2 * p2))
