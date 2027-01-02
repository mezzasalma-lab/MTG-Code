"""Analitico (sem simulador): quanto uma 11a fonte de Empower Jace muda a chance de VER ao menos uma fonte ate o turno T (2026-12-18, Tam). Premissas declaradas:
 - biblioteca de 99 cartas (a comandante fica na zona de comando; a lista atual tem 99);
 - cartas vistas ate o turno T = 7 (mao inicial) + T compras (Commander com 3+ jogadores NAO pula a compra do 1o turno, CR 103.8a; o simulador usa FIRST_TURN_SKIPS_DRAW=False);
 - sem mulligan, sem compra extra, sem tutor: e' o piso analitico da chance de ver a carta, NAO a chance de conjura-la (cor, mana, turno em que cabe).
 - fontes na lista atual: k = 10 (8 'Way of the ...' com 'empower Jace', Sanctum Lurker, Overwrite the Multiverse; contagem lida de `enumera_condicoes.txt`, script de enumeracao no oraculo).
P(ver >= 1 fonte em n cartas) = 1 - C(99-k, n) / C(99, n)."""
import math, os

def p_ver(k, n, N=99):
    return 1 - math.comb(N - k, n) / math.comb(N, n)

linhas = ["Chance de VER ao menos uma fonte de Empower Jace ate o turno T (7 cartas da mao inicial + T compras; biblioteca de 99; sem mulligan; piso analitico)", "",
          f"{'T':>3} {'cartas':>7} {'k=10 (atual)':>14} {'k=11 (+1 fonte)':>16} {'ganho (pontos)':>16} {'k=12 (+2)':>10}"]
for T in range(1, 9):
    n = 7 + T
    a, b, c = p_ver(10, n), p_ver(11, n), p_ver(12, n)
    linhas.append(f"{T:>3} {n:>7} {100*a:>13.2f}% {100*b:>15.2f}% {100*(b-a):>15.2f} {100*c:>9.2f}%")
txt = "\n".join(linhas)
print(txt)
AQUI = os.path.dirname(os.path.abspath(__file__))
open(os.path.join(AQUI, "..", "resumos", "hipergeometrica.txt"), "w").write(txt + "\n")
