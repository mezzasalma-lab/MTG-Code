"""Regressao (Regra #10) do simulador da Prismatic Bridge com os registros de candidatas da Mana Drain (2026-12-16).

Duas etapas, sementes 5_000_000+i (disjuntas dos lotes de A/B: 3M/6M + seed0), TURNS = 10, os dois modos:
  atual      -> a lista atual (com a Mana Drain), N=20.000 por modo: excecoes + invariantes genericas do `abgen.regressao`
               (carta acima do baralho em alguma zona; contadores negativos; so' o modo `resiliencia` devolve um GameState, o padrao devolve dict);
  candidatas -> CADA variante de `ab_pb.VARIANTES` com carta de entrada (mesma posicao da Mana Drain), mais a variante so' de chave
               (`mana_drain_sem_bonus_de_mana`), N=<arg 2> por modo. O A/B de N=10.000 (sem try/except) ja' e' uma regressao de 10.000 partidas por
               variante e modo; esta etapa e' em OUTRAS sementes.
`simulate_one(seed, turns, with_greater_auramancy, swap)` e `simulate_one_with_interaction(seed, turns, with_greater_auramancy, attack_profile, swap)`:
o `swap` vai por posicao em `extra` (padrao: (False, swap); resiliencia: (False, "mixed", swap)).
Saida: `../resumos/regressao_pb.txt`. Uso: `python3 -I regressao_pb.py [N_atual] [N_cand]`."""
import os, sys, time
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable] + sys.argv)
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A
import ab_pb as P

NATUAL = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
NCAND = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
SEED0 = 5_000_000
SAIDA = os.path.join(P.ARQ, "resumos", "regressao_pb.txt")
os.makedirs(os.path.dirname(SAIDA), exist_ok=True)


def extra_de(modo, entra):
    sw = (P.SAI, entra) if entra else None
    return (False, sw) if modo == "padrao" else (False, "mixed", sw)


def linha(rot, modo, r):
    return (f"{rot:44s} {modo:12s} partidas ok={r['partidas_ok']} | excecoes={sum(r['excecoes'].values())} {r['excecoes'] or ''} | "
            f"carta acima do baralho={r['carta_acima_do_baralho']} | campos negativos={r['campos_negativos']}")


def main():
    linhas = [f"Regressao Prismatic Bridge (substitutos da Mana Drain): sementes {SEED0}+i, {P.TURNS} turnos; atual N={NATUAL}, candidatas N={NCAND} por variante e modo",
              "(0 excecoes esperadas; 'carta acima do baralho'/'campos negativos' so' sao checados no modo resiliencia (GameState); diferente de 0 tem de ser lido a mao)"]
    t0 = time.time()
    for modo in P.MODOS:
        r = A.regressao(P.SIM, f"regpb_atual_{modo}", P.DECK, {}, modo, NATUAL, SEED0, P.TURNS, extra_de(modo, None))
        linhas.append(linha("lista atual (Mana Drain)", modo, r))
        print(linhas[-1], f"[{time.time() - t0:.0f}s]", flush=True)
    for var, (entra, fl) in P.VARIANTES.items():
        if var == "base":
            continue
        for modo in P.MODOS:
            r = A.regressao(P.SIM, f"regpb_{var}_{modo}", P.DECK, fl, modo, NCAND, SEED0, P.TURNS, extra_de(modo, entra))
            linhas.append(linha(f"{var} ({entra}){' ' + str(fl) if fl else ''}", modo, r))
            print(linhas[-1], f"[{time.time() - t0:.0f}s]", flush=True)
    tot_exc = sum(1 for l in linhas if "excecoes=0 " not in l and "excecoes=" in l)
    linhas.append(f"Linhas com excecoes != 0: {tot_exc} de {len(linhas) - 2}")
    open(SAIDA, "w").write("\n".join(linhas) + "\n")
    print(linhas[-1])


if __name__ == "__main__":
    main()
