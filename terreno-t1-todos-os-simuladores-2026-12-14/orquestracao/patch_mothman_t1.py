import re, sys
P = "/home/user/MTG-Code/wise-mothman-sultai/mothman_goldfish_v1.py"
s = open(P, encoding="utf-8").read()

# 1) chaves, logo depois da linha de PLAZA_ENABLES_COMMANDER
ancora_chaves = s[s.index("PLAZA_ENABLES_COMMANDER = True"):]
ancora_chaves = ancora_chaves[:ancora_chaves.index("\n") + 1]
assert s.count(ancora_chaves) == 1
BLOCO = '''
# ---------------------------------------------------------------------------
# Regra 23 (`references/user-standing-rules.md`): politica do terreno do T1. Pedido literal do usuario (2026-12-11, simulador do Tam): "Quero que o terreno no T1 seja sempre tapped a nao ser que nao
# haja deste tipo (triomas, etc), no simulador. Se houver um terreno que entra desvirado e uma magia importante para o T1 (ex: Esper Sentinel, Authority of the consuls, etc), isso tb e' prioridade.
# Caso contrario, sempre jogue um terreno virado no T1 para permitir jogar cartas melhores no T2 (especialmente geradores de mana, sejam criartuas, artefatos ou o que for!)." Estendida a este simulador em
# 2026-12-14 (pedido do usuario: "Sim, sempre"). Chaves (todas as `T1_*` desligadas = o comportamento anterior, bit a bit):
#   T1_TAPPED_LAND_FIRST (padrao ligada): no T1, havendo na mao/cemiterio terreno que NAO da' mana neste turno (entra virado, ou FETCH que busca terreno virado: o que conta e' o mana medido no ensaio a seco) e terreno
#     que da' mana, joga o primeiro, SALVO se um terreno que da' mana faz sair da mao uma magia IMPORTANTE que o virado nao faz sair: ai' joga esse. Sem os dois tipos na mao, o comportamento de sempre.
#   T1_IMPORTANT_SPELLS: os dois nomes que o usuario deu (so' conta se a lista os tiver; nenhum esta' na lista deste deck).
#   T1_MANA_GENERATORS / T1_MANA_GENERATORS_IMPORTANT: DECISAO MINHA, nao dele: os geradores de mana (permanente nao-terreno de MV <= 1 com `{T}: Add` reutilizavel; lista derivada do oraculo por
#     `terreno-t1-todos-os-simuladores-2026-12-14/orquestracao/gera_geradores_t1.py`) contam como "magia importante do T1", porque o objetivo declarado e' o T2 forte "especialmente geradores de mana".
#   T1_ALL_ONE_DROPS_IMPORTANT (desligada): sensibilidade, qualquer magia nao-terreno que o terreno desvirado faca sair da mao conta.
#   T1_POLICY_GHOST / T1_POLICY_DIAG: so' validacao (GHOST = roda os ensaios e ignora o resultado, deve dar o mesmo que a chave desligada; DIAG = conta em T1_POLICY_CHANGES_ANYWHERE as escolhas em que a politica nova
#     difere da anterior, inclusive em copias de ensaio a seco). Nao mudam o jogo.
# Nao muda o T2 (a regra de T2 deste simulador e' a de 2026-10-05, `tapped_first_pick` por `count_castable`).
T1_TAPPED_LAND_FIRST = True
T1_IMPORTANT_SPELLS = frozenset({"Esper Sentinel", "Authority of the Consuls"})
T1_MANA_GENERATORS = frozenset(('Sol Ring',))
T1_MANA_GENERATORS_IMPORTANT = True
T1_ALL_ONE_DROPS_IMPORTANT = False
T1_POLICY_GHOST = False
T1_POLICY_DIAG = False
T1_POLICY_CHANGES_ANYWHERE = 0
_T1_FORCED = None   # terreno imposto ao 1o `play_land_phase` do ensaio a seco
_T1_BUSY = False    # trava de recursao: o ensaio chama `play_land_phase` de novo
'''
s = s.replace(ancora_chaves, ancora_chaves + BLOCO, 1)

# 2) funcoes, antes de play_land_phase
ancora_fn = "def play_land_phase(state: GameState):\n"
assert s.count(ancora_fn) == 1
FUNCOES = '''def _t1_important(name: str) -> bool:
    """T1_TAPPED_LAND_FIRST: o que conta como 'magia importante do T1' (ver as chaves T1_* no topo do bloco)."""
    if "land" in CARD_DB[name].types:
        return False
    if T1_ALL_ONE_DROPS_IMPORTANT:
        return True
    if name in T1_IMPORTANT_SPELLS:
        return True
    return T1_MANA_GENERATORS_IMPORTANT and name in T1_MANA_GENERATORS


def _t1_dry_run(state: GameState, land: str):
    """Ensaio a seco do T1 com `land` como o terreno jogado: (Counter do que SAIU da mao no resto da fase pre-combate, mana disponivel logo depois de o terreno entrar, ja' com a fetch quebrada).
    Copia profunda; `random` global restaurado; nao muta `state`."""
    global _T1_FORCED, _T1_BUSY
    saved = random.getstate()
    sim = copy.deepcopy(state)
    mao0 = collections.Counter(sim.hand)
    _T1_FORCED, _T1_BUSY = land, True
    try:
        play_land_phase(sim)
        mana_depois = available_mana(sim)
        for _ in range(12):
            if sim.game_over:
                break
            fp = _fingerprint(sim)
            cast_loop(sim, "main1")
            play_land_phase(sim)
            use_spare_mana(sim, "main1")
            if _fingerprint(sim) == fp:
                break
    finally:
        _T1_FORCED, _T1_BUSY = None, False
        random.setstate(saved)
    return mao0 - collections.Counter(sim.hand), mana_depois


def _t1_land_pick(state: GameState, cands: list, default: str) -> str:
    """T1_TAPPED_LAND_FIRST. Ensaio a seco para CADA terreno distinto (mao + cemiterio): o que sai da mao e o mana que o terreno da' neste turno (0 = entra virado, ou fetch que busca terreno virado).
    Sem terreno de cada tipo, `default` (o que o simulador jogaria sem esta politica)."""
    global T1_POLICY_CHANGES_ANYWHERE
    cand = list(dict.fromkeys(cands))
    if len(cand) < 2:
        pick = default
    else:
        info = {n: _t1_dry_run(state, n) for n in cand}
        tapped = [n for n in cand if info[n][1] == 0]
        untapped = [n for n in cand if info[n][1] > 0]
        if T1_POLICY_GHOST or not tapped or not untapped:
            pick = default
        else:
            base = info[tapped[0]][0]
            ok = [n for n in untapped if any(_t1_important(c) for c in (info[n][0] - base).elements())]
            if ok:
                state.tapped_land_skipped_for_play_total += 1
                pick = ok[0]
            else:
                state.tapped_land_first_plays_total += 1
                pick = tapped[0]
    if T1_POLICY_DIAG and not _T1_BUSY and pick != default:
        T1_POLICY_CHANGES_ANYWHERE += 1
    return pick


'''
s = s.replace(ancora_fn, FUNCOES + ancora_fn, 1)

# 3) uso em play_land_phase
velho = '''        if pick is None:
            pick = max(cands, key=lambda c: (land_play_score(state, c), c))
        if PLAZA_ENABLES_COMMANDER:
'''
assert s.count(velho) == 1
novo = '''        if pick is None:
            pick = max(cands, key=lambda c: (land_play_score(state, c), c))
        forcado = _T1_FORCED is not None and _T1_FORCED in cands
        if forcado:
            pick = _T1_FORCED                                  # ensaio a seco do T1: o terreno imposto, so' na 1a jogada de terreno do ensaio
        elif T1_TAPPED_LAND_FIRST and state.turn == 1 and not _T1_BUSY:
            pick = _t1_land_pick(state, cands, pick)
        if PLAZA_ENABLES_COMMANDER and not forcado:
'''
s = s.replace(velho, novo, 1)
open(P, "w", encoding="utf-8").write(s)
print("ok")
