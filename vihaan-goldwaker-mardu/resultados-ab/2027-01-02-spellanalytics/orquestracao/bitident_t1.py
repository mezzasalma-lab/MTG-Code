#!/usr/bin/env python3
"""Confere se o simulador ATUAL com `T1_TAPPED_LAND_FIRST = False` e' bit a bit o `pre_wip` (commit 21e0315^), e quantas partidas a chave ligada muda.
Impressao digital por partida = tupla de contadores finais de `simulate_one` (8 turnos). Uso: python3 -I bitident_t1.py [N]"""
import importlib.util, os, sys
HERE = os.path.abspath(os.path.dirname(__file__)); ARQ = os.path.abspath(os.path.join(HERE, ".."))
DECK = os.path.abspath(os.path.join(ARQ, "..", ".."))
def carrega(nome, caminho):
    os.chdir(DECK)
    s = importlib.util.spec_from_file_location(nome, caminho); m = importlib.util.module_from_spec(s); sys.modules[nome] = m; s.loader.exec_module(m); return m
def fp(s):
    return (s.mulligans, s.commander_cast_turn, s.treasures_created_total, s.treasures, s.creature_deaths_total, s.drain_damage_total, s.cards_drawn_extra,
            s.revel_condition_met_turn, len(s.battlefield), len(s.hand), len(s.library), s.removal_cast_total, s.tapped_land_first_plays_total, s.tapped_land_skipped_for_play_total)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
A = carrega("v_atual", os.path.join(DECK, "vihaan_goldfish_v1.py"))
P = carrega("v_pre", os.path.join(ARQ, "codigo", "vihaan_goldfish_v1_ANTES_21e0315.py"))
res = {}
for modo in ("std", "resil"):
    f = (lambda V, i: V.simulate_one(6000000 + i, turns=8)) if modo == "std" else (lambda V, i: V.simulate_one_with_interaction(6000000 + i, turns=8))
    A.T1_TAPPED_LAND_FIRST = False
    off = [fp(f(A, i)) for i in range(N)]
    pre = [fp(f(P, i)) for i in range(N)]
    A.T1_TAPPED_LAND_FIRST = True
    on = [fp(f(A, i)) for i in range(N)]
    res[modo] = (sum(1 for a, b in zip(off, pre) if a != b), sum(1 for a, b in zip(on, pre) if a != b))
    print("modo %-5s N=%d | chave DESLIGADA vs pre_wip: %d partidas diferentes | chave LIGADA (padrao do arquivo) vs pre_wip: %d partidas diferentes (%.1f%%)" % (modo, N, res[modo][0], res[modo][1], 100 * res[modo][1] / N))
