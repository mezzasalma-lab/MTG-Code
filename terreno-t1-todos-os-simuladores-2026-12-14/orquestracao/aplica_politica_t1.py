"""Aplica a politica do T1 (Regra 23, pedido do usuario em 2026-12-11 para o Tam; estendida a todos os simuladores em 2026-12-14: "Sim, sempre") a um simulador que ja' tem o
`tapped_first_pick` de 2026-10-05 (ensaio a seco `_tl_dry_run_mv`). Cada substituicao tem de casar EXATAMENTE uma vez (assert); o resto do arquivo nao muda.
Uso: python3 -I aplica_politica_t1.py <pasta-do-deck> <arquivo.py> [--dry]  (parametros por deck no dicionario PARAMS abaixo; geradores lidos de ../resumos/geradores_t1.json)"""
import json, os, re, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
GER = json.load(open(os.path.join(AQUI, "..", "resumos", "geradores_t1.json"), encoding="utf-8"))

# Por simulador: `probe` = expressao (sobre `sim`, a copia do ensaio) do mana que o terreno recem-jogado da' NESTE turno; `fetch` = teste por NOME de um terreno que pode entrar virado por
# buscar um terreno virado (so' pre-filtra; a classificacao e' pelo mana medido); `land` = teste de terreno por nome; `play` = a linha de chamada de `play_land` dentro do ensaio.
# `fetch="True"` = sem pre-filtro (sempre faz o ensaio para cada terreno distinto quando ha 2+ nomes distintos na mao; custa so' no T1).
PARAMS = {
    "hei-bai-wurbg": dict(probe="total_mana(sim)", fetch="n in FETCH_TYPES", land="n in LAND_NAMES"),
    "azula-grixis": dict(probe="total_mana(sim)", fetch="True", land="n in LAND_NAMES"),
    "captain-storm-izzet": dict(probe="total_mana(sim)", fetch="True", land="n in LAND_NAMES"),
    "ms-bumbleflower-bant": dict(probe="total_mana(sim)", fetch="True", land="n in LAND_NAMES"),
    "nekusar-grixis": dict(probe="total_mana(sim)", fetch="True", land="n in LAND_NAMES"),
    "prismatic-bridge-wurbg": dict(probe="total_mana(sim)", fetch="True", land="is_land(name)"),
    "ur-dragon-wurbg": dict(probe="total_mana(sim)", fetch="True", land="n in LAND_NAMES"),   # a fetch ja' vai na lista de `tapped_first_pick` (ordenada com a fetch na frente): o ensaio mede o terreno que `crack_fetch` de fato busca
    "ulalek-wurbg": dict(probe="total_mana(sim)", fetch="True", land="n in LAND_NAMES"),   # modelo de mana agregado (battlefield = lista de nomes); Ruins of Oran-Rief e' o unico terreno virado (`tapped_phantom_mana_this_turn`)
    "edgar-markov-mardu": dict(probe="total_mana(sim)", fetch="True", land="is_land(name)"),   # fetch (Arid Mesa, Bloodstained Mire, Marsh Flats) e' quebrada DENTRO de `play_land` (`crack_fetch`): o ensaio mede o terreno que ela de fato busca; terrenos que entram virados: Savai Triome, Blackcleave Cliffs, Haunted Ridge, Minas Tirith (`_tl_is_tapped`)
    "maralen-sultai": dict(probe="total_mana(sim)", fetch="True", land="n in LAND_NAMES"),   # nao tem fetch na lista; `play_land(state)` sem `log`; as chaves `LANDFALL_PAYOFF_FIRST` ficam como estao (a politica so' escolhe QUAL terreno)
    "thranduil-sultai": dict(probe="total_mana(sim)", fetch="True", land="is_land(name)"),
    "rat-king-verminister": dict(probe="total_mana(sim)", fetch="True", land="n in LAND_NAMES"),   # nao tem fetch nem triome; `play_land(state)` sem `log`; `lands_mana` ja' exclui `tapped_lands_this_turn`; no T1 a politica nova mede o que SAI DA MAO (`_tl_dry_run`), nao o mana liquido de `_tl_dry_run_mana` (classe (l) da Regra #10)
    "kutzil-selesnya": dict(probe="(try_windswept_heath(sim, []), total_mana(sim))[1]", fetch="True", land="is_land_card(name)"),   # a unica fetch (Windswept Heath) e' quebrada em `try_windswept_heath`, no inicio do `main_phase` (nao em `play_land`): o probe a quebra ANTES de medir o mana, senao a fetch contaria 1 mana mesmo buscando terreno virado; `main_phase` do ensaio chama `try_windswept_heath` de novo (sem efeito: a fetch ja' saiu de campo)
    # Toph: `play_land` roda dentro de `main_phase(first=True)` (nao ha chamada de `play_land` no ensaio): o mana do 1o terreno do ensaio e' gravado em `state._tl_probe` por `play_land` quando `_TL_FORCED` esta' ligado
    "toph-naya": dict(probe_mode="attr", probe_state="available_mana(state)", fetch="True", land="n in LAND_NAMES", extra="toph_fetch", land_hook="        enter_battlefield(state, lp, log)  # landfall da propria fetch (antes: nunca disparava); quebra em enter_battlefield\n"),
}

BLOCO_CHAVES = '''
# ---------------------------------------------------------------------------
# Regra 23 (`references/user-standing-rules.md`): politica do terreno do T1. Pedido literal do usuario (2026-12-11, simulador do Tam): "Quero que o terreno no T1 seja sempre tapped a nao ser que nao
# haja deste tipo (triomas, etc), no simulador. Se houver um terreno que entra desvirado e uma magia importante para o T1 (ex: Esper Sentinel, Authority of the consuls, etc), isso tb e' prioridade.
# Caso contrario, sempre jogue um terreno virado no T1 para permitir jogar cartas melhores no T2 (especialmente geradores de mana, sejam criartuas, artefatos ou o que for!)." Estendida a este simulador em
# 2026-12-14 (pedido do usuario: "Sim, sempre"). Chaves (todas as `T1_*` desligadas = o comportamento anterior, bit a bit):
#   T1_TAPPED_LAND_FIRST (padrao ligada): no T1, havendo na mao terreno que NAO da' mana neste turno (entra virado, ou FETCH que busca terreno virado: o que conta e' o mana medido no ensaio a seco) e terreno
#     que da' mana, joga o primeiro, SALVO se um terreno que da' mana faz sair da mao uma magia IMPORTANTE que o virado nao faz sair: ai' joga esse. Sem os dois tipos na mao, o comportamento de sempre.
#   T1_IMPORTANT_SPELLS: os dois nomes que o usuario deu (so' conta se a lista os tiver).
#   T1_MANA_GENERATORS / T1_MANA_GENERATORS_IMPORTANT: DECISAO MINHA, nao dele: os geradores de mana (permanente nao-terreno de MV <= 1 com `{T}: Add` reutilizavel; lista derivada do oraculo por
#     `terreno-t1-todos-os-simuladores-2026-12-14/orquestracao/gera_geradores_t1.py`) contam como "magia importante do T1", porque o objetivo declarado e' o T2 forte "especialmente geradores de mana".
#   T1_ALL_ONE_DROPS_IMPORTANT (desligada): sensibilidade, qualquer magia nao-terreno que o terreno desvirado faca sair da mao conta.
# Nao muda o T2 (a regra de T2 deste simulador e' a de 2026-10-05, `tapped_first_pick` por MV do ensaio a seco).
T1_TAPPED_LAND_FIRST = True
T1_IMPORTANT_SPELLS = frozenset({"Esper Sentinel", "Authority of the Consuls"})
T1_MANA_GENERATORS = frozenset(%(geradores)s)
T1_MANA_GENERATORS_IMPORTANT = True
T1_ALL_ONE_DROPS_IMPORTANT = False
T1_POLICY_DIAG = False              # so' validacao: conta em T1_POLICY_CHANGES_ANYWHERE as escolhas em que a politica nova difere da anterior (inclusive em copias de ensaio a seco); nao muda o jogo
T1_POLICY_CHANGES_ANYWHERE = 0
'''

BLOCO_FUNCOES = '''def _t1_important(name: str) -> bool:
    """T1_TAPPED_LAND_FIRST: o que conta como 'magia importante do T1' (ver as chaves T1_* no topo do bloco)."""
    if %(land_nome)s:
        return False
    if T1_ALL_ONE_DROPS_IMPORTANT:
        return True
    if name in T1_IMPORTANT_SPELLS:
        return True
    return T1_MANA_GENERATORS_IMPORTANT and name in T1_MANA_GENERATORS


def _t1_legacy_pick(state, lands_in_hand: list) -> str:
    """O que o `tapped_first_pick` de 2026-10-05 jogaria (so' o diagnostico `T1_POLICY_CHANGES_ANYWHERE`): chave desligada durante a chamada e contadores restaurados (sem efeito no jogo)."""
    global T1_TAPPED_LAND_FIRST
    k = T1_TAPPED_LAND_FIRST
    c1, c2 = state.tapped_land_first_plays_total, state.tapped_land_skipped_for_play_total
    T1_TAPPED_LAND_FIRST = False
    try:
        return tapped_first_pick(state, lands_in_hand)
    finally:
        T1_TAPPED_LAND_FIRST = k
        state.tapped_land_first_plays_total, state.tapped_land_skipped_for_play_total = c1, c2


def _t1_land_pick(state, lands_in_hand: list, default: str) -> str:
    """T1_TAPPED_LAND_FIRST. Ensaio a seco (o mesmo de 2026-10-05: copia profunda, `random` restaurado, nada muda em `state`) para CADA terreno distinto da mao: o que sai da mao e o mana que o terreno da' neste turno
    (0 = entra virado, ou fetch que busca terreno virado). Sem terreno de cada tipo, `default`."""
    global T1_POLICY_CHANGES_ANYWHERE
    cand = list(dict.fromkeys(lands_in_hand))
    if len(cand) < 2 or not any(_tl_is_tapped(state, n) or (%(fetch)s) for n in cand):
        pick = default
    else:
        info = {n: _tl_dry_run(state, n) for n in cand}
        tapped = [n for n in cand if info[n][1] == 0]
        untapped = [n for n in cand if info[n][1] > 0]
        if TAPPED_LAND_FIRST_GHOST or not tapped or not untapped:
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
    if T1_POLICY_DIAG and not _TL_BUSY and pick != _t1_legacy_pick(state, lands_in_hand):
        T1_POLICY_CHANGES_ANYWHERE += 1
    return pick


'''


def unico(s, velho, novo, rot):
    n = s.count(velho)
    assert n == 1, f"{rot}: o trecho casa {n} vezes (esperava 1)"
    return s.replace(velho, novo)


EXTRA_TOPH_CHAVE = """T1_FETCH_IN_POLICY = True            # Toph: a fetch (prioridade fixa em `pick_land_to_play`: 2 landfalls) entra como candidata da politica do T1 (o que conta e' o mana medido: fetch que busca basico desvirado = terreno que da' mana). False = a fetch continua tendo prioridade fixa, bit a bit
"""

EXTRA_TOPH_FETCH_VELHO = """    fetches = [n for n in lands if "fetch" in CARD_DB[n].tags]
    if fetches:
        return fetches[0]  # 2 landfalls (a propria fetch + o que ela busca)
"""

EXTRA_TOPH_FETCH_NOVO = """    fetches = [n for n in lands if "fetch" in CARD_DB[n].tags]
    if fetches:
        if T1_TAPPED_LAND_FIRST and T1_FETCH_IN_POLICY and state.turn == 1 and any(n not in fetches for n in lands):
            # T1_FETCH_IN_POLICY: no T1, com fetch E outro terreno na mao, a fetch deixa de ter prioridade fixa e disputa pela politica do T1 (mana medido no ensaio; o padrao antigo = a fetch)
            if _TL_FORCED is not None and _TL_FORCED in lands:
                return _TL_FORCED
            if not _TL_BUSY:
                def key1(n):
                    bounce = "bounceland" in CARD_DB[n].tags
                    return (bounce and not any(p.card.ctype == "land" for p in bf(state)), _land_tapped_now(state, n), bounce)
                pool1 = sorted(lands, key=key1)
                if not any(p.card.ctype == "land" for p in bf(state)):
                    pool1 = [n for n in pool1 if "bounceland" not in CARD_DB[n].tags] or pool1
                return _t1_land_pick(state, pool1, fetches[0], legacy=fetches[0])
        return fetches[0]  # 2 landfalls (a propria fetch + o que ela busca)
"""


def extra_toph_fetch(s):
    """Toph: inclui a fetch na politica do T1 (chave `T1_FETCH_IN_POLICY`). Roda DEPOIS do patch generico (que ja' pos `_t1_land_pick`)."""
    s = unico(s, "T1_POLICY_CHANGES_ANYWHERE = 0\n", "T1_POLICY_CHANGES_ANYWHERE = 0\n" + EXTRA_TOPH_CHAVE, "chave T1_FETCH_IN_POLICY")
    s = unico(s, "def _t1_land_pick(state, lands_in_hand: list, default: str) -> str:", "def _t1_land_pick(state, lands_in_hand: list, default: str, legacy=None) -> str:", "assinatura _t1_land_pick")
    s = unico(s, "    if T1_POLICY_DIAG and not _TL_BUSY and pick != _t1_legacy_pick(state, lands_in_hand):\n",
              "    if T1_POLICY_DIAG and not _TL_BUSY and pick != (legacy if legacy is not None else _t1_legacy_pick(state, lands_in_hand)):\n", "DIAG com legado dado")
    s = unico(s, EXTRA_TOPH_FETCH_VELHO, EXTRA_TOPH_FETCH_NOVO, "pick_land_to_play com fetch")
    return s


EXTRAS = {"toph_fetch": extra_toph_fetch}


def aplica(deck, arq, dry=False):
    p = PARAMS[deck]
    caminho = os.path.join(RAIZ, deck, arq)
    s = open(caminho, encoding="utf-8").read()
    assert "T1_TAPPED_LAND_FIRST" not in s, "ja aplicado"
    geradores = sorted(GER[deck]["geradores"])
    # 1) chaves, logo apos `_TL_BUSY = False ...`
    m = re.search(r"^_TL_BUSY = False[^\n]*\n", s, re.M)
    assert m and len(re.findall(r"^_TL_BUSY = False", s, re.M)) == 1, "linha _TL_BUSY"
    s = s[:m.end()] + BLOCO_CHAVES % dict(geradores=repr(tuple(geradores))) + s[m.end():]
    # 2) `_tl_dry_run_mv` vira `_tl_dry_run` (devolve o que saiu da mao e o mana do terreno) + o `_tl_dry_run_mv` antigo como invólucro
    m = re.search(r"def _tl_dry_run_mv\(state, land: str\) -> int:\n(.*?)(?=\n\ndef )", s, re.S)
    assert m, "def _tl_dry_run_mv"
    corpo = m.group(0)
    novo = corpo.replace("def _tl_dry_run_mv(state, land: str) -> int:", "def _tl_dry_run(state, land: str):", 1)
    linhas = novo.split("\n")
    if p.get("probe_mode") == "attr":
        # simuladores em que `play_land` faz parte de `main_phase` (Toph): o ensaio roda a fase inteira e `play_land` grava o mana do 1o terreno em `state._tl_probe` (so' quando `_TL_FORCED` esta' ligado, ou seja, so' em copias de ensaio)
        idx = [i for i, l in enumerate(linhas) if l.strip() == "_tl_develop(sim, [])"]
        assert len(idx) == 1, f"_tl_develop no ensaio: {len(idx)}"
        linhas.insert(idx[0] + 1, "        mana_depois = sim._tl_probe if hasattr(sim, '_tl_probe') else -1   # T1_TAPPED_LAND_FIRST: o mana que o 1o terreno do ensaio da' neste turno (0 = virado; -1 = nenhum terreno foi jogado: nao classifica)")
    else:
        # a chamada de play_land do ensaio: a unica linha `        play_land(sim...)` dentro do try
        idx = [i for i, l in enumerate(linhas) if re.match(r"^        play_land\(sim", l)]
        assert len(idx) == 1, f"chamada de play_land no ensaio: {len(idx)}"
        linhas.insert(idx[0] + 1, f"        mana_depois = {p['probe']}   # T1_TAPPED_LAND_FIRST: o mana que o terreno recem-jogado da' neste turno (0 = virado)")
    novo = "\n".join(linhas)
    ret = "    return sum(CARD_DB[c].mv for c in saiu.elements() if c in CARD_DB)"
    assert novo.count(ret) == 1, "return do ensaio"
    novo = novo.replace(ret, "    return saiu, mana_depois")
    novo += ("\n\n\ndef _tl_dry_run_mv(state, land: str) -> int:\n"
             "    \"\"\"MV total das cartas que SAEM da mao se `land` for o terreno jogado (o `_tl_dry_run_mv` de 2026-10-05, agora sobre `_tl_dry_run`).\"\"\"\n"
             "    saiu, _ = _tl_dry_run(state, land)\n"
             "    return sum(CARD_DB[c].mv for c in saiu.elements() if c in CARD_DB)")
    s = s.replace(corpo, novo, 1)
    # 3) funcoes novas antes de `tapped_first_pick` e ramo do T1 dentro dele
    s = unico(s, "def tapped_first_pick(state, lands_in_hand: list) -> str:",
              BLOCO_FUNCOES % dict(land_nome=p["land"].replace("n in", "name in"), fetch=p["fetch"]) + "def tapped_first_pick(state, lands_in_hand: list) -> str:", "def tapped_first_pick")
    velho = "    if not TAPPED_LAND_FIRST_ENABLED or _TL_BUSY or state.turn > TAPPED_LAND_FIRST_MAX_TURN:\n        return default\n"
    s = unico(s, velho, velho + "    if T1_TAPPED_LAND_FIRST and state.turn == 1:\n        return _t1_land_pick(state, lands_in_hand, default)\n", "ramo T1")
    if p.get("probe_mode") == "attr":
        hook = p["land_hook"]
        s = unico(s, hook, hook + "        if _TL_FORCED is not None and not hasattr(state, '_tl_probe'):\n            state._tl_probe = %s   # T1_TAPPED_LAND_FIRST: o mana que o 1o terreno do ensaio da' neste turno (so' em copias de ensaio)\n" % p["probe_state"], "gancho do probe em play_land")
    if p.get("extra"):
        s = EXTRAS[p["extra"]](s)
    if not dry:
        open(caminho, "w", encoding="utf-8").write(s)
    return len(s)


if __name__ == "__main__":
    deck, arq = sys.argv[1], sys.argv[2]
    print(deck, "->", aplica(deck, arq, dry="--dry" in sys.argv), "bytes")
