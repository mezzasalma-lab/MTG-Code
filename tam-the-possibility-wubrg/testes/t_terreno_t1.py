"""Politica de terreno em T1-T2 (pedido do usuario, 2026-12-11): T1_TAPPED_LAND_FIRST, UNTAPPED_ENABLING_PICK e FETCH_TARGET_AS_LAND (a fetch vale pelo terreno que ela poe em campo). Cada teste dirigido tem CONTROLE (a chave desligada ou a variante de politica da resultado diferente),
porque um teste que passa com qualquer politica e' vacuo (CLAUDE.md Regra #10, item 4).
O pedido (literal): "Quero que o terreno no T1 seja sempre tapped a nao ser que nao haja deste tipo (triomas, etc), no simulador. Se houver um terreno que entra desvirado e uma magia importante para o T1
(ex: Esper Sentinel, Authority of the consuls, etc), isso tb e' prioridade. Caso contrario, sempre jogue um terreno virado no T1 para permitir jogar cartas melhores no T2 (especialmente geradores de mana,
sejam criaturas, artefatos ou o que for!)." """
import contextlib
from harness import *

BIB = ["Command Tower"] * 40           # biblioteca neutra (a compra do turno nao muda o estudo; so' os testes de `play_turn` compram dela)


@contextlib.contextmanager
def chaves(**kw):
    ant = {k: getattr(T, k) for k in kw}
    for k, v in kw.items():
        setattr(T, k, v)
    try:
        yield
    finally:
        for k, v in ant.items():
            setattr(T, k, v)


ANTIGA = dict(T1_TAPPED_LAND_FIRST=False, UNTAPPED_ENABLING_PICK=False, FETCH_TARGET_AS_LAND=False)       # a62dc75, bit a bit
LOTE1 = dict(FETCH_TARGET_AS_LAND=False)                                                                      # a politica do lote 1 desta rodada (a fetch conta como desvirada sem mana)


def jogada(hand, bf=(), turn=1, opps=3):
    st = mk(hand=hand, bf=bf, turn=turn, lib=BIB, opps=opps)
    T.play_land_phase(st)
    nomes = {b if isinstance(b, str) else b[0] for b in bf}
    return st, [(p.card.name, p.tapped) for p in st.battlefield if "land" in p.card.types and p.card.name not in nomes]


@test("T1 (magia importante): Zagoth Triome + Breeding Pool + Birds of Paradise: joga o Breeding Pool DESVIRADO (libera o gerador de mana de 1); a62dc75 jogava o Triome (o fallback por pontuacao ignorava a Birds)")
def _():
    st, ls = jogada(["Zagoth Triome", "Breeding Pool", "Birds of Paradise"])
    check(ls == [("Breeding Pool", False)], f"novo: {ls}")
    check(T.can_cast_name(st, "Birds of Paradise") and T.cast_card(st, "Birds of Paradise") and perm(st, "Birds of Paradise") is not None, "a Birds sai no T1")
    check(st.lpm["t1_important_untapped_plays"] == 1 and st.m["tapped_land_skipped_for_play"] == 1, f"contadores {dict(st.lpm)} {dict(st.m)}")
    with chaves(**ANTIGA):
        st0, ls0 = jogada(["Zagoth Triome", "Breeding Pool", "Birds of Paradise"])
    check(ls0 == [("Zagoth Triome", True)], f"controle (a62dc75): {ls0}")


@test("T1: Noble Hierarch tambem ({G}, gerador de mana de 1): joga o desvirado; controle com T1_MANA_GENERATORS_IMPORTANT=False joga o Triome")
def _():
    st, ls = jogada(["Zagoth Triome", "Breeding Pool", "Noble Hierarch"])
    check(ls == [("Breeding Pool", False)], str(ls))
    with chaves(T1_MANA_GENERATORS_IMPORTANT=False):
        st, ls = jogada(["Zagoth Triome", "Breeding Pool", "Noble Hierarch"])
    check(ls == [("Zagoth Triome", True)], f"sem geradores importantes: {ls}")
    check(st.lpm["t1_tapped_first_plays"] == 1 and st.lpm["t1_important_untapped_plays"] == 0, str(dict(st.lpm)))


@test("T1: Sol Ring ({1}, artefato de mana): qualquer desvirado paga; joga o Command Tower e nao o Triome")
def _():
    st, ls = jogada(["Zagoth Triome", "Command Tower", "Sol Ring"])
    check(ls == [("Command Tower", False)], str(ls))
    with chaves(T1_MANA_GENERATORS_IMPORTANT=False):
        st, ls = jogada(["Zagoth Triome", "Command Tower", "Sol Ring"])
    check(ls == [("Zagoth Triome", True)], f"controle: {ls}")


@test("T1: Oath of Nissa ({G}, nao e' gerador de mana nem esta em T1_IMPORTANT_SPELLS): o terreno de T1 e' o VIRADO; controle T1_ALL_ONE_DROPS_IMPORTANT=True joga o desvirado que paga a Oath")
def _():
    st, ls = jogada(["Zagoth Triome", "Breeding Pool", "Oath of Nissa"])
    check(ls == [("Zagoth Triome", True)], str(ls))
    check(st.lpm["t1_tapped_first_plays"] == 1, str(dict(st.lpm)))
    with chaves(T1_ALL_ONE_DROPS_IMPORTANT=True):
        st, ls = jogada(["Zagoth Triome", "Breeding Pool", "Oath of Nissa"])
    check(ls == [("Breeding Pool", False)], f"controle (todo 1-drop importante): {ls}")


@test("T1: os exemplos do usuario (Esper Sentinel, Authority of the Consuls) estao em T1_IMPORTANT_SPELLS e a chave vale para QUALQUER nome (stand-in: Oath of Nissa) ; nenhuma das duas esta na lista do Tam")
def _():
    check({"Esper Sentinel", "Authority of the Consuls"} <= set(T.T1_IMPORTANT_SPELLS), "exemplos do usuario")
    check("Esper Sentinel" not in T.CARD_DB and "Authority of the Consuls" not in T.CARD_DB, "nao estao na lista do Tam (CARD_DB)")
    with chaves(T1_IMPORTANT_SPELLS=frozenset({"Oath of Nissa"})):
        st, ls = jogada(["Zagoth Triome", "Breeding Pool", "Oath of Nissa"])
    check(ls == [("Breeding Pool", False)], f"o nome na chave vira importante: {ls}")


@test("T1: o terreno desvirado tem de LIBERAR a magia (cor): Birds ({G}) com Watery Grave (U/B) nao conta; joga o Triome")
def _():
    st, ls = jogada(["Zagoth Triome", "Watery Grave", "Birds of Paradise"])
    check(ls == [("Zagoth Triome", True)], str(ls))
    st, ls = jogada(["Zagoth Triome", "Breeding Pool", "Watery Grave", "Birds of Paradise"])
    check(ls == [("Breeding Pool", False)], f"com um terreno que da' G na mao, esse e' o escolhido: {ls}")


@test("T1: fetch nao entra no ensaio (nao da' mana em campo): Triome + Windswept Heath + Birds joga o Triome virado")
def _():
    st, ls = jogada(["Zagoth Triome", "Windswept Heath", "Birds of Paradise"])
    check(ls == [("Zagoth Triome", True)], str(ls))


@test("T1: so' terrenos VIRADOS na mao (Zagoth Triome + Spara's Headquarters): `t1_land_pick` devolve None (segue a pontuacao de sempre) e entra um virado")
def _():
    st = mk(hand=["Zagoth Triome", "Spara's Headquarters", "Birds of Paradise"], turn=1, lib=BIB)
    check(T.t1_land_pick(st, ["Zagoth Triome", "Spara's Headquarters"]) is None, "sem terreno desvirado")
    T.play_land_phase(st)
    ls = [(p.card.name, p.tapped) for p in st.battlefield]
    check(len(ls) == 1 and ls[0][1] is True, str(ls))


@test("T1: so' terrenos DESVIRADOS (Breeding Pool + Command Tower): `t1_land_pick` devolve None e joga um desvirado, pela pontuacao")
def _():
    st = mk(hand=["Breeding Pool", "Command Tower", "Birds of Paradise"], turn=1, lib=BIB)
    check(T.t1_land_pick(st, ["Breeding Pool", "Command Tower"]) is None, "sem terreno virado")
    T.play_land_phase(st)
    ls = [(p.card.name, p.tapped) for p in st.battlefield]
    check(len(ls) == 1 and ls[0][1] is False, str(ls))


@test("T1: sem magia de T1 na mao, o terreno virado vem primeiro (Triome + Breeding Pool + Garruk): joga o Triome")
def _():
    st, ls = jogada(["Zagoth Triome", "Breeding Pool", "Garruk Wildspeaker"])
    check(ls == [("Zagoth Triome", True)], str(ls))
    check(st.lpm["t1_tapped_first_plays"] == 1 and st.m["tapped_land_first_plays"] == 1, f"{dict(st.lpm)} {dict(st.m)}")


@test("T1: com o terreno ja' em campo no T1 (2o land drop, ex.: efeito de terreno extra) a politica de T1 continua valendo pela mao restante")
def _():
    st = mk(hand=["Zagoth Triome", "Breeding Pool", "Birds of Paradise"], turn=1, lib=BIB)
    st.extra_land_drops = 1
    T.play_land_phase(st)
    ls = [(p.card.name, p.tapped) for p in st.battlefield]
    check(sorted(ls) == [("Breeding Pool", False), ("Zagoth Triome", True)], str(ls))


@test("T2 (goldfish manual #7): Zagoth Triome em campo, mao Spara's Headquarters + Undergrowth Stadium + Bloom Tender, 3 oponentes: joga o Stadium DESVIRADO e o Bloom Tender sai; a62dc75 jogava o Spara's virado")
def _():
    mao = ["Spara's Headquarters", "Undergrowth Stadium", "Bloom Tender"]
    st, ls = jogada(mao, bf=["Zagoth Triome"], turn=2)
    check(ls == [("Undergrowth Stadium", False)], str(ls))
    check(T.can_cast_name(st, "Bloom Tender") and T.cast_card(st, "Bloom Tender") and perm(st, "Bloom Tender") is not None, "Bloom Tender no T2")
    check(st.lpm["enabling_untapped_plays"] == 1, str(dict(st.lpm)))
    with chaves(**ANTIGA):
        st0, ls0 = jogada(mao, bf=["Zagoth Triome"], turn=2)
    check(ls0 == [("Spara's Headquarters", True)], f"controle (a62dc75): {ls0}")
    check(not T.can_cast_name(st0, "Bloom Tender"), "controle: com o Spara's virado o Bloom Tender nao sai")
    with chaves(T1_TAPPED_LAND_FIRST=False):
        st1, ls1 = jogada(mao, bf=["Zagoth Triome"], turn=2)
    check(ls1 == ls, "so' UNTAPPED_ENABLING_PICK ligada ja' corrige o T2 (as chaves sao independentes)")


@test("T2: se o terreno desvirado NAO libera nada, o virado continua primeiro (Triome em campo; Spara's + Breeding Pool; mao so' com Garruk, 4 de mana)")
def _():
    st, ls = jogada(["Spara's Headquarters", "Breeding Pool", "Garruk Wildspeaker"], bf=["Zagoth Triome"], turn=2)
    check(ls == [("Spara's Headquarters", True)], str(ls))
    check(st.lpm["enabling_untapped_plays"] == 0, str(dict(st.lpm)))


@test("T2: entre dois desvirados que liberam, joga o de maior pontuacao (nao o primeiro da mao)")
def _():
    st = mk(hand=["Spara's Headquarters", "Command Tower", "Breeding Pool", "Bloom Tender"], bf=["Zagoth Triome"], turn=2, lib=BIB)
    cands = ["Spara's Headquarters", "Command Tower", "Breeding Pool"]
    esperado = max(["Command Tower", "Breeding Pool"], key=lambda c: (T.land_play_score(st, c), c))
    check(T.tapped_first_pick(st, cands) == esperado, f"{T.tapped_first_pick(st, cands)} != {esperado}")


@test("T3 em diante a politica nao se aplica (TAPPED_LAND_FIRST_MAX_TURN = 2): o terreno do T3 e' o mesmo com as chaves novas ligadas ou desligadas")
def _():
    mao = ["Spara's Headquarters", "Breeding Pool", "Birds of Paradise"]
    bf = ["Zagoth Triome", "Command Tower"]
    st, ls = jogada(mao, bf=bf, turn=3)
    with chaves(**ANTIGA):
        st0, ls0 = jogada(mao, bf=bf, turn=3)
    check(ls == ls0, f"{ls} != {ls0}")
    check(T.LAND_POLICY_CHANGES_ANYWHERE >= 0, "diagnostico existe")


@test("Diagnostico LAND_POLICY_CHANGES_ANYWHERE: sobe so' quando a politica nova escolhe um terreno DIFERENTE do que a62dc75 escolheria")
def _():
    T.LAND_POLICY_CHANGES_ANYWHERE = 0
    jogada(["Zagoth Triome", "Breeding Pool", "Garruk Wildspeaker"])                    # as duas politicas jogam o Triome: nao muda
    check(T.LAND_POLICY_CHANGES_ANYWHERE == 0, f"nao devia contar: {T.LAND_POLICY_CHANGES_ANYWHERE}")
    jogada(["Zagoth Triome", "Breeding Pool", "Birds of Paradise"])                      # nova: Breeding Pool; antiga: Triome
    check(T.LAND_POLICY_CHANGES_ANYWHERE == 1, f"devia contar 1: {T.LAND_POLICY_CHANGES_ANYWHERE}")
    jogada(["Spara's Headquarters", "Undergrowth Stadium", "Bloom Tender"], bf=["Zagoth Triome"], turn=2)      # nova: Stadium; antiga: Spara's
    check(T.LAND_POLICY_CHANGES_ANYWHERE == 2, f"devia contar 2: {T.LAND_POLICY_CHANGES_ANYWHERE}")
    with chaves(**ANTIGA):
        jogada(["Zagoth Triome", "Breeding Pool", "Birds of Paradise"])
    check(T.LAND_POLICY_CHANGES_ANYWHERE == 2, "chaves desligadas nunca contam")


@test("Chaves novas desligadas: `turn_land_pick` e' exatamente `tapped_first_pick` (a62dc75), inclusive os contadores")
def _():
    with chaves(**ANTIGA):
        st = mk(hand=["Zagoth Triome", "Breeding Pool", "Garruk Wildspeaker"], turn=1, lib=BIB)
        a = T.turn_land_pick(st, ["Zagoth Triome", "Breeding Pool"])
        st2 = mk(hand=["Zagoth Triome", "Breeding Pool", "Garruk Wildspeaker"], turn=1, lib=BIB)
        b = T.tapped_first_pick(st2, ["Zagoth Triome", "Breeding Pool"])
    check(a == b == "Zagoth Triome" and dict(st.m) == dict(st2.m) and not st.lpm, f"{a} {b} {dict(st.m)} {dict(st2.m)} {dict(st.lpm)}")


@test("Partida de T1 a T2 (play_turn): com Birds + Breeding Pool/Command Tower, a Birds sai no T1 e a Tam ({1}{G}{U}) sai no T2 (2 terrenos + Birds); com a chave de geradores desligada o T1 e' o Triome, a Birds nao sai no T1 e a Tam nao sai no T2")
def _():
    mao = ["Zagoth Triome", "Breeding Pool", "Birds of Paradise", "Bloom Tender", "Garruk Wildspeaker", "Chromatic Orrery", "Overwrite the Multiverse"]

    def roda(**kw):
        with chaves(**kw):
            st = mk(hand=mao, turn=0, lib=BIB)
            st.on_play = True
            T.play_turn(st)
            g1 = perm(st, "Birds of Paradise") is not None
            T.play_turn(st)
            return st, g1
    st, g1 = roda()
    check(g1, "Birds no T1")
    check(st.by_turn2[1]["gens"] == 1 and st.by_turn2[2]["gens"] == 1, str(st.by_turn2))
    check(perm(st, "Tam, the Possibility") is not None, "a Tam sai no T2 (Birds do T1 + 2 terrenos)")
    st0, g10 = roda(T1_MANA_GENERATORS_IMPORTANT=False)
    check(not g10 and perm(st0, "Zagoth Triome") is not None and perm(st0, "Tam, the Possibility") is None, "controle: T1 virou o Triome, sem Birds no T1 e sem a Tam no T2")


# ----------------------------------------------------------------------------------------------------------- FETCH_TARGET_AS_LAND (achado na medicao descritiva do replay do manual #7)
# A politica do lote 1 so' olhava terrenos da MAO que entram virados; a fetch conta como "desvirada" e ficava fora do ensaio a seco, entao uma fetch que busca TRIOME (virado) passava na frente do terreno
# desvirado que libera a magia importante (T1) ou qualquer magia (T2): 108 das 138 ocasioes restantes em 2.000 partidas.
LIB_KT = ["Ketria Triome", "Breeding Pool"] + ["Command Tower"] * 30            # alvos de Windswept Heath (Forest ou Plains) e Wooded Foothills (Mountain ou Forest)


def jogada_lib(hand, lib, bf=(), turn=1):
    st = mk(hand=hand, bf=bf, turn=turn, lib=lib, opps=3)
    T.play_land_phase(st)
    nomes = {b if isinstance(b, str) else b[0] for b in bf}
    return st, [(p.card.name, p.tapped) for p in st.battlefield if "land" in p.card.types and p.card.name not in nomes]


@test("Fetch (T1, magia importante): Windswept Heath + Bountiful Promenade + Noble Hierarch: joga o Promenade DESVIRADO (a fetch buscaria o Ketria Triome, virado); lote 1 e a62dc75 jogavam a fetch e o Hierarch nao saia")
def _():
    mao = ["Windswept Heath", "Bountiful Promenade", "Noble Hierarch"]
    st, ls = jogada_lib(mao, LIB_KT)
    check(ls == [("Bountiful Promenade", False)], f"novo: {ls}")
    check(T.can_cast_name(st, "Noble Hierarch") and T.cast_card(st, "Noble Hierarch") and perm(st, "Noble Hierarch") is not None, "o Hierarch sai no T1")
    check(st.lpm["t1_important_untapped_plays"] == 1, str(dict(st.lpm)))
    with chaves(**LOTE1):
        st1, ls1 = jogada_lib(mao, LIB_KT)
    check(ls1 == [("Ketria Triome", True)] and not T.can_cast_name(st1, "Noble Hierarch"), f"controle (lote 1): {ls1}")
    with chaves(**ANTIGA):
        st0, ls0 = jogada_lib(mao, LIB_KT)
    check(ls0 == [("Ketria Triome", True)], f"controle (a62dc75): {ls0}")


@test("Fetch (T1, nada importante): Windswept Heath + Command Tower + Garruk: a fetch que busca triome e' o terreno VIRADO do T1 (a regra do usuario); lote 1 e a62dc75 jogavam o Command Tower")
def _():
    mao = ["Windswept Heath", "Command Tower", "Garruk Wildspeaker"]
    st, ls = jogada_lib(mao, LIB_KT)
    check(ls == [("Ketria Triome", True)], f"novo: {ls}")
    check(st.lpm["t1_tapped_first_plays"] == 1, str(dict(st.lpm)))
    with chaves(**LOTE1):
        ls1 = jogada_lib(mao, LIB_KT)[1]
    check(ls1 == [("Command Tower", False)], f"controle (lote 1): {ls1}")


@test("Fetch (T1): fetch que busca terreno DESVIRADO e libera a magia importante conta como terreno desvirado: Windswept Heath + Zagoth Triome + Birds, biblioteca so' com Breeding Pool: joga a fetch (Birds sai); lote 1 jogava o Triome")
def _():
    mao = ["Windswept Heath", "Zagoth Triome", "Birds of Paradise"]
    lib = ["Breeding Pool"] + ["Command Tower"] * 30
    st, ls = jogada_lib(mao, lib)
    check(ls == [("Breeding Pool", False)], f"novo: {ls}")
    check(T.can_cast_name(st, "Birds of Paradise"), "a Birds sai no T1")
    with chaves(**LOTE1):
        st1, ls1 = jogada_lib(mao, lib)
    check(ls1 == [("Zagoth Triome", True)] and not T.can_cast_name(st1, "Birds of Paradise"), f"controle (lote 1): {ls1}")


@test("Fetch sem alvo (biblioteca sem Forest/Plains) ou com vida <= 3: `fetch_landing` e' None e a politica a ignora (nao conta como virado nem como terreno que libera)")
def _():
    st = mk(hand=["Windswept Heath", "Zagoth Triome", "Birds of Paradise"], turn=1, lib=["Command Tower"] * 30)
    check(T.fetch_landing(st, "Windswept Heath") is None and T.land_probe(st, "Windswept Heath") is None, "sem alvo")
    check(T.land_play_enters_tapped(st, "Windswept Heath") is False, "sem alvo = nao entra virado")
    check(T.t1_land_pick(st, ["Windswept Heath", "Zagoth Triome"]) is None or T.t1_land_pick(st, ["Windswept Heath", "Zagoth Triome"]) == "Zagoth Triome", "nao quebra")
    st2 = mk(hand=["Windswept Heath"], turn=1, lib=LIB_KT, life=3)
    check(T.fetch_landing(st2, "Windswept Heath") is None, "vida <= 3: a fetch nao quebra (mesma condicao de play_land_phase)")
    st3 = mk(hand=["Windswept Heath"], turn=1, lib=LIB_KT)
    check(T.fetch_landing(st3, "Windswept Heath") == "Ketria Triome" or T.fetch_landing(st3, "Windswept Heath") == "Breeding Pool", "com alvo, devolve um deles")
    with chaves(FETCH_TARGET_AS_LAND=False):
        check(T.land_probe(st3, "Windswept Heath") is None and T.land_play_enters_tapped(st3, "Windswept Heath") is False, "chave desligada: a fetch e' desvirada sem mana (lote 1)")


@test("Fetch (T2, goldfish medido): Watery Grave em campo; mao Promenade, Wooded Foothills, Fire-Lit Thicket, Ripples of Potential...; biblioteca com Jetmir's Garden: joga o Promenade (Ripples sai); lote 1 e a62dc75 jogavam a fetch -> Jetmir's Garden virado, nada sai")
def _():
    mao = ["Ripples of Potential", "Bountiful Promenade", "Wooded Foothills", "Professor Dellian Fel", "Overwrite the Multiverse", "Saheeli, Sublime Artificer", "Fire-Lit Thicket", "Ichormoon Gauntlet"]
    lib = ["Jetmir's Garden", "Ketria Triome"] + ["Command Tower"] * 30
    st, ls = jogada_lib(mao, lib, bf=["Watery Grave"], turn=2)
    check(ls == [("Bountiful Promenade", False)] and T.can_cast_name(st, "Ripples of Potential"), f"novo: {ls}")
    check(st.lpm["enabling_untapped_plays"] == 1, str(dict(st.lpm)))
    for nome, kw in (("lote 1", LOTE1), ("a62dc75", ANTIGA)):
        with chaves(**kw):
            st1, ls1 = jogada_lib(mao, lib, bf=["Watery Grave"], turn=2)
        check(ls1 == [("Jetmir's Garden", True)] and not T.can_cast_name(st1, "Ripples of Potential"), f"controle ({nome}): {ls1}")


@test("Fetch (T2, goldfish medido): Zagoth Triome em campo; mao Breeding Pool, Windswept Heath, Stomping Ground, Fellwar Stone...: joga um choque desvirado (Fellwar Stone sai); lote 1 jogava a fetch -> Jetmir's Garden virado")
def _():
    mao = ["Fellwar Stone", "Breeding Pool", "Windswept Heath", "Stomping Ground", "Way of the Paradox", "Tezzeret the Seeker", "Garruk Wildspeaker", "Watery Grave"]
    lib = ["Jetmir's Garden", "Zagoth Triome"] + ["Command Tower"] * 30
    st, ls = jogada_lib(mao, lib, bf=["Zagoth Triome"], turn=2)
    check(len(ls) == 1 and ls[0][1] is False and T.can_cast_name(st, "Fellwar Stone"), f"novo: {ls}")
    with chaves(**LOTE1):
        st1, ls1 = jogada_lib(mao, lib, bf=["Zagoth Triome"], turn=2)
    check(ls1 == [("Jetmir's Garden", True)] and not T.can_cast_name(st1, "Fellwar Stone"), f"controle (lote 1): {ls1}")


@test("Fetch (T2): com so' fetch que busca terreno virado e NENHUM terreno desvirado que libere magia, a escolha e' a de sempre (a62dc75): so' protegi o terreno que libera, nao criei tapped-first para a fetch")
def _():
    mao = ["Wooded Foothills", "Command Tower", "Garruk Wildspeaker"]            # Garruk custa 4: o Command Tower nao libera nada no T2 (2 terrenos)
    st, ls = jogada_lib(mao, LIB_KT, bf=["Watery Grave"], turn=2)
    with chaves(**ANTIGA):
        st0, ls0 = jogada_lib(mao, LIB_KT, bf=["Watery Grave"], turn=2)
    check(ls == ls0, f"{ls} != {ls0}")
    check(st.lpm["enabling_untapped_plays"] == 0, str(dict(st.lpm)))


@test("FETCH_TARGET_AS_LAND ligada sozinha (as outras duas desligadas) nao muda nada: e' a62dc75 em T1 e T2")
def _():
    with chaves(T1_TAPPED_LAND_FIRST=False, UNTAPPED_ENABLING_PICK=False, FETCH_TARGET_AS_LAND=True):
        a = jogada_lib(["Windswept Heath", "Bountiful Promenade", "Noble Hierarch"], LIB_KT)[1]
        b = jogada_lib(["Ripples of Potential", "Bountiful Promenade", "Wooded Foothills"], ["Jetmir's Garden", "Ketria Triome"] + ["Command Tower"] * 30, bf=["Watery Grave"], turn=2)[1]
    with chaves(**ANTIGA):
        a0 = jogada_lib(["Windswept Heath", "Bountiful Promenade", "Noble Hierarch"], LIB_KT)[1]
        b0 = jogada_lib(["Ripples of Potential", "Bountiful Promenade", "Wooded Foothills"], ["Jetmir's Garden", "Ketria Triome"] + ["Command Tower"] * 30, bf=["Watery Grave"], turn=2)[1]
    check(a == a0 and b == b0, f"{a} {a0} {b} {b0}")


@test("O alvo que a politica PREVE para a fetch (`fetch_landing`) e' o MESMO que `crack_fetch` escolhe: 300 partidas, toda fetch quebrada confere (e ha' ao menos 1: o teste nao e' vacuo)")
def _():
    orig = T.put_land_onto_battlefield
    pred = [None]
    cont = {"quebradas": 0, "iguais": 0}

    def wrap(state, name, source="play"):
        if source == "play" and T.LANDS[name]["kind"] == "fetch" and not state.ghost:
            pred[0] = T.fetch_landing(state, name)
        elif source == "fetch" and pred[0] is not None and not state.ghost:
            cont["quebradas"] += 1
            cont["iguais"] += (pred[0] == name)
            pred[0] = None
        return orig(state, name, source)
    T.put_land_onto_battlefield = wrap
    try:
        for seed in range(1, 301):
            T.simulate_one(seed, 3)
    finally:
        T.put_land_onto_battlefield = orig
    check(cont["quebradas"] >= 20, f"poucas fetches quebradas para provar algo: {cont}")
    check(cont["iguais"] == cont["quebradas"], f"o alvo previsto difere do buscado: {cont}")


@test("Diagnostico LAND_POLICY_CHANGES_ANYWHERE conta a fetch: Windswept Heath + Promenade + Noble Hierarch (nova: Promenade; a62dc75: fetch) sobe 1; com as 3 chaves desligadas nao sobe")
def _():
    T.LAND_POLICY_CHANGES_ANYWHERE = 0
    jogada_lib(["Windswept Heath", "Bountiful Promenade", "Noble Hierarch"], LIB_KT)
    check(T.LAND_POLICY_CHANGES_ANYWHERE == 1, f"devia contar 1: {T.LAND_POLICY_CHANGES_ANYWHERE}")
    with chaves(**ANTIGA):
        jogada_lib(["Windswept Heath", "Bountiful Promenade", "Noble Hierarch"], LIB_KT)
    check(T.LAND_POLICY_CHANGES_ANYWHERE == 1, "chaves desligadas nunca contam")
