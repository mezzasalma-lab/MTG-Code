"""Testes dirigidos da politica do T1 (Regra 23 estendida a este simulador em 2026-12-14; CLAUDE.md Regras #1 e #10) no Hei Bai (`heibai_goldfish_v1.py`).
Cada caso monta uma mao e uma biblioteca minimas, poe `state.turn` no turno testado e chama `play_land` de verdade (nao a funcao de politica isolada). Cada caso roda COM a chave e SEM a chave
(controle de corte: a chave desligada tem de dar a jogada antiga). Saida: uma linha por teste, `OK`/`FALHA`; codigo de saida != 0 se algum falha.
Uso: python3 -I testes_dirigidos.py   (de qualquer pasta)"""
import importlib.util, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
os.chdir(DECK)


def carrega(arq, nome):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(DECK, arq))
    m = importlib.util.module_from_spec(spec); sys.modules[nome] = m; spec.loader.exec_module(m)
    return m


M = carrega("heibai_goldfish_v1.py", "hb_t1")
FILL = ["Forest"] * 20
falhas = []; n_ok = 0


def joga(hand, lib, chave=True, turn=1, **flags):
    saved = {k: getattr(M, k) for k in ("T1_TAPPED_LAND_FIRST", "T1_MANA_GENERATORS_IMPORTANT", "T1_ALL_ONE_DROPS_IMPORTANT")}
    M.T1_TAPPED_LAND_FIRST = chave
    for k, v in flags.items():
        setattr(M, k, v)
    try:
        s = M.GameState(hand=list(hand), library=list(lib), mulligans=0)
        s.turn = turn
        M.play_land(s)
        return [n for n in s.battlefield], s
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


# 0) precondicoes: as cartas existem, e o triome entra virado
assert "Indatha Triome" in M.CARD_DB and "Windswept Heath" in M.FETCH_TYPES and "Birds of Paradise" in M.T1_MANA_GENERATORS and "Sol Ring" in M.T1_MANA_GENERATORS
assert M.T1_TAPPED_LAND_FIRST is True, "a chave tem de vir ligada por padrao"

# A) terreno que entra virado (triome) x terreno desvirado
confere("A1 [Forest, Triome, Northern Air Temple] chave LIGADA: 1-drop NAO importante, joga o triome", joga(["Forest", "Indatha Triome", "Northern Air Temple"], FILL)[0], ["Indatha Triome"])
confere("A1c mesma mao, chave DESLIGADA (controle de corte): a regra antiga joga o Forest (libera MV 1)", joga(["Forest", "Indatha Triome", "Northern Air Temple"], FILL, chave=False)[0], ["Forest"])
confere("A1d mesma mao, T1_ALL_ONE_DROPS_IMPORTANT=True (sensibilidade): volta a jogar o Forest = a regra antiga", joga(["Forest", "Indatha Triome", "Northern Air Temple"], FILL, T1_ALL_ONE_DROPS_IMPORTANT=True)[0], ["Forest"])
confere("A2 [Triome, Forest, Birds of Paradise]: gerador de mana e' importante, joga o Forest", joga(["Indatha Triome", "Forest", "Birds of Paradise"], FILL)[0], ["Forest"])
confere("A2c mesma mao, T1_MANA_GENERATORS_IMPORTANT=False (minha decisao desligada): joga o triome", joga(["Indatha Triome", "Forest", "Birds of Paradise"], FILL, T1_MANA_GENERATORS_IMPORTANT=False)[0], ["Indatha Triome"])
confere("A3 [Triome, Forest, Sol Ring]: Sol Ring e' gerador, joga o Forest", joga(["Indatha Triome", "Forest", "Sol Ring"], FILL)[0], ["Forest"])
confere("A4 [Triome, Forest] sem magia nenhuma: joga o triome", joga(["Indatha Triome", "Forest"], FILL)[0], ["Indatha Triome"])
confere("A5 so' terrenos desvirados [Forest, Island]: comportamento de sempre = o mesmo com e sem a chave", joga(["Forest", "Island"], FILL)[0] == joga(["Forest", "Island"], FILL, chave=False)[0], True)
confere("A6 so' triomes [Triome, Triome]: comportamento de sempre = o mesmo com e sem a chave", joga(["Indatha Triome", "Raugrin Triome"], FILL)[0] == joga(["Indatha Triome", "Raugrin Triome"], FILL, chave=False)[0], True)
# B) fetch: conta como o terreno que de fato busca (o ensaio a seco mede o mana)
confere("B1 [Forest, Windswept Heath, Northern Air Temple], biblioteca so' com triome como alvo: fetch -> triome (virado), joga a fetch",
        joga(["Forest", "Windswept Heath", "Northern Air Temple"], ["Indatha Triome", "Island", "Island"])[0], ["Indatha Triome"])
confere("B1c mesma mao, chave DESLIGADA: a regra antiga nao enxerga a fetch como virada e joga o Forest", joga(["Forest", "Windswept Heath", "Northern Air Temple"], ["Indatha Triome", "Island", "Island"], chave=False)[0], ["Forest"])
confere("B2 fetch cujo alvo entra desvirado (Forest na biblioteca): a fetch NAO passa na frente do Forest da mao", joga(["Windswept Heath", "Forest", "Northern Air Temple"], ["Forest", "Island"])[0], ["Forest"])
confere("B3 [Windswept Heath, Forest, Birds], fetch -> so' triome: Birds e' importante, joga o Forest", joga(["Windswept Heath", "Forest", "Birds of Paradise"], ["Indatha Triome", "Island"])[0], ["Forest"])
# C) T2 nao muda: a regra de 2026-10-05 (por MV do ensaio a seco) segue valendo
for hand in (["Forest", "Indatha Triome", "Northern Air Temple"], ["Indatha Triome", "Forest", "Birds of Paradise"]):
    bf_on, bf_off = joga(hand, FILL, turn=2)[0], joga(hand, FILL, chave=False, turn=2)[0]
    confere(f"C T2 {hand}: o T2 e' o mesmo com e sem a chave", bf_on == bf_off, True)
# D) o diagnostico nao muda o jogo e conta quando a politica difere da antiga
M.T1_POLICY_DIAG = True; M.T1_POLICY_CHANGES_ANYWHERE = 0
b1 = joga(["Forest", "Indatha Triome", "Northern Air Temple"], FILL)[0]
confere("D1 DIAG ligado: a jogada e' a mesma (triome)", b1, ["Indatha Triome"])
confere("D2 DIAG: a escolha diferiu da antiga (A1) e foi contada", M.T1_POLICY_CHANGES_ANYWHERE, 1)
M.T1_POLICY_CHANGES_ANYWHERE = 0
joga(["Indatha Triome", "Forest", "Birds of Paradise"], FILL)
confere("D3 DIAG: A2 (igual a antiga) nao e' contada", M.T1_POLICY_CHANGES_ANYWHERE, 0)
M.T1_POLICY_DIAG = False
# E) o mana medido antes do terreno e' 0 no T1 (a medicao do ensaio, `total_mana(sim)` logo depois do terreno, e' o proprio mana do terreno)
s = M.GameState(hand=["Forest", "Indatha Triome"], library=list(FILL), mulligans=0); s.turn = 1
confere("E1 T1, antes de jogar o terreno: total_mana == 0", M.total_mana(s), 0)

print(f"\n{n_ok} testes OK, {len(falhas)} falhas")
for f in falhas:
    print("  FALHA:", f)
sys.exit(1 if falhas else 0)
