"""Testes dirigidos da politica do T1 (Regra 23 estendida a este simulador em 2026-12-14; CLAUDE.md Regras #1 e #10) no Ur-Dragon (`urdragon_goldfish_v1.py`).
Cada caso monta uma mao e uma biblioteca minimas, poe `state.turn` no turno testado e chama `play_land` de verdade (nao a funcao de politica isolada). Cada caso roda COM a chave e SEM a chave
(controle de corte: a chave desligada tem de dar a jogada antiga). Saida: uma linha por teste, `OK`/`FALHA`; codigo de saida != 0 se algum falha.
Neste simulador a fetch e' real (`crack_fetch`: busca na biblioteca o terreno que resolve a cor mais escassa, inclusive triome), a lista de `tapped_first_pick` ja' a traz (ordenada na frente) e o
ensaio a seco mede o terreno que ela de fato busca. As 1-drops de interacao (Swords to Plowshares, An Offer You Can't Refuse, Swan Song) nao sao conjuradas no T1 pelo simulador.
Uso: python3 -I testes_dirigidos.py   (de qualquer pasta)"""
import importlib.util, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
os.chdir(DECK)


def carrega(arq, nome):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(DECK, arq))
    m = importlib.util.module_from_spec(spec); sys.modules[nome] = m; spec.loader.exec_module(m)
    return m


M = carrega("urdragon_goldfish_v1.py", "ud_t1")
falhas = []; n_ok = 0
CHAVES = ("T1_TAPPED_LAND_FIRST", "T1_MANA_GENERATORS_IMPORTANT", "T1_ALL_ONE_DROPS_IMPORTANT", "T1_IMPORTANT_SPELLS")


def joga(hand, lib=None, chave=True, turn=1, **flags):
    saved = {k: getattr(M, k) for k in CHAVES}
    M.T1_TAPPED_LAND_FIRST = chave
    for k, v in flags.items():
        setattr(M, k, v)
    try:
        s = M.GameState(hand=list(hand), library=list(lib if lib is not None else ["Forest"] * 20), mulligans=0)
        s.turn = turn
        M.play_land(s)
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
SW, BIRDS, SIG = "Swords to Plowshares", "Birds of Paradise", "Arcane Signet"
assert all(n in M.CARD_DB for n in ("Forest", "Jetmir's Garden", "Ancient Tomb", "Temple Garden", "Ketria Triome", "Sundown Pass", "Wooded Foothills", SW, BIRDS, SIG, "Sol Ring"))
assert M.T1_MANA_GENERATORS == frozenset({"Birds of Paradise", "Sol Ring"}), M.T1_MANA_GENERATORS
assert M.T1_TAPPED_LAND_FIRST is True, "a chave tem de vir ligada por padrao"
assert "Esper Sentinel" not in set(M.BASE_LIBRARY) and "Authority of the Consuls" not in set(M.BASE_LIBRARY), "os dois nomes do usuario nao estao na lista deste deck"
JG = ["Jetmir's Garden"] * 20

# A) terreno que entra virado x desvirado
confere("A1 [Ancient Tomb, Jetmir's Garden, Arcane Signet]: o Signet (MV 2, rocha de mana) NAO esta' na lista de geradores (MV <= 1), a chave nova joga o Jetmir's Garden (entra virado)", joga(["Ancient Tomb", "Jetmir's Garden", SIG])[0], ["Jetmir's Garden"])
confere("A1c mesma mao, chave DESLIGADA (controle de corte): a regra antiga joga o Ancient Tomb (2 mana no T1, libera o Signet)", joga(["Ancient Tomb", "Jetmir's Garden", SIG], chave=False)[0], ["Ancient Tomb"])
confere("A1d mesma mao, T1_ALL_ONE_DROPS_IMPORTANT=True (sensibilidade; qualquer magia que o terreno libere conta, de MV 2 tambem): volta a jogar o Ancient Tomb = a regra antiga", joga(["Ancient Tomb", "Jetmir's Garden", SIG], T1_ALL_ONE_DROPS_IMPORTANT=True)[0], ["Ancient Tomb"])
confere("A1e mesma mao, T1_IMPORTANT_SPELLS={Arcane Signet} (so' o MECANISMO do nome dado pelo usuario: Esper Sentinel/Authority nao estao na lista): joga o Ancient Tomb", joga(["Ancient Tomb", "Jetmir's Garden", SIG], T1_IMPORTANT_SPELLS=frozenset({SIG}))[0], ["Ancient Tomb"])
confere("A2 [Forest, Jetmir's Garden, Birds of Paradise]: Birds e' gerador de mana (importante), joga o Forest", joga(["Forest", "Jetmir's Garden", BIRDS])[0], ["Forest"])
confere("A2c mesma mao, T1_MANA_GENERATORS_IMPORTANT=False (minha decisao desligada): joga o Jetmir's Garden", joga(["Forest", "Jetmir's Garden", BIRDS], T1_MANA_GENERATORS_IMPORTANT=False)[0], ["Jetmir's Garden"])
confere("A3 [Forest, Jetmir's Garden, Sol Ring]: Sol Ring e' gerador de mana, joga o Forest", joga(["Forest", "Jetmir's Garden", "Sol Ring"])[0], ["Forest"])
confere("A3c mesma mao, T1_MANA_GENERATORS_IMPORTANT=False: joga o Jetmir's Garden", joga(["Forest", "Jetmir's Garden", "Sol Ring"], T1_MANA_GENERATORS_IMPORTANT=False)[0], ["Jetmir's Garden"])
confere("A4 [Forest, Jetmir's Garden, Swords to Plowshares]: a interacao de MV 1 nao e' conjurada no T1 pelo simulador, nada e' liberado: joga o Jetmir's Garden com e sem a chave", joga(["Forest", "Jetmir's Garden", SW])[0] == joga(["Forest", "Jetmir's Garden", SW], chave=False)[0] == ["Jetmir's Garden"], True)
confere("A5 [Plains, Ketria Triome] sem magia nenhuma: joga a Triome", joga(["Plains", "Ketria Triome"])[0], ["Ketria Triome"])
confere("A6 [Temple Garden, Jetmir's Garden, Birds of Paradise]: a shock paga os 2 de vida (convencao do simulador: mana 1) e libera o Birds: joga o Temple Garden", joga(["Temple Garden", "Jetmir's Garden", BIRDS])[0], ["Temple Garden"])
confere("A7 [Sundown Pass, Plains, Swords to Plowshares]: slow land entra virada no T1 (menos de 2 outros terrenos): joga a Sundown Pass com e sem a chave", joga(["Sundown Pass", "Plains", SW])[0] == joga(["Sundown Pass", "Plains", SW], chave=False)[0] == ["Sundown Pass"], True)
confere("A8 so' terrenos desvirados [Forest, Plains]: o mesmo com e sem a chave", joga(["Forest", "Plains"])[0] == joga(["Forest", "Plains"], chave=False)[0], True)

# B) fetch: a lista de `tapped_first_pick` ja' traz a fetch; o ensaio mede o terreno que ela busca
confere("B1 [Wooded Foothills, Jetmir's Garden, Birds of Paradise] (biblioteca de Forest): a fetch busca Forest (mana 1) e libera o Birds: joga a fetch (entrega o Forest)", joga(["Wooded Foothills", "Jetmir's Garden", BIRDS])[0], ["Forest"])
confere("B1c mesma mao, T1_MANA_GENERATORS_IMPORTANT=False: o Birds nao e' importante e a fetch (mana 1) nao e' virada: joga o Jetmir's Garden", joga(["Wooded Foothills", "Jetmir's Garden", BIRDS], T1_MANA_GENERATORS_IMPORTANT=False)[0], ["Jetmir's Garden"])
confere("B2 [Wooded Foothills, Forest, Birds of Paradise] com biblioteca SO' de Jetmir's Garden: a fetch so' acha um terreno virado (mana medido 0) e o Forest da' mana: o Birds e' importante, joga o Forest", joga(["Wooded Foothills", "Forest", BIRDS], lib=JG)[0], ["Forest"])
confere("B2c mesma mao e biblioteca, chave DESLIGADA (controle de corte): a regra antiga nao enxerga que a fetch busca terreno virado e joga a fetch (entrega o Jetmir's Garden, Birds fica na mao)", joga(["Wooded Foothills", "Forest", BIRDS], lib=JG, chave=False)[0], ["Jetmir's Garden"])
confere("B3 [Wooded Foothills, Forest, Swords to Plowshares] com biblioteca so' de Jetmir's Garden: a fetch e' o terreno virado (mana 0) e a magia nao e' importante: joga a fetch (entrega o Jetmir's Garden)", joga(["Wooded Foothills", "Forest", SW], lib=JG)[0], ["Jetmir's Garden"])
confere("B4 [Wooded Foothills, Forest, Swords to Plowshares] (biblioteca de Mountain): fetch e Forest dao mana, nenhum e' virado: o mesmo com e sem a chave (ordem do deck: a fetch na frente)", joga(["Wooded Foothills", "Forest", SW], lib=["Mountain"] * 20)[0] == joga(["Wooded Foothills", "Forest", SW], lib=["Mountain"] * 20, chave=False)[0] == ["Mountain"], True)

# C) T2 nao muda
for hand in (["Ancient Tomb", "Jetmir's Garden", SIG], ["Forest", "Jetmir's Garden", BIRDS], ["Wooded Foothills", "Forest", BIRDS]):
    confere(f"C T2 {hand}: o T2 e' o mesmo com e sem a chave", joga(hand, lib=JG, turn=2)[0] == joga(hand, lib=JG, chave=False, turn=2)[0], True)

# D) diagnostico
M.T1_POLICY_DIAG = True; M.T1_POLICY_CHANGES_ANYWHERE = 0
confere("D1 DIAG ligado: a jogada e' a mesma (Jetmir's Garden)", joga(["Ancient Tomb", "Jetmir's Garden", SIG])[0], ["Jetmir's Garden"])
confere("D2 DIAG: a escolha diferiu da antiga (A1) e foi contada", M.T1_POLICY_CHANGES_ANYWHERE, 1)
M.T1_POLICY_CHANGES_ANYWHERE = 0
joga(["Forest", "Jetmir's Garden", BIRDS])
confere("D3 DIAG: A2 (igual a antiga) nao e' contada", M.T1_POLICY_CHANGES_ANYWHERE, 0)
M.T1_POLICY_CHANGES_ANYWHERE = 0
joga(["Wooded Foothills", "Forest", BIRDS], lib=JG)
confere("D4 DIAG: B2 (fetch buscando terreno virado, a antiga jogava a fetch) difere e e' contada", M.T1_POLICY_CHANGES_ANYWHERE, 1)
M.T1_POLICY_DIAG = False

# E) o mana medido pelo ensaio: `total_mana(sim)` depois do `play_land` forcado; no T1 e' 0 antes do terreno
s = M.GameState(hand=["Forest", "Jetmir's Garden", "Ancient Tomb", "Temple Garden", "Sundown Pass", "Wooded Foothills"], library=["Forest"] * 20, mulligans=0); s.turn = 1
confere("E1 T1, antes de jogar o terreno: total_mana == 0", M.total_mana(s), 0)
medidos = {n: M._tl_dry_run(s, n)[1] for n in ("Forest", "Jetmir's Garden", "Ancient Tomb", "Temple Garden", "Sundown Pass", "Wooded Foothills")}
confere("E2 o ensaio mede: Forest 1, Jetmir's 0, Ancient Tomb 2, Temple Garden 1 (paga), Sundown Pass 0, fetch com biblioteca de Forest 1", medidos, {"Forest": 1, "Jetmir's Garden": 0, "Ancient Tomb": 2, "Temple Garden": 1, "Sundown Pass": 0, "Wooded Foothills": 1})
s.library = list(JG)
confere("E3 a fetch com biblioteca so' de Jetmir's Garden mede 0", M._tl_dry_run(s, "Wooded Foothills")[1], 0)
confere("E4 o ensaio nao muta o estado real (mao, campo, biblioteca)", (list(s.hand), list(s.battlefield), len(s.library), s.lands_played_this_turn), (["Forest", "Jetmir's Garden", "Ancient Tomb", "Temple Garden", "Sundown Pass", "Wooded Foothills"], [], 20, 0))

print(f"\n{n_ok} testes OK, {len(falhas)} falhas")
for f in falhas:
    print("  FALHA:", f)
sys.exit(1 if falhas else 0)
