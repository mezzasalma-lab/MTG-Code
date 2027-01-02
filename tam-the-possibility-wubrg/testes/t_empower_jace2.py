"""Segunda metade da rodada de 2026-12-18: 8 fontes extras de Empower Jace no simulador do Tam (cartas FORA da lista; entram so' em variantes do harness): Mindseeker Oculus, Theorist's Proxy,
Arcane Amphisbaena, Keeper of the Quiet Hour (criaturas com ETB), Tam's Resistance, Vraska's Final Mercy, Rewrite Regrets e Fatehold Charm (magias).
Oraculo e rulings lidos ANTES de implementar (Regra #3): `resultados-ab/2026-12-18-mais-uma-fonte-de-empower-jace/dados/rulings2/`; CR 701.71a do `rules-cache/comprehensive-rules.txt`.
Cada teste tem CONTROLE (chave desligada / variante que NAO deve disparar): um teste que passa com qualquer politica e' vacuo (CLAUDE.md Regra #10, item 4)."""
import contextlib
from harness import *

OCU, PRX, AMP, KEE = "Mindseeker Oculus", "Theorist's Proxy", "Arcane Amphisbaena", "Keeper of the Quiet Hour"
TRS, VFM, RWR, FHC = "Tam's Resistance", "Vraska's Final Mercy", "Rewrite Regrets", "Fatehold Charm"
BIB = ["Command Tower"] * 40
LANDS5 = ["Hallowed Fountain", "Steam Vents", "Watery Grave", "Breeding Pool", "Overgrown Tomb", "Ketria Triome"]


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


@test("oraculo/CARD_DB (8 extras): tipo, MV e etiqueta certos; NENHUMA esta na lista (99 cartas, nenhuma duplicada)")
def _():
    c = T.CARD_DB
    for n, mv, ty, tag in ((OCU, 3, "creature", "etbempower"), (PRX, 2, "creature", "etbempower"), (AMP, 2, "creature", "etbempower"), (KEE, 3, "creature", "etbempower"),
                           (TRS, 2, "sorcery", "tamres"), (VFM, 2, "sorcery", "vfm"), (RWR, 4, "sorcery", "rewrite"), (FHC, 2, "instant", "fatehold")):
        check(c[n].mv == mv and ty in c[n].types and tag in c[n].tags, f"{n}: {c[n]}")
        check(n not in T.BASE_LIBRARY, f"{n} nao pode estar na lista atual")
    check("artifact" in c[KEE].types and not c[KEE].colors, "Keeper e' artefato incolor")
    check(c[TRS].pips == (frozenset("GU"),) and c[TRS].generic == 1, f"hibrido {{G/U}}: {c[TRS].pips} {c[TRS].generic}")
    check(c[VFM].pips == (frozenset("B"), frozenset("B")) and c[FHC].pips == (frozenset("W"), frozenset("U")), "BB e WU")
    check(len(T.BASE_LIBRARY) == 99 and len(set(T.BASE_LIBRARY)) == 99, "lista de 99 cartas distintas")


# ---------------- criaturas com ETB ----------------
def cast_creature(nm, bf=(), key_off=False):
    st = mk(hand=[nm], bf=LANDS5 + list(bf), turn=6, lib=BIB, phase="main1")
    ok = T.cast_card(st, nm)
    return st, ok


@test("ETB das 4 criaturas: 'empower Jace N' (Oculus 4, Proxy 3, Amphisbaena 2, Keeper 2): cria a ficha com N; com uma ficha de 3 em campo soma N sem criar outra; controle ETB_CREATURE_EMPOWER=False so' poe o corpo")
def _():
    for nm, n in ((OCU, 4), (PRX, 3), (AMP, 2), (KEE, 2)):
        st, ok = cast_creature(nm)
        check(ok and perm(st, nm) is not None, f"{nm} em campo")
        check(jtok(st) is not None and T.loyalty(jtok(st)) == n, f"{nm}: ficha com {n}: {jtok(st) and T.loyalty(jtok(st))}")
        check(st.m["jace_tokens_created"] == 1 and st.m["etb_creature_empowers"] == 1, f"{nm}: contadores")
        st, ok = cast_creature(nm, bf=[("Jace Token", {"loyalty": 3, "token": True})])
        check(count(st, "Jace Token") == 1 and T.loyalty(jtok(st)) == 3 + n, f"{nm}: 3 -> {3 + n}: {T.loyalty(jtok(st))}")
        with chaves(ETB_CREATURE_EMPOWER=False):
            st, ok = cast_creature(nm)
        check(ok and perm(st, nm) is not None and jtok(st) is None, f"{nm}: controle sem empower")


@test("Creature ETB x nao-ETB: o corpo entra com o P/T do oraculo (Oculus 2/1, Proxy 0/3, Amphisbaena 1/1 com deathtouch no texto, Keeper 3/2) e NAO e' conjuravel sem a cor (controle: sem {U} o Oculus nao entra)")
def _():
    for nm, p_, t_ in ((OCU, 2, 1), (PRX, 0, 3), (AMP, 1, 1), (KEE, 3, 2)):
        st, ok = cast_creature(nm)
        pp = perm(st, nm)
        check(T.power(st, pp) == p_ and T.toughness(st, pp) == t_, f"{nm}: {T.power(st, pp)}/{T.toughness(st, pp)}")
    check("Deathtouch" in T.CARD_DB[AMP].text, "texto do Amphisbaena tem Deathtouch")
    st = mk(hand=[OCU], bf=["Steam Vents"], turn=6, lib=BIB)           # so' 1 terreno: {2}{U} nao e' pagavel
    check(not T.can_cast_name(st, OCU), "controle: 1 terreno nao paga {2}{U}")


@test("Blink das criaturas ETB (blink_value 8*N+14): piscar o Oculus (N=4) com ficha de Jace de 1 poe +4 (1 -> 5); BLINK_ETB_CREATURES=False zera o valor (controle); valor ordena Oculus > Proxy > Amphisbaena = Keeper")
def _():
    st = mk(bf=[OCU, ("Jace Token", {"loyalty": 1, "token": True})], turn=6, lib=BIB)
    o = perm(st, OCU)
    check(T.blink_value(st, o) == 46, f"valor {T.blink_value(st, o)}")
    T.blink(st, o, "teste")
    check(T.loyalty(jtok(st)) == 5, f"blink re-dispara o ETB: {T.loyalty(jtok(st))}")
    vals = {}
    for nm in (OCU, PRX, AMP, KEE):
        s2 = mk(bf=[nm], turn=6, lib=BIB)
        vals[nm] = T.blink_value(s2, perm(s2, nm))
    check(vals[OCU] > vals[PRX] > vals[AMP] == vals[KEE] > 0, f"{vals}")
    with chaves(BLINK_ETB_CREATURES=False):
        s2 = mk(bf=[OCU], turn=6, lib=BIB)
        check(T.blink_value(s2, perm(s2, OCU)) == 0, "controle: chave desligada")


# ---------------- Theorist's Proxy: {U}, sacrifice ----------------
def cast_big_with_proxy(res=True, prx=True, hand=("Elspeth, Sun's Champion",), extra=()):
    """Resiliencia, T6: Proxy em campo + mana pra o PW (6 mana) + {U}; o sorteio de anulacao e' forcado (`roll`) para o teste ser deterministico."""
    bf = (["Theorist's Proxy"] if prx else []) + LANDS5 + ["Sol Ring", "Arcane Signet"] + list(extra)
    st = mk(hand=list(hand), bf=bf, turn=6, lib=BIB, res=res, phase="main1")
    return st


class _Rng:
    def __init__(self, v):
        self.v = v

    def random(self):
        return self.v


@test("Proxy ({U}, sacrifice: 'the next spell you cast this turn can't be countered'): em resiliencia, ao conjurar magia MV>=3 de prioridade>=60 o Proxy e' sacrificado (1 pagamento com o {U} junto) e a anulacao que ia acontecer NAO acontece; controle PROXY_PROTECT=False: a magia e' anulada e o Proxy fica")
def _():
    name = "Elspeth, Sun's Champion"
    st = cast_big_with_proxy()
    st.interaction_rng = _Rng(0.0)                                    # sorteio 0.0 < chance: a anulacao acontece sempre
    check(T.CARD_PRIORITY[name] >= T.PROXY_MIN_PRIORITY, "prioridade >= 60")
    ok = T.cast_card(st, name)
    check(ok and perm(st, name) is not None, "Elspeth em campo (nao foi anulada)")
    check(perm(st, PRX) is None and st.m["proxy_activations"] == 1 and st.m["proxy_counters_prevented"] == 1, f"proxy sacrificado: {dict(st.m)}")
    check(st.m["our_spells_countered"] == 0, "nenhuma magia anulada")
    with chaves(PROXY_PROTECT=False):
        st = cast_big_with_proxy()
        st.interaction_rng = _Rng(0.0)
        ok = T.cast_card(st, name)
    check(ok and perm(st, name) is None and name in st.graveyard and perm(st, PRX) is not None and st.m["our_spells_countered"] == 1, "controle: anulada e Proxy intacto")


@test("Proxy: so' protege quando vale (controles): modo padrao (sem anulacao) nao sacrifica; sem o {U} sobrando nao sacrifica; magia de prioridade < 60 nao sacrifica; o escudo some no fim do turno e vale so' pra PROXIMA magia")
def _():
    name = "Elspeth, Sun's Champion"
    st = cast_big_with_proxy(res=False)
    T.cast_card(st, name)
    check(perm(st, PRX) is not None and st.m["proxy_activations"] == 0, "padrao: sem anulacao nao ha' o que proteger")
    st = mk(hand=[name], bf=["Theorist's Proxy", "Sol Ring", "Arcane Signet", "Hallowed Fountain", "Steam Vents", "Watery Grave"], turn=6, lib=BIB, res=True)    # 2+2+1+1+1... mana so' pro PW (sem {U} extra)
    n_mana = T.available_mana(st)
    st.interaction_rng = _Rng(0.99)
    g, pips, _l = T.cast_cost_option(st, name)
    if T.can_pay(st, g, pips + (frozenset("U"),), T.ctx_for(name)):
        raise Fail(f"montagem do teste: o {{U}} extra cabe (mana {n_mana})")
    T.cast_card(st, name)
    check(perm(st, PRX) is not None and st.m["proxy_activations"] == 0, "sem {U} sobrando o Proxy fica")
    st = cast_big_with_proxy(hand=("Ripples of Potential",))
    st.interaction_rng = _Rng(0.99)
    T.cast_card(st, "Ripples of Potential")
    check(perm(st, PRX) is not None, "Ripples (prioridade 30, MV 2) nao gasta o Proxy")
    # escudo e' da PROXIMA magia: a 1a magia consome; a 2a pode ser anulada de novo (sorteio 0.0)
    st = cast_big_with_proxy(hand=("Elspeth, Sun's Champion", "Vronos, Masked Inquisitor"), extra=["Command Tower"] * 4)
    st.interaction_rng = _Rng(0.0)
    T.cast_card(st, "Elspeth, Sun's Champion")
    check(getattr(st, "proxy_shield", False) is False, "escudo consumido pela 1a magia")
    T.cast_card(st, "Vronos, Masked Inquisitor")
    check(st.m["our_spells_countered"] == 1 and "Vronos, Masked Inquisitor" in st.graveyard, "a 2a magia nao tem escudo: anulada")


# ---------------- Tam's Resistance ----------------
@test("Tam's Resistance: '+1/+1 counter on up to one target creature, vigilance until EOT, Empower Jace 4' (as 3 clausulas); controles: sem criatura nao poe contador (o empower resolve); TAMRES_EMPOWER=False so' o contador; TAMRES_COUNTER=False so' o empower")
def _():
    def go(bf=("Birds of Paradise",)):
        st = mk(hand=[TRS], bf=LANDS5[:3] + list(bf), turn=6, lib=BIB, phase="main1")
        return st, T.cast_card(st, TRS)
    st, ok = go()
    b = perm(st, "Birds of Paradise")
    check(ok and TRS in st.graveyard, "resolveu")
    check(b.ctr.get("p1p1") == 1 and b.ctr.get("vigilance") == 1, f"contador + vigilance: {b.ctr}")
    check(jtok(st) is not None and T.loyalty(jtok(st)) == 4, "empower 4")
    check(st.m["tamres_counters"] == 1 and st.m["tamres_resolved"] == 1, "contadores de metrica")
    st, ok = go(bf=())
    check(ok and jtok(st) is not None and T.loyalty(jtok(st)) == 4 and st.m["tamres_counters"] == 0, "sem criatura: so' o empower")
    with chaves(TAMRES_EMPOWER=False):
        st, ok = go()
    check(jtok(st) is None and perm(st, "Birds of Paradise").ctr.get("p1p1") == 1, "controle sem empower")
    with chaves(TAMRES_COUNTER=False):
        st, ok = go()
    check(jtok(st) is not None and not perm(st, "Birds of Paradise").ctr.get("p1p1"), "controle sem contador")


@test("Tam's Resistance: 'up to one' escolhe a criatura de maior poder; o custo {1}{G/U} paga com UMA fonte G ou U (hibrido) e NAO e' magia de planeswalker (sem desconto da Tam)")
def _():
    st = mk(hand=[TRS], bf=["Birds of Paradise", "Kasmina, Enigma Sage", ("Mindseeker Oculus", {}), "Hallowed Fountain", "Steam Vents"], turn=6, lib=BIB)
    T.cast_card(st, TRS)
    check(perm(st, OCU).ctr.get("p1p1") == 1 or perm(st, "Birds of Paradise").ctr.get("p1p1") != 1, "poder maior recebe")
    st = mk(hand=[TRS], bf=["Overgrown Tomb", "Overgrown Tomb"], turn=6, lib=BIB)       # Overgrown Tomb: B/G -> o G paga o hibrido
    check(T.can_cast_name(st, TRS), "{1}{G/U} com 2 terrenos que dao G")
    st = mk(hand=[TRS], bf=["Overgrown Tomb"], turn=6, lib=BIB)
    check(not T.can_cast_name(st, TRS), "controle: 1 terreno so' nao paga MV 2")
    st = mk(hand=[TRS], bf=["Command Tower", "Command Tower", "Tam, the Possibility"], turn=6, lib=BIB)
    check(T.cast_cost_option(st, TRS) is not None and T.effective_cost(st, TRS)[0] + len(T.effective_cost(st, TRS)[1]) == 2, f"MV 2 mesmo com a Tam: {T.effective_cost(st, TRS)}")


# ---------------- Vraska's Final Mercy ----------------
@test("Vraska's Final Mercy, modo 2: 'You lose 2 life. Empower Jace 6.': perde 2 e poe 6; modo 1 (resiliencia + ameaca de poder >= 6): perde 2 e DESTROI a ameaca (sem empower); controles: VFM_EMPOWER=False so' perde vida; VFM_KILL_MODE=False sempre empower")
def _():
    def go(res=False, opp_p=0, life=40, **kw):
        st = mk(hand=[VFM], bf=["Overgrown Tomb", "Watery Grave", "Hallowed Fountain"], turn=6, lib=BIB, res=res, life=life)
        if opp_p:
            add_opp_creature(st, 1, p=opp_p, t=opp_p)
        with chaves(**kw):
            ok = T.cast_card(st, VFM)
        return st, ok
    st, ok = go()
    check(ok and VFM in st.graveyard and st.life == 38 and jtok(st) is not None and T.loyalty(jtok(st)) == 6, f"modo 2: vida {st.life}, ficha {jtok(st) and T.loyalty(jtok(st))}")
    check(st.m["vfm_mode_empower"] == 1 and st.m["vfm_mode_destroy"] == 0, "metrica modo 2")
    st, ok = go(res=True, opp_p=7)
    check(st.life == 38 and jtok(st) is None and st.m["vfm_mode_destroy"] == 1 and st.m["opp_creatures_removed"] == 1, f"modo 1: {dict(st.m)}")
    st, ok = go(res=True, opp_p=7, VFM_KILL_MODE=False)
    check(jtok(st) is not None and T.loyalty(jtok(st)) == 6 and st.m["opp_creatures_removed"] == 0, "controle: modo 1 desligado -> empower")
    st, ok = go(res=True, opp_p=4)
    check(jtok(st) is not None and st.m["opp_creatures_removed"] == 0, "controle: ameaca de poder 4 < 6 -> modo 2")
    st, ok = go(VFM_EMPOWER=False)
    check(st.life == 38 and jtok(st) is None, "controle: sem empower, so' a vida")


@test("Vraska's Final Mercy: cast_gate exige vida >= 8 (perde 2 em qualquer modo) e custo {B}{B} (2 fontes de B); controle com vida 7 nao conjura, sem BB nao e' conjuravel")
def _():
    st = mk(hand=[VFM], bf=["Overgrown Tomb", "Watery Grave"], turn=6, lib=BIB, life=40)
    check(T.can_cast_name(st, VFM) and T.cast_gate(st, VFM), "BB + vida 40")
    st = mk(hand=[VFM], bf=["Overgrown Tomb", "Watery Grave"], turn=6, lib=BIB, life=7)
    check(T.can_cast_name(st, VFM) and not T.cast_gate(st, VFM), "vida 7: gate nega")
    st = mk(hand=[VFM], bf=["Overgrown Tomb", "Steam Vents"], turn=6, lib=BIB, life=40)
    check(not T.can_cast_name(st, VFM), "so' 1 fonte de B: nao paga {B}{B}")


# ---------------- Rewrite Regrets ----------------
@test("Rewrite Regrets: 'Return target creature or planeswalker card MV<=6 from your graveyard to the battlefield. Empower Jace 2.': devolve a de maior prioridade (PW entra com a lealdade inicial e dispara ETB) e poe 2; so' e' conjuravel com alvo legal (MV 7+ nao serve; ficha nao serve); controles")
def _():
    def go(gy, **kw):
        st = mk(hand=[RWR], gy=list(gy), bf=["Overgrown Tomb", "Watery Grave", "Hallowed Fountain", "Steam Vents"], turn=6, lib=BIB, phase="main1")
        with chaves(**kw):
            ok = T.cast_card(st, RWR)
        return st, ok
    st, ok = go(["Birds of Paradise", "Elspeth, Sun's Champion"])
    check(ok and perm(st, "Elspeth, Sun's Champion") is not None and perm(st, "Birds of Paradise") is None, "volta o PW (maior prioridade)")
    check(loy(st, "Elspeth, Sun's Champion") == T.CARD_DB["Elspeth, Sun's Champion"].loyalty and "Elspeth, Sun's Champion" not in st.graveyard, "lealdade inicial; saiu do cemiterio")
    check(jtok(st) is not None and T.loyalty(jtok(st)) == 2 and st.m["rewrite_returns"] == 1 and st.m["recursion_events"] == 1, f"empower 2 + recursao: {dict(st.m)}")
    st, ok = go(["Birds of Paradise", "Dreamtide Whale"])
    check(perm(st, "Dreamtide Whale") is not None and perm(st, "Birds of Paradise") is None, "so' criaturas: volta a de maior MV")
    st, ok = go(["Birds of Paradise"], REWRITE_EMPOWER=False)
    check(perm(st, "Birds of Paradise") is not None and jtok(st) is None, "controle: so' a reanimacao")
    st, ok = go(["Birds of Paradise"], REWRITE_RECURSION=False)
    check(perm(st, "Birds of Paradise") is None and jtok(st) is not None and T.loyalty(jtok(st)) == 2, "controle: so' o empower (chave da reanimacao desligada)")
    big = [n for n in T.CARD_DB if "creature" in T.CARD_DB[n].types and T.CARD_DB[n].mv >= 7]
    st = mk(hand=[RWR], gy=["Jace Token"] + big[:1], bf=["Overgrown Tomb", "Watery Grave", "Hallowed Fountain", "Steam Vents"], turn=6, lib=BIB)
    check(T.rewrite_target(st) is None and not T.cast_gate(st, RWR), f"sem alvo legal (ficha / MV>6): {big[:1]}")
    st = mk(hand=[RWR], gy=[], bf=["Overgrown Tomb", "Watery Grave", "Hallowed Fountain", "Steam Vents"], turn=6, lib=BIB)
    check(not T.cast_gate(st, RWR), "cemiterio vazio: nao conjura")


# ---------------- Fatehold Charm ----------------
@test("Fatehold Charm, modo 1: 'Draw a card. Empower Jace 2.': compra 1 e poe 2; controles FATEHOLD_DRAW=False e FATEHOLD_EMPOWER=False; custo {W}{U} exige as duas cores")
def _():
    def go(**kw):
        st = mk(hand=[FHC, "Birds of Paradise"], bf=["Hallowed Fountain", "Watery Grave"], turn=6, lib=BIB + ["Sol Ring"], phase="main1")
        n0 = len(st.hand)
        with chaves(**kw):
            ok = T.cast_card(st, FHC)
        return st, ok, n0
    st, ok, n0 = go()
    check(ok and FHC in st.graveyard and len(st.hand) == n0 and jtok(st) is not None and T.loyalty(jtok(st)) == 2, f"compra 1 e empower 2 (mao {n0} -> {len(st.hand)})")
    st, ok, n0 = go(FATEHOLD_DRAW=False)
    check(len(st.hand) == n0 - 1 and T.loyalty(jtok(st)) == 2, "controle sem compra")
    st, ok, n0 = go(FATEHOLD_EMPOWER=False)
    check(len(st.hand) == n0 and jtok(st) is None, "controle sem empower")
    st = mk(hand=[FHC], bf=["Steam Vents", "Watery Grave"], turn=6, lib=BIB)
    check(not T.can_cast_name(st, FHC), "sem fonte de W nao conjura {W}{U}")


@test("Gatilhos de conjuracao: as magias novas passam por on_cast (contam como magia nao-criatura: Flux Channeler faz proliferate; as criaturas ETB NAO contam como nao-criatura); Tam's Resistance e Fatehold sao nao-criatura")
def _():
    st = mk(hand=[FHC], bf=LANDS5[:3] + [("Jace Token", {"loyalty": 2, "token": True}), "Flux Channeler"], turn=6, lib=BIB + ["Sol Ring"])
    T.cast_card(st, FHC)
    check(st.noncreature_spells_this_turn == 1 and loy(st, "Jace Token") >= 5, f"Flux proliferou a ficha: {loy(st, 'Jace Token')}")
    st = mk(hand=[OCU], bf=LANDS5[:3] + [("Jace Token", {"loyalty": 2, "token": True}), "Flux Channeler"], turn=6, lib=BIB)
    T.cast_card(st, OCU)
    check(st.noncreature_spells_this_turn == 0 and loy(st, "Jace Token") == 6, f"criatura nao dispara Flux: {loy(st, 'Jace Token')}")
