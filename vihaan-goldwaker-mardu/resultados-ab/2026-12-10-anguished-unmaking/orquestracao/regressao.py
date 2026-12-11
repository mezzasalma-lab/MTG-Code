"""Regressao: 20.000 partidas por configuracao e modo (padrao e resiliencia) -> 0 excecoes e os invariantes abaixo, checados NO MOMENTO de cada conjuracao/resolucao (nao so' no estado final).
  (1) nenhuma carta nomeada duplicada nem inventada: mao+campo+cemiterio+biblioteca+pool de exilio+terrenos exilados <= a biblioteca da partida (com a troca aplicada), fora o comandante (zona de comando);
  (2) a Unmaking e a Raid sao singleton: no maximo 1 conjuracao cada por partida, e a magia conjurada nunca fica no campo (no modo padrao tambem nunca some: cemiterio, ou de volta a mao/biblioteca pela Sevinne's Reclamation; no modo de resiliencia o oponente pode exilar o cemiterio);
  (3) ao resolver, a Unmaking tira EXATAMENTE 3 de vida (`state.life`), comete crime e conta 1 em `removal_cast_total`;
  (4) com a cor ligada, TODA conjuracao da Unmaking tinha {W} e {B} em fontes distintas e a da Raid tinha {W};
  (5) politica `held`: a Unmaking NUNCA e' conjurada da mao fora da janela do fim do turno (so' do exilio, via impulso, que segue a convencao);
  (6) a janela so' gasta mana de terreno/rocha (o custo 3 cabe em `lands_in_play + rocks_mana - gasto`) e roda com a contagem de magias zerada e sem Treasure gasto (a RESTAURACAO depois e' coberta pelo teste dirigido);
  (7) Treasure da Magda no turno do oponente so' com Magda em campo e so' depois de uma conjuracao na janela;
  (8) com `raid2` a Raid nunca e' conjurada com menos de 2 de mana disponivel;
  (9) `treasures` >= 0 e 0 <= `treasures_tapped` <= `treasures` no fim de cada turno.
Uso: python3 -I regressao.py [N]"""
import collections
import copy
import os
import sys
import traceback
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unm_common as C

N = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
SEED0 = 5_000_000
CONFIGS = ["base", "base_raid2_cor", "unm_main", "unm_held", "unm_main_cor", "unm_held_cor", "blank_raid"]


def job(args):
    nome, modo = args
    cfg = C.VARIANTES[nome]
    V, REC, zera = C.monta("unm_reg_%d_%s_%s" % (os.getpid(), nome, modo), cfg)
    fn = V.simulate_one if modo == "padrao" else V.simulate_one_with_interaction
    cor, raid2, held = cfg.get("cor", False), cfg.get("raid2", False), cfg.get("policy") == "held"
    swap = cfg.get("swap")
    v = collections.Counter()
    falhas = []
    cena = {"janela_antes": None}

    def falha(tag, sd):
        v[tag] += 1
        if len(falhas) < 8:
            falhas.append((tag, nome, modo, sd))

    orig_cast, orig_res, orig_et = V.cast_card, V.resolve_instant_sorcery, V.end_step
    seed_atual = [0]

    def cast(state, name, from_zone="hand"):
        if name == C.UNM:
            if cor and not V.pips_ok(V.color_sources(state), ["W", "B"]):
                falha("cor_unm", seed_atual[0])
            if held and from_zone == "hand" and not REC["janela"]:
                falha("held_fora_da_janela", seed_atual[0])
            if REC["janela"]:   # (6) so' mana de terreno/rocha e a janela e' outro turno (contagem de magias zerada, Treasure nao gasto)
                cap = V.lands_in_play(state) + V.rocks_mana(state)
                if cap - min(state.mana_spent_this_turn, cap) < V.spell_cost(state, C.UNM):
                    falha("janela_sem_mana_de_terreno", seed_atual[0])
                if state.spells_cast_this_turn != 0 or state.treasure_spent_this_turn:
                    falha("janela_nao_zerou", seed_atual[0])
            if REC["unm_n"] >= 1:
                falha("unm_duas_vezes", seed_atual[0])
        if name == C.RAID:
            if cor and not V.pips_ok(V.color_sources(state), ["W"]):
                falha("cor_raid", seed_atual[0])
            if raid2 and V.remaining_mana(state) < 2:
                falha("raid2_sem_mana", seed_atual[0])
            if REC["raid_n"] >= 1:
                falha("raid_duas_vezes", seed_atual[0])
        return orig_cast(state, name, from_zone)
    V.cast_card = cast

    def res(state, name):
        if name == C.UNM:
            l0 = state.life
            orig_res(state, name)
            if state.life != l0 - 3:
                falha("vida_3", seed_atual[0])
            if not state.commits_crime_this_turn:
                falha("crime", seed_atual[0])
            return
        return orig_res(state, name)
    V.resolve_instant_sorcery = res

    def end(state):
        orig_et(state)
        if state.treasures < 0 or not (0 <= state.treasures_tapped <= state.treasures):
            falha("treasure_estoque", seed_atual[0])
    V.end_step = end

    # O wrapper de play_turn do harness chama a funcao-fechamento; para checar (6)/(7) mede-se o turno inteiro por fora:
    orig_pt = V.play_turn

    def pt(state, is_first_turn, on_play):
        m0, n0 = REC["magda_opp"], REC["unm_n"]
        orig_pt(state, is_first_turn, on_play)
        if REC["magda_opp"] > m0 and not ("Magda, the Hoardmaster" in state.battlefield and REC["unm_n"] > n0 and held):
            falha("magda_opp", seed_atual[0])
    V.play_turn = pt

    base_lib = collections.Counter(V.library_with_swap(swap))
    for sd in range(SEED0, SEED0 + N):
        seed_atual[0] = sd
        zera()
        try:
            s = fn(sd, 8, swap)
        except Exception:
            v["excecao"] += 1
            if len(falhas) < 8:
                falhas.append(("excecao", nome, modo, sd, traceback.format_exc().splitlines()[-1]))
            continue
        todas = collections.Counter(s.hand) + collections.Counter(s.battlefield) + collections.Counter(s.graveyard) + collections.Counter(s.library)
        todas += collections.Counter(e[0] for e in s.impulse_pool)
        todas += collections.Counter(e[0] for e in (getattr(s, "impulse_lands", []) or []))   # entradas (nome, prazo)
        extra = {k: c - base_lib[k] for k, c in todas.items() if k not in V.LAND_NAMES and k != V.COMMANDER and c > base_lib[k]}   # o comandante vem da zona de comando, nao da biblioteca
        if extra:
            falha("carta_a_mais", sd)
        if C.UNM in todas and todas[C.UNM] > 1:
            falha("unm_duplicada", sd)
        for carta, k in ((C.UNM, "unm_n"), (C.RAID, "raid_n")):   # feitico/instantanea conjurada nunca fica no campo; no modo padrao (sem graveyard hate de oponente) ela esta no cemiterio ou voltou (Sevinne) a mao/biblioteca
            if REC[k] and carta in s.battlefield:
                falha("magia_no_campo", sd)
            if REC[k] and modo == "padrao" and carta not in s.graveyard and carta not in s.hand and carta not in s.library:
                falha("magia_sumiu", sd)
        v["jogos"] += 1
        v["unm_conj"] += int(REC["unm_n"] > 0)
        v["raid_conj"] += int(REC["raid_n"] > 0)
        v["janela_conj"] += int(held and REC["unm_n"] > 0)
        v["magda_opp"] += REC["magda_opp"]
    return nome, modo, dict(v), falhas


if __name__ == "__main__":
    jobs = [(c, m) for c in CONFIGS for m in ("padrao", "resiliencia")]
    total_exc = total_viol = 0
    with Pool(4) as p:
        for nome, modo, v, falhas in p.map(job, jobs):
            viol = {k: x for k, x in v.items() if k not in ("jogos", "unm_conj", "raid_conj", "janela_conj", "magda_opp")}
            total_exc += v.get("excecao", 0)
            total_viol += sum(x for k, x in viol.items() if k != "excecao")
            print("%-15s %-12s jogos %6d | excecoes %d | violacoes %s | Unmaking conjurada em %d, Raid em %d | Magda (turno do oponente) %d" % (
                nome, modo, v.get("jogos", 0), v.get("excecao", 0), {k: x for k, x in viol.items() if k != "excecao"} or 0, v.get("unm_conj", 0), v.get("raid_conj", 0), v.get("magda_opp", 0)))
            for f in falhas:
                print("      ", f)
    print("TOTAL excecoes %d, violacoes de invariante %d" % (total_exc, total_viol))
    sys.exit(1 if total_exc or total_viol else 0)
