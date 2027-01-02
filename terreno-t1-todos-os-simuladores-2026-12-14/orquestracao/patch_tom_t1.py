"""Politica do T1 (Regra 23 estendida, 2026-12-14) ESCRITA A MAO no simulador do Tom Bombadil (`tom_goldfish_v1.py`): ele nao tem `tapped_first_pick`; a escolha do terreno e' `play_land`
(`max(lands, key=land_option_score)`: gasto possivel no turno, cores que faltam, Urza's Saga, prefere VIRADO no empate), entao o patcher generico (`aplica_politica_t1.py`) nao se aplica.
Cada substituicao tem de casar EXATAMENTE uma vez.
Uso (da raiz do repositorio): python3 -I terreno-t1-todos-os-simuladores-2026-12-14/orquestracao/patch_tom_t1.py [--dry]"""
import json, os, sys
RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ARQ = os.path.join(RAIZ, "tom-bombadil-wubrg", "tom_goldfish_v1.py")
GER = json.load(open(os.path.join(RAIZ, "terreno-t1-todos-os-simuladores-2026-12-14", "resumos", "geradores_t1.json"), encoding="utf-8"))
geradores = tuple(sorted(GER["tom-bombadil-wubrg"]["geradores"]))

BLOCO = '''# ---------------------------------------------------------------------------
# Regra 23 (`references/user-standing-rules.md`): politica do terreno do T1. Pedido literal do usuario (2026-12-11, simulador do Tam): "Quero que o terreno no T1 seja sempre tapped a nao ser que nao
# haja deste tipo (triomas, etc), no simulador. Se houver um terreno que entra desvirado e uma magia importante para o T1 (ex: Esper Sentinel, Authority of the consuls, etc), isso tb e' prioridade.
# Caso contrario, sempre jogue um terreno virado no T1 para permitir jogar cartas melhores no T2 (especialmente geradores de mana, sejam criartuas, artefatos ou o que for!)." Estendida a este simulador em
# 2026-12-14 (pedido do usuario: "Sim, sempre"). ESCRITA A MAO: este simulador nao tem `tapped_first_pick`; `play_land` (`max(lands, key=land_option_score)`) segue sendo o padrao e a politica so' o substitui no T1.
# Chaves (todas as `T1_*` desligadas = o comportamento anterior, bit a bit):
#   T1_TAPPED_LAND_FIRST (padrao ligada): no T1, havendo na mao terreno que NAO da' mana neste turno (medido por um ENSAIO A SECO do resto da fase pre-combate, com a FETCH contada pelo terreno que ela de
#     fato busca: fetch -> triome e' "virado") e terreno que da' mana, joga um dos virados, SALVO se um terreno que da' mana faz sair da mao uma magia IMPORTANTE que o virado nao faz sair: ai' joga esse.
#     Entre os virados (e entre os desvirados que liberam magia importante) vale a pontuacao de sempre, `land_option_score` (cores que faltam). Sem os dois tipos na mao, o padrao de sempre.
#   T1_IMPORTANT_SPELLS: os dois nomes que o usuario deu (so' conta se a lista os tiver; nao tem).
#   T1_MANA_GENERATORS / T1_MANA_GENERATORS_IMPORTANT: DECISAO MINHA, nao dele: os geradores de mana (permanente nao-terreno de MV <= 1 com `{T}: Add` reutilizavel; lista derivada do oraculo por
#     `terreno-t1-todos-os-simuladores-2026-12-14/orquestracao/gera_geradores_t1.py`) contam como "magia importante do T1", porque o objetivo declarado e' o T2 forte "especialmente geradores de mana".
#     Utopia Sprawl (MV 1, Aura que da' mana extra, sem `{T}: Add` proprio) e' CASO DE FRONTEIRA: fora por esse criterio, medida a parte pela variante `T1_com_utopia_sprawl`.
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
    if name in LAND_NAMES:
        return False
    if T1_ALL_ONE_DROPS_IMPORTANT:
        return True
    if name in T1_IMPORTANT_SPELLS:
        return True
    return T1_MANA_GENERATORS_IMPORTANT and name in T1_MANA_GENERATORS


def _t1_dry_run(state: GameState, land: str):
    """Ensaio a seco (copia profunda; `random` global restaurado; nada muda em `state`): joga `land` e roda o resto da fase pre-combate NA ORDEM DE `run_turn` (comandante, `try_cast_loop`, Satsuki,
    Goldberry, Kiki, Nesting Grounds, suspend, `try_cast_loop`). Devolve (cartas que SAIRAM da mao sem contar o terreno, mana que o terreno recem-jogado da' neste turno: 0 = entra virado, ou
    entra desvirado mas nao da' mana, ou e' fetch cujo alvo entra virado)."""
    global _T1_FORCED, _T1_BUSY
    saved = random.getstate()
    sim = copy.deepcopy(state)
    ficam = Counter(sim.hand)
    ficam[land] -= 1
    _T1_FORCED, _T1_BUSY = land, True
    try:
        play_land(sim, [])
        mana_depois = total_mana(sim)
        try_cast_commander(sim, [])
        try_cast_loop(sim, [])
        try_satsuki(sim, [])
        try_goldberry(sim, [])
        try_reflection_kiki(sim, [])
        try_force_final_chapter(sim, [])
        try_nesting_grounds(sim, [])
        try_suspend_resurgent(sim, [])
        try_clockspinning_suspend(sim, [])
        try_cast_loop(sim, [])
        saiu = ficam - Counter(sim.hand)
        if sim.commander_in_play and not state.commander_in_play:
            saiu[COMMANDER] += 1     # o comandante sai da zona de comando, nao da mao (classe (k) da Regra #10)
    finally:
        _T1_FORCED, _T1_BUSY = None, False
        random.setstate(saved)
    return saiu, mana_depois


def _t1_land_pick(state: GameState, default: str) -> str:
    """T1_TAPPED_LAND_FIRST: o terreno do T1. `default` = o que `play_land` jogaria (`max(land_option_score)`)."""
    global T1_POLICY_CHANGES_ANYWHERE
    cand = [n for n in dict.fromkeys(c for c in state.hand if c in LAND_NAMES)
            if not (n in FETCHES and fetch_target(state, n) is None)]   # fetch sem alvo na biblioteca nao e' jogada de terreno
    pick = default
    if len(cand) >= 2:
        info = {n: _t1_dry_run(state, n) for n in cand}
        tapped = [n for n in cand if info[n][1] == 0]
        untapped = [n for n in cand if info[n][1] > 0]
        if not T1_POLICY_GHOST and tapped and untapped:
            melhor_virado = max(tapped, key=lambda n: land_option_score(state, n))
            base = info[melhor_virado][0]
            ok = [n for n in untapped if any(_t1_important(c) for c in (info[n][0] - base).elements())]
            if ok:
                pick = default if default in ok else max(ok, key=lambda n: land_option_score(state, n))
            else:
                pick = melhor_virado
    if T1_POLICY_DIAG and not _T1_BUSY and pick != default:
        T1_POLICY_CHANGES_ANYWHERE += 1
    return pick


'''

VELHO_IMPORT = '''import json
import random
import statistics
from dataclasses import dataclass, field
from typing import Optional
'''
NOVO_IMPORT = '''import copy
import json
import random
import statistics
from collections import Counter
from dataclasses import dataclass, field
from typing import Optional
'''

VELHO_PLAY = '''    lands = [c for c in state.hand if c in LAND_NAMES]
    if not lands:
        return
    pick = max(lands, key=lambda n: land_option_score(state, n))
    state.hand.remove(pick)
'''
NOVO_PLAY = '''    lands = [c for c in state.hand if c in LAND_NAMES]
    if not lands:
        return
    pick = max(lands, key=lambda n: land_option_score(state, n))
    if _T1_FORCED is not None and _T1_FORCED in lands:
        pick = _T1_FORCED                      # T1_TAPPED_LAND_FIRST: terreno imposto pelo ensaio a seco
    elif T1_TAPPED_LAND_FIRST and state.turn == 1 and not _T1_BUSY:
        pick = _t1_land_pick(state, pick)
    state.hand.remove(pick)
'''
VELHO_DEF = '''def play_land(state: GameState, log: list):
    if state.lands_played_this_turn >= 1:
'''


def unico(s, velho, novo, rot):
    n = s.count(velho)
    assert n == 1, f"{rot}: casa {n} vezes (esperava 1)"
    return s.replace(velho, novo)


s = open(ARQ, encoding="utf-8").read()
assert "T1_TAPPED_LAND_FIRST" not in s, "ja aplicado"
s = unico(s, VELHO_IMPORT, NOVO_IMPORT, "imports")
s = unico(s, VELHO_PLAY, NOVO_PLAY, "play_land (corpo)")
s = unico(s, VELHO_DEF, BLOCO % dict(geradores=repr(geradores)) + VELHO_DEF, "play_land (cabecalho)")
if "--dry" not in sys.argv:
    open(ARQ, "w", encoding="utf-8").write(s)
print("ok", len(s))
