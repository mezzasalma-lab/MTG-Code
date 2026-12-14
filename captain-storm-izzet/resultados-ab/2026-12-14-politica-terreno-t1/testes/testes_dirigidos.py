"""Testes dirigidos da politica do T1 (Regra 23 estendida a este simulador em 2026-12-14; CLAUDE.md Regras #1 e #10) no Captain Storm (`captainstorm_goldfish_v1.py`).
Cada caso monta uma mao e uma biblioteca minimas, poe `state.turn` no turno testado e chama `play_land` de verdade (nao a funcao de politica isolada). Cada caso roda COM a chave e SEM a chave
(controle de corte: a chave desligada tem de dar a jogada antiga). Saida: uma linha por teste, `OK`/`FALHA`; codigo de saida != 0 se algum falha.
Este deck nao tem fetch (grep -ci de "fetch|Panorama|Evolving|Terramorphic|Prismatic Vista|Myriad Landscape" no snapshot de antes do patch: 0), entao nao ha caso de fetch; o Izzet Boilerworks (bounceland) entra no caso B.
Uso: python3 -I testes_dirigidos.py   (de qualquer pasta)"""
import importlib.util, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
os.chdir(DECK)


def carrega(arq, nome):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(DECK, arq))
    m = importlib.util.module_from_spec(spec); sys.modules[nome] = m; spec.loader.exec_module(m)
    return m


M = carrega("captainstorm_goldfish_v1.py", "cs_t1")
falhas = []; n_ok = 0


def joga(hand, lib=(), chave=True, turn=1, **flags):
    saved = {k: getattr(M, k) for k in ("T1_TAPPED_LAND_FIRST", "T1_MANA_GENERATORS_IMPORTANT", "T1_ALL_ONE_DROPS_IMPORTANT")}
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
assert all(n in M.CARD_DB for n in ("Swiftwater Cliffs", "Silverbluff Bridge", "Spyglass Siren", "Izzet Boilerworks", "Sol Ring", "Island")) and "Sol Ring" in M.T1_MANA_GENERATORS
assert M.T1_TAPPED_LAND_FIRST is True, "a chave tem de vir ligada por padrao"
assert M.enters_tapped("Swiftwater Cliffs") and M.enters_tapped("Silverbluff Bridge") and not M.enters_tapped("Island")

# A) terreno que entra virado x desvirado
confere("A1 [Island, Swiftwater Cliffs, Spyglass Siren] chave LIGADA: 1-drop NAO importante, joga o Swiftwater Cliffs (entra virado)", joga(["Island", "Swiftwater Cliffs", "Spyglass Siren"])[0], ["Swiftwater Cliffs"])
confere("A1c mesma mao, chave DESLIGADA (controle de corte): a regra antiga joga o Island (libera MV 1)", joga(["Island", "Swiftwater Cliffs", "Spyglass Siren"], chave=False)[0], ["Island"])
confere("A1d mesma mao, T1_ALL_ONE_DROPS_IMPORTANT=True (sensibilidade): volta a jogar o Island = a regra antiga", joga(["Island", "Swiftwater Cliffs", "Spyglass Siren"], T1_ALL_ONE_DROPS_IMPORTANT=True)[0], ["Island"])
confere("A2 [Swiftwater Cliffs, Island, Sol Ring]: gerador de mana e' importante, joga o Island", joga(["Swiftwater Cliffs", "Island", "Sol Ring"])[0], ["Island"])
confere("A2c mesma mao, T1_MANA_GENERATORS_IMPORTANT=False (minha decisao desligada): joga o Swiftwater Cliffs", joga(["Swiftwater Cliffs", "Island", "Sol Ring"], T1_MANA_GENERATORS_IMPORTANT=False)[0], ["Swiftwater Cliffs"])
confere("A3 [Swiftwater Cliffs, Island] sem magia nenhuma: joga o Swiftwater Cliffs", joga(["Swiftwater Cliffs", "Island"])[0], ["Swiftwater Cliffs"])
confere("A4 so' terrenos desvirados [Island, Mountain]: o mesmo com e sem a chave", joga(["Island", "Mountain"])[0] == joga(["Island", "Mountain"], chave=False)[0], True)
confere("A5 so' terrenos virados [Swiftwater Cliffs, Silverbluff Bridge]: o mesmo com e sem a chave", joga(["Swiftwater Cliffs", "Silverbluff Bridge"])[0] == joga(["Swiftwater Cliffs", "Silverbluff Bridge"], chave=False)[0], True)
# B) bounceland: sem outro terreno em campo ele devolve a si mesmo e nao e' candidato (pool de `play_land`); o resultado e' o mesmo com e sem a chave
confere("B1 [Izzet Boilerworks, Island, Spyglass Siren] T1: o bounceland nao entra no dilema; o mesmo com e sem a chave", joga(["Izzet Boilerworks", "Island", "Spyglass Siren"])[0] == joga(["Izzet Boilerworks", "Island", "Spyglass Siren"], chave=False)[0], True)
confere("B1b ... e o terreno jogado e' o Island", joga(["Izzet Boilerworks", "Island", "Spyglass Siren"])[0], ["Island"])
# C) T2 nao muda
for hand in (["Island", "Swiftwater Cliffs", "Spyglass Siren"], ["Swiftwater Cliffs", "Island", "Sol Ring"]):
    bf_on, bf_off = joga(hand, turn=2)[0], joga(hand, chave=False, turn=2)[0]
    confere(f"C T2 {hand}: o T2 e' o mesmo com e sem a chave", bf_on == bf_off, True)
# D) diagnostico
M.T1_POLICY_DIAG = True; M.T1_POLICY_CHANGES_ANYWHERE = 0
b1 = joga(["Island", "Swiftwater Cliffs", "Spyglass Siren"])[0]
confere("D1 DIAG ligado: a jogada e' a mesma (Swiftwater Cliffs)", b1, ["Swiftwater Cliffs"])
confere("D2 DIAG: a escolha diferiu da antiga (A1) e foi contada", M.T1_POLICY_CHANGES_ANYWHERE, 1)
M.T1_POLICY_CHANGES_ANYWHERE = 0
joga(["Swiftwater Cliffs", "Island", "Sol Ring"])
confere("D3 DIAG: A2 (igual a antiga) nao e' contada", M.T1_POLICY_CHANGES_ANYWHERE, 0)
M.T1_POLICY_DIAG = False
# E) o mana medido antes do terreno e' 0 no T1; depois do terreno desvirado e' 1, do virado 0
s = M.GameState(hand=["Island", "Swiftwater Cliffs"], library=[], mulligans=0); s.turn = 1
confere("E1 T1, antes de jogar o terreno: total_mana == 0", M.total_mana(s), 0)
confere("E2 o ensaio mede o terreno: Island -> 1, Swiftwater Cliffs -> 0", (M._tl_dry_run(s, "Island")[1], M._tl_dry_run(s, "Swiftwater Cliffs")[1]), (1, 0))

print(f"\n{n_ok} testes OK, {len(falhas)} falhas")
for f in falhas:
    print("  FALHA:", f)
sys.exit(1 if falhas else 0)
