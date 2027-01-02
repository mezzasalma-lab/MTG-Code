"""Regressao (Regra #10) do simulador da Toph com os registros de candidatas do Mox Opal e o conserto `CAST_LEAVES_ZONE_BEFORE_PAY` (2026-12-16).

Duas etapas, sementes 5_000_000+i (disjuntas dos lotes de A/B: 1_000_000 e 3_000_000), TURNS = 8, os dois modos:
  atual      -> a lista atual (com o Mox Opal), N=20.000 por modo: excecoes + invariantes genericas do `abgen.regressao`
               (carta acima do baralho em alguma zona; contadores negativos);
  candidatas -> CADA variante de `ab_toph.VARIANTES` com carta de entrada (mesma posicao do Mox Opal) e as de sensibilidade (`ROCK_SAC_DRAW` desligada),
               N=<arg 2> por modo. O A/B de N=10.000 (sem try/except) ja' e' uma regressao de 10.000 partidas por variante e modo; esta etapa e' em OUTRAS sementes.
Saida: `../resumos/regressao_toph.txt`. Uso: `python3 -I regressao_toph.py [N_atual] [N_cand]`."""
import os, sys, time
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable] + sys.argv)
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A
import ab_toph as T

NATUAL = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
NCAND = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
SEED0 = 5_000_000
SAIDA = os.path.join(T.ARQ, "resumos", "regressao_toph.txt")
os.makedirs(os.path.dirname(SAIDA), exist_ok=True)


def linha(rot, modo, r):
    return (f"{rot:44s} {modo:12s} partidas ok={r['partidas_ok']} | excecoes={sum(r['excecoes'].values())} {r['excecoes'] or ''} | "
            f"carta acima do baralho={r['carta_acima_do_baralho']} | campos negativos={r['campos_negativos']}")


def main():
    linhas = [f"Regressao Toph (substitutos do Mox Opal): sementes {SEED0}+i, {T.TURNS} turnos; atual N={NATUAL}, candidatas N={NCAND} por variante e modo",
              "(0 excecoes e 0 'carta acima do baralho'/'campos negativos' esperados; diferente de 0 tem de ser lido a mao)"]
    t0 = time.time()
    for modo in T.MODOS:
        r = A.regressao(T.SIM, f"regt_atual_{modo}", T.DECK, {}, modo, NATUAL, SEED0, T.TURNS, None)
        linhas.append(linha("lista atual (Mox Opal)", modo, r))
        print(linhas[-1], f"[{time.time() - t0:.0f}s]", flush=True)
    for var, (entra, fl) in T.VARIANTES.items():
        if entra is None:
            continue
        for modo in T.MODOS:
            extra = ((T.SAI, entra),)
            r = A.regressao(T.SIM, f"regt_{var}_{modo}", T.DECK, fl, modo, NCAND, SEED0, T.TURNS, extra)
            linhas.append(linha(f"{var} ({entra}){' ' + str(fl) if fl else ''}", modo, r))
            print(linhas[-1], f"[{time.time() - t0:.0f}s]", flush=True)
    tot_exc = sum(1 for l in linhas if "excecoes=0 " not in l and "excecoes=" in l)
    linhas.append(f"Linhas com excecoes != 0: {tot_exc} de {len(linhas) - 2}")
    open(SAIDA, "w").write("\n".join(linhas) + "\n")
    print(linhas[-1])


if __name__ == "__main__":
    main()
