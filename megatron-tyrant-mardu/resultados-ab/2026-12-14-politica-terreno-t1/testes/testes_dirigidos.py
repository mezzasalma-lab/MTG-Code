"""Testes dirigidos da politica do T1 (Regra 23 estendida a este simulador em 2026-12-14; CLAUDE.md Regras #1 e #10) no Megatron (`megatron_goldfish_v1.py`).
Politica ESCRITA A MAO (este simulador nao tem `tapped_first_pick`: a escolha do terreno e' `choose_land_to_play`, que desde 2026-10-03 ja' tinha uma regra de T1/T2 "tapped primeiro, salvo se o tapped
fizer perder uma jogada", onde QUALQUER permanente castavel segurava o desvirado). Cada caso monta uma mao e uma biblioteca minimas, poe `state.turn` no turno testado e chama `play_land` de verdade (nao a
funcao de politica isolada). Cada caso roda COM a chave e SEM a chave (controle de corte: a chave desligada tem de dar a jogada antiga). Saida: uma linha por teste, `OK`/`FALHA`; codigo de saida != 0 se
algum falha. O unico gerador de mana de MV <= 1 da lista e' o Sol Ring; os dois nomes que o usuario deu (Esper Sentinel, Authority of the Consuls) NAO estao na lista.
Uso: python3 -I testes_dirigidos.py   (de qualquer pasta)"""
import copy, importlib.util, os, random, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
os.chdir(DECK)


def carrega(arq, nome):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(DECK, arq))
    m = importlib.util.module_from_spec(spec); sys.modules[nome] = m; spec.loader.exec_module(m)
    return m


M = carrega("megatron_goldfish_v1.py", "mg_t1")
falhas = []; n_ok = 0
CHAVES = ("T1_TAPPED_LAND_FIRST", "T1_MANA_GENERATORS_IMPORTANT", "T1_ALL_ONE_DROPS_IMPORTANT", "T1_IMPORTANT_SPELLS", "T1_POLICY_DIAG", "T1_POLICY_GHOST")


def joga(hand, lib=None, chave=True, turn=1, bf=None, **flags):
    saved = {k: getattr(M, k) for k in CHAVES}
    M.T1_TAPPED_LAND_FIRST = chave
    for k, v in flags.items():
        setattr(M, k, v)
    try:
        s = M.GameState(rng=random.Random(0), library=list(lib if lib is not None else ["Mountain"] * 40), hand=list(hand), battlefield=list(bf or []))
        s.turn = turn
        M.play_land(s)
        return s.land_played_this_turn_name, s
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
MO, PL, SW, NO, EW, SM, SMA, SUN = "Mountain", "Plains", "Swamp", "Nomad Outpost", "Evolving Wilds", "Smoldering Marsh", "Susur Secundi, Void Altar", "Sunlit Marsh"
SOL, WELD, MST, ASG = "Sol Ring", "Goblin Welder", "Mind Stone", "Arcane Signet"
assert all(n in M.CARD_DB for n in (MO, PL, SW, NO, EW, SM, SUN, SOL, WELD, MST, ASG))
assert all(n in LISTA for n in (MO, PL, SW, NO, EW, SM, SUN, SOL, WELD, MST, ASG)), "alguma carta do teste nao esta' na lista do deck"
assert M.T1_MANA_GENERATORS == frozenset({"Sol Ring"}), M.T1_MANA_GENERATORS
assert M.T1_TAPPED_LAND_FIRST is True, "a chave tem de vir ligada por padrao"
assert M.T1_IMPORTANT_SPELLS == frozenset({"Esper Sentinel", "Authority of the Consuls"}) and "Esper Sentinel" not in LISTA and "Authority of the Consuls" not in LISTA
assert M.TAPPED_LAND_FIRST_ENABLED and M.TAPPED_LAND_FIRST_MAX_TURN == 2 and M.TAPPED_LAND_FIRST_SKIP_IF_LOSES_PLAY, "a regra antiga de T1/T2 tem de estar ligada (e' o controle)"
# o que o simulador chama de "virado" (fonte unica: land_enters_tapped)
s0 = M.GameState(rng=random.Random(0), library=[], hand=[], battlefield=[])
assert M.land_enters_tapped(s0, NO) and M.land_enters_tapped(s0, EW) and M.land_enters_tapped(s0, SM) and M.land_enters_tapped(s0, SUN)
assert not M.land_enters_tapped(s0, MO) and not M.land_enters_tapped(s0, PL)

# A) terreno que entra virado x desvirado, no T1
confere("A1 [Mountain, Nomad Outpost, Sol Ring]: Sol Ring e' gerador (importante) e o Mountain paga o {1}: joga o Mountain", joga([MO, NO, SOL])[0], MO)
confere("A1d mesma mao, chave DESLIGADA: a regra antiga tambem joga o Mountain (o Sol Ring e' uma jogada)", joga([MO, NO, SOL], chave=False)[0], MO)
confere("A1c mesma mao, T1_MANA_GENERATORS_IMPORTANT=False (minha decisao desligada): joga o Nomad Outpost (virado)", joga([MO, NO, SOL], T1_MANA_GENERATORS_IMPORTANT=False)[0], NO)
confere("A2 [Mountain, Nomad Outpost, Goblin Welder]: Welder (MV 1) nao e' gerador: joga o Nomad Outpost (virado)", joga([MO, NO, WELD])[0], NO)
confere("A2c mesma mao, chave DESLIGADA (controle de corte): a regra antiga joga o Mountain (o Welder era uma jogada)", joga([MO, NO, WELD], chave=False)[0], MO)
confere("A2d mesma mao, T1_ALL_ONE_DROPS_IMPORTANT=True (sensibilidade): volta a jogar o Mountain = a regra antiga", joga([MO, NO, WELD], T1_ALL_ONE_DROPS_IMPORTANT=True)[0], MO)
confere("A2e mesma mao, T1_IMPORTANT_SPELLS={Goblin Welder} (so' o MECANISMO dos nomes dados pelo usuario, que nao estao na lista): joga o Mountain", joga([MO, NO, WELD], T1_IMPORTANT_SPELLS=frozenset({WELD}))[0], MO)
confere("A3 [Plains, Nomad Outpost, Goblin Welder]: o Plains nao paga o {R} do Welder, nada sai da mao: joga o Nomad Outpost", joga([PL, NO, WELD])[0], NO)
confere("A4 [Mountain, Evolving Wilds, Sol Ring]: Evolving Wilds e' 'funcionalmente virado' (o basico buscado entra virado) e o Mountain paga o Sol Ring: joga o Mountain", joga([MO, EW, SOL])[0], MO)
confere("A4b [Mountain, Evolving Wilds, Goblin Welder]: joga a Evolving Wilds", joga([MO, EW, WELD])[0], EW)
confere("A4c mesma mao, chave DESLIGADA: a regra antiga joga o Mountain", joga([MO, EW, WELD], chave=False)[0], MO)
confere("A5 [Smoldering Marsh, Mountain, Sol Ring] (0 basicos em campo: o Marsh entra virado): joga o Mountain", joga([SM, MO, SOL])[0], MO)
confere("A5b [Smoldering Marsh, Mountain, Goblin Welder]: joga o Smoldering Marsh", joga([SM, MO, WELD])[0], SM)
confere("A5c mesma mao, chave DESLIGADA: joga o Mountain", joga([SM, MO, WELD], chave=False)[0], MO)
confere("A6 [Mountain, Nomad Outpost] sem magia: joga o Nomad Outpost", joga([MO, NO])[0], NO)
confere("A6c mesma mao, chave DESLIGADA: tambem o Nomad Outpost (nada a perder)", joga([MO, NO], chave=False)[0], NO)
confere("A7 [Mountain, Mountain, Nomad Outpost, Sol Ring] (Mountain repetido na mao): joga o Mountain", joga([MO, MO, NO, SOL])[0], MO)
confere("A7b [Mountain, Mountain, Nomad Outpost, Goblin Welder]: joga o Nomad Outpost", joga([MO, MO, NO, WELD])[0], NO)
confere("A8 so' terrenos desvirados [Mountain, Swamp, Sol Ring]: o mesmo com e sem a chave", igual([MO, SW, SOL]), True)
confere("A9 so' terrenos virados [Nomad Outpost, Sunlit Marsh, Sol Ring]: o mesmo com e sem a chave", igual([NO, SUN, SOL]), True)
confere("A10 [Mountain, Nomad Outpost, Mind Stone] (MV 2, nao sai com 1 terreno): joga o Nomad Outpost, igual a regra antiga", (joga([MO, NO, MST])[0], joga([MO, NO, MST], chave=False)[0]), (NO, NO))
confere("A11 [Mountain, Nomad Outpost, Sol Ring, Goblin Welder]: o Sol Ring prende o desvirado: joga o Mountain", joga([MO, NO, SOL, WELD])[0], MO)
confere("A12 [Swamp, Nomad Outpost, Sol Ring]: o Swamp tambem paga o {1} do Sol Ring: joga o Swamp", joga([SW, NO, SOL])[0], SW)

# B) o T2 nao muda (regra antiga intacta); terreno do turno ja' jogado nao entra na politica
confere("B1 T2 [Swamp, Nomad Outpost, Mind Stone] com 1 Mountain em campo: o Mind Stone (MV 2) precisa do 2o terreno desvirado: o mesmo com e sem a chave (joga o Swamp)", igual([SW, NO, MST], turn=2, bf=[MO]), True)
confere("B1b o mesmo T2, o terreno jogado e' o Swamp (a regra antiga de T2 segura o desvirado)", joga([SW, NO, MST], turn=2, bf=[MO])[0], SW)
confere("B2 T2 [Swamp, Nomad Outpost, Goblin Welder] com 1 Mountain em campo: o mesmo com e sem a chave", igual([SW, NO, WELD], turn=2, bf=[MO]), True)
confere("B3 T2 [Mountain, Nomad Outpost, Goblin Welder] com 1 Mountain em campo: o mesmo com e sem a chave", igual([MO, NO, WELD], turn=2, bf=[MO]), True)
nome, sB = joga([MO, NO, WELD], turn=2, bf=[MO])
sB2 = M.GameState(rng=random.Random(0), library=["Mountain"] * 40, hand=[MO, NO, WELD], battlefield=[MO]); sB2.turn = 1; sB2.lands_played_this_turn = 1
M.play_land(sB2)
confere("B4 com o terreno do turno JA' jogado (`lands_played_this_turn` = 1) nada e' jogado, com a chave ligada", (sB2.battlefield, sorted(sB2.hand)), ([MO], sorted([MO, NO, WELD])))

# C) o ensaio nao deixa efeito colateral
rs = random.getstate()
nome, s_on = joga([MO, NO, WELD])
confere("C1 a mao depois da jogada (chave ligada) so' perdeu o terreno jogado: sobram Mountain e Goblin Welder", sorted(s_on.hand), sorted([MO, WELD]))
confere("C2 a biblioteca nao muda (nenhuma compra/busca no ensaio)", len(s_on.library), 40)
confere("C3 o `random` global e' o mesmo depois (o ensaio nao o toca)", random.getstate() == rs, True)
confere("C4 so' o terreno em campo e nenhuma magia conjurada no estado real (o ensaio roda numa copia)", (s_on.battlefield, s_on.mana_spent_this_turn), ([NO], 0))
confere("C5 o Nomad Outpost jogado entra virado no estado real", s_on.tapped_land_this_turn, NO)
confere("C6 contador legado: escolher o virado soma 1 em `tapped_land_first_plays_total` e nada em `..._skipped_...`", (s_on.tapped_land_first_plays_total, s_on.tapped_land_skipped_for_play_total), (1, 0))
nome, s_sol = joga([MO, NO, SOL])
confere("C7 contador legado: ficar com o desvirado por uma magia importante soma 1 em `tapped_land_skipped_for_play_total`", (s_sol.tapped_land_first_plays_total, s_sol.tapped_land_skipped_for_play_total), (0, 1))
nome, s_ew = joga([MO, EW, WELD])
confere("C8 Evolving Wilds jogada no T1: sacrificada na hora (basico buscado entra virado), biblioteca 39 e nenhuma magia conjurada", (len(s_ew.library), EW in s_ew.battlefield, s_ew.mana_spent_this_turn), (39, False, 0))

# D) o diagnostico T1_POLICY_DIAG
d0 = M.T1_POLICY_CHANGES_ANYWHERE
joga([MO, NO, WELD], T1_POLICY_DIAG=True)
confere("D1 T1_POLICY_DIAG conta pelo menos 1 quando a politica difere da regra antiga ([Mountain, Nomad Outpost, Welder])", M.T1_POLICY_CHANGES_ANYWHERE - d0 >= 1, True)
d0 = M.T1_POLICY_CHANGES_ANYWHERE
joga([MO, NO, SOL], T1_POLICY_DIAG=True)
confere("D2 T1_POLICY_DIAG nao conta quando coincidem ([Mountain, Nomad Outpost, Sol Ring])", M.T1_POLICY_CHANGES_ANYWHERE - d0, 0)
d0 = M.T1_POLICY_CHANGES_ANYWHERE
joga([MO, NO, WELD], T1_POLICY_DIAG=True, turn=2, bf=[MO])
confere("D3 T1_POLICY_DIAG nao conta no T2", M.T1_POLICY_CHANGES_ANYWHERE - d0, 0)
d0 = M.T1_POLICY_CHANGES_ANYWHERE
joga([MO, NO, WELD], T1_POLICY_DIAG=True, T1_POLICY_GHOST=True)
confere("D4 com GHOST a politica e' ensaiada e o diagnostico conta, mas o jogo e' o da regra antiga (joga o Mountain)", (M.T1_POLICY_CHANGES_ANYWHERE - d0 >= 1, joga([MO, NO, WELD], T1_POLICY_GHOST=True)[0]), (True, MO))

# E) o ensaio do T1 e' consistente com o da regra antiga (mesma mana gasta) e nao tem efeito colateral, em maos reais
n_estados = n_gasta = n_dif = 0
for sd in range(1, 301):
    rng = random.Random(sd)
    hand, lib, mulls = M.mulligan(rng)
    st = M.GameState(hand=hand, library=lib, mulligans=mulls, rng=rng); st.turn = 1
    antes = (list(st.hand), list(st.battlefield), st.mana_spent_this_turn, st.tapped_land_this_turn, list(st.library))
    for land in dict.fromkeys(n for n in st.hand if n in M.LAND_NAMES):
        cast, gasto = M._t1_dry_run(st, land)
        n_estados += 1
        if gasto > 0:
            n_gasta += 1
        if gasto != M.dry_run_mana_spent(st, land):
            n_dif += 1
    assert antes == (list(st.hand), list(st.battlefield), st.mana_spent_this_turn, st.tapped_land_this_turn, list(st.library)), f"o ensaio mexeu no estado (semente {sd})"
confere(f"E1 `_t1_dry_run` gasta a mesma mana que `dry_run_mana_spent` em {n_estados} (mao, terreno) de 300 maos reais (e em {n_gasta} delas o gasto e' > 0: o teste nao e' vacuo)", (n_dif, n_gasta > 0, n_estados > 0), (0, True, True))


# F) partidas inteiras
def normaliza(o):
    if isinstance(o, set):
        return sorted(normaliza(x) for x in o)
    if isinstance(o, dict):
        return {k: normaliza(v) for k, v in sorted(o.items(), key=lambda kv: str(kv[0]))}
    if isinstance(o, (list, tuple)):
        return [normaliza(x) for x in o]
    return o


def partida(seed, chave, ghost=False, turns=4):
    saved = {k: getattr(M, k) for k in CHAVES}
    M.T1_TAPPED_LAND_FIRST = chave
    M.T1_POLICY_GHOST = ghost
    try:
        r = M.simulate_one(seed, turns=turns)
        return repr(normaliza({k: v for k, v in vars(r).items() if k != "rng"}))   # `rng` fica de fora: o repr dele e' o endereco do objeto
    finally:
        for k, v in saved.items():
            setattr(M, k, v)


N = 200
dif_ghost = [sd for sd in range(1, N + 1) if partida(sd, True, ghost=True) != partida(sd, False, ghost=True)]
confere(f"F1 {N} partidas de 4 turnos, chave LIGADA + T1_POLICY_GHOST == chave DESLIGADA + GHOST (o ensaio a seco nao tem efeito colateral): sementes divergentes", len(dif_ghost), 0)
dif = [sd for sd in range(1, N + 1) if partida(sd, True) != partida(sd, False)]
confere(f"F2 as mesmas {N} partidas, chave LIGADA x DESLIGADA (sem GHOST): a chave muda o jogo em pelo menos 1 partida (so' o numero > 0 importa: {len(dif)} de {N})", len(dif) > 0, True)
fs = [partida(sd, True, turns=6) for sd in range(1, 41)]
confere("F3 40 partidas de 6 turnos com a chave ligada rodam sem excecao", len(fs), 40)

print(f"\n{n_ok} OK, {len(falhas)} FALHA" + (": " + "; ".join(falhas) if falhas else ""))
sys.exit(1 if falhas else 0)
