"""Testes dirigidos da politica do T1 (Regra 23 estendida a este simulador em 2026-12-14; CLAUDE.md Regras #1 e #10) no Mothman (`mothman_goldfish_v1.py`).
Cada caso parte de `new_state(seed)`, troca mao/biblioteca/campo por uma configuracao minima, poe `state.turn` no turno testado e chama `play_land_phase` de verdade (nao a funcao de politica isolada).
Cada caso roda COM a chave e SEM a chave (controle de corte: a chave desligada tem de dar a jogada antiga). Saida: uma linha por teste, `OK`/`FALHA`; codigo de saida != 0 se algum falha.
Neste simulador a politica escolhe o terreno por ENSAIO A SECO da fase pre-combate (copia profunda; `_t1_dry_run`), e a FETCH e' quebrada dentro de `play_land_phase` (`crack_fetch`): o ensaio mede o mana do
terreno que a fetch de fato busca (a fetch que busca terreno virado mede 0). Uso: python3 -I testes_dirigidos.py   (de qualquer pasta)"""
import importlib.util, os, random, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
os.chdir(DECK)


def carrega(arq, nome):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(DECK, arq))
    m = importlib.util.module_from_spec(spec); sys.modules[nome] = m; spec.loader.exec_module(m)
    return m


M = carrega("mothman_goldfish_v1.py", "mo_t1")
falhas = []; n_ok = 0
CHAVES = ("T1_TAPPED_LAND_FIRST", "T1_MANA_GENERATORS_IMPORTANT", "T1_ALL_ONE_DROPS_IMPORTANT", "T1_IMPORTANT_SPELLS", "T1_POLICY_GHOST", "T1_POLICY_DIAG")


def joga(hand, lib=None, chave=True, turn=1, bf=None, **flags):
    saved = {k: getattr(M, k) for k in CHAVES}
    M.T1_TAPPED_LAND_FIRST = chave
    for k, v in flags.items():
        setattr(M, k, v)
    try:
        s = M.new_state(7)
        s.hand = list(hand); s.library = list(lib if lib is not None else ["Forest"] * 20); s.battlefield = []
        for n in (bf or []):
            s.battlefield.append(M.mk_perm(s, n))
        s.turn = turn; s.lands_played_this_turn = 0; s.commander_in_cz = True
        M.play_land_phase(s)
        return sorted(p.card.name for p in s.battlefield if p.card.name not in (bf or [])), s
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
LISTA = set(M.BASE_LIBRARY)
TRI, BOG, FO, IS, SW, WOOD, MISTY, SOL, SC = "Zagoth Triome", "Bojuka Bog", "Forest", "Island", "Swamp", "Shifting Woodland", "Misty Rainforest", "Sol Ring", "Hardened Scales"
assert all(n in LISTA for n in (TRI, BOG, FO, IS, SW, WOOD, MISTY, SOL, SC, "Plaza of Heroes", "Ruin Crab")), "as cartas dos testes estao na lista"
assert M.T1_MANA_GENERATORS == frozenset({"Sol Ring"}), M.T1_MANA_GENERATORS
assert M.T1_TAPPED_LAND_FIRST is True, "a chave tem de vir ligada por padrao"
assert M.T1_IMPORTANT_SPELLS == frozenset({"Esper Sentinel", "Authority of the Consuls"}) and "Esper Sentinel" not in LISTA and "Authority of the Consuls" not in LISTA
assert "fetch" in M.CARD_DB[MISTY].tags and M.land_enters_tapped(M.new_state(1), TRI) and M.land_enters_tapped(M.new_state(1), BOG)
TRILIB = [TRI] * 20     # biblioteca so' de Zagoth Triome: a fetch (Forest ou Island) so' acha terreno que entra virado
FOLIB = [FO] * 20

# A) terreno que entra virado x desvirado
confere("A1 [Forest, Zagoth Triome, Sol Ring]: Sol Ring e' gerador (importante) e o Forest paga o {1}; a Triome entra virada: joga o Forest", joga([FO, TRI, SOL])[0], [FO])
confere("A1c mesma mao, T1_MANA_GENERATORS_IMPORTANT=False (minha decisao desligada): joga a Zagoth Triome", joga([FO, TRI, SOL], T1_MANA_GENERATORS_IMPORTANT=False)[0], [TRI])
confere("A1d mesma mao, chave DESLIGADA (controle de corte): a regra antiga ve o Sol Ring conjuravel com o Forest, mas o fallback `land_play_score` prefere a Triome (3 cores) e joga a Triome", joga([FO, TRI, SOL], chave=False)[0], [TRI])
confere("A2 [Forest, Zagoth Triome, Hardened Scales]: Hardened Scales (MV 1) nao e' gerador: joga a Zagoth Triome", joga([FO, TRI, SC])[0], [TRI])
confere("A2c mesma mao, chave DESLIGADA: a regra antiga tambem joga a Triome (o fallback `land_play_score` a prefere ao Forest); nao e' controle de corte, so' registro", joga([FO, TRI, SC], chave=False)[0], [TRI])
confere("A2d mesma mao, T1_ALL_ONE_DROPS_IMPORTANT=True (sensibilidade): qualquer magia que o Forest libere conta: joga o Forest", joga([FO, TRI, SC], T1_ALL_ONE_DROPS_IMPORTANT=True)[0], [FO])
confere("A2e mesma mao, T1_IMPORTANT_SPELLS={Hardened Scales} (so' o MECANISMO do nome dado pelo usuario): joga o Forest", joga([FO, TRI, SC], T1_IMPORTANT_SPELLS=frozenset({SC}))[0], [FO])
confere("A2f [Command Tower, Zagoth Triome, Hardened Scales]: Hardened Scales nao e' gerador: joga a Zagoth Triome", joga(["Command Tower", TRI, SC])[0], [TRI])
confere("A2g mesma mao, chave DESLIGADA (controle de corte): a regra antiga joga a Command Tower (o fallback a pontua acima da Triome virada)", joga(["Command Tower", TRI, SC], chave=False)[0], ["Command Tower"])
confere("A3 [Swamp, Bojuka Bog, Sol Ring]: o Swamp paga o Sol Ring: joga o Swamp", joga([SW, BOG, SOL])[0], [SW])
confere("A4 [Forest, Shifting Woodland, Hardened Scales]: o Shifting Woodland entra virado: joga o Shifting Woodland", joga([FO, WOOD, SC])[0], [WOOD])
confere("A5 [Forest, Island, Hardened Scales]: nenhum entra virado: o mesmo com e sem a chave", igual([FO, IS, SC]), True)
confere("A6 so' terrenos que entram virados [Zagoth Triome, Bojuka Bog, Sol Ring]: o mesmo com e sem a chave", igual([TRI, BOG, SOL]), True)
confere("A7 [Forest, Zagoth Triome, Plaza of Heroes] sem magia na mao: joga a Triome (nada a liberar)", joga([FO, TRI, "Plaza of Heroes"])[0], sorted([TRI]))

# B) fetch: o ensaio mede o terreno que a fetch de fato busca
confere("B1 [Misty Rainforest, Forest, Hardened Scales] com biblioteca so' de Zagoth Triome: a fetch busca a Triome (virada, mana medido 0): joga a fetch (entrega a Triome virada)", joga([MISTY, FO, SC], lib=TRILIB)[0], [TRI])
confere("B1c mesma mao e biblioteca, chave DESLIGADA: a regra antiga tambem acaba na Triome (joga a fetch pela pontuacao); nao e' controle de corte, so' registro", joga([MISTY, FO, SC], lib=TRILIB, chave=False)[0], [TRI])
confere("B2 [Misty Rainforest, Forest, Sol Ring] com biblioteca so' de Zagoth Triome: a fetch so' acha a Triome (mana 0) e o Forest libera o Sol Ring: joga o Forest", joga([MISTY, FO, SOL], lib=TRILIB)[0], [FO])
confere("B2c mesma mao e biblioteca, chave DESLIGADA (controle de corte): a regra antiga joga a fetch e entrega a Triome virada", joga([MISTY, FO, SOL], lib=TRILIB, chave=False)[0], [TRI])
confere("B3 [Misty Rainforest, Forest, Hardened Scales] com biblioteca de Forest: a fetch busca terreno desvirado, nenhum e' virado: o mesmo com e sem a chave", igual([MISTY, FO, SC], lib=FOLIB), True)
confere("B4 [Misty Rainforest, Zagoth Triome, Sol Ring] com biblioteca de Forest: a fetch (busca Forest desvirado) libera o Sol Ring: joga a fetch (entrega o Forest)", joga([MISTY, TRI, SOL], lib=FOLIB)[0], [FO])
confere("B4c mesma mao e biblioteca, chave DESLIGADA (controle de corte): a regra antiga joga a Triome", joga([MISTY, TRI, SOL], lib=FOLIB, chave=False)[0], [TRI])

ISLIB = ["Island"] * 20   # biblioteca so' de Island: distingue o terreno buscado pela Fabled Passage do Forest da mao
confere("B5 [Fabled Passage, Forest, Hardened Scales] com biblioteca de Island: a Fabled Passage busca basico VIRADO no T1 (mana medido 0) e Hardened Scales nao e' gerador: joga a Fabled Passage (entrega o Island)", joga(["Fabled Passage", FO, SC], lib=ISLIB)[0], [IS])
confere("B5c mesma mao, T1_ALL_ONE_DROPS_IMPORTANT=True (sensibilidade): o Forest libera a magia: joga o Forest", joga(["Fabled Passage", FO, SC], lib=ISLIB, T1_ALL_ONE_DROPS_IMPORTANT=True)[0], [FO])
confere("B6 [Fabled Passage, Forest, Sol Ring] com biblioteca de Island: o Forest libera o Sol Ring: joga o Forest", joga(["Fabled Passage", FO, SOL], lib=ISLIB)[0], [FO])
confere("B6c mesma mao, chave DESLIGADA (controle de corte): a regra antiga joga a Fabled Passage e entrega o Island", joga(["Fabled Passage", FO, SOL], lib=ISLIB, chave=False)[0], [IS])

# C) T2 e T3 nao mudam
confere("C1 T2 [Forest, Zagoth Triome, Hardened Scales] com 1 Island em campo: a regra de T2 e' a de 2026-10-05, o mesmo com e sem a chave", igual([FO, TRI, SC], turn=2, bf=[IS]), True)
confere("C2 T3 [Forest, Zagoth Triome, Hardened Scales] com 2 terrenos em campo: o mesmo com e sem a chave", igual([FO, TRI, SC], turn=3, bf=[IS, SW]), True)

# D) o ensaio nao deixa efeito colateral
nome, s_on = joga([FO, TRI, SC])
confere("D1 a mao depois da jogada (chave ligada) so' perdeu o terreno jogado: sobram Forest e Hardened Scales", sorted(s_on.hand), sorted([FO, SC]))
confere("D2 a biblioteca nao muda (nenhuma compra/busca no ensaio)", len(s_on.library), 20)
M.T1_POLICY_CHANGES_ANYWHERE = 0
joga([FO, TRI, SC], T1_POLICY_DIAG=True)
confere("D3 diagnostico `T1_POLICY_CHANGES_ANYWHERE`: [Forest, Triome, Hardened Scales] a politica escolhe o mesmo que a regra antiga (Triome): 0 trocas", M.T1_POLICY_CHANGES_ANYWHERE, 0)
joga([FO, TRI, SOL], T1_POLICY_DIAG=True)
confere("D4 diagnostico: [Forest, Triome, Sol Ring] a politica troca a escolha da regra antiga (Triome) pelo Forest: 1 troca", M.T1_POLICY_CHANGES_ANYWHERE, 1)


def assinatura(s):
    return (tuple(sorted(p.card.name for p in s.battlefield)), tuple(sorted(s.hand)), tuple(sorted(s.graveyard)), len(s.library), s.commander_cast_turn, s.mana_spent_total)


def roda(seed, **flags):
    saved = {k: getattr(M, k) for k in CHAVES}
    for k, v in flags.items():
        setattr(M, k, v)
    try:
        return assinatura(M.simulate_one(seed, turns=4))
    finally:
        for k, v in saved.items():
            setattr(M, k, v)


# E) modo GHOST: roda os ensaios e ignora o resultado == chave desligada (prova que o ensaio nao tem efeito colateral), em partidas inteiras
N = 200
dif = [sd for sd in range(N) if roda(sd, T1_TAPPED_LAND_FIRST=False) != roda(sd, T1_TAPPED_LAND_FIRST=True, T1_POLICY_GHOST=True)]
confere(f"E1 {N} partidas de 4 turnos: chave ligada + GHOST == chave desligada (sementes que divergem)", dif, [])
mud = sum(1 for sd in range(N) if roda(sd, T1_TAPPED_LAND_FIRST=False) != roda(sd, T1_TAPPED_LAND_FIRST=True))
confere(f"E2 (nao vacuo) a chave ligada muda ao menos 1 das {N} partidas de 4 turnos: {mud}", mud > 0, True)

print(f"\n{n_ok} OK, {len(falhas)} FALHA(S)")
for f in falhas:
    print("FALHOU:", f)
sys.exit(1 if falhas else 0)
