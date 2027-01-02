"""Regressao (Regra #10) do simulador do Hei Bai (2026-12-17: Daydream no lugar da Teferi's Protection; motor com as 7 chaves novas de blink) com as 14 chaves (`ab_hei_bai.CONJUNTOS_DE_CHAVES`).

Etapas, sementes 5_000_000+i (disjuntas dos lotes de A/B: 7_100_000), TURNS = 8, os dois modos:
  atual_depois     -> a lista atual com as 14 chaves ligadas (padrao do arquivo), N=<arg 1> por modo: excecoes + invariantes genericas do `abgen.regressao` (carta acima do baralho; contadores negativos);
  atual_motor_1216 -> a lista atual com as 7 chaves novas desligadas (comportamento do snapshot a44b5d9), N=<arg 1> por modo;
  sensibilidades   -> a lista atual em cada um dos 11 conjuntos de chaves de sensibilidade (uma chave por vez desligada, politicas alternativas), N=<arg 3> por modo;
  matriz           -> as 13 trocas do slot da Teferi's (spec `teferis`) + os 4 controles de corte, com as chaves ligadas, N=<arg 2> por modo. O A/B de N=10.000 (sem try/except) ja' e' regressao dessas variantes.
Saida: `../resumos/regressao_hei_bai.txt`. Uso: `python3 -I regressao_hei_bai.py [N_atual] [N_matriz] [N_sens]`."""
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
NSENS = int(sys.argv[3]) if len(sys.argv) > 3 else 2000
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
    for rot, ch in (("lista atual, 14 chaves LIGADAS (padrao do arquivo)", "depois"), ("lista atual, 7 chaves novas DESLIGADAS (comportamento do snapshot a44b5d9)", "motor_1216")):
        for modo in H.MODOS:
            r = A.regressao(H.SIM, f"regh_{ch}_{modo}", H.DECK, H.CONJUNTOS_DE_CHAVES[ch], modo, NATUAL, SEED0, H.TURNS, None)
            linhas.append(linha(rot, modo, r))
            print(linhas[-1], f"[{time.time() - t0:.0f}s]", flush=True)
    for ch in [c for c in H.CONJUNTOS_DE_CHAVES if c not in ("depois", "motor_1216")]:
        for modo in H.MODOS:
            r = A.regressao(H.SIM, f"regh_sens_{ch}_{modo}", H.DECK, H.CONJUNTOS_DE_CHAVES[ch], modo, NSENS, SEED0, H.TURNS, None)
            linhas.append(linha(f"lista atual, conjunto `{ch}` (N={NSENS})", modo, r))
            print(linhas[-1], f"[{time.time() - t0:.0f}s]", flush=True)
    for corte, cand in H.expande(["teferis", "controles"]):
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
