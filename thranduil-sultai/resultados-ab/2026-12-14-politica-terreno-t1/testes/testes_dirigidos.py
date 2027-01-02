"""Testes dirigidos da politica do T1 (Regra 23 estendida a este simulador em 2026-12-14; CLAUDE.md Regras #1 e #10) no Thranduil (`thranduil_goldfish_v1.py`).
Cada caso monta uma mao e uma biblioteca minimas, poe `state.turn` no turno testado e chama `play_land` de verdade (nao a funcao de politica isolada). Cada caso roda COM a chave e SEM a chave
(controle de corte: a chave desligada tem de dar a jogada antiga). Saida: uma linha por teste, `OK`/`FALHA`; codigo de saida != 0 se algum falha.
Neste simulador `play_land(state, log)` recebe `log` e nao ha FETCH na lista (conferido: nenhum dos 28 terrenos distintos busca na biblioteca), entao nao ha caso de fetch.
Uso: python3 -I testes_dirigidos.py   (de qualquer pasta)"""
import importlib.util, os, random, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
os.chdir(DECK)


def carrega(arq, nome):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(DECK, arq))
    m = importlib.util.module_from_spec(spec); sys.modules[nome] = m; spec.loader.exec_module(m)
    return m


M = carrega("thranduil_goldfish_v1.py", "th_t1")
falhas = []; n_ok = 0
CHAVES = ("T1_TAPPED_LAND_FIRST", "T1_MANA_GENERATORS_IMPORTANT", "T1_ALL_ONE_DROPS_IMPORTANT", "T1_IMPORTANT_SPELLS")


def joga(hand, lib=None, chave=True, turn=1, bf=None, **flags):
    saved = {k: getattr(M, k) for k in CHAVES}
    M.T1_TAPPED_LAND_FIRST = chave
    for k, v in flags.items():
        setattr(M, k, v)
    try:
        s = M.GameState(rng=random.Random(1), library=list(lib if lib is not None else ["Forest"] * 20), hand=list(hand), battlefield=list(bf or []))
        s.turn = turn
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
LISTA = set(M.parse_decklist(M.DECKLIST_TEXT))
assert all(n in M.CARD_DB for n in ("Forest", "Island", "Swamp", "Zagoth Triome", "Elvenking's Halls", "Malakir Rebirth // Malakir Mire", "Gilt-Leaf Palace", "Hinterland Harbor", "Elvish Mystic", "Llanowar Elves", "Sol Ring", "Elves of Deep Shadow", "Allosaurus Shepherd", "Arbor Elf"))
assert all(n in LISTA for n in ("Zagoth Triome", "Elvenking's Halls", "Malakir Rebirth // Malakir Mire", "Gilt-Leaf Palace", "Hinterland Harbor", "Elvish Mystic", "Llanowar Elves", "Sol Ring", "Elves of Deep Shadow", "Allosaurus Shepherd", "Arbor Elf")), "as cartas dos testes estao na lista"
assert M.T1_MANA_GENERATORS == frozenset({"Elves of Deep Shadow", "Elvish Mystic", "Llanowar Elves", "Sol Ring"}), M.T1_MANA_GENERATORS
assert M.T1_TAPPED_LAND_FIRST is True, "a chave tem de vir ligada por padrao"
assert M.T1_IMPORTANT_SPELLS == frozenset({"Esper Sentinel", "Authority of the Consuls"}) and "Esper Sentinel" not in LISTA and "Authority of the Consuls" not in LISTA

TRI, FO, IS, SW = "Zagoth Triome", "Forest", "Island", "Swamp"
MYS, LLA, SOL, EDS, SHEP, ARB = "Elvish Mystic", "Llanowar Elves", "Sol Ring", "Elves of Deep Shadow", "Allosaurus Shepherd", "Arbor Elf"
HALLS, MALAKIR, GILT, HARBOR = "Elvenking's Halls", "Malakir Rebirth // Malakir Mire", "Gilt-Leaf Palace", "Hinterland Harbor"

# A) terreno que entra virado x desvirado
confere("A1 [Forest, Zagoth Triome, Elvish Mystic]: Elvish Mystic e' gerador de mana (importante) e o Forest o libera; a Triome entra virada: joga o Forest", joga([FO, TRI, MYS])[0], [FO])
confere("A1c mesma mao, T1_MANA_GENERATORS_IMPORTANT=False (minha decisao desligada): joga a Zagoth Triome", joga([FO, TRI, MYS], T1_MANA_GENERATORS_IMPORTANT=False)[0], [TRI])
confere("A2 [Forest, Zagoth Triome, Llanowar Elves]: joga o Forest", joga([FO, TRI, LLA])[0], [FO])
confere("A3 [Forest, Zagoth Triome, Sol Ring]: o Forest paga o {1} do Sol Ring: joga o Forest", joga([FO, TRI, SOL])[0], [FO])
confere("A3c mesma mao, T1_MANA_GENERATORS_IMPORTANT=False: joga a Zagoth Triome", joga([FO, TRI, SOL], T1_MANA_GENERATORS_IMPORTANT=False)[0], [TRI])
confere("A4 [Forest, Zagoth Triome, Elves of Deep Shadow] ({G}, gerador): joga o Forest", joga([FO, TRI, EDS])[0], [FO])
confere("A5 [Forest, Zagoth Triome, Allosaurus Shepherd]: Shepherd (MV 1) nao e' gerador: joga a Zagoth Triome", joga([FO, TRI, SHEP])[0], [TRI])
confere("A5c mesma mao, chave DESLIGADA (controle de corte): a regra antiga ve MV 1 saindo da mao com o Forest e joga o Forest", joga([FO, TRI, SHEP], chave=False)[0], [FO])
confere("A5d mesma mao, T1_ALL_ONE_DROPS_IMPORTANT=True (sensibilidade): volta a jogar o Forest = a regra antiga", joga([FO, TRI, SHEP], T1_ALL_ONE_DROPS_IMPORTANT=True)[0], [FO])
confere("A5e mesma mao, T1_IMPORTANT_SPELLS={Allosaurus Shepherd} (so' o MECANISMO do nome dado pelo usuario): joga o Forest", joga([FO, TRI, SHEP], T1_IMPORTANT_SPELLS=frozenset({SHEP}))[0], [FO])
confere("A6 [Forest, Zagoth Triome, Arbor Elf]: Arbor Elf (`{T}: Untap target Forest`, MV 1) NAO esta' na lista de geradores (decisao do criterio `{T}: Add`, declarada): joga a Zagoth Triome", joga([FO, TRI, ARB])[0], [TRI])
confere("A6c mesma mao, T1_ALL_ONE_DROPS_IMPORTANT=True: joga o Forest", joga([FO, TRI, ARB], T1_ALL_ONE_DROPS_IMPORTANT=True)[0], [FO])
confere("A7 [Forest, Elvenking's Halls, Allosaurus Shepherd]: Halls entra virado: joga o Elvenking's Halls", joga([FO, HALLS, SHEP])[0], [HALLS])
confere("A8 [Forest, Malakir Rebirth // Malakir Mire, Allosaurus Shepherd]: o MDFC de terreno tambem entra virado neste simulador: joga o MDFC", joga([FO, MALAKIR, SHEP])[0], [MALAKIR])
confere("A9 [Forest, Gilt-Leaf Palace, Elvish Mystic]: a Palace revela um Elfo da mao (Elvish Mystic) e entra desvirada: o mesmo com e sem a chave", igual([FO, GILT, MYS]), True)
confere("A10 [Forest, Island, Allosaurus Shepherd]: nenhum entra virado: o mesmo com e sem a chave", igual([FO, IS, SHEP]), True)
confere("A11 so' terrenos que entram virados [Zagoth Triome, Hinterland Harbor, Elvish Mystic]: o mesmo com e sem a chave", igual([TRI, HARBOR, MYS]), True)

# B) T2 e T3 nao mudam
confere("B1 T2 [Forest, Zagoth Triome, Allosaurus Shepherd] com 1 Island em campo: a regra de T2 e' a de 2026-10-05, o mesmo com e sem a chave", igual([FO, TRI, SHEP], turn=2, bf=[IS]), True)
confere("B2 T3 [Forest, Zagoth Triome, Allosaurus Shepherd] com 2 terrenos em campo: o mesmo com e sem a chave", igual([FO, TRI, SHEP], turn=3, bf=[IS, SW]), True)

# C) o ensaio nao deixa efeito colateral
nome, s_on = joga([FO, TRI, SHEP])
confere("C1 a mao depois da jogada (chave ligada) so' perdeu o terreno jogado: sobram Forest e Allosaurus Shepherd", sorted(s_on.hand), sorted([FO, SHEP]))
confere("C2 a biblioteca nao muda (nenhuma compra/busca no ensaio)", len(s_on.library), 20)
confere("C3 os contadores da politica contam 1 terreno virado jogado (a politica escolheu o virado)", (s_on.tapped_land_first_plays_total, s_on.tapped_land_skipped_for_play_total), (1, 0))
nome2, s_on2 = joga([FO, TRI, MYS])
confere("C4 com o Forest escolhido por causa do Elvish Mystic, o contador de 'passou na frente' e' 1 e o de 'virado primeiro' e' 0", (s_on2.tapped_land_first_plays_total, s_on2.tapped_land_skipped_for_play_total), (0, 1))

print(f"\n{n_ok} OK, {len(falhas)} FALHA(S)")
for f in falhas:
    print("FALHOU:", f)
sys.exit(1 if falhas else 0)
