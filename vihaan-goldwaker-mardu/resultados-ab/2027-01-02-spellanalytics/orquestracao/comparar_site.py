#!/usr/bin/env python3
"""Mede no simulador do Vihaan, SEM editar `vihaan_goldfish_v1.py` (ganchos por monkeypatch num modulo carregado so' aqui), as mesmas quantidades que o
spellanalytics.com mostra para o deck (2027-01-02): terreno jogado por turno, mana disponivel/gasta, comandante em campo, mulligans, terreno faltando,
terreno em excesso, eficiencia, respostas conjuradas, e um DIAGNOSTICO de cor (o simulador ignora cor de mana, exceto a Mythos of Snapdax).

Uso:  python3 comparar_site.py <variante> <modo> <N> <turnos> <saida.json.xz> [seed_base] [processos]
  variante: atual | pre_wip   (atual = o arquivo vivo; pre_wip = a copia de `codigo/`, commit 21e0315^, sem a politica T1 da Regra 23 que era WIP)
  modo:     std | resil       (std = `simulate_one`; resil = `simulate_one_with_interaction`, com oponente simulado; o laco repete o do arquivo)
As sementes sao seed_base+i (padrao 6000000, a mesma de `run_batch`), pareadas entre variantes.

Cada partida devolve um dicionario pequeno; o arquivo de saida tem a lista toda (bruto, Regra #8). O agregador e' `resumir.py`.
Definicoes (lidas de how-we-test.html do site, arquivadas em referencias-externas/2027-01-02-spellanalytics/):
  mana base  = partidas em que os turnos 1 a 5 passaram sem magia esperando cor ou terreno virado  -> AQUI so' o diagnostico de cor, otimista (ver `cor_*`)
  consistencia = mulligans <= 1 (o 1o e' gratis) E sem land screw (sem terreno pra jogar em 2+ dos 5 primeiros turnos) E sem flood (turno 5-8 que terminou com
                 2+ terrenos na mao e 3+ mana sem uso)
  eficiencia = da mana que voce tinha nos turnos 2 a 6, a fatia que gastou
  interacao  = respostas conjuradas por partida (remocao, wipe, contramagia, protecao)
"""
import importlib.util
import json
import lzma
import os
import random
import re
import sys
import time
from multiprocessing import Pool

HERE = os.path.abspath(os.path.dirname(__file__))
ARQ = os.path.abspath(os.path.join(HERE, ".."))
DECK = os.path.abspath(os.path.join(ARQ, "..", ".."))
REPO = os.path.abspath(os.path.join(DECK, ".."))
SIMS = {
    "atual": os.path.join(DECK, "vihaan_goldfish_v1.py"),
    "pre_wip": os.path.join(ARQ, "codigo", "vihaan_goldfish_v1_ANTES_21e0315.py"),
}
CACHE = os.path.join(REPO, "scryfall-cache", "oracle-cache.json")

# respostas do site: "removal, wipes, counterspells and protection". Lista MINHA (decisao declarada): as 7 remocoes/wipes do simulador + a Teferi's Protection (protecao).
# A Boros Charm (modos: 4 de dano ao jogador / indestrutivel / dupla investida) fica FORA da contagem principal e e' contada a parte.
RESPOSTAS_SIM = {"Path to Exile", "Shoot the Sheriff", "Council's Judgment", "Deadly Derision", "Requisition Raid", "Blasphemous Act", "Mythos of Snapdax"}
PROTECAO = {"Teferi's Protection"}

W = {}


def carrega(variante):
    os.chdir(DECK)
    spec = importlib.util.spec_from_file_location("vihaan_sim_" + variante, SIMS[variante])
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    return m


def pips_de(nome, cache):
    mc = (cache.get(nome) or {}).get("mana_cost") or ""
    return [s for s in re.findall(r"\{([WUBRG])\}", mc)]


def init(variante):
    V = carrega(variante)
    cache = json.load(open(CACHE, encoding="utf-8"))
    W["V"] = V
    W["PIPS"] = {n: pips_de(n, cache) for n in V.CARD_DB}
    W["REC"] = {}
    orig_main, orig_cast = V.main_phase, V.cast_card
    REC = W["REC"]

    def main_hook(state):
        if REC.get("main_turn") != state.turn:
            REC["main_turn"] = state.turn
            REC["avail_tot"] = V.total_mana(state)
            REC["avail_lr"] = V.lands_in_play(state) + V.rocks_mana(state)
            fontes = V.color_sources(state)
            cmd_ok = V.pips_ok(fontes, W["PIPS"][V.COMMANDER]) if W["PIPS"][V.COMMANDER] else True
            REC["cmd_cor_ok"] = bool(cmd_ok)
        return orig_main(state)

    def cast_hook(state, name, from_zone="hand"):
        if name not in V.LAND_NAMES:
            pips = W["PIPS"].get(name, [])
            ok = V.pips_ok(V.color_sources(state), pips) if pips else True
            REC["casts"].append((state.turn, name, bool(ok), from_zone))
        return orig_cast(state, name, from_zone)

    V.main_phase, V.cast_card = main_hook, cast_hook


def joga(args):
    seed, modo, turnos = args
    V, REC = W["V"], W["REC"]
    REC.clear()
    REC["casts"] = []
    rng = random.Random(seed)
    hand, lib, mulls = V.mulligan(rng, library=V.library_with_swap(None))
    if modo == "resil":
        state = V.GameState(hand=hand, library=lib, mulligans=mulls, interaction_rng=random.Random(seed + 999_999))
    else:
        state = V.GameState(hand=hand, library=lib, mulligans=mulls)
    abertura_terrenos = sum(1 for n in hand if n in V.LAND_NAMES)
    linhas = []
    for t in range(turnos):
        ncasts_antes = len(REC["casts"])
        REC.pop("main_turn", None)
        V.play_turn(state, is_first_turn=(t == 0), on_play=True)
        cs = REC["casts"][ncasts_antes:]
        lh = sum(1 for n in state.hand if n in V.LAND_NAMES)
        linhas.append([
            state.turn,
            REC.get("avail_tot", 0), REC.get("avail_lr", 0), state.mana_spent_this_turn,
            sum(1 for n in state.battlefield if n in V.LAND_NAMES), lh, len(state.hand),
            1 if state.lands_played_this_turn >= 1 else 0,
            1 if state.commander_in_play else 0,
            1 if REC.get("cmd_cor_ok") else 0,
            state.cards_drawn_extra, len(cs), sum(1 for c in cs if not c[2]),
            sum(1 for c in cs if c[1] in RESPOSTAS_SIM or c[1] in PROTECAO),
            sum(1 for c in cs if c[1] == "Boros Charm"),
        ])
        if state.revel_condition_met_turn is not None:
            break
        if modo == "resil":
            state.wiped_this_round = False
            for _ in range(V.NUM_OPPONENTS):
                V.try_smart_opponent_turn(state)
    ruins = [c for c in REC["casts"] if not c[2]]
    return {
        "seed": seed, "mull": state.mulligans, "open_lands": abertura_terrenos,
        "revel": state.revel_condition_met_turn, "cmd_cast": state.commander_cast_turn,
        "removal_sim": state.removal_cast_total, "extra_draw": state.cards_drawn_extra,
        "treasures_created": state.treasures_created_total,
        "ruins_por_nome": _conta([c[1] for c in ruins]),
        "cmd_cast_cor_ruim": sum(1 for c in REC["casts"] if c[1] == V.COMMANDER and not c[2]),
        "t1_pol_trocas": getattr(V, "T1_POLICY_CHANGES_ANYWHERE", None),
        "turnos": linhas,
    }


def _conta(xs):
    d = {}
    for x in xs:
        d[x] = d.get(x, 0) + 1
    return d


CAMPOS = ["t", "avail_tot", "avail_lr", "spent", "lands_bf", "lands_hand", "hand", "drop", "cmd_in", "cmd_cor_ok", "extra", "ncasts", "ncor_ruim", "respostas", "boros"]

if __name__ == "__main__":
    variante, modo, N, turnos, saida = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    seed_base = int(sys.argv[6]) if len(sys.argv) > 6 else 6000000
    procs = int(sys.argv[7]) if len(sys.argv) > 7 else 3
    t0 = time.time()
    with Pool(procs, initializer=init, initargs=(variante,)) as pool:
        jogos = pool.map(joga, [(seed_base + i, modo, turnos) for i in range(N)], chunksize=50)
    out = {"variante": variante, "modo": modo, "N": N, "turnos": turnos, "seed_base": seed_base, "campos_turno": CAMPOS,
           "sim": SIMS[variante], "segundos": round(time.time() - t0, 1), "jogos": jogos}
    with lzma.open(saida, "wt", preset=9) as f:
        json.dump(out, f, separators=(",", ":"))
    print("ok", variante, modo, N, turnos, "%.1fs" % (time.time() - t0), saida)
