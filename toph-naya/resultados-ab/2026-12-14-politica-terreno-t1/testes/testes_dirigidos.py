"""Testes dirigidos da politica do T1 (Regra 23 estendida a este simulador em 2026-12-14; CLAUDE.md Regras #1 e #10) no Toph (`toph_goldfish_v1.py`).
Cada caso monta uma mao e uma biblioteca minimas, poe `state.turn` no turno testado e chama `play_land` de verdade (nao a funcao de politica isolada). Cada caso roda COM a chave e SEM a chave
(controle de corte: a chave desligada tem de dar a jogada antiga). Saida: uma linha por teste, `OK`/`FALHA`; codigo de saida != 0 se algum falha.
No Toph `play_land` roda DENTRO de `main_phase(first=True)` (nao ha chamada de `play_land` no ensaio a seco): o mana que o terreno da' neste turno e' gravado por `play_land` em `state._tl_probe` quando
`_TL_FORCED` esta' ligado (so' copias de ensaio). A fetch tem prioridade fixa em `pick_land_to_play` (2 landfalls); com a chave `T1_FETCH_IN_POLICY` (padrao ligada) ela passa a disputar pela politica do T1 quando ha' outro terreno na mao
(10,89% das aberturas de 7 cartas tem fetch + terreno virado + terreno desvirado: medido, `orquestracao/notas_deck.md`). O que conta e' o mana MEDIDO no ensaio: fetch que busca basico desvirado = terreno que da' mana.
Uso: python3 -I testes_dirigidos.py   (de qualquer pasta)"""
import importlib.util, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
os.chdir(DECK)


def carrega(arq, nome):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(DECK, arq))
    m = importlib.util.module_from_spec(spec); sys.modules[nome] = m; spec.loader.exec_module(m)
    return m


M = carrega("toph_goldfish_v1.py", "th_t1")
falhas = []; n_ok = 0


def estado(hand, turn=1):
    s = M.GameState(hand=list(hand), library=["Forest"] * 30, mulligans=0)
    s.turn = turn
    return s


def joga(hand, chave=True, turn=1, lib=None, **flags):
    saved = {k: getattr(M, k) for k in ("T1_TAPPED_LAND_FIRST", "T1_MANA_GENERATORS_IMPORTANT", "T1_ALL_ONE_DROPS_IMPORTANT", "T1_IMPORTANT_SPELLS", "T1_FETCH_IN_POLICY")}
    M.T1_TAPPED_LAND_FIRST = chave
    for k, v in flags.items():
        setattr(M, k, v)
    try:
        s = estado(hand, turn)
        if lib is not None:
            s.library = list(lib)
        M.play_land(s, [])
        return [p.card.name for p in s.battlefield], s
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
for n in ("Jetmir's Garden", "Ba Sing Se", "Canopy Vista", "Temple Garden", "Wooded Foothills", "Gruul Turf", "Snow-Covered Forest", "Plains", "Mountain", "Skullclamp", "Sol Ring", "Esper Sentinel"):
    assert n in M.CARD_DB, n
assert M.T1_TAPPED_LAND_FIRST is True, "a chave tem de vir ligada por padrao"
assert M.T1_MANA_GENERATORS == frozenset({"Sol Ring"}) and "Esper Sentinel" in M.T1_IMPORTANT_SPELLS
assert "fetch" in M.CARD_DB["Wooded Foothills"].tags and "bounceland" in M.CARD_DB["Gruul Turf"].tags
assert M.T1_FETCH_IN_POLICY is True, "a chave da fetch tem de vir ligada por padrao"

# A) terreno que entra virado x desvirado
confere("A1 [Snow-Covered Forest, Jetmir's Garden, Skullclamp] chave LIGADA: 1-drop NAO importante, joga o Jetmir's Garden (entra virado)", joga(["Snow-Covered Forest", "Jetmir's Garden", "Skullclamp"])[0], ["Jetmir's Garden"])
confere("A1c mesma mao, chave DESLIGADA (controle de corte): a regra antiga joga o Forest (libera MV 1)", joga(["Snow-Covered Forest", "Jetmir's Garden", "Skullclamp"], chave=False)[0], ["Snow-Covered Forest"])
confere("A1d mesma mao, T1_ALL_ONE_DROPS_IMPORTANT=True (sensibilidade): volta a jogar o Forest = a regra antiga", joga(["Snow-Covered Forest", "Jetmir's Garden", "Skullclamp"], T1_ALL_ONE_DROPS_IMPORTANT=True)[0], ["Snow-Covered Forest"])
confere("A2 [Snow-Covered Forest, Jetmir's Garden, Sol Ring]: gerador de mana e' importante, joga o Forest", joga(["Snow-Covered Forest", "Jetmir's Garden", "Sol Ring"])[0], ["Snow-Covered Forest"])
confere("A2c mesma mao, T1_MANA_GENERATORS_IMPORTANT=False (minha decisao desligada): joga o Jetmir's Garden", joga(["Snow-Covered Forest", "Jetmir's Garden", "Sol Ring"], T1_MANA_GENERATORS_IMPORTANT=False)[0], ["Jetmir's Garden"])
confere("A3 [Plains, Jetmir's Garden, Esper Sentinel]: Esper Sentinel e' o nome dado pelo usuario, joga o Plains", joga(["Plains", "Jetmir's Garden", "Esper Sentinel"])[0], ["Plains"])
confere("A3c mesma mao, T1_IMPORTANT_SPELLS vazio (controle de corte): joga o Jetmir's Garden", joga(["Plains", "Jetmir's Garden", "Esper Sentinel"], T1_IMPORTANT_SPELLS=frozenset())[0], ["Jetmir's Garden"])
confere("A4 [Jetmir's Garden, Snow-Covered Forest] sem magia nenhuma: joga o Jetmir's Garden", joga(["Jetmir's Garden", "Snow-Covered Forest"])[0], ["Jetmir's Garden"])
confere("A5 so' terrenos desvirados [Snow-Covered Forest, Plains]: o mesmo com e sem a chave", joga(["Snow-Covered Forest", "Plains"])[0] == joga(["Snow-Covered Forest", "Plains"], chave=False)[0], True)
confere("A6 [Ba Sing Se, Snow-Covered Forest, Skullclamp]: Ba Sing Se entra virado sem basico em campo, e' o virado", joga(["Ba Sing Se", "Snow-Covered Forest", "Skullclamp"])[0], ["Ba Sing Se"])
confere("A6c mesma mao, chave DESLIGADA: joga o Forest", joga(["Ba Sing Se", "Snow-Covered Forest", "Skullclamp"], chave=False)[0], ["Snow-Covered Forest"])
confere("A7 [Canopy Vista, Mountain, Skullclamp]: Canopy Vista (2 basicos) entra virado no T1, e' o virado", joga(["Canopy Vista", "Mountain", "Skullclamp"])[0], ["Canopy Vista"])
confere("A8 [Temple Garden, Jetmir's Garden, Skullclamp]: a shock paga 2 de vida (convencao do Toph: mana 1), o Jetmir's e' o virado; 1-drop nao importante: joga o Jetmir's", joga(["Temple Garden", "Jetmir's Garden", "Skullclamp"])[0], ["Jetmir's Garden"])
confere("A8c mesma mao, chave DESLIGADA: joga o Temple Garden", joga(["Temple Garden", "Jetmir's Garden", "Skullclamp"], chave=False)[0], ["Temple Garden"])
confere("A9 [Temple Garden, Jetmir's Garden, Esper Sentinel]: Esper Sentinel importante, a shock (mana 1) libera, joga o Temple Garden", joga(["Temple Garden", "Jetmir's Garden", "Esper Sentinel"])[0], ["Temple Garden"])

# B) bounceland e fetch: o que nao mudou
confere("B1 [Gruul Turf, Mountain, Skullclamp] T1: o bounceland nao e' candidato (devolve a si mesmo sem outro terreno), joga o Mountain; o mesmo com e sem a chave", joga(["Gruul Turf", "Mountain", "Skullclamp"])[0] == joga(["Gruul Turf", "Mountain", "Skullclamp"], chave=False)[0] == ["Mountain"], True)
F = ["Wooded Foothills", "Jetmir's Garden", "Skullclamp"]
confere("B2 [Wooded Foothills, Jetmir's Garden, Skullclamp] (biblioteca de Forest): a fetch busca basico desvirado (mana 1), Skullclamp nao e' importante: joga o Jetmir's Garden (virado)", joga(F)[0], ["Jetmir's Garden"])
confere("B2c mesma mao, T1_FETCH_IN_POLICY=False (controle de corte): a fetch volta a ter prioridade fixa e entrega o Forest", joga(F, T1_FETCH_IN_POLICY=False)[0], ["Forest"])
confere("B2d mesma mao, chave T1_TAPPED_LAND_FIRST DESLIGADA: o mesmo que a chave da fetch desligada (a fetch)", joga(F, chave=False)[0], ["Forest"])
confere("B3 [Wooded Foothills, Jetmir's Garden, Sol Ring]: Sol Ring e' importante, a fetch (mana 1) libera: joga a fetch (entrega o Forest)", joga(["Wooded Foothills", "Jetmir's Garden", "Sol Ring"])[0], ["Forest"])
confere("B3c mesma mao, T1_MANA_GENERATORS_IMPORTANT=False: joga o Jetmir's Garden", joga(["Wooded Foothills", "Jetmir's Garden", "Sol Ring"], T1_MANA_GENERATORS_IMPORTANT=False)[0], ["Jetmir's Garden"])
PL = ["Plains"] * 30
confere("B4 [Windswept Heath, Jetmir's Garden, Esper Sentinel] (biblioteca de Plains): a fetch busca Plains (mana 1, {W}) e libera o Esper Sentinel (nome do usuario): joga a fetch (entrega o Plains)", joga(["Windswept Heath", "Jetmir's Garden", "Esper Sentinel"], lib=PL)[0], ["Plains"])
confere("B4c mesma mao, T1_IMPORTANT_SPELLS vazio (controle de corte): joga o Jetmir's Garden", joga(["Windswept Heath", "Jetmir's Garden", "Esper Sentinel"], lib=PL, T1_IMPORTANT_SPELLS=frozenset())[0], ["Jetmir's Garden"])
confere("B4d [Wooded Foothills, Jetmir's Garden, Esper Sentinel] (biblioteca de Forest): a fetch so' entrega {G}, o Esper Sentinel ({W}) nao fica castavel por ela: o que conta e' o ensaio, nao o nome; joga o Jetmir's Garden", joga(["Wooded Foothills", "Jetmir's Garden", "Esper Sentinel"])[0], ["Jetmir's Garden"])
confere("B5 [Wooded Foothills, Snow-Covered Forest, Skullclamp] (biblioteca de Forest): fetch (mana 1) e Forest (mana 1) dao mana, nenhum e' virado: a prioridade da fetch fica (entrega o Forest buscado)", joga(["Wooded Foothills", "Snow-Covered Forest", "Skullclamp"])[0], ["Forest"])
confere("B5c mesma mao, chave DESLIGADA: o mesmo", joga(["Wooded Foothills", "Snow-Covered Forest", "Skullclamp"], chave=False)[0], ["Forest"])
JG = ["Jetmir's Garden"] * 30
confere("B6 [Wooded Foothills, Snow-Covered Forest, Skullclamp] com biblioteca SO' de Jetmir's Garden: a fetch so' acha um terreno virado (mana medido 0) e e' o virado: joga a fetch (entrega o Jetmir's)", joga(["Wooded Foothills", "Snow-Covered Forest", "Skullclamp"], lib=JG)[0], ["Jetmir's Garden"])
confere("B6c mesma mao e biblioteca, T1_FETCH_IN_POLICY=False: a fetch (prioridade fixa) entrega o mesmo Jetmir's", joga(["Wooded Foothills", "Snow-Covered Forest", "Skullclamp"], lib=JG, T1_FETCH_IN_POLICY=False)[0], ["Jetmir's Garden"])
confere("B7 [Wooded Foothills, Snow-Covered Forest, Sol Ring] com biblioteca so' de Jetmir's Garden: Sol Ring importante, o Forest (mana 1) libera e a fetch (0) nao: joga o Forest", joga(["Wooded Foothills", "Snow-Covered Forest", "Sol Ring"], lib=JG)[0], ["Snow-Covered Forest"])
confere("B7c mesma mao e biblioteca, T1_FETCH_IN_POLICY=False: a fetch (prioridade fixa) entrega o Jetmir's (virado) e o Sol Ring fica na mao", joga(["Wooded Foothills", "Snow-Covered Forest", "Sol Ring"], lib=JG, T1_FETCH_IN_POLICY=False)[0], ["Jetmir's Garden"])
confere("B8 so' fetch na mao [Wooded Foothills, Skullclamp]: nao ha' outro terreno, o mesmo com e sem a chave da fetch", joga(["Wooded Foothills", "Skullclamp"])[0] == joga(["Wooded Foothills", "Skullclamp"], T1_FETCH_IN_POLICY=False)[0] == ["Forest"], True)
confere("B9 2 fetches [Wooded Foothills, Windswept Heath, Skullclamp]: nenhum terreno nao-fetch, o mesmo com e sem a chave da fetch", joga(["Wooded Foothills", "Windswept Heath", "Skullclamp"])[0] == joga(["Wooded Foothills", "Windswept Heath", "Skullclamp"], T1_FETCH_IN_POLICY=False)[0], True)

# C) T2 nao muda
for hand in (["Snow-Covered Forest", "Jetmir's Garden", "Skullclamp"], ["Plains", "Jetmir's Garden", "Esper Sentinel"], ["Wooded Foothills", "Jetmir's Garden", "Skullclamp"], ["Wooded Foothills", "Jetmir's Garden", "Sol Ring"]):
    confere(f"C T2 {hand}: o T2 e' o mesmo com e sem a chave", joga(hand, turn=2)[0] == joga(hand, chave=False, turn=2)[0], True)

# D) diagnostico
M.T1_POLICY_DIAG = True; M.T1_POLICY_CHANGES_ANYWHERE = 0
confere("D1 DIAG ligado: a jogada e' a mesma (Jetmir's Garden)", joga(["Snow-Covered Forest", "Jetmir's Garden", "Skullclamp"])[0], ["Jetmir's Garden"])
confere("D2 DIAG: a escolha diferiu da antiga (A1) e foi contada", M.T1_POLICY_CHANGES_ANYWHERE, 1)
M.T1_POLICY_CHANGES_ANYWHERE = 0
joga(["Snow-Covered Forest", "Jetmir's Garden", "Sol Ring"])
confere("D3 DIAG: A2 (igual a antiga) nao e' contada", M.T1_POLICY_CHANGES_ANYWHERE, 0)
M.T1_POLICY_CHANGES_ANYWHERE = 0
joga(F)
confere("D4 DIAG, fetch na mao (B2): a escolha (Jetmir's) difere da antiga (a fetch, prioridade fixa) e foi contada", M.T1_POLICY_CHANGES_ANYWHERE, 1)
M.T1_POLICY_CHANGES_ANYWHERE = 0
joga(["Wooded Foothills", "Jetmir's Garden", "Sol Ring"])
confere("D5 DIAG, fetch na mao (B3): a escolha (a fetch) e' a antiga e nao e' contada", M.T1_POLICY_CHANGES_ANYWHERE, 0)
M.T1_POLICY_DIAG = False

# E) o mana medido pelo ensaio (no Toph: gravado por `play_land` em `state._tl_probe`) e nunca -1 num T1 com terreno na mao
s = estado(["Snow-Covered Forest", "Jetmir's Garden", "Ba Sing Se", "Canopy Vista", "Temple Garden", "Plains"])
confere("E1 T1, antes de jogar o terreno: o estado real nao tem `_tl_probe` (so' as copias de ensaio) e available_mana == 0", (hasattr(s, "_tl_probe"), M.available_mana(s)), (False, 0))
medidos = {n: M._tl_dry_run(s, n)[1] for n in ("Snow-Covered Forest", "Jetmir's Garden", "Ba Sing Se", "Canopy Vista", "Temple Garden", "Plains")}
confere("E2 o ensaio mede: Forest 1, Jetmir's 0, Ba Sing Se 0, Canopy Vista 0, Temple Garden 1 (paga), Plains 1", medidos, {"Snow-Covered Forest": 1, "Jetmir's Garden": 0, "Ba Sing Se": 0, "Canopy Vista": 0, "Temple Garden": 1, "Plains": 1})
confere("E3 o ensaio nao deixou a marca no estado real (nenhum efeito colateral)", hasattr(s, "_tl_probe"), False)
s2 = estado(["Wooded Foothills", "Snow-Covered Forest"])
confere("E4 o ensaio mede a FETCH pelo terreno que ela busca: biblioteca de Forest = 1, so' de Jetmir's Garden = 0", (M._tl_dry_run(s2, "Wooded Foothills")[1], (setattr(s2, "library", ["Jetmir's Garden"] * 30), M._tl_dry_run(s2, "Wooded Foothills")[1])[1]), (1, 0))

print(f"\n{n_ok} testes OK, {len(falhas)} falhas")
for f in falhas:
    print("  FALHA:", f)
sys.exit(1 if falhas else 0)
