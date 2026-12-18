"""Bit-identidade: o harness SEM nenhuma chave (base: swap=None, chave da Raid DESLIGADA, sem cor, sem politica) deixa o estado final de cada partida IDENTICO ao do simulador de ANTES desta rodada
(`codigo/vihaan_goldfish_v1_ANTES_4fcf97c.py`, o commit anterior, carregado cru, sem nenhum patch). Prova DUAS coisas: o arquivo vivo com a chave desligada e' bit-identico ao anterior, e a carta
nova/os wrappers sao inertes quando nao ativados. 20.000 sementes x 2 modos (padrao e resiliencia), impressao digital de TODOS os campos do GameState (menos o objeto `interaction_rng`, cujo repr tem endereco). Prova que a carta nova e os
wrappers sao inertes quando nao ativados (CLAUDE.md, Regra #1: bit-identidade com a chave desligada).
Uso: python3 -I bitident.py [N]"""
import os
import sys
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unm_common as C

N = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
SEED0 = 5_000_000


def job(modo):
    cru = C.carrega("unm_bi_cru_%s" % modo, C.ANTES)
    V, REC, zera = C.monta("unm_bi_h_%s" % modo, {})
    f_cru = cru.simulate_one if modo == "padrao" else cru.simulate_one_with_interaction
    f_h = V.simulate_one if modo == "padrao" else V.simulate_one_with_interaction
    dif = []
    for sd in range(SEED0, SEED0 + N):
        zera()
        if C.impressao(f_cru(sd, 8)) != C.impressao(f_h(sd, 8)):
            dif.append(sd)
    return modo, dif


if __name__ == "__main__":
    with Pool(2) as p:
        for modo, dif in p.map(job, ["padrao", "resiliencia"]):
            print("%-12s %d/%d partidas identicas (campos do GameState inteiros) | divergentes: %s" % (modo, N - len(dif), N, dif[:10]))
            assert not dif, modo
