"""
Goldfish simulator — Ms. Bumbleflower (Bant — G/W/U)

Construido do zero em 2026-09-02, ultimo dos 4 decks sem simulador desta
sessao (depois de Kutzil, Azula e Captain Storm), mesma disciplina de
"compile TUDO": oraculo real via Scryfall (leitura linha-a-linha das 94
cartas unicas + comandante), implementacao completa, varredura
automatizada de tags orfas no proprio rascunho antes de considerar
pronto.

Lista fornecida pelo usuario ao vivo nesta conversa (99 cartas de
biblioteca + comandante, total 100 — completa, sem buracos).

======================================================================
MOTOR REAL DESTE DECK (verificado via Scryfall, nao decorado)
======================================================================
Ms. Bumbleflower ({1}{G}{W}{U}, 1/5, Vigilance): "Whenever you cast a
spell, target opponent draws a card. Put a +1/+1 counter on target
creature. It gains flying until end of turn. If this is the SECOND time
this ability has resolved this turn, you draw two cards." Dispara em
TODA magica conjurada (nao so' instant/sorcery) -- e' ao mesmo tempo um
mini-motor de "de carta ao oponente" (retrigger real de Smothering
Tithe/Wedding Ring, que reagem a "an opponent draws a card" independente
de QUEM causou a compra) e um motor de contadores (alimenta TUDO que
reage a "+1/+1 counter colocado").

O deck inteiro e' construido em cima de "colocar um contador" disparando
efeitos em cascata -- por isso este arquivo centraliza TODA colocacao de
contador (Bumbleflower, Rishkar, Forgotten Ancient, Managorger/Kalonian
Hydra, Deepglow Skate, Simic Ascendancy, Wizard Class nivel 3, Oakhollow
Village, Slip Out the Back, Walking Ballista, The Ozolith) numa unica
funcao `put_counters()`, que dispara os 2 gatilhos reais que reagem a
QUALQUER fonte de contador:

1. **Danny Pink** — "creatures you control have 'whenever one or more
   counters are put on this creature for the FIRST TIME each turn, draw
   a card.'" Rastreado via `state.first_counter_this_turn: set[uid]`.
2. **Simic Ascendancy** — "whenever one or more +1/+1 counters are put
   on a creature you control, put that many growth counters on this."
   Com 20+ growth counters no upkeep, **vence o jogo** (condicao
   alternativa real, implementada como `state.won_via_ascendancy`).

**Efeitos de dobra de contador** (Kalonian Hydra ao atacar, Deepglow
Skate na ETB) sao implementados como `put_counters(perm, perm.counters)`
(dobrar = adicionar uma quantidade igual ao que ja existe) -- isso
tambem retrigger corretamente Danny Pink/Simic Ascendancy (dobrar conta
como "counters postos" pra fins de gatilho, ruling oficial confirmado).

Arquitetura: objetos `Permanent` (mesmo padrao do Kutzil/Toph/Captain
Storm) — contadores +1/+1 persistentes e MUITAS fontes diferentes de
colocar/mover/dobrar contadores exigem rastrear estado por criatura
especifica, nao uma lista de nomes.

Simplificacoes documentadas (nao inventadas — omissoes explicitas):
- Sem oponente real: todo dano e' `proxy_damage_total` agregado, flat.
- **Efeitos que exigem oponente pra funcionar de verdade** (Path to
  Exile/Swords to Plowshares/Generous Gift/Pongify/Cyclonic
  Rift/contramagicas/Fractured Identity/Loran's destroy) — 📊
  `interaction_plays`, mesma convencao de toda a sessao.
- **"Target opponent draws a card" (Bumbleflower, Kwain, Struggle for
  Project Purity Brotherhood)** — a compra do oponente EM SI nao tem
  numero pra manifestar (nao rastreamos mao/vida de oponente), mas o
  RETRIGGER que ela causa em Smothering Tithe/Wedding Ring (que reagem a
  "an opponent draws", independente de quem causou) e' real e
  implementado.
- **Esper Sentinel / Rhystic Study / Mangara (2o spell do oponente) /
  Faerie Mastermind (2a compra do oponente)** — precisam de spell/compra
  de oponente real — 📊.
- **Struggle for Project Purity, modo Enclave** ("whenever a player
  attacks you, rad counters") — 📊, precisa de ataque de oponente.
- **Noble Heritage** ("cada oponente pode por 2 contadores, se fizer voce
  ganha protecao") — 📊, precisa de oponente pra reagir.
- **Devoted Druid** — mana engine real (T: G, remove -1/-1: untap),
  limitado a 1 reativacao segura por turno (0/2 -> 0/1, para antes de
  0/0 morrer) — decisao documentada, nao um limite arbitrario de "vale a
  pena".
- Combate: "ataca" = sem doenca de invocacao (convencao de todos os
  simuladores desta biblioteca). Sem bloqueio real modelado.
"""

import collections
import copy
import json
import random
import statistics
from dataclasses import dataclass, field
from typing import Optional


# ---------------------------------------------------------------------------
# Card database
# ---------------------------------------------------------------------------

@dataclass
class Card:
    name: str
    mv: int
    ctype: str
    tags: frozenset = field(default_factory=frozenset)
    power: int = 0
    toughness: int = 0
    pips: dict = field(default_factory=dict)
    produces: frozenset = field(default_factory=frozenset)


CARD_DB: dict[str, Card] = {}


def add(name, mv, ctype, tags=(), power=0, toughness=0, pips=None, produces=None):
    CARD_DB[name] = Card(name=name, mv=mv, ctype=ctype, tags=frozenset(tags), power=power,
                          toughness=toughness, pips=dict(pips or {}), produces=frozenset(produces or ()))


COMMANDER = "Ms. Bumbleflower"
add(COMMANDER, 4, "creature", {"commander", "vigilance", "bumbleflower_trigger"}, power=1, toughness=5,
    pips={"G": 1, "W": 1, "U": 1})

# --- Rampa/mana ------------------------------------------------------------
add("Arcane Signet", 2, "artifact", {"rock_identity"}, produces={"G", "W", "U"})
add("Sol Ring", 1, "artifact", {"rock_cc"})
add("Fellwar Stone", 2, "artifact", {"rock_opponent_dependent"})
add("Thought Vessel", 2, "artifact", {"rock_c", "no_max_hand"})
add("Birds of Paradise", 1, "creature", {"flying", "rock_any_dork"}, power=0, toughness=1, pips={"G": 1})
add("Elvish Mystic", 1, "creature", {"rock_g_dork"}, power=1, toughness=1, pips={"G": 1})
add("Devoted Druid", 2, "creature", {"devoted_druid"}, power=0, toughness=2, pips={"G": 1})
add("Faeburrow Elder", 3, "creature", {"vigilance", "faeburrow"}, power=0, toughness=0, pips={"G": 1, "W": 1})
add("Cultivate", 3, "sorcery", {"land_tutor2"}, pips={"G": 1})
add("Kodama's Reach", 3, "sorcery", {"land_tutor2"}, pips={"G": 1})
add("Farseek", 2, "sorcery", {"land_tutor1_nonforest"}, pips={"G": 1})
add("Tempt with Discovery", 4, "sorcery", {"tempt_discovery"}, pips={"G": 1})

# --- Motor de contadores/draw (o coracao do deck) ---------------------------
add("Danny Pink", 4, "creature", {"mentor", "danny_pink_draw_engine"}, power=4, toughness=3, pips={"U": 1})
add("Simic Ascendancy", 2, "enchantment", {"simic_ascendancy"}, pips={"G": 1, "U": 1})
add("Rishkar, Peema Renegade", 3, "creature", {"rishkar_etb", "counter_mana"}, power=2, toughness=2, pips={"G": 1})
add("Forgotten Ancient", 4, "creature", {"forgotten_ancient"}, power=0, toughness=3, pips={"G": 1})
add("Managorger Hydra", 3, "creature", {"trample", "managorger"}, power=1, toughness=1, pips={"G": 1})
add("Kalonian Hydra", 5, "creature", {"trample", "kalonian_etb4", "kalonian_attack_double"}, power=0, toughness=0,
    pips={"G": 2})
add("Deepglow Skate", 5, "creature", {"deepglow_etb"}, power=3, toughness=3, pips={"U": 1})
add("The Ozolith", 1, "artifact", {"ozolith"})
add("Walking Ballista", 0, "artifact", {"ballista"}, power=0, toughness=0, pips={})
add("Communal Brewing", 3, "enchantment", {"communal_brewing"}, pips={"G": 1})
add("Wizard Class", 1, "enchantment", {"wizard_class", "no_max_hand"}, pips={"U": 1})
add("Oakhollow Village", 0, "land", {"oakhollow"}, produces=set())
add("Slip Out the Back", 1, "instant", {"slip_out"}, pips={"U": 1})
add("Heliod, Sun-Crowned", 3, "creature", {"heliod"}, power=5, toughness=5, pips={"W": 1})

# --- Draw / valor -------------------------------------------------------------
add("Chasm Skulker", 3, "creature", {"chasm_skulker"}, power=1, toughness=1, pips={"U": 1})
add("Jolrael, Mwonvuli Recluse", 2, "creature", {"jolrael"}, power=1, toughness=2, pips={"G": 1})
add("Psychosis Crawler", 5, "creature", {"psychosis_crawler"}, power=0, toughness=0, pips={})
add("Twenty-Toed Toad", 4, "creature", {"twenty_toed_toad", "no_max_hand"}, power=3, toughness=3, pips={"U": 1})
add("Faerie Mastermind", 2, "creature", {"flash", "flying", "faerie_mastermind"}, power=2, toughness=1, pips={"U": 1})
add("Kwain, Itinerant Meddler", 2, "creature", {"kwain"}, power=1, toughness=3, pips={"W": 1, "U": 1})
add("Loran of the Third Path", 3, "creature", {"vigilance", "loran"}, power=2, toughness=1, pips={"W": 1})
add("Mangara, the Diplomat", 4, "creature", {"lifelink", "mangara"}, power=2, toughness=4, pips={"W": 1})
add("Ponder", 1, "sorcery", {"ponder"}, pips={"U": 1})
add("Coiling Oracle", 2, "creature", {"coiling_oracle"}, power=1, toughness=1, pips={"G": 1, "U": 1})
add("Rhystic Study", 3, "enchantment", {"rhystic_study"}, pips={"U": 1})
add("Esper Sentinel", 1, "creature", {"esper_sentinel"}, power=1, toughness=1, pips={"W": 1})
add("Smothering Tithe", 4, "enchantment", {"smothering_tithe"}, pips={"W": 1})
add("Wedding Ring", 4, "artifact", {"wedding_ring"}, pips={"W": 2})
add("Struggle for Project Purity", 4, "enchantment", {"struggle_purity"}, pips={"U": 1})
add("Beza, the Bounding Spring", 4, "creature", {"beza"}, power=4, toughness=5, pips={"W": 2})
add("Drumbellower", 3, "creature", {"flying", "drumbellower"}, power=2, toughness=1, pips={"W": 1})
add("Wilderness Reclamation", 4, "enchantment", {"wilderness_reclamation"}, pips={"G": 1})

# --- Interacao (precisa de oponente real -- 📊) --------------------------------
add("Path to Exile", 1, "instant", {"interaction"}, pips={"W": 1})
add("Swords to Plowshares", 1, "instant", {"interaction"}, pips={"W": 1})
add("Generous Gift", 3, "instant", {"interaction"}, pips={"W": 1})
add("Pongify", 1, "instant", {"interaction"}, pips={"U": 1})
add("Cyclonic Rift", 2, "instant", {"interaction"}, pips={"U": 1})
add("Swan Song", 1, "instant", {"interaction_counter"}, pips={"U": 1})
add("Long River's Pull", 2, "instant", {"interaction_counter"}, pips={"U": 2})
add("An Offer You Can't Refuse", 1, "instant", {"interaction_counter"}, pips={"U": 1})
add("Fractured Identity", 5, "sorcery", {"interaction"}, pips={"W": 1, "U": 1})
add("Illusionist's Gambit", 4, "instant", {"interaction"}, pips={"U": 2})
add("Obscuring Haze", 3, "instant", {"interaction_free_own_commander"}, pips={"G": 1})
add("Peerless Recycling", 2, "instant", {"peerless_recycling"}, pips={"G": 1})
add("Noble Heritage", 2, "enchantment", {"noble_heritage"}, pips={"W": 1})

# --- Equip/tribal ---------------------------------------------------------
add("Lightning Greaves", 2, "artifact", {"equipment", "eq_haste_shroud"})
add("Swiftfoot Boots", 2, "artifact", {"equipment", "eq_hexproof_haste"})
add("Swift Reconfiguration", 1, "enchantment", {"swift_reconfiguration"}, pips={"W": 1})
add("Kodama of the West Tree", 3, "creature", {"reach", "kodama"}, power=3, toughness=3, pips={"G": 1})

# --- Planeswalkers/MDFCs ------------------------------------------------------
add("Tamiyo, Field Researcher", 4, "planeswalker", {"tamiyo_field"}, pips={"G": 1, "W": 1, "U": 1})
add("Tamiyo, Inquisitive Student // Tamiyo, Seasoned Scholar", 1, "creature", {"flying", "tamiyo_student"},
    power=1, toughness=1, pips={"U": 1})
add("Brazen Borrower // Petty Theft", 3, "creature", {"flash", "flying"}, power=3, toughness=1, pips={"U": 2})

# --- Valor/tempting ----------------------------------------------------------
add("Tempt with Bunnies", 3, "sorcery", {"tempt_bunnies"}, pips={"W": 1})

# --- Terrenos --------------------------------------------------------------
DUAL_LANDS = {
    "Adarkar Wastes": ({"W", "U"}, "painland"),
    "Barkchannel Pathway // Tidechannel Pathway": ({"G"}, "pathway_g"),
    "Bountiful Promenade": ({"G", "W"}, "surveil_opponent_tapped"),
    "Breeding Pool": ({"G", "U"}, "shockland"),
    "Brushland": ({"G", "W"}, "painland"),
    "Deserted Beach": ({"W", "U"}, "checkland_count2"),
    "Flooded Grove": ({"G", "U"}, "filter"),
    "Glacial Fortress": ({"W", "U"}, "checkland_type"),
    "Hallowed Fountain": ({"W", "U"}, "shockland"),
    "Overflowing Basin": ({"G", "U"}, "filter"),
    "Overgrown Farmland": ({"G", "W"}, "checkland_count2"),
    "Prairie Stream": ({"W", "U"}, "checkland_count2basic"),
    "Sea of Clouds": ({"W", "U"}, "surveil_opponent_tapped"),
    "Seachrome Coast": ({"W", "U"}, "checkland_count2fewer"),
    "Seaside Citadel": ({"G", "W", "U"}, "etb_tapped"),
    "Skycloud Expanse": ({"W", "U"}, "filter"),
    "Sungrass Prairie": ({"G", "W"}, "filter"),
    "Sunpetal Grove": ({"G", "W"}, "checkland_type"),
    "Temple Garden": ({"G", "W"}, "shockland"),
    "Vineglimmer Snarl": ({"G", "U"}, "revealland"),
    "Yavimaya Coast": ({"G", "U"}, "painland"),
}
for _name, (_colors, _kind) in DUAL_LANDS.items():
    add(_name, 0, "land", {_kind}, produces=_colors)

add("Command Tower", 0, "land", set(), produces={"G", "W", "U"})
add("Exotic Orchard", 0, "land", {"opponent_dependent"}, produces=set())
add("Reliquary Tower", 0, "land", {"no_max_hand"}, produces=set())
add("Tranquil Landscape", 0, "land", {"sac_fetch_gwu"}, produces=set())
add("Forest", 0, "land", set(), produces={"G"})
add("Island", 0, "land", set(), produces={"U"})
add("Plains", 0, "land", set(), produces={"W"})

LAND_NAMES = {n for n, c in CARD_DB.items() if c.ctype == "land"}
EQUIPMENT_NAMES = {n for n, c in CARD_DB.items() if "equipment" in c.tags}
MDFC_LAND_FACES = {"Barkchannel Pathway // Tidechannel Pathway"}
LAND_NAMES |= MDFC_LAND_FACES


def is_creature_card(name: str) -> bool:
    return CARD_DB[name].ctype == "creature"


def devotion_to_white(state: "GameState") -> int:
    # Devocao ao branco = soma de simbolos {W} nos custos de mana dos
    # PERMANENTES que voce controla (nao inclui magicas na mao/pilha).
    return sum(CARD_DB[p.card].pips.get("W", 0) for p in state.battlefield)


def is_creature_now(state: "GameState", perm: "Permanent") -> bool:
    # Heliod, Sun-Crowned: "As long as your devotion to white is less than
    # five, Heliod isn't a creature." Achado real: a carta era adicionada
    # com ctype="creature" incondicional (type line real e' "Enchantment
    # Creature", mas a habilidade estatica remove o tipo criatura do jogo
    # enquanto devocao < 5) -- unico permanente desta lista com essa
    # habilidade condicional, entao e' o unico caso especial aqui; todo
    # resto usa is_creature_card (baseado so' no type line, que nunca
    # muda). Sem este gate, Heliod contava poder de ataque, ocupava vaga
    # de alvo de contador/mana do Rishkar e saida-de-campo pro Ozolith
    # mesmo com devocao baixa.
    if perm.card == "Heliod, Sun-Crowned":
        return devotion_to_white(state) >= 5
    return is_creature_card(perm.card)


def is_artifact_card(name: str) -> bool:
    return CARD_DB[name].ctype == "artifact"


def is_enchantment_card(name: str) -> bool:
    return CARD_DB[name].ctype == "enchantment"


# ---------------------------------------------------------------------------
# Permanent / GameState
# ---------------------------------------------------------------------------

@dataclass
class Permanent:
    card: str
    uid: int
    tapped: bool = False
    counters: int = 0
    entered_turn: int = 0
    equipped_to: Optional[int] = None
    is_token: bool = False
    tapped_for_mana_this_turn: bool = False
    temp_lifelink: bool = False  # Heliod {1}{W}: "another target creature gains lifelink until end of turn"
    phased_out_until: int = 0  # Slip Out the Back -- "it phases out" (nao existe ate o turno indicado)


@dataclass
class GameState:
    turn: int = 0
    hand: list = field(default_factory=list)
    battlefield: list = field(default_factory=list)
    graveyard: list = field(default_factory=list)
    library: list = field(default_factory=list)
    mulligans: int = 0
    next_uid: int = 1
    # Achado real 2026-09-21 (mesma classe de bug ja' documentada no Azula
    # nesta sessao): `mulligan()` reembaralhava via `random.shuffle()`
    # (modulo GLOBAL) em vez de um RNG seedado -- confirmado empiricamente
    # (685/3000 = 22,8% de partidas nao-deterministicas com a MESMA seed,
    # toda vez que havia pelo menos 1 mulligan). `simulate_one` agora seta
    # este campo com o `random.Random(seed)` que ja' usava pro shuffle
    # inicial da library, e `mulligan()` passa a usar `state.rng.shuffle`.
    rng: Optional[random.Random] = None

    lands_played_this_turn: int = 0
    tapped_land_this_turn: Optional[int] = None
    tapped_land_first_plays_total: int = 0   # correcao de 2026-10-05: vezes em que T1/T2 jogou o terreno virado primeiro
    tapped_land_skipped_for_play_total: int = 0   # ... e vezes em que o ensaio mostrou que isso custaria uma jogada e jogou o desvirado
    mana_spent_this_turn: int = 0
    bonus_mana_pool: int = 0
    hand_size_no_max: bool = False

    commander_in_play: bool = False
    commander_uid: Optional[int] = None
    commander_cast_count: int = 0
    commander_damage_dealt: int = 0
    commander_damage_win: bool = False
    commander_cast_turn: Optional[int] = None

    spells_cast_this_turn: int = 0
    bumbleflower_triggers_this_turn: int = 0
    first_counter_this_turn: set = field(default_factory=set)  # uids que ja receberam contador este turno (Danny Pink)
    devoted_druid_extra_used: bool = False
    simic_ascendancy_growth_counters: int = 0
    communal_brewing_ingredient_counters: int = 0
    won_via_ascendancy: bool = False
    won_via_toad: bool = False
    cards_drawn_this_turn: int = 0
    tamiyo_emblem_free_cast: bool = False
    jolrael_overdrive_active: bool = False  # {4}{G}{G}: criaturas viram X/X (X = mao) ate o fim do turno
    jolrael_overdrive_x: int = 0

    treasures: int = 0
    clues: int = 0

    # metrics -----------------------------------------------------------------
    proxy_damage_total: int = 0
    cards_drawn_extra: int = 0
    opponent_forced_draws_total: int = 0
    treasures_created_total: int = 0
    counters_placed_total: int = 0
    life_gained_total: int = 0
    interaction_plays: int = 0
    recursion_events_total: int = 0
    library_emptied: bool = False

    # Achado real durante o porte do modo de resiliencia (2026-09-21): este
    # arquivo nunca rastreou a propria vida -- mesmo achado ja documentado
    # no Azula/Beorn/Thranduil nesta sessao. Campo adicionado so' pra
    # suportar a categoria "ataque de oponente" do modo de resiliencia,
    # mesma convencao (`life: int = 40`) ja' usada nos outros decks -- nada
    # mais no arquivo le/escreve este campo, entao adiciona-lo nao muda
    # NENHUM comportamento pre-existente.
    life: int = 40

    # Modo de resiliencia (interacao de oponente) — 2026-09-21, porte do
    # design final ja' validado em Megatron/Ur-Dragon/Hei Bai/Edgar Markov/
    # Ulalek/Toph/Prismatic Bridge/Maralen/Rat King Verminister/Vihaan/
    # Nekusar/Azula/Beorn/Thranduil. `interaction_rng` None = modo padrao,
    # totalmente inerte (bit-identico ao motor sem estas categorias). Modo
    # OPCIONAL e completamente separado (`simulate_one_with_interaction`),
    # nunca chamado por `simulate_one`/`run_batch` padrao.
    interaction_rng: Optional[random.Random] = None
    wiped_this_round: bool = False
    graveyard_wipe_used: bool = False

    smart_removals_total: int = 0
    smart_removal_log: list = field(default_factory=list)
    smart_attacks_taken_total: int = 0
    smart_attack_log: list = field(default_factory=list)
    smart_discards_total: int = 0
    smart_discard_log: list = field(default_factory=list)
    smart_wipes_total: int = 0
    smart_wipe_log: list = field(default_factory=list)
    smart_artifact_wipes_total: int = 0
    smart_artifact_wipe_log: list = field(default_factory=list)
    smart_enchantment_wipes_total: int = 0
    smart_enchantment_wipe_log: list = field(default_factory=list)
    smart_counters_total: int = 0
    smart_counter_log: list = field(default_factory=list)
    smart_graveyard_wipes_total: int = 0
    smart_graveyard_wipe_log: list = field(default_factory=list)
    smart_graveyard_snipes_total: int = 0
    smart_graveyard_snipe_log: list = field(default_factory=list)


def draw_cards(state: GameState, n: int):
    for _ in range(n):
        if state.library:
            state.hand.append(state.library.pop(0))
            state.cards_drawn_extra += 1
            state.cards_drawn_this_turn += 1
            on_draw_card(state)
        else:
            state.library_emptied = True


def proxy_burn(state: GameState, n: int):
    state.proxy_damage_total += n


def gain_life(state: GameState, n: int, log: list = None):
    if n <= 0:
        return
    state.life_gained_total += n
    # Heliod, Sun-Crowned: "Whenever you gain life, put a +1/+1 counter on
    # target creature or enchantment you control." Achado real: so' estava
    # ligado ao lifelink de combate -- Kwain ("...each player gains 1
    # life") tambem e' ganho de vida real e nao disparava. Centralizado
    # aqui (unico ponto real de "voce ganha vida" do arquivo) pra cobrir
    # QUALQUER fonte, mesmo padrao do put_counters(). Alvo sempre uma
    # criatura (nunca um enchantment) -- estritamente melhor aqui (nenhum
    # enchantment desta lista ganha valor de +1/+1 counter).
    # Nota: este gatilho NAO depende de devocao -- "isn't a creature"
    # (devocao < 5) so' remove o TIPO criatura e P/T de Heliod, nao as
    # outras habilidades do enchantment, entao dispara so' por ele estar
    # em campo (qualquer devocao).
    if any(p.card == "Heliod, Sun-Crowned" for p in state.battlefield):
        target = best_counter_target(state)
        if target is not None:
            put_counters(state, target, 1, log or [], source="Heliod (ganho de vida)")


def new_uid(state: GameState) -> int:
    u = state.next_uid
    state.next_uid += 1
    return u


def find_perm(state: GameState, uid: int) -> Optional[Permanent]:
    return next((p for p in state.battlefield if p.uid == uid), None)


def creatures_in_play(state: GameState):
    # phased_out_until: Slip Out the Back -- enquanto fase fora, "trate
    # como se nao existisse" (CR 702.26e) -- nao ataca, nao e' alvo,
    # nao produz mana, ate o inicio do proximo turno do controlador.
    return [p for p in state.battlefield if is_creature_now(state, p) and p.phased_out_until <= state.turn]


# ---------------------------------------------------------------------------
# Motor central de contadores -- Danny Pink + Simic Ascendancy reagem a
# QUALQUER fonte de contador que passe por aqui.
# ---------------------------------------------------------------------------

def put_counters(state: GameState, perm: Permanent, n: int, log: list, source: str = ""):
    if n <= 0:
        return
    perm.counters += n
    state.counters_placed_total += n

    if perm.uid not in state.first_counter_this_turn:
        state.first_counter_this_turn.add(perm.uid)
        if any(p.card == "Danny Pink" for p in state.battlefield) and is_creature_now(state, perm):
            draw_cards(state, 1)

    if any(p.card == "Simic Ascendancy" for p in state.battlefield) and is_creature_now(state, perm):
        state.simic_ascendancy_growth_counters += n
        if state.simic_ascendancy_growth_counters >= 20:
            state.won_via_ascendancy = True

    if perm.card == "Wizard Class":
        pass  # marcador -- nunca ganha contador ele mesmo


def on_draw_card(state: GameState):
    # Psychosis Crawler: "whenever you draw a card, each opponent loses 1
    # life" -- sem oponente real, o dano proxy representa essa perda.
    if any(p.card == "Psychosis Crawler" for p in state.battlefield):
        proxy_burn(state, 1)
    # Wizard Class nivel 3: "whenever you draw a card, put a +1/+1 counter
    # on target creature you control." Achado real: precisa dispatch
    # explicito (nao e' um efeito de ETB), ver `wizard_class_level`.
    wc = next((p for p in state.battlefield if p.card == "Wizard Class"), None)
    if wc is not None and wc.counters >= 3:
        target = best_counter_target(state)
        if target is not None:
            put_counters(state, target, 1, [])
    # Chasm Skulker: "whenever you draw a card, put a +1/+1 counter on
    # this creature." Achado real (varredura de tags orfas): so' a
    # morte (X Squids) estava implementada, o proprio motor de crescer
    # nunca disparava.
    skulker = next((p for p in state.battlefield if p.card == "Chasm Skulker"), None)
    if skulker is not None:
        put_counters(state, skulker, 1, [], source="Chasm Skulker")
    # Jolrael, Mwonvuli Recluse: "whenever you draw your SECOND card each
    # turn, create a 2/2 green Cat creature token." Achado real: carta
    # inteira sem dispatch nenhum.
    if state.cards_drawn_this_turn == 2 and any(p.card == "Jolrael, Mwonvuli Recluse" for p in state.battlefield):
        token = Permanent(card="Cat Token", uid=new_uid(state), entered_turn=state.turn, is_token=True)
        if "Cat Token" not in CARD_DB:
            add("Cat Token", 0, "creature", set(), power=2, toughness=2)
        state.battlefield.append(token)


def best_counter_target(state: GameState) -> Optional[Permanent]:
    creatures = creatures_in_play(state)
    if not creatures:
        return None
    return max(creatures, key=lambda p: creature_power(state, p))


def creature_power(state: GameState, perm: Permanent) -> int:
    base = CARD_DB[perm.card].power + perm.counters
    if perm.card == "Walking Ballista":
        base = perm.counters
    if perm.card == "Faeburrow Elder":
        base = perm.counters + faeburrow_colors(state)
    if perm.card == "Psychosis Crawler":
        base = len(state.hand)
    if state.jolrael_overdrive_active:
        # Jolrael: "creatures you control have base power and toughness
        # X/X" -- layer 7b (set P/T), aplica DEPOIS de qualquer efeito de
        # definicao de caracteristica (7a, os 3 casos acima) e sobrescreve
        # o base deles -- +1/+1 counters continuam somando por cima
        # (layer 7d, depois de 7b).
        base = state.jolrael_overdrive_x + perm.counters
    return max(0, base)


def faeburrow_colors(state: GameState) -> int:
    colors = set()
    for p in state.battlefield:
        for color in CARD_DB[p.card].pips.keys():
            for ch in color.split("/"):
                if ch in ("G", "W", "U"):
                    colors.add(ch)
    return len(colors)


# ---------------------------------------------------------------------------
# Mana
# ---------------------------------------------------------------------------

def ready_permanents(state: GameState):
    return [p for p in state.battlefield if not p.tapped]


def rocks_mana(state: GameState) -> int:
    names = [p.card for p in state.battlefield]
    total = 0
    if "Sol Ring" in names:
        total += 2
    if "Arcane Signet" in names:
        total += 1
    if "Thought Vessel" in names:
        total += 1
    for p in state.battlefield:
        if p.card == "Birds of Paradise" and (p.entered_turn < state.turn):
            total += 1
        if p.card == "Elvish Mystic" and (p.entered_turn < state.turn):
            total += 1
        if p.card == "Devoted Druid" and (p.entered_turn < state.turn):
            # {T}: Add G, + "put a -1/-1 counter: untap this" permite
            # reativar 1x extra com seguranca (0/2 -> 0/1, para antes de
            # 0/0 morrer). O -1/-1 counter em si nao e' rastreado como
            # estado persistente (campo `counters` deste arquivo e'
            # semanticamente +1/+1 em todo o resto do motor -- misturar
            # os dois exigiria um segundo campo so' pra esta 1 carta,
            # escopo desproporcional) -- aproximado como +2 mana fixo por
            # turno, documentado, nao um limite arbitrario de "vale a pena".
            total += 2
        if p.card == "Faeburrow Elder" and (p.entered_turn < state.turn):
            total += faeburrow_colors(state)
    # Rishkar: "each creature you control with a counter on it has {T}: Add G."
    if any(p.card == "Rishkar, Peema Renegade" for p in state.battlefield):
        total += sum(1 for p in state.battlefield if is_creature_now(state, p) and p.counters > 0
                     and p.entered_turn < state.turn and p.card not in ("Birds of Paradise", "Elvish Mystic",
                                                                          "Devoted Druid", "Faeburrow Elder"))
    if not OAKHOLLOW_COUNTS_ONCE and any(p.card == "Oakhollow Village" for p in state.battlefield):
        total += 1  # {T}: Add G (so' pra criatura) -- aproximado como mana geral disponivel (comportamento antigo: contava o terreno 2 vezes)
    return total


def lands_available(state: GameState) -> int:
    lands = sum(1 for p in state.battlefield if p.card in LAND_NAMES)
    if state.tapped_land_this_turn is not None:
        lands -= 1
    # Achado real: Overflowing Basin/Skycloud Expanse/Sungrass Prairie SO'
    # tem o modo filtro ("{1},{T}: Add 2 mana coloridas" -- liquido 0
    # extra, so' fixa cor), corretamente zerados aqui. Flooded Grove e'
    # DIFERENTE (oraculo real: tambem tem "{T}: Add {C}" de graca, sem
    # custo) -- estava jogado no mesmo balde e zerado incorretamente,
    # subcontando 1 mana toda vez que ela esta em campo.
    filter_lands = sum(1 for p in state.battlefield
                        if p.card in ("Overflowing Basin", "Skycloud Expanse", "Sungrass Prairie"))
    return lands - filter_lands  # filtros consomem 1 mana de entrada pra virar 2 -- liquido 0 extra, ver color_sources


def total_mana(state: GameState) -> int:
    return lands_available(state) + rocks_mana(state) + state.bonus_mana_pool + state.treasures


def remaining_mana(state: GameState) -> int:
    return max(0, total_mana(state) - state.mana_spent_this_turn)


# ---------------------------------------------------------------------------
# EXOTIC_ORCHARD_PROXY (2026-11-11; decisao do usuario, que escolheu o proxy do Kutzil/Megatron/Prismatic Bridge): oraculo da Exotic Orchard = "{T}: Add one mana of any color that a land an opponent
# controls could produce." Goldfish solo, sem terrenos de oponente: o proxy e' "gera mana de qualquer cor da IDENTIDADE DO COMANDANTE" (na mesa real, com 3 oponentes, quase sempre ha' terreno deles de
# alguma cor; o que fica de fora da identidade nao serve a nenhuma magia deste deck). Antes: este arquivo a tratava como terreno que nao produz cor nenhuma. False = o comportamento antigo, bit a bit.
EXOTIC_ORCHARD_PROXY = True
ORCHARD_PROXY_COLORS = frozenset({'G', 'W', 'U'})


def land_prod(name, default):
    """Cores que o terreno `name` produz: o proxy da Exotic Orchard quando ligado, senao `default` (o `produces` do CARD_DB)."""
    return ORCHARD_PROXY_COLORS if (EXOTIC_ORCHARD_PROXY and name == "Exotic Orchard") else default


def color_sources(state: GameState, color: str, creature_spell: bool = True) -> int:
    """`creature_spell`: a magia a pagar e' de criatura (o {G} do Oakhollow Village so' vale para elas; padrao True = comportamento antigo para os chamadores sem magia)."""
    n = 0
    for p in state.battlefield:
        if p.uid == state.tapped_land_this_turn:
            continue
        c = CARD_DB[p.card]
        if color in land_prod(p.card, c.produces):
            n += 1
        elif p.card == "Faeburrow Elder" and p.entered_turn < state.turn and faeburrow_colors(state) > 0:
            n += 1  # produz qualquer cor entre as ja controladas
        elif p.card == "Birds of Paradise" and p.entered_turn < state.turn:
            n += 1  # qualquer cor
        elif color == "G" and any(p.card == "Rishkar, Peema Renegade" for p in state.battlefield) \
                and is_creature_now(state, p) and p.counters > 0 and p.entered_turn < state.turn:
            n += 1
        elif OAKHOLLOW_MANA_RULES and color == "G" and p.card == "Oakhollow Village":
            if creature_spell:
                n += 1      # terreno: sem enjoo de invocacao; o {G} so' paga magia de criatura
        elif color == "G" and p.card in ("Elvish Mystic", "Devoted Druid", "Oakhollow Village") \
                and p.entered_turn < state.turn:
            n += 1
    if state.bonus_mana_pool > 0:
        n += 1
    return n


def has_color_sources_for(state: GameState, name: str) -> bool:
    if name == "Obscuring Haze" and state.commander_in_play:
        return True  # "without paying its mana cost" -- dispensa cor tambem
    cre = is_creature_card(name)
    for color, needed in CARD_DB[name].pips.items():
        if "/" in color:
            a, b = color.split("/")
            if color_sources(state, a, cre) < needed and color_sources(state, b, cre) < needed:
                return False
            continue
        if color_sources(state, color, cre) < needed:
            return False
    return True


def effective_cost(state: GameState, name: str) -> int:
    mv = CARD_DB[name].mv
    if name == "Walking Ballista":
        x = max(0, (remaining_mana(state)) // 2)
        return x * 2
    if name == "Obscuring Haze" and state.commander_in_play:
        return 0  # "If you control a commander, you may cast this spell without paying its mana cost."
    if name == COMMANDER:
        # Achado real 2026-09-21: `commander_cast_count` ja' existia no
        # GameState e era incrementado em `try_cast_commander`, mas NUNCA
        # era lido em lugar nenhum -- CR 903.8 (taxa de +{2} por cast
        # anterior da zona de comando) estava so' parcialmente
        # implementada (contador real, efeito de taxacao inexistente).
        # So' comecou a importar de verdade agora que o modo de
        # resiliencia pode genuinamente remove-la e forcar um recast.
        mv += 2 * state.commander_cast_count
    return mv


def can_cast(state: GameState, name: str) -> bool:
    return remaining_mana(state) >= effective_cost(state, name) and has_color_sources_for(state, name)


def spend_mana(state: GameState, n: int):
    state.mana_spent_this_turn += n


# ---------------------------------------------------------------------------
# Gatilho central de "conjurar magica" -- Ms. Bumbleflower + Managorger
# Hydra + Forgotten Ancient reagem a TODA magica conjurada.
# ---------------------------------------------------------------------------

def on_cast_spell(state: GameState, name: str, log: list):
    state.spells_cast_this_turn += 1

    if state.commander_in_play:
        # Ms. Bumbleflower: "whenever you cast a spell, target opponent
        # draws a card. Put a +1/+1 counter on target creature. It gains
        # flying until end of turn. If this is the 2nd time this ability
        # has resolved this turn, you draw two cards."
        state.bumbleflower_triggers_this_turn += 1
        state.opponent_forced_draws_total += 1
        # "an opponent draws a card" -- retrigger real de Smothering
        # Tithe, independente de QUEM causou a compra (nao precisa ser o
        # proprio oponente conjurando algo).
        if any(p.card == "Smothering Tithe" for p in state.battlefield):
            state.treasures += 1
            state.treasures_created_total += 1
        target = best_counter_target(state)
        if target is not None:
            put_counters(state, target, 1, log, source="Bumbleflower")
        if state.bumbleflower_triggers_this_turn == 2:
            draw_cards(state, 2)

    if any(p.card == "Managorger Hydra" for p in state.battlefield):
        mh = next(p for p in state.battlefield if p.card == "Managorger Hydra")
        put_counters(state, mh, 1, log, source="Managorger Hydra")

    if any(p.card == "Forgotten Ancient" for p in state.battlefield):
        fa = next(p for p in state.battlefield if p.card == "Forgotten Ancient")
        put_counters(state, fa, 1, log, source="Forgotten Ancient")


# ---------------------------------------------------------------------------
# ETB
# ---------------------------------------------------------------------------

def resolve_etb(state: GameState, perm: Permanent, log: list):
    tags = CARD_DB[perm.card].tags
    if "rishkar_etb" in tags:
        candidates = [p for p in creatures_in_play(state) if p.uid != perm.uid]
        candidates.sort(key=lambda p: -creature_power(state, p))
        for p in candidates[:2]:
            put_counters(state, p, 1, log, source="Rishkar ETB")
        if len(candidates) < 2:
            put_counters(state, perm, 1, log, source="Rishkar ETB (self)")

    if "kalonian_etb4" in tags:
        put_counters(state, perm, 4, log, source="Kalonian Hydra ETB")

    if "deepglow_etb" in tags:
        # Achado real: oraculo diz "double... on ANY NUMBER of target
        # permanents" (plural) -- so' dobrava o MELHOR alvo, sem motivo
        # pra nao escolher TODOS os elegiveis (sem desvantagem nenhuma).
        # Dobra +1/+1 counters de qualquer permanente (via put_counters,
        # que retrigger Danny Pink/Ascendancy corretamente) E os growth
        # counters do proprio Simic Ascendancy (rastreados a parte, ja
        # que nao sao +1/+1 counters).
        for p in [x for x in state.battlefield if x.counters > 0]:
            put_counters(state, p, p.counters, log, source="Deepglow Skate ETB (dobra)")
        ascendancy = next((p for p in state.battlefield if p.card == "Simic Ascendancy"), None)
        if ascendancy is not None and state.simic_ascendancy_growth_counters > 0:
            state.simic_ascendancy_growth_counters *= 2
            if state.simic_ascendancy_growth_counters >= 20:
                state.won_via_ascendancy = True

    if "coiling_oracle" in tags:
        if state.library:
            top = state.library[0]
            if top in CARD_DB and CARD_DB[top].ctype == "land":
                state.library.pop(0)
                enter_battlefield(state, top, log)
            else:
                state.library.pop(0)
                state.hand.append(top)

    if "loran" in tags:
        state.interaction_plays += 1  # "destroy up to one target artifact or enchantment" -- 📊 sem alvo real

    if "wedding_ring" in tags:
        pass  # "target opponent creates a copy" -- 📊, nao afeta nosso lado

    if "communal_brewing" in tags:
        # Achado real (varredura de tags orfas): "any number of target
        # opponents each draw a card. Put an ingredient counter on this
        # enchantment, THEN put one for each card drawn this way." Com 0
        # oponentes escolhidos, 0 draws extra, mas o contador BASE ("put
        # AN ingredient counter", incondicional) e' real -- nunca estava
        # sendo setado, entao o bonus de +1/+1 em criaturas conjuradas
        # depois sempre referenciava um valor preso em 0.
        state.communal_brewing_ingredient_counters += 1

    if perm.card == "Walking Ballista":
        pass  # contadores de entrada ja aplicados em cast_permanent (X e' escolhido no cast)


def enter_battlefield(state: GameState, name: str, log: list, tapped: bool = False, is_token: bool = False,
                       entering_counters: int = 0) -> Permanent:
    perm = Permanent(card=name, uid=new_uid(state), entered_turn=state.turn, tapped=tapped, is_token=is_token)
    state.battlefield.append(perm)
    if entering_counters > 0:
        put_counters(state, perm, entering_counters, log, source="ETB")
    # Communal Brewing: "whenever you cast a creature spell, that creature
    # enters with X additional +1/+1 counters, X = ingredient counters."
    if is_creature_card(name) and state.communal_brewing_ingredient_counters > 0 and not is_token:
        put_counters(state, perm, state.communal_brewing_ingredient_counters, log, source="Communal Brewing")
    resolve_etb(state, perm, log)
    return perm


def leave_battlefield(state: GameState, perm: Permanent, log: list, to_graveyard: bool = True):
    # is_creature_now precisa ser lido ANTES de remover (devocao ao
    # branco de Heliod inclui ele mesmo no instante anterior a sair).
    was_creature = is_creature_now(state, perm)
    if perm in state.battlefield:
        state.battlefield.remove(perm)
    ozolith = next((p for p in state.battlefield if p.card == "The Ozolith"), None)
    if ozolith is not None and perm.counters > 0 and was_creature:
        ozolith.counters += perm.counters
        perm.counters = 0
    if perm.card == "Chasm Skulker" and perm.counters > 0:
        for _ in range(perm.counters):
            token = Permanent(card="Squid Token", uid=new_uid(state), entered_turn=state.turn, is_token=True)
            if "Squid Token" not in CARD_DB:
                add("Squid Token", 0, "creature", set(), power=1, toughness=1)
            state.battlefield.append(token)
    if to_graveyard and not perm.is_token:
        state.graveyard.append(perm.card)


def remove_permanent(state: GameState, perm: Permanent, log: list = None, source: str = "opponent"):
    """Ponto central de remocao de permanente por acao de OPONENTE
    (wipe/remocao do modo de resiliencia, 2026-09-21 -- porte do design
    ja' validado em Megatron/Ur-Dragon/Hei Bai/Edgar Markov/Ulalek/Toph/
    Prismatic Bridge/Maralen/Rat King Verminister/Vihaan/Nekusar/Azula/
    Beorn/Thranduil, ja' incorporando desde o inicio a correcao de CR
    903.9a validada nesta sessao).

    Envolve `leave_battlefield()` (ja' existente, trata Ozolith/Chasm
    Skulker corretamente) e ADICIONA o tratamento do comandante que
    `leave_battlefield` sozinha nao tem: CR 903.9a (cemiterio/exilio, o
    caso de MORTE) e' ACAO BASEADA EM ESTADO (CR 704), NAO substituicao --
    ver `rules-cache/comprehensive-rules.txt` linhas 6888-6896, Regra 18
    de `references/user-standing-rules.md`. Ms. Bumbleflower vai pro
    cemiterio DE VERDADE primeiro (CR 700.4, 'dies', via
    `leave_battlefield`), so' DEPOIS e' removida de la' pra representar a
    escolha do dono de move-la pra zona de comando -- e CR 903.8 (taxa de
    comandante, ja' modelada em `effective_cost` via
    `state.commander_cast_count`) cobra +{2} por cast anterior a partir
    da proxima vez que ela for recomprada. Identificacao por `uid` (nao
    so' nome) -- mesmo padrao ja usado em `commander_damage_dealt`, nunca
    confunde com token/copia.

    0 pontos de sacrificio VOLUNTARIO pre-existentes neste deck (grep
    confirmado: nenhuma carta desta lista sacrifica permanente nenhum
    como custo/efeito) -- diferente do Beorn/Thranduil, este arquivo nao
    tinha nenhum sacrifice outlet pra auditar antes de construir o modo
    de resiliencia."""
    was_commander = perm.uid == state.commander_uid or perm.card == COMMANDER
    leave_battlefield(state, perm, log if log is not None else [], to_graveyard=True)
    if was_commander:
        if perm.card in state.graveyard:
            state.graveyard.remove(perm.card)
        state.commander_in_play = False
        state.commander_uid = None


# ---------------------------------------------------------------------------
# Conjuracao
# ---------------------------------------------------------------------------

def cast_permanent(state: GameState, name: str, log: list):
    cost = effective_cost(state, name)
    spend_mana(state, cost)
    state.hand.remove(name)
    on_cast_spell(state, name, log)
    entering_counters = 0
    if name == "Walking Ballista":
        entering_counters = cost // 2
    perm = enter_battlefield(state, name, log, entering_counters=entering_counters)
    if "equipment" in CARD_DB[name].tags:
        try_equip(state, perm, log)


def try_cast_commander(state: GameState, log: list):
    # Ms. Bumbleflower vem da zona de comando, NAO da biblioteca
    # (BASE_LIBRARY tem so' as 99 cartas de deck, mesmo padrao do
    # Kutzil/Megatron/Azula/Captain Storm desta sessao) -- por isso NAO
    # passa por `cast_permanent()` (que faz `state.hand.remove(name)`,
    # ela nunca esta la). Achado real (mesmo bug ja corrigido no Azula
    # nesta sessao): sem este passo dedicado, o comandante nunca entra em
    # campo.
    if state.commander_in_play or not can_cast(state, COMMANDER):
        return
    spend_mana(state, effective_cost(state, COMMANDER))
    state.commander_cast_count += 1
    # Contra-ataque (`try_smart_opponent_counter`, 7a categoria do modo de
    # resiliencia -- so' faz sentido no exato momento do cast, mesma
    # logica dos outros decks ja' portados nesta sessao): mana e taxa ja'
    # foram gastos ACIMA (CR 903.10a/608.2b contam "cast", nao
    # "resolved"). `interaction_rng is None` (modo padrao) faz isso ser
    # sempre False, sem custo nenhum de bit-identidade.
    if try_smart_opponent_counter(state):
        log.append({"action": "cast_commander_countered", "turn": state.turn})
        return
    on_cast_spell(state, COMMANDER, log)
    perm = enter_battlefield(state, COMMANDER, log)
    state.commander_in_play = True
    state.commander_uid = perm.uid
    if any(p.card == "Noble Heritage" for p in state.battlefield):
        target = best_counter_target(state)
        if target is not None:
            put_counters(state, target, 2, log, source="Noble Heritage (ETB do comandante)")
    if state.commander_cast_turn is None:
        state.commander_cast_turn = state.turn


EQUIP_COST = {"Lightning Greaves": 0, "Swiftfoot Boots": 1}


def try_equip(state: GameState, eq_perm: Permanent, log: list):
    # Achado real: o custo de Equip nunca era cobrado -- Lightning Greaves
    # e' Equip {0} de verdade (sem impacto), mas Swiftfoot Boots e' Equip
    # {1} e equipava de graca. Mesma classe de bug ja vista no Captain
    # Storm (11 equipamentos com Equip nunca cobrado).
    creatures = creatures_in_play(state)
    if not creatures:
        return
    cost = EQUIP_COST.get(eq_perm.card, 0)
    if remaining_mana(state) < cost:
        return  # sem mana pra pagar Equip agora -- tenta de novo turno que vem
    target = next((p for p in creatures if p.card == COMMANDER), None) or max(
        creatures, key=lambda p: creature_power(state, p))
    spend_mana(state, cost)
    eq_perm.equipped_to = target.uid


def cast_instant_sorcery(state: GameState, name: str, log: list):
    tags = CARD_DB[name].tags
    free_cast = "interaction_free_own_commander" in tags and state.commander_in_play
    if not free_cast:
        spend_mana(state, effective_cost(state, name))
    state.hand.remove(name)
    on_cast_spell(state, name, log)

    if "land_tutor2" in tags:
        basics = [n for n in state.library if n in ("Forest", "Island", "Plains")]
        basics.sort(key=lambda n: -color_scarcity_priority(state, n))
        for b in basics[:1]:
            state.library.remove(b)
            enter_battlefield(state, b, log, tapped=True)
        for b in basics[1:2]:
            state.library.remove(b)
            state.hand.append(b)

    elif "land_tutor1_nonforest" in tags:
        basics = [n for n in state.library if n in ("Island", "Plains")]
        if basics:
            best = max(basics, key=lambda n: color_scarcity_priority(state, n))
            state.library.remove(best)
            enter_battlefield(state, best, log, tapped=True)

    elif "tempt_discovery" in tags:
        # Tempting offer: sem oponente pra "aceitar" e trocar buscas
        # extra -- so' a busca base (1 terreno pra campo, sem tap).
        basics = [n for n in state.library if n in ("Forest", "Island", "Plains")]
        if basics:
            best = max(basics, key=lambda n: color_scarcity_priority(state, n))
            state.library.remove(best)
            enter_battlefield(state, best, log)

    elif "tempt_bunnies" in tags:
        draw_cards(state, 1)
        token = Permanent(card="Rabbit Token", uid=new_uid(state), entered_turn=state.turn, is_token=True)
        if "Rabbit Token" not in CARD_DB:
            add("Rabbit Token", 0, "creature", set(), power=1, toughness=1)
        state.battlefield.append(token)

    elif "ponder" in tags:
        draw_cards(state, 1)

    elif "peerless_recycling" in tags:
        pool = [c for c in state.graveyard if c in CARD_DB and CARD_DB[c].ctype != "instant"
                and CARD_DB[c].ctype != "sorcery"]
        if pool:
            best = max(pool, key=lambda n: CARD_DB[n].mv)
            state.graveyard.remove(best)
            state.hand.append(best)
            state.recursion_events_total += 1

    elif "slip_out" in tags:
        # "It phases out" -- achado real: clausula ignorada, o alvo
        # continuava atacando normalmente no mesmo turno (CR 702.26e:
        # tratado como se nao existisse ate o proximo turno do
        # controlador). Alvo ideal e' uma criatura com doenca de invocacao
        # (ainda nao ia atacar mesmo) -- fasear ela custa 0 dano de
        # combate real e ainda ganha o contador/gatilho; so' cai pro
        # melhor alvo geral se todas ja puderem atacar (unico caso em que
        # fasear custa dano de verdade).
        sick = [p for p in creatures_in_play(state)
                if p.entered_turn == state.turn and "haste" not in CARD_DB[p.card].tags]
        target = sick[0] if sick else best_counter_target(state)
        if target is not None:
            put_counters(state, target, 1, log, source="Slip Out the Back")
            target.phased_out_until = state.turn + 1

    elif "interaction" in tags or "interaction_counter" in tags or "interaction_free_own_commander" in tags:
        state.interaction_plays += 1

    state.graveyard.append(name)


def color_scarcity_priority(state: GameState, basic_name: str) -> int:
    color = {"Forest": "G", "Island": "U", "Plains": "W"}.get(basic_name, "")
    return -color_sources(state, color)


# ---------------------------------------------------------------------------
# Combate
# ---------------------------------------------------------------------------

def is_modified(state: GameState, perm: Permanent) -> bool:
    if perm.counters > 0:
        return True
    return any(eq.equipped_to == perm.uid for eq in state.battlefield if "equipment" in CARD_DB[eq.card].tags)


def try_ozolith_move(state: GameState, log: list):
    ozolith = next((p for p in state.battlefield if p.card == "The Ozolith"), None)
    if ozolith is None or ozolith.counters == 0:
        return
    target = best_counter_target(state)
    if target is None:
        return
    put_counters(state, target, ozolith.counters, log, source="The Ozolith")
    ozolith.counters = 0


def combat_step(state: GameState, log: list):
    try_ozolith_move(state, log)

    attackers = [p for p in creatures_in_play(state)
                 if p.entered_turn < state.turn or "haste" in CARD_DB[p.card].tags
                 or any(eq.card in ("Lightning Greaves", "Swiftfoot Boots") and eq.equipped_to == p.uid
                        for eq in state.battlefield)]
    if not attackers:
        return
    for p in attackers:
        if "vigilance" not in CARD_DB[p.card].tags:
            p.tapped = True

    # Kalonian Hydra: "whenever this attacks, double the number of +1/+1
    # counters on each creature you control."
    if any(p.card == "Kalonian Hydra" for p in attackers):
        for p in creatures_in_play(state):
            if p.counters > 0:
                put_counters(state, p, p.counters, log, source="Kalonian Hydra (dobra no ataque)")

    # Danny Pink: Mentor -- "whenever attacks, +1/+1 counter on target
    # attacking creature with lesser power."
    if any(p.card == "Danny Pink" for p in attackers):
        danny = next(p for p in attackers if p.card == "Danny Pink")
        lesser = [p for p in attackers if p.uid != danny.uid and creature_power(state, p) < creature_power(state, danny)]
        if lesser:
            target = max(lesser, key=lambda p: creature_power(state, p))
            put_counters(state, target, 1, log, source="Danny Pink (Mentor)")

    if "Tamiyo, Inquisitive Student // Tamiyo, Seasoned Scholar" in [p.card for p in attackers]:
        state.clues += 1  # "whenever Tamiyo attacks, investigate"

    if len(attackers) >= 2 and "Twenty-Toed Toad" in [p.card for p in attackers]:
        toad = next(p for p in attackers if p.card == "Twenty-Toed Toad")
        put_counters(state, toad, 1, log, source="Twenty-Toed Toad")
        draw_cards(state, 1)

    total_power = 0
    lifelink_gain = 0
    for p in attackers:
        power = creature_power(state, p)
        total_power += power
        if p.uid == state.commander_uid:
            # Achado real 2026-09-18 (CR 903.10a): "21+ de dano de combate
            # do MESMO comandante" -- nunca modelada. commander_uid (nao
            # so' o nome) pra nunca contar copia/token da Bumbleflower.
            state.commander_damage_dealt += power
            if state.commander_damage_dealt >= 21:
                state.commander_damage_win = True
        if "lifelink" in CARD_DB[p.card].tags or p.temp_lifelink:
            lifelink_gain += power

    kodama_in_play = any(p.card == "Kodama of the West Tree" for p in state.battlefield)
    if kodama_in_play:
        modified_attackers = [p for p in attackers if is_modified(state, p)]
        basics_in_lib = [n for n in state.library if n in ("Forest", "Island", "Plains")]
        for _ in modified_attackers:
            if basics_in_lib:
                best = max(basics_in_lib, key=lambda n: color_scarcity_priority(state, n))
                basics_in_lib.remove(best)
                state.library.remove(best)
                enter_battlefield(state, best, log, tapped=True)

    proxy_burn(state, total_power)
    if lifelink_gain > 0:
        gain_life(state, lifelink_gain, log)

    if "Twenty-Toed Toad" in [p.card for p in attackers]:
        toad = next(p for p in attackers if p.card == "Twenty-Toed Toad")
        if toad.counters >= 20 or len(state.hand) >= 20:
            state.won_via_toad = True


# ---------------------------------------------------------------------------
# Efeitos que forcam o oponente a comprar (retrigger real de Smothering
# Tithe, independente de quem causou a compra)
# ---------------------------------------------------------------------------

def force_opponent_draw(state: GameState):
    state.opponent_forced_draws_total += 1
    if any(p.card == "Smothering Tithe" for p in state.battlefield):
        state.treasures += 1
        state.treasures_created_total += 1


# ---------------------------------------------------------------------------
# Ativacoes
# ---------------------------------------------------------------------------

RABBIT_LIKE = {"Ms. Bumbleflower", "Kwain, Itinerant Meddler", "Rabbit Token", "Twenty-Toed Toad"}


def try_activated_abilities(state: GameState, log: list):
    names = [p.card for p in state.battlefield]

    while state.clues > 0 and remaining_mana(state) >= 2:
        spend_mana(state, 2)
        state.clues -= 1
        draw_cards(state, 1)

    kwain = next((p for p in state.battlefield if p.card == "Kwain, Itinerant Meddler" and not p.tapped
                  and p.entered_turn < state.turn), None)
    if kwain is not None:
        kwain.tapped = True
        draw_cards(state, 1)
        gain_life(state, 1, log)
        force_opponent_draw(state)

    loran = next((p for p in state.battlefield if p.card == "Loran of the Third Path" and not p.tapped
                  and p.entered_turn < state.turn), None)
    if loran is not None:
        loran.tapped = True
        draw_cards(state, 1)
        force_opponent_draw(state)

    if ("Faerie Mastermind" in names and remaining_mana(state) >= 4
            and color_sources(state, "U") >= 1):
        spend_mana(state, 4)
        draw_cards(state, 1)
        force_opponent_draw(state)

    if "Oakhollow Village" in names and remaining_mana(state) >= 1 and color_sources(state, "G") >= 1:
        fresh_rabbits = [p for p in state.battlefield if p.card in RABBIT_LIKE and p.entered_turn == state.turn]
        if fresh_rabbits:
            spend_mana(state, 1)
            for p in fresh_rabbits:
                put_counters(state, p, 1, log, source="Oakhollow Village")

    wc = next((p for p in state.battlefield if p.card == "Wizard Class"), None)
    if wc is not None:
        if wc.counters < 2 and remaining_mana(state) >= 3 and color_sources(state, "U") >= 1:
            spend_mana(state, 3)
            wc.counters = 2
            draw_cards(state, 2)
        elif wc.counters == 2 and remaining_mana(state) >= 5 and color_sources(state, "U") >= 1:
            spend_mana(state, 5)
            wc.counters = 3

    if ("Simic Ascendancy" in names and not state.won_via_ascendancy):
        while remaining_mana(state) >= 3 and color_sources(state, "G") >= 1 and color_sources(state, "U") >= 1:
            target = best_counter_target(state)
            if target is None:
                break
            spend_mana(state, 3)
            put_counters(state, target, 1, log, source="Simic Ascendancy (ativada)")

    for eq_name in (sorted(EQUIPMENT_NAMES) if DETERMINISTIC_SET_ORDER_ENABLED else EQUIPMENT_NAMES):   # antes: ordem do hash
        for perm in [p for p in state.battlefield if p.card == eq_name and p.equipped_to is None]:
            try_equip(state, perm, log)

    # Heliod, Sun-Crowned: "{1}{W}: Another target creature gains lifelink
    # until end of turn." Achado real: ramo 100% ausente (so' o gatilho de
    # ganho de vida existia). Alvo = melhor atacante real sem lifelink
    # ainda -- converte o proprio dano de combate dele em vida ganha, que
    # por sua vez retrigger o proprio Heliod (contador extra).
    if "Heliod, Sun-Crowned" in names and remaining_mana(state) >= 2 and color_sources(state, "W") >= 1:
        eligible = [p for p in creatures_in_play(state)
                    if p.card != "Heliod, Sun-Crowned" and not p.temp_lifelink
                    and "lifelink" not in CARD_DB[p.card].tags
                    and (p.entered_turn < state.turn or "haste" in CARD_DB[p.card].tags)]
        if eligible:
            target = max(eligible, key=lambda p: creature_power(state, p))
            spend_mana(state, 2)
            target.temp_lifelink = True

    # Jolrael, Mwonvuli Recluse: "{4}{G}{G}: Until end of turn, creatures
    # you control have base power and toughness X/X, X = cards in hand."
    # Achado real: ramo 100% ausente (so' o gatilho de compra da 2a carta
    # estava implementado). So' ativa quando realmente aumenta o time
    # (X > o maior poder atual) -- senao e' um downgrade (substitui base
    # power, contadores continuam somando por cima).
    jolrael = next((p for p in state.battlefield if p.card == "Jolrael, Mwonvuli Recluse"), None)
    if (jolrael is not None and not state.jolrael_overdrive_active
            and remaining_mana(state) >= 6 and color_sources(state, "G") >= 2):
        x = len(state.hand)
        current_best = max((creature_power(state, p) for p in creatures_in_play(state)), default=0)
        if x > current_best:
            spend_mana(state, 6)
            state.jolrael_overdrive_active = True
            state.jolrael_overdrive_x = x

    ballista = next((p for p in state.battlefield if p.card == "Walking Ballista"), None)
    if ballista is not None:
        while remaining_mana(state) >= 4:
            spend_mana(state, 4)
            put_counters(state, ballista, 1, log, source="Walking Ballista ({4})")


# ---------------------------------------------------------------------------
# Terreno
# ---------------------------------------------------------------------------

def land_enters_tapped(state: GameState, name: str) -> bool:
    tags = CARD_DB[name].tags
    if "etb_tapped" in tags:
        return True
    if "revealland" in tags:
        return not any(n in ("Forest", "Island") for n in state.hand)
    if "checkland_type" in tags:
        return not any(n in ("Forest", "Plains", "Island") for n in [p.card for p in state.battlefield])
    if "checkland_count2" in tags:
        return sum(1 for p in state.battlefield if p.card in LAND_NAMES and p.card != name) < 2
    if "checkland_count2basic" in tags:
        return sum(1 for p in state.battlefield if p.card in ("Forest", "Island", "Plains")) < 2
    if "checkland_count2fewer" in tags:
        return sum(1 for p in state.battlefield if p.card in LAND_NAMES) > 2
    if "surveil_opponent_tapped" in tags:
        return False  # "enters tapped unless you have two or more opponents" -- premissa de mesa 1v1, sempre destapada
    if "shockland" in tags:
        return False  # sempre paga 2 de vida (velocidade > vida, mesma convencao de outros sims)
    return False


# ---------------------------------------------------------------------------
# Terreno virado primeiro em T1/T2 -- correcao de 2026-10-05 (mesma regra do Vihaan/Megatron)
# ---------------------------------------------------------------------------
# Antes: `play_land` jogava SEMPRE o primeiro terreno da ordem propria do deck (desvirado antes de virado); a mana de um turno sem jogada era desperdicada e o
# terreno virado ficava pra um turno em que ele custa desenvolvimento. Agora, em T1..TAPPED_LAND_FIRST_MAX_TURN, havendo terreno virado E desvirado na mao, joga o
# virado, salvo se isso custar desenvolvimento: o teste e' um ENSAIO a seco da propria fase de conjuracao pre-combate (copia profunda do estado), comparando o MV
# total das cartas que saem da mao com cada candidato. Empate -> o virado. Com a chave em False o comportamento e' o antigo, bit a bit.
# Correcao de 2026-10-05 (varredura de determinismo entre processos): iterar um `set`/`frozenset` de str segue a ordem do hash, que muda com PYTHONHASHSEED; a mesma semente dava
# resultados diferentes em processos diferentes. Com a chave em False o laco antigo (ordem do hash) volta.
# ---------------------------------------------------------------------------
# Oakhollow Village (2026-11-11; pedido do usuario: "revisar e corrigir o Plaza e demais terrenos em todos os simuladores"). Oraculo: "{T}: Add {C}. / {T}: Add {G}. Spend this mana only to cast a creature
# spell. / {G}, {T}: Put a +1/+1 counter on each Frog, Rabbit, Raccoon, or Squirrel you control that entered the battlefield this turn." UMA habilidade de {T} por vez: 1 mana por virada.
#  - OAKHOLLOW_COUNTS_ONCE: `lands_available` ja' contava o terreno (esta em LAND_NAMES) e `rocks_mana` somava +1 de novo ("aproximado como mana geral disponivel"): 2 mana por 1 {T} (mana fantasma;
#    teste dirigido: 2 Forest + Oakhollow = 4 de mana, 3 Forest = 3). True = conta 1; False = o comportamento de 99fde54, bit a bit.
#  - OAKHOLLOW_MANA_RULES: `color_sources` tratava o terreno como criatura (so' fonte de G se `entered_turn < turn`: terreno nao tem enjoo de invocacao, CR 302.6) e como fonte de G para QUALQUER magia (o {G} vale so' para
#    magia de criatura). True = sem enjoo e {G} so' para magia de criatura (o {C} segue valendo para o generico de qualquer magia); False = o comportamento antigo.
OAKHOLLOW_COUNTS_ONCE = True
OAKHOLLOW_MANA_RULES = True
DETERMINISTIC_SET_ORDER_ENABLED = True
TAPPED_LAND_FIRST_ENABLED = True
TAPPED_LAND_FIRST_MAX_TURN = 2
TAPPED_LAND_FIRST_GHOST = False   # so' validacao: roda o ensaio mas ignora o resultado (joga o padrao). Com a chave ligada + GHOST == chave desligada prova que o ensaio nao tem efeito colateral
_TL_FORCED = None   # terreno imposto a play_land durante o ensaio a seco
_TL_BUSY = False    # trava de recursao: o ensaio chama play_land de novo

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
T1_MANA_GENERATORS = frozenset(('Birds of Paradise', 'Elvish Mystic', 'Sol Ring'))
T1_MANA_GENERATORS_IMPORTANT = True
T1_ALL_ONE_DROPS_IMPORTANT = False
T1_POLICY_DIAG = False              # so' validacao: conta em T1_POLICY_CHANGES_ANYWHERE as escolhas em que a politica nova difere da anterior (inclusive em copias de ensaio a seco); nao muda o jogo
T1_POLICY_CHANGES_ANYWHERE = 0


def _tl_is_tapped(state, name: str) -> bool:
    return land_enters_tapped(state, name)


def _tl_develop(sim, log: list):
    """Fase de conjuracao pre-combate do turno: a mesma sequencia que o turno roda logo depois de `play_land`."""
    try_cast_commander(sim, log)
    try_cast_loop(sim, log)
    try_activated_abilities(sim, log)
    try_cast_loop(sim, log)


def _tl_dry_run(state, land: str):
    """MV total das cartas que SAEM da mao se `land` for o terreno jogado e o resto da fase pre-combate rodar. Copia profunda (CARD_DB compartilhado; RNG do estado
    copiado e `random` global restaurado): nao muta `state`."""
    global _TL_FORCED, _TL_BUSY
    memo = {id(c): c for c in CARD_DB.values()}
    saved = random.getstate()
    sim = copy.deepcopy(state, memo)
    ficam = collections.Counter(sim.hand)
    ficam[land] -= 1
    _TL_FORCED, _TL_BUSY = land, True
    try:
        play_land(sim, [])
        mana_depois = total_mana(sim)   # T1_TAPPED_LAND_FIRST: o mana que o terreno recem-jogado da' neste turno (0 = virado)
        _tl_develop(sim, [])
    finally:
        _TL_FORCED, _TL_BUSY = None, False
        random.setstate(saved)
    saiu = ficam - collections.Counter(sim.hand)
    return saiu, mana_depois



def _tl_dry_run_mv(state, land: str) -> int:
    """MV total das cartas que SAEM da mao se `land` for o terreno jogado (o `_tl_dry_run_mv` de 2026-10-05, agora sobre `_tl_dry_run`)."""
    saiu, _ = _tl_dry_run(state, land)
    return sum(CARD_DB[c].mv for c in saiu.elements() if c in CARD_DB)

def _t1_important(name: str) -> bool:
    """T1_TAPPED_LAND_FIRST: o que conta como 'magia importante do T1' (ver as chaves T1_* no topo do bloco)."""
    if name in LAND_NAMES:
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
    if len(cand) < 2 or not any(_tl_is_tapped(state, n) or (True) for n in cand):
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


def tapped_first_pick(state, lands_in_hand: list) -> str:
    """`lands_in_hand` ja' vem ordenada pelo criterio do proprio deck: a 1a e' o padrao (comportamento antigo)."""
    if _TL_FORCED is not None and _TL_FORCED in lands_in_hand:
        return _TL_FORCED
    default = lands_in_hand[0]
    if not TAPPED_LAND_FIRST_ENABLED or _TL_BUSY or state.turn > TAPPED_LAND_FIRST_MAX_TURN:
        return default
    if T1_TAPPED_LAND_FIRST and state.turn == 1:
        return _t1_land_pick(state, lands_in_hand, default)
    tapped = [n for n in lands_in_hand if _tl_is_tapped(state, n)]
    untapped = [n for n in lands_in_hand if not _tl_is_tapped(state, n)]
    if not tapped or not untapped:
        return default
    mv_virado, mv_desvirado = _tl_dry_run_mv(state, tapped[0]), _tl_dry_run_mv(state, untapped[0])
    if TAPPED_LAND_FIRST_GHOST:
        return default
    if mv_virado >= mv_desvirado:
        state.tapped_land_first_plays_total += 1
        return tapped[0]
    state.tapped_land_skipped_for_play_total += 1
    return untapped[0]


def play_land(state: GameState, log: list):
    if state.lands_played_this_turn >= 1:
        return
    hand_lands = [c for c in state.hand if c in LAND_NAMES]
    if not hand_lands:
        return

    def score(n):
        return 1 if land_enters_tapped(state, n) else 0

    hand_lands.sort(key=score)
    pick = tapped_first_pick(state, hand_lands)
    state.hand.remove(pick)
    state.lands_played_this_turn += 1
    if "sac_fetch_gwu" in CARD_DB[pick].tags:
        basics = [n for n in state.library if n in ("Forest", "Island", "Plains")]
        if basics:
            best = max(basics, key=lambda n: color_scarcity_priority(state, n))
            state.library.remove(best)
            enter_battlefield(state, best, log, tapped=True)
        return
    tapped = land_enters_tapped(state, pick)
    enter_battlefield(state, pick, log, tapped=tapped)
    if tapped:
        state.tapped_land_this_turn = state.battlefield[-1].uid


# ---------------------------------------------------------------------------
# Tamiyo, Field Researcher (planeswalker) + Tamiyo, Inquisitive Student //
# Seasoned Scholar (transform)
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Upkeep
# ---------------------------------------------------------------------------

def try_upkeep(state: GameState, log: list):
    # Forgotten Ancient: "at the beginning of your upkeep, you may move
    # any number of +1/+1 counters from this creature onto other
    # creatures." Achado real: so' o gatilho de CAST ("whenever a player
    # casts a spell, +1/+1 counter on this") estava implementado -- a
    # metade de upkeep (mover pra outra criatura, retriggerando Danny
    # Pink/Simic Ascendancy no destino, ruling real de "mover = por")
    # nunca disparava. Move tudo pro melhor alvo (concentra valor).
    fa = next((p for p in state.battlefield if p.card == "Forgotten Ancient"), None)
    if fa is not None and fa.counters > 0:
        others = [p for p in creatures_in_play(state) if p.uid != fa.uid]
        if others:
            target = max(others, key=lambda p: creature_power(state, p))
            n = fa.counters
            fa.counters = 0
            put_counters(state, target, n, log, source="Forgotten Ancient (move no upkeep)")

    # Noble Heritage: "Commander creatures you own have 'when this enters
    # and at the beginning of your upkeep, each player may put two +1/+1
    # counters on a creature they control...'" Achado real: a clausula de
    # "ganha protecao se o oponente tambem por" e' 📊 (precisa de
    # oponente reagindo), mas a colocacao de 2 contadores em NOSSA PROPRIA
    # criatura e' real e NAO depende de oponente nenhum -- estava
    # incorretamente descartada como 100% estrutural na 1a passada.
    if (any(p.card == "Noble Heritage" for p in state.battlefield) and state.commander_in_play
            and state.turn > (state.commander_cast_turn or 0)):
        target = best_counter_target(state)
        if target is not None:
            put_counters(state, target, 2, log, source="Noble Heritage (upkeep)")

    # Struggle for Project Purity, modo Brotherhood (escolhido por padrao
    # -- Enclave e' 100% 📊, precisa de ataque de oponente pra gerar rad
    # counters, sem nenhum valor numerico nosso): "each opponent draws a
    # card. You draw a card for each card drawn this way." Achado real:
    # carta inteira sem dispatch.
    if any(p.card == "Struggle for Project Purity" for p in state.battlefield):
        force_opponent_draw(state)
        draw_cards(state, 1)


def try_tamiyo_field_researcher(state: GameState, log: list, combat_power_this_turn: int):
    tf = next((p for p in state.battlefield if p.card == "Tamiyo, Field Researcher"), None)
    if tf is None:
        return
    if tf.counters >= 7:
        # -7: "Draw three cards. You get an emblem with 'cast spells from
        # hand without paying their mana costs.'" Ultimate real, uma vez.
        tf.counters -= 7
        draw_cards(state, 3)
        state.tamiyo_emblem_free_cast = True
    else:
        # +1: "choose up to two target creatures... whenever either deals
        # combat damage, draw a card." Aproximado: se causamos dano de
        # combate este turno (quase sempre, sem bloqueio), compra 1 --
        # captura o valor real sem rastrear QUAIS 2 criaturas especificas
        # foram escolhidas (irrelevante num goldfish sem bloqueio).
        tf.counters += 1
        if combat_power_this_turn > 0:
            draw_cards(state, 1)


def try_tamiyo_student_transform(state: GameState, log: list):
    student = next((p for p in state.battlefield
                     if p.card == "Tamiyo, Inquisitive Student // Tamiyo, Seasoned Scholar"), None)
    if student is None or student.is_token:
        return
    if state.cards_drawn_this_turn >= 3:
        state.battlefield.remove(student)
        scholar = Permanent(card="Tamiyo, Seasoned Scholar (transformada)", uid=new_uid(state),
                             entered_turn=state.turn, counters=2)
        if scholar.card not in CARD_DB:
            add(scholar.card, 0, "planeswalker", {"tamiyo_scholar"})
        state.battlefield.append(scholar)


def try_tamiyo_seasoned_scholar(state: GameState, log: list):
    scholar = next((p for p in state.battlefield if p.card == "Tamiyo, Seasoned Scholar (transformada)"), None)
    if scholar is None:
        return
    # -7: "Draw cards equal to half the number of cards in your library,
    # rounded up. You get an emblem with 'You have no maximum hand size.'"
    # Achado real: ramo 100% ausente (so' -3/+2 existiam) -- mesmo padrao
    # do -7 da Tamiyo Field Researcher (que ja era implementado), so'
    # faltava este. Prioridade sobre o -3 quando disponivel (draw de
    # metade da biblioteca > 1 carta de recursao pontual).
    if scholar.counters >= 7:
        scholar.counters -= 7
        n = -(-len(state.library) // 2)  # ceil(len/2)
        draw_cards(state, n)
        state.hand_size_no_max = True  # emblema permanente, mesmo se Tamiyo sair de campo depois
        return
    pool = [c for c in state.graveyard if c in CARD_DB and CARD_DB[c].ctype in ("instant", "sorcery")]
    if pool and scholar.counters >= 3:
        best = max(pool, key=lambda n: CARD_DB[n].mv)
        state.graveyard.remove(best)
        state.hand.append(best)
        scholar.counters -= 3
        state.recursion_events_total += 1
    else:
        scholar.counters += 2  # +2 (defensivo, sem valor numerico ofensivo aqui)


# ---------------------------------------------------------------------------
# Loop de conjuracao / turno
# ---------------------------------------------------------------------------

ROCK_NAMES = {"Sol Ring", "Arcane Signet", "Thought Vessel", "Birds of Paradise", "Elvish Mystic",
              "Devoted Druid", "Faeburrow Elder"}


def try_cast_loop(state: GameState, log: list):
    changed = True
    while changed:
        changed = False
        emblem = getattr(state, "tamiyo_emblem_free_cast", False)
        # Swift Reconfiguration ("enchant creature or Vehicle, vira um
        # Vehicle crew 5 e perde os outros tipos") so' tem uso real
        # contra um alvo de OPONENTE (neutraliza a criatura) -- em nos
        # mesmos so' prejudica (transforma nosso proprio corpo num
        # Vehicle que nao ataca sem crew). Sem oponente pra mirar, nunca
        # conjurada (achado real na varredura de tags orfas: sem essa
        # exclusao, o loop guloso acabaria conjurando nela mesma).
        candidates = [c for c in state.hand if c in CARD_DB and CARD_DB[c].ctype != "land"
                      and c != "Swift Reconfiguration" and (can_cast(state, c) or emblem)]
        if not candidates:
            break

        def prio(c):
            if c == COMMANDER:
                return 0
            if c in ROCK_NAMES:
                return 1
            if CARD_DB[c].ctype == "creature":
                return 2
            if CARD_DB[c].ctype in ("artifact", "enchantment"):
                return 3
            return 4

        pick = min(candidates, key=lambda c: (prio(c), effective_cost(state, c)))
        ctype = CARD_DB[pick].ctype
        cost = 0 if emblem else effective_cost(state, pick)
        if emblem:
            state.hand.remove(pick)
            on_cast_spell(state, pick, log)
            if ctype in ("creature", "artifact", "enchantment"):
                perm = enter_battlefield(state, pick, log)
                if pick == COMMANDER:
                    state.commander_in_play = True
                    state.commander_uid = perm.uid
            elif ctype == "planeswalker":
                enter_battlefield(state, pick, log)
            else:
                state.graveyard.append(pick)
        elif ctype in ("creature", "artifact", "enchantment"):
            cast_permanent(state, pick, log)
        elif ctype == "planeswalker":
            spend_mana(state, cost)
            state.hand.remove(pick)
            on_cast_spell(state, pick, log)
            enter_battlefield(state, pick, log)
        else:
            cast_instant_sorcery(state, pick, log)
        changed = True


def run_turn(state: GameState, log: list, is_last_turn: bool = False):
    state.turn += 1
    state.lands_played_this_turn = 0
    state.tapped_land_this_turn = None
    state.mana_spent_this_turn = 0
    state.bonus_mana_pool = 0
    state.spells_cast_this_turn = 0
    state.bumbleflower_triggers_this_turn = 0
    state.first_counter_this_turn = set()
    state.cards_drawn_this_turn = 0
    state.jolrael_overdrive_active = False  # "ate o fim do turno" -- reseta a cada turno
    for p in state.battlefield:
        p.tapped = False
        p.temp_lifelink = False  # "ate o fim do turno" (Heliod)

    try_upkeep(state, log)
    draw_cards(state, 1)
    play_land(state, log)
    try_cast_commander(state, log)
    try_cast_loop(state, log)
    try_activated_abilities(state, log)
    try_cast_loop(state, log)

    combat_power_estimate = sum(creature_power(state, p) for p in creatures_in_play(state)
                                 if p.entered_turn < state.turn or "haste" in CARD_DB[p.card].tags)
    try_tamiyo_field_researcher(state, log, combat_power_estimate)
    try_tamiyo_seasoned_scholar(state, log)

    combat_step(state, log)

    try_cast_loop(state, log)
    try_tamiyo_student_transform(state, log)

    if is_last_turn:
        # Walking Ballista: "Remove a +1/+1 counter from this creature: It
        # deals 1 damage to any target." Achado real: ramo 100% ausente
        # (so' a entrada com X contadores e o {4}: por contador estavam
        # implementados). Sem mais turnos pra atacar de novo, converter os
        # contadores restantes em dano direto (oponente e' "any target"
        # valido) maximiza o dano real medido em vez de deixa-los parados
        # sem uso no fim da simulacao -- nos turnos anteriores manter os
        # contadores pra atacar repetidamente e' estritamente melhor
        # (mais dano ao longo de varios turnos), entao so' converte aqui.
        ballista = next((p for p in state.battlefield if p.card == "Walking Ballista"), None)
        if ballista is not None and ballista.counters > 0:
            proxy_burn(state, ballista.counters)
            ballista.counters = 0

    # Achado real: Twenty-Toed Toad diz "your maximum hand size is
    # TWENTY" (um numero fixo, nao "sem maximo") mas estava jogado no
    # mesmo balde "no_max_hand" de Reliquary Tower/Thought Vessel/Wizard
    # Class (essas sim, literalmente sem maximo) -- sem essas 3 fontes
    # verdadeiras em campo, o Toad sozinho deveria limitar a mao em 20,
    # nao em 99 (nunca prejudicou nenhuma metrica pra baixo, mas nao
    # batia com o oraculo real).
    if any(p.card in ("Reliquary Tower", "Thought Vessel", "Wizard Class") for p in state.battlefield):
        state.hand_size_no_max = True
    max_hand = 99 if state.hand_size_no_max else (
        20 if any(p.card == "Twenty-Toed Toad" for p in state.battlefield) else 7)
    while len(state.hand) > max_hand:
        worst = min(state.hand, key=lambda c: CARD_DB[c].mv if c in CARD_DB else 0)
        state.hand.remove(worst)
        state.graveyard.append(worst)

    # Wilderness Reclamation: "untap all lands you control at end step" --
    # so' tem valor real segurando mana pra responder DURANTE o turno do
    # oponente (instant speed) -- sem turno de oponente simulado, toda a
    # mana ja e' gasta no nosso proprio turno pelo loop guloso de
    # conjuracao; 📊 estrutural, documentado (nao e' julgamento de valor,
    # e' a ausencia real de janela pra usar o mana extra).

    non_treasure_mana = lands_available(state) + rocks_mana(state) + state.bonus_mana_pool
    treasures_used = max(0, state.mana_spent_this_turn - non_treasure_mana)
    state.treasures = max(0, state.treasures - treasures_used)


# ---------------------------------------------------------------------------
# Decklist
# ---------------------------------------------------------------------------

DECKLIST_TEXT = """
1 Adarkar Wastes
1 Barkchannel Pathway // Tidechannel Pathway
1 Bountiful Promenade
1 Breeding Pool
1 Brushland
1 Command Tower
1 Deserted Beach
1 Exotic Orchard
1 Flooded Grove
3 Forest
1 Glacial Fortress
1 Hallowed Fountain
3 Island
1 Oakhollow Village
1 Overflowing Basin
1 Overgrown Farmland
3 Plains
1 Prairie Stream
1 Reliquary Tower
1 Sea of Clouds
1 Seachrome Coast
1 Seaside Citadel
1 Skycloud Expanse
1 Sungrass Prairie
1 Sunpetal Grove
1 Temple Garden
1 Tranquil Landscape
1 Vineglimmer Snarl
1 Yavimaya Coast
1 An Offer You Can't Refuse
1 Arcane Signet
1 Beza, the Bounding Spring
1 Birds of Paradise
1 Brazen Borrower // Petty Theft
1 Chasm Skulker
1 Coiling Oracle
1 Communal Brewing
1 Cultivate
1 Cyclonic Rift
1 Danny Pink
1 Deepglow Skate
1 Devoted Druid
1 Drumbellower
1 Elvish Mystic
1 Esper Sentinel
1 Faeburrow Elder
1 Faerie Mastermind
1 Farseek
1 Fellwar Stone
1 Forgotten Ancient
1 Fractured Identity
1 Generous Gift
1 Heliod, Sun-Crowned
1 Illusionist's Gambit
1 Jolrael, Mwonvuli Recluse
1 Kalonian Hydra
1 Kodama of the West Tree
1 Kodama's Reach
1 Kwain, Itinerant Meddler
1 Lightning Greaves
1 Long River's Pull
1 Loran of the Third Path
1 Managorger Hydra
1 Mangara, the Diplomat
1 Noble Heritage
1 Obscuring Haze
1 Path to Exile
1 Peerless Recycling
1 Ponder
1 Pongify
1 Psychosis Crawler
1 Rhystic Study
1 Rishkar, Peema Renegade
1 Simic Ascendancy
1 Slip Out the Back
1 Smothering Tithe
1 Sol Ring
1 Struggle for Project Purity
1 Swan Song
1 Swift Reconfiguration
1 Swiftfoot Boots
1 Swords to Plowshares
1 Tamiyo, Field Researcher
1 Tamiyo, Inquisitive Student // Tamiyo, Seasoned Scholar
1 Tempt with Bunnies
1 Tempt with Discovery
1 The Ozolith
1 Thought Vessel
1 Twenty-Toed Toad
1 Walking Ballista
1 Wedding Ring
1 Wilderness Reclamation
1 Wizard Class
"""


def parse_decklist(text: str) -> list:
    cards = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        n, name = line.split(" ", 1)
        cards.extend([name] * int(n))
    return cards


BASE_LIBRARY = parse_decklist(DECKLIST_TEXT)
assert len(BASE_LIBRARY) == 99, f"esperado 99 cartas na biblioteca, achei {len(BASE_LIBRARY)}"
for _card_name in set(BASE_LIBRARY):
    assert _card_name in CARD_DB, f"carta na decklist sem entrada no CARD_DB: {_card_name}"


def should_keep(hand: list, mulligans: int) -> bool:
    lands = sum(1 for c in hand if c in LAND_NAMES)
    if mulligans >= 3:
        return True
    if lands < 2 or lands > 5:
        return False
    return True


def bottom_priority(card: str) -> int:
    if card in LAND_NAMES:
        return 0
    return CARD_DB[card].mv if card in CARD_DB else 1


# ---------------------------------------------------------------------------
# MODO DE RESILIENCIA (interacao de oponente) — 2026-09-21
# ---------------------------------------------------------------------------
# Porte completo do design FINAL ja' validado nos outros decks desta sessao
# (Megatron/Ur-Dragon/Hei Bai/Edgar Markov/Ulalek/Toph/Prismatic Bridge/
# Maralen/Rat King Verminister/Vihaan/Nekusar/Azula/Beorn/Thranduil). 7
# categorias padronizadas (removal/attack/discard/wipe/graveyard-wipe/
# graveyard-snipe/counterspell), 1 rolagem "algum wipe acontece" + escolha
# ponderada de 1 TIPO so', gate de atencao por oponente, supressao de
# ataque pos-wipe simetrico.
#
# Diferenca de arquitetura vs os outros decks: `state.battlefield` aqui e'
# uma lista de objetos `Permanent` (uid, card, counters...), nao de
# strings -- `remove_permanent`/os candidatos de wipe trabalham com o
# objeto Permanent direto (nunca so' o nome), mesmo padrao ja usado por
# `leave_battlefield`/`creatures_in_play` no resto do arquivo.
#
# Modo OPCIONAL e completamente separado (`simulate_one_with_
# interaction`), nunca chamado por `simulate_one`/`run_batch` padrao.

NUM_OPPONENTS = 3  # premissa declarada (mesa de 4), mesma convencao dos outros decks

INTERACTION_SETUP_TURNS = 2
# Turnos 1-2 sao sempre setup, sem chance de reacao nenhuma -- o oponente
# ainda nao tem motivo/mana pra reagir.


def interaction_chance(state: GameState) -> float:
    """Formula compartilhada de 'chance do oponente reagir esse turno' --
    identica aos outros decks: escala com o impacto do meu proprio board
    (permanentes nao-terreno em campo)."""
    board_impact = sum(1 for p in state.battlefield if p.card not in LAND_NAMES)
    return min(0.10 + 0.03 * board_impact, 0.75)


OPPONENT_ATTENTION_CHANCE = 1.0 / NUM_OPPONENTS
# Gate de "esse oponente esta' de olho em mim esse turno" -- chance BASE
# de que um turno de oponente qualquer seja sobre MIM, antes de qualquer
# ajuste por ameaca de board (que ja' fica dentro de `interaction_
# chance()`). Rolado 1x no INICIO de `try_smart_opponent_turn`, antes de
# qualquer categoria.

POST_WIPE_ATTACK_HASTE_FACTOR = 0.15
# Board wipe e' SIMETRICO -- acerta TODA criatura da mesa, nao so' as
# minhas. Se um wipe ja' aconteceu NESTA RODADA (`state.wiped_this_
# round`), TODOS os turnos de oponente restantes na mesma rodada tambem
# ficam sem criaturas de verdade pra atacar -- exceto por haste.

BOARD_WIPE_CHANCE_FACTOR = 0.4
ARTIFACT_WIPE_CHANCE_FACTOR = 0.2
ENCHANTMENT_WIPE_CHANCE_FACTOR = 0.15
GRAVEYARD_WIPE_CHANCE_FACTOR = 0.4
GRAVEYARD_SNIPE_CHANCE_FACTOR = 0.5
COUNTERSPELL_CHANCE_FACTOR = 0.5
WIPE_TYPE_WEIGHTS = {
    "creature": BOARD_WIPE_CHANCE_FACTOR,
    "artifact": ARTIFACT_WIPE_CHANCE_FACTOR,
    "enchantment": ENCHANTMENT_WIPE_CHANCE_FACTOR,
}
TOTAL_WIPE_CHANCE_FACTOR = sum(WIPE_TYPE_WEIGHTS.values())

INTERACTION_ENGINE_PRIORITY = [
    "Smothering Tithe",
    "Forgotten Ancient",
    "Managorger Hydra",
    "Danny Pink",
    "Heliod, Sun-Crowned",
    "Simic Ascendancy",
    "Kalonian Hydra",
    "The Ozolith",
    "Rhystic Study",
    "Psychosis Crawler",
]
# Lista curada por prioridade (a mais critica primeiro) -- so' cartas que
# sao motor RECORRENTE de valor real (treasure/draw/contador a cada magica
# conjurada/dano a cada compra/condicao de vitoria alternativa), nao
# corpos grandes isolados. Rhystic Study entra apesar de ser 📊 no
# simulador (precisa de spell de oponente pra gerar draw numerico aqui) --
# e' uma das cartas de maior valor REAL do formato (Regra #5 do CLAUDE.md:
# a analise prioriza o deck real, nao so o que o simulador materializa), e
# um oponente de verdade prioriza remove-la mesmo que este simulador
# solo nao capture o numero. Wedding Ring fica DE FORA de proposito --
# "target opponent creates a copy" nao gera NENHUM valor mensuravel pro
# nosso lado (📊 puro, ver `resolve_etb`). O proprio comandante fica DE
# FORA de proposito -- ja' tem categoria dedicada (`try_smart_opponent_
# counter`, mira o CAST dela especificamente) e remocao pontual nao a
# mata de verdade mesmo (vai pra zona de comando via `remove_permanent`,
# recastavel depois pagando a taxa CR 903.8 de novo), entao um oponente
# esperto prefere gastar a remocao pontual numa peca irrecuperavel.

OPPONENT_ATTACKER_PROFILES = [
    ("Knight Token", 2), ("Saproling Token", 1), ("Vampire Token", 1),
    ("Zombie Token", 2), ("Soldier Token", 1), ("Goblin Token", 1),
    ("Elemental Token", 3),
]
# Mesmos perfis genericos ja' validados nos outros decks -- sem
# toughness, este arquivo nao modela bloqueio de um oponente de verdade.
# Todo ataque conecta.


def try_smart_opponent_removal(state: GameState) -> Optional[str]:
    """Remocao 'inteligente' -- mira sempre a peca-motor de maior
    prioridade presente em campo (`INTERACTION_ENGINE_PRIORITY`), nunca
    aleatorio."""
    if state.interaction_rng is None or state.turn <= INTERACTION_SETUP_TURNS:
        return None
    target_name = next((n for n in INTERACTION_ENGINE_PRIORITY
                         if any(p.card == n for p in state.battlefield)), None)
    if target_name is None:
        return None
    if state.interaction_rng.random() >= interaction_chance(state):
        return None
    target_perm = next(p for p in state.battlefield if p.card == target_name)
    remove_permanent(state, target_perm, source="opponent_removal")
    state.smart_removals_total += 1
    state.smart_removal_log.append((state.turn, target_name))
    return target_name


def try_smart_opponent_attack(state: GameState) -> Optional[str]:
    """Ataque de oponente -- SEM bloqueio (limitacao estrutural: este
    arquivo nao modela bloqueio de um oponente de verdade, so' gatilhos
    de 'EU ataquei'). Sempre conecta em `state.life`.

    Se `state.wiped_this_round` (algum wipe ja' disparou nesta rodada, de
    qualquer oponente, incluindo este mesmo turno) a chance cai pra
    `POST_WIPE_ATTACK_HASTE_FACTOR` -- representa so' um atacante com
    haste conjurado DEPOIS do wipe."""
    if state.interaction_rng is None or state.turn <= INTERACTION_SETUP_TURNS:
        return None
    chance = interaction_chance(state) * (POST_WIPE_ATTACK_HASTE_FACTOR if state.wiped_this_round else 1.0)
    if state.interaction_rng.random() >= chance:
        return None
    name, power = state.interaction_rng.choice(OPPONENT_ATTACKER_PROFILES)
    state.life -= power
    state.smart_attacks_taken_total += 1
    state.smart_attack_log.append((state.turn, name))
    return name


def try_smart_opponent_discard(state: GameState) -> Optional[str]:
    """Discard aleatorio -- mesma logica dos outros decks (alvo puramente
    ao acaso na mao, sem filtro nenhum)."""
    if state.interaction_rng is None or state.turn <= INTERACTION_SETUP_TURNS:
        return None
    if not state.hand:
        return None
    if state.interaction_rng.random() >= interaction_chance(state):
        return None
    target = state.interaction_rng.choice(state.hand)
    state.hand.remove(target)
    state.graveyard.append(target)
    state.smart_discards_total += 1
    state.smart_discard_log.append((state.turn, target))
    return target


def try_smart_opponent_wipe(state: GameState) -> Optional[list]:
    """Board wipe ('destroy all creatures'/'destroy all artifacts'/
    'destroy all enchantments') -- destroi TODOS os meus permanentes do
    tipo escolhido de uma vez via `remove_permanent` (que ja' trata
    comandante->zona de comando, CR 903.9a, e Ozolith/Chasm Skulker via
    `leave_battlefield`). Ms. Bumbleflower e' uma Creature (nunca artefato/
    encantamento), entao so' e' alvo do wipe de criatura -- exatamente
    como deveria (ela genuinamente morre nesse caso, so' depois volta pra
    zona de comando, taxada +{2} na proxima vez).

    Design de 2 passos (nao 3 rolagens independentes): 1) rola 1x se ALGUM
    wipe acontece esse turno de oponente, chance = `interaction_chance() *
    TOTAL_WIPE_CHANCE_FACTOR`; 2) SO' se isso disparar, escolhe qual TIPO
    de sweeper via escolha ponderada (`state.interaction_rng.choices`)
    restrita aos tipos que tem pelo menos 1 alvo legal em campo."""
    if state.interaction_rng is None or state.turn <= INTERACTION_SETUP_TURNS:
        return None
    if state.interaction_rng.random() >= interaction_chance(state) * TOTAL_WIPE_CHANCE_FACTOR:
        return None
    candidates = {
        "creature": [p for p in state.battlefield if is_creature_now(state, p)],
        "artifact": [p for p in state.battlefield if is_artifact_card(p.card)],
        "enchantment": [p for p in state.battlefield if is_enchantment_card(p.card)],
    }
    available = [t for t in candidates if candidates[t]]
    if not available:
        return None
    wipe_type = state.interaction_rng.choices(available, weights=[WIPE_TYPE_WEIGHTS[t] for t in available])[0]
    targets = candidates[wipe_type]
    hit_creature = wipe_type == "creature"
    names = [p.card for p in targets]
    for p in list(targets):
        remove_permanent(state, p, source=f"opponent_{wipe_type}_wipe")
    if wipe_type == "creature":
        state.smart_wipes_total += 1
        state.smart_wipe_log.append((state.turn, names))
    elif wipe_type == "artifact":
        state.smart_artifact_wipes_total += 1
        state.smart_artifact_wipe_log.append((state.turn, names))
    else:
        state.smart_enchantment_wipes_total += 1
        state.smart_enchantment_wipe_log.append((state.turn, names))
    if hit_creature:
        state.wiped_this_round = True
    return names


def try_smart_opponent_graveyard_wipe(state: GameState) -> Optional[list]:
    """Graveyard hate, modelo MASS EXILE (Bojuka Bog/Soul-Guide
    Lantern-style) -- dispara NO MAXIMO 1x por partida inteira
    (`state.graveyard_wipe_used`)."""
    if state.interaction_rng is None or state.turn <= INTERACTION_SETUP_TURNS:
        return None
    if state.graveyard_wipe_used or not state.graveyard:
        return None
    if state.interaction_rng.random() >= interaction_chance(state) * GRAVEYARD_WIPE_CHANCE_FACTOR:
        return None
    exiled = state.graveyard[:]
    state.graveyard.clear()
    state.graveyard_wipe_used = True
    state.smart_graveyard_wipes_total += 1
    state.smart_graveyard_wipe_log.append((state.turn, exiled))
    return exiled


def try_smart_opponent_graveyard_snipe(state: GameState) -> Optional[str]:
    """Graveyard hate, modelo EXILIO DE CARTA UNICA (Scavenging
    Ooze/Cease-style) -- repetivel todo turno. Alvo SMART: maior MV entre
    criatura no cemiterio."""
    if state.interaction_rng is None or state.turn <= INTERACTION_SETUP_TURNS:
        return None
    candidates = [c for c in state.graveyard if c in CARD_DB and is_creature_card(c)]
    if not candidates:
        return None
    if state.interaction_rng.random() >= interaction_chance(state) * GRAVEYARD_SNIPE_CHANCE_FACTOR:
        return None
    target = max(candidates, key=lambda c: CARD_DB[c].mv)
    state.graveyard.remove(target)
    state.smart_graveyard_snipes_total += 1
    state.smart_graveyard_snipe_log.append((state.turn, target))
    return target


def try_smart_opponent_counter(state: GameState) -> bool:
    """Counterspell -- so' mira a conjuracao da propria Ms. Bumbleflower
    (mesma logica dos outros decks: o motor inteiro do deck depende dela
    resolver -- gatilho de "cast a spell" que forca compra do oponente +
    poe contador + eventualmente compra 2). Chamada de dentro de
    `try_cast_commander()` no exato momento do cast (unica funcao que de
    fato coloca o comandante em campo) -- nao do loop de `simulate_one_
    with_interaction`, so' faz sentido no exato momento do cast, dentro
    do MEU turno."""
    if state.interaction_rng is None or state.turn <= INTERACTION_SETUP_TURNS:
        return False
    if state.interaction_rng.random() >= interaction_chance(state) * COUNTERSPELL_CHANCE_FACTOR:
        return False
    state.smart_counters_total += 1
    state.smart_counter_log.append(state.turn)
    return True


def try_smart_opponent_turn(state: GameState):
    """Simula O TURNO DE UM oponente dentro da rodada entre os meus turnos
    (Regra #6 do CLAUDE.md: bug de orquestracao de turno que auditoria
    carta-a-carta nao pega). Chamada `NUM_OPPONENTS` vezes por rodada -- um
    wipe de um oponente ANTERIOR na rodada continua afetando corretamente
    o ataque de um oponente POSTERIOR na MESMA rodada (chamadas em
    sequencia, mesmo `state`).

    Gate de atencao: antes de rolar QUALQUER categoria, este turno de
    oponente precisa passar em `OPPONENT_ATTENTION_CHANCE`. Wipe e ataque
    nao precisam de exclusao mutua manual aqui: `try_smart_opponent_
    attack` ja' se auto-regula via `state.wiped_this_round` (setado por
    `try_smart_opponent_wipe`, que roda antes, dentro desta mesma
    chamada)."""
    if state.turn > INTERACTION_SETUP_TURNS and state.interaction_rng.random() >= OPPONENT_ATTENTION_CHANCE:
        return
    try_smart_opponent_wipe(state)
    try_smart_opponent_attack(state)
    try_smart_opponent_graveyard_wipe(state)
    try_smart_opponent_graveyard_snipe(state)
    try_smart_opponent_removal(state)
    try_smart_opponent_discard(state)


def simulate_one_with_interaction(seed: int, turns: int = 10) -> GameState:
    """Mesmo goldfish de `simulate_one`, mas com `NUM_OPPONENTS` turnos de
    oponente de verdade simulados (`try_smart_opponent_turn`) a cada
    rodada entre os meus turnos. Counterspell (7a categoria) NAO mora
    neste loop -- ver `try_smart_opponent_counter`, chamada de dentro de
    `try_cast_commander()` no exato momento do cast do comandante.

    NUNCA chamado por `run_batch`/`simulate_one` padrao (nem o loop aqui,
    nem o counter dentro de `try_cast_commander` -- ambos ficam inertes
    sem `interaction_rng`)."""
    rnd = random.Random(seed)
    state = GameState(rng=rnd, interaction_rng=random.Random(seed + 999_999))
    state.library = BASE_LIBRARY[:]
    rnd.shuffle(state.library)
    mulligan(state)

    log = []
    for i in range(turns):
        run_turn(state, log, is_last_turn=(i == turns - 1))
        state.wiped_this_round = False
        for _ in range(NUM_OPPONENTS):
            try_smart_opponent_turn(state)
        if state.won_via_ascendancy or state.won_via_toad:
            break
    return state


def run_batch_with_interaction(n: int = 2000, turns: int = 10, seed_base: int = 6_000_000):
    """Batch do modo de resiliencia -- reporta so' as metricas relevantes
    pra 'o motor aguenta perder a peca central?', nao duplica o relatorio
    inteiro do `run_batch` padrao."""
    states = [simulate_one_with_interaction(seed_base + i, turns=turns) for i in range(n)]

    def avg(vals):
        return sum(vals) / len(vals) if vals else 0.0

    print(f"n={n}, seed_base={seed_base}, turns={turns} (MODO RESILIENCIA -- wipe + graveyard hate + "
          f"remocao + ataque + discard aleatorio + counterspell de oponente)")
    print(f"Avg counterspells sofridos (so' mira a conjuracao da Ms. Bumbleflower): "
          f"{avg([s.smart_counters_total for s in states]):.2f}")
    cmd_cast = [s.commander_cast_turn for s in states if s.commander_cast_turn is not None]
    print(f"  -- Turno medio de conjuracao QUE RESOLVEU: {avg(cmd_cast):.2f} | "
          f"nunca resolveu em {turns} turnos: {100*(n-len(cmd_cast))/n:.1f}%")
    print(f"Avg commander_cast_count final (recasts pagando taxa CR 903.8): "
          f"{avg([s.commander_cast_count for s in states]):.2f}")
    print(f"Avg board wipes sofridos: {avg([s.smart_wipes_total for s in states]):.2f}")
    print(f"Avg artifact wipes sofridos: {avg([s.smart_artifact_wipes_total for s in states]):.2f}")
    print(f"Avg enchantment wipes sofridos: {avg([s.smart_enchantment_wipes_total for s in states]):.2f}")
    gy_wiped = sum(1 for s in states if s.smart_graveyard_wipes_total > 0)
    print(f"Partidas com graveyard wipe sofrido (no maximo 1x/partida): {100*gy_wiped/n:.1f}%")
    print(f"Avg graveyard snipes sofridos (sempre a maior MV criatura): "
          f"{avg([s.smart_graveyard_snipes_total for s in states]):.2f}")
    print(f"Avg remocoes inteligentes sofridas: {avg([s.smart_removals_total for s in states]):.2f}")
    print(f"Avg ataques sofridos: {avg([s.smart_attacks_taken_total for s in states]):.2f}")
    print(f"Avg vida final: {avg([s.life for s in states]):.2f}")
    print(f"Avg descartes sofridos: {avg([s.smart_discards_total for s in states]):.2f}")
    return states


# ---------------------------------------------------------------------------
# Mulligan
# ---------------------------------------------------------------------------

def mulligan(state: GameState):
    # Achado real 2026-09-18 (mesma convencao dos goldfishes manuais do
    # usuario no Archidekt): 1o mulligan e' GRATIS -- so' a partir do 2o
    # entra a punicao real do London Mulligan.
    mulls = 0
    while True:
        hand = state.library[:7]
        rest = state.library[7:]
        if should_keep(hand, mulls) or mulls >= 4:
            penalty = max(0, mulls - 1)
            ordered = sorted(hand, key=bottom_priority, reverse=True)
            bottom = ordered[:penalty]
            keep = ordered[penalty:]
            state.hand = keep
            state.library = rest + bottom
            state.mulligans = mulls
            return
        mulls += 1
        state.rng.shuffle(state.library)


# ---------------------------------------------------------------------------
# Simulacao
# ---------------------------------------------------------------------------

def simulate_one(seed: int, turns: int = 10) -> GameState:
    rnd = random.Random(seed)
    state = GameState(rng=rnd)
    state.library = BASE_LIBRARY[:]
    rnd.shuffle(state.library)
    mulligan(state)

    log = []
    for i in range(turns):
        run_turn(state, log, is_last_turn=(i == turns - 1))
        if state.won_via_ascendancy or state.won_via_toad:
            break
    return state


def run_batch(n: int, seed_base: int = 1_000_000, turns: int = 10, out_path: str = None):
    results = []
    exceptions = 0
    for i in range(n):
        try:
            state = simulate_one(seed_base + i, turns=turns)
            results.append(state)
        except Exception as e:
            exceptions += 1
            if exceptions <= 5:
                print(f"EXCEPTION seed={seed_base + i}: {e}")
    print(f"Rodadas: {n}, excecoes: {exceptions}")
    if not results:
        return results

    def avg(fn):
        return statistics.mean(fn(s) for s in results)

    print(f"Dano proxy medio: {avg(lambda s: s.proxy_damage_total):.1f}")
    print(f"Dano proxy mediano: {statistics.median(s.proxy_damage_total for s in results):.1f}")
    print(f"Dano proxy max: {max(s.proxy_damage_total for s in results)}")
    print(f"Cartas compradas extra (media): {avg(lambda s: s.cards_drawn_extra):.1f}")
    print(f"Compras forcadas do oponente (media): {avg(lambda s: s.opponent_forced_draws_total):.1f}")
    print(f"Treasures criados (media): {avg(lambda s: s.treasures_created_total):.1f}")
    print(f"Contadores colocados (media): {avg(lambda s: s.counters_placed_total):.1f}")
    print(f"Vida ganha (media): {avg(lambda s: s.life_gained_total):.1f}")
    print(f"Interacao jogada (media): {avg(lambda s: s.interaction_plays):.1f}")
    print(f"Mulligans (media): {avg(lambda s: s.mulligans):.2f}")
    cmd_dmg = sum(1 for s in results if s.commander_damage_win)
    print(f"Auto-win via commander damage (21+ da propria Ms. Bumbleflower, CR 903.10a): {100*cmd_dmg/n:.1f}% "
          f"| Dano de commander acumulado (media): {avg(lambda s: s.commander_damage_dealt):.2f}")
    print(f"Vitorias via Simic Ascendancy: {sum(1 for s in results if s.won_via_ascendancy)}/{n}")
    print(f"Vitorias via Twenty-Toed Toad: {sum(1 for s in results if s.won_via_toad)}/{n}")
    print(f"Biblioteca esgotada em: {sum(1 for s in results if s.library_emptied)}/{n}")

    if out_path:
        with open(out_path, "w") as f:
            for s in results:
                row = {
                    "proxy_damage_total": s.proxy_damage_total,
                    "cards_drawn_extra": s.cards_drawn_extra,
                    "opponent_forced_draws_total": s.opponent_forced_draws_total,
                    "treasures_created_total": s.treasures_created_total,
                    "counters_placed_total": s.counters_placed_total,
                    "life_gained_total": s.life_gained_total,
                    "interaction_plays": s.interaction_plays,
                    "mulligans": s.mulligans,
                    "won_via_ascendancy": s.won_via_ascendancy,
                    "won_via_toad": s.won_via_toad,
                    "library_emptied": s.library_emptied,
                }
                f.write(json.dumps(row) + "\n")
    return results


if __name__ == "__main__":
    import os
    out = os.path.join(os.path.dirname(__file__), "bumbleflower_v1_runs.jsonl")
    run_batch(3000, seed_base=1_000_000, turns=8, out_path=out)
