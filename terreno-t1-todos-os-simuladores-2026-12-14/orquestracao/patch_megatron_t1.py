"""Politica do T1 (Regra 23 estendida, 2026-12-14) ESCRITA A MAO no simulador do Megatron (`megatron_goldfish_v1.py`): ele nao tem `tapped_first_pick`; a escolha do terreno e' `choose_land_to_play`, que desde
2026-10-03 ja' tem uma regra de T1/T2 "tapped primeiro, salvo se o tapped fizer perder uma jogada" (`dry_run_mana_spent`: QUALQUER permanente castavel conta como jogada). O patcher generico
(`aplica_politica_t1.py`) nao se aplica. A politica nova SUBSTITUI so' o ramo do T1 dessa regra (so' uma magia IMPORTANTE segura o terreno desvirado); o T2 continua exatamente como era.
Cada substituicao tem de casar EXATAMENTE uma vez.
Uso (da raiz do repositorio): python3 -I terreno-t1-todos-os-simuladores-2026-12-14/orquestracao/patch_megatron_t1.py [--dry]"""
import json, os, sys
RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ARQ = os.path.join(RAIZ, "megatron-tyrant-mardu", "megatron_goldfish_v1.py")
GER = json.load(open(os.path.join(RAIZ, "terreno-t1-todos-os-simuladores-2026-12-14", "resumos", "geradores_t1.json"), encoding="utf-8"))
geradores = tuple(sorted(GER["megatron-tyrant-mardu"]["geradores"]))

BLOCO = '''# ---------------------------------------------------------------------------
# Regra 23 (`references/user-standing-rules.md`): politica do terreno do T1. Pedido literal do usuario (2026-12-11, simulador do Tam): "Quero que o terreno no T1 seja sempre tapped a nao ser que nao
# haja deste tipo (triomas, etc), no simulador. Se houver um terreno que entra desvirado e uma magia importante para o T1 (ex: Esper Sentinel, Authority of the consuls, etc), isso tb e' prioridade.
# Caso contrario, sempre jogue um terreno virado no T1 para permitir jogar cartas melhores no T2 (especialmente geradores de mana, sejam criartuas, artefatos ou o que for!)." Estendida a este simulador em
# 2026-12-14 (pedido do usuario: "Sim, sempre"). ESCRITA A MAO: este simulador ja' tinha uma regra de T1/T2 (correcao 2026-10-03, `TAPPED_LAND_FIRST_*`) em que QUALQUER permanente castavel segurava o terreno
# desvirado; a politica nova troca so' o ramo do T1 (so' uma magia IMPORTANTE segura o desvirado) e deixa o T2 como era.
# "Virado" aqui e' o que `land_enters_tapped` diz (inclui Evolving Wilds/Terramorphic Expanse, que nao rendem mana no turno em que entram). Chaves (todas as `T1_*` desligadas = o comportamento anterior, bit a bit):
#   T1_TAPPED_LAND_FIRST (padrao ligada): no T1, havendo na mao terreno que entra virado e terreno que entra desvirado, joga o virado, SALVO se um terreno desvirado faz entrar em campo (ensaio a seco
#     `_t1_dry_run`) uma magia IMPORTANTE que o virado nao faz entrar: ai' joga esse (o primeiro na ordem de `choose_land_to_play`, que poe antes quem fixa cor que falta). Sem os dois tipos na mao, o padrao de sempre.
#   T1_IMPORTANT_SPELLS: os dois nomes que o usuario deu (so' conta se a lista os tiver; o Megatron nao tem nenhum dos dois).
#   T1_MANA_GENERATORS / T1_MANA_GENERATORS_IMPORTANT: DECISAO MINHA, nao dele: os geradores de mana (permanente nao-terreno de MV <= 1 com `{T}: Add` reutilizavel; lista derivada do oraculo por
#     `terreno-t1-todos-os-simuladores-2026-12-14/orquestracao/gera_geradores_t1.py`) contam como "magia importante do T1", porque o objetivo declarado e' o T2 forte "especialmente geradores de mana".
#   T1_ALL_ONE_DROPS_IMPORTANT (desligada): sensibilidade, qualquer PERMANENTE que o terreno desvirado faca entrar conta (o ensaio ignora instant/sorcery, como `dry_run_mana_spent`: aqui so' o Goblin Welder muda).
#   T1_POLICY_GHOST (desligada): so' validacao, roda o ensaio e ignora o resultado (ligada + GHOST == desligada prova que o ensaio nao tem efeito colateral).
#   T1_POLICY_DIAG (desligada): so' validacao, conta em T1_POLICY_CHANGES_ANYWHERE as escolhas em que a politica difere da regra antiga do T1; nao muda o jogo.
# Nao muda o T2 (`TAPPED_LAND_FIRST_*` seguem valendo).
T1_TAPPED_LAND_FIRST = True
T1_IMPORTANT_SPELLS = frozenset({"Esper Sentinel", "Authority of the Consuls"})
T1_MANA_GENERATORS = frozenset(%(geradores)s)
T1_MANA_GENERATORS_IMPORTANT = True
T1_ALL_ONE_DROPS_IMPORTANT = False
T1_POLICY_GHOST = False
T1_POLICY_DIAG = False
T1_POLICY_CHANGES_ANYWHERE = 0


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
    """Ensaio a seco do T1 (copia rasa, como `dry_run_mana_spent`; nada muda em `state`): joga `land` e conjura o que o `main_phase` conjuraria dos permanentes da mao (comandante primeiro, depois rocks, depois o
    menor custo efetivo; o rock conjurado soma mana pros casts seguintes). Devolve (Counter dos nomes conjurados, mana gasta); a mana gasta tem de ser igual a `dry_run_mana_spent(state, land)` (teste dirigido)."""
    sim = copy.copy(state)
    sim.battlefield = state.battlefield + [land]
    hand = list(state.hand)
    hand.remove(land)
    sim.hand = hand
    if land_enters_tapped(state, land):
        sim.tapped_land_this_turn = land
    cast = Counter()
    spent = 0
    if not sim.commander_in_play:
        tax = 2 * sim.commander_cast_count
        for cost in (MEGATRON_VEHICLE_COST + tax, MEGATRON_TYRANT_COST + tax):
            if remaining_mana(sim) >= cost and has_color_sources_for(sim, COMMANDER):
                sim.mana_spent_this_turn += cost
                spent += cost
                cast[COMMANDER] += 1
                break
    while True:
        castables = [n for n in sim.hand if n not in LAND_NAMES and CARD_DB[n].ctype not in ("instant", "sorcery")
                     and can_cast(sim, n) and n not in NO_SELF_HARM_EXCLUDE]
        if not castables:
            break
        castables.sort(key=lambda n: (0 if (CARD_DB[n].tags & {"rock1", "rock2", "rock3"}) else 1,
                                      effective_cost(sim, n)))
        n = castables[0]
        cost = effective_cost(sim, n)
        sim.mana_spent_this_turn += cost
        spent += cost
        cast[n] += 1
        sim.hand.remove(n)
        if (CARD_DB[n].tags & {"rock1", "rock2", "rock3"}) or n == "Cursed Mirror":
            sim.battlefield.append(n)
    return cast, spent


def _t1_land_pick(state: GameState, tapped: list, untapped: list) -> str:
    """T1_TAPPED_LAND_FIRST: o terreno do T1 quando ha virado E desvirado na mao (`tapped`/`untapped` na ordem de `choose_land_to_play`)."""
    global T1_POLICY_CHANGES_ANYWHERE
    base, _ = _t1_dry_run(state, tapped[0])
    pick = tapped[0]
    for n in dict.fromkeys(untapped):
        cast, _ = _t1_dry_run(state, n)
        if any(_t1_important(c) for c in (cast - base).elements()):
            pick = n
            break
    if T1_POLICY_DIAG:
        antigo = untapped[0] if dry_run_mana_spent(state, tapped[0]) < dry_run_mana_spent(state, untapped[0]) else tapped[0]
        if pick != antigo:
            T1_POLICY_CHANGES_ANYWHERE += 1
    return pick


'''

VELHO_DEF = '''def choose_land_to_play(state: GameState, lands_in_hand: list) -> str:
'''
VELHO_RAMO = '''    if not tapped or not untapped:
        return default
    if TAPPED_LAND_FIRST_SKIP_IF_LOSES_PLAY and dry_run_mana_spent(state, tapped[0]) < dry_run_mana_spent(state, untapped[0]):
'''
NOVO_RAMO = '''    if not tapped or not untapped:
        return default
    if T1_TAPPED_LAND_FIRST and state.turn == 1:
        pick = _t1_land_pick(state, tapped, untapped)
        if not T1_POLICY_GHOST:
            if pick in untapped:
                state.tapped_land_skipped_for_play_total += 1   # ficou com o desvirado porque o virado custaria uma magia importante
            else:
                state.tapped_land_first_plays_total += 1
            return pick
    if TAPPED_LAND_FIRST_SKIP_IF_LOSES_PLAY and dry_run_mana_spent(state, tapped[0]) < dry_run_mana_spent(state, untapped[0]):
'''


def unico(s, velho, novo, rot):
    n = s.count(velho)
    assert n == 1, f"{rot}: casa {n} vezes (esperava 1)"
    return s.replace(velho, novo)


s = open(ARQ, encoding="utf-8").read()
assert "T1_TAPPED_LAND_FIRST" not in s, "ja aplicado"
s = unico(s, VELHO_RAMO, NOVO_RAMO, "ramo do T1")
s = unico(s, VELHO_DEF, BLOCO % dict(geradores=repr(geradores)) + VELHO_DEF, "bloco antes de choose_land_to_play")
if "--dry" not in sys.argv:
    open(ARQ, "w", encoding="utf-8").write(s)
print("ok", len(s))
