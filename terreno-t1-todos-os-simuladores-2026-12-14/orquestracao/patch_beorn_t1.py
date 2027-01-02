"""Politica do T1 (Regra 23 estendida, 2026-12-14) ESCRITA A MAO no simulador do Beorn (`beorn_goldfish_v1.py`): ele nao tem `tapped_first_pick` (a escolha do terreno e' `choose_land_to_play`,
prioridade fixa Forest > Bala Ged > Yavimaya > ...), entao o patcher generico (`aplica_politica_t1.py`) nao se aplica. Cada substituicao tem de casar EXATAMENTE uma vez.
Uso (da raiz do repositorio): python3 -I terreno-t1-todos-os-simuladores-2026-12-14/orquestracao/patch_beorn_t1.py [--dry]"""
import json, os, sys
RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ARQ = os.path.join(RAIZ, "beorn-fierce", "beorn_goldfish_v1.py")
GER = json.load(open(os.path.join(RAIZ, "terreno-t1-todos-os-simuladores-2026-12-14", "resumos", "geradores_t1.json"), encoding="utf-8"))
geradores = tuple(sorted(GER["beorn-fierce"]["geradores"]))

BLOCO = '''# ---------------------------------------------------------------------------
# Regra 23 (`references/user-standing-rules.md`): politica do terreno do T1. Pedido literal do usuario (2026-12-11, simulador do Tam): "Quero que o terreno no T1 seja sempre tapped a nao ser que nao
# haja deste tipo (triomas, etc), no simulador. Se houver um terreno que entra desvirado e uma magia importante para o T1 (ex: Esper Sentinel, Authority of the consuls, etc), isso tb e' prioridade.
# Caso contrario, sempre jogue um terreno virado no T1 para permitir jogar cartas melhores no T2 (especialmente geradores de mana, sejam criartuas, artefatos ou o que for!)." Estendida a este simulador em
# 2026-12-14 (pedido do usuario: "Sim, sempre"). ESCRITA A MAO: este simulador nao tem `tapped_first_pick`; `choose_land_to_play` (prioridade fixa) segue sendo o padrao e a politica so' o substitui no T1.
# Chaves (todas as `T1_*` desligadas = o comportamento anterior, bit a bit):
#   T1_TAPPED_LAND_FIRST (padrao ligada): no T1, havendo na mao terreno que NAO da' mana neste turno (medido por um ENSAIO A SECO do resto da fase pre-combate) e terreno que da' mana, joga o primeiro, SALVO se um
#     terreno que da' mana faz sair da mao uma magia IMPORTANTE que o virado nao faz sair: ai' joga esse (o padrao `choose_land_to_play`, se ele estiver entre eles). Sem os dois tipos na mao, o padrao de sempre.
#   T1_IMPORTANT_SPELLS: os dois nomes que o usuario deu (so' conta se a lista os tiver).
#   T1_MANA_GENERATORS / T1_MANA_GENERATORS_IMPORTANT: DECISAO MINHA, nao dele: os geradores de mana (permanente nao-terreno de MV <= 1 com `{T}: Add` reutilizavel; lista derivada do oraculo por
#     `terreno-t1-todos-os-simuladores-2026-12-14/orquestracao/gera_geradores_t1.py`) contam como "magia importante do T1", porque o objetivo declarado e' o T2 forte "especialmente geradores de mana".
#   T1_ALL_ONE_DROPS_IMPORTANT (desligada): sensibilidade, qualquer magia nao-terreno que o terreno desvirado faca sair da mao conta.
#   T1_POLICY_GHOST (desligada): so' validacao, roda os ensaios e ignora o resultado (ligada + GHOST == desligada prova que o ensaio nao tem efeito colateral).
#   T1_POLICY_DIAG (desligada): so' validacao, conta em T1_POLICY_CHANGES_ANYWHERE as escolhas em que a politica difere do padrao (inclusive em copias de ensaio a seco); nao muda o jogo.
# Nao muda o T2 (este simulador nunca teve regra de T2).
T1_TAPPED_LAND_FIRST = True
T1_IMPORTANT_SPELLS = frozenset({"Esper Sentinel", "Authority of the Consuls"})
T1_MANA_GENERATORS = frozenset(%(geradores)s)
T1_MANA_GENERATORS_IMPORTANT = True
T1_ALL_ONE_DROPS_IMPORTANT = False
T1_POLICY_GHOST = False
T1_POLICY_DIAG = False
T1_POLICY_CHANGES_ANYWHERE = 0
_T1_FORCED = None   # terreno imposto a play_land durante o ensaio a seco
_T1_BUSY = False    # trava de recursao: o ensaio chama play_land de novo


def _t1_important(name: str) -> bool:
    """T1_TAPPED_LAND_FIRST: o que conta como 'magia importante do T1' (ver as chaves T1_* acima)."""
    if is_land(name):
        return False
    if T1_ALL_ONE_DROPS_IMPORTANT:
        return True
    if name in T1_IMPORTANT_SPELLS:
        return True
    return T1_MANA_GENERATORS_IMPORTANT and name in T1_MANA_GENERATORS


def _t1_dry_run(state: GameState, land: str):
    """Ensaio a seco (copia profunda; `random` global restaurado; nada muda em `state`): joga `land` e roda o resto da fase pre-combate (`try_use_own_interaction`, `main_phase`). Devolve (cartas que SAIRAM da mao
    sem contar o terreno, mana que o terreno recem-jogado da' neste turno: 0 = entra virado)."""
    global _T1_FORCED, _T1_BUSY
    saved = random.getstate()
    sim = copy.deepcopy(state)
    ficam = Counter(sim.hand)
    ficam[land] -= 1
    _T1_FORCED, _T1_BUSY = land, True
    try:
        play_land(sim, [])
        mana_depois = total_mana(sim)
        try_use_own_interaction(sim, [])
        main_phase(sim, [])
    finally:
        _T1_FORCED, _T1_BUSY = None, False
        random.setstate(saved)
    return ficam - Counter(sim.hand), mana_depois


def _t1_land_pick(state: GameState, default: str) -> str:
    """T1_TAPPED_LAND_FIRST: o terreno do T1. `default` = o que `choose_land_to_play` jogaria."""
    global T1_POLICY_CHANGES_ANYWHERE
    cand = list(dict.fromkeys(c for c in state.hand if is_land(c)))
    pick = default
    if len(cand) >= 2:
        info = {n: _t1_dry_run(state, n) for n in cand}
        tapped = [n for n in cand if info[n][1] == 0]
        untapped = [n for n in cand if info[n][1] > 0]
        if not T1_POLICY_GHOST and tapped and untapped:
            base = info[tapped[0]][0]
            ok = [n for n in untapped if any(_t1_important(c) for c in (info[n][0] - base).elements())]
            if ok:
                pick = default if default in ok else ok[0]
            else:
                pick = tapped[0]
    if T1_POLICY_DIAG and not _T1_BUSY and pick != default:
        T1_POLICY_CHANGES_ANYWHERE += 1
    return pick


'''

VELHO_PLAY = '''def play_land(state: GameState, log: List[Dict]):
    card = choose_land_to_play(state)
    if card:
        state.hand.remove(card)
'''
NOVO_PLAY = '''def play_land(state: GameState, log: List[Dict]):
    global _T1_FORCED
    card = choose_land_to_play(state)
    if card:
        if _T1_FORCED is not None and _T1_FORCED in state.hand:
            card = _T1_FORCED                  # T1_TAPPED_LAND_FIRST: terreno imposto pelo ensaio a seco
            _T1_FORCED = None
        elif T1_TAPPED_LAND_FIRST and state.turn == 1 and not _T1_BUSY and not state.land_played:
            card = _t1_land_pick(state, card)
        state.hand.remove(card)
'''


def unico(s, velho, novo, rot):
    n = s.count(velho)
    assert n == 1, f"{rot}: casa {n} vezes (esperava 1)"
    return s.replace(velho, novo)


s = open(ARQ, encoding="utf-8").read()
assert "T1_TAPPED_LAND_FIRST" not in s, "ja aplicado"
s = unico(s, VELHO_PLAY, BLOCO % dict(geradores=repr(geradores)) + NOVO_PLAY, "play_land")
if "--dry" not in sys.argv:
    open(ARQ, "w", encoding="utf-8").write(s)
print("ok", len(s))
