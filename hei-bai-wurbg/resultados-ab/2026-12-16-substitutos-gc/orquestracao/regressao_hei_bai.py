"""Regressao (Regra #10) do simulador do Hei Bai com as 14 candidatas, os 5 controles e as chaves de motor de 2026-12-16 (TOKEN_BLINK_FIX, MUSE_UNTAP_WINDOWS, PROTECTION_POLICY, CONSTELLATION_ALL_ENTRIES,
ENCH_REDUCTION_GENERIC_ONLY e as chaves novas que vierem depois; `ab_hei_bai.CONJUNTOS_DE_CHAVES`).

Etapas, sementes 5_000_000+i (disjuntas dos lotes de A/B: 6_000_000 e 7_000_000), TURNS = 8, os dois modos:
  atual_depois   -> a lista atual com as chaves ligadas (padrao do arquivo), N=<arg 1> por modo: excecoes + invariantes genericas do `abgen.regressao` (carta acima do baralho; contadores negativos);
  atual_antigo   -> a lista atual com as chaves desligadas (comportamento do snapshot), N=<arg 1> por modo;
  matriz         -> TODA troca (4 cortes x 14 candidatas + 5 controles) com as chaves ligadas, N=<arg 2> por modo. O A/B de N=2.000/10.000 (sem try/except) ja' e' regressao dessas variantes, mas em outras sementes.
Saida: `../resumos/regressao_hei_bai.txt`. Uso: `python3 -I regressao_hei_bai.py [N_atual] [N_matriz]`."""
import os, sys, time
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable] + sys.argv)
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A
import ab_hei_bai as H

NATUAL = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
NMATRIZ = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
SEED0 = 5_000_000
SAIDA = os.path.join(H.ARQ, "resumos", "regressao_hei_bai.txt")
os.makedirs(os.path.dirname(SAIDA), exist_ok=True)


def linha(rot, modo, r):
    return (f"{rot:62s} {modo:12s} partidas ok={r['partidas_ok']} | excecoes={sum(r['excecoes'].values())} {r['excecoes'] or ''} | "
            f"carta acima do baralho={r['carta_acima_do_baralho']} | campos negativos={r['campos_negativos']}")


def main():
    linhas = [f"Regressao Hei Bai (substitutos de Game Changer): sementes {SEED0}+i, {H.TURNS} turnos; atual N={NATUAL}, matriz N={NMATRIZ} por variante e modo",
              "(0 excecoes e 0 'carta acima do baralho'/'campos negativos' esperados; diferente de 0 tem de ser lido a mao)"]
    t0 = time.time()
    for rot, ch in (("lista atual, chaves LIGADAS (padrao do arquivo)", "depois"), ("lista atual, chaves DESLIGADAS (comportamento do snapshot)", "antigo")):
        for modo in H.MODOS:
            r = A.regressao(H.SIM, f"regh_{ch}_{modo}", H.DECK, H.CONJUNTOS_DE_CHAVES[ch], modo, NATUAL, SEED0, H.TURNS, None)
            linhas.append(linha(rot, modo, r))
            print(linhas[-1], f"[{time.time() - t0:.0f}s]", flush=True)
    for corte, cand in H.expande(["matriz"]):
        if corte is None:
            continue
        for modo in H.MODOS:
            r = A.regressao(H.SIM, f"regh_{H.var_id(corte, cand)}_{modo}", H.DECK, H.CONJUNTOS_DE_CHAVES["depois"], modo, NMATRIZ, SEED0, H.TURNS, ((corte, cand),))
            linhas.append(linha(f"{corte} -> {cand}", modo, r))
            print(linhas[-1], f"[{time.time() - t0:.0f}s]", flush=True)
    corpo = linhas[2:]
    tot_exc = sum(1 for l in corpo if "excecoes=0 " not in l)
    acima = sum(1 for l in corpo if "carta acima do baralho=0" not in l)
    linhas.append(f"Linhas com excecoes != 0: {tot_exc} de {len(corpo)}; linhas com 'carta acima do baralho' != 0: {acima} de {len(corpo)}")
    open(SAIDA, "w").write("\n".join(linhas) + "\n")
    print(linhas[-1])


if __name__ == "__main__":
    main()
