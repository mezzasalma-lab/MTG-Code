"""Testes dirigidos da politica do T1 (Regra 23 estendida a este simulador em 2026-12-14; CLAUDE.md Regras #1 e #10) no Vihaan (`vihaan_goldfish_v1.py`).
Politica ESCRITA A MAO (este simulador nao tem `tapped_first_pick`: a escolha do terreno e' `choose_land_to_play`, que desde 2026-10-03 ja' tinha uma regra de T1/T2 "tapped primeiro, salvo se o tapped
fizer perder uma jogada", onde QUALQUER permanente castavel segurava o desvirado; a ordem base e' a da mao). Cada caso monta uma mao e uma biblioteca minimas, poe `state.turn` no turno testado e chama
`play_land` de verdade (nao a funcao de politica isolada). Cada caso roda COM a chave e SEM a chave (controle de corte: a chave desligada tem de dar a jogada antiga). Saida: uma linha por teste,
`OK`/`FALHA`; codigo de saida != 0 se algum falha. O unico gerador de mana de MV <= 1 da lista e' o Sol Ring; os dois nomes que o usuario deu (Esper Sentinel, Authority of the Consuls) NAO estao na lista.
Terrenos virados no T1 (sem basicos em campo): Bojuka Bog e Path of Ancestry (sempre), Clifftop Retreat / Dragonskull Summit / Isolated Chapel (checklands). Blood Crypt (shockland) nunca entra virado aqui.
Uso: python3 -I testes_dirigidos.py   (de qualquer pasta)"""
import importlib.util, os, random, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
os.chdir(DECK)


def carrega(arq, nome):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(DECK, arq))
    m = importlib.util.module_from_spec(spec); sys.modules[nome] = m; spec.loader.exec_module(m)
    return m


M = carrega("vihaan_goldfish_v1.py", "vh_t1")
falhas = []; n_ok = 0
CHAVES = ("T1_TAPPED_LAND_FIRST", "T1_MANA_GENERATORS_IMPORTANT", "T1_ALL_ONE_DROPS_IMPORTANT", "T1_IMPORTANT_SPELLS", "T1_POLICY_DIAG", "T1_POLICY_GHOST")


def joga(hand, lib=None, chave=True, turn=1, bf=None, lands_played=0, **flags):
    saved = {k: getattr(M, k) for k in CHAVES}
    M.T1_TAPPED_LAND_FIRST = chave
    for k, v in flags.items():
        setattr(M, k, v)
    try:
        s = M.GameState(library=list(lib if lib is not None else ["Mountain"] * 40), hand=list(hand), battlefield=list(bf or []))
        s.turn = turn
        s.lands_played_this_turn = lands_played
        M.play_land(s)
        novos = s.battlefield[len(bf or []):]
        return (novos[0] if novos else None), s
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
SW, MO, PL, BOG, POA, CLIFF, DRAGON, CHAPEL, BC, CT = "Swamp", "Mountain", "Plains", "Bojuka Bog", "Path of Ancestry", "Clifftop Retreat", "Dragonskull Summit", "Isolated Chapel", "Blood Crypt", "Command Tower"
SOL, RECL, ASG = "Sol Ring", "Phyrexian Reclamation", "Arcane Signet"
assert all(n in M.CARD_DB for n in (SW, MO, PL, BOG, POA, CLIFF, DRAGON, CHAPEL, BC, CT, SOL, RECL, ASG))
assert all(n in LISTA for n in (SW, MO, PL, BOG, POA, CLIFF, DRAGON, CHAPEL, BC, CT, SOL, RECL, ASG)), "alguma carta do teste nao esta' na lista do deck"
assert M.T1_MANA_GENERATORS == frozenset({"Sol Ring"}), M.T1_MANA_GENERATORS
assert M.T1_TAPPED_LAND_FIRST is True, "a chave tem de vir ligada por padrao"
assert M.T1_IMPORTANT_SPELLS == frozenset({"Esper Sentinel", "Authority of the Consuls"}) and "Esper Sentinel" not in LISTA and "Authority of the Consuls" not in LISTA
assert M.TAPPED_LAND_FIRST_ENABLED and M.TAPPED_LAND_FIRST_MAX_TURN == 2 and M.TAPPED_LAND_FIRST_SKIP_IF_LOSES_PLAY, "a regra antiga de T1/T2 tem de estar ligada (e' o controle)"
s0 = M.GameState(library=[], hand=[], battlefield=[])
assert all(M.land_enters_tapped(s0, n) for n in (BOG, POA, CLIFF, DRAGON, CHAPEL)), "esses 5 entram virados no T1 sem basicos"
assert not any(M.land_enters_tapped(s0, n) for n in (SW, MO, PL, BC, CT)), "esses 5 entram desvirados"

# A) terreno que entra virado x desvirado, no T1
confere("A1 [Swamp, Bojuka Bog, Sol Ring]: Sol Ring e' gerador (importante) e o Swamp paga o {1}: joga o Swamp", joga([SW, BOG, SOL])[0], SW)
confere("A1d mesma mao, chave DESLIGADA: a regra antiga tambem joga o Swamp (o Sol Ring e' uma jogada)", joga([SW, BOG, SOL], chave=False)[0], SW)
confere("A1c mesma mao, T1_MANA_GENERATORS_IMPORTANT=False (minha decisao desligada): joga o Bojuka Bog (virado)", joga([SW, BOG, SOL], T1_MANA_GENERATORS_IMPORTANT=False)[0], BOG)
confere("A2 [Swamp, Bojuka Bog, Phyrexian Reclamation]: Reclamation (MV 1, `{B}`) nao e' gerador: joga o Bojuka Bog (virado)", joga([SW, BOG, RECL])[0], BOG)
confere("A2c mesma mao, chave DESLIGADA (controle de corte): a regra antiga joga o Swamp (a Reclamation era uma jogada)", joga([SW, BOG, RECL], chave=False)[0], SW)
confere("A2d mesma mao, T1_ALL_ONE_DROPS_IMPORTANT=True (sensibilidade): volta a jogar o Swamp = a regra antiga", joga([SW, BOG, RECL], T1_ALL_ONE_DROPS_IMPORTANT=True)[0], SW)
confere("A2e mesma mao, T1_IMPORTANT_SPELLS={Phyrexian Reclamation} (so' o MECANISMO dos nomes dados pelo usuario, que nao estao na lista): joga o Swamp", joga([SW, BOG, RECL], T1_IMPORTANT_SPELLS=frozenset({RECL}))[0], SW)
confere("A3 [Mountain, Bojuka Bog, Phyrexian Reclamation]: o Mountain nao paga o {B} da Reclamation, nada sai da mao: joga o Bojuka Bog", joga([MO, BOG, RECL])[0], BOG)
confere("A4 [Clifftop Retreat, Plains, Sol Ring]: o checkland entra virado no T1 (0 basicos em campo) e o Plains paga o Sol Ring: joga o Plains", joga([CLIFF, PL, SOL])[0], PL)
confere("A4b [Clifftop Retreat, Swamp, Phyrexian Reclamation]: joga o Clifftop Retreat (virado)", joga([CLIFF, SW, RECL])[0], CLIFF)
confere("A4c mesma mao, chave DESLIGADA: a regra antiga joga o Swamp", joga([CLIFF, SW, RECL], chave=False)[0], SW)
confere("A5 [Isolated Chapel, Swamp, Sol Ring] (checkland sem basico em campo: entra virado): joga o Swamp", joga([CHAPEL, SW, SOL])[0], SW)
confere("A5b [Dragonskull Summit, Mountain, Phyrexian Reclamation]: o Mountain nao paga o {B}: joga o Dragonskull Summit", joga([DRAGON, MO, RECL])[0], DRAGON)
confere("A6 [Swamp, Bojuka Bog] sem magia: joga o Bojuka Bog", joga([SW, BOG])[0], BOG)
confere("A6c mesma mao, chave DESLIGADA: tambem o Bojuka Bog (nada a perder)", joga([SW, BOG], chave=False)[0], BOG)
confere("A7 [Swamp, Swamp, Bojuka Bog, Sol Ring] (Swamp repetido na mao): joga o Swamp", joga([SW, SW, BOG, SOL])[0], SW)
confere("A7b [Swamp, Swamp, Bojuka Bog, Phyrexian Reclamation]: joga o Bojuka Bog", joga([SW, SW, BOG, RECL])[0], BOG)
confere("A8 so' terrenos desvirados [Mountain, Plains, Sol Ring]: o mesmo com e sem a chave", igual([MO, PL, SOL]), True)
confere("A9 so' terrenos virados [Path of Ancestry, Bojuka Bog, Sol Ring]: o mesmo com e sem a chave", igual([POA, BOG, SOL]), True)
confere("A10 [Swamp, Bojuka Bog, Arcane Signet] (MV 2, nao sai com 1 terreno): joga o Bojuka Bog, igual a regra antiga", (joga([SW, BOG, ASG])[0], joga([SW, BOG, ASG], chave=False)[0]), (BOG, BOG))
confere("A11 [Swamp, Bojuka Bog, Sol Ring, Phyrexian Reclamation]: o Sol Ring prende o desvirado: joga o Swamp", joga([SW, BOG, SOL, RECL])[0], SW)
confere("A12 [Blood Crypt, Bojuka Bog, Sol Ring] (shockland: a convencao do arquivo e' pagar os 2 de vida, nunca entra virado): joga o Blood Crypt", joga([BC, BOG, SOL])[0], BC)
confere("A13 [Bojuka Bog, Swamp, Sol Ring] (virado primeiro na mao): joga o Swamp, a ordem da mao nao decide", joga([BOG, SW, SOL])[0], SW)
confere("A14 [Command Tower, Isolated Chapel, Sol Ring]: joga o Command Tower", joga([CT, CHAPEL, SOL])[0], CT)

# B) o T2 nao muda (regra antiga intacta); terreno do turno ja' jogado e terreno de impulso nao entram na politica
confere("B1 T2 [Plains, Bojuka Bog, Arcane Signet] com 1 Swamp em campo: o Signet (MV 2) precisa do 2o terreno desvirado: o mesmo com e sem a chave", igual([PL, BOG, ASG], turn=2, bf=[SW]), True)
confere("B1b o mesmo T2, o terreno jogado e' o Plains (a regra antiga de T2 segura o desvirado)", joga([PL, BOG, ASG], turn=2, bf=[SW])[0], PL)
confere("B2 T2 [Swamp, Bojuka Bog, Phyrexian Reclamation] com 1 Mountain em campo: o mesmo com e sem a chave", igual([SW, BOG, RECL], turn=2, bf=[MO]), True)
confere("B3 T2 [Swamp, Bojuka Bog, Sol Ring] com 1 Swamp em campo: o mesmo com e sem a chave", igual([SW, BOG, SOL], turn=2, bf=[SW]), True)
confere("B4 com o terreno do turno JA' jogado (`lands_played_this_turn` = 1) nada e' jogado, com a chave ligada", joga([SW, BOG, RECL], lands_played=1)[0], None)
saved_i = M.IMPULSE_LAND_PLAY_ENABLED


def joga_impulso(chave):
    M.T1_TAPPED_LAND_FIRST = chave
    try:
        s = M.GameState(library=["Mountain"] * 40, hand=[SW, RECL], battlefield=[])
        s.turn = 1
        s.impulse_lands = [(BOG, 1)]
        M.play_land(s)
        return s.battlefield, sorted(s.hand)
    finally:
        M.T1_TAPPED_LAND_FIRST = True


confere("B5 terreno do exilio (impulse land, Prosper) jogado como o terreno do turno: a politica nao roda, o mesmo com e sem a chave", joga_impulso(True) == joga_impulso(False) and joga_impulso(True) == ([BOG], sorted([SW, RECL])), True)

# C) o ensaio nao deixa efeito colateral
rs = random.getstate()
nome, s_on = joga([SW, BOG, RECL])
confere("C1 a mao depois da jogada (chave ligada) so' perdeu o terreno jogado: sobram Swamp e Phyrexian Reclamation", sorted(s_on.hand), sorted([SW, RECL]))
confere("C2 a biblioteca nao muda (nenhuma compra/busca no ensaio)", len(s_on.library), 40)
confere("C3 o `random` global e' o mesmo depois (o ensaio nao o toca)", random.getstate() == rs, True)
confere("C4 so' o terreno em campo e nenhuma magia conjurada no estado real (o ensaio roda numa copia)", (s_on.battlefield, s_on.mana_spent_this_turn), ([BOG], 0))
confere("C5 o Bojuka Bog jogado entra virado no estado real", s_on.tapped_lands_this_turn, {BOG})
confere("C6 contador legado: escolher o virado soma 1 em `tapped_land_first_plays_total` e nada em `..._skipped_...`", (s_on.tapped_land_first_plays_total, s_on.tapped_land_skipped_for_play_total), (1, 0))
nome, s_sol = joga([SW, BOG, SOL])
confere("C7 contador legado: ficar com o desvirado por uma magia importante soma 1 em `tapped_land_skipped_for_play_total`", (s_sol.tapped_land_first_plays_total, s_sol.tapped_land_skipped_for_play_total), (0, 1))
confere("C8 o Swamp jogado no lugar do virado entra desvirado no estado real", s_sol.tapped_lands_this_turn, set())

# D) o diagnostico T1_POLICY_DIAG
d0 = M.T1_POLICY_CHANGES_ANYWHERE
joga([SW, BOG, RECL], T1_POLICY_DIAG=True)
confere("D1 T1_POLICY_DIAG conta pelo menos 1 quando a politica difere da regra antiga ([Swamp, Bojuka Bog, Reclamation])", M.T1_POLICY_CHANGES_ANYWHERE - d0 >= 1, True)
d0 = M.T1_POLICY_CHANGES_ANYWHERE
joga([SW, BOG, SOL], T1_POLICY_DIAG=True)
confere("D2 T1_POLICY_DIAG nao conta quando coincidem ([Swamp, Bojuka Bog, Sol Ring])", M.T1_POLICY_CHANGES_ANYWHERE - d0, 0)
d0 = M.T1_POLICY_CHANGES_ANYWHERE
joga([SW, BOG, RECL], T1_POLICY_DIAG=True, turn=2, bf=[MO])
confere("D3 T1_POLICY_DIAG nao conta no T2", M.T1_POLICY_CHANGES_ANYWHERE - d0, 0)
d0 = M.T1_POLICY_CHANGES_ANYWHERE
joga([SW, BOG, RECL], T1_POLICY_DIAG=True, T1_POLICY_GHOST=True)
confere("D4 com GHOST a politica e' ensaiada e o diagnostico conta, mas o jogo e' o da regra antiga (joga o Swamp)", (M.T1_POLICY_CHANGES_ANYWHERE - d0 >= 1, joga([SW, BOG, RECL], T1_POLICY_GHOST=True)[0]), (True, SW))

# E) o ensaio do T1 e' consistente com o da regra antiga (mesma mana gasta) e nao tem efeito colateral, em maos reais
n_estados = n_gasta = n_dif = 0
for sd in range(1, 301):
    rng = random.Random(sd)
    hand, lib, mulls = M.mulligan(rng, library=M.library_with_swap(None))
    st = M.GameState(hand=hand, library=lib, mulligans=mulls); st.turn = 1
    antes = (list(st.hand), list(st.battlefield), st.mana_spent_this_turn, set(st.tapped_lands_this_turn), list(st.library))
    for land in dict.fromkeys(n for n in st.hand if n in M.LAND_NAMES):
        cast, gasto = M._t1_dry_run(st, land)
        n_estados += 1
        if gasto > 0:
            n_gasta += 1
        if gasto != M.dry_run_mana_spent(st, land):
            n_dif += 1
    assert antes == (list(st.hand), list(st.battlefield), st.mana_spent_this_turn, set(st.tapped_lands_this_turn), list(st.library)), f"o ensaio mexeu no estado (semente {sd})"
confere(f"E1 `_t1_dry_run` gasta a mesma mana que `dry_run_mana_spent` em {n_estados} (mao, terreno) de 300 maos reais (e em {n_gasta} delas o gasto e' > 0: o teste nao e' vacuo)", (n_dif, n_gasta > 0, n_estados > 0), (0, True, True))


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
    M.T1_POLICY_GHOST = ghost
    try:
        r = M.simulate_one(seed, turns=turns)
        return repr(normaliza({k: v for k, v in vars(r).items() if k not in ("rng", "interaction_rng")}))   # os objetos `random.Random` ficam de fora: o repr deles e' o endereco
    finally:
        for k, v in saved.items():
            setattr(M, k, v)


N = 200
dif_ghost = [sd for sd in range(1, N + 1) if partida(sd, True, ghost=True) != partida(sd, False, ghost=True)]
confere(f"F1 {N} partidas de 4 turnos, chave LIGADA + T1_POLICY_GHOST == chave DESLIGADA + GHOST (o ensaio a seco nao tem efeito colateral): sementes divergentes", len(dif_ghost), 0)
dif = [sd for sd in range(1, N + 1) if partida(sd, True) != partida(sd, False)]
confere(f"F2 as mesmas {N} partidas, chave LIGADA x DESLIGADA (sem GHOST): a chave muda o jogo em pelo menos 1 partida (so' o numero > 0 importa: {len(dif)} de {N})", len(dif) > 0, True)
fs = [partida(sd, True, turns=6) for sd in range(1, 41)]
confere("F3 40 partidas de 6 turnos com a chave ligada rodam sem excecao", len(fs), 40)

print(f"\n{n_ok} OK, {len(falhas)} FALHA" + (": " + "; ".join(falhas) if falhas else ""))
sys.exit(1 if falhas else 0)
