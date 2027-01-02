"""Testes dirigidos da politica do T1 (Regra 23 estendida a este simulador em 2026-12-14; CLAUDE.md Regras #1 e #10) no Beorn (`beorn_goldfish_v1.py`).
Politica ESCRITA A MAO (este simulador nao tem `tapped_first_pick`: o padrao e' `choose_land_to_play`, prioridade fixa). Cada caso monta uma mao e uma biblioteca minimas, poe `state.turn` no turno testado e
chama `play_land` de verdade (nao a funcao de politica isolada). Cada caso roda COM a chave e SEM a chave (controle de corte: a chave desligada tem de dar a jogada antiga). Saida: uma linha por teste,
`OK`/`FALHA`; codigo de saida != 0 se algum falha. Neste deck nao ha fetch nem triome: o unico terreno que entra virado e' a MDFC Bala Ged Recovery // Bala Ged Sanctuary (face de terreno: "enters tapped").
Uso: python3 -I testes_dirigidos.py   (de qualquer pasta)"""
import importlib.util, os, random, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
os.chdir(DECK)


def carrega(arq, nome):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(DECK, arq))
    m = importlib.util.module_from_spec(spec); sys.modules[nome] = m; spec.loader.exec_module(m)
    return m


M = carrega("beorn_goldfish_v1.py", "bg_t1")
falhas = []; n_ok = 0
CHAVES = ("T1_TAPPED_LAND_FIRST", "T1_MANA_GENERATORS_IMPORTANT", "T1_ALL_ONE_DROPS_IMPORTANT", "T1_IMPORTANT_SPELLS", "T1_POLICY_DIAG", "T1_POLICY_GHOST")


def joga(hand, lib=None, chave=True, turn=1, bf=None, land_played=False, **flags):
    saved = {k: getattr(M, k) for k in CHAVES}
    M.T1_TAPPED_LAND_FIRST = chave
    for k, v in flags.items():
        setattr(M, k, v)
    try:
        s = M.GameState(rng=random.Random(0), library=list(lib if lib is not None else ["Forest"] * 40), hand=list(hand), battlefield=list(bf or []))
        s.turn = turn
        s.land_played = land_played
        M.play_land(s, [])
        return [n for n in s.battlefield if n not in (bf or [])], s
    finally:
        for k, v in saved.items():
            setattr(M, k, v)


def confere(rot, obtido, esperado):
    global n_ok
    ok = obtido == esperado
    n_ok += ok
    if not ok:
        falhas.append(rot)
    print(f"{'OK    ' if ok else 'FALHA '} {rot} -> {obtido} (esperado {esperado})")


def igual(hand, **kw):
    """o mesmo com e sem a chave"""
    return joga(hand, **kw)[0] == joga(hand, chave=False, **kw)[0]


# 0) precondicoes
DK = M.current_decklist()
LISTA = set(DK)
FO, BG, RT, BOS, WR = "Forest", "Bala Ged Recovery // Bala Ged Sanctuary", "Reliquary Tower", "Boseiju, Who Endures", "War Room"
LLA, SOL, BIRDS, SHEP, CULT = "Llanowar Elves", "Sol Ring", "Birds of Paradise", "Allosaurus Shepherd", "Cultivate"
assert all(n in M.CARD_DB for n in (FO, BG, RT, BOS, WR, LLA, SOL, BIRDS, SHEP, CULT))
assert all(n in LISTA for n in (FO, BG, RT, BOS, WR, LLA, SOL, BIRDS, SHEP, CULT)), "alguma carta do teste nao esta' na lista do deck"
assert M.T1_MANA_GENERATORS == frozenset({"Birds of Paradise", "Llanowar Elves", "Sol Ring"}), M.T1_MANA_GENERATORS
assert M.T1_TAPPED_LAND_FIRST is True, "a chave tem de vir ligada por padrao"
assert M.T1_IMPORTANT_SPELLS == frozenset({"Esper Sentinel", "Authority of the Consuls"}) and "Esper Sentinel" not in LISTA and "Authority of the Consuls" not in LISTA
terr = sorted(n for n in LISTA if M.is_land(n))
assert BG in terr and not any("fetch" in str(M.C(n).tags) or "triome" in str(M.C(n).tags) for n in terr), "ha' fetch/triome: este arquivo nao os cobre"

# A) terreno que entra virado x desvirado
confere("A1 [Forest, Bala Ged, Llanowar Elves]: Llanowar e' gerador (importante) e o Forest paga o {G}; a Bala Ged entra virada: joga o Forest", joga([FO, BG, LLA])[0], [FO])
confere("A1c mesma mao, T1_MANA_GENERATORS_IMPORTANT=False (minha decisao desligada): joga a Bala Ged (virada)", joga([FO, BG, LLA], T1_MANA_GENERATORS_IMPORTANT=False)[0], [BG])
confere("A1d mesma mao, chave DESLIGADA: a regra antiga joga o Forest (prioridade fixa)", joga([FO, BG, LLA], chave=False)[0], [FO])
confere("A2 [Forest, Bala Ged, Sol Ring]: Sol Ring e' gerador e o Forest paga o {1}: joga o Forest", joga([FO, BG, SOL])[0], [FO])
confere("A3 [Forest, Bala Ged, Birds of Paradise]: Birds e' gerador e o Forest o libera: joga o Forest", joga([FO, BG, BIRDS])[0], [FO])
confere("A4 [Forest, Bala Ged, Cultivate]: Cultivate (MV 3) nao sai com 1 terreno: joga a Bala Ged (virada)", joga([FO, BG, CULT])[0], [BG])
confere("A4c mesma mao, chave DESLIGADA (controle de corte): joga o Forest", joga([FO, BG, CULT], chave=False)[0], [FO])
confere("A5 [Forest, Bala Ged, Allosaurus Shepherd]: Shepherd (MV 1) nao e' gerador: joga a Bala Ged", joga([FO, BG, SHEP])[0], [BG])
confere("A5c mesma mao, chave DESLIGADA: joga o Forest", joga([FO, BG, SHEP], chave=False)[0], [FO])
confere("A5d mesma mao, T1_ALL_ONE_DROPS_IMPORTANT=True (sensibilidade): volta a jogar o Forest = a regra antiga", joga([FO, BG, SHEP], T1_ALL_ONE_DROPS_IMPORTANT=True)[0], [FO])
confere("A5e mesma mao, T1_IMPORTANT_SPELLS={Shepherd} (so' o MECANISMO dos nomes dados pelo usuario, que nao estao na lista): joga o Forest", joga([FO, BG, SHEP], T1_IMPORTANT_SPELLS=frozenset({SHEP}))[0], [FO])
confere("A6 [Forest, Bala Ged] sem magia: joga a Bala Ged", joga([FO, BG])[0], [BG])
confere("A6c mesma mao, chave DESLIGADA: joga o Forest", joga([FO, BG], chave=False)[0], [FO])
confere("A7 [Reliquary Tower, Bala Ged, Sol Ring]: a Tower (`{T}: Add {C}`) paga o Sol Ring: joga a Tower", joga([RT, BG, SOL])[0], [RT])
confere("A7c mesma mao, chave DESLIGADA: sem fonte verde em campo a regra antiga joga a Bala Ged (1a do `choose_land_to_play`)", joga([RT, BG, SOL], chave=False)[0], [BG])
confere("A8 [Reliquary Tower, Bala Ged, Llanowar Elves]: a Tower e' so' incolor e o Llanowar custa {G}: o terreno desvirado nao libera nada, joga a Bala Ged", joga([RT, BG, LLA])[0], [BG])
confere("A9 [Boseiju, Bala Ged, Llanowar Elves]: o Boseiju (`{T}: Add {G}`) paga o Llanowar: joga o Boseiju", joga([BOS, BG, LLA])[0], [BOS])
confere("A9c mesma mao, chave DESLIGADA: a regra antiga joga a Bala Ged (1a da lista de verdes quando nao ha Forest)", joga([BOS, BG, LLA], chave=False)[0], [BG])
confere("A10 [Forest, Forest, Bala Ged, Sol Ring] (Forest repetido na mao): a politica ensaia cada terreno DISTINTO e joga o Forest", joga([FO, FO, BG, SOL])[0], [FO])
confere("A10b [Forest, Forest, Bala Ged, Allosaurus Shepherd]: joga a Bala Ged", joga([FO, FO, BG, SHEP])[0], [BG])
confere("A11 so' terrenos desvirados [Forest, Reliquary Tower, Sol Ring]: o mesmo com e sem a chave", igual([FO, RT, SOL]), True)
confere("A12 so' a Bala Ged como terreno [Bala Ged, Sol Ring]: joga o que ha (o mesmo com e sem a chave)", igual([BG, SOL]), True)
confere("A13 [Reliquary Tower, War Room, Shepherd]: os dois desvirados: o mesmo com e sem a chave", igual([RT, WR, SHEP]), True)

# B) T2 e T3 nao mudam; segundo terreno do turno (Till and Tend) nao entra na politica
confere("B1 T2 [Forest, Bala Ged, Allosaurus Shepherd] com 1 Forest em campo: o mesmo com e sem a chave", igual([FO, BG, SHEP], turn=2, bf=[FO]), True)
confere("B2 T3 [Forest, Bala Ged, Allosaurus Shepherd] com 2 Forest em campo: o mesmo com e sem a chave", igual([FO, BG, SHEP], turn=3, bf=[FO, FO]), True)
confere("B3 T1 com o terreno do turno JA' jogado (`land_played`: o drop extra do Till and Tend): a politica nao roda, o mesmo com e sem a chave", igual([FO, BG, SHEP], land_played=True), True)

# C) o ensaio nao deixa efeito colateral
rs = random.getstate()
nome, s_on = joga([FO, BG, SHEP])
confere("C1 a mao depois da jogada (chave ligada) so' perdeu o terreno jogado: sobram Forest e Allosaurus Shepherd", sorted(s_on.hand), sorted([FO, SHEP]))
confere("C2 a biblioteca nao muda (nenhuma compra/busca no ensaio)", len(s_on.library), 40)
confere("C3 o `random` global e' o mesmo depois (o ensaio restaura o estado)", random.getstate() == rs, True)
confere("C4 so' 1 terreno jogado e nenhuma magia conjurada no estado real (o ensaio roda numa copia)", (s_on.lands_played_total, s_on.mana_spent_this_turn, s_on.land_played), (1, 0, True))
confere("C5 a Bala Ged jogada entra virada no estado real", s_on.tapped_lands_this_turn, {BG})

# D) o diagnostico T1_POLICY_DIAG
d0 = M.T1_POLICY_CHANGES_ANYWHERE
joga([FO, BG, SHEP], T1_POLICY_DIAG=True)
confere("D1 T1_POLICY_DIAG conta pelo menos 1 quando a politica difere do padrao ([Forest, Bala Ged, Shepherd])", M.T1_POLICY_CHANGES_ANYWHERE - d0 >= 1, True)
d0 = M.T1_POLICY_CHANGES_ANYWHERE
joga([FO, BG, LLA], T1_POLICY_DIAG=True)
confere("D2 T1_POLICY_DIAG nao conta quando coincidem ([Forest, Bala Ged, Llanowar Elves])", M.T1_POLICY_CHANGES_ANYWHERE - d0, 0)
d0 = M.T1_POLICY_CHANGES_ANYWHERE
joga([FO, BG, SHEP], T1_POLICY_DIAG=True, turn=2, bf=[FO])
confere("D3 T1_POLICY_DIAG nao conta no T2", M.T1_POLICY_CHANGES_ANYWHERE - d0, 0)


# E) partidas inteiras
def normaliza(o):
    if isinstance(o, set):
        return sorted(normaliza(x) for x in o)
    if isinstance(o, dict):
        return {k: normaliza(v) for k, v in sorted(o.items(), key=lambda kv: str(kv[0]))}
    if isinstance(o, (list, tuple)):
        return [normaliza(x) for x in o]
    return o


def partida(seed, chave, ghost=False, turns=4):
    saved = {k: getattr(M, k) for k in CHAVES}
    M.T1_TAPPED_LAND_FIRST = chave
    M.T1_POLICY_GHOST = ghost
    try:
        return repr(normaliza(M.simulate_one(seed, turns=turns)))
    finally:
        for k, v in saved.items():
            setattr(M, k, v)


N = 200
dif_ghost = [sd for sd in range(1, N + 1) if partida(sd, True, ghost=True) != partida(sd, False, ghost=True)]
confere(f"E1 {N} partidas de 4 turnos, chave LIGADA + T1_POLICY_GHOST == chave DESLIGADA + GHOST (o ensaio a seco nao tem efeito colateral): sementes divergentes", len(dif_ghost), 0)
dif = [sd for sd in range(1, N + 1) if partida(sd, True) != partida(sd, False)]
confere(f"E2 as mesmas {N} partidas, chave LIGADA x DESLIGADA (sem GHOST): a chave muda o jogo em pelo menos 1 partida (so' o numero > 0 importa: {len(dif)} de {N})", len(dif) > 0, True)
fs = [partida(sd, True, turns=6) for sd in range(1, 41)]
confere("E3 40 partidas de 6 turnos com a chave ligada rodam sem excecao", len(fs), 40)

print(f"\n{n_ok} OK, {len(falhas)} FALHA" + (": " + "; ".join(falhas) if falhas else ""))
sys.exit(1 if falhas else 0)
