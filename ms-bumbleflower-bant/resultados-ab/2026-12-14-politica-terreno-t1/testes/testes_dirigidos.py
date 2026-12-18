"""Testes dirigidos da politica do T1 (Regra 23 estendida a este simulador em 2026-12-14; CLAUDE.md Regras #1 e #10) na Ms. Bumbleflower (`bumbleflower_goldfish_v1.py`).
Cada caso monta uma mao e uma biblioteca minimas, poe `state.turn` no turno testado e chama `play_land` de verdade (nao a funcao de politica isolada). Cada caso roda COM a chave e SEM a chave
(controle de corte: a chave desligada tem de dar a jogada antiga). Saida: uma linha por teste, `OK`/`FALHA`; codigo de saida != 0 se algum falha.
ACHADO (NAO corrigido nesta rodada, ver `orquestracao/notas_deck.md`): a Tranquil Landscape poe o basico em campo VIRADO (`tapped=True`), mas `play_land` nao marca `tapped_land_this_turn` e `lands_available`
conta o terreno: o basico buscado da' mana no mesmo turno (mana fantasma). O teste F1 documenta esse comportamento atual (mana medido da fetch = 1) e vira FALHA no dia em que o motor for corrigido: nesse dia
a fetch passa a ser medida como terreno virado e este teste (e a nota) tem de ser atualizado junto.
Uso: python3 -I testes_dirigidos.py   (de qualquer pasta)"""
import importlib.util, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
os.chdir(DECK)


def carrega(arq, nome):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(DECK, arq))
    m = importlib.util.module_from_spec(spec); sys.modules[nome] = m; spec.loader.exec_module(m)
    return m


M = carrega("bumbleflower_goldfish_v1.py", "bf_t1")
falhas = []; n_ok = 0
CHAVES = ("T1_TAPPED_LAND_FIRST", "T1_MANA_GENERATORS_IMPORTANT", "T1_ALL_ONE_DROPS_IMPORTANT", "T1_IMPORTANT_SPELLS")


def joga(hand, lib=(), chave=True, turn=1, **flags):
    saved = {k: getattr(M, k) for k in CHAVES}
    M.T1_TAPPED_LAND_FIRST = chave
    for k, v in flags.items():
        setattr(M, k, v)
    try:
        s = M.GameState(hand=list(hand), library=list(lib), mulligans=0)
        s.turn = turn
        M.play_land(s, [])
        return [p.card for p in s.battlefield], s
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
assert all(n in M.CARD_DB for n in ("Seaside Citadel", "Tranquil Landscape", "Tamiyo, Inquisitive Student // Tamiyo, Seasoned Scholar", "Esper Sentinel", "Birds of Paradise", "Sol Ring"))
assert "Sol Ring" in M.T1_MANA_GENERATORS and "Birds of Paradise" in M.T1_MANA_GENERATORS and "Esper Sentinel" in M.T1_IMPORTANT_SPELLS
assert M.T1_TAPPED_LAND_FIRST is True, "a chave tem de vir ligada por padrao"
assert M.land_enters_tapped(M.GameState(hand=[], library=[], mulligans=0), "Seaside Citadel") and not M.land_enters_tapped(M.GameState(hand=[], library=[], mulligans=0), "Island")
TAMIYO = "Tamiyo, Inquisitive Student // Tamiyo, Seasoned Scholar"      # {U}, nao e' gerador de mana nem esta em T1_IMPORTANT_SPELLS
LIB = ["Forest"] * 10 + ["Island"] * 5                                  # alvos da Tranquil Landscape

# A) terreno que entra virado x desvirado
confere("A1 [Island, Seaside Citadel, Tamiyo] chave LIGADA: 1-drop NAO importante, joga o Seaside Citadel (entra virado)", joga(["Island", "Seaside Citadel", TAMIYO])[0], ["Seaside Citadel"])
confere("A1c mesma mao, chave DESLIGADA (controle de corte): a regra antiga joga o Island (libera MV 1)", joga(["Island", "Seaside Citadel", TAMIYO], chave=False)[0], ["Island"])
confere("A1d mesma mao, T1_ALL_ONE_DROPS_IMPORTANT=True (sensibilidade): volta a jogar o Island = a regra antiga", joga(["Island", "Seaside Citadel", TAMIYO], T1_ALL_ONE_DROPS_IMPORTANT=True)[0], ["Island"])
confere("A2 [Seaside Citadel, Forest, Birds of Paradise]: gerador de mana e' importante, joga o Forest", joga(["Seaside Citadel", "Forest", "Birds of Paradise"])[0], ["Forest"])
confere("A2c mesma mao, T1_MANA_GENERATORS_IMPORTANT=False (minha decisao desligada): joga o Seaside Citadel", joga(["Seaside Citadel", "Forest", "Birds of Paradise"], T1_MANA_GENERATORS_IMPORTANT=False)[0], ["Seaside Citadel"])
confere("A3 [Seaside Citadel, Island] sem magia nenhuma: joga o Seaside Citadel", joga(["Seaside Citadel", "Island"])[0], ["Seaside Citadel"])
confere("A4 so' terrenos desvirados [Island, Forest]: o mesmo com e sem a chave", joga(["Island", "Forest"])[0] == joga(["Island", "Forest"], chave=False)[0], True)
confere("A5 [Forest, Seaside Citadel, Tamiyo]: o Forest nao paga o {U}, nada sai da mao com nenhum dos dois: joga o virado", joga(["Forest", "Seaside Citadel", TAMIYO])[0], ["Seaside Citadel"])
# A6) os dois nomes que o usuario deu: Esper Sentinel ({W}) e' 'importante' (esta na lista do Bumbleflower)
confere("A6 [Seaside Citadel, Plains, Esper Sentinel]: magia nomeada pelo usuario e' importante, joga o Plains", joga(["Seaside Citadel", "Plains", "Esper Sentinel"], T1_MANA_GENERATORS_IMPORTANT=False)[0], ["Plains"])
confere("A6c mesma mao com T1_IMPORTANT_SPELLS vazio (controle de corte): joga o Seaside Citadel", joga(["Seaside Citadel", "Plains", "Esper Sentinel"], T1_MANA_GENERATORS_IMPORTANT=False, T1_IMPORTANT_SPELLS=frozenset())[0], ["Seaside Citadel"])
# B) Tranquil Landscape (sac_fetch_gwu): ver o ACHADO no topo
sf = M.GameState(hand=["Tranquil Landscape", "Seaside Citadel"], library=list(LIB), mulligans=0); sf.turn = 1
confere("F1 ACHADO (nao corrigido): mana medido da Tranquil Landscape no T1 = 1 (o basico buscado entra virado mas conta como mana neste turno), do Seaside Citadel = 0", (M._tl_dry_run(sf, "Tranquil Landscape")[1], M._tl_dry_run(sf, "Seaside Citadel")[1]), (1, 0))
# C) T2 nao muda
for hand in (["Island", "Seaside Citadel", TAMIYO], ["Seaside Citadel", "Forest", "Birds of Paradise"]):
    bf_on, bf_off = joga(hand, turn=2)[0], joga(hand, chave=False, turn=2)[0]
    confere(f"C T2 {hand}: o T2 e' o mesmo com e sem a chave", bf_on == bf_off, True)
# D) diagnostico
M.T1_POLICY_DIAG = True; M.T1_POLICY_CHANGES_ANYWHERE = 0
b1 = joga(["Island", "Seaside Citadel", TAMIYO])[0]
confere("D1 DIAG ligado: a jogada e' a mesma (Seaside Citadel)", b1, ["Seaside Citadel"])
confere("D2 DIAG: a escolha diferiu da antiga (A1) e foi contada", M.T1_POLICY_CHANGES_ANYWHERE, 1)
M.T1_POLICY_CHANGES_ANYWHERE = 0
joga(["Seaside Citadel", "Forest", "Birds of Paradise"])
confere("D3 DIAG: A2 (igual a antiga) nao e' contada", M.T1_POLICY_CHANGES_ANYWHERE, 0)
M.T1_POLICY_DIAG = False
# E) o mana medido antes do terreno e' 0 no T1; o ensaio mede Island = 1 e Seaside Citadel = 0
s = M.GameState(hand=["Island", "Seaside Citadel"], library=list(LIB), mulligans=0); s.turn = 1
confere("E1 T1, antes de jogar o terreno: total_mana == 0", M.total_mana(s), 0)
confere("E2 o ensaio mede o terreno: Island -> 1, Seaside Citadel -> 0", (M._tl_dry_run(s, "Island")[1], M._tl_dry_run(s, "Seaside Citadel")[1]), (1, 0))

print(f"\n{n_ok} testes OK, {len(falhas)} falhas")
for f in falhas:
    print("  FALHA:", f)
sys.exit(1 if falhas else 0)
