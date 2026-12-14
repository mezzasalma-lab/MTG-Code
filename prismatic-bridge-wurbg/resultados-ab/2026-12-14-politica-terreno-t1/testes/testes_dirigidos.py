"""Testes dirigidos da politica do T1 (Regra 23 estendida a este simulador em 2026-12-14; CLAUDE.md Regras #1 e #10) no Prismatic Bridge (`prismatic_bridge_goldfish_v1.py`).
Cada caso monta uma mao e uma biblioteca minimas, poe `state.turn` no turno testado e chama `play_land` de verdade (nao a funcao de politica isolada). Cada caso roda COM a chave e SEM a chave
(controle de corte: a chave desligada tem de dar a jogada antiga). Saida: uma linha por teste, `OK`/`FALHA`; codigo de saida != 0 se algum falha.
Neste simulador o terreno "que nao da' mana neste turno" e' medido por ensaio a seco: The World Tree (entra virado), Fabled Passage (sem mana propria: busca um basico virado) e shockland que a
politica `_shock_pays_life` nao paga (entra virada). A regra antiga do T1 so' conhecia The World Tree como virado (`_tl_is_tapped`).
Uso: python3 -I testes_dirigidos.py   (de qualquer pasta)"""
import importlib.util, os, random, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
os.chdir(DECK)


def carrega(arq, nome):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(DECK, arq))
    m = importlib.util.module_from_spec(spec); sys.modules[nome] = m; spec.loader.exec_module(m)
    return m


M = carrega("prismatic_bridge_goldfish_v1.py", "pb_t1")
FILLER = "Snow-Covered Island"
falhas = []; n_ok = 0


def estado(hand, turn=1):
    s = M.GameState(rng=random.Random(0), library=[FILLER] * 30, hand=list(hand))
    s.turn = turn
    return s


def joga(hand, chave=True, turn=1, **flags):
    saved = {k: getattr(M, k) for k in ("T1_TAPPED_LAND_FIRST", "T1_MANA_GENERATORS_IMPORTANT", "T1_ALL_ONE_DROPS_IMPORTANT", "COMMANDER_ENABLING_LAND")}
    M.T1_TAPPED_LAND_FIRST = chave
    for k, v in flags.items():
        setattr(M, k, v)
    try:
        s = estado(hand, turn)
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


# 0) precondicoes (cartas, tags e o que a regra antiga sabia)
for n in ("The World Tree", "Fabled Passage", "Steam Vents", "Snow-Covered Forest", "Snow-Covered Plains", "Snow-Covered Island", "Delighted Halfling", "Sol Ring", "Path to Exile", "Swan Song", "Plaza of Heroes", "Command Tower"):
    assert n in M.CARD_DB, n
assert M.T1_TAPPED_LAND_FIRST is True, "a chave tem de vir ligada por padrao"
assert {"Delighted Halfling", "Sol Ring"} == set(M.T1_MANA_GENERATORS), M.T1_MANA_GENERATORS
assert M._tl_is_tapped(None, "The World Tree") and not M._tl_is_tapped(None, "Fabled Passage") and "Steam Vents" in M.SHOCKLANDS
assert "Esper Sentinel" not in M.CARD_DB and "Authority of the Consuls" not in M.CARD_DB   # os dois nomes do usuario nao estao na lista deste deck

# A) The World Tree (entra virado) x terreno desvirado
confere("A1 [Snow-Covered Plains, The World Tree, Path to Exile] chave LIGADA: 1-drop NAO importante, joga The World Tree", joga(["Snow-Covered Plains", "The World Tree", "Path to Exile"])[0], ["The World Tree"])
confere("A1c mesma mao, chave DESLIGADA (controle de corte): a regra antiga joga o Snow-Covered Plains (libera MV 1)", joga(["Snow-Covered Plains", "The World Tree", "Path to Exile"], chave=False)[0], ["Snow-Covered Plains"])
confere("A1d mesma mao, T1_ALL_ONE_DROPS_IMPORTANT=True (sensibilidade): volta a jogar o Plains = a regra antiga", joga(["Snow-Covered Plains", "The World Tree", "Path to Exile"], T1_ALL_ONE_DROPS_IMPORTANT=True)[0], ["Snow-Covered Plains"])
confere("A2 [Snow-Covered Forest, The World Tree, Delighted Halfling]: gerador de mana e' importante, joga o Forest", joga(["Snow-Covered Forest", "The World Tree", "Delighted Halfling"])[0], ["Snow-Covered Forest"])
confere("A2c mesma mao, T1_MANA_GENERATORS_IMPORTANT=False (minha decisao desligada): joga The World Tree", joga(["Snow-Covered Forest", "The World Tree", "Delighted Halfling"], T1_MANA_GENERATORS_IMPORTANT=False)[0], ["The World Tree"])
confere("A3 [Snow-Covered Forest, The World Tree, Sol Ring]: o Sol Ring (gerador) e' importante, joga o Forest", joga(["Snow-Covered Forest", "The World Tree", "Sol Ring"])[0], ["Snow-Covered Forest"])
confere("A4 [The World Tree, Snow-Covered Forest] sem magia nenhuma: joga The World Tree", joga(["The World Tree", "Snow-Covered Forest"])[0], ["The World Tree"])
confere("A5 so' terrenos desvirados [Snow-Covered Island, Snow-Covered Plains]: o mesmo com e sem a chave", joga(["Snow-Covered Island", "Snow-Covered Plains"])[0] == joga(["Snow-Covered Island", "Snow-Covered Plains"], chave=False)[0], True)

# B) Fabled Passage: sem mana propria (busca um basico VIRADO com menos de 4 terrenos) -> conta como o terreno virado
confere("B1 [Fabled Passage, Snow-Covered Forest, Path to Exile]: joga a Fabled Passage (a regra antiga so' conhecia The World Tree como virado)", joga(["Fabled Passage", "Snow-Covered Forest", "Path to Exile"])[0], ["Fabled Passage"])
confere("B1c mesma mao, chave DESLIGADA (controle de corte): joga o Forest", joga(["Fabled Passage", "Snow-Covered Forest", "Path to Exile"], chave=False)[0], ["Snow-Covered Forest"])
confere("B2 [Fabled Passage, Snow-Covered Forest, Delighted Halfling]: gerador importante, joga o Forest", joga(["Fabled Passage", "Snow-Covered Forest", "Delighted Halfling"])[0], ["Snow-Covered Forest"])
confere("B3 [Fabled Passage, Snow-Covered Forest] sem magia: joga a Fabled Passage", joga(["Fabled Passage", "Snow-Covered Forest"])[0], ["Fabled Passage"])
confere("B3c mesma mao, chave DESLIGADA: joga o Forest", joga(["Fabled Passage", "Snow-Covered Forest"], chave=False)[0], ["Snow-Covered Forest"])

# C) shockland: a politica `_shock_pays_life` so' paga os 2 de vida quando o mana muda o que se conjura; sem pagar, entra virada (mana 0)
confere("C1 [Steam Vents, Snow-Covered Forest, Delighted Halfling]: a Steam Vents nao paga (nao faz G) e entra virada; o Forest libera o Halfling importante, joga o Forest", joga(["Steam Vents", "Snow-Covered Forest", "Delighted Halfling"])[0], ["Snow-Covered Forest"])
confere("C1c mesma mao, chave DESLIGADA (controle de corte): a regra antiga joga a Steam Vents virada e perde o Halfling do T1", joga(["Steam Vents", "Snow-Covered Forest", "Delighted Halfling"], chave=False)[0], ["Steam Vents"])
confere("C2 [Steam Vents, Snow-Covered Island, Swan Song]: a Steam Vents paga 2 de vida (libera o Swan Song, MV 1) e da' mana; os dois da' mana: o mesmo com e sem a chave", joga(["Steam Vents", "Snow-Covered Island", "Swan Song"])[0] == joga(["Steam Vents", "Snow-Covered Island", "Swan Song"], chave=False)[0], True)
confere("C2b ... e o mana medido da Steam Vents jogada nessa mao e' 1 (pagou)", M.total_mana(joga(["Steam Vents", "Snow-Covered Island", "Swan Song"])[1]), 1)

# D) T2 nao muda
for hand in (["Snow-Covered Plains", "The World Tree", "Path to Exile"], ["Fabled Passage", "Snow-Covered Forest", "Path to Exile"], ["Steam Vents", "Snow-Covered Forest", "Delighted Halfling"]):
    confere(f"D T2 {hand}: o T2 e' o mesmo com e sem a chave", joga(hand, turn=2)[0] == joga(hand, chave=False, turn=2)[0], True)

# E) o override do comandante (COMMANDER_ENABLING_LAND) nao se aplica no T1: a Bridge (MV 5, 5 cores) nunca fica conjuravel com 1 terreno
M.COMMANDER_LAND_OVERRIDES_ANYWHERE = 0
b_on = joga(["Plaza of Heroes", "Snow-Covered Forest", "The World Tree"])[0]
b_off = joga(["Plaza of Heroes", "Snow-Covered Forest", "The World Tree"], COMMANDER_ENABLING_LAND=False)[0]
confere("E1 T1 [Plaza of Heroes, Snow-Covered Forest, The World Tree]: o override do comandante nao troca nada (mesma jogada com a chave dele ligada e desligada)", b_on == b_off, True)
confere("E2 ... e o contador global de trocas do override fica em 0", M.COMMANDER_LAND_OVERRIDES_ANYWHERE, 0)

# F) diagnostico
M.T1_POLICY_DIAG = True; M.T1_POLICY_CHANGES_ANYWHERE = 0
f1 = joga(["Snow-Covered Plains", "The World Tree", "Path to Exile"])[0]
confere("F1 DIAG ligado: a jogada e' a mesma (The World Tree)", f1, ["The World Tree"])
confere("F2 DIAG: a escolha diferiu da antiga (A1) e foi contada", M.T1_POLICY_CHANGES_ANYWHERE, 1)
M.T1_POLICY_CHANGES_ANYWHERE = 0
joga(["Snow-Covered Forest", "The World Tree", "Delighted Halfling"])
confere("F3 DIAG: A2 (igual a antiga) nao e' contada", M.T1_POLICY_CHANGES_ANYWHERE, 0)
M.T1_POLICY_DIAG = False

# G) o mana medido: antes do terreno e' 0 no T1; depois do terreno desvirado e' 1, do virado, da' Passage e da' shock sem pagar e' 0
s = estado(["Snow-Covered Forest", "The World Tree", "Fabled Passage"])
confere("G1 T1, antes de jogar o terreno: total_mana == 0", M.total_mana(s), 0)
confere("G2 o ensaio mede o terreno: Forest -> 1, The World Tree -> 0, Fabled Passage -> 0", (M._tl_dry_run(s, "Snow-Covered Forest")[1], M._tl_dry_run(s, "The World Tree")[1], M._tl_dry_run(s, "Fabled Passage")[1]), (1, 0, 0))
s2 = estado(["Steam Vents", "Snow-Covered Forest", "Delighted Halfling"])
confere("G3 [Steam Vents, Forest, Delighted Halfling]: o ensaio mede Steam Vents -> 0 (nao paga) e Forest -> 1", (M._tl_dry_run(s2, "Steam Vents")[1], M._tl_dry_run(s2, "Snow-Covered Forest")[1]), (0, 1))

print(f"\n{n_ok} testes OK, {len(falhas)} falhas")
for f in falhas:
    print("  FALHA:", f)
sys.exit(1 if falhas else 0)
