"""Candidatas de Empower Jace da rodada de 2026-12-18 no simulador do Tam (cartas FORA da lista; entram so' em variantes do harness): Way of the Mentor, Protege's Awakening, Jace's Machinations e
Jace, Reality Sculptor, mais a chave `FOOD_SACRIFICE_LIFE` (lacuna da base: o Food nunca dava vida).
Oraculo e rulings lidos ANTES de implementar (Regra #3): `resultados-ab/2026-12-18-mais-uma-fonte-de-empower-jace/dados/rulings/` e `scryfall-cache/oracle-cache.json`; CR 701.71a (empower Jace) do
`rules-cache/comprehensive-rules.txt`. Cada teste tem CONTROLE (chave desligada, variante que NAO deve disparar): um teste que passa com qualquer politica e' vacuo (CLAUDE.md Regra #10, item 4)."""
import contextlib
from harness import *

MENT, PRO, MACH, JRS = "Way of the Mentor", "Protege's Awakening", "Jace's Machinations", "Jace, Reality Sculptor"
BIB = ["Command Tower"] * 40
U_LANDS = ["Steam Vents", "Watery Grave", "Hallowed Fountain", "Breeding Pool", "Ketria Triome", "Zagoth Triome"]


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


def jtok(st):
    return perm(st, "Jace Token")


@test("oraculo/CARD_DB: as 4 candidatas existem no CARD_DB com tipo, MV e etiqueta certos e NAO estao na lista (99 cartas, nenhuma duplicada)")
def _():
    c = T.CARD_DB
    check("enchantment" in c[MENT].types and c[MENT].legendary and c[MENT].mv == 3 and "way" in c[MENT].tags and "mentor" in c[MENT].tags, f"{c[MENT]}")
    check("sorcery" in c[PRO].types and c[PRO].mv == 4 and "protege" in c[PRO].tags, f"{c[PRO]}")
    check("instant" in c[MACH].types and c[MACH].mv == 3 and "machinations" in c[MACH].tags, f"{c[MACH]}")
    check("planeswalker" in c[JRS].types and "Jace" in c[JRS].subtypes and c[JRS].mv == 5 and c[JRS].legendary and c[JRS].loyalty == 5, f"{c[JRS]}")
    for n in (MENT, PRO, MACH, JRS):
        check(n not in T.BASE_LIBRARY, f"{n} nao pode estar na lista atual")
    check(len(T.BASE_LIBRARY) == 99 and len(set(T.BASE_LIBRARY)) == 99, f"lista de 99 cartas distintas: {len(T.BASE_LIBRARY)} / {len(set(T.BASE_LIBRARY))}")


# ---------------- Way of the Mentor ----------------
def cast_mentor(bf=(), hand=(MENT,)):
    st = mk(hand=list(hand), bf=["Hallowed Fountain", "Steam Vents", "Watery Grave"] + list(bf), turn=6, lib=BIB, phase="main1")
    ok = T.cast_card(st, MENT)
    return st, ok


@test("Mentor ETB (clausula 1): 'empower Jace 5': sem ficha de Jace cria uma com 5; com a ficha em campo (2) vai pra 7 sem criar outra; controle MENTOR_EMPOWER=False nao poe nada")
def _():
    st, ok = cast_mentor()
    check(ok and perm(st, MENT) is not None, "Mentor em campo")
    check(jtok(st) is not None and T.loyalty(jtok(st)) == 5, f"ficha com 5: {jtok(st) and T.loyalty(jtok(st))}")
    check(st.m["jace_tokens_created"] == 1, "1 ficha criada")
    st, ok = cast_mentor(bf=[("Jace Token", {"loyalty": 2, "token": True})])
    check(count(st, "Jace Token") == 1 and T.loyalty(jtok(st)) == 7, f"2 -> 7: {T.loyalty(jtok(st))}")
    with chaves(MENTOR_EMPOWER=False):
        st, ok = cast_mentor()
    check(ok and perm(st, MENT) is not None and jtok(st) is None, "controle: sem empower")


@test("Mentor (clausula 2): 'Whenever you gain life, put a loyalty counter on each planeswalker you control': 1 contador em CADA PW (incl. a ficha de Jace) por EVENTO de ganho, qualquer quantia; controles: sem Mentor, MENTOR_LIFEGAIN=False, ganho de 0")
def _():
    bf = [MENT, ("Ajani Unrelenting", {"loyalty": 5}), ("Jace Token", {"loyalty": 2, "token": True}), ("Teferi, Hero of Dominaria", {"loyalty": 4})]
    st = mk(bf=bf, turn=6, lib=BIB)
    T.gain_life(st, 3, "teste")
    check((loy(st, "Ajani Unrelenting"), loy(st, "Jace Token"), loy(st, "Teferi, Hero of Dominaria")) == (6, 3, 5), f"{(loy(st, 'Ajani Unrelenting'), loy(st, 'Jace Token'), loy(st, 'Teferi, Hero of Dominaria'))}")
    check(st.m["mentor_triggers"] == 1, f"1 gatilho: {st.m['mentor_triggers']}")
    T.gain_life(st, 1, "teste")
    T.gain_life(st, 0, "teste")
    check(loy(st, "Ajani Unrelenting") == 7 and st.m["mentor_triggers"] == 2, "2 eventos de ganho (o de 0 nao conta)")
    st = mk(bf=[x for x in bf if x != MENT], turn=6, lib=BIB)
    T.gain_life(st, 3, "teste")
    check(loy(st, "Ajani Unrelenting") == 5, "controle: sem Mentor em campo")
    with chaves(MENTOR_LIFEGAIN=False):
        st = mk(bf=bf, turn=6, lib=BIB)
        T.gain_life(st, 3, "teste")
    check(loy(st, "Ajani Unrelenting") == 5 and st.m["mentor_triggers"] == 0, "controle: chave desligada")


@test("Mentor x Way of the Paradox (fonte de vida real da lista: 1 vida por ativacao de lealdade): ativar o Ajani +1 com Paradox e Mentor em campo poe +1 em cada PW alem do proprio +1; controle sem Mentor")
def _():
    def cena(com_mentor):
        bf = ["Way of the Paradox", ("Ajani Unrelenting", {"loyalty": 5}), ("Jace Token", {"loyalty": 2, "token": True})] + ([MENT] if com_mentor else [])
        st = mk(bf=bf, turn=6, lib=BIB)
        check(T.activate_ability(st, perm(st, "Ajani Unrelenting"), "Ajani Unrelenting", "+1", 0) is not False, "ativou")
        return st
    st = cena(True)
    st0 = cena(False)
    check(st.m["mentor_triggers"] >= 1, f"gatilho do Mentor: {st.m['mentor_triggers']}")
    check(T.loyalty(jtok(st)) == T.loyalty(jtok(st0)) + st.m["mentor_triggers"], f"ficha {T.loyalty(jtok(st))} vs controle {T.loyalty(jtok(st0))}")
    check(st0.m["mentor_triggers"] == 0, "controle: sem Mentor nenhum gatilho")


# ---------------- Protege's Awakening ----------------
def cast_protege(hand=(PRO,), bf=()):
    st = mk(hand=list(hand) + ["Birds of Paradise"], bf=U_LANDS[:4] + list(bf), turn=6, lib=BIB + ["Sol Ring"], phase="main1")
    n0 = len(st.hand)
    ok = T.cast_card(st, PRO)
    return st, ok, n0


@test("Protege's Awakening: 'Empower Jace 6. Draw a card.': cria a ficha com 6 (ou soma 6 a uma existente) E compra 1; vai pro cemiterio; controles: PROTEGE_EMPOWER=False, PROTEGE_DRAW=False")
def _():
    st, ok, n0 = cast_protege()
    check(ok and PRO in st.graveyard, "resolveu e foi pro cemiterio")
    check(jtok(st) is not None and T.loyalty(jtok(st)) == 6, f"ficha com 6: {jtok(st) and T.loyalty(jtok(st))}")
    check(len(st.hand) == n0 - 1 + 1, f"comprou 1 (mao {n0} -> {len(st.hand)})")
    check(st.m["protege_resolved"] == 1, "contador")
    st, ok, n0 = cast_protege(bf=[("Jace Token", {"loyalty": 3, "token": True})])
    check(count(st, "Jace Token") == 1 and T.loyalty(jtok(st)) == 9, "3 -> 9 na mesma ficha")
    with chaves(PROTEGE_EMPOWER=False):
        st, ok, n0 = cast_protege()
    check(jtok(st) is None and len(st.hand) == n0, "controle sem empower: nao cria ficha, mas compra 1 (a mao fecha igual)")
    with chaves(PROTEGE_DRAW=False):
        st, ok, n0 = cast_protege()
    check(T.loyalty(jtok(st)) == 6 and len(st.hand) == n0 - 1, "controle sem compra: empower sim, mao -1")


# ---------------- Jace's Machinations ----------------
def cast_mach(bf=(), phase="main1", hand=(MACH,)):
    st = mk(hand=list(hand), bf=U_LANDS[:3] + list(bf), turn=6, lib=BIB, phase=phase)
    return st, T.cast_card(st, MACH)


@test("Machinations na MINHA fase principal: 'Empower Jace 8' resolve (cria a ficha com 8 / soma 8 a uma ficha existente); a clausula de instante NAO abre janela no meu turno (ruling: so' 1 ativacao por permanente); controle MACH_EMPOWER=False")
def _():
    st, ok = cast_mach()
    check(ok and MACH in st.graveyard and jtok(st) is not None and T.loyalty(jtok(st)) == 8, f"{jtok(st) and T.loyalty(jtok(st))}")
    check(not getattr(st, "mach_window", False), "sem janela no meu turno")
    st, ok = cast_mach(bf=[("Jace Token", {"loyalty": 1, "token": True})])
    check(count(st, "Jace Token") == 1 and T.loyalty(jtok(st)) == 9, "1 -> 9")
    with chaves(MACH_EMPOWER=False):
        st, ok = cast_mach()
    check(ok and jtok(st) is None, "controle: sem empower")


@test("Machinations: cast_gate segue a politica (padrao: conjura no meu turno; MACH_OPP_TURN: so' no turno do oponente); a politica MACH_OPP_TURN conjura no turno do 1o oponente com o mana que sobrou, com a janela aberta so' para PWs de subtipo Jace, UMA ativacao cada")
def _():
    st = mk(hand=[MACH], bf=U_LANDS[:3], turn=6, lib=BIB, phase="main1")
    check(T.cast_gate(st, MACH) is True, "padrao: conjura no meu turno")
    with chaves(MACH_OPP_TURN=True):
        check(T.cast_gate(st, MACH) is False, "MACH_OPP_TURN: nao conjura no meu turno")

    def cena():
        st = mk(hand=[MACH], bf=U_LANDS[:3] + [("Jace Token", {"loyalty": 2, "token": True}), ("Ajani Unrelenting", {"loyalty": 5})], turn=6, lib=BIB + ["Sol Ring"] * 5, phase="end")
        st.m["x"] = 0
        return st
    with chaves(MACH_OPP_TURN=True):
        st = cena()
        o = st.opps[0]
        ok = T.try_machinations_opp_turn(st, o)
        check(ok and MACH in st.graveyard and st.phase == "end", f"conjurada, fase restaurada: {st.phase}")
        check(st.m["machinations_cast_in_opp_turn"] == 1 and getattr(st, "mach_window", False) is True, "janela aberta")
        j = jtok(st)
        check(j.acts == 1 and j.acts_turn_id == st.turn_id, f"a ficha de Jace ativou 1 vez no turno do oponente (acts={j.acts})")
        check(T.loyalty(j) == 7, f"2 +8 empower -3 (comprar) = 7: {T.loyalty(j)}")
        aj = perm(st, "Ajani Unrelenting")
        check(aj.acts == 0 or aj.acts_turn_id != st.turn_id, "Ajani NAO e' Jace: nao ativou")
        n = T.loyalty(j)
        T.activate_planeswalkers(st, window="opp")
        check(T.loyalty(j) == n, "segunda passada: sem 2a ativacao (so' 1 por permanente)")
        # fecha a janela no fim do turno do oponente
        st2 = cena()
        T.opponent_turn(st2, st2.opps[0])
        check(MACH in st2.graveyard and getattr(st2, "mach_window", False) is False, "opponent_turn: conjurada e janela FECHADA no fim")
    st3 = cena()
    T.opponent_turn(st3, st3.opps[0])
    check(MACH in st3.hand and T.loyalty(jtok(st3)) == 2, "controle: chave desligada -> a carta fica na mao, a ficha nao mexe")


@test("Machinations: sem mana pra {2}{U} no turno do oponente nao conjura (controle: com mana conjura); em MACH_OPP_TURN a janela so' existe depois do cast e nao vaza pro turno seguinte")
def _():
    with chaves(MACH_OPP_TURN=True):
        st = mk(hand=[MACH], bf=U_LANDS[:2] + [("Jace Token", {"loyalty": 2, "token": True})], turn=6, lib=BIB, phase="end")
        check(T.try_machinations_opp_turn(st, st.opps[0]) is False and MACH in st.hand, "so' 2 terrenos: nao")
        st = mk(hand=[MACH], bf=U_LANDS[:3] + [("Jace Token", {"loyalty": 2, "token": True})], turn=6, lib=BIB, phase="end")
        check(T.try_machinations_opp_turn(st, st.opps[0]) is True, "3 terrenos: sim")
        st.turn_id += 1       # turno seguinte (de outro oponente / meu)
        check(T.pw_can_activate(st, jtok(st), "main") is True, "no meu turno a ficha ativa como sempre")


@test("Machinations x emblema do Teferi, Temporal Archmage: o comportamento ANTIGO da janela 'opp' fica igual (todo PW ativa 1 vez); sem emblema e sem Machinations a janela 'opp' e' fechada")
def _():
    st = mk(bf=[("Ajani Unrelenting", {"loyalty": 5}), ("Jace Token", {"loyalty": 2, "token": True})], turn=6, lib=BIB)
    check(T.pw_can_activate(st, perm(st, "Ajani Unrelenting"), "opp") is False and T.pw_can_activate(st, jtok(st), "opp") is False, "sem janela: ninguem")
    st.emblems.add("teferi_ta") if isinstance(st.emblems, set) else st.emblems.append("teferi_ta")
    check(T.pw_can_activate(st, perm(st, "Ajani Unrelenting"), "opp") is True, "emblema: todo PW")


# ---------------- Jace, Reality Sculptor ----------------
def jrs(bf=(), **kw):
    return mk(bf=[(JRS, {"loyalty": kw.pop("L", 5)})] + list(bf), turn=kw.pop("turn", 6), lib=BIB, **kw)


@test("Jace RS +1: 'Empower Jace X, X = Islands que controlo' (tipo Island pelo type_line: Steam Vents, Watery Grave, Hallowed Fountain, Breeding Pool, triomes Ketria/Zagoth contam; Stomping Ground/Command Tower NAO); +1 de lealdade propria")
def _():
    lands = ["Steam Vents", "Watery Grave", "Hallowed Fountain", "Stomping Ground", "Command Tower", "Zagoth Triome"]
    st = jrs(bf=lands)
    check(T.islands_controlled(st) == 4, f"4 Islands: {T.islands_controlled(st)}")
    check(T.activate_ability(st, perm(st, JRS), JRS, "+1", 0) is not False, "ativou")
    check(loy(st, JRS) == 6 and jtok(st) is not None and T.loyalty(jtok(st)) == 4, f"Jace RS 6, ficha com 4: {loy(st, JRS)} / {jtok(st) and T.loyalty(jtok(st))}")
    check(st.m["jace_rs_plus1_islands"] == 4, "contador de Islands")
    with chaves(JACERS_PLUS1=False):
        st = jrs(bf=lands)
        T.activate_ability(st, perm(st, JRS), JRS, "+1", 0)
    check(jtok(st) is None and loy(st, JRS) == 6, "controle: sem empower (a ficha nao nasce)")
    st = jrs(bf=["Stomping Ground", "Command Tower"])
    T.activate_ability(st, perm(st, JRS), JRS, "+1", 0)
    check(jtok(st) is None, "controle: 0 Islands -> X = 0 -> nenhuma ficha")


@test("Jace RS +1: um Island FASE FORA nao conta (nao e' controlado de verdade); controle em fase conta")
def _():
    st = jrs(bf=["Steam Vents", "Watery Grave"])
    check(T.islands_controlled(st) == 2, "2")
    perm(st, "Steam Vents").phased = True
    check(T.islands_controlled(st) == 1, "fora de fase: 1")


@test("Jace RS -3: 'until your next turn, attackers get -5/-0': o combate de um oponente com um atacante 7/7 tira 5 de poder (so' neste combate, restaurado depois) e o PW perde menos lealdade; controle JACERS_MINUS3=False e controle sem ativar o -3")
def _():
    def cena(ativa, chave):
        with chaves(JACERS_MINUS3=chave):
            st = mk(bf=[(JRS, {"loyalty": 5}), ("Garruk Wildspeaker", {"loyalty": 9})], turn=6, lib=BIB, res=True)   # sem o Ajani: ele cria um Cadet em toda ativacao e o Cadet bloquearia
            st.attention = True
            c = add_opp_creature(st, 1, p=7, t=7)
            if ativa:
                T.activate_ability(st, perm(st, JRS), JRS, "-3", 0)
            before = sum(T.loyalty(p) for p in T.pws(st)) if hasattr(T, "pws") else 0
            T.opponent_combat(st, st.opps[0])
            return st, c, before, sum(T.loyalty(p) for p in T.pws(st))
    st, c, b, a = cena(True, True)
    check(c["p"] == 7, f"poder restaurado depois do combate: {c['p']}")
    check(st.m["jace_rs_shield_power_cut"] == 5, f"5 de poder cortados: {st.m['jace_rs_shield_power_cut']}")
    perda = b - a
    st2, c2, b2, a2 = cena(True, False)
    check(st2.m["jace_rs_shield_power_cut"] == 0 and (b2 - a2) > perda, f"controle chave desligada: perda {b2 - a2} > com escudo {perda}")
    st3, c3, b3, a3 = cena(False, True)
    check(st3.m["jace_rs_shield_power_cut"] == 0 and (b3 - a3) > perda, f"controle sem ativar o -3: perda {b3 - a3} > com escudo {perda}")


@test("Jace RS 0: 'Activate only if there are 25+ loyalty counters among Jaces you control': so' e' oferecida com a soma de lealdade dos Jaces >= 25 (Jace RS + ficha); metrica proxy (a biblioteca do oponente nao e' modelada); controles: 24 nao, chave desligada nao")
def _():
    def opcoes(L_rs, L_tok, chave=True):
        with chaves(JACERS_ZERO=chave):
            st = mk(bf=[(JRS, {"loyalty": L_rs}), ("Jace Token", {"loyalty": L_tok, "token": True})], turn=6, lib=BIB)
            return st, [(o[1], o[2]) for o in T.ability_options(st, perm(st, JRS))]
    st, o = opcoes(10, 15)
    check((JRS, "0") in o, f"25 -> oferece o 0: {o}")
    check(T.jace_loyalty_total(st) == 25, "soma 25")
    st, o = opcoes(10, 14)
    check((JRS, "0") not in o, f"24 -> nao oferece: {o}")
    st, o = opcoes(10, 15, chave=False)
    check((JRS, "0") not in o, "chave desligada -> nao oferece")
    st, o = opcoes(10, 15)
    check(T.activate_ability(st, perm(st, JRS), JRS, "0", 0) is not False and st.m["jace_rs_zero_activations"] == 1, "ativou como proxy (1)")


@test("Jace RS + Tam: a ficha de Jace e a Jace RS sao do MESMO tipo de PW (Jace): contam 1 so' pro X da Tam (controle: com um Ajani sao 2)")
def _():
    st = mk(bf=[(JRS, {"loyalty": 5}), ("Jace Token", {"loyalty": 2, "token": True})], turn=6, lib=BIB)
    check(T.pw_types(st) == 1, f"1 tipo: {T.pw_types(st)}")
    st = mk(bf=[(JRS, {"loyalty": 5}), ("Jace Token", {"loyalty": 2, "token": True}), ("Ajani Unrelenting", {"loyalty": 5})], turn=6, lib=BIB)
    check(T.pw_types(st) == 2, "controle: 2 tipos")


# ---------------- Food (lacuna da base) ----------------
def food_cena(com_mentor=True, extra=()):
    bf = U_LANDS[:2] + ["Food Token", ("Ajani Unrelenting", {"loyalty": 5}), ("Jace Token", {"loyalty": 2, "token": True})] + ([MENT] if com_mentor else []) + list(extra)
    return mk(bf=bf, turn=6, lib=BIB, phase="main2")


@test("Food (lacuna da base, chave FOOD_SACRIFICE_LIFE): '{2},{T}, Sacrifice: gain 3 life' so' com um gatilho de vida em campo e 2 de mana ociosa no 2o main; ganha 3, o Food some, o Mentor dispara; controles: chave desligada (padrao), sem Mentor, sem mana, Food virado em Elk")
def _():
    with chaves(FOOD_SACRIFICE_LIFE=True):
        st = food_cena()
        v0 = st.life
        check(T.act_food_life(st) is True, "ativou")
        check(st.life == v0 + 3 and count(st, "Food Token") == 0 and st.m["food_sacrifices"] == 1, f"vida {v0}->{st.life}, Food {count(st, 'Food Token')}")
        check(loy(st, "Ajani Unrelenting") == 6 and st.m["mentor_triggers"] == 1, "o Mentor disparou")
        st = food_cena(com_mentor=False)
        check(T.act_food_life(st) is False and count(st, "Food Token") == 1, "controle: sem gatilho de vida nao gasta o Food")
        st = mk(bf=["Steam Vents", "Food Token", MENT], turn=6, lib=BIB, phase="main2")
        check(T.act_food_life(st) is False, "controle: so' 1 de mana, sem os {2}")
        st = food_cena()
        f = perm(st, "Food Token")
        f.base_pt = (3, 3)
        check(T.act_food_life(st) is False, "controle: Food animado (Elk) nao tem a habilidade")
    st = food_cena()
    check(T.FOOD_SACRIFICE_LIFE is False and T.act_food_life(st) is False and count(st, "Food Token") == 1, "controle: chave desligada (padrao)")
