"""
Testes dirigidos das candidatas a substituir a Mana Drain no simulador da Prismatic Bridge
(pedido de 2026-12-16). Cada teste monta um estado minimo e chama a funcao REAL do simulador;
nenhuma candidata esta na `lista.md` (entram so' via `swap` no A/B).

Rodar (de dentro de prismatic-bridge-wurbg/): python3 test_candidatas_mana_drain.py
"""
import json
import random
import traceback

import prismatic_bridge_goldfish_v1 as pb
from test_prismatic_bridge_goldfish import fresh, pw, creature, res_state, opp, FILLER

CACHE = json.load(open("../scryfall-cache/oracle-cache.json", encoding="utf-8"))
COUNTERS = ["Arcane Denial", "An Offer You Can't Refuse", "Negate", "Disallow", "Force of Negation", "Counterflux",
            "Pact of Negation"]
ALL_CANDS = COUNTERS + ["Heroic Intervention", "Fellwar Stone"]


def removal_round(s, held=None, hand=None):
    if held is not None:
        s.mana_held_back = held
    if hand is not None:
        s.hand = list(hand)
    pw(s, "Teferi, Hero of Dominaria", 6)
    return pb.try_smart_opponent_removal(s, [], opp_index=0)


# ---------------------------------------------------------------------------
# Registro (oraculo do cache = fonte)
# ---------------------------------------------------------------------------

def test_registered_cards_match_oracle_cache():
    for n in ALL_CANDS:
        e = CACHE[n]
        c = pb.CARD_DB[n]
        assert c.mv == int(e["cmc"]), (n, c.mv, e["cmc"])
        assert c.type == e["type_line"].split()[0], (n, c.type, e["type_line"])
        want = set(e["colors"])
        assert c.colors == want, (n, c.colors, want)
        assert not e.get("game_changer") and n not in pb.build_decklist(False)


def test_swap_keeps_position_and_count():
    base = pb.build_decklist(False)
    for n in ALL_CANDS + ["Control Dead Card"]:
        new = pb.apply_swaps(base, ("Mana Drain", n))
        a, b = base.splitlines(), new.splitlines()
        assert len(a) == len(b)
        diff = [i for i in range(len(a)) if a[i] != b[i]]
        assert len(diff) == 1 and a[diff[0]] == "1 Mana Drain" and b[diff[0]] == f"1 {n}", (n, diff)
        assert len(pb.parse_decklist(new)) == 99


def test_generic_mana_table_matches_mana_cost():
    for n in ALL_CANDS:
        mc = CACHE[n]["mana_cost"]
        generic = sum(int(x) for x in __import__("re").findall(r"\{(\d+)\}", mc))
        assert pb.GENERIC_MANA[n] == generic, (n, pb.GENERIC_MANA[n], mc)


# ---------------------------------------------------------------------------
# Contramagicas: custo, cor, efeito
# ---------------------------------------------------------------------------

def test_negate_costs_two_and_stops_removal():
    s = res_state(held=2)
    assert removal_round(s, hand=["Negate"]) is None
    assert "Negate" in s.graveyard and "Teferi, Hero of Dominaria" in s.loyalty and s.mana_held_back == 0
    s = res_state(held=1)
    assert removal_round(s, hand=["Negate"]) == "Teferi, Hero of Dominaria"   # 1 de mana nao paga {1}{U}
    assert "Negate" in s.hand


def test_offer_costs_one_gifts_two_treasures_proxy():
    s = res_state(held=1)
    assert removal_round(s, hand=["An Offer You Can't Refuse"]) is None
    assert s.mana_held_back == 0 and s.opp_treasures_gifted_total == 2 and s.our_counters_cast_total == 1


def test_arcane_denial_draws_one_card_at_next_upkeep_and_counts_opp_cards():
    s = res_state(held=2)
    assert removal_round(s, hand=["Arcane Denial"]) is None
    assert s.denial_draws_pending == 1 and s.opp_cards_gifted_total == 2
    base = res_state(held=0)
    pw(base, "Teferi, Hero of Dominaria", 6)          # mesmo tabuleiro do estado testado (o PW compra na ativacao)
    for st in (s, base):
        st.library = [FILLER] * 30
    n0, n1 = len(s.library), len(base.library)
    pb.play_turn(s, 6, [])
    pb.play_turn(base, 6, [])
    assert (n0 - len(s.library)) - (n1 - len(base.library)) == 1 and s.denial_cards_drawn_total == 1 \
        and s.denial_draws_pending == 0


def test_disallow_needs_three_mana_and_uu():
    s = res_state(held=2)
    assert removal_round(s, hand=["Disallow"]) == "Teferi, Hero of Dominaria"
    s = res_state(held=3)
    assert removal_round(s, hand=["Disallow"]) is None and s.mana_held_back == 0
    s = res_state(held=3)
    s.battlefield.remove("Snow-Covered Island")      # so' 1 fonte de {U}: {U}{U} nao paga
    assert removal_round(s, hand=["Disallow"]) == "Teferi, Hero of Dominaria"


def test_counterflux_needs_red_source():
    s = res_state(held=3)
    assert removal_round(s, hand=["Counterflux"]) == "Teferi, Hero of Dominaria"   # sem fonte de {R}
    s = res_state(held=3)
    s.battlefield.append("Snow-Covered Mountain")
    assert removal_round(s, hand=["Counterflux"]) is None and s.mana_held_back == 0


def test_counter_tried_after_the_four_current_cards_in_order():
    s = res_state(held=4)
    s.hand = ["Negate", "Counterspell"]
    removal_round(s)
    assert "Counterspell" in s.graveyard and "Negate" in s.hand      # a lista atual tem prioridade (identico ao codigo antigo)


# ---------------------------------------------------------------------------
# Force of Negation
# ---------------------------------------------------------------------------

def test_force_of_negation_pitches_blue_card_on_opponent_turn():
    s = res_state(held=0)
    assert removal_round(s, hand=["Force of Negation", "Paradox Haze", "Rhystic Study"]) is None
    assert s.force_pitched_total == 1 and "Paradox Haze" not in s.hand and "Paradox Haze" not in s.graveyard
    assert "Rhystic Study" in s.hand and "Force of Negation" in s.graveyard   # pitch = menor MV, exilada


def test_force_of_negation_prefers_mana_when_it_is_held():
    s = res_state(held=3)
    assert removal_round(s, hand=["Force of Negation", "Paradox Haze"]) is None
    assert s.force_pitched_total == 0 and s.mana_held_back == 0 and "Paradox Haze" in s.hand


def test_force_of_negation_not_free_on_my_turn_nor_without_pitch_card():
    s = res_state(held=0)
    s.hand = ["Force of Negation", "Paradox Haze"]
    s.mana_spent_this_turn = 4                                        # sem mana sobrando no MEU turno
    assert not pb._try_counter(s, "counter", [], our_turn=True)       # "if it's not your turn": no meu turno nao ha custo alternativo
    assert s.force_pitched_total == 0 and "Paradox Haze" in s.hand
    s = res_state(held=0)
    s.hand = ["Force of Negation"]
    assert pb._try_counter(s, "counter", [], our_turn=True)           # com mana sobrando, no meu turno paga o custo cheio
    assert s.force_pitched_total == 0 and s.mana_spent_this_turn == 3
    s = res_state(held=0)
    s = res_state(held=0)
    assert removal_round(s, hand=["Force of Negation", "Counterspell", "Teferi, Time Raveler", FILLER]) == "Teferi, Hero of Dominaria"
    assert pb._force_pitch_card(s) is None                            # resposta segurada, PW e terreno nao sao pitch


def test_force_of_negation_pitch_switch_off_pays_mana_only():
    old = pb.FORCE_OF_NEGATION_PITCH
    try:
        pb.FORCE_OF_NEGATION_PITCH = False
        s = res_state(held=0)
        assert removal_round(s, hand=["Force of Negation", "Paradox Haze"]) == "Teferi, Hero of Dominaria"
        assert s.force_pitched_total == 0
    finally:
        pb.FORCE_OF_NEGATION_PITCH = old


def test_force_of_negation_does_not_reserve_mana_when_pitchable():
    s = fresh()
    s.battlefield += ["Snow-Covered Island"] * 4
    s.bridge_in_play = True
    s.hand = ["Force of Negation", "Paradox Haze"]
    assert pb._main_phase_reserved(s) == 0
    s.hand = ["Force of Negation"]
    assert pb._main_phase_reserved(s) == 3
    s.hand = ["Negate"]
    assert pb._main_phase_reserved(s) == 2


# ---------------------------------------------------------------------------
# Pact of Negation
# ---------------------------------------------------------------------------

def test_pact_cast_free_only_with_five_sources_and_two_blue():
    s = res_state(held=0)
    s.battlefield += ["Snow-Covered Island"]                          # 5 fontes, 3 {U}
    assert removal_round(s, hand=["Pact of Negation"]) is None and s.pact_due == 1 and s.mana_held_back == 0
    s = res_state(held=0)                                             # 4 fontes: nao conjura (nao paga o upkeep)
    assert removal_round(s, hand=["Pact of Negation"]) == "Teferi, Hero of Dominaria" and s.pact_due == 0


def test_pact_is_paid_at_next_upkeep_and_costs_five_mana_that_turn():
    s = res_state(held=0)
    s.battlefield += ["Snow-Covered Island"]
    removal_round(s, hand=["Pact of Negation"])
    ctrl = res_state(held=0)
    ctrl.battlefield += ["Snow-Covered Island"]
    s.library, ctrl.library = [FILLER] * 30, [FILLER] * 30
    pb.play_turn(s, 6, [])
    pb.play_turn(ctrl, 6, [])
    assert s.pact_paid_total == 1 and s.pact_due == 0 and s.pact_losses_total == 0 and s.died_turn is None
    assert s.mana_spent_this_turn >= 5 and ctrl.mana_spent_this_turn < s.mana_spent_this_turn


def test_pact_not_paid_loses_the_game():
    s = res_state(held=0)
    s.pact_due = 1
    s.battlefield = [b for b in s.battlefield if b != "Snow-Covered Island"]   # sem {U}{U}
    s.library = [FILLER] * 30
    pb.play_turn(s, 6, [])
    assert s.pact_losses_total == 1 and s.died_turn == 6


# ---------------------------------------------------------------------------
# Heroic Intervention
# ---------------------------------------------------------------------------

def test_heroic_intervention_stops_targeted_removal_and_makes_pws_hexproof_for_the_turn():
    s = res_state(held=2)
    assert removal_round(s, hand=["Heroic Intervention"]) is None
    assert s.heroic_saves_total == 1 and "Teferi, Hero of Dominaria" in s.heroic_protected and s.mana_held_back == 0
    # 2a remocao no MESMO turno de oponente: nao ha alvo legal (hexproof ate' o fim do turno)
    assert pb.try_smart_opponent_removal(s, [], opp_index=1) is None and "Teferi, Hero of Dominaria" in s.loyalty


def test_heroic_intervention_needs_green_and_two_mana():
    s = res_state(held=1)
    assert removal_round(s, hand=["Heroic Intervention"]) == "Teferi, Hero of Dominaria"
    s = res_state(held=2)
    s.battlefield.remove("Snow-Covered Forest")
    assert removal_round(s, hand=["Heroic Intervention"]) == "Teferi, Hero of Dominaria"


def test_heroic_intervention_saves_the_board_from_a_creature_wipe():
    class W:
        def random(self):
            return 0.0

        def choice(self, x):
            return x[0]

        def choices(self, pop, weights):
            return ["creature"]
    s = res_state(held=2)
    creature(s, "Evolution Sage")
    creature(s, "Carth the Lion")
    s.interaction_rng = W()
    s.hand = ["Heroic Intervention"]
    pb.try_smart_opponent_wipe(s, [], opp_index=0)
    assert "Evolution Sage" in s.battlefield and "Carth the Lion" in s.battlefield and s.heroic_saves_total == 1
    s = res_state(held=2)
    creature(s, "Evolution Sage")
    creature(s, "Carth the Lion")
    s.interaction_rng = W()
    pb.try_smart_opponent_wipe(s, [], opp_index=0)               # controle: sem a carta, o wipe leva os dois
    assert "Evolution Sage" not in s.battlefield and "Carth the Lion" not in s.battlefield


def test_heroic_intervention_does_not_stop_combat_damage_to_a_planeswalker():
    s = res_state(held=2)
    pw(s, "Kaya, Intangible Slayer", 3)
    s.hand = ["Heroic Intervention"]
    s.opp_boards[0] = [opp(5)]
    pb.opponent_combat(s, 0, [])
    assert "Kaya, Intangible Slayer" not in s.loyalty and "Heroic Intervention" in s.hand and s.heroic_saves_total == 0


def test_heroic_intervention_protection_ends_with_the_turn():
    s = res_state(held=2)
    removal_round(s, hand=["Heroic Intervention"])
    pb.play_turn(s, 6, [])
    assert not s.heroic_protected


# ---------------------------------------------------------------------------
# Fellwar Stone e controle
# ---------------------------------------------------------------------------

def test_fellwar_stone_is_a_two_mana_any_color_rock():
    s = fresh()
    s.battlefield += ["Fellwar Stone"]
    assert pb.total_mana(s) == 1 and all(pb.color_sources(s, c) >= 1 for c in "WUBRG")
    s.battlefield.append("Snow-Covered Island")
    assert pb.total_mana(s) == 2
    assert pb.should_keep(["Snow-Covered Island", "Snow-Covered Forest", "Fellwar Stone"] + [FILLER_NONLAND] * 4)


FILLER_NONLAND = "Sol Ring"


def test_control_dead_card_is_never_cast_in_full_games():
    for seed in range(40):
        for mode in ("std", "res"):
            if mode == "std":
                r = pb.simulate_one(3_000_000 + seed, 10, False, swap=("Mana Drain", "Control Dead Card"))
                assert r is not None
            else:
                s = pb.simulate_one_with_interaction(6_000_000 + seed, 10, False, swap=("Mana Drain", "Control Dead Card"))
                assert "Control Dead Card" not in s.battlefield   # nunca entra em jogo (pode ser descartada no cleanup)
    big = fresh()
    big.battlefield += ["Snow-Covered Island"] * 20
    big.hand = ["Control Dead Card"]
    assert not pb.can_cast(big, "Control Dead Card")


# ---------------------------------------------------------------------------
# Partidas completas: sem excecao e a candidata de fato dispara
# ---------------------------------------------------------------------------

def test_full_games_run_and_each_candidate_fires_at_least_once():
    fired = {n: 0 for n in ALL_CANDS}
    for n in ALL_CANDS:
        for seed in range(150):
            s = pb.simulate_one_with_interaction(6_000_000 + seed, 10, False, swap=("Mana Drain", n))
            if n in COUNTERS:
                fired[n] += s.our_counters_cast_total > 0 and (n in s.graveyard or s.force_pitched_total > 0)
            elif n == "Heroic Intervention":
                fired[n] += s.heroic_saves_total
            else:
                fired[n] += "Fellwar Stone" in s.battlefield
        for seed in range(20):
            r = pb.simulate_one(3_000_000 + seed, 10, False, swap=("Mana Drain", n))
            assert isinstance(r, dict)
    dead = [n for n, v in fired.items() if not v]
    assert not dead, (dead, fired)


def test_pact_never_loses_the_game_in_full_games():
    losses = 0
    paid = 0
    for seed in range(300):
        s = pb.simulate_one_with_interaction(6_000_000 + seed, 10, False, swap=("Mana Drain", "Pact of Negation"))
        losses += s.pact_losses_total
        paid += s.pact_paid_total
    assert paid > 0 and losses == 0, (paid, losses)


def run_all():
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    failed = 0
    for n, f in tests:
        try:
            f()
            print(f"PASS {n}")
        except Exception:
            failed += 1
            print(f"FAIL {n}")
            traceback.print_exc()
    print(f"\n{len(tests) - failed}/{len(tests)} testes passaram")
    return failed


if __name__ == "__main__":
    raise SystemExit(1 if run_all() else 0)
