"""Probabilidade hipergeometrica de ter AS PECAS na mao/campo ate o turno T (sem tutor), para os combos de 2 cartas do Spellbook (Regra 7 de
references/user-standing-rules.md: o calculo continua sendo feito e registrado, mas nao decide mais o Bracket 1-3).
Premissas (marcadas como premissa, nao dado): biblioteca de 99 cartas (comandante na zona de comando), maos de 7 sem mulligan, 1 compra por turno
inclusive no 1o turno (Commander com 3+ jogadores nao pula a compra; CR 103.8a so' pula no 1x1) => cartas vistas ate o turno T = 7 + T.
Uso (da raiz): python3 -I .../orquestracao/prob_combos.py ; escreve resumos/prob_combos.txt
"""
import json, math, os
PASTA = os.path.join(os.getcwd(), "tom-bombadil-wubrg", "resultados-ab", "2026-12-14-comparacao-commandertemplate")
N = 99


def p_todas(k_pecas, vistas):
    """P(todas as k pecas especificas entre `vistas` cartas de N)."""
    return math.comb(N - k_pecas, vistas - k_pecas) / math.comb(N, vistas)


def p_terra_e_algum(vistas, n_parceiros):
    # P(Terra e pelo menos um dos n parceiros) = 1 - P(sem Terra) - P(sem parceiro) + P(sem Terra e sem parceiro)
    sem = lambda k: math.comb(N - k, vistas) / math.comb(N, vistas)
    return 1 - sem(1) - sem(n_parceiros) + sem(1 + n_parceiros)


L = ["PROBABILIDADE de ter as pecas ate o turno T (cartas vistas = 7 + T; sem tutor; sem mana/timing)"]
for T in (4, 6, 8, 10):
    v = 7 + T
    L.append(f"T{T:<2d} (vistas={v}): par especifico de 2 cartas = {100 * p_todas(2, v):5.2f}% | trio especifico = {100 * p_todas(3, v):5.2f}% | Terra + (Estrid | Folly | Yenna) = {100 * p_terra_e_algum(v, 3):5.2f}%")
# sanidade: o calculo em forma fechada tem de bater com a soma direta
assert abs(p_todas(2, 17) - (17 * 16) / (99 * 98)) < 1e-12
for _v in (11, 13, 15, 17):   # confere a forma fechada contra a contagem direta (Terra + j parceiros + o resto)
    direto = sum(math.comb(3, j) * math.comb(N - 4, _v - 1 - j) for j in range(1, 4)) / math.comb(N, _v)
    assert abs(p_terra_e_algum(_v, 3) - direto) < 1e-12, (_v, p_terra_e_algum(_v, 3), direto)
open(os.path.join(PASTA, "resumos", "prob_combos.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
