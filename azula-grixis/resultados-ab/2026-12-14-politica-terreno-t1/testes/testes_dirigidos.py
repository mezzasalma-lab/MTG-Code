"""Testes dirigidos da politica do T1 (Regra 23 estendida a este simulador em 2026-12-14; CLAUDE.md Regras #1 e #10) na Azula (`azula_goldfish_v1.py`).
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


M = carrega("azula_goldfish_v1.py", "az_t1")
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
        M.play_land(s, [])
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


# 0) precondicoes
assert "Soaring Seacliff" in M.CARD_DB and "Gingerbrute" in M.CARD_DB and "Seething Landscape" in M.CARD_DB and "Sol Ring" in M.T1_MANA_GENERATORS
assert M.T1_TAPPED_LAND_FIRST is True, "a chave tem de vir ligada por padrao"
LIB = ["Island"] * 10 + ["Swamp"] * 5          # alvos da fetch (so' terrenos basicos entram no `crack_fetch`)
LIB_SO_TAPPED = ["Soaring Seacliff"]            # sem basico: `crack_fetch` so' acha candidato em LAND_BASIC_TYPES

# A) terreno que entra virado x desvirado
confere("A1 [Island, Soaring Seacliff, Gingerbrute] chave LIGADA: 1-drop NAO importante, joga o Seacliff (entra virado)", joga(["Island", "Soaring Seacliff", "Gingerbrute"], LIB)[0], ["Soaring Seacliff"])
confere("A1c mesma mao, chave DESLIGADA (controle de corte): a regra antiga joga o Island (libera MV 1)", joga(["Island", "Soaring Seacliff", "Gingerbrute"], LIB, chave=False)[0], ["Island"])
confere("A1d mesma mao, T1_ALL_ONE_DROPS_IMPORTANT=True (sensibilidade): volta a jogar o Island = a regra antiga", joga(["Island", "Soaring Seacliff", "Gingerbrute"], LIB, T1_ALL_ONE_DROPS_IMPORTANT=True)[0], ["Island"])
confere("A2 [Soaring Seacliff, Island, Sol Ring]: gerador de mana e' importante, joga o Island", joga(["Soaring Seacliff", "Island", "Sol Ring"], LIB)[0], ["Island"])
confere("A2c mesma mao, T1_MANA_GENERATORS_IMPORTANT=False (minha decisao desligada): joga o Seacliff", joga(["Soaring Seacliff", "Island", "Sol Ring"], LIB, T1_MANA_GENERATORS_IMPORTANT=False)[0], ["Soaring Seacliff"])
confere("A3 [Soaring Seacliff, Island] sem magia nenhuma: joga o Seacliff", joga(["Soaring Seacliff", "Island"], LIB)[0], ["Soaring Seacliff"])
confere("A4 so' terrenos desvirados [Island, Swamp]: o mesmo com e sem a chave", joga(["Island", "Swamp"], LIB)[0] == joga(["Island", "Swamp"], LIB, chave=False)[0], True)
confere("A5 so' terrenos virados [Soaring Seacliff, Fire Nation Palace]: o mesmo com e sem a chave", joga(["Soaring Seacliff", "Fire Nation Palace"], LIB)[0] == joga(["Soaring Seacliff", "Fire Nation Palace"], LIB, chave=False)[0], True)
# B) fetch (Seething Landscape, Grixis Panorama): o terreno buscado entra virado, entao a fetch conta como terreno que nao da mana neste turno
bf, st = joga(["Island", "Seething Landscape", "Gingerbrute"], LIB)
confere("B1 [Island, Seething Landscape, Gingerbrute] chave LIGADA: a fetch busca um terreno VIRADO (nao da mana neste turno) e o 1-drop nao e' importante: joga a fetch (sai da mao; mana do turno = 0)", ("Seething Landscape" not in st.hand and M.total_mana(st) == 0), True)
bf0, st0 = joga(["Island", "Seething Landscape", "Gingerbrute"], LIB, chave=False)
confere("B1c mesma mao, chave DESLIGADA: a regra antiga nao enxerga a fetch como virada e joga o Island (a fetch fica na mao; mana do turno = 1)", ("Seething Landscape" in st0.hand and bf0 == ["Island"] and M.total_mana(st0) == 1), True)
confere("B2 [Island, Seething Landscape, Sol Ring]: gerador importante, joga o Island", joga(["Island", "Seething Landscape", "Sol Ring"], LIB)[0], ["Island"])
# C) T2 nao muda
for hand in (["Island", "Soaring Seacliff", "Gingerbrute"], ["Soaring Seacliff", "Island", "Sol Ring"]):
    bf_on, bf_off = joga(hand, LIB, turn=2)[0], joga(hand, LIB, chave=False, turn=2)[0]
    confere(f"C T2 {hand}: o T2 e' o mesmo com e sem a chave", bf_on == bf_off, True)
# D) diagnostico
M.T1_POLICY_DIAG = True; M.T1_POLICY_CHANGES_ANYWHERE = 0
b1 = joga(["Island", "Soaring Seacliff", "Gingerbrute"], LIB)[0]
confere("D1 DIAG ligado: a jogada e' a mesma (Seacliff)", b1, ["Soaring Seacliff"])
confere("D2 DIAG: a escolha diferiu da antiga (A1) e foi contada", M.T1_POLICY_CHANGES_ANYWHERE, 1)
M.T1_POLICY_CHANGES_ANYWHERE = 0
joga(["Soaring Seacliff", "Island", "Sol Ring"], LIB)
confere("D3 DIAG: A2 (igual a antiga) nao e' contada", M.T1_POLICY_CHANGES_ANYWHERE, 0)
M.T1_POLICY_DIAG = False
# E) o mana medido antes do terreno e' 0 no T1
s = M.GameState(hand=["Island", "Soaring Seacliff"], library=list(LIB), mulligans=0); s.turn = 1
confere("E1 T1, antes de jogar o terreno: total_mana == 0", M.total_mana(s), 0)

print(f"\n{n_ok} testes OK, {len(falhas)} falhas")
for f in falhas:
    print("  FALHA:", f)
sys.exit(1 if falhas else 0)
