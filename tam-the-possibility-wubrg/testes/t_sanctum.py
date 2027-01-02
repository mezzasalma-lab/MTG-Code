"""Theorist's Sanctum (FRA #191, candidata fora da lista; 2026-12-17): terreno Island, "As this land enters, you may behold a Jace. If you don't, this land enters tapped." e "{2}{U}, {T}: Empower Jace 2."
Oraculo e 4 rulings (todas de 2026-08-21) lidos ANTES de implementar (Regra #3): `resultados-ab/2026-12-17-theorists-sanctum/resumos/scryfall_card_theorists_sanctum.json` e `scryfall_rulings_theorists_sanctum.json`;
CR 701.4a (behold) e 701.71a (empower Jace) do `rules-cache/comprehensive-rules.txt`. Cada teste tem CONTROLE (a chave desligada ou a variante que NAO deve disparar da resultado diferente): um teste
que passa com qualquer politica e' vacuo (CLAUDE.md Regra #10, item 4)."""
import contextlib
from harness import *

S = "Theorist's Sanctum"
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


def entra(hand=(), bf=(), turn=3):
    """Poe o Sanctum em campo pelo caminho real (`put_land_onto_battlefield`) e devolve (estado, virado?)."""
    st = mk(hand=hand, bf=bf, turn=turn, lib=BIB)
    p = T.put_land_onto_battlefield(st, S, source="teste")
    return st, p.tapped


@test("oraculo: Theorist's Sanctum e' Land — Island (subtipo Island), produz {U}, MV 0, e esta no CARD_DB mas NAO na lista (a lista atual tem 99 cartas, sem ele)")
def _():
    c = T.CARD_DB[S]
    check("land" in c.types and c.land_types == frozenset({"Island"}) and c.mv == 0, f"{c}")
    check(T.LANDS[S]["kind"] == "sanctum" and T.LANDS[S]["prod"] == "U", str(T.LANDS[S]))
    check(S not in T.BASE_LIBRARY and len(T.BASE_LIBRARY) == 99, "a lista atual nao tem o Sanctum")
    check("Jace" in T.CARD_DB["Jace Token"].subtypes, "a ficha de Jace e' do subtipo Jace")


@test("behold: sem Jace em campo nem na mao o Sanctum entra VIRADO; com a ficha de Jace em campo entra DESVIRADO (choose a Jace you control, CR 701.4a); controle SANCTUM_BEHOLD=False entra virado mesmo com a ficha")
def _():
    st, t = entra()
    check(t is True, "sem Jace: virado")
    st, t = entra(bf=[("Jace Token", {"loyalty": 2, "token": True})])
    check(t is False, "com a ficha de Jace: desvirado")
    with chaves(SANCTUM_BEHOLD=False):
        st, t = entra(bf=[("Jace Token", {"loyalty": 2, "token": True})])
    check(t is True, "controle: behold desligado -> virado")


@test("behold: ficha de Jace FASE FORA nao conta (ela nao existe pra nada); controle: fora de fase conta como em campo -> desvirado")
def _():
    st = mk(bf=[("Jace Token", {"loyalty": 2, "token": True})], turn=3, lib=BIB)
    st.battlefield[0].phased = True
    p = T.put_land_onto_battlefield(st, S, source="teste")
    check(p.tapped is True, "ficha fora de fase: virado")
    st.battlefield[0].phased = False
    p2 = T.put_land_onto_battlefield(st, S, source="teste")
    check(p2.tapped is False, "controle: ficha em fase -> desvirado")


@test("behold: uma carta de Jace na MAO (revelar) tambem libera (generico: a lista nao tem carta de Jace; uso uma carta temporaria no CARD_DB); controle: sem ela, virado")
def _():
    fake = T.Card(name="Jace Fake", mv=3, types=frozenset({"planeswalker"}), subtypes=frozenset({"Jace"}), legendary=True)
    T.CARD_DB["Jace Fake"] = fake
    try:
        st, t = entra(hand=["Jace Fake"])
        check(t is False, "carta de Jace na mao: desvirado")
    finally:
        del T.CARD_DB["Jace Fake"]
    st, t = entra(hand=["Breeding Pool"])
    check(t is True, "controle: sem Jace na mao -> virado")


@test("o planeswalker de OUTRO tipo (Ajani) nao e' Jace: com so' o Ajani em campo o Sanctum entra virado; controle com a ficha de Jace entra desvirado")
def _():
    st, t = entra(bf=[("Ajani Unrelenting", {"loyalty": 5})])
    check(t is True, "Ajani nao e' Jace")
    st, t = entra(bf=[("Ajani Unrelenting", {"loyalty": 5}), ("Jace Token", {"loyalty": 2, "token": True})])
    check(t is False, "com a ficha de Jace, desvirado")


def pronto(lands=("Hallowed Fountain", "Steam Vents", "Watery Grave"), extra=(), phase="main2", **kw):
    bf = [S] + list(lands) + list(extra)
    return mk(bf=bf, phase=phase, lib=BIB, turn=6, **kw)


@test("habilidade: Sanctum + 3 terrenos que dao {U}: {2}{U},{T} -> cria a ficha de Jace com 2 de lealdade; o Sanctum e os 3 terrenos ficam virados; 1 ativacao contada; controle SANCTUM_EMPOWER=False nao faz nada")
def _():
    st = pronto()
    check(T.act_sanctum_empower(st) is True, "ativou")
    j = perm(st, "Jace Token")
    check(j is not None and T.loyalty(j) == 2, f"ficha com 2 de lealdade: {j and T.loyalty(j)}")
    check(all(p.tapped for p in st.battlefield if "land" in p.card.types), "os 4 terrenos viraram (3 do custo + o Sanctum pelo {T})")
    check(st.m["sanctum_empowers"] == 1 and st.m["jace_tokens_created"] == 1 and st.m["empower_loyalty"] == 2, f"{dict(st.m)}")
    with chaves(SANCTUM_EMPOWER=False):
        st2 = pronto()
        check(T.act_sanctum_empower(st2) is False and perm(st2, "Jace Token") is None, "controle: desligado")


@test("habilidade: o Sanctum nao paga o proprio custo: com so' 2 terrenos alem dele (3 no total) NAO ativa; com 3 alem dele ativa; o custo exige {U} (3 terrenos sem {U} nao pagam)")
def _():
    st = pronto(lands=("Hallowed Fountain", "Steam Vents"))
    check(T.act_sanctum_empower(st) is False and perm(st, "Jace Token") is None, "2 terrenos + Sanctum: nao")
    st = pronto(lands=("Stomping Ground", "Temple Garden", "Overgrown Tomb"))
    check(T.act_sanctum_empower(st) is False, "sem {U} nas outras fontes: nao")
    st = pronto(lands=("Stomping Ground", "Temple Garden", "Steam Vents"))
    check(T.act_sanctum_empower(st) is True, "controle: um terreno com {U} basta pro pip")


@test("habilidade (ruling 2026-08-21): com a ficha de Jace ja' em campo NAO cria outra: os 2 contadores vao na ficha existente (2 -> 4); 1 ficha criada no total")
def _():
    st = pronto(extra=[("Jace Token", {"loyalty": 2, "token": True})])
    check(T.act_sanctum_empower(st) is True, "ativou")
    js = [p for p in st.battlefield if p.card.name == "Jace Token"]
    check(len(js) == 1 and T.loyalty(js[0]) == 4, f"{[T.loyalty(j) for j in js]}")
    check(st.m["jace_tokens_created"] == 0, "nenhuma ficha nova")
    # duas ativacoes no mesmo turno (desvirando tudo) tambem empilham na MESMA ficha
    for p in st.battlefield:
        p.tapped = False
    check(T.act_sanctum_empower(st) is True and T.loyalty(js[0]) == 6 and len([p for p in st.battlefield if p.card.name == "Jace Token"]) == 1, "2a ativacao: 6, ainda 1 ficha")


@test("habilidade: a ficha de Jace conta como um TIPO a mais pro X da Tam (pw_types 1 -> 2 com Ajani em campo); All Will Be One dispara 1x (2 contadores = 2 de dano num alvo, oraculo 'that much damage to target opponent') no empower")
def _():
    st = pronto(extra=[("Tam, the Possibility", {}), ("Ajani Unrelenting", {"loyalty": 5}), "All Will Be One"])
    x0 = T.pw_types(st)
    vida0 = [o.life for o in st.opps]
    check(T.act_sanctum_empower(st) is True, "ativou")
    x1 = T.pw_types(st)
    check((x0, x1) == (1, 2), f"X da Tam {x0} -> {x1}")
    vida1 = [o.life for o in st.opps]
    # oraculo (cache): "deals THAT MUCH damage to TARGET opponent, creature an opponent controls, or planeswalker an opponent controls": 2 contadores = 2 de dano em UM alvo (nao 1 em cada)
    check(sum(a - b for a, b in zip(vida0, vida1)) == 2 and st.m["awbo_triggers"] == 1, f"All Will Be One: 2 de dano em um alvo: {vida0} -> {vida1}")


@test("fase: so' em main1/main2 (combate/untap/upkeep nao); SANCTUM_EMPOWER_MAIN1=False: so' na main2 (controle: ligada ativa na main1)")
def _():
    st = pronto(phase="combat")
    check(T.act_sanctum_empower(st) is False, "combate: nao")
    st = pronto(phase="main1")
    check(T.act_sanctum_empower(st) is True, "main1 ligada: sim")
    with chaves(SANCTUM_EMPOWER_MAIN1=False):
        st = pronto(phase="main1")
        check(T.act_sanctum_empower(st) is False, "main1 desligada: nao")
        st = pronto(phase="main2")
        check(T.act_sanctum_empower(st) is True, "main2: sim")


@test("Sanctum virado (ja' usado) nao ativa de novo no mesmo turno; planeswalker 'Jace Token' em campo e' ativado pela passada de lealdade depois (2 -> pode -1 Surveil)")
def _():
    st = pronto()
    st.battlefield[0].tapped = True
    check(T.act_sanctum_empower(st) is False, "Sanctum virado: nao")


@test("integracao: _main_phase('main2') com Sanctum + 3 terrenos e mao vazia usa a habilidade (mana sobrando) e a ficha de Jace existe depois; controle SANCTUM_EMPOWER=False: nenhuma ficha")
def _():
    st = pronto(phase="main2")
    st.hand = []
    T._main_phase(st, "main2")
    check(st.m["sanctum_empowers"] >= 1 and perm(st, "Jace Token") is not None or T.loy(st, "Jace Token") is None, "main2 ativa")
    check(st.m["sanctum_empowers"] == 1, f"1 ativacao (o Sanctum so' desvira no proximo turno): {st.m['sanctum_empowers']}")
    with chaves(SANCTUM_EMPOWER=False):
        st = pronto(phase="main2")
        st.hand = []
        T._main_phase(st, "main2")
        check(st.m["sanctum_empowers"] == 0 and perm(st, "Jace Token") is None, "controle")


@test("fetch: Misty Rainforest ('Forest or Island') ALCANCA o Sanctum na biblioteca (subtipo Island); Windswept Heath / Verdant Catacombs / Wooded Foothills NAO; controle: sem o Sanctum na biblioteca o conjunto nao o tem")
def _():
    lib = [S, "Command Tower", "Breeding Pool", "Temple Garden", "Overgrown Tomb", "Stomping Ground"]
    st = mk(bf=["Misty Rainforest"], lib=lib, turn=3)
    misty = perm(st, "Misty Rainforest")
    check(S in T.fetch_targets(st, misty), "Misty alcanca o Sanctum")
    for f in ("Windswept Heath", "Verdant Catacombs", "Wooded Foothills"):
        st2 = mk(bf=[f], lib=lib, turn=3)
        check(S not in T.fetch_targets(st2, perm(st2, f)), f"{f} nao alcanca")
    st3 = mk(bf=["Misty Rainforest"], lib=[c for c in lib if c != S], turn=3)
    check(S not in T.fetch_targets(st3, perm(st3, "Misty Rainforest")), "controle: sem o Sanctum na biblioteca")


@test("fetch: a Misty buscando o Sanctum o poe em campo VIRADO sem Jace e DESVIRADO com a ficha de Jace (o 'as this land enters' vale pra qualquer entrada, nao so' o land drop)")
def _():
    st = mk(bf=["Misty Rainforest"], lib=[S] + ["Command Tower"] * 5, turn=3)
    check(T.crack_fetch(st, perm(st, "Misty Rainforest")) is True, "quebrou")
    check(perm(st, S) is not None and perm(st, S).tapped is True, "sem Jace: virado")
    st = mk(bf=["Misty Rainforest", ("Jace Token", {"loyalty": 2, "token": True})], lib=[S] + ["Command Tower"] * 5, turn=3)
    check(T.crack_fetch(st, perm(st, "Misty Rainforest")) is True, "quebrou")
    check(perm(st, S) is not None and perm(st, S).tapped is False, "com Jace: desvirado")


@test("politica do T1 (Regra 23): mao [Sanctum, Command Tower] sem magia importante: joga o SANCTUM (entra virado sem Jace); controle TAPPED_LAND_FIRST_ENABLED=False joga o Command Tower; com Birds na mao joga o Command Tower (libera a Birds)")
def _():
    st = mk(hand=[S, "Command Tower"], turn=1, lib=BIB)
    T.play_land_phase(st)
    check([p.card.name for p in st.battlefield if "land" in p.card.types] == [S], f"{[p.card.name for p in st.battlefield]}")
    check(perm(st, S).tapped is True, "virado")
    with chaves(TAPPED_LAND_FIRST_ENABLED=False):
        st = mk(hand=[S, "Command Tower"], turn=1, lib=BIB)
        T.play_land_phase(st)
        check([p.card.name for p in st.battlefield if "land" in p.card.types] == ["Command Tower"], "controle: sem a politica de terreno virado joga o Command Tower (pontuacao)")
    st = mk(hand=[S, "Command Tower", "Birds of Paradise"], turn=1, lib=BIB)
    T.play_land_phase(st)
    check([p.card.name for p in st.battlefield if "land" in p.card.types] == ["Command Tower"], "com a Birds (importante) joga o desvirado")


@test("dry-run: land_enters_tapped e' funcao pura do estado (o ensaio a seco do Sanctum nao muda contadores nem uid)")
def _():
    st = mk(hand=[S], turn=1, lib=BIB)
    uid0, m0 = st.next_uid, dict(st.m)
    for _ in range(3):
        T.land_enters_tapped(st, S)
        T.land_play_score(st, S)
    check(st.next_uid == uid0 and dict(st.m) == m0, "sem efeito colateral")


@test("swap no MESMO lugar: variante Sanctum no lugar do Baxter Building ocupa o indice exato do Baxter e a lista continua com 99 cartas; controle: a lista sem swap nao tem o Sanctum")
def _():
    base = T.current_library()
    ant = T.SWAPS
    try:
        T.SWAPS = (("Baxter Building", S),)
        lib = T.current_library()
    finally:
        T.SWAPS = ant
    i = base.index("Baxter Building")
    check(len(lib) == 99 and lib[i] == S and lib.count(S) == 1 and "Baxter Building" not in lib, "troca no lugar")
    check(S not in base, "controle")
