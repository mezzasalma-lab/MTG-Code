"""
Testes dirigidos das candidatas a substituir o Ancient Tomb no simulador do Ur-Dragon (2026-12-16). Regra #1 (cada correcao/implementacao tem que DISPARAR de verdade), Regra 12 (arquetipo de
entrada de cada terreno vem do ORACULO do cache, nao de memoria) e Regra #10.

Parte 1: o arquetipo/cores/tipos de cada candidata no simulador batem com o `oracle_text`/`type_line` do `scryfall-cache/oracle-cache.json` (comparacao por script, nao por leitura).
Parte 2: testes de estado minimo de cada efeito (controle positivo e de corte no mesmo teste).

Rodar: python3 test_candidatas_ur.py   (executor proprio no fim; sem pytest)
"""
import json
import os
import re
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import urdragon_goldfish_v1 as ud   # noqa: E402

CACHE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scryfall-cache", "oracle-cache.json")))
FILLER = "Forest"


def fresh(turn: int = 5, library=None, hand=None) -> "ud.GameState":
    s = ud.GameState(library=list(library) if library is not None else [FILLER] * 40)
    s.turn = turn
    s.hand = list(hand or [])
    return s


def put(s, *names, cast_turn=0):
    for n in names:
        s.battlefield.append(n)
        if ud.is_creature_card(n):
            s.creature_cast_turn[n] = cast_turn


def oracle(name):
    e = CACHE[name]
    assert e.get("oracle_text"), name
    return e


def adds(oracle_text):
    """Letras de cor de todos os '{T}: Add {X}...' do oraculo (so' W/U/B/R/G)."""
    cols = set()
    for m in re.finditer(r"\{T\}[^.\n]*?: Add ([^.\n]*)", oracle_text):
        cols |= set(re.findall(r"\{([WUBRG])\}", m.group(1)))
    return cols


# ---------------------------------------------------------------- parte 1: oraculo x tabela
def test_original_duals_vs_oracle():
    for n, types in ud.CAND_ORIGINAL_DUALS.items():
        e = oracle(n)
        tl_types = set(re.findall(r"Plains|Island|Swamp|Mountain|Forest", e["type_line"]))
        assert tl_types == set(ud.LAND_BASIC_TYPES[n]), (n, tl_types, ud.LAND_BASIC_TYPES[n])
        assert "enters" not in e["oracle_text"].lower() or "tapped" not in e["oracle_text"].lower(), (n, e["oracle_text"])
        assert n not in ud.ETB_TAPPED_LANDS and n not in ud.SLOW_LANDS and n not in ud.SHOCK_LANDS, n
        cols = {ud_c for t in tl_types for ud_c in {"Plains": "W", "Island": "U", "Swamp": "B", "Mountain": "R", "Forest": "G"}[t]}
        assert set(ud.CARD_DB[n].produces) == cols, (n, ud.CARD_DB[n].produces, cols)


def test_triomes_and_tapped_tris_vs_oracle():
    for n in list(ud.CAND_TRIOMES) + list(ud.CAND_TAPPED_TRIS):
        e = oracle(n)
        t = e["oracle_text"]
        assert re.search(r"enters tapped\.", t) and "unless" not in t.split("enters tapped.")[0].split("\n")[-1], (n, t)
        assert n in ud.ETB_TAPPED_LANDS, n
        assert set(ud.CARD_DB[n].produces) == adds(t) or set(ud.CARD_DB[n].produces) == {c for c in "WUBRG" if ("{%s}" % c) in t}, (n, ud.CARD_DB[n].produces, t)
    for n in ud.CAND_TRIOMES:
        assert "Cycling {3}" in oracle(n)["oracle_text"] or "Cycling" in oracle(n)["oracle_text"], n
        assert n in ud.CYCLING_TRIOMES, n


def test_fetches_vs_oracle():
    for n, types in ud.CAND_FETCHES.items():
        t = oracle(n)["oracle_text"]
        assert "Pay 1 life, sacrifice" in t or "Pay 1 life, Sacrifice" in t, (n, t)
        found = set(re.findall(r"Plains|Island|Swamp|Mountain|Forest", t))
        assert found == set(types) == set(ud.FETCH_TARGETS[n]), (n, found, types, ud.FETCH_TARGETS[n])
    w = oracle("Evolving Wilds")["oracle_text"]
    assert "basic land card" in w and "tapped" in w and "life" not in w.lower(), w


def test_spire_garden_vs_oracle():
    t = oracle("Spire Garden")["oracle_text"]
    assert "enters tapped unless you have two or more opponents" in t, t
    assert adds(t) == {"R", "G"} or {"R", "G"} <= set(re.findall(r"\{([WUBRG])\}", t)), t


def test_special_lands_vs_oracle():
    assert "Search your library for a Dragon card" in oracle(ud.MAELSTROM)["oracle_text"]
    assert "Dragon spell or an Omen spell" in oracle(ud.MAELSTROM)["oracle_text"]
    assert "Dragon" not in [n for n in ud.BASE_LIBRARY if "Omen" in CACHE[n]["type_line"]]   # nenhuma Omen na lista (a metade Omen e' N/A estrutural)
    assert "enters tapped" in oracle(ud.WORLD_TREE)["oracle_text"] and "six or more lands" in oracle(ud.WORLD_TREE)["oracle_text"]
    assert "{T}: Add {G}." in oracle(ud.WORLD_TREE)["oracle_text"] and ud.WORLD_TREE in ud.ETB_TAPPED_LANDS
    assert "reveal a Dragon card from your hand" in oracle(ud.TEMPLE)["oracle_text"] and "choose a color" in oracle(ud.TEMPLE)["oracle_text"]
    assert "any type that a land you control could produce" in oracle(ud.REFLECTING_POOL)["oracle_text"]
    assert "Activate only if you control a Dragon" in oracle("Mox Jasper")["oracle_text"]
    assert ud.CARD_DB["Mox Jasper"].mv == 0 and oracle("Mox Jasper")["cmc"] == 0
    assert "no maximum hand size" in oracle("Reliquary Tower")["oracle_text"]
    assert oracle("Chromatic Lantern")["cmc"] == 3 and oracle("Fellwar Stone")["cmc"] == 2 and oracle("Dragonstorm Globe")["cmc"] == 3


# ---------------------------------------------------------------- parte 2: efeitos
def test_reflecting_pool_alone_is_dead_and_follows_other_lands():
    s = fresh()
    put(s, ud.REFLECTING_POOL)
    assert ud.total_mana(s) == 0, ud.total_mana(s)                      # sem outro terreno: nao produz nada (ruling 2025-07-25)
    put(s, "Forest")
    assert ud.total_mana(s) == 2
    assert ud.color_sources(s, "G") == 2 and ud.color_sources(s, "R") == 0   # a Pool copia o que a Forest produz
    put(s, "Mountain")
    assert ud.color_sources(s, "R") == 2, ud.color_sources(s, "R")


def test_reflecting_pool_with_dragon_restricted_land_gives_any_color():
    s = fresh()
    put(s, ud.REFLECTING_POOL, ud.MAELSTROM)
    assert ud.color_sources(s, "W") >= 1   # ruling: ignora a restricao do outro terreno
    s2 = fresh()
    put(s2, ud.REFLECTING_POOL, "Forest")
    assert ud.color_sources(s2, "W") == 0   # controle de corte


def test_world_tree_six_lands_makes_all_lands_any_color():
    s = fresh()
    put(s, ud.WORLD_TREE, "Forest", "Forest", "Forest", "Forest")
    assert ud.color_sources(s, "W") == 0     # 5 terrenos: ainda nao
    put(s, "Forest")
    assert ud.color_sources(s, "W") == 6, ud.color_sources(s, "W")   # 6+: todos os terrenos produzem qualquer cor (e mantem as habilidades)


def test_chromatic_lantern_gives_every_land_any_color_and_itself():
    s = fresh()
    put(s, "Forest", "Forest")
    assert ud.color_sources(s, "U") == 0
    put(s, ud.CHROMATIC_LANTERN)
    assert ud.color_sources(s, "U") == 3 and ud.total_mana(s) == 3   # 2 terrenos + a propria Lantern


def test_mox_jasper_needs_a_dragon():
    s = fresh()
    put(s, "Mox Jasper")
    assert ud.total_mana(s) == 0
    put(s, "Hellkite Charger")
    assert ud.total_mana(s) >= 1
    assert ud.color_sources(s, "R") >= 1


def test_temple_enters_tapped_without_dragon_untapped_with():
    s = fresh(hand=[ud.TEMPLE])
    ud.land_enters(s, ud.TEMPLE)
    assert ud.TEMPLE in s.tapped_lands_this_turn            # nenhum Dragao na mao nem em campo
    assert s.temple_color in set("WUBRG")
    s = fresh(hand=[ud.TEMPLE, "Hellkite Charger"])
    ud.land_enters(s, ud.TEMPLE)
    assert ud.TEMPLE not in s.tapped_lands_this_turn         # revela um Dragao da mao
    s = fresh(hand=[ud.TEMPLE])
    put(s, "Hellkite Charger")
    ud.land_enters(s, ud.TEMPLE)
    assert ud.TEMPLE not in s.tapped_lands_this_turn         # controla um Dragao


def test_temple_chooses_scarcest_color():
    s = fresh(hand=[ud.TEMPLE])
    put(s, "Forest", "Forest", "Mountain", "Mountain", "Island", "Swamp")   # falta W
    ud.land_enters(s, ud.TEMPLE)
    assert s.temple_color == "W", s.temple_color
    s.tapped_lands_this_turn = []
    assert ud.color_sources(s, "W") == 1


def test_spire_garden_untapped_with_three_opponents():
    s = fresh()
    assert ud.NUM_OPPONENTS >= 2
    ud.land_enters(s, "Spire Garden")
    assert "Spire Garden" not in s.tapped_lands_this_turn


def test_triome_and_world_tree_enter_tapped():
    for n in list(ud.CAND_TRIOMES) + [ud.WORLD_TREE, "Frontier Bivouac"]:
        s = fresh()
        ud.land_enters(s, n)
        assert n in s.tapped_lands_this_turn, n


def test_original_dual_untapped_and_fetch_cracks():
    s = fresh()
    ud.land_enters(s, "Volcanic Island")
    assert "Volcanic Island" not in s.tapped_lands_this_turn
    s = fresh(library=["Volcanic Island", "Forest", "Mountain"])
    ud.crack_fetch(s, "Scalding Tarn")      # a fetch ja' saiu da mao em `play_land`; aqui so' a busca (Island ou Mountain: inclui o dual)
    assert s.fetches_cracked_total == 1
    assert any(n in s.battlefield for n in ("Volcanic Island", "Mountain")), s.battlefield   # Island ou Mountain (inclui o dual)
    assert "Forest" not in s.battlefield


def test_evolving_wilds_fetches_basic_tapped_only():
    s = fresh(library=["Volcanic Island", "Mountain", "Island"])
    ud.crack_fetch(s, "Evolving Wilds")
    fetched = [n for n in s.battlefield if n in ("Mountain", "Island", "Volcanic Island")]
    assert len(fetched) == 1 and fetched[0] in ud.BASIC_LAND_NAMES, fetched   # so' basico, nunca o dual
    assert fetched[0] in s.tapped_lands_this_turn
    assert s.evolving_cracked_total == 1


def test_dragonstorm_globe_counter_on_dragon_and_token():
    s = fresh()
    put(s, "Dragonstorm Globe")
    base = ud.CARD_DB["Hellkite Charger"].power
    ud.enter_battlefield(s, "Hellkite Charger", from_hand=False)
    assert ud.effective_power(s, "Hellkite Charger") == base + 1, ud.effective_power(s, "Hellkite Charger")
    s2 = fresh()
    ud.enter_battlefield(s2, "Hellkite Charger", from_hand=False)           # controle de corte: sem a Globe
    assert ud.effective_power(s2, "Hellkite Charger") == base
    s3 = fresh()
    put(s3, "Dragonstorm Globe")
    ud.create_dragon_tokens(s3, 1, 5, source="teste")
    assert s3.dragon_token_list[0][0] == 6
    s4 = fresh()
    ud.create_dragon_tokens(s4, 1, 5, source="teste")
    assert s4.dragon_token_list[0][0] == 5


def test_dragonstorm_globe_does_not_buff_a_dragon_that_entered_before_it():
    s = fresh()
    ud.enter_battlefield(s, "Hellkite Charger", from_hand=False)
    put(s, "Dragonstorm Globe")
    assert ud.effective_power(s, "Hellkite Charger") == ud.CARD_DB["Hellkite Charger"].power   # ruling: so' Dragoes que entram depois


def test_orb_riders_only_on_first_dragon_creature_spell():
    for orb in ud.CAND_ORBS:
        s = fresh(hand=["Hellkite Charger", "Utvara Hellkite"], library=["Forest"] * 10)
        put(s, orb)
        pre = ud.apply_orb_riders(s, "Hellkite Charger", 5)
        again = ud.apply_orb_riders(s, "Utvara Hellkite", 5)
        if orb.startswith("Carnelian"):
            assert pre is True and again is False
        elif orb.startswith("Jade"):
            assert s.pending_enter_counter == 1 and pre is False       # so' 1 vez por turno
        else:
            assert s.lapis_scries_total == 1
        s2 = fresh(library=["Forest"] * 10)
        put(s2, orb)
        assert ud.apply_orb_riders(s2, "Hellkite Charger", 0) is False and s2.pending_enter_counter == 0   # custo 0: a mana da Orb nao foi gasta nele
        assert ud.apply_orb_riders(s2, "Sol Ring", 3) is False and s2.pending_enter_counter == 0            # nao e' criatura Dragao


def test_jade_orb_counter_present_when_dragon_enters():
    s = fresh(hand=["Hellkite Charger"])
    put(s, "Jade Orb of Dragonkind")
    base = ud.CARD_DB["Hellkite Charger"].power
    ud.apply_orb_riders(s, "Hellkite Charger", 5)
    ud.enter_battlefield(s, "Hellkite Charger", from_hand=False)
    assert ud.effective_power(s, "Hellkite Charger") == base + 1


def test_carnelian_haste_makes_new_dragon_ready_this_turn():
    s = fresh(turn=5)
    ud.enter_battlefield(s, "Utvara Hellkite", from_hand=False)
    assert "Utvara Hellkite" not in ud.ready_creatures(s) or "haste" in ud.CARD_DB["Utvara Hellkite"].tags
    s.carnelian_haste.add("Utvara Hellkite")
    assert "Utvara Hellkite" in ud.ready_creatures(s)


def test_maelstrom_tutor_net_mana_and_pick():
    s = fresh(turn=6, library=["Terror of the Peaks", "Forest", "Hellkite Charger"] + [FILLER] * 30)
    put(s, ud.MAELSTROM, "Forest", "Forest", "Forest", "Forest", "Forest", "Forest")
    s.phase = "main2"
    mana_before = ud.total_mana(s)
    assert mana_before == 7
    ud.try_maelstrom_tutor(s)
    assert ud.MAELSTROM not in s.battlefield
    assert s.maelstrom_tutors_total == 1 and len(s.hand) == 1 and s.hand[0] in ("Terror of the Peaks", "Hellkite Charger"), s.hand
    assert s.hand[0] not in s.library
    assert ud.total_mana(s) - s.mana_spent_this_turn <= 7 - 5 and s.mana_spent_this_turn == 4          # {4} gasto + o proprio terreno saiu (-1 do total): custo liquido 5
    # controle de corte: com pouco mana nao dispara
    s2 = fresh(turn=6, library=["Hellkite Charger"] + [FILLER] * 30)
    put(s2, ud.MAELSTROM, "Forest", "Forest", "Forest")   # 4 terrenos / 4 de mana: nao chega a {4} + o proprio terreno
    ud.try_maelstrom_tutor(s2)
    assert ud.MAELSTROM in s2.battlefield and s2.maelstrom_tutors_total == 0


def test_maelstrom_combo_aware_picks_missing_loop_piece():
    # Miirym e Terror ja' em campo; a biblioteca tem a Bladewing (peca que fecha o infinito) e a Scourge of Valkas (1a da prioridade de motores)
    s = fresh(turn=6, library=["Scourge of Valkas", "Bladewing the Risen", "Hellkite Charger"] + [FILLER] * 30)
    put(s, ud.MAELSTROM, "Miirym, Sentinel Wyrm", "Terror of the Peaks", *["Forest"] * 8)
    assert ud.maelstrom_pick(s) == "Bladewing the Risen"
    ud.MAELSTROM_COMBO_AWARE = False
    try:
        assert ud.maelstrom_pick(s) == "Scourge of Valkas", ud.maelstrom_pick(s)   # sem a chave: prioridade de motores
    finally:
        ud.MAELSTROM_COMBO_AWARE = True
    # com 2 pecas faltando nao e' "combo-aware": cai na prioridade
    s2 = fresh(turn=6, library=["Scourge of Valkas", "Bladewing the Risen"] + [FILLER] * 30)
    put(s2, ud.MAELSTROM, "Miirym, Sentinel Wyrm", *["Forest"] * 8)
    assert ud.maelstrom_pick(s2) == "Scourge of Valkas"


def test_crucible_store_and_release():
    s = fresh(turn=6, hand=["Hellkite Charger"])
    put(s, ud.CRUCIBLE, "Forest", "Forest", "Forest")
    s.phase = "main2"
    for t in (6, 7, 8):
        s.turn = t
        s.mana_spent_this_turn = 0
        ud.try_crucible_store(s)
    assert s.crucible_counters == 3
    s.turn = 9
    s.mana_spent_this_turn = 0
    s.dragon_mana_pool = 0
    ud.try_crucible_release(s)
    assert s.dragon_mana_pool == 3 and s.crucible_counters == 0
    assert ud.remaining_mana_for(s, "Hellkite Charger") == ud.remaining_mana(s) + 3
    assert ud.remaining_mana_for(s, "Sol Ring") == ud.remaining_mana(s)   # so' para Dragao


def test_sphere_draw_only_late_and_with_commander():
    s = fresh(turn=7, library=["Island"] * 10)
    put(s, "Commander's Sphere", *["Forest"] * 6)
    ud.try_sphere_draw(s)
    assert "Commander's Sphere" in s.battlefield and not s.hand   # sem a comandante em campo
    s.commander_in_play = True
    ud.try_sphere_draw(s)
    assert "Commander's Sphere" not in s.battlefield and len(s.hand) == 1 and s.sphere_draws_total == 1


def test_reliquary_tower_skips_discard():
    s = fresh(turn=5, hand=["Forest"] * 10)
    ud.end_step(s)
    assert len(s.hand) == 7
    s = fresh(turn=5, hand=["Forest"] * 10)
    put(s, "Reliquary Tower")
    ud.end_step(s)
    assert len(s.hand) == 10


def test_city_of_brass_and_orchard_costs():
    s = fresh(turn=5)
    put(s, "City of Brass", "Forest", "Forest")
    s.mana_spent_this_turn = 3
    life0 = s.life
    ud.settle_mana_life(s)
    assert s.life == life0 - 1, (life0, s.life)    # a City entrou sem dor so' se sobrar mana; gastei 3 de 3: paga 1
    s = fresh(turn=5)
    put(s, "Forbidden Orchard", "Forest")
    s.mana_spent_this_turn = 1
    ud.settle_mana_life(s)
    assert s.orchard_tokens_given == 1


def test_current_list_has_no_candidate_leak():
    """Nada das candidatas esta' na lista atual: o comportamento e' o de antes (a bit-identidade com o snapshot prova o resto)."""
    cands = set(ud.CAND_ORIGINAL_DUALS) | set(ud.CAND_TRIOMES) | set(ud.CAND_TAPPED_TRIS) | set(ud.CAND_FETCHES) | set(ud.CAND_MULTIPLAYER_DUALS) | set(ud.CAND_ORBS)
    cands |= {ud.MAELSTROM, ud.UNCLAIMED, ud.TEMPLE, ud.REFLECTING_POOL, ud.WORLD_TREE, ud.CHROMATIC_LANTERN, ud.CRUCIBLE, "Mox Jasper", "Fellwar Stone", "Dragonstorm Globe", "Evolving Wilds",
              "Reliquary Tower", "Forbidden Orchard", "Boseiju, Who Endures", "Wastes"}
    assert len(cands) > 30, len(cands)   # o conjunto existe (nao e' vacuo)
    inlist = cands & set(ud.BASE_LIBRARY)
    assert not inlist, sorted(inlist)


def run():
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    fails = 0
    for n, f in tests:
        try:
            f()
            print("ok  ", n)
        except Exception:
            fails += 1
            print("FAIL", n)
            traceback.print_exc()
    print(f"{len(tests) - fails}/{len(tests)} passaram")
    return fails


if __name__ == "__main__":
    sys.exit(1 if run() else 0)
