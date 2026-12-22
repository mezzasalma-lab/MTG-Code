"""Testes dirigidos da politica do T1 (Regra 23 estendida a este simulador em 2026-12-14; CLAUDE.md Regras #1 e #10) no Tom Bombadil (`tom_goldfish_v1.py`).
Politica ESCRITA A MAO (este simulador nao tem `tapped_first_pick`: a escolha do terreno e' `play_land`, `max(lands, key=land_option_score)` = gasto possivel no turno, cores que faltam, Urza's Saga, prefere VIRADO no
empate; ele NAO tinha regra de T1 nem de T2). Cada caso monta uma mao e uma biblioteca minimas, poe `state.turn` no turno testado e chama `play_land` de verdade (nao a funcao de politica isolada). Cada caso
roda COM a chave e SEM a chave (controle de corte: a chave desligada tem de dar a jogada antiga). Saida: uma linha por teste, `OK`/`FALHA`; codigo de saida != 0 se algum falha.
O unico gerador de mana de MV <= 1 com `{T}: Add` e' o Sol Ring; Utopia Sprawl (Aura, MV 1) e' caso de fronteira (fora da lista de geradores); os dois nomes que o usuario deu NAO estao na lista.
Uso: python3 -I testes_dirigidos.py   (de qualquer pasta)"""
import importlib.util, os, random, sys
from collections import Counter

AQUI = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
os.chdir(DECK)


def carrega(arq, nome):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(DECK, arq))
    m = importlib.util.module_from_spec(spec); sys.modules[nome] = m; spec.loader.exec_module(m)
    return m


M = carrega("tom_goldfish_v1.py", "tom_t1")
falhas = []; n_ok = 0
CHAVES = ("T1_TAPPED_LAND_FIRST", "T1_MANA_GENERATORS", "T1_MANA_GENERATORS_IMPORTANT", "T1_ALL_ONE_DROPS_IMPORTANT", "T1_IMPORTANT_SPELLS", "T1_POLICY_DIAG", "T1_POLICY_GHOST")


def joga(hand, lib=None, chave=True, turn=1, bf=None, **flags):
    """Chama `play_land` de verdade. Devolve (nome do terreno que saiu da mao, estado)."""
    saved = {k: getattr(M, k) for k in CHAVES}
    M.T1_TAPPED_LAND_FIRST = chave
    for k, v in flags.items():
        setattr(M, k, v)
    try:
        s = M.GameState(rng=random.Random(0), library=list(lib if lib is not None else ["Mountain"] * 40), hand=list(hand), battlefield=list(bf or []))
        s.turn = turn
        s.next_uid = len(s.battlefield) + 1
        antes = Counter(s.hand)
        M.play_land(s, [])
        saiu = antes - Counter(s.hand)
        return (next(iter(saiu)) if saiu else None), s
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
FO, PL, IS, MO = "Forest", "Plains", "Island", "Mountain"
IND, KET, SS, BP, WH, FS = "Indatha Triome", "Ketria Triome", "Serra's Sanctum", "Breeding Pool", "Windswept Heath", "Flooded Strand"
SOL, HEX, SPR, SWO = "Sol Ring", "Hex Parasite", "Utopia Sprawl", "Swords to Plowshares"
nomes = (FO, PL, IS, MO, IND, KET, SS, BP, WH, FS, SOL, HEX, SPR, SWO)
assert all(n in M.CARD_DB for n in nomes)
assert all(n in LISTA for n in nomes), "alguma carta do teste nao esta' na lista do deck"
assert M.T1_MANA_GENERATORS == frozenset({"Sol Ring"}), M.T1_MANA_GENERATORS
assert M.T1_TAPPED_LAND_FIRST is True, "a chave tem de vir ligada por padrao"
assert M.T1_IMPORTANT_SPELLS == frozenset({"Esper Sentinel", "Authority of the Consuls"}) and "Esper Sentinel" not in LISTA and "Authority of the Consuls" not in LISTA
s0 = M.GameState(rng=random.Random(0), library=[], hand=[], battlefield=[])
assert M.land_enters_tapped(s0, IND) and M.land_enters_tapped(s0, KET) and not M.land_enters_tapped(s0, FO) and not M.land_enters_tapped(s0, BP) and not M.land_enters_tapped(s0, SS)

# A) terreno que entra virado x desvirado, no T1
confere("A1 [Forest, Indatha Triome, Sol Ring]: Sol Ring e' gerador (importante) e o Forest paga o {1}: joga o Forest", joga([FO, IND, SOL])[0], FO)
confere("A1d mesma mao, chave DESLIGADA: a regra antiga tambem joga o Forest (gasto 1 > 0)", joga([FO, IND, SOL], chave=False)[0], FO)
confere("A1c mesma mao, T1_MANA_GENERATORS_IMPORTANT=False (minha decisao desligada): joga o Indatha Triome (virado)", joga([FO, IND, SOL], T1_MANA_GENERATORS_IMPORTANT=False)[0], IND)
confere("A2 [Forest, Indatha Triome, Hex Parasite]: Hex Parasite (MV 1) nao e' gerador: joga o Indatha Triome (virado)", joga([FO, IND, HEX])[0], IND)
confere("A2c mesma mao, chave DESLIGADA (controle de corte): a regra antiga joga o Forest (o Hex Parasite era um gasto de 1)", joga([FO, IND, HEX], chave=False)[0], FO)
confere("A2d mesma mao, T1_ALL_ONE_DROPS_IMPORTANT=True (sensibilidade): volta a jogar o Forest = a regra antiga", joga([FO, IND, HEX], T1_ALL_ONE_DROPS_IMPORTANT=True)[0], FO)
confere("A2e mesma mao, T1_IMPORTANT_SPELLS={Hex Parasite} (so' o MECANISMO dos nomes dados pelo usuario, que nao estao na lista): joga o Forest", joga([FO, IND, HEX], T1_IMPORTANT_SPELLS=frozenset({HEX}))[0], FO)
confere("A3 [Forest, Indatha Triome, Utopia Sprawl]: Sprawl (Aura de mana, MV 1) e' CASO DE FRONTEIRA, fora dos geradores: joga o Indatha Triome", joga([FO, IND, SPR])[0], IND)
confere("A3c mesma mao, chave DESLIGADA: a regra antiga joga o Forest (o Sprawl era um gasto de 1)", joga([FO, IND, SPR], chave=False)[0], FO)
confere("A3d mesma mao, T1_MANA_GENERATORS={Sol Ring, Utopia Sprawl} (a variante `T1_com_utopia_sprawl`): joga o Forest", joga([FO, IND, SPR], T1_MANA_GENERATORS=frozenset({SOL, SPR}))[0], FO)
confere("A3e mesma mao, T1_MANA_GENERATORS como LISTA (e' como o config.json entrega): joga o Forest", joga([FO, IND, SPR], T1_MANA_GENERATORS=[SOL, SPR])[0], FO)
confere("A3f [Plains, Indatha Triome, Utopia Sprawl] com Sprawl nos geradores: o Plains nao paga o {G} do Sprawl, nada sai da mao: joga o Indatha Triome", joga([PL, IND, SPR], T1_MANA_GENERATORS=frozenset({SOL, SPR}))[0], IND)
confere("A4 [Forest, Indatha Triome, Sol Ring, Hex Parasite]: o Sol Ring prende o desvirado: joga o Forest", joga([FO, IND, SOL, HEX])[0], FO)
confere("A5 so' terrenos virados [Indatha Triome, Ketria Triome, Sol Ring]: o mesmo com e sem a chave", igual([IND, KET, SOL]), True)
confere("A6 so' terrenos desvirados [Forest, Island, Sol Ring]: o mesmo com e sem a chave", igual([FO, IS, SOL]), True)
confere("A7 [Breeding Pool, Indatha Triome, Sol Ring]: a shockland entra desvirada (convencao: paga os 2 de vida) e paga o Sol Ring: joga a Breeding Pool", joga([BP, IND, SOL])[0], BP)
confere("A7b [Breeding Pool, Indatha Triome, Hex Parasite]: joga o Indatha Triome", joga([BP, IND, HEX])[0], IND)
confere("A7c mesma mao, chave DESLIGADA: a regra antiga joga a Breeding Pool", joga([BP, IND, HEX], chave=False)[0], BP)
confere("A10 [Serra's Sanctum, Forest, Sol Ring]: o Sanctum ({T}: {W} por Encantamento) da' 0 de mana no T1, e' 'funcionalmente virado'; o Forest paga o Sol Ring: joga o Forest", joga([SS, FO, SOL])[0], FO)
confere("A10b [Serra's Sanctum, Forest, Hex Parasite]: o Sanctum conta como virado (0 de mana): joga o Sanctum", joga([SS, FO, HEX])[0], SS)
confere("A10c mesma mao, chave DESLIGADA: joga o Forest", joga([SS, FO, HEX], chave=False)[0], FO)
confere("A10d [Serra's Sanctum, Indatha Triome, Sol Ring]: os dois dao 0 de mana, nenhum desvirado: o mesmo com e sem a chave (e joga o Indatha, de melhor pontuacao)", (igual([SS, IND, SOL]), joga([SS, IND, SOL])[0]), (True, IND))
confere("A11 [Forest, Forest, Indatha Triome, Sol Ring] (Forest repetido na mao): joga o Forest", joga([FO, FO, IND, SOL])[0], FO)
confere("A11b [Forest, Forest, Indatha Triome, Hex Parasite]: joga o Indatha Triome", joga([FO, FO, IND, HEX])[0], IND)
confere("A12 [Indatha Triome, Ketria Triome, Forest, Hex Parasite]: dois virados empatados na pontuacao: joga o primeiro da mao (Indatha)", joga([IND, KET, FO, HEX])[0], IND)
confere("A12b [Ketria Triome, Indatha Triome, Forest, Hex Parasite]: o primeiro da mao (Ketria)", joga([KET, IND, FO, HEX])[0], KET)

# A') fetch: conta pelo terreno que ela de fato busca (`FETCH_TARGET_AS_LAND`)
LIB_TRI = [IND] + [MO] * 39       # Windswept Heath busca Forest/Plains: so' o Indatha serve
LIB_FO = [FO] + [MO] * 39         # so' o Forest serve
confere("A8 [Windswept Heath, Forest, Hex Parasite], alvo da fetch = Indatha Triome (entra virado): a fetch conta como virada, joga a Windswept Heath", joga([WH, FO, HEX], lib=LIB_TRI)[0], WH)
confere("A8c mesma mao, chave DESLIGADA: a regra antiga joga o Forest", joga([WH, FO, HEX], lib=LIB_TRI, chave=False)[0], FO)
n8, s8 = joga([WH, FO, HEX], lib=LIB_TRI)
confere("A8d a fetch foi quebrada de verdade: Indatha em campo VIRADO, fetch no cemiterio, biblioteca 39, 39 de vida, nada conjurado", (sorted(p.card for p in s8.battlefield), [p.tapped for p in s8.battlefield], s8.graveyard, len(s8.library), s8.life, s8.mana_spent_this_turn), ([IND], [True], [WH], 39, 39, 0))
confere("A8b [Windswept Heath, Forest, Sol Ring], alvo = Indatha: o Forest paga o Sol Ring: joga o Forest", joga([WH, FO, SOL], lib=LIB_TRI)[0], FO)
confere("A9 [Windswept Heath, Indatha Triome, Hex Parasite], alvo = Forest (entra desvirado, paga o Hex Parasite): joga o Indatha Triome", joga([WH, IND, HEX], lib=LIB_FO)[0], IND)
confere("A9c mesma mao, chave DESLIGADA: a regra antiga joga a Windswept Heath", joga([WH, IND, HEX], lib=LIB_FO, chave=False)[0], WH)
confere("A9b [Windswept Heath, Indatha Triome, Sol Ring], alvo = Forest: a fetch vira um desvirado que paga o Sol Ring: joga a Windswept Heath", joga([WH, IND, SOL], lib=LIB_FO)[0], WH)
confere("A13 [Flooded Strand, Indatha Triome, Sol Ring] com biblioteca SEM Plains/Island (fetch sem alvo): a fetch nunca e' a jogada de terreno, joga o Indatha Triome (igual a regra antiga)", (joga([FS, IND, SOL])[0], joga([FS, IND, SOL], chave=False)[0]), (IND, IND))

# B) o T2 nao muda; terreno do turno ja' jogado nao entra na politica
PERM = lambda nome, uid: M.Permanent(card=nome, uid=uid, entered_turn=1)
confere("B1 T2 [Forest, Indatha Triome, Hex Parasite] com 1 Plains em campo: o mesmo com e sem a chave", igual([FO, IND, HEX], turn=2, bf=[PERM(PL, 1)]), True)
confere("B2 T2 [Forest, Indatha Triome, Sol Ring] com 1 Plains em campo: o mesmo com e sem a chave", igual([FO, IND, SOL], turn=2, bf=[PERM(PL, 1)]), True)
sB = M.GameState(rng=random.Random(0), library=["Mountain"] * 40, hand=[FO, IND, HEX], battlefield=[PERM(PL, 1)]); sB.turn = 1; sB.lands_played_this_turn = 1; sB.next_uid = 2
M.play_land(sB, [])
confere("B3 com o terreno do turno JA' jogado (`lands_played_this_turn` = 1) nada e' jogado, com a chave ligada", (len(sB.battlefield), sorted(sB.hand)), (1, sorted([FO, IND, HEX])))

# C) o ensaio nao deixa efeito colateral
rs = random.getstate()
nome, s_on = joga([FO, IND, HEX])
confere("C1 a mao depois da jogada (chave ligada) so' perdeu o terreno jogado: sobram Forest e Hex Parasite", sorted(s_on.hand), sorted([FO, HEX]))
confere("C2 a biblioteca nao muda (nenhuma compra/busca no ensaio)", len(s_on.library), 40)
confere("C3 o `random` global e' o mesmo depois (o ensaio nao o toca)", random.getstate() == rs, True)
confere("C4 so' o Indatha em campo, virado, e nenhuma magia conjurada no estado real (o ensaio roda numa copia)", ([(p.card, p.tapped) for p in s_on.battlefield], s_on.mana_spent_this_turn, s_on.next_uid), ([(IND, True)], 0, 2))
nome_off, s_off = joga([IND, HEX])   # uma so' opcao de terreno: nao ha' ensaio; e' o mesmo caminho do estado real
confere("C5 o estado depois da jogada (chave ligada, ensaio rodou) e' o mesmo de quem so' tinha o Indatha na mao (sem ensaio), nos campos de jogo", (s_on.graveyard, s_on.life, s_on.usage, s_on.stack, s_on.lands_played_this_turn, s_on.treasures), (s_off.graveyard, s_off.life, s_off.usage, s_off.stack, s_off.lands_played_this_turn, s_off.treasures))
LIB_DIST = [IND] + sorted(n for n in LISTA if n not in M.LAND_NAMES)[:40]   # biblioteca de cartas DISTINTAS: o embaralhamento da fetch so' e' observavel assim
nomeA, sA = joga([WH, FO, HEX], lib=LIB_DIST)    # a politica escolhe a fetch (alvo Indatha, virado) depois de ensaiar os 2 terrenos
nomeB, sB1 = joga([WH], lib=LIB_DIST)            # uma so' opcao: nao ha' ensaio; e' o caminho da regra antiga
confere("C6 `state.rng` nao e' consumido pelo ensaio: o embaralhamento que a fetch faz no estado real e' o mesmo de quem nao ensaiou nada (bibliotecas de 40 cartas distintas, mesma ordem)", (nomeA, nomeB, sA.library == sB1.library, len(set(sA.library)) > 30), (WH, WH, True, True))

# D) o diagnostico T1_POLICY_DIAG e o modo T1_POLICY_GHOST
d0 = M.T1_POLICY_CHANGES_ANYWHERE
joga([FO, IND, HEX], T1_POLICY_DIAG=True)
confere("D1 T1_POLICY_DIAG conta pelo menos 1 quando a politica difere da regra antiga ([Forest, Indatha, Hex Parasite])", M.T1_POLICY_CHANGES_ANYWHERE - d0 >= 1, True)
d0 = M.T1_POLICY_CHANGES_ANYWHERE
joga([FO, IND, SOL], T1_POLICY_DIAG=True)
confere("D2 T1_POLICY_DIAG nao conta quando coincidem ([Forest, Indatha, Sol Ring])", M.T1_POLICY_CHANGES_ANYWHERE - d0, 0)
d0 = M.T1_POLICY_CHANGES_ANYWHERE
joga([FO, IND, HEX], T1_POLICY_DIAG=True, turn=2, bf=[PERM(PL, 1)])
confere("D3 T1_POLICY_DIAG nao conta no T2", M.T1_POLICY_CHANGES_ANYWHERE - d0, 0)
d0 = M.T1_POLICY_CHANGES_ANYWHERE
joga([FO, IND, HEX], T1_POLICY_DIAG=True, T1_POLICY_GHOST=True)
confere("D4 com GHOST a politica e' ensaiada e o diagnostico conta 0 (GHOST devolve o padrao, entao nao ha' troca), e o jogo e' o da regra antiga (joga o Forest)", (M.T1_POLICY_CHANGES_ANYWHERE - d0, joga([FO, IND, HEX], T1_POLICY_GHOST=True)[0]), (0, FO))

# E) o ensaio do T1 nao tem efeito colateral e os 'virados' sao os que a politica diz, em maos reais
n_estados = n_saiu = n_tapped = 0
virados_por = Counter()
for sd in range(1, 301):
    st = M.new_game(sd); st.turn = 1
    for land in dict.fromkeys(n for n in st.hand if n in M.LAND_NAMES):
        antes = (list(st.hand), [(p.card, p.tapped) for p in st.battlefield], list(st.library), list(st.graveyard), st.mana_spent_this_turn, st.next_uid, st.life, st.rng.getstate(), random.getstate())
        saiu, mana = M._t1_dry_run(st, land)
        depois = (list(st.hand), [(p.card, p.tapped) for p in st.battlefield], list(st.library), list(st.graveyard), st.mana_spent_this_turn, st.next_uid, st.life, st.rng.getstate(), random.getstate())
        assert antes == depois, f"o ensaio mexeu no estado (semente {sd}, terreno {land})"
        n_estados += 1
        n_saiu += bool(saiu)
        if mana == 0:
            n_tapped += 1
            tgt = M.fetch_target(st, land) if land in M.FETCHES else None
            virados_por["etb_tapped" if "etb_tapped" in M.CARD_DB[land].tags else ("fetch -> " + ("virado" if tgt and "etb_tapped" in M.CARD_DB[tgt].tags else "outro") if land in M.FETCHES else land)] += 1
outros = {k: v for k, v in virados_por.items() if k not in ("etb_tapped", "fetch -> virado")}
confere(f"E1 {n_estados} (mao, terreno) de 300 maos reais: o ensaio nao muda mao/campo/biblioteca/cemiterio/mana/uid/vida/rng (assert por par); {n_saiu} deles soltaram magia (> 0: nao e' vacuo)", (n_saiu > 0, n_estados > 0, n_tapped > 0), (True, True, True))
confere(f"E2 terreno que o ensaio chama de 'virado' (mana 0): so' os com `etb_tapped`, fetch -> alvo virado e o Serra's Sanctum (0 Encantamentos no T1): {dict(virados_por)}", set(outros) <= {SS}, True)


# F) partidas inteiras
def normaliza(o):
    if isinstance(o, (set, frozenset)):
        return sorted((normaliza(x) for x in o), key=repr)
    if isinstance(o, dict):
        return {k: normaliza(v) for k, v in sorted(o.items(), key=lambda kv: str(kv[0]))}
    if isinstance(o, (list, tuple)):
        return [normaliza(x) for x in o]
    return o


FORA = ("rng", "interaction_rng", "_mana_cache")   # o repr do rng e' o endereco do objeto; o cache de mana e' derivado do campo


def partida(seed, chave, ghost=False, turns=4, modo="padrao"):
    saved = {k: getattr(M, k) for k in CHAVES}
    M.T1_TAPPED_LAND_FIRST = chave
    M.T1_POLICY_GHOST = ghost
    try:
        r = (M.simulate_one if modo == "padrao" else M.simulate_one_with_interaction)(seed, turns=turns)
        return repr(normaliza({k: v for k, v in vars(r).items() if k not in FORA}))
    finally:
        for k, v in saved.items():
            setattr(M, k, v)


N = 200
dif_ghost = [sd for sd in range(1, N + 1) if partida(sd, True, ghost=True) != partida(sd, False, ghost=True)]
confere(f"F1 {N} partidas de 4 turnos, chave LIGADA + T1_POLICY_GHOST == chave DESLIGADA + GHOST (o ensaio a seco nao tem efeito colateral): sementes divergentes", len(dif_ghost), 0)
dif_ghost_r = [sd for sd in range(1, 101) if partida(sd, True, ghost=True, modo="resiliencia") != partida(sd, False, ghost=True, modo="resiliencia")]
confere("F1r 100 partidas de 4 turnos no modo de resiliencia: chave LIGADA + GHOST == DESLIGADA + GHOST: sementes divergentes", len(dif_ghost_r), 0)
dif = [sd for sd in range(1, N + 1) if partida(sd, True) != partida(sd, False)]
confere(f"F2 as mesmas {N} partidas, chave LIGADA x DESLIGADA (sem GHOST): a chave muda o jogo em pelo menos 1 partida (so' o numero > 0 importa: {len(dif)} de {N})", len(dif) > 0, True)
fs = [partida(sd, True, turns=6) for sd in range(1, 41)]
confere("F3 40 partidas de 6 turnos com a chave ligada rodam sem excecao", len(fs), 40)
fr = [partida(sd, True, turns=6, modo="resiliencia") for sd in range(1, 41)]
confere("F3r 40 partidas de 6 turnos no modo de resiliencia com a chave ligada rodam sem excecao", len(fr), 40)

print(f"\n{n_ok} OK, {len(falhas)} FALHA" + (": " + "; ".join(falhas) if falhas else ""))
sys.exit(1 if falhas else 0)
