"""Testes dirigidos da politica do T1 (Regra 23 estendida a este simulador em 2026-12-14; CLAUDE.md Regras #1 e #10) no Rat King (`ratking_goldfish_v1.py`).
Cada caso monta uma mao e uma biblioteca minimas, poe `state.turn` no turno testado e chama `play_land` de verdade (nao a funcao de politica isolada). Cada caso roda COM a chave e SEM a chave
(controle de corte: a chave desligada tem de dar a jogada antiga). Saida: uma linha por teste, `OK`/`FALHA`; codigo de saida != 0 se algum falha.
Neste simulador `play_land(state)` nao recebe `log`, nao ha FETCH nem triome na lista (conferido por `LAND_NAMES`/tags: Big Apple, Bojuka Bog, Crypt of Agadeem entram virados; Castle Locthwain entra virado
sem Swamp), e a regra de 2026-10-05 media o MANA GASTO no ensaio (`TAPPED_FIRST_COUNTS_MANA`), nao o MV que sai da mao: no T1 a politica nova mede o que SAI DA MAO e se o terreno da' mana neste turno.
Uso: python3 -I testes_dirigidos.py   (de qualquer pasta)"""
import dataclasses, importlib.util, os, random, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
os.chdir(DECK)


def carrega(arq, nome):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(DECK, arq))
    m = importlib.util.module_from_spec(spec); sys.modules[nome] = m; spec.loader.exec_module(m)
    return m


M = carrega("ratking_goldfish_v1.py", "rk_t1")
falhas = []; n_ok = 0
CHAVES = ("T1_TAPPED_LAND_FIRST", "T1_MANA_GENERATORS_IMPORTANT", "T1_ALL_ONE_DROPS_IMPORTANT", "T1_IMPORTANT_SPELLS", "T1_POLICY_DIAG", "TAPPED_LAND_FIRST_GHOST")


def joga(hand, lib=None, chave=True, turn=1, bf=None, **flags):
    saved = {k: getattr(M, k) for k in CHAVES}
    M.T1_TAPPED_LAND_FIRST = chave
    for k, v in flags.items():
        setattr(M, k, v)
    try:
        s = M.GameState(library=list(lib if lib is not None else ["Swamp"] * 20), hand=list(hand), battlefield=list(bf or []))
        s.turn = turn
        M.play_land(s)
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
LISTA = set(M.BASE_LIBRARY)
S, BA, BB, CR, CL, SOL, SK, RE, DR, EC, UR, TAK = ("Swamp", "Big Apple, 3 a.m.", "Bojuka Bog", "Crypt of Agadeem", "Castle Locthwain", "Sol Ring", "Skullclamp", "Reanimate", "Dark Ritual",
                                                   "Echoing Return", "Urborg, Tomb of Yawgmoth", "Takenuma, Abandoned Mire")
NYK, SWY, TTC = "Nykthos, Shrine to Nyx", "Swarmyard", "Three Tree City"
assert all(n in M.CARD_DB for n in (S, BA, BB, CR, CL, SOL, SK, RE, DR, EC, UR, TAK, NYK, SWY, TTC))
assert all(n in LISTA for n in (S, BA, BB, CR, CL, SOL, SK, RE, DR, EC, UR, TAK, NYK, SWY, TTC)), "alguma carta do teste nao esta' na lista do deck"
assert M.T1_MANA_GENERATORS == frozenset({"Sol Ring"}), M.T1_MANA_GENERATORS
assert M.T1_TAPPED_LAND_FIRST is True, "a chave tem de vir ligada por padrao"
assert M.T1_IMPORTANT_SPELLS == frozenset({"Esper Sentinel", "Authority of the Consuls"}) and "Esper Sentinel" not in LISTA and "Authority of the Consuls" not in LISTA
assert M.TAPPED_FIRST_COUNTS_MANA is True and M.TAPPED_FIRST_TIEBREAK_DEV is False, "a regra de 2026-10-05 tem de estar como foi arquivada"
assert not any("fetch" in M.CARD_DB[n].tags or "triome" in M.CARD_DB[n].tags for n in M.LAND_NAMES), "ha' fetch/triome na lista: este arquivo de testes nao os cobre"

# A) terreno que entra virado x desvirado
confere("A1 [Swamp, Big Apple, Sol Ring]: Sol Ring e' gerador (importante) e o Swamp paga o {1}; o Big Apple entra virado: joga o Swamp", joga([S, BA, SOL])[0], [S])
confere("A1c mesma mao, T1_MANA_GENERATORS_IMPORTANT=False (minha decisao desligada): joga o Big Apple", joga([S, BA, SOL], T1_MANA_GENERATORS_IMPORTANT=False)[0], [BA])
confere("A1d mesma mao, chave DESLIGADA: a regra antiga joga o Swamp (o mesmo)", joga([S, BA, SOL], chave=False)[0], [S])
confere("A2 [Swamp, Big Apple, Skullclamp]: Skullclamp (MV 1) NAO e' gerador: joga o Big Apple (virado)", joga([S, BA, SK])[0], [BA])
confere("A2c mesma mao, chave DESLIGADA (controle de corte): a regra antiga ve 1 de mana gasto com o Swamp e joga o Swamp", joga([S, BA, SK], chave=False)[0], [S])
confere("A2d mesma mao, T1_ALL_ONE_DROPS_IMPORTANT=True (sensibilidade): volta a jogar o Swamp = a regra antiga", joga([S, BA, SK], T1_ALL_ONE_DROPS_IMPORTANT=True)[0], [S])
confere("A2e mesma mao, T1_IMPORTANT_SPELLS={Skullclamp} (so' o MECANISMO dos nomes dados pelo usuario, que nao estao na lista): joga o Swamp", joga([S, BA, SK], T1_IMPORTANT_SPELLS=frozenset({SK}))[0], [S])
confere("A3 [Swamp, Bojuka Bog, Reanimate]: Reanimate (MV 1) nao e' gerador: joga o Bojuka Bog", joga([S, BB, RE])[0], [BB])
confere("A3c mesma mao, chave DESLIGADA: a regra antiga joga o Swamp", joga([S, BB, RE], chave=False)[0], [S])
confere("A4 [Swamp, Big Apple, Echoing Return]: Echoing Return (MV 1) nao e' gerador: joga o Big Apple", joga([S, BA, EC])[0], [BA])
confere("A4c mesma mao, chave DESLIGADA: joga o Swamp", joga([S, BA, EC], chave=False)[0], [S])
confere("A5 [Swamp, Crypt of Agadeem, Dark Ritual]: Dark Ritual nao e' gerador (e' ritual de uso unico, fora do criterio `{T}: Add` reutilizavel): joga a Crypt (virada)", joga([S, CR, DR])[0], [CR])
confere("A5c mesma mao, chave DESLIGADA: a regra antiga tambem joga a Crypt (mana LIQUIDO do Ritual: -3 + 3 = 0, classe (l) da Regra #10): o mesmo", joga([S, CR, DR], chave=False)[0], [CR])
confere("A6 [Swamp, Castle Locthwain, Sol Ring]: Castle entra virado sem Swamp; o Swamp paga o Sol Ring: joga o Swamp", joga([S, CL, SOL])[0], [S])
confere("A7 [Swamp, Castle Locthwain, Skullclamp]: Castle entra virado (sem Swamp em campo): joga o Castle", joga([S, CL, SK])[0], [CL])
confere("A7c mesma mao, chave DESLIGADA: a regra antiga joga o Swamp", joga([S, CL, SK], chave=False)[0], [S])
confere("A8 [Swamp, Swamp, Big Apple, Sol Ring] (Swamp repetido na mao): a politica ensaia cada terreno DISTINTO e joga o Swamp", joga([S, S, BA, SOL])[0], [S])
confere("A8b [Swamp, Swamp, Big Apple, Skullclamp]: joga o Big Apple", joga([S, S, BA, SK])[0], [BA])
confere("A9 [Takenuma, Bojuka Bog, Skullclamp]: Takenuma entra desvirada (`{T}: Add {B}`), Skullclamp nao e' gerador: joga o Bojuka Bog", joga([TAK, BB, SK])[0], [BB])
confere("A9c mesma mao, chave DESLIGADA: joga a Takenuma", joga([TAK, BB, SK], chave=False)[0], [TAK])
confere("A10 [Three Tree City, Bojuka Bog, Skullclamp]: Three Tree City entra desvirada (`{T}: Add {C}`): joga o Bojuka Bog", joga([TTC, BB, SK])[0], [BB])
confere("A11 [Nykthos, Big Apple, Sol Ring]: Nykthos (`{T}: Add {C}`) paga o Sol Ring: joga a Nykthos", joga([NYK, BA, SOL])[0], [NYK])
confere("A12 [Swarmyard, Big Apple, Sol Ring]: Swarmyard (`{T}: Add {C}`) paga o Sol Ring: joga o Swarmyard", joga([SWY, BA, SOL])[0], [SWY])
confere("A13 so' terrenos que entram virados [Big Apple, Bojuka Bog, Sol Ring]: o mesmo com e sem a chave", igual([BA, BB, SOL]), True)
confere("A14 so' terrenos desvirados [Swamp, Takenuma, Skullclamp]: o mesmo com e sem a chave", igual([S, TAK, SK]), True)
confere("A15 [Swamp, Urborg, Skullclamp]: os dois desvirados: o mesmo com e sem a chave (o padrao do deck: Urborg)", joga([S, UR, SK])[0], [UR])
confere("A16 um terreno so' na mao [Big Apple, Skullclamp]: joga o que ha", igual([BA, SK]), True)

# B) T2 e T3 nao mudam
confere("B1 T2 [Swamp, Big Apple, Skullclamp] com 1 Swamp em campo: a regra de T2 e' a de 2026-10-05, o mesmo com e sem a chave", igual([S, BA, SK], turn=2, bf=[S]), True)
confere("B2 T3 [Swamp, Big Apple, Skullclamp] com 2 Swamp em campo: o mesmo com e sem a chave", igual([S, BA, SK], turn=3, bf=[S, S]), True)

# C) o ensaio nao deixa efeito colateral
rs = random.getstate()
nome, s_on = joga([S, BA, SK])
confere("C1 a mao depois da jogada (chave ligada) so' perdeu o terreno jogado: sobram Swamp e Skullclamp", sorted(s_on.hand), sorted([S, SK]))
confere("C2 a biblioteca nao muda (nenhuma compra/busca no ensaio)", len(s_on.library), 20)
confere("C3 o `random` global e' o mesmo depois (o ensaio restaura o estado)", random.getstate() == rs, True)
confere("C4 so' 1 terreno jogado e nenhuma magia conjurada no estado real (o ensaio roda numa copia)", (s_on.lands_played_this_turn, s_on.mana_spent_this_turn), (1, 0))
confere("C5 o Big Apple jogado entra virado no estado real", s_on.tapped_lands_this_turn, {BA})

# D) o diagnostico T1_POLICY_DIAG
d0 = M.T1_POLICY_CHANGES_ANYWHERE
joga([S, BA, SK], T1_POLICY_DIAG=True)
confere("D1 T1_POLICY_DIAG conta 1 quando a politica nova difere da antiga ([Swamp, Big Apple, Skullclamp])", M.T1_POLICY_CHANGES_ANYWHERE - d0, 1)
d0 = M.T1_POLICY_CHANGES_ANYWHERE
joga([S, BA, SOL], T1_POLICY_DIAG=True)
confere("D2 T1_POLICY_DIAG nao conta quando as duas coincidem ([Swamp, Big Apple, Sol Ring])", M.T1_POLICY_CHANGES_ANYWHERE - d0, 0)
d0 = M.T1_POLICY_CHANGES_ANYWHERE
joga([S, BA, SK], T1_POLICY_DIAG=True, turn=2, bf=[S])
confere("D3 T1_POLICY_DIAG nao conta no T2", M.T1_POLICY_CHANGES_ANYWHERE - d0, 0)

# E) a MDFC Fell the Profane // Fell Mire nao entra na politica do T1 (so' e' jogada como terreno quando nao ha terreno na mao)
FELL = M.FELL_CARD
confere("E1 [Swamp, Fell the Profane // Fell Mire] T1: `lands_in_hand` so' tem o Swamp: o mesmo com e sem a chave", igual([S, FELL]), True)
confere("E2 [Fell the Profane // Fell Mire, Sol Ring] T1 sem terreno na mao: a MDFC entra como terreno; o mesmo com e sem a chave", igual([FELL, SOL]), True)


# F) partidas inteiras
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
    M.TAPPED_LAND_FIRST_GHOST = ghost
    try:
        s = M.simulate_one(seed, turns=turns)
        d = {k: v for k, v in vars(s).items() if k != "interaction_rng"}
        return repr(normaliza(d))
    finally:
        for k, v in saved.items():
            setattr(M, k, v)


N = 200
dif_ghost = [sd for sd in range(1, N + 1) if partida(sd, True, ghost=True) != partida(sd, False, ghost=True)]
confere(f"F1 {N} partidas de 4 turnos, chave LIGADA + TAPPED_LAND_FIRST_GHOST == chave DESLIGADA + GHOST (o ensaio a seco nao tem efeito colateral): sementes divergentes", len(dif_ghost), 0)
dif = [sd for sd in range(1, N + 1) if partida(sd, True) != partida(sd, False)]
confere(f"F2 as mesmas {N} partidas, chave LIGADA x DESLIGADA (sem GHOST): a chave muda o jogo em pelo menos 1 partida (so' o numero > 0 importa: {len(dif)} de {N})", len(dif) > 0, True)
fs = [partida(sd, True, turns=6) for sd in range(1, 41)]
confere("F3 40 partidas de 6 turnos com a chave ligada rodam sem excecao", len(fs), 40)

print(f"\n{n_ok} OK, {len(falhas)} FALHA" + (": " + "; ".join(falhas) if falhas else ""))
sys.exit(1 if falhas else 0)
