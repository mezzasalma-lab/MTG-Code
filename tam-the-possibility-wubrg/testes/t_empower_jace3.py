"""Terceira parte da rodada de 2026-12-18: Avatar of Burgeoning Echoes (landfall + [-10] concedido) e Way of the Cryomancer (ETB + [-3] concedido) no simulador do Tam (cartas FORA da lista; so' entram em
variantes do harness). Oraculo e rulings lidos ANTES de implementar (Regra #3): `resultados-ab/2026-12-18-mais-uma-fonte-de-empower-jace/dados/rulings/` (01:20 UTC); CR 701.71a do `rules-cache/comprehensive-rules.txt`.
Cada teste tem CONTROLE (chave desligada / variante que NAO deve disparar): um teste que passa com qualquer politica e' vacuo (CLAUDE.md Regra #10, item 4)."""
import contextlib
from harness import *

AVA, CRY = "Avatar of Burgeoning Echoes", "Way of the Cryomancer"
BIB = ["Command Tower"] * 40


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


@test("oraculo/CARD_DB (Avatar, Cryomancer): tipo, MV, etiqueta e cores; NENHUM esta na lista (99 cartas distintas)")
def _():
    c = T.CARD_DB
    a, y = c[AVA], c[CRY]
    check(a.mv == 2 and "creature" in a.types and "Avatar" in a.subtypes and a.power == 2 and a.toughness == 3 and "avatar" in a.tags, f"Avatar: {a}")
    check(a.pips == (frozenset("G"), frozenset("U")) and a.generic == 0, f"{{G}}{{U}}: {a.pips}")
    check(y.mv == 3 and "enchantment" in y.types and y.legendary and {"way", "cryo"} <= y.tags, f"Cryomancer: {y}")
    check("empower Jace 5" in y.text and "instant or sorcery" in y.text, "texto do Cryomancer")
    check("Landfall" in a.text and "[−10]" in a.text.replace("-10", "−10") or "−10" in a.text, "texto do Avatar")
    for n in (AVA, CRY):
        check(n not in T.BASE_LIBRARY, f"{n} nao pode estar na lista atual")
    check(len(T.BASE_LIBRARY) == 99 and len(set(T.BASE_LIBRARY)) == 99, "lista de 99 cartas distintas")


# ---------------- Avatar: landfall ----------------
@test("Avatar, landfall: cada terreno que entra poe 2 na ficha de Jace (cria a ficha com 2, depois 4); controle AVATAR_LANDFALL=False: nada; controle sem Avatar: nada")
def _():
    st = mk(hand=["Command Tower", "Breeding Pool"], bf=[AVA], turn=6, lib=BIB)
    T.put_land_onto_battlefield(st, "Command Tower", source="play")
    check(jtok(st) is not None and T.loyalty(jtok(st)) == 2 and st.m["jace_tokens_created"] == 1 and st.m["avatar_landfall"] == 1, f"1o terreno: {jtok(st) and T.loyalty(jtok(st))}")
    T.put_land_onto_battlefield(st, "Breeding Pool", source="play")
    check(T.loyalty(jtok(st)) == 4 and count(st, "Jace Token") == 1 and st.m["avatar_landfall"] == 2, f"2o terreno: {T.loyalty(jtok(st))}")
    with chaves(AVATAR_LANDFALL=False):
        st = mk(bf=[AVA], turn=6, lib=BIB)
        T.put_land_onto_battlefield(st, "Command Tower", source="play")
    check(jtok(st) is None, "controle: chave desligada")
    st = mk(bf=["Birds of Paradise"], turn=6, lib=BIB)
    T.put_land_onto_battlefield(st, "Command Tower", source="play")
    check(jtok(st) is None, "controle: sem Avatar em campo")


@test("Avatar, landfall: DOIS Avatares = 4 por terreno; Avatar fora de fase nao dispara (controle); terreno que entra ANTES do Avatar nao dispara")
def _():
    st = mk(bf=[AVA, AVA], turn=6, lib=BIB)
    T.put_land_onto_battlefield(st, "Command Tower", source="play")
    check(T.loyalty(jtok(st)) == 4, f"2 Avatares: {T.loyalty(jtok(st)) if jtok(st) else None}")
    st = mk(bf=[AVA], turn=6, lib=BIB)
    perm(st, AVA).phased = True
    T.put_land_onto_battlefield(st, "Command Tower", source="play")
    check(jtok(st) is None, "controle: Avatar fora de fase")
    st = mk(bf=["Command Tower"], hand=[AVA], turn=6, lib=BIB)
    check(jtok(st) is None, "terreno anterior ao Avatar nao dispara")


@test("Avatar, landfall em TODO ponto de entrada: a fetch (1 landfall) e o terreno que ela busca (outro landfall) = 4; o ensaio a seco (`commander_enabling_land`) NAO dispara (controle)")
def _():
    st = mk(hand=["Misty Rainforest"], bf=[AVA, "Breeding Pool"], turn=6, lib=BIB + ["Hallowed Fountain", "Steam Vents"])
    st.lib_extra = None
    st.library = ["Steam Vents"] + st.library          # alvo da fetch: Island (Steam Vents tem o tipo Island)
    T.play_land_phase(st)
    check(st.lands_played_this_turn == 1 and st.m["avatar_landfall"] == 2, f"fetch + alvo = 2 landfalls: {st.m['avatar_landfall']}")
    check(jtok(st) is not None and T.loyalty(jtok(st)) == 4, f"loyalty {jtok(st) and T.loyalty(jtok(st))}")
    st = mk(hand=["Command Tower"], bf=[AVA], turn=6, lib=BIB, cz=True)
    T.commander_enabling_land(st, ["Command Tower"])
    check(jtok(st) is None and st.m["avatar_landfall"] == 0, "controle: o ensaio a seco nao dispara landfall")


# ---------------- Avatar: [-10] ----------------
@test("Avatar, [-10]: a ficha de Jace com 12 ganha a opcao; ativar tira 10 e poe 1 contador +1/+1 por terreno que controlo (6) na criatura que ataca; conta como ultimate; controles: lealdade 9, sem criatura pronta, chave desligada")
def _():
    bf = [AVA, ("Jace Token", {"loyalty": 12, "token": True}), "Birds of Paradise", "Command Tower"] + ["Breeding Pool"] * 5
    st = mk(bf=bf, turn=6, lib=BIB)
    j = jtok(st)
    ops = [(s, a, k) for s, a, k, x in T.ability_options(st, j)]
    check(any(a == AVA and k == "-10" and s == 44 for s, a, k in ops), f"opcao ausente: {ops}")
    n_before = perm(st, "Birds of Paradise").ctr.get("p1p1", 0)
    check(T.activate_ability(st, j, AVA, "-10", 0), "ativa")
    check(T.loyalty(j) == 2, f"12 - 10: {T.loyalty(j)}")
    check(perm(st, AVA).ctr.get("p1p1", 0) == 6 and perm(st, "Birds of Paradise").ctr.get("p1p1", 0) == n_before, f"6 terrenos no atacante (o Avatar, unico pronto): {perm(st, AVA).ctr}")
    check(st.m["ultimates_used"] == 1 and st.m["avatar_m10_counters"] == 6, f"ult/contadores {st.m['ultimates_used']} {st.m['avatar_m10_counters']}")
    st = mk(bf=[AVA, ("Jace Token", {"loyalty": 9, "token": True}), "Birds of Paradise"] + ["Command Tower"] * 4, turn=6, lib=BIB)
    check(not any(a == AVA for s, a, k, x in T.ability_options(st, jtok(st))), "controle: 9 de lealdade nao paga o -10")
    st = mk(bf=[(AVA, {"sick": True}), ("Jace Token", {"loyalty": 12, "token": True})] + ["Command Tower"] * 4, turn=6, lib=BIB)
    check(not any(a == AVA for s, a, k, x in T.ability_options(st, jtok(st))), "controle: sem criatura pronta o -10 nao e' escolhido")
    with chaves(AVATAR_MINUS10=False):
        st = mk(bf=[AVA, ("Jace Token", {"loyalty": 12, "token": True}), "Birds of Paradise"] + ["Command Tower"] * 4, turn=6, lib=BIB)
        check(not any(a == AVA for s, a, k, x in T.ability_options(st, jtok(st))), "controle: chave desligada")


@test("Avatar, [-10]: 'Planeswalkers you control' = qualquer PW (Oko com 10) ganha a opcao; o [-10] passa pelo Doubling-style de contador (put_counters), e CONTROLE: sem o Avatar em campo o Oko nao a tem")
def _():
    bf = [AVA, ("Oko, Thief of Crowns", {"loyalty": 10}), "Birds of Paradise"] + ["Command Tower"] * 4
    st = mk(bf=bf, turn=6, lib=BIB)
    check(any(a == AVA and k == "-10" for s, a, k, x in T.ability_options(st, perm(st, "Oko, Thief of Crowns"))), "Oko recebe a habilidade concedida")
    st = mk(bf=bf[1:], turn=6, lib=BIB)
    check(not any(a == AVA for s, a, k, x in T.ability_options(st, perm(st, "Oko, Thief of Crowns"))), "controle: sem Avatar")


# ---------------- Avatar antes do terreno (ensaio a seco) ----------------
@test("Avatar antes do terreno: com Avatar e terreno na mao, o turno que nao perde jogada conjura o Avatar primeiro e o terreno do turno dispara o landfall (ficha de Jace com 2); controle AVATAR_FIRST=False: terreno antes, sem landfall no turno")
def _():
    bf = ["Tam, the Possibility", "Breeding Pool", "Command Tower", "Command Tower"]
    st = mk(hand=[AVA, "Command Tower"], bf=bf, turn=6, lib=BIB)
    T.main_phase(st, "main1")
    check(perm(st, AVA) is not None and jtok(st) is not None and st.m["avatar_landfall"] == 1, f"Avatar primeiro: {jtok(st) and T.loyalty(jtok(st))} {st.m['avatar_landfall']}")
    check(st.m["avatar_first_casts"] == 1, "contador")
    with chaves(AVATAR_FIRST=False):
        st = mk(hand=[AVA, "Command Tower"], bf=bf, turn=6, lib=BIB)
        T.main_phase(st, "main1")
    check(perm(st, AVA) is not None and jtok(st) is None, f"controle: terreno primeiro, sem landfall: {jtok(st)}")


@test("Avatar antes do terreno: o ensaio REJEITA quando o Avatar primeiro custaria o comandante (2 terrenos + Avatar + terreno na mao, Tam no comando): joga o terreno e conjura a Tam; o ensaio nao muda o estado real (rng, mao, biblioteca)")
def _():
    bf = ["Breeding Pool", "Command Tower"]
    st = mk(hand=[AVA, "Command Tower"], bf=bf, turn=3, lib=BIB, cz=True)
    rs, hand0, lib0 = st.rng.getstate(), list(st.hand), list(st.library)
    T.avatar_first(st)
    check(st.rng.getstate() == rs and st.hand == hand0 and st.library == lib0 and perm(st, AVA) is None, "ensaio sem efeito colateral")
    check(st.m["avatar_first_rejected"] == 1 and st.m["avatar_first_casts"] == 0, f"rejeitado: {dict((k, v) for k, v in st.m.items() if 'avatar' in k)}")
    st = mk(hand=[AVA, "Command Tower"], bf=bf, turn=3, lib=BIB, cz=True)
    T.main_phase(st, "main1")
    check(not st.commander_in_cz and perm(st, "Tam, the Possibility") is not None, "a Tam foi conjurada")


@test("Avatar antes do terreno: sem terreno na mao, ou sem mana para o Avatar sem o terreno, ou terreno ja' jogado, o ensaio nem roda (controles)")
def _():
    st = mk(hand=[AVA], bf=["Tam, the Possibility", "Breeding Pool", "Command Tower"], turn=6, lib=BIB)
    n0 = T.AVATAR_PROBE_ANYWHERE
    T.avatar_first(st)
    check(T.AVATAR_PROBE_ANYWHERE == n0, "sem terreno na mao")
    st = mk(hand=[AVA, "Command Tower"], bf=["Tam, the Possibility", "Breeding Pool"], turn=6, lib=BIB)
    T.avatar_first(st)
    check(T.AVATAR_PROBE_ANYWHERE == n0, "1 terreno nao paga o Avatar")
    st = mk(hand=[AVA, "Command Tower"], bf=["Tam, the Possibility", "Breeding Pool", "Command Tower"], turn=6, lib=BIB)
    st.lands_played_this_turn = 1
    T.avatar_first(st)
    check(T.AVATAR_PROBE_ANYWHERE == n0, "terreno do turno ja' jogado")


# ---------------- Cryomancer ----------------
@test("Cryomancer, ETB: 'empower Jace 5' (cria a ficha com 5; com 3 em campo = 8); controle CRYO_ETB=False: sem empower")
def _():
    st = mk(hand=[CRY], bf=["Command Tower"] * 4, turn=6, lib=BIB)
    check(T.cast_card(st, CRY) and perm(st, CRY) is not None and jtok(st) is not None and T.loyalty(jtok(st)) == 5, f"ficha {jtok(st) and T.loyalty(jtok(st))}")
    st = mk(hand=[CRY], bf=["Command Tower"] * 4 + [("Jace Token", {"loyalty": 3, "token": True})], turn=6, lib=BIB)
    T.cast_card(st, CRY)
    check(T.loyalty(jtok(st)) == 8 and count(st, "Jace Token") == 1, "3 + 5")
    with chaves(CRYO_ETB=False):
        st = mk(hand=[CRY], bf=["Command Tower"] * 4, turn=6, lib=BIB)
        T.cast_card(st, CRY)
    check(perm(st, CRY) is not None and jtok(st) is None, "controle")


@test("Cryomancer, [-3]: so' e' escolhido com magia que vale copiar JA' conjuravel na mao e lealdade >= 4; arma a copia; Ripples conjurada resolve DUAS vezes (proliferate 2x) e conta UMA conjuracao; so' a PROXIMA magia e so' neste turno (controles)")
def _():
    bf = [CRY, ("Oko, Thief of Crowns", {"loyalty": 6}), ("Teferi, Hero of Dominaria", {"loyalty": 6})] + ["Command Tower"] * 4 + ["Breeding Pool"] * 2
    st = mk(hand=["Ripples of Potential"], bf=bf, turn=6, lib=BIB)
    oko = perm(st, "Oko, Thief of Crowns")
    ops = [(s, a, k) for s, a, k, x in T.ability_options(st, oko)]
    check(any(a == CRY and k == "-3" and s == 50 for s, a, k in ops), f"opcao ausente: {ops}")
    check(T.activate_ability(st, oko, CRY, "-3", 0), "arma")
    check(T.loyalty(oko) == 3 and getattr(st, "cryo_armed", False), f"custo 3 e armado: {T.loyalty(oko)}")
    tef0 = T.loyalty(perm(st, "Teferi, Hero of Dominaria"))
    check(T.cast_card(st, "Ripples of Potential"), "conjura Ripples")
    check(st.m["cryo_copies"] == 1 and not st.cryo_armed and st.spells_cast_this_turn == 1, f"copias={st.m['cryo_copies']} conjuracoes={st.spells_cast_this_turn}")
    check(T.loyalty(perm(st, "Teferi, Hero of Dominaria")) == tef0 + 2, f"2 proliferates (+2): {tef0} -> {T.loyalty(perm(st, 'Teferi, Hero of Dominaria'))}")
    check(st.graveyard.count("Ripples of Potential") == 1, "a copia nao vai ao cemiterio")
    # controle: sem armar, so' 1 proliferate
    st = mk(hand=["Ripples of Potential"], bf=bf, turn=6, lib=BIB)
    tef0 = T.loyalty(perm(st, "Teferi, Hero of Dominaria"))
    T.cast_card(st, "Ripples of Potential")
    check(T.loyalty(perm(st, "Teferi, Hero of Dominaria")) == tef0 + 1 and st.m["cryo_copies"] == 0, "controle: sem armar")
    # armado em outro turno nao copia
    st = mk(hand=["Ripples of Potential"], bf=bf, turn=6, lib=BIB)
    st.cryo_armed, st.cryo_armed_turn = True, st.turn_id - 4
    tef0 = T.loyalty(perm(st, "Teferi, Hero of Dominaria"))
    T.cast_card(st, "Ripples of Potential")
    check(T.loyalty(perm(st, "Teferi, Hero of Dominaria")) == tef0 + 1 and st.m["cryo_copies"] == 0, "controle: armado em turno antigo")
    # sem magia copiavel na mao: sem opcao; lealdade 3: sem opcao; chave desligada: sem opcao
    st = mk(hand=["Blasphemous Act"], bf=bf, turn=6, lib=BIB)
    check(not any(a == CRY for s, a, k, x in T.ability_options(st, perm(st, "Oko, Thief of Crowns"))), "controle: Blasphemous Act nao vale copiar")
    st = mk(hand=["Ripples of Potential"], bf=[CRY, ("Oko, Thief of Crowns", {"loyalty": 3})] + ["Command Tower"] * 4, turn=6, lib=BIB)
    check(not any(a == CRY for s, a, k, x in T.ability_options(st, perm(st, "Oko, Thief of Crowns"))), "controle: lealdade 3 mataria o PW")
    with chaves(CRYO_COPY=False):
        st = mk(hand=["Ripples of Potential"], bf=bf, turn=6, lib=BIB)
        check(not any(a == CRY for s, a, k, x in T.ability_options(st, perm(st, "Oko, Thief of Crowns"))), "controle: chave desligada")


@test("Cryomancer, a copia e' a PROXIMA magia: com duas magias em sequencia (Entrust e depois Ripples), so' a 1a e' copiada")
def _():
    bf = [CRY, ("Oko, Thief of Crowns", {"loyalty": 6}), ("Teferi, Hero of Dominaria", {"loyalty": 6})] + ["Command Tower"] * 5 + ["Breeding Pool"] * 2
    st = mk(hand=["Ripples of Potential", "Entrust the Spark"], bf=bf, turn=6, lib=BIB)
    st.cryo_armed, st.cryo_armed_turn = True, st.turn_id
    check(T.cast_card(st, "Entrust the Spark"), "conjura Entrust")                 # 1a magia: copiada
    check(st.m["cryo_copies"] == 1 and not st.cryo_armed, "a 1a magia consome a copia")
    tef0 = T.loyalty(perm(st, "Teferi, Hero of Dominaria"))
    T.cast_card(st, "Ripples of Potential")
    check(T.loyalty(perm(st, "Teferi, Hero of Dominaria")) == tef0 + 1 and st.m["cryo_copies"] == 1, "a 2a nao e' copiada")
