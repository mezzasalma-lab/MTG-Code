"""Testes dirigidos da politica do T1 (Regra 23 estendida a este simulador em 2026-12-14; CLAUDE.md Regras #1 e #10) no Edgar Markov (`edgar_markov_goldfish_v1.py`).
Cada caso monta uma mao e uma biblioteca minimas, poe `state.turn` no turno testado e chama `play_land` de verdade (nao a funcao de politica isolada). Cada caso roda COM a chave e SEM a chave
(controle de corte: a chave desligada tem de dar a jogada antiga). Saida: uma linha por teste, `OK`/`FALHA`; codigo de saida != 0 se algum falha.
Neste simulador a fetch e' real (`crack_fetch`: busca na biblioteca um Mountain/Plains/Swamp-type, inclusive a Savai Triome) e e' quebrada DENTRO de `play_land`, entao o ensaio a seco mede o terreno que
ela de fato busca. Terrenos que entram virados no T1: Savai Triome, Haunted Ridge (menos de 2 outros terrenos), Minas Tirith (sem lendaria em campo); Blackcleave Cliffs entra desvirada no T1.
Esper Sentinel e Authority of the Consuls NAO estao na lista; o gerador de mana de MV <= 1 da lista e' so' o Sol Ring; Skullclamp e' uma magia de MV 1 que o simulador conjura no T1 mas NAO e' gerador.
Uso: python3 -I testes_dirigidos.py   (de qualquer pasta)"""
import importlib.util, os, random, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
os.chdir(DECK)


def carrega(arq, nome):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(DECK, arq))
    m = importlib.util.module_from_spec(spec); sys.modules[nome] = m; spec.loader.exec_module(m)
    return m


M = carrega("edgar_markov_goldfish_v1.py", "ed_t1")
falhas = []; n_ok = 0
CHAVES = ("T1_TAPPED_LAND_FIRST", "T1_MANA_GENERATORS_IMPORTANT", "T1_ALL_ONE_DROPS_IMPORTANT", "T1_IMPORTANT_SPELLS")


def joga(hand, lib=None, chave=True, turn=1, bf=None, **flags):
    saved = {k: getattr(M, k) for k in CHAVES}
    M.T1_TAPPED_LAND_FIRST = chave
    for k, v in flags.items():
        setattr(M, k, v)
    try:
        s = M.GameState(rng=random.Random(1), library=list(lib if lib is not None else ["Swamp"] * 20))
        s.hand = list(hand)
        s.battlefield = list(bf or [])
        s.turn = turn
        M.play_land(s, [])
        return list(s.battlefield), s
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


# 0) precondicoes
SR, CLAMP, SW = "Sol Ring", "Skullclamp", "Swords to Plowshares"
deck = M.parse_decklist(M.DECKLIST_TEXT)
assert all(n in M.CARD_DB for n in ("Swamp", "Plains", "Savai Triome", "Haunted Ridge", "Blackcleave Cliffs", "Minas Tirith", "Arid Mesa", "Marsh Flats", "Bloodstained Mire", SR, CLAMP, SW))
assert all(n in deck for n in ("Savai Triome", "Haunted Ridge", "Minas Tirith", "Arid Mesa", SR, CLAMP)), "as cartas dos testes estao na lista"
assert M.T1_MANA_GENERATORS == frozenset({"Sol Ring"}), M.T1_MANA_GENERATORS
assert M.T1_TAPPED_LAND_FIRST is True, "a chave tem de vir ligada por padrao"
assert "Esper Sentinel" not in set(deck) and "Authority of the Consuls" not in set(deck), "os dois nomes do usuario nao estao na lista deste deck"
TRI = ["Savai Triome"] * 20
PL = ["Plains"] * 20

# A) terreno que entra virado x desvirado
confere("A1 [Swamp, Savai Triome, Sol Ring]: Sol Ring e' gerador de mana (importante) e o Swamp o libera: joga o Swamp", joga(["Swamp", "Savai Triome", SR])[0], ["Swamp"])
confere("A1c mesma mao, T1_MANA_GENERATORS_IMPORTANT=False (minha decisao desligada): o Sol Ring nao e' importante, joga a Savai Triome", joga(["Swamp", "Savai Triome", SR], T1_MANA_GENERATORS_IMPORTANT=False)[0], ["Savai Triome"])
confere("A2 [Swamp, Savai Triome, Skullclamp]: Skullclamp (MV 1) NAO e' gerador: a chave nova joga a Triome (entra virada)", joga(["Swamp", "Savai Triome", CLAMP])[0], ["Savai Triome"])
confere("A2c mesma mao, chave DESLIGADA (controle de corte): a regra antiga compara MV (virado 0 x desvirado 1) e joga o Swamp", joga(["Swamp", "Savai Triome", CLAMP], chave=False)[0], ["Swamp"])
confere("A2d mesma mao, T1_ALL_ONE_DROPS_IMPORTANT=True (sensibilidade; qualquer magia que o terreno libere conta): volta a jogar o Swamp = a regra antiga", joga(["Swamp", "Savai Triome", CLAMP], T1_ALL_ONE_DROPS_IMPORTANT=True)[0], ["Swamp"])
confere("A2e mesma mao, T1_IMPORTANT_SPELLS={Skullclamp} (so' o MECANISMO do nome dado pelo usuario: Esper Sentinel/Authority nao estao na lista): joga o Swamp", joga(["Swamp", "Savai Triome", CLAMP], T1_IMPORTANT_SPELLS=frozenset({CLAMP}))[0], ["Swamp"])
confere("A3 [Plains, Haunted Ridge, Skullclamp]: Haunted Ridge entra virada com menos de 2 outros terrenos: joga a Ridge", joga(["Plains", "Haunted Ridge", CLAMP])[0], ["Haunted Ridge"])
confere("A3c mesma mao, chave DESLIGADA: joga o Plains", joga(["Plains", "Haunted Ridge", CLAMP], chave=False)[0], ["Plains"])
confere("A4 [Plains, Minas Tirith, Skullclamp]: Minas Tirith entra virada sem lendaria em campo: joga a Minas Tirith", joga(["Plains", "Minas Tirith", CLAMP])[0], ["Minas Tirith"])
confere("A4c mesma mao, chave DESLIGADA: joga o Plains", joga(["Plains", "Minas Tirith", CLAMP], chave=False)[0], ["Plains"])
confere("A5 [Blackcleave Cliffs, Plains, Skullclamp]: Blackcleave Cliffs entra DESVIRADA no T1 (so' vira com mais de 2 outros terrenos), nenhum e' virado: o mesmo com e sem a chave", joga(["Blackcleave Cliffs", "Plains", CLAMP])[0] == joga(["Blackcleave Cliffs", "Plains", CLAMP], chave=False)[0], True)
confere("A6 [Savai Triome, Haunted Ridge, Skullclamp]: os dois entram virados (nenhum desvirado): o mesmo com e sem a chave", joga(["Savai Triome", "Haunted Ridge", CLAMP])[0] == joga(["Savai Triome", "Haunted Ridge", CLAMP], chave=False)[0], True)
confere("A7 [Swamp, Savai Triome] sem magia nenhuma: joga a Triome", joga(["Swamp", "Savai Triome"])[0], ["Savai Triome"])
confere("A8 so' terrenos desvirados [Swamp, Plains]: o mesmo com e sem a chave", joga(["Swamp", "Plains"])[0] == joga(["Swamp", "Plains"], chave=False)[0], True)
confere("A9 [Swamp, Savai Triome, Swords to Plowshares]: a interacao de MV 1 nao e' importante: joga a Triome", joga(["Swamp", "Savai Triome", SW])[0], ["Savai Triome"])

# B) fetch: quebrada dentro de play_land; o ensaio mede o terreno que ela busca
confere("B1 [Arid Mesa, Savai Triome, Sol Ring] (biblioteca de Plains): a fetch busca Plains (mana 1) e libera o Sol Ring: joga a fetch (entrega o Plains)", joga(["Arid Mesa", "Savai Triome", SR], lib=PL)[0], ["Plains"])
confere("B1c mesma mao, T1_MANA_GENERATORS_IMPORTANT=False: o Sol Ring nao e' importante e a fetch (mana 1) nao e' virada: joga a Triome", joga(["Arid Mesa", "Savai Triome", SR], lib=PL, T1_MANA_GENERATORS_IMPORTANT=False)[0], ["Savai Triome"])
confere("B2 [Arid Mesa, Swamp, Sol Ring] com biblioteca SO' de Savai Triome: a fetch so' acha a Triome (mana medido 0) e o Swamp libera o Sol Ring: joga o Swamp", joga(["Arid Mesa", "Swamp", SR], lib=TRI)[0], ["Swamp"])
confere("B2c mesma mao e biblioteca, chave DESLIGADA (controle de corte): a regra antiga nao enxerga que a fetch busca terreno virado e joga a fetch (entrega a Triome, Sol Ring fica na mao)", joga(["Arid Mesa", "Swamp", SR], lib=TRI, chave=False)[0], ["Savai Triome"])
confere("B3 [Arid Mesa, Swamp, Skullclamp] com biblioteca so' de Savai Triome: a fetch e' o terreno virado (mana 0) e Skullclamp nao e' importante: joga a fetch (entrega a Triome)", joga(["Arid Mesa", "Swamp", CLAMP], lib=TRI)[0], ["Savai Triome"])
confere("B4 [Arid Mesa, Swamp, Skullclamp] (biblioteca de Plains): fetch e Swamp dao mana, nenhum e' virado: o mesmo com e sem a chave", joga(["Arid Mesa", "Swamp", CLAMP], lib=PL)[0] == joga(["Arid Mesa", "Swamp", CLAMP], lib=PL, chave=False)[0], True)
confere("B5 [Marsh Flats, Plains, Sol Ring] com biblioteca so' de Savai Triome: Marsh Flats busca Plains/Swamp types (a Triome serve): a fetch e' o virado e o Plains libera o Sol Ring: joga o Plains", joga(["Marsh Flats", "Plains", SR], lib=TRI)[0], ["Plains"])

# C) T2 e fora do T1 nao mudam
confere("C1 T2 [Swamp, Savai Triome, Skullclamp] com 1 Plains em campo: a regra de T2 e' a de 2026-10-05 (MV do ensaio), o mesmo com e sem a chave", joga(["Swamp", "Savai Triome", CLAMP], turn=2, bf=["Plains"])[0] == joga(["Swamp", "Savai Triome", CLAMP], turn=2, bf=["Plains"], chave=False)[0], True)
confere("C2 T3 [Swamp, Savai Triome, Skullclamp] com 2 terrenos em campo: o mesmo com e sem a chave", joga(["Swamp", "Savai Triome", CLAMP], turn=3, bf=["Plains", "Plains"])[0] == joga(["Swamp", "Savai Triome", CLAMP], turn=3, bf=["Plains", "Plains"], chave=False)[0], True)

# D) o ensaio nao deixa efeito colateral: o estado depois da jogada so' difere pelo terreno escolhido e pelos contadores da politica
s_on = joga(["Swamp", "Savai Triome", CLAMP])[1]
s_off = joga(["Swamp", "Savai Triome", CLAMP], chave=False)[1]
confere("D1 a mao depois da jogada (chave ligada) so' perdeu o terreno jogado: sobram Swamp e Skullclamp", sorted(s_on.hand), sorted(["Swamp", CLAMP]))
confere("D2 a biblioteca nao muda (nenhuma compra/busca no ensaio)", len(s_on.library) == len(s_off.library) == 20, True)

print(f"\n{n_ok} OK, {len(falhas)} FALHA(S)")
for f in falhas:
    print("FALHOU:", f)
sys.exit(1 if falhas else 0)
