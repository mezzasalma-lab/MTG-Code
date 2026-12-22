"""Confere que embrulhar `play_turn` (so' leitura) nao muda NADA no jogo: impressao digital do resultado inteiro (sem os campos `base_mana_T*`), com e sem o embrulho, N sementes x 2 modos x
as variantes pedidas. Saida: numero de partidas divergentes (tem de ser 0) e o numero de partidas em que o campo novo foi gravado (tem de ser > 0, senao a conferencia e' vacua)."""
import os, sys
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable] + sys.argv)
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A, ab_ur as U
N = int(sys.argv[1]); variantes = sys.argv[2:] or ["base"]
ign = tuple(f"base_mana_T{t}" for t in (3, 4, 5, 6))
tot = div = com_campo = 0
for var in variantes:
    entra, flags = U.VARIANTES[var]
    for modo in U.MODOS:
        m1 = A.carrega(U.SIM, "i1", U.DECK); m2 = A.carrega(U.SIM, "i2", U.DECK)
        for k, v in flags.items():
            setattr(m1, k, v); setattr(m2, k, v)
        U.instrumenta(m2)
        extra = ((U.SAI, entra),) if entra else None
        for sd in range(7_000_000, 7_000_000 + N):
            a = A.chama(m1, modo, sd, 8, extra); b = A.chama(m2, modo, sd, 8, extra)
            tot += 1
            if A.impressao(a, ign) != A.impressao(b, ign):
                div += 1
            if hasattr(b, "base_mana_T4"):
                com_campo += 1
print(f"partidas={tot} divergentes={div} com_campo_gravado={com_campo}")
