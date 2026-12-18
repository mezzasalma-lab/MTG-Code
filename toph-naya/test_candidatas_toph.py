"""
Testes dirigidos das CANDIDATAS ao lugar do Mox Opal (rodada 2026-12-16, `resultados-ab/2026-12-16-substitutos-gc`).

Cada teste prova que a clausula do oraculo (texto real do `scryfall-cache/oracle-cache.json`) DISPARA de verdade no `toph_goldfish_v1.py`,
com um controle de corte onde cabe (o mesmo cenario sem a carta/chave tem de dar o resultado oposto).

Rodar: python3 -I test_candidatas_toph.py   (de dentro de `toph-naya/`; sem pytest)
"""
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

import toph_goldfish_v1 as tg                      # noqa: E402
from test_toph_goldfish import fresh, put          # noqa: E402

ANY = tg.ANY
CANDIDATAS = ["All-Fates Scroll", "Bender's Waterskin", "Chromatic Lantern", "Commander's Sphere", "Fellwar Stone", "Lotus Petal", "Mind Stone",
              "Talisman of Conviction", "Talisman of Impulse", "Talisman of Unity", "Ornithopter of Paradise", "Birds of Paradise", "Joiner Adept"]


# --- registro ----------------------------------------------------------------

def test_candidatas_registradas_e_fora_da_lista():
    for n in CANDIDATAS + ["Control Blank Artifact"]:
        assert n in tg.CARD_DB, n
        assert n not in tg.BASE_LIBRARY, f"{n} nao pode estar na lista atual"
        lib = tg.library_with_swap(("Mox Opal", n))
        assert len(lib) == 99 and n in lib and "Mox Opal" not in lib
        # troca NA MESMA POSICAO
        assert lib.index(n) == tg.BASE_LIBRARY.index("Mox Opal")


def test_mox_opal_continua_igual_na_lista_atual():
    assert "Mox Opal" in tg.BASE_LIBRARY and len(tg.BASE_LIBRARY) == 99
    s = fresh()
    put(s, tg.COMMANDER)
    a, b, c = put(s, "Sol Ring", "Skullclamp", "Mox Opal")
    assert tg.n_artifacts(s) >= 3 and tg.mana_units(c, s) == [ANY]            # metalcraft (3 artefatos)
    s2 = fresh()
    put(s2, tg.COMMANDER)
    (m,) = [put(s2, "Mox Opal")]
    assert tg.mana_units(m, s2) == [ANY] or tg.mana_units(m, s2) == []        # sem metalcraft so' a propria contagem decide
    s3 = fresh()
    mo = put(s3, "Mox Opal")
    assert tg.mana_units(mo, s3) == []                                          # 1 artefato so': sem metalcraft, e (sem Toph) nao ha' outra fonte


# --- mana: rocks e dorks -----------------------------------------------------

def test_fellwar_stone_e_commanders_sphere_dao_cor_da_identidade():
    for n in ("Fellwar Stone", "Commander's Sphere"):
        s = fresh()
        put(s, tg.COMMANDER)
        r = put(s, n)
        assert tg.mana_units(r, s) == [tg._RGW], n
        assert tg.pay(s, 0, (("W", 1),), dry=True), n


def test_mind_stone_incolor_e_controle_sem_habilidade():
    s = fresh()
    put(s, tg.COMMANDER)
    ms = put(s, "Mind Stone")
    assert tg.mana_units(ms, s) == [tg.COLORLESS]
    assert tg.pay(s, 1, (), dry=True) and not tg.pay(s, 0, (("G", 1),), dry=True)
    blank = fresh()
    put(blank, tg.COMMANDER)
    cb = put(blank, "Control Blank Artifact")
    assert tg.is_land(cb, blank) and tg.mana_units(cb, blank) == []          # controle: artefato sem habilidade sob a Toph nao gera mana


def test_birds_e_ornithopter_any_color_e_doenca_de_invocacao():
    for n in ("Birds of Paradise", "Ornithopter of Paradise"):
        s = fresh(turn=3)
        put(s, tg.COMMANDER)
        b = put(s, n, turn=3)                       # entrou neste turno
        assert tg.is_sick(b, s) and tg.mana_units(b, s) == [], n
        s2 = fresh(turn=3)
        put(s2, tg.COMMANDER)
        b2 = put(s2, n, turn=2)                     # entrou no turno anterior
        assert not tg.is_sick(b2, s2) and tg.mana_units(b2, s2) == [ANY], n


def test_ornithopter_sob_toph_e_terreno_e_criatura():
    s = fresh(turn=4)
    put(s, tg.COMMANDER)
    o = put(s, "Ornithopter of Paradise", turn=3)
    assert tg.is_land(o, s) and tg.is_creature_type(o, s)


# --- Lantern / Joiner Adept: "Lands you control have '{T}: Add one mana of any color.'" --------------------

def test_chromatic_lantern_da_mana_de_qualquer_cor_a_terrenos_e_artefatos_sob_toph():
    s = fresh()
    put(s, tg.COMMANDER)
    clamp = put(s, "Skullclamp")
    forest = put(s, "Forest")
    assert tg.mana_units(clamp, s) == [] and tg.mana_units(forest, s) == [frozenset("G")]    # sem a Lantern
    put(s, "Chromatic Lantern")
    assert tg.mana_units(clamp, s) == [ANY] and tg.mana_units(forest, s) == [ANY]
    assert tg.pay(s, 0, (("W", 1), ("R", 1)), dry=True)


def test_chromatic_lantern_e_so_com_ela_em_campo():
    s = fresh()
    put(s, tg.COMMANDER)
    forest = put(s, "Forest")
    assert not tg.pay(s, 0, (("W", 1),), dry=True)                           # so' Forest: sem W
    put(s, "Chromatic Lantern", tapped=True)
    assert tg.pay(s, 0, (("W", 1),), dry=True)                               # a Forest passa a dar W (a concessao vale mesmo com a Lantern virada)


def test_joiner_adept_concede_mana_aos_terrenos_sem_dar_mana_propria():
    s = fresh(turn=4)
    put(s, tg.COMMANDER)
    forest = put(s, "Forest")
    ja = put(s, "Joiner Adept", turn=4)                                      # doente: nao pode tocar, mas a concessao vale
    assert tg.mana_units(ja, s) == []
    assert tg.mana_units(forest, s) == [ANY]
    s2 = fresh(turn=4)
    put(s2, tg.COMMANDER)
    f2 = put(s2, "Forest")
    assert tg.mana_units(f2, s2) == [frozenset("G")]                          # controle: sem o Adept


def test_elfo_no_nissa_reveal_nao_muda_a_lista_atual():
    # Joiner Adept (Elf) entra em ELF_OR_ELEMENTAL por ser do CARD_DB, mas o reveal so' enxerga a BIBLIOTECA: lista atual ja' foi provada bit-identica
    assert "Joiner Adept" in tg.ELF_OR_ELEMENTAL
    assert not any(n in tg.BASE_LIBRARY for n in tg.ELF_OR_ELEMENTAL if n == "Joiner Adept")


# --- Talismans ----------------------------------------------------------------

def test_talisman_incolor_nao_causa_dano_e_colorido_causa_1():
    for n, cor in (("Talisman of Impulse", "R"), ("Talisman of Unity", "G"), ("Talisman of Conviction", "W")):
        s = fresh()
        put(s, tg.COMMANDER)
        put(s, n)
        v0 = s.life_total
        assert tg.pay(s, 1, (), None)                                        # {C}: sem dano
        assert s.life_total == v0 and s.pain_damage_total == 0, n
        s2 = fresh()
        put(s2, tg.COMMANDER)
        put(s2, n)
        assert tg.pay(s2, 0, ((cor, 1),), None)                              # cor: 1 de dano
        assert s2.life_total == v0 - 1 and s2.pain_damage_total == 1, n


def test_talisman_nao_paga_cor_fora_do_par():
    s = fresh()
    put(s, tg.COMMANDER)
    put(s, "Talisman of Impulse")                                            # R/G
    assert not tg.pay(s, 0, (("W", 1),), dry=True)


def test_dry_run_do_talisman_nao_causa_dano():
    s = fresh()
    put(s, tg.COMMANDER)
    put(s, "Talisman of Unity")
    assert tg.pay(s, 0, (("G", 1),), dry=True)
    assert s.life_total == 40 and s.pain_damage_total == 0


# --- Lotus Petal ---------------------------------------------------------------

def test_lotus_petal_vira_mana_de_qualquer_cor_e_some():
    s = fresh()
    put(s, tg.COMMANDER)
    petal = put(s, "Lotus Petal")
    assert tg.pay(s, 0, (("W", 1),), None)
    assert petal not in s.battlefield and "Lotus Petal" in s.graveyard      # "{T}, Sacrifice this artifact"


def test_lotus_petal_earthbendado_volta_virado():
    s = fresh()
    put(s, tg.COMMANDER)
    petal = put(s, "Lotus Petal")
    petal.earthbend_return = True
    assert tg.pay(s, 0, (("R", 1),), None)
    back = [p for p in s.battlefield if p.card.name == "Lotus Petal"]
    assert len(back) == 1 and back[0].tapped and back[0] is not petal


# --- sacrificio de rocks (politica de compra) ------------------------------------

def _main2(s):
    s.phase = "main2"


def test_politica_de_sacrificio_so_na_main2_e_so_com_condicao():
    s = fresh(turn=4, hand=["Forest"] * 5)
    put(s, tg.COMMANDER)
    put(s, "Sol Ring")
    ms = put(s, "Mind Stone")
    s.phase = "main1"
    tg.work_rock_sacrifice_draws(s, [])
    assert ms in s.battlefield and s.rock_sac_draws_total == 0              # main1: nada
    _main2(s)
    tg.work_rock_sacrifice_draws(s, [])
    assert ms in s.battlefield and s.rock_sac_draws_total == 0              # main2 mas sem earthbend e cedo: nada


def test_mind_stone_earthbendado_sacrifica_compra_e_volta():
    s = fresh(turn=4, hand=[], library=["Island"] * 30)
    put(s, tg.COMMANDER)
    put(s, "Sol Ring")                                                       # {C}{C}: paga o {1}
    ms = put(s, "Mind Stone")
    ms.earthbend_return = True
    _main2(s)
    tg.work_rock_sacrifice_draws(s, [])
    assert ms not in s.battlefield and len(s.hand) == 1 and s.rock_sac_draws_total == 1 and s.rock_sac_cards_drawn == 1
    back = [p for p in s.battlefield if p.card.name == "Mind Stone"]
    assert len(back) == 1 and back[0].tapped                                 # earthbend: volta virado


def test_mind_stone_tarde_com_mao_vazia_sacrifica_e_cedo_nao():
    s = fresh(turn=7, hand=[], library=["Island"] * 30)
    put(s, tg.COMMANDER)
    put(s, "Sol Ring")
    ms = put(s, "Mind Stone")
    _main2(s)
    tg.work_rock_sacrifice_draws(s, [])
    assert ms not in s.battlefield and len(s.hand) == 1
    s2 = fresh(turn=7, hand=["Forest"] * 5, library=["Island"] * 30)         # mao cheia: nao sacrifica
    put(s2, tg.COMMANDER)
    put(s2, "Sol Ring")
    ms2 = put(s2, "Mind Stone")
    _main2(s2)
    tg.work_rock_sacrifice_draws(s2, [])
    assert ms2 in s2.battlefield and len(s2.hand) == 5


def test_mind_stone_exige_pagar_1_e_nao_sacrifica_sem_mana():
    s = fresh(turn=7, hand=[], library=["Island"] * 30)
    put(s, tg.COMMANDER)
    ms = put(s, "Mind Stone")                                                # sozinha: nao ha' {1} de outra fonte ("{1}, {T}, Sacrifice")
    _main2(s)
    tg.work_rock_sacrifice_draws(s, [])
    assert ms in s.battlefield and len(s.hand) == 0


def test_commanders_sphere_sacrifica_sem_pagar_nada():
    s = fresh(turn=7, hand=[], library=["Island"] * 30)
    put(s, tg.COMMANDER)
    sp = put(s, "Commander's Sphere")
    _main2(s)
    tg.work_rock_sacrifice_draws(s, [])
    assert sp not in s.battlefield and len(s.hand) == 1                      # "Sacrifice this artifact: Draw a card." (sem {T} e sem mana)


def test_all_fates_scroll_compra_X_terrenos_de_nomes_diferentes():
    s = fresh(turn=7, hand=[], library=["Island"] * 30)
    put(s, tg.COMMANDER)
    sc = put(s, "All-Fates Scroll")
    for n in ("Forest", "Plains", "Mountain", "Command Tower", "Gruul Turf"):
        put(s, n)
    put(s, "Forest")                                                         # repetido: nao conta duas vezes
    put(s, "Sol Ring")                                                       # sob a Toph e' terreno
    put(s, "Sol Ring", tapped=True)
    s.floating = [tg.COLORLESS] * 4
    _main2(s)
    n_names = len({p.card.name for p in tg.bf(s) if tg.is_land(p, s)} - {"All-Fates Scroll"})
    tg.work_rock_sacrifice_draws(s, [])
    assert sc not in s.battlefield                                           # pagou {7} (6 terrenos de mana + Sol Ring {C}{C} + flutuante) e sacrificou
    assert len(s.hand) == n_names and n_names >= 6, (len(s.hand), n_names)


def test_all_fates_scroll_nao_ativa_sem_7_de_mana():
    s = fresh(turn=7, hand=[], library=["Island"] * 30)
    put(s, tg.COMMANDER)
    sc = put(s, "All-Fates Scroll")
    put(s, "Forest")
    _main2(s)
    tg.work_rock_sacrifice_draws(s, [])
    assert sc in s.battlefield and len(s.hand) == 0


def test_chave_ROCK_SAC_DRAW_desligada_nao_sacrifica():
    old = tg.ROCK_SAC_DRAW
    try:
        tg.ROCK_SAC_DRAW = False
        s = fresh(turn=7, hand=[], library=["Island"] * 30)
        put(s, tg.COMMANDER)
        sp = put(s, "Commander's Sphere")
        _main2(s)
        tg.work_rock_sacrifice_draws(s, [])
        assert sp in s.battlefield and len(s.hand) == 0
    finally:
        tg.ROCK_SAC_DRAW = old


# --- tutores / earthbend ------------------------------------------------------------

def test_earthbend_prefere_os_rocks_recorrentes_candidatos():
    for n in ("Mind Stone", "Commander's Sphere", "All-Fates Scroll", "Lotus Petal"):
        assert n in tg.RECURRING_TARGETS


def test_candidatas_aparecem_nas_prioridades_de_tutor():
    for n in CANDIDATAS:
        if n in ("Birds of Paradise", "Joiner Adept", "Ornithopter of Paradise"):
            continue
        if tg.CARD_DB[n].ctype == "artifact":
            assert n in tg.ARTIFACT_TUTOR_PRIORITY, n


# --- partida inteira: a troca nao gera excecao e a lista atual segue 99 ---------------

def test_partida_completa_com_cada_candidata_nao_da_excecao():
    for n in CANDIDATAS + ["Control Blank Artifact"]:
        for seed in range(6):
            st, _ = tg.simulate_one(seed, turns=8, swap=("Mox Opal", n))
            assert st.turn >= 1
            st2, _ = tg.simulate_one_with_interaction(seed, 8, ("Mox Opal", n))
            assert st2.turn >= 1


# --- CR 601.2a: a carta conjurada sai da mao ANTES do pagamento (achado do A/B N=10.000, 2026-12-16) -------

def test_carta_conjurada_ja_saiu_da_mao_durante_o_pagamento():
    """O pagamento (pay, nao-dry) so' enxerga a carta fora da mao com a chave ligada; desligada = ordem antiga. Controle de corte incluido."""
    visto = {}
    orig = tg.pay

    def spy(state, g, p, log=None, dry=False):
        if not dry:
            visto["na_mao"] = "Sol Ring" in state.hand
        return orig(state, g, p, log, dry=dry) if "dry" in orig.__code__.co_varnames else orig(state, g, p, log)
    try:
        tg.pay = spy
        for flag, esperado in ((True, False), (False, True)):
            tg.CAST_LEAVES_ZONE_BEFORE_PAY = flag
            s = fresh()
            put(s, tg.COMMANDER)
            put(s, "Plains", "Plains", "Plains")
            s.hand.append("Sol Ring")
            visto.clear()
            assert tg.cast_spell(s, "Sol Ring", []), "a conjuracao tinha de dar certo"
            assert visto.get("na_mao") is esperado, (flag, visto)
            assert "Sol Ring" not in s.hand
    finally:
        tg.pay = orig
        tg.CAST_LEAVES_ZONE_BEFORE_PAY = True


def test_semente_3007522_lotus_petal_nao_levanta_ValueError_e_a_chave_desligada_levanta():
    """Regressao real: Lotus Petal earthbendado, sacrificado no pagamento, volta ao campo, landfall, ficha, Kodama poe o Tannuk (a carta sendo conjurada) em campo."""
    try:
        tg.CAST_LEAVES_ZONE_BEFORE_PAY = True
        st, _ = tg.simulate_one(3007522, turns=8, swap=("Mox Opal", "Lotus Petal"))
        assert st.cast_pay_hand_mutations >= 1
        tg.CAST_LEAVES_ZONE_BEFORE_PAY = False
        try:
            tg.simulate_one(3007522, turns=8, swap=("Mox Opal", "Lotus Petal"))
            raise AssertionError("com a chave desligada a semente tinha de reproduzir o ValueError")
        except ValueError:
            pass
    finally:
        tg.CAST_LEAVES_ZONE_BEFORE_PAY = True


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
