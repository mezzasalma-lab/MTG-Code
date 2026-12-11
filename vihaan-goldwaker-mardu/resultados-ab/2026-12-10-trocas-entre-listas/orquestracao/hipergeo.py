"""Probabilidade de ter as pecas de cada combo do Commander Spellbook na mao ate o turno T (user-standing-rules.md secao 7).
Cartas vistas N = 7 + T (Commander com 3+ jogadores compra no 1o turno); baralho D = 99 (comandante fora); sem tutor de carta em nenhuma das listas
(varredura 'search your library for' = 0 nas duas). Inclusao-exclusao exata para grupos disjuntos; Monte Carlo (400k, semente fixa) para a uniao de 2 combos.
Uso: python3 -I hipergeo.py"""
import itertools, random
from math import comb
def p_all(grupos, N, D=99):
    sizes = [len(g) for g in grupos]; tot = comb(D, N); res = 0
    for r in range(len(grupos) + 1):
        for sub in itertools.combinations(range(len(grupos)), r):
            res += (-1) ** r * comb(D - sum(sizes[i] for i in sub), N)
    return res / tot
G = lambda *n: list(n)
casos = {
 "NOSSA  Splendor+Tithe+{Procession|Goldspan|Xorn}": [G("S"), G("T"), G("P", "G", "X")],
 "NOSSA  Altar+Mahadi+Revel":                         [G("A"), G("M"), G("R")],
 "DELA+Splendor  Splendor+Tithe+Procession":          [G("S"), G("T"), G("P")],
 "DELA+Splendor+Xorn  Splendor+Tithe+{Procession|Xorn}": [G("S"), G("T"), G("P", "X")],
}
print("cartas vistas N = 7 + T; D=99; sem tutor de carta nas duas listas")
print("%-52s %s" % ("combo", "T6      T8      T10     T12"))
for nome, g in casos.items():
    print("%-52s %s" % (nome, "  ".join("%5.2f%%" % (100 * p_all(g, 7 + T)) for T in (6, 8, 10, 12))))
random.seed(20261210)
def mc(T, n=400000):
    deck = list(range(99)); S, Ti, P, Go, X, A, M, R = range(8); hit = 0
    for _ in range(n):
        h = set(random.sample(deck, 7 + T))
        if (S in h and Ti in h and (P in h or Go in h or X in h)) or (A in h and M in h and R in h): hit += 1
    return hit / n
print("%-52s %s" % ("NOSSA  qualquer um dos 2 grupos (Monte Carlo 400k)", "  ".join("%5.2f%%" % (100 * mc(T)) for T in (6, 8, 10, 12))))
