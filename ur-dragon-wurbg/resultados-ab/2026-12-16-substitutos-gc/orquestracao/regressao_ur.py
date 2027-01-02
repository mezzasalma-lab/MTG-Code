"""Regressao (Regra #10) do simulador do Ur-Dragon com os registros de candidatas do Ancient Tomb (2026-12-16).

Duas etapas, sementes 5_000_000+i (disjuntas dos lotes de A/B: 1_000_000 e 3_000_000), TURNS = 8, os dois modos:
  atual  -> a lista atual (com o Ancient Tomb), N=20.000 por modo: excecoes + invariantes genericas do `abgen.regressao`
            (carta acima do baralho em alguma zona; contadores negativos);
  candidatas -> CADA variante de `ab_ur.VARIANTES` (candidata no lugar do Ancient Tomb, mesma posicao; chaves de sensibilidade do
            Maelstrom incluidas), N=2.000 por modo, para exercitar o codigo novo de cada candidata em sementes que o A/B nao usou.
Saida: `../resumos/regressao_ur.txt` (e o mesmo na tela). Uso: `python3 -I regressao_ur.py [N_atual] [N_cand]`.
Os `-I` e o `PYTHONHASHSEED=0` seguem a convencao do `driver.py` das outras rodadas."""
import os, sys, time
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable] + sys.argv)
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A
import ab_ur as U

NATUAL = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
NCAND = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
SEED0 = 5_000_000
SAIDA = os.path.join(U.ARQ, "resumos", "regressao_ur.txt")
os.makedirs(os.path.dirname(SAIDA), exist_ok=True)


def linha(rot, modo, r):
    return (f"{rot:44s} {modo:12s} partidas ok={r['partidas_ok']} | excecoes={sum(r['excecoes'].values())} {r['excecoes'] or ''} | "
            f"carta acima do baralho={r['carta_acima_do_baralho']} | campos negativos={r['campos_negativos']}")


def main():
    linhas = [f"Regressao Ur-Dragon (substitutos do Ancient Tomb): sementes {SEED0}+i, {U.TURNS} turnos; atual N={NATUAL}, candidatas N={NCAND} por variante e modo",
              "(0 excecoes e 0 'carta acima do baralho'/'campos negativos' esperados; um 'campos negativos' ou 'acima do baralho' diferente de 0 tem de ser lido a mao)"]
    t0 = time.time()
    for modo in U.MODOS:
        r = A.regressao(U.SIM, f"reg_atual_{modo}", U.DECK, {}, modo, NATUAL, SEED0, U.TURNS, None)
        linhas.append(linha("lista atual (Ancient Tomb)", modo, r))
        print(linhas[-1], f"[{time.time() - t0:.0f}s]", flush=True)
    for var, (entra, fl) in U.VARIANTES.items():
        if entra is None:
            continue
        for modo in U.MODOS:
            extra = ((U.SAI, entra),)
            r = A.regressao(U.SIM, f"reg_{var}_{modo}", U.DECK, fl, modo, NCAND, SEED0, U.TURNS, extra)
            linhas.append(linha(f"{var} ({entra}){' ' + str(fl) if fl else ''}", modo, r))
            print(linhas[-1], f"[{time.time() - t0:.0f}s]", flush=True)
    tot_exc = sum(1 for l in linhas if "excecoes=0 " not in l and "excecoes=" in l)
    linhas.append(f"Linhas com excecoes != 0: {tot_exc} de {len(linhas) - 2}")
    open(SAIDA, "w").write("\n".join(linhas) + "\n")
    print(linhas[-1])


if __name__ == "__main__":
    main()
