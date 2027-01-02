#!/usr/bin/env python3
"""Mede no simulador do Megatron, SEM editar `megatron_goldfish_v1.py` (ganchos por monkeypatch num modulo carregado so' aqui), o que o usuario descreveu na
mesa real em 2027-01-02 ("falta de mana, muitas cartas na mao e pouco land drop"): mulligans, terrenos na mao de abertura, terreno jogado por turno, terrenos em campo,
terrenos na mao, tamanho da mao no fim do turno, mana disponivel/gasta e comandante.

Uso:  python3 -s medir_terrenos.py <variante> <modo> <N> <turnos> <saida.json.xz> [seed_base] [processos] [regra_de_mao]
  variante: atual | pre_wip   (atual = o arquivo vivo; pre_wip = a copia de `codigo/`, commit 21e0315^, sem a politica T1 da Regra 23 que era WIP)
  modo:     std | resil       (std = `simulate_one`; resil = `simulate_one_with_interaction`, com oponente simulado; os laços repetem os do arquivo)
  regra_de_mao: padrao (a do arquivo: >=3 terrenos, ou 2 + rock barato) | dois_terrenos (mantem qualquer mao com >=2 terrenos) | sempre (nunca da mulligan)
                So' troca `should_keep` no modulo carregado aqui (o arquivo do simulador nao e' editado); serve pra medir o quanto o resultado depende de COMO o piloto decide o mulligan.
As sementes sao seed_base+i (padrao 3000000, a mesma de `run_batch` da rodada de 2026-10-03), pareadas entre variantes.
"""
import importlib.util
import json
import lzma
import os
import random
import sys
import time
from multiprocessing import Pool

HERE = os.path.abspath(os.path.dirname(__file__))
ARQ = os.path.abspath(os.path.join(HERE, ".."))
DECK = os.path.abspath(os.path.join(ARQ, "..", ".."))
SIMS = {
    "atual": os.path.join(DECK, "megatron_goldfish_v1.py"),
    "pre_wip": os.path.join(ARQ, "codigo", "megatron_goldfish_v1_ANTES_21e0315.py"),
}
W = {}


def carrega(variante):
    os.chdir(DECK)
    spec = importlib.util.spec_from_file_location("megatron_sim_" + variante, SIMS[variante])
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    return m


def init(variante, regra_de_mao="padrao"):
    M = carrega(variante)
    if regra_de_mao == "dois_terrenos":
        M.should_keep = lambda hand: sum(1 for n in hand if n in M.LAND_NAMES) >= 2
    elif regra_de_mao == "sempre":
        M.should_keep = lambda hand: True
    elif regra_de_mao != "padrao":
        raise SystemExit("regra_de_mao desconhecida: " + regra_de_mao)
    W["M"] = M
    W["REC"] = {}
    REC = W["REC"]
    orig_main, orig_cast, orig_land = M.main_phase, M.cast_card, M.play_land

    def land_hook(state):
        # terrenos na mao ANTES de o piloto escolher (depois da compra do turno): "havia terreno pra jogar?"
        if REC.get("land_turn") != state.turn:
            REC["land_turn"] = state.turn
            REC["lands_hand_before"] = sum(1 for n in state.hand if n in M.LAND_NAMES)
        return orig_land(state)

    def main_hook(state):
        if REC.get("main_turn") != state.turn:
            REC["main_turn"] = state.turn
            REC["avail_tot"] = M.total_mana(state)
        return orig_main(state)

    def cast_hook(state, name, *a, **k):
        if name not in M.LAND_NAMES:
            REC["casts"].append((state.turn, name))
        return orig_cast(state, name, *a, **k)

    M.play_land, M.main_phase, M.cast_card = land_hook, main_hook, cast_hook


def joga(args):
    seed, modo, turnos = args
    M, REC = W["M"], W["REC"]
    REC.clear()
    REC["casts"] = []
    rng = random.Random(seed)
    hand, lib, mulls = M.mulligan(rng)
    if modo == "resil":
        state = M.GameState(hand=hand, library=lib, mulligans=mulls, rng=rng, interaction_rng=random.Random(seed + 999_999))
    else:
        state = M.GameState(hand=hand, library=lib, mulligans=mulls, rng=rng)
    abertura_terrenos = sum(1 for n in hand if n in M.LAND_NAMES)
    abertura_rocks = sum(1 for n in hand if n in M.MULLIGAN_KEEPERS)
    linhas = []

    def um_turno(is_first):
        nc0 = len(REC["casts"])
        REC.pop("main_turn", None)
        REC.pop("land_turn", None)
        REC["lands_hand_before"] = 0
        M.play_turn(state, is_first_turn=is_first, on_play=True)
        cs = REC["casts"][nc0:]
        lh = sum(1 for n in state.hand if n in M.LAND_NAMES)
        linhas.append([
            state.turn, REC.get("avail_tot", 0), state.mana_spent_this_turn,
            sum(1 for n in state.battlefield if n in M.LAND_NAMES), lh, len(state.hand),
            1 if state.lands_played_this_turn >= 1 else 0,
            REC.get("lands_hand_before", 0),
            1 if state.commander_in_play else 0,
            state.cards_drawn_extra, len(cs),
        ])
        if modo == "resil":
            state.wiped_this_round = False
            for _ in range(M.NUM_OPPONENTS):
                M.try_smart_opponent_turn(state)

    # mesmo laco de `simulate_one` / `simulate_one_with_interaction` (turno extra conta como turno jogado)
    jogados, primeiro = 0, True
    while jogados < turnos:
        um_turno(primeiro)
        primeiro = False
        jogados += 1
        if state.extra_turns_pending > 0:
            state.extra_turns_pending -= 1
            um_turno(False)
            jogados += 1
    return {"seed": seed, "mull": state.mulligans, "open_lands": abertura_terrenos, "open_rocks": abertura_rocks,
            "cmd_cast": state.commander_cast_turn, "extra_draw": state.cards_drawn_extra,
            "t1_pol_trocas": getattr(M, "T1_POLICY_CHANGES_ANYWHERE", None), "turnos": linhas}


CAMPOS = ["t", "avail_tot", "spent", "lands_bf", "lands_hand", "hand", "drop", "lands_hand_before_play", "cmd_in", "extra", "ncasts"]

if __name__ == "__main__":
    variante, modo, N, turnos, saida = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    seed_base = int(sys.argv[6]) if len(sys.argv) > 6 else 3000000
    procs = int(sys.argv[7]) if len(sys.argv) > 7 else 3
    regra = sys.argv[8] if len(sys.argv) > 8 else "padrao"
    t0 = time.time()
    with Pool(procs, initializer=init, initargs=(variante, regra)) as pool:
        jogos = pool.map(joga, [(seed_base + i, modo, turnos) for i in range(N)], chunksize=50)
    out = {"variante": variante, "regra_de_mao": regra, "modo": modo, "N": N, "turnos": turnos, "seed_base": seed_base, "campos_turno": CAMPOS,
           "sim": SIMS[variante], "segundos": round(time.time() - t0, 1), "jogos": jogos}
    with lzma.open(saida, "wt", preset=9) as f:
        json.dump(out, f, separators=(",", ":"))
    print("ok", variante, modo, N, turnos, "%.1fs" % (time.time() - t0), saida)
