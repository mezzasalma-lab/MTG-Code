"""Testes dirigidos da politica do T1 (Regra 23 estendida a este simulador em 2026-12-14; CLAUDE.md Regras #1 e #10) no Kutzil (`kutzil_goldfish_v1.py`).
Cada caso monta uma mao e uma biblioteca minimas, poe `state.turn` no turno testado e chama `play_land` de verdade (nao a funcao de politica isolada). Cada caso roda COM a chave e SEM a chave
(controle de corte: a chave desligada tem de dar a jogada antiga). Saida: uma linha por teste, `OK`/`FALHA`; codigo de saida != 0 se algum falha.
Neste simulador a UNICA fetch (Windswept Heath) e' quebrada em `try_windswept_heath`, no inicio do `main_phase`, e nao em `play_land`: por isso `play_land` deixa a fetch em campo (`['Windswept Heath']`) e o ensaio a seco
quebra a fetch ANTES de medir o mana do terreno jogado (a fetch buscando terreno virado conta 0). Terrenos que entram virados no T1 (`land_enters_tapped`): Abandoned Air Temple e Ba Sing Se (sem basico em campo),
Canopy Vista (battleland, menos de 2 terrenos), Overgrown Farmland (slow land), Sunpetal Grove (check land sem Forest/Plains), Field of the Dead e Mosswort Bridge (etb_tapped). MDFC de terreno ficam fora da politica.
Uso: python3 -I testes_dirigidos.py   (de qualquer pasta)"""
import importlib.util, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
os.chdir(DECK)


def carrega(arq, nome):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(DECK, arq))
    m = importlib.util.module_from_spec(spec); sys.modules[nome] = m; spec.loader.exec_module(m)
    return m


M = carrega("kutzil_goldfish_v1.py", "ku_t1")
falhas = []; n_ok = 0
CHAVES = ("T1_TAPPED_LAND_FIRST", "T1_MANA_GENERATORS_IMPORTANT", "T1_ALL_ONE_DROPS_IMPORTANT", "T1_IMPORTANT_SPELLS")


def joga(hand, lib=None, chave=True, turn=1, bf=None, **flags):
    saved = {k: getattr(M, k) for k in CHAVES}
    M.T1_TAPPED_LAND_FIRST = chave
    for k, v in flags.items():
        setattr(M, k, v)
    try:
        s = M.GameState(hand=list(hand), library=list(lib if lib is not None else ["Forest"] * 20), mulligans=0)
        for n in (bf or []):
            s.battlefield.append(M.mk_perm(s, n))
        s.turn = turn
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
LLA, ESP, SCALES, MASC, SW = "Llanowar Elves", "Esper Sentinel", "Hardened Scales", "District Mascot", "Swords to Plowshares"
assert all(n in M.CARD_DB for n in ("Forest", "Plains", "Abandoned Air Temple", "Canopy Vista", "Sunpetal Grove", "Temple Garden", "Windswept Heath", LLA, ESP, SCALES, MASC, SW, "Sol Ring"))
assert all(n in set(M.BASE_LIBRARY) for n in ("Abandoned Air Temple", "Canopy Vista", "Windswept Heath", LLA, ESP, SCALES, MASC, "Sol Ring")), "as cartas dos testes estao na lista"
assert M.T1_MANA_GENERATORS == frozenset({"Avacyn's Pilgrim", "Birds of Paradise", "Delighted Halfling", "Fyndhorn Elves", "Llanowar Elves", "Sol Ring"}), M.T1_MANA_GENERATORS
assert M.T1_IMPORTANT_SPELLS == frozenset({"Esper Sentinel", "Authority of the Consuls"}) and "Esper Sentinel" in set(M.BASE_LIBRARY) and "Authority of the Consuls" not in set(M.BASE_LIBRARY)
assert M.T1_TAPPED_LAND_FIRST is True, "a chave tem de vir ligada por padrao"
FO = ["Forest"] * 20
CV = ["Canopy Vista"] * 20
TG = ["Temple Garden"] * 20
AIR = "Abandoned Air Temple"

# A) terreno que entra virado x desvirado
confere("A1 [Forest, Abandoned Air Temple, Llanowar Elves]: Llanowar e' gerador de mana (importante) e o Forest o libera; o Temple entra virado (sem basico em campo): joga o Forest", joga(["Forest", AIR, LLA])[0], ["Forest"])
confere("A1c mesma mao, T1_MANA_GENERATORS_IMPORTANT=False (minha decisao desligada): joga o Abandoned Air Temple", joga(["Forest", AIR, LLA], T1_MANA_GENERATORS_IMPORTANT=False)[0], [AIR])
confere("A2 [Forest, Abandoned Air Temple, Hardened Scales]: Hardened Scales (MV 1) NAO e' gerador: joga o Abandoned Air Temple (entra virado)", joga(["Forest", AIR, SCALES])[0], [AIR])
confere("A2c mesma mao, chave DESLIGADA (controle de corte): a regra antiga ve MV 1 saindo da mao com o Forest e joga o Forest", joga(["Forest", AIR, SCALES], chave=False)[0], ["Forest"])
confere("A2d mesma mao, T1_ALL_ONE_DROPS_IMPORTANT=True (sensibilidade): volta a jogar o Forest = a regra antiga", joga(["Forest", AIR, SCALES], T1_ALL_ONE_DROPS_IMPORTANT=True)[0], ["Forest"])
confere("A2e mesma mao, T1_IMPORTANT_SPELLS={Hardened Scales} (so' o MECANISMO do nome dado pelo usuario): joga o Forest", joga(["Forest", AIR, SCALES], T1_IMPORTANT_SPELLS=frozenset({SCALES}))[0], ["Forest"])
confere("A3 [Plains, Abandoned Air Temple, Esper Sentinel]: Esper Sentinel e' um dos DOIS nomes dados pelo usuario (esta' na lista) e o Plains o libera: joga o Plains", joga(["Plains", AIR, ESP])[0], ["Plains"])
confere("A3c mesma mao, T1_IMPORTANT_SPELLS vazio (o nome do usuario desligado): joga o Abandoned Air Temple", joga(["Plains", AIR, ESP], T1_IMPORTANT_SPELLS=frozenset())[0], [AIR])
confere("A4 [Forest, Canopy Vista, Hardened Scales]: Canopy Vista (battleland) entra virada com menos de 2 terrenos: joga a Canopy Vista", joga(["Forest", "Canopy Vista", SCALES])[0], ["Canopy Vista"])
confere("A4c mesma mao, chave DESLIGADA: joga o Forest", joga(["Forest", "Canopy Vista", SCALES], chave=False)[0], ["Forest"])
confere("A5 [Forest, Sunpetal Grove, Hardened Scales]: Sunpetal Grove (check land) entra virada sem Forest/Plains em campo: joga a Grove", joga(["Forest", "Sunpetal Grove", SCALES])[0], ["Sunpetal Grove"])
confere("A6 [Forest, Temple Garden, Hardened Scales]: nenhum entra virado (shock paga 2 de vida, convencao do simulador): o mesmo com e sem a chave", joga(["Forest", "Temple Garden", SCALES])[0] == joga(["Forest", "Temple Garden", SCALES], chave=False)[0], True)
confere("A7 [Forest, Abandoned Air Temple] sem magia nenhuma: joga o Abandoned Air Temple", joga(["Forest", AIR])[0], [AIR])
confere("A8 so' terrenos desvirados [Forest, Plains]: o mesmo com e sem a chave", joga(["Forest", "Plains"])[0] == joga(["Forest", "Plains"], chave=False)[0], True)
confere("A9 [Forest, Abandoned Air Temple, Swords to Plowshares]: interacao de MV 1 nao e' importante: joga o Abandoned Air Temple", joga(["Forest", AIR, SW])[0], [AIR])
confere("A10 [Forest, Abandoned Air Temple, Sol Ring]: Sol Ring e' gerador (importante) e o Forest o libera: joga o Forest", joga(["Forest", AIR, "Sol Ring"])[0], ["Forest"])

# B) fetch (Windswept Heath): quebrada em `try_windswept_heath`; o ensaio quebra antes de medir o mana
confere("B1 [Windswept Heath, Abandoned Air Temple, Llanowar Elves] (biblioteca de Temple Garden): a fetch busca Temple Garden (desvirado, mana 1) e libera o Llanowar: joga a fetch", joga(["Windswept Heath", AIR, LLA], lib=TG)[0], ["Windswept Heath"])
confere("B1c mesma mao, T1_MANA_GENERATORS_IMPORTANT=False: o Llanowar nao e' importante e a fetch (mana 1) nao e' virada: joga o Abandoned Air Temple", joga(["Windswept Heath", AIR, LLA], lib=TG, T1_MANA_GENERATORS_IMPORTANT=False)[0], [AIR])
confere("B2 [Windswept Heath, Forest, Llanowar Elves] com biblioteca SO' de Canopy Vista: a fetch so' acha a Vista (entra virada, mana medido 0) e o Forest libera o Llanowar: joga o Forest", joga(["Windswept Heath", "Forest", LLA], lib=CV)[0], ["Forest"])
confere("B3 [Windswept Heath, Forest, Hardened Scales] com biblioteca so' de Canopy Vista: a fetch e' o terreno virado (mana 0) e Hardened Scales nao e' importante: joga a fetch (entrega a Vista virada)", joga(["Windswept Heath", "Forest", SCALES], lib=CV)[0], ["Windswept Heath"])
confere("B3c mesma mao e biblioteca, chave DESLIGADA (controle de corte): a regra antiga nao enxerga que a fetch busca terreno virado e joga o Forest", joga(["Windswept Heath", "Forest", SCALES], lib=CV, chave=False)[0], ["Forest"])
confere("B4 [Windswept Heath, Forest, Hardened Scales] (biblioteca de Temple Garden): fetch e Forest dao mana, nenhum e' virado: o mesmo com e sem a chave", joga(["Windswept Heath", "Forest", SCALES], lib=TG)[0] == joga(["Windswept Heath", "Forest", SCALES], lib=TG, chave=False)[0], True)
confere("B5 [Windswept Heath, Abandoned Air Temple, Hardened Scales] (biblioteca de Temple Garden): o Temple entra virado e a fetch da' mana: a regra nova joga o Temple (Scales nao e' importante)", joga(["Windswept Heath", AIR, SCALES], lib=TG)[0], [AIR])
confere("B5c mesma mao, chave DESLIGADA: a regra antiga joga a fetch (MV 1 sai da mao)", joga(["Windswept Heath", AIR, SCALES], lib=TG, chave=False)[0], ["Windswept Heath"])

# C) MDFC de terreno fica fora da politica; T2 e T3 nao mudam
confere("C1 [Kabira Takedown // Kabira Plateau, Forest, Hardened Scales]: MDFC fica fora da lista de `tapped_first_pick` (decisao a parte): o mesmo com e sem a chave", joga(["Kabira Takedown // Kabira Plateau", "Forest", SCALES])[0] == joga(["Kabira Takedown // Kabira Plateau", "Forest", SCALES], chave=False)[0], True)
confere("C2 T2 [Forest, Abandoned Air Temple, Hardened Scales] com 1 Plains em campo: a regra de T2 e' a de 2026-10-05, o mesmo com e sem a chave", joga(["Forest", AIR, SCALES], turn=2, bf=["Plains"])[0] == joga(["Forest", AIR, SCALES], turn=2, bf=["Plains"], chave=False)[0], True)
confere("C3 T3 [Forest, Abandoned Air Temple, Hardened Scales] com 2 terrenos em campo: o mesmo com e sem a chave", joga(["Forest", AIR, SCALES], turn=3, bf=["Plains", "Plains"])[0] == joga(["Forest", AIR, SCALES], turn=3, bf=["Plains", "Plains"], chave=False)[0], True)

# D) o ensaio nao deixa efeito colateral
s_on = joga(["Forest", AIR, SCALES])[1]
confere("D1 a mao depois da jogada (chave ligada) so' perdeu o terreno jogado: sobram Forest e Hardened Scales", sorted(s_on.hand), sorted(["Forest", SCALES]))
confere("D2 a biblioteca nao muda (nenhuma compra/busca no ensaio)", len(s_on.library), 20)
s_f = joga(["Windswept Heath", "Forest", SCALES], lib=CV)[1]
confere("D3 com a fetch escolhida, ela segue em campo depois do `play_land` (quem a quebra e' o `main_phase`) e a biblioteca tem os 20 terrenos (o ensaio quebrou so' a copia)", (len(s_f.library), s_f.fetches_cracked_total), (20, 0))

print(f"\n{n_ok} OK, {len(falhas)} FALHA(S)")
for f in falhas:
    print("FALHOU:", f)
sys.exit(1 if falhas else 0)
