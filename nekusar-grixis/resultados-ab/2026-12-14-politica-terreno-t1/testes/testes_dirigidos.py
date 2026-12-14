"""Testes dirigidos da politica do T1 (Regra 23 estendida a este simulador em 2026-12-14; CLAUDE.md Regras #1 e #10) no Nekusar (`nekusar_goldfish_v1.py`).
Cada caso monta uma mao e uma biblioteca minimas, poe `state.turn` no turno testado e chama `play_land` de verdade (nao a funcao de politica isolada). Cada caso roda COM a chave e SEM a chave
(controle de corte: a chave desligada tem de dar a jogada antiga). Saida: uma linha por teste, `OK`/`FALHA`; codigo de saida != 0 se algum falha.
Neste simulador a fetch e' real (`crack_fetch`: vai pro cemiterio, paga 1 de vida, busca o melhor alvo: desvirado antes de virado), entao o ensaio mede o terreno que a fetch de fato busca.
Uso: python3 -I testes_dirigidos.py   (de qualquer pasta)"""
import importlib.util, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
os.chdir(DECK)


def carrega(arq, nome):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(DECK, arq))
    m = importlib.util.module_from_spec(spec); sys.modules[nome] = m; spec.loader.exec_module(m)
    return m


M = carrega("nekusar_goldfish_v1.py", "nk_t1")
falhas = []; n_ok = 0
CHAVES = ("T1_TAPPED_LAND_FIRST", "T1_MANA_GENERATORS_IMPORTANT", "T1_ALL_ONE_DROPS_IMPORTANT")


def joga(hand, lib=(), chave=True, turn=1, **flags):
    saved = {k: getattr(M, k) for k in CHAVES}
    M.T1_TAPPED_LAND_FIRST = chave
    for k, v in flags.items():
        setattr(M, k, v)
    try:
        s = M.GameState(hand=list(hand), library=list(lib), mulligans=0)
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
TOP = "Sensei's Divining Top"      # MV 1, {1}, nao e' gerador de mana: 1-drop NAO importante, castavel com qualquer terreno
assert all(n in M.CARD_DB for n in ("Xander's Lounge", "Undercity Sewers", "Polluted Delta", "Volcanic Island", TOP, "Sol Ring", "Island")) and "Sol Ring" in M.T1_MANA_GENERATORS
assert M.T1_TAPPED_LAND_FIRST is True, "a chave tem de vir ligada por padrao"
LIB = ["Island"] * 5 + ["Swamp"] * 5

# A) terreno que entra virado x desvirado
confere("A1 [Island, Xander's Lounge, Top] chave LIGADA: 1-drop NAO importante, joga o Xander's Lounge (entra virado)", joga(["Island", "Xander's Lounge", TOP])[0], ["Xander's Lounge"])
confere("A1c mesma mao, chave DESLIGADA (controle de corte): a regra antiga joga o Island (libera MV 1)", joga(["Island", "Xander's Lounge", TOP], chave=False)[0], ["Island"])
confere("A1d mesma mao, T1_ALL_ONE_DROPS_IMPORTANT=True (sensibilidade): volta a jogar o Island = a regra antiga", joga(["Island", "Xander's Lounge", TOP], T1_ALL_ONE_DROPS_IMPORTANT=True)[0], ["Island"])
confere("A2 [Xander's Lounge, Island, Sol Ring]: gerador de mana e' importante, joga o Island", joga(["Xander's Lounge", "Island", "Sol Ring"])[0], ["Island"])
confere("A2c mesma mao, T1_MANA_GENERATORS_IMPORTANT=False (minha decisao desligada): joga o Xander's Lounge", joga(["Xander's Lounge", "Island", "Sol Ring"], T1_MANA_GENERATORS_IMPORTANT=False)[0], ["Xander's Lounge"])
confere("A3 [Xander's Lounge, Island] sem magia nenhuma: joga o Xander's Lounge", joga(["Xander's Lounge", "Island"])[0], ["Xander's Lounge"])
confere("A4 so' terrenos desvirados [Island, Swamp]: o mesmo com e sem a chave", joga(["Island", "Swamp"])[0] == joga(["Island", "Swamp"], chave=False)[0], True)
confere("A5 so' terrenos virados [Xander's Lounge, Undercity Sewers]: o mesmo com e sem a chave", joga(["Xander's Lounge", "Undercity Sewers"])[0] == joga(["Xander's Lounge", "Undercity Sewers"], chave=False)[0], True)
confere("A6 Mistrise Village (virado sem Mountain/Forest em campo) [Island, Mistrise Village, Top]: joga o Mistrise Village", joga(["Island", "Mistrise Village", TOP])[0], ["Mistrise Village"])
# B) fetch real: o ensaio mede o terreno que ela busca
bf, st = joga(["Island", "Polluted Delta", TOP], ["Undercity Sewers"])
confere("B1 [Island, Polluted Delta, Top], biblioteca so' com Undercity Sewers (alvo VIRADO): a fetch conta como terreno virado e e' jogada (campo = so' o alvo; a fetch no cemiterio; mana do turno = 0)",
        (bf == ["Undercity Sewers"] and "Polluted Delta" in st.graveyard and M.total_mana(st) == 0), True)
bf0, st0 = joga(["Island", "Polluted Delta", TOP], ["Undercity Sewers"], chave=False)
confere("B1c mesma mao, chave DESLIGADA (controle de corte): a regra antiga nao enxerga a fetch como virada e joga o Island", bf0, ["Island"])
confere("B2 mesma mao, biblioteca com Volcanic Island (alvo DESVIRADO): nada vira terreno virado, o mesmo com e sem a chave", joga(["Island", "Polluted Delta", TOP], ["Volcanic Island"])[0] == joga(["Island", "Polluted Delta", TOP], ["Volcanic Island"], chave=False)[0], True)
confere("B3 [Polluted Delta, Island, Sol Ring], alvo VIRADO: gerador importante, joga o terreno que da' mana (a fetch buscaria terreno virado e nao paga o Sol Ring)", joga(["Polluted Delta", "Island", "Sol Ring"], ["Undercity Sewers"])[0], ["Island"])
confere("B3c mesma mao, chave DESLIGADA (controle de corte): a regra antiga joga a 1a terra da mao (a fetch, que busca o terreno virado) e o Sol Ring nao sai", (lambda r: (r[0] == ["Undercity Sewers"] and "Sol Ring" in r[1].hand))(joga(["Polluted Delta", "Island", "Sol Ring"], ["Undercity Sewers"], chave=False)), True)
# C) T2 nao muda
for hand in (["Island", "Xander's Lounge", TOP], ["Xander's Lounge", "Island", "Sol Ring"]):
    bf_on, bf_off = joga(hand, turn=2)[0], joga(hand, chave=False, turn=2)[0]
    confere(f"C T2 {hand}: o T2 e' o mesmo com e sem a chave", bf_on == bf_off, True)
# D) diagnostico
M.T1_POLICY_DIAG = True; M.T1_POLICY_CHANGES_ANYWHERE = 0
b1 = joga(["Island", "Xander's Lounge", TOP])[0]
confere("D1 DIAG ligado: a jogada e' a mesma (Xander's Lounge)", b1, ["Xander's Lounge"])
confere("D2 DIAG: a escolha diferiu da antiga (A1) e foi contada", M.T1_POLICY_CHANGES_ANYWHERE, 1)
M.T1_POLICY_CHANGES_ANYWHERE = 0
joga(["Xander's Lounge", "Island", "Sol Ring"])
confere("D3 DIAG: A2 (igual a antiga) nao e' contada", M.T1_POLICY_CHANGES_ANYWHERE, 0)
M.T1_POLICY_DIAG = False
# E) o mana medido antes do terreno e' 0 no T1; o ensaio mede Island = 1, Xander's Lounge = 0, fetch com alvo virado = 0
s = M.GameState(hand=["Island", "Xander's Lounge", "Polluted Delta"], library=["Undercity Sewers"], mulligans=0); s.turn = 1
confere("E1 T1, antes de jogar o terreno: total_mana == 0", M.total_mana(s), 0)
confere("E2 o ensaio mede o terreno: Island -> 1, Xander's Lounge -> 0, Polluted Delta (alvo virado) -> 0", (M._tl_dry_run(s, "Island")[1], M._tl_dry_run(s, "Xander's Lounge")[1], M._tl_dry_run(s, "Polluted Delta")[1]), (1, 0, 0))

print(f"\n{n_ok} testes OK, {len(falhas)} falhas")
for f in falhas:
    print("  FALHA:", f)
sys.exit(1 if falhas else 0)
