"""
Goldfish simulator — Fire Lord Azula (Grixis — U/B/R)

Construido do zero em 2026-09-02, mesma disciplina de "compile TUDO" desta
sessao (Kutzil foi o primeiro dos 4 decks sem simulador, este e' o segundo).

Fonte de dados: oraculo real das 84 cartas nao-basicas + comandante,
buscado ao vivo via Scryfall (`POST /cards/collection` em 2 lotes +
`/cards/named` pros 2 MDFCs e pra "Seething Song" isolada — a mesma
ambiguidade de nome ja documentada em `auditoria.md`: a lista tem
"Seething Song" classica E "Blazing Firesinger // Seething Song", IDs
diferentes, cartas fisicas distintas), nao memoria nem so' a `auditoria.md`
anterior (que e' boa, mas foi escrita antes desta leitura linha-a-linha).

======================================================================
MOTOR REAL DESTE DECK (verificado via Scryfall, nao decorado)
======================================================================
Fire Lord Azula ({1}{U}{B}{R}, 4/4): Firebending 2 ("whenever this
attacks, add RR, dura ate fim de combate") + "whenever you cast a spell
while Azula is attacking, copy that spell, pode escolher novos alvos".

Este e' um deck spellslinger/storm de verdade, nao um deck de criaturas —
CMC medio 2.35, 41/62 nao-terrenos custam 1-2 mana. O motor central tem
3 camadas que se multiplicam:

1. **Storm real** (Grapeshot): copia a magica pra cada spell conjurada
   ANTES dela no turno — implementado com contador real
   `spells_cast_this_turn`, incrementado em `on_spell_event(..., "cast")`.

2. **Magecraft** (Archmage Emeritus compra, Storm-Kiln Artist cria
   Treasure, Veyran se buffa +1/+1) — dispara em CAST **e** em COPY.

3. **Motor de copia composto** (a parte mais complexa e mais real deste
   deck): Zada, Hedron Grinder ("magica que alveja SO' Zada -> copia pra
   cada OUTRA criatura que a magica poderia alvejar") + Azula ("magica
   conjurada enquanto ataca -> copia") sao ambas "triggered abilities de
   um permanente que controlo, causadas por conjurar/copiar instant ou
   sorcery" — e Veyran diz exatamente isso: "If you casting or copying an
   instant or sorcery spell causes a triggered ability of a permanent you
   control to trigger, that ability triggers an additional time." Ou
   seja, **Veyran DOBRA os gatilhos do Zada e da Azula tambem**, nao so' o
   proprio Magecraft dela (e dobra o proprio Magecraft dela tambem — e'
   uma interacao real conhecida, confirmada por ruling: a habilidade dela
   e' ela mesma um "triggered ability de um permanente que controlo").
   Implementado como `veyran_multiplier(state)` (2 se Veyran em campo, 1
   caso contrario), aplicado a: draws do Archmage Emeritus, Treasures do
   Storm-Kiln Artist, o proprio +1/+1 da Veyran, o numero de copias do
   Zada, e o numero de copias da Azula. NAO aplicado ao Storm (Storm e'
   uma habilidade da MAGICA, nao de um permanente) nem a gatilhos que nao
   vem de conjurar/copiar instant/sorcery.

Como o combate deste deck e' goldfish (sem bloqueio), "qual criatura
especifica recebeu qual bonus" nunca importa pro dano total — so' o poder
agregado do ataque importa. Por isso as magicas de alvo unico (cantrips e
combat tricks) sao resolvidas com um dicionario `creature_power_mods`
(nome -> {"add", "mult"}) em vez de objetos `Permanent` completos (que o
Kutzil/Toph precisam pra contadores +1/+1 persistentes — este deck nao
tem contadores persistentes reais em criaturas, so' pump-ate-fim-de-turno
e o dobro-de-poder pontual do Bulk Up/Unleash Fury).

Simplificacoes documentadas (nao inventadas — omissoes explicitas):
- Sem oponente real: todo dano e' `proxy_damage_total` agregado (numero
  flat, sem multiplicador de N-oponentes — convencao da MAIORIA dos
  simuladores desta sessao, ex.: Kutzil/Toph/Beorn, nao a convencao
  especifica do Megatron que assumia mesa de 4 pra suas proprias magicas
  "each opponent"; este deck nao tem premissa de tamanho de mesa
  declarada na auditoria).
- Innocent Blood ("each player sacrifices a creature") — Regra 1 da
  sessao: wipe simetrico sem oponente real modelado = so' conta como
  `interaction_plays`, sem sacrificio real executado (mesmo quando o
  efeito tecnicamente nos atingiria sozinhos tambem).
- Chandra's Ignition ("target creature you control deals damage equal to
  its power to each OTHER creature and each opponent") — mesma logica:
  atinge nossas proprias outras criaturas tambem (sem oponente pra
  tambem atingir), Regra 1 aplica, so' conta o dano proxy (representando
  "each opponent"), sem destruir as proprias criaturas.
- Kediss, Emberclaw Familiar ("replica dano de combate do comandante pra
  cada OUTRO oponente") — sem contagem de N-oponentes neste arquivo (ver
  acima), fica 📊 estrutural: o corpo 1/1 dele e' real (soma poder de
  ataque), a clausula de replicacao nao tem numero pra manifestar no
  modelo flat.
- Contramagicas (Counterspell, Wash Away, An Offer You Can't Refuse) e
  remocao pontual sem alvo (Chaos Warp, Path-style) — 📊 `interaction_plays`,
  precisam de spell/permanente de oponente real.
- Exotic Orchard — proxy (EXOTIC_ORCHARD_PROXY, decisao do usuario em 2026-11-11): sem terrenos de
  oponente modelados, gera mana de qualquer cor da identidade do comandante (U/B/R), como Kutzil,
  Megatron e Prismatic Bridge. ANTES (leitura literal com 0 terrenos de oponente): 0 cor.
- Firebender Ascension (quest counters via "ataque causa uma triggered
  ability disparar") e Fire Nation Palace (firebending 4 concedido) —
  implementados de forma real mas aproximada (ver comentarios inline nos
  pontos de despacho) — mesmo padrao de aproximacao documentada usado em
  Ba Sing Se/Tale of Katara no Kutzil.
- Narset's Reversal / Reiterate — cast real (copiam Grapeshot no fim do
  turno pra empilhar mais um lote de dano de storm), mas sem loop
  recursivo de buyback indefinido (aplicado no maximo 1x cada por turno,
  decisao de escopo documentada, nao valor).
- Combate: "ataca" = sem doenca de invocacao pra permanentes que ja
  estavam em campo no inicio do turno (convencao de todos os simuladores
  desta biblioteca). Sem bloqueio real modelado.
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
    pips: dict = field(default_factory=dict)
    produces: frozenset = field(default_factory=frozenset)


CARD_DB: dict[str, Card] = {}


def add(name, mv, ctype, tags=(), power=0, pips=None, produces=None):
    CARD_DB[name] = Card(name=name, mv=mv, ctype=ctype, tags=frozenset(tags), power=power,
                          pips=dict(pips or {}), produces=frozenset(produces or ()))


COMMANDER = "Fire Lord Azula"
add(COMMANDER, 4, "creature", {"commander", "firebending2", "azula_copy_trigger"}, power=4,
    pips={"U": 1, "B": 1, "R": 1})

# --- Rampa/mana ------------------------------------------------------------
add("Arcane Signet", 2, "artifact", {"rock_identity"})
add("Sol Ring", 1, "artifact", {"rock_cc"})
add("Talisman of Dominance", 2, "artifact", {"rock_pain_ub"})
add("Tablet of Discovery", 3, "artifact", {"tablet_discovery", "rock_r_or_rr_instsorc"})

# --- Treasure/draw (spellslinger) -------------------------------------------
add("Abandon Attachments", 2, "instant", {"discard_opt_draw2"}, pips={"U/R": 1})
add("An Offer You Can't Refuse", 1, "instant", {"interaction_counter_noncreature"}, pips={"U": 1})
add("Ancestors' Aid", 2, "instant", {"single_target_pump", "make_treasure1"}, pips={"R": 1})
add("Big Score", 4, "instant", {"discard_cost_draw2_treasure2"}, pips={"R": 1})
add("Demand Answers", 2, "instant", {"sac_artifact_or_discard_draw2"}, pips={"R": 1})
add("Unexpected Windfall", 4, "instant", {"discard_cost_draw2_treasure2"}, pips={"R": 2})
add("Storm-Kiln Artist", 4, "creature", {"magecraft_treasure", "pump_per_artifact"}, power=2, pips={"R": 1})
add("Frantic Search", 3, "instant", {"draw2_discard2_untap3"}, pips={"U": 1})
add("Borne Upon a Wind", 2, "instant", {"draw1_flat"}, pips={"U": 1})
add("Thought Scour", 1, "instant", {"mill2_draw1"}, pips={"U": 1})
add("Thrill of Possibility", 2, "instant", {"discard_cost_draw2"}, pips={"R": 1})
add("Sazacap's Brew", 2, "instant", {"discard_cost_draw2_gift"}, pips={"R": 1})

# --- Cantrips de alvo unico (motor de Zada) ---------------------------------
add("Crimson Wisps", 1, "instant", {"single_target_haste", "cantrip_draw"}, pips={"R": 1})
add("Expedite", 1, "instant", {"single_target_haste", "cantrip_draw"}, pips={"R": 1})
add("Leap", 1, "instant", {"single_target_cosmetic", "cantrip_draw"}, pips={"U": 1})
add("Shadow Rift", 1, "instant", {"single_target_cosmetic", "cantrip_draw"}, pips={"U": 1})
add("Fists of Flame", 2, "instant", {"single_target_trample_scaling", "cantrip_draw"}, pips={"R": 1})
add("Titan's Strength", 1, "instant", {"single_target_pump_31", "single_target"}, pips={"R": 1})
add("Brute Force", 1, "instant", {"single_target_pump_33", "single_target"}, pips={"R": 1})
add("Flashback", 1, "instant", {"grant_flashback"}, pips={"R": 1})

# --- Combat tricks (alvo: criatura ATACANTE, casts durante combate) --------
add("Dreadmaw's Ire", 1, "instant", {"attack_trick_pump_22_trample"}, pips={"R": 1})
add("Run Amok", 2, "instant", {"attack_trick_pump_33_trample"}, pips={"R": 1})
add("Temur Battle Rage", 2, "instant", {"single_target_double_strike"}, pips={"R": 1})
add("Lunar Frenzy", 1, "instant", {"single_target_pump_x_fs"}, pips={"R": 1}, )
add("Invigorated Rampage", 2, "instant", {"single_target_pump_40_trample"}, pips={"R": 1})
add("Unleash Fury", 2, "instant", {"single_target_double_power"}, pips={"R": 1})
add("Bulk Up", 2, "instant", {"single_target_double_power", "grant_flashback_big"}, pips={"R": 1})

# --- Copia de magica ---------------------------------------------------------
add("Narset's Reversal", 2, "instant", {"copy_bounce_spell"}, pips={"U": 2})
add("Reiterate", 3, "instant", {"copy_buyback_spell"}, pips={"R": 2})

# --- Dano/remocao -------------------------------------------------------------
add("Chaos Warp", 3, "instant", {"interaction"}, pips={"R": 1})
add("Counterspell", 2, "instant", {"interaction_counter"}, pips={"U": 2})
add("Wash Away", 1, "instant", {"interaction_counter"}, pips={"U": 1})
add("Innocent Blood", 1, "sorcery", {"interaction_edict_symmetric"}, pips={"B": 1})
add("Lightning Bolt", 1, "instant", {"burn3_any"}, pips={"R": 1})
add("Electrodominance", 2, "instant", {"electrodominance"}, pips={"R": 2}, )
add("Chandra's Ignition", 5, "sorcery", {"chandras_ignition"}, pips={"R": 2})
add("Soul's Fire", 3, "instant", {"souls_fire"}, pips={"R": 1})
add("Grapeshot", 2, "sorcery", {"storm_burn"}, pips={"R": 1})
add("Geth's Summons", 4, "sorcery", {"reanimate_own_creature"}, pips={"B": 2})
add("Snap", 2, "instant", {"interaction_bounce_untap2"}, pips={"U": 1})
add("Invoke Calamity", 5, "instant", {"invoke_calamity"}, pips={"R": 4})

# --- Criaturas de valor -------------------------------------------------------
add("Archmage Emeritus", 4, "creature", {"magecraft_draw"}, power=2, pips={"U": 2})
add("Archmage of Runes", 5, "creature", {"cost_reduce_instsorc", "cast_draw_instsorc"}, power=3, pips={"U": 2})
add("Baral, Chief of Compliance", 2, "creature", {"cost_reduce_instsorc", "baral_counter_draw"}, power=1,
    pips={"U": 1})
add("Goblin Electromancer", 2, "creature", {"cost_reduce_instsorc"}, power=2, pips={"U": 1, "R": 1})
add("Nightscape Familiar", 2, "creature", {"cost_reduce_ur"}, power=1, pips={"B": 1})
add("Stormcatch Mentor", 2, "creature", {"cost_reduce_instsorc", "haste", "prowess"}, power=1, pips={"U": 1, "R": 1})
add("Veyran, Voice of Duality", 3, "creature", {"magecraft_selfpump", "veyran_doubler"}, power=2,
    pips={"U": 1, "R": 1})
add("Zada, Hedron Grinder", 4, "creature", {"zada_copy_engine"}, power=3, pips={"R": 1})
add("Giggling Skitterspike", 4, "creature", {"indestructible", "skitterspike_ping", "monstrosity5"}, power=1,
    pips={})
add("Gingerbrute", 1, "creature", {"haste", "gingerbrute_sac"}, power=1, pips={})
add("Kediss, Emberclaw Familiar", 2, "creature", {"kediss_replicate"}, power=1, pips={"R": 1})
add("Torrential Gearhulk", 6, "creature", {"flash", "gearhulk_etb_free_instant"}, power=5, pips={"U": 2})
add("Blazing Firesinger // Seething Song", 3, "creature", {"prepare_seething_song"}, power=2, pips={"R": 1})

# --- Encantamentos -------------------------------------------------------------
add("Firebender Ascension", 2, "enchantment", {"ascension_etb_token", "ascension_quest"}, pips={"R": 1})
add("Frostcliff Siege", 3, "enchantment", {"frostcliff_jeskai_draw"}, pips={"U": 1, "R": 1})
add("Leyline of Anticipation", 4, "enchantment", {"leyline_free_from_hand"}, pips={"U": 2})

# --- MDFC ------------------------------------------------------------------
add("Waterlogged Teachings // Inundated Archive", 4, "instant", {"mdfc_tutor_instant"}, pips={"U/B": 1},
    produces={"U", "B"})
MDFC_LAND_FACES = {"Waterlogged Teachings // Inundated Archive"}

# --- Terrenos --------------------------------------------------------------
LAND_BASIC_TYPES = {
    "Sunken Hollow": {"Island", "Swamp"}, "Watery Grave": {"Island", "Swamp"},
    "Island": {"Island"}, "Mountain": {"Mountain"}, "Swamp": {"Swamp"},
}
add("Choked Estuary", 0, "land", {"revealland_ub"}, produces={"U", "B"})
add("Command Tower", 0, "land", set(), produces={"U", "B", "R"})
add("Darkwater Catacombs", 0, "land", {"filter_ub"}, produces=set())
add("Dragonskull Summit", 0, "land", {"checkland_br"}, produces={"B", "R"})
add("Drowned Catacomb", 0, "land", {"checkland_ub"}, produces={"U", "B"})
add("Emergence Zone", 0, "land", set(), produces=set())
add("Exotic Orchard", 0, "land", {"opponent_dependent"}, produces=set())
add("Fire Nation Palace", 0, "land", {"basicland_tapped", "fire_nation_firebending"}, produces={"R"})
add("Frostboil Snarl", 0, "land", {"revealland_ur"}, produces={"U", "R"})
add("Grixis Panorama", 0, "land", {"sac_fetch_ubr"}, produces=set())
add("Lava Tubes", 0, "land", {"depletion_br"}, produces={"B", "R"})
add("Opal Palace", 0, "land", {"filter_identity_opal"}, produces=set())
add("Secret Tunnel", 0, "land", set(), produces=set())
add("Seething Landscape", 0, "land", {"sac_fetch_ubr"}, produces=set())
add("Shadowblood Ridge", 0, "land", {"filter_br"}, produces=set())
add("Shivan Reef", 0, "land", set(), produces={"U", "R"})
add("Soaring Seacliff", 0, "land", {"etb_tapped"}, produces={"U"})
add("Sunken Hollow", 0, "land", {"battleland2_ub"}, produces={"U", "B"})
add("Underground River", 0, "land", set(), produces={"U", "B"})
add("Watery Grave", 0, "land", {"shockland_ub"}, produces={"U", "B"})
add("Island", 0, "land", set(), produces={"U"})
add("Mountain", 0, "land", set(), produces={"R"})
add("Swamp", 0, "land", set(), produces={"B"})
add("Seething Song", 3, "instant", {"ritual_rrrrr"}, pips={"R": 1})

LAND_NAMES = {n for n, c in CARD_DB.items() if c.ctype == "land"}


def is_creature_card(name: str) -> bool:
    return CARD_DB[name].ctype == "creature"


def is_artifact_card(name: str) -> bool:
    return CARD_DB[name].ctype == "artifact"


def is_enchantment_card(name: str) -> bool:
    return CARD_DB[name].ctype == "enchantment"


def is_instant_sorcery(name: str) -> bool:
    return CARD_DB[name].ctype in ("instant", "sorcery")


SINGLE_TARGET_TAGS = {
    "single_target_haste", "single_target_cosmetic", "single_target_trample_scaling",
    "single_target_pump_31", "single_target_pump_33", "single_target", "single_target_double_strike",
    "single_target_pump_x_fs", "single_target_double_power",
}
ATTACK_ONLY_TAGS = {"attack_trick_pump_22_trample", "attack_trick_pump_33_trample",
                     "single_target_pump_40_trample"}


# ---------------------------------------------------------------------------
# Game state
# ---------------------------------------------------------------------------

@dataclass
class GameState:
    turn: int = 0
    hand: list = field(default_factory=list)
    battlefield: list = field(default_factory=list)
    graveyard: list = field(default_factory=list)
    library: list = field(default_factory=list)
    mulligans: int = 0
    # CORRIGIDO 2026-09-21 (achado real durante o porte do modo de
    # resiliencia -- bug pre-existente, nao relacionado a CR 903.9a):
    # `mulligan()` reembaralhava a biblioteca com `random.shuffle()`
    # (modulo GLOBAL) em vez de uma fonte com seed, sempre que um 2o+
    # mulligan acontecia -- `simulate_one(seed)` deixava de ser
    # deterministico nesse caso (confirmado ao vivo: 597/3000 seeds
    # davam resultado DIFERENTE rodando a MESMA seed 2x). Corrigido:
    # toda aleatoriedade do jogo agora passa por `state.rng` (mesmo
    # padrao ja' usado nos outros 10 decks desta sessao).
    rng: Optional[random.Random] = None

    # Achado real durante o porte do modo de resiliencia (2026-09-21):
    # este arquivo nunca rastreou a propria vida (nem fetches nem shock
    # lands descontavam nada -- simplificacao pre-existente, fora de
    # escopo mudar isso agora). Campo adicionado so' pra suportar a
    # categoria "ataque de oponente" do modo de resiliencia, mesma
    # convencao (`life: int = 40`) ja' usada nos outros 11 decks --
    # nada mais no arquivo le/escreve este campo, entao adiciona-lo nao
    # muda NENHUM comportamento pre-existente.
    life: int = 40

    lands_played_this_turn: int = 0
    tapped_land_this_turn: Optional[str] = None
    tapped_land_first_plays_total: int = 0   # correcao de 2026-10-05: vezes em que T1/T2 jogou o terreno virado primeiro
    tapped_land_skipped_for_play_total: int = 0   # ... e vezes em que o ensaio mostrou que isso custaria uma jogada e jogou o desvirado
    mana_spent_this_turn: int = 0
    bonus_mana_pool: int = 0  # mana flutuante que expira no fim do turno (Firebending, rituais)
    treasures: int = 0  # persistente entre turnos, so' consumido quando de fato gasto
    creature_cast_turn: dict = field(default_factory=dict)

    commander_in_play: bool = False
    commander_cast_count: int = 0
    commander_cast_turn: Optional[int] = None
    azula_attacking_this_combat: bool = False
    azula_commander_damage_dealt: int = 0
    commander_damage_win: bool = False

    creature_power_mods: dict = field(default_factory=dict)  # nome -> {"add":int,"mult":int}
    spells_cast_this_turn: int = 0

    skitterspike_counters: int = 0
    skitterspike_monstrous: bool = False
    firesinger_prepared: bool = False
    frostcliff_mode: Optional[str] = None
    ascension_quest_counters: int = 0
    lava_tubes_depleted: bool = False
    haste_grants_this_turn: set = field(default_factory=set)
    reiterate_used_this_turn: bool = False
    narset_used_this_turn: bool = False
    cards_drawn_this_turn: int = 0  # Fists of Flame: "+1/+0 for each card you've drawn this turn"

    # metrics -----------------------------------------------------------------
    proxy_damage_total: int = 0
    cards_drawn_extra: int = 0
    treasures_created_total: int = 0
    interaction_plays: int = 0
    ramp_pieces_cast_total: int = 0
    recursion_events_total: int = 0
    zada_copy_events_total: int = 0
    zada_extra_draws_total: int = 0
    azula_copy_events_total: int = 0
    veyran_doubles_total: int = 0
    storm_grapeshot_events_total: int = 0
    storm_grapeshot_max_damage: int = 0
    ascension_copies_total: int = 0
    skitterspike_pings_total: int = 0
    library_emptied: bool = False

    # Modo de resiliencia (interacao de oponente) — 2026-09-21, porte do
    # Megatron/Ur-Dragon/Hei Bai/Edgar Markov/Ulalek/Toph/Prismatic
    # Bridge/Maralen/Rat King Verminister/Vihaan/Nekusar.
    # `interaction_rng` None = modo padrao, totalmente inerte (bit-
    # identico ao motor sem estas categorias).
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


def remove_permanent(state: GameState, name: str, source: str = "opponent"):
    """Ponto central de remocao de permanente NOMEADO do campo por acao de
    OPONENTE (wipe/remocao do modo de resiliencia, 2026-09-21 -- porte do
    Megatron/Ur-Dragon/Hei Bai/Edgar Markov/Ulalek/Toph/Prismatic
    Bridge/Maralen/Rat King Verminister/Vihaan/Nekusar, ja' incorporando
    desde o inicio a correcao de CR 903.9a validada nesta sessao).

    Comandante: CR 903.9a (cemiterio/exilio, o caso de MORTE) e' ACAO
    BASEADA EM ESTADO (CR 704), NAO substituicao -- ver
    `rules-cache/comprehensive-rules.txt` linhas 6888-6896, Regra 18 de
    `references/user-standing-rules.md`. Azula vai pro cemiterio DE
    VERDADE primeiro (CR 700.4, 'dies'), so' DEPOIS e' removida de la'
    pra representar a escolha do dono de move-la pra zona de comando.
    Sem efeito NUMERICO aqui -- **0 cartas 'creature dies' neste deck**
    (grep confirmado antes de escrever esta funcao: e' um deck
    spellslinger/magecraft/storm, sem NENHUM motor de
    aristocrata/sacrificio) -- mas corrigido por consistencia estrutural
    desde a 1a linha, nao como retrofit.

    `state.creature_power_mods` NAO precisa de limpeza aqui -- e'
    resetado por inteiro no INICIO de `run_turn()` (`state.creature_
    power_mods = {}`), entao um pump residual de uma criatura removida
    nunca sobrevive alem do turno em que ela morreu de qualquer forma."""
    if name not in state.battlefield:
        return
    state.battlefield.remove(name)
    state.creature_cast_turn.pop(name, None)
    state.graveyard.append(name)
    if name == COMMANDER:
        if name in state.graveyard:
            state.graveyard.remove(name)
        state.commander_in_play = False


def draw_cards(state: GameState, n: int):
    for _ in range(n):
        if state.library:
            state.hand.append(state.library.pop(0))
            state.cards_drawn_extra += 1
            state.cards_drawn_this_turn += 1
        else:
            state.library_emptied = True


def proxy_burn(state: GameState, n: int):
    state.proxy_damage_total += n


# ---------------------------------------------------------------------------
# Mana
# ---------------------------------------------------------------------------

def ready_creatures(state: GameState):
    return [n for n in state.battlefield if is_creature_card(n)
            and (state.creature_cast_turn.get(n, -1) < state.turn or "haste" in CARD_DB[n].tags
                 or n in state.haste_grants_this_turn)]


def rocks_mana(state: GameState) -> int:
    total = 0
    if "Sol Ring" in state.battlefield:
        total += 2
    if "Arcane Signet" in state.battlefield:
        total += 1
    if "Talisman of Dominance" in state.battlefield:
        total += 1
    if "Tablet of Discovery" in state.battlefield:
        total += 1
    return total


def lands_available(state: GameState) -> int:
    lands = sum(1 for n in state.battlefield if n in LAND_NAMES or n in MDFC_LAND_FACES)
    if state.tapped_land_this_turn is not None:
        lands -= 1
    if "Lava Tubes" in state.battlefield and state.lava_tubes_depleted:
        lands -= 1
    return lands


def total_mana(state: GameState) -> int:
    return lands_available(state) + rocks_mana(state) + state.treasures + state.bonus_mana_pool


def remaining_mana(state: GameState) -> int:
    return max(0, total_mana(state) - state.mana_spent_this_turn)


# ---------------------------------------------------------------------------
# EXOTIC_ORCHARD_PROXY (2026-11-11; decisao do usuario, que escolheu o proxy do Kutzil/Megatron/Prismatic Bridge): oraculo da Exotic Orchard = "{T}: Add one mana of any color that a land an opponent
# controls could produce." Goldfish solo, sem terrenos de oponente: o proxy e' "gera mana de qualquer cor da IDENTIDADE DO COMANDANTE" (na mesa real, com 3 oponentes, quase sempre ha' terreno deles de
# alguma cor; o que fica de fora da identidade nao serve a nenhuma magia deste deck). Antes: este arquivo a tratava como terreno que nao produz cor nenhuma. False = o comportamento antigo, bit a bit.
EXOTIC_ORCHARD_PROXY = True
ORCHARD_PROXY_COLORS = frozenset({'U', 'B', 'R'})


def land_prod(name, default):
    """Cores que o terreno `name` produz: o proxy da Exotic Orchard quando ligado, senao `default` (o `produces` do CARD_DB)."""
    return ORCHARD_PROXY_COLORS if (EXOTIC_ORCHARD_PROXY and name == "Exotic Orchard") else default


def color_sources(state: GameState, color: str) -> int:
    n = 0
    for card in state.battlefield:
        if card not in CARD_DB:
            continue
        if card == state.tapped_land_this_turn:
            continue
        if card == "Lava Tubes" and state.lava_tubes_depleted:
            continue
        c = CARD_DB[card]
        if color in land_prod(card, c.produces):
            n += 1
        elif "filter_ub" in c.tags and color in ("U", "B"):
            n += 1  # Darkwater Catacombs: {1},{T}: Add UB -- conta como fonte fixa das 2 cores
        elif "filter_br" in c.tags and color in ("B", "R"):
            n += 1  # Shadowblood Ridge
        elif "filter_identity_opal" in c.tags and color in ("U", "B", "R"):
            n += 1  # Opal Palace: {1},{T}: qualquer cor da identidade do comandante
        elif "rock_identity" in c.tags and color in ("U", "B", "R"):
            n += 1  # Achado real: Arcane Signet produz qualquer cor da identidade, mas
            # nunca contava como fonte colorida (so' engordava o mana total generico)
        elif "rock_pain_ub" in c.tags and color in ("U", "B"):
            n += 1  # Achado real: Talisman of Dominance produz U ou B, mesma omissao
        elif "rock_r_or_rr_instsorc" in c.tags and color == "R":
            n += 1  # Achado real: Tablet of Discovery produz R (ou RR pra instant/sorcery)
    if state.treasures > 0 or state.bonus_mana_pool > 0:
        n += 1  # Treasure/mana flutuante fixam qualquer cor
    return n


def has_color_sources_for(state: GameState, name: str) -> bool:
    for color, needed in CARD_DB[name].pips.items():
        if "/" in color:  # hibrida (U/R, U/B) -- qualquer uma das duas cobre
            a, b = color.split("/")
            if color_sources(state, a) < needed and color_sources(state, b) < needed:
                return False
            continue
        if color_sources(state, color) < needed:
            return False
    return True


def cost_reduction(state: GameState, name: str) -> int:
    c = CARD_DB[name]
    if c.ctype not in ("instant", "sorcery"):
        return 0
    reduce = 0
    for reducer in ("Baral, Chief of Compliance", "Goblin Electromancer", "Archmage of Runes",
                     "Stormcatch Mentor"):
        if reducer in state.battlefield:
            reduce += 1
    if "Nightscape Familiar" in state.battlefield:
        # "Blue spells and red spells you cast cost {1} less" -- so' reduz
        # magicas que SAO azuis ou vermelhas (pip U, R ou hibrida com U/R);
        # nenhuma magica desta lista e' realmente incolor, mas a leitura
        # literal do oraculo nao inclui incolores (achado real: "or not
        # colors" reduzia incolores tambem, o que nunca era o oraculo real).
        colors = set(c.pips.keys())
        if colors & {"U", "R", "U/R"}:
            reduce += 1
    return reduce


def effective_cost(state: GameState, name: str) -> int:
    return max(0, CARD_DB[name].mv - cost_reduction(state, name))


ADDITIONAL_COST_DISCARD_TAGS = {
    "discard_cost_draw2_treasure2", "discard_cost_draw2", "discard_cost_draw2_gift",
    "sac_artifact_or_discard_draw2",
}


def can_cast(state: GameState, name: str) -> bool:
    if CARD_DB[name].tags & ADDITIONAL_COST_DISCARD_TAGS and len(state.hand) < 2:
        # Achado real: "as an additional cost to cast this spell, discard a
        # card" e' um custo OBRIGATORIO -- se a magica e' a UNICA carta na
        # mao, o custo nao pode ser pago e a magica nao pode ser conjurada.
        return False
    return remaining_mana(state) >= effective_cost(state, name) and has_color_sources_for(state, name)


def spend_mana(state: GameState, n: int):
    state.mana_spent_this_turn += n


def crack_fetch(state: GameState):
    candidates = [n for n in state.library if n in LAND_BASIC_TYPES]
    if not candidates:
        return

    def score(land):
        colors = LAND_BASIC_TYPES.get(land, set())
        produces = CARD_DB[land].produces if land in CARD_DB else set()
        want = produces or colors
        return min((color_sources(state, c) for c in want), default=99)

    candidates.sort(key=score)
    pick = candidates[0]
    state.library.remove(pick)
    state.battlefield.append(pick)
    state.tapped_land_this_turn = pick


def land_enters_tapped(state: GameState, name: str) -> bool:
    tags = CARD_DB[name].tags
    if "etb_tapped" in tags:
        return True
    if "revealland_ub" in tags:
        return not any(n in ("Island", "Swamp") for n in state.hand)
    if "revealland_ur" in tags:
        return not any(n in ("Island", "Mountain") for n in state.hand)
    if "checkland_br" in tags:
        return not any(n in ("Swamp", "Mountain") for n in state.battlefield)
    if "checkland_ub" in tags:
        return not any(n in ("Island", "Swamp") for n in state.battlefield)
    if "battleland2_ub" in tags:
        basics = sum(1 for n in state.battlefield if n in ("Island", "Mountain", "Swamp"))
        return basics < 2
    if "basicland_tapped" in tags:
        return not any(n in ("Island", "Mountain", "Swamp") for n in state.battlefield)
    if "shockland_ub" in tags:
        return False  # sempre paga 2 de vida por entrar destapado (premissa: velocidade > vida, mesma de outros sims)
    return False


# ---------------------------------------------------------------------------
# Veyran, Voice of Duality -- multiplicador central de gatilhos
# ---------------------------------------------------------------------------

def veyran_multiplier(state: GameState) -> int:
    return 2 if "Veyran, Voice of Duality" in state.battlefield else 1


# ---------------------------------------------------------------------------
# Evento central de conjurar/copiar instant ou sorcery
# ---------------------------------------------------------------------------

def on_spell_event(state: GameState, name: str, log: list, kind: str = "cast"):
    """Despacha os gatilhos de Magecraft (Archmage Emeritus/Storm-Kiln
    Artist/Veyran) em CAST e em COPY -- 'whenever you cast OR COPY'. Storm
    (contador de spells_cast_this_turn) so' incrementa em CAST real (Storm
    conta magicas CONJURADAS antes dela, nao copias)."""
    mult = veyran_multiplier(state)
    if kind == "cast":
        state.spells_cast_this_turn += 1
    if "Archmage Emeritus" in state.battlefield:
        draw_cards(state, 1 * mult)
    if kind == "cast" and "Archmage of Runes" in state.battlefield:
        # Achado real (varredura de tags orfas): "Whenever you cast an
        # instant or sorcery spell, draw a card" -- so' em CAST (nao em
        # copy, ao contrario do Magecraft), mas ainda e' uma triggered
        # ability de um permanente que controlo causada por conjurar
        # instant/sorcery -- Veyran dobra tambem.
        draw_cards(state, 1 * mult)
    if "Storm-Kiln Artist" in state.battlefield:
        state.treasures += 1 * mult
        state.treasures_created_total += 1 * mult
    if "Veyran, Voice of Duality" in state.battlefield:
        add_pump(state, "Veyran, Voice of Duality", add=1 * mult)
    if mult == 2 and ("Archmage Emeritus" in state.battlefield or "Storm-Kiln Artist" in state.battlefield
                       or "Veyran, Voice of Duality" in state.battlefield
                       or (kind == "cast" and "Archmage of Runes" in state.battlefield)):
        state.veyran_doubles_total += 1


def trigger_prowess(state: GameState, name: str, log: list, is_instsorc: bool):
    # Achado real (varredura de tags orfas): Stormcatch Mentor tem Prowess
    # ("whenever you cast a NONCREATURE spell, +1/+1 until end of turn")
    # -- dispara pra QUALQUER spell nao-criatura (nao so' instant/sorcery),
    # entao e' chamado tanto do caminho de permanentes (artefato/
    # encantamento) quanto do de instant/sorcery. So' e' "triggered
    # ability causada por conjurar/copiar instant OU sorcery" quando
    # `is_instsorc` -- so' nesse caso o dobro da Veyran se aplica.
    if "Stormcatch Mentor" not in state.battlefield or name == "Stormcatch Mentor":
        return
    if CARD_DB[name].ctype == "creature":
        return
    mult = veyran_multiplier(state) if is_instsorc else 1
    add_pump(state, "Stormcatch Mentor", add=1 * mult)


def add_pump(state: GameState, name: str, add: int = 0, mult: int = 1):
    m = state.creature_power_mods.setdefault(name, {"add": 0, "mult": 1})
    m["add"] += add
    m["mult"] *= mult


def creature_power(state: GameState, name: str) -> int:
    base = CARD_DB[name].power
    if name == "Storm-Kiln Artist":
        base += sum(1 for n in state.battlefield if is_artifact_card(n))
    if name == "Giggling Skitterspike":
        base += state.skitterspike_counters
    mod = state.creature_power_mods.get(name, {"add": 0, "mult": 1})
    return max(0, (base + mod["add"]) * mod["mult"])


# ---------------------------------------------------------------------------
# Motor de conjuracao de magica de alvo unico (Zada + Azula, dobrados por
# Veyran) -- o coracao deste deck.
# ---------------------------------------------------------------------------

def other_creatures_count(state: GameState, exclude: str) -> int:
    return sum(1 for n in state.battlefield if is_creature_card(n) and n != exclude)


def resolve_single_target_effect(state: GameState, name: str, target: str, log: list, x_value: int = None):
    tags = CARD_DB[name].tags
    if "cantrip_draw" in tags:
        draw_cards(state, 1)
    if "single_target_haste" in tags:
        state.haste_grants_this_turn.add(target)
    if "single_target_pump_31" in tags:
        add_pump(state, target, add=3)
    if "single_target_pump_33" in tags:
        add_pump(state, target, add=3)
    if "single_target_trample_scaling" in tags:
        # Fists of Flame: "Draw a card. ... gets +1/+0 for each card you've
        # drawn this turn." Achado real: estava fixo em +1, ignorando o
        # "for each" -- o cantrip_draw acima ja incrementou
        # `cards_drawn_this_turn` antes deste ponto, entao o valor reflete
        # o total real (incluindo o proprio draw desta magica/copia).
        add_pump(state, target, add=state.cards_drawn_this_turn)
    if "attack_trick_pump_22_trample" in tags:
        add_pump(state, target, add=2)
    if "attack_trick_pump_33_trample" in tags:
        add_pump(state, target, add=3)
    if "single_target_pump_40_trample" in tags:
        add_pump(state, target, add=4)
    if "single_target_double_strike" in tags:
        add_pump(state, target, mult=2)  # double strike = dano de combate 2x (mesma agregacao)
    if "single_target_double_power" in tags:
        add_pump(state, target, mult=2)
    if "single_target_pump_x_fs" in tags:
        # Achado real (regra 706.10): X e' uma caracteristica da magica,
        # escolhida UMA VEZ ao conjurar -- uma copia (Zada/Azula) usa o
        # MESMO X da original, nao recalcula a mana disponivel no momento
        # de cada copia (isso causava um bug real de crescimento
        # descontrolado: cada copia gerava mais Treasure via Storm-Kiln
        # Artist, inflando `remaining_mana` pra proxima copia na mesma
        # cadeia). `x_value` e' calculado 1x em `cast_single_target_spell`
        # e propagado pra todas as copias da mesma conjuracao.
        x = x_value if x_value is not None else max(0, remaining_mana(state))
        add_pump(state, target, add=x)
    if name == "Giggling Skitterspike" == target:
        pass  # nunca alveja a si mesmo com essas magicas
    if target == "Giggling Skitterspike":
        # Achado real: "whenever this becomes the target of a spell, deals
        # damage = power to each opponent" -- QUALQUER spell, inclusive as
        # nossas proprias, retrigger real ao alveja-lo de proposito.
        proxy_burn(state, creature_power(state, "Giggling Skitterspike"))
        state.skitterspike_pings_total += 1


def cast_single_target_spell(state: GameState, name: str, log: list, prefer_zada: bool = True):
    """Conjura uma magica de alvo unico real, aplicando o motor composto
    Zada (copia pra cada OUTRA criatura, se a magica alvejar SO' Zada) +
    Azula (copia se ela esta atacando), ambos multiplicados por Veyran."""
    spend_mana(state, effective_cost(state, name))
    state.hand.remove(name)
    on_spell_event(state, name, log, kind="cast")
    trigger_prowess(state, name, log, is_instsorc=True)

    has_zada = "Zada, Hedron Grinder" in state.battlefield
    others = other_creatures_count(state, "Zada, Hedron Grinder")
    attack_only = CARD_DB[name].tags & ATTACK_ONLY_TAGS
    can_target_zada = has_zada and others > 0 and not attack_only  # Zada nao ataca (sem tag de ataque valido aqui)

    mult = veyran_multiplier(state)
    if "single_target_pump_x_fs" in CARD_DB[name].tags:
        # Achado real: X era calculado a partir do mana restante mas NUNCA
        # gasto -- a magica "pagava" {X}{R} so' na parte fixa {R}
        # (`effective_cost` acima), deixando o X flutuando disponivel de
        # graca pro resto do turno (mana fantasma reaproveitavel).
        x_value = max(0, remaining_mana(state))
        spend_mana(state, x_value)
    else:
        x_value = None
    if prefer_zada and can_target_zada:
        target = "Zada, Hedron Grinder"
        resolve_single_target_effect(state, name, target, log, x_value=x_value)
        zada_copies = others * mult
        state.zada_copy_events_total += 1
        drawn_before = state.cards_drawn_extra
        other_names = [n for n in state.battlefield if is_creature_card(n) and n != "Zada, Hedron Grinder"]
        for i in range(zada_copies):
            copy_target = other_names[i % len(other_names)] if other_names else target
            on_spell_event(state, name, log, kind="copy")
            resolve_single_target_effect(state, name, copy_target, log, x_value=x_value)
        state.zada_extra_draws_total += state.cards_drawn_extra - drawn_before
    else:
        target = COMMANDER if COMMANDER in state.battlefield else best_pump_target(state)
        resolve_single_target_effect(state, name, target, log, x_value=x_value)

    if state.azula_attacking_this_combat and COMMANDER in state.battlefield:
        azula_copies = 1 * mult
        state.azula_copy_events_total += 1
        for _ in range(azula_copies):
            on_spell_event(state, name, log, kind="copy")
            copy_target = target
            resolve_single_target_effect(state, name, copy_target, log, x_value=x_value)

    state.graveyard.append(name)


BULK_UP_FLASHBACK_COST = 6  # {4}{R}{R} -- diferente do custo impresso ({1}{R}), tratado a parte


def try_bulk_up_flashback(state: GameState, log: list):
    # "Flashback {4}{R}{R}." Distinto da carta "Flashback" (que concede a
    # OUTRA carta um flashback = seu proprio mana cost) -- este e' o
    # flashback IMPRESSO do proprio Bulk Up, custo fixo {4}{R}{R}=6,
    # dispara so' se ja estiver no cemiterio (foi conjurado normalmente
    # antes, possivelmente no mesmo turno via engine Zada/Veyran) e ainda
    # sobrar mana real depois de tudo o mais.
    if "Bulk Up" not in state.graveyard or remaining_mana(state) < BULK_UP_FLASHBACK_COST:
        return
    spend_mana(state, BULK_UP_FLASHBACK_COST)
    state.graveyard.remove("Bulk Up")
    on_spell_event(state, "Bulk Up", log, kind="cast")
    trigger_prowess(state, "Bulk Up", log, is_instsorc=True)
    has_zada = "Zada, Hedron Grinder" in state.battlefield
    others = other_creatures_count(state, "Zada, Hedron Grinder")
    mult = veyran_multiplier(state)
    if has_zada and others > 0:
        resolve_single_target_effect(state, "Bulk Up", "Zada, Hedron Grinder", log)
        other_names = [n for n in state.battlefield if is_creature_card(n) and n != "Zada, Hedron Grinder"]
        for i in range(others * mult):
            on_spell_event(state, "Bulk Up", log, kind="copy")
            resolve_single_target_effect(state, "Bulk Up", other_names[i % len(other_names)], log)
    else:
        target = COMMANDER if COMMANDER in state.battlefield else best_pump_target(state)
        resolve_single_target_effect(state, "Bulk Up", target, log)
    # exilado apos flashback (regra real), nao volta pro cemiterio


def best_pump_target(state: GameState) -> Optional[str]:
    creatures = [n for n in state.battlefield if is_creature_card(n)]
    if not creatures:
        return None
    return max(creatures, key=lambda n: creature_power(state, n))


# ---------------------------------------------------------------------------
# ETBs de permanentes
# ---------------------------------------------------------------------------

def resolve_etb(state: GameState, name: str, log: list):
    tags = CARD_DB[name].tags
    if "ascension_etb_token" in tags:
        # Firebender Ascension: "create a 2/2 red Soldier creature token
        # with firebending 1."
        token = "Soldier Token (Firebending)"
        if token not in CARD_DB:
            add(token, 0, "creature", {"firebending1"}, power=2)
        state.battlefield.append(token)
        state.creature_cast_turn[token] = state.turn
    if "gearhulk_etb_free_instant" in tags:
        # "you may cast target instant card from your graveyard without
        # paying its mana cost" -- prioriza o de maior valor real (Grapeshot
        # se disponivel, pra reaproveitar o storm count atual; senao o de
        # maior mv).
        pool = [c for c in state.graveyard if c in CARD_DB and CARD_DB[c].ctype == "instant"]
        if pool:
            pick = "Grapeshot" if "Grapeshot" in pool else max(pool, key=lambda n: CARD_DB[n].mv)
            state.graveyard.remove(pick)
            cast_free_instant_sorcery(state, pick, log)
    if "leyline_free_from_hand" in tags:
        pass  # tratado no keep/mulligan (entra de graca antes do turno 1)
    if "prepare_seething_song" in tags:
        # Achado real (varredura de tags orfas no proprio rascunho): a tag
        # existia e o motor de "usar Firesinger preparada" ja estava
        # escrito em `try_cast_nontarget_value()`, mas a ETB NUNCA setava
        # `firesinger_prepared = True` -- o motor inteiro era codigo morto.
        state.firesinger_prepared = True
    if "frostcliff_jeskai_draw" in tags:
        # "As this enchantment enters, choose Jeskai or Temur." Escolhe
        # Jeskai (compra ao causar dano de combate) por padrao -- deck de
        # draw engine denso, dano de combate acontece quase todo turno
        # (ataque sem bloqueio), Temur (+1/0 trample haste estatico) e'
        # so' cosmetico sem bloqueadores de oponente pra atravessar.
        state.frostcliff_mode = "jeskai"
    if "tablet_discovery" in tags:
        # "When this artifact enters, mill a card. You may play that card
        # this turn." Se for terreno e ainda nao jogamos terreno, joga
        # direto; se for magica castavel, tenta conjurar (usa a mesma
        # dispatch geral) -- senao fica so' no cemiterio (perdido, real).
        if state.library:
            milled = state.library.pop(0)
            state.graveyard.append(milled)
            if milled in LAND_NAMES and state.lands_played_this_turn < 1:
                state.graveyard.remove(milled)
                state.battlefield.append(milled)
                state.lands_played_this_turn += 1
                if land_enters_tapped(state, milled):
                    state.tapped_land_this_turn = milled
            elif milled in CARD_DB and CARD_DB[milled].ctype != "land" and can_cast(state, milled):
                state.graveyard.remove(milled)
                state.hand.append(milled)
                cast_card(state, milled, log)


def cast_free_instant_sorcery(state: GameState, name: str, log: list):
    """Conjura `name` sem pagar custo (Torrential Gearhulk, Invoke
    Calamity, Electrodominance). Ainda e' um CAST real -- storm,
    magecraft, Zada, Azula, tudo dispara normalmente."""
    tags = CARD_DB[name].tags
    if tags & SINGLE_TARGET_TAGS:
        on_spell_event(state, name, log, kind="cast")
        trigger_prowess(state, name, log, is_instsorc=True)
        has_zada = "Zada, Hedron Grinder" in state.battlefield
        others = other_creatures_count(state, "Zada, Hedron Grinder")
        mult = veyran_multiplier(state)
        # Regra 601.2b: quando uma magica com {X} e' conjurada sem pagar seu
        # custo de mana, X = 0 (a menos que outro efeito diga o contrario) --
        # achado real: aqui X ainda lia `remaining_mana`, dando pump de graca
        # tambem num cast que ja e' de graca.
        x_value = 0 if "single_target_pump_x_fs" in tags else None
        if has_zada and others > 0:
            resolve_single_target_effect(state, name, "Zada, Hedron Grinder", log, x_value=x_value)
            other_names = [n for n in state.battlefield if is_creature_card(n) and n != "Zada, Hedron Grinder"]
            for i in range(others * mult):
                on_spell_event(state, name, log, kind="copy")
                resolve_single_target_effect(state, name, other_names[i % len(other_names)], log, x_value=x_value)
        else:
            target = COMMANDER if COMMANDER in state.battlefield else best_pump_target(state)
            resolve_single_target_effect(state, name, target, log, x_value=x_value)
    else:
        on_spell_event(state, name, log, kind="cast")
        trigger_prowess(state, name, log, is_instsorc=True)
        resolve_instant_sorcery(state, name, log, free=True)
    state.graveyard.append(name)


# ---------------------------------------------------------------------------
# Magicas nao-de-alvo-unico (instant/sorcery gerais)
# ---------------------------------------------------------------------------

def resolve_instant_sorcery(state: GameState, name: str, log: list, free: bool = False):
    tags = CARD_DB[name].tags

    if "discard_opt_draw2" in tags:
        # Abandon Attachments: "may discard a card. If you do, draw two."
        if len(state.hand) >= 1:
            discard_worst_and_draw(state, discard_n=1, draw_n=2)

    elif "single_target_pump" in tags and "make_treasure1" in tags:
        # Ancestors' Aid: pump +2/+0 first strike (alvo com maior poder) + Treasure incondicional
        t = best_pump_target(state)
        if t:
            add_pump(state, t, add=2)
        state.treasures += 1
        state.treasures_created_total += 1

    elif "discard_cost_draw2_treasure2" in tags:
        # Big Score / Unexpected Windfall: descarta 1 (custo adicional), compra 2, cria 2 Treasure
        discard_worst_and_draw(state, discard_n=1, draw_n=2)
        state.treasures += 2
        state.treasures_created_total += 2

    elif "sac_artifact_or_discard_draw2" in tags:
        # Demand Answers: sac artefato OU descarta, compra 2 -- prioriza sacrificar
        # um artefato sem valor continuo (Treasure nao existe como permanente
        # aqui, entao sempre descarta -- nenhum artefato "sacrificavel sem perda"
        # nesta lista alem de Treasures, ja tratados como contador).
        discard_worst_and_draw(state, discard_n=1, draw_n=2)

    elif "discard_cost_draw2_gift" in tags:
        # Sazacap's Brew: descarta 1, compra 2. Achado real: o gift era
        # recusado por padrao, perdendo o +2/0 condicional -- mas este motor
        # nao modela NENHUMA desvantagem de dar um Fish 1/1 tapped ao
        # oponente (sem bloqueio, sem tabuleiro de oponente relevante em
        # lugar nenhum do arquivo), entao e' estritamente melhor prometer o
        # gift e sempre ganhar o bonus (nao ha' custo real a medir aqui).
        discard_worst_and_draw(state, discard_n=1, draw_n=2)
        t = best_pump_target(state)
        if t:
            add_pump(state, t, add=2)

    elif "draw2_discard2_untap3" in tags:
        # Frantic Search: compra 2, descarta 2 (liquido zero em cartas), destapa
        # ate 3 terrenos -- ganho real e' MANA (reembolsa ate 3 do custo gasto).
        # Achados reais: (1) os 2 draws faziam append direto na mao, sem passar
        # por `draw_cards()` -- nunca contavam em `cards_drawn_extra` nem no
        # novo `cards_drawn_this_turn` (sinergia com Fists of Flame). (2) o
        # descarte escolhia as 2 cartas de MAIOR mv (`-mv` ordenado ascendente
        # bota o mv mais alto primeiro), invertido em relacao a convencao do
        # resto do arquivo ("worst" = menor mv, ver `discard_worst_and_draw`).
        draw_cards(state, 2)
        untap_refund = min(3, lands_available(state))
        state.mana_spent_this_turn = max(0, state.mana_spent_this_turn - untap_refund)
        if len(state.hand) >= 2:
            worst = sorted(state.hand, key=lambda c: CARD_DB[c].mv if c in CARD_DB else 0)[:2]
            for c in worst:
                state.hand.remove(c)
                state.graveyard.append(c)

    elif "draw1_flat" in tags:
        # Borne Upon a Wind: "cast spells this turn as though they had
        # flash" (irrelevante mecanicamente num goldfish -- nunca ha
        # necessidade real de segurar magica pra timing de oponente) +
        # "draw a card" (efeito numerico real).
        draw_cards(state, 1)

    elif "mill2_draw1" in tags:
        for _ in range(2):
            if state.library:
                state.graveyard.append(state.library.pop(0))
        draw_cards(state, 1)

    elif "discard_cost_draw2" in tags:
        discard_worst_and_draw(state, discard_n=1, draw_n=2)

    elif "interaction_counter_noncreature" in tags or "interaction_counter" in tags:
        state.interaction_plays += 1  # precisa spell de oponente real -- 📊

    elif "interaction" in tags:
        state.interaction_plays += 1

    elif "interaction_edict_symmetric" in tags:
        state.interaction_plays += 1  # Regra 1: simetrico sem oponente = so' metrica

    elif "interaction_bounce_untap2" in tags:
        state.interaction_plays += 1  # Snap precisa alvo de criatura (nossa ou de oponente) -- 📊 por padrao

    elif "burn3_any" in tags:
        proxy_burn(state, 3)

    elif "electrodominance" in tags:
        # "X damage to any target. You may cast a spell mv<=X from hand free."
        x = max(0, remaining_mana(state))
        if not free:
            spend_mana(state, x)
        proxy_burn(state, x)
        castable = [c for c in state.hand if c in CARD_DB and CARD_DB[c].mv <= x
                    and CARD_DB[c].ctype not in ("land",)]
        if castable:
            pick = max(castable, key=lambda n: CARD_DB[n].mv)
            state.hand.remove(pick)
            if CARD_DB[pick].ctype in ("instant", "sorcery"):
                cast_free_instant_sorcery(state, pick, log)
            else:
                enter_battlefield(state, pick, log, free=True)

    elif "chandras_ignition" in tags:
        # Regra 1: atinge nossas outras criaturas tambem (sem oponente pra
        # tambem sofrer) -- so' conta o dano proxy representando "each
        # opponent", nao destroi nossas proprias criaturas.
        t = best_pump_target(state)
        if t:
            proxy_burn(state, creature_power(state, t))

    elif "souls_fire" in tags:
        t = best_pump_target(state)
        if t:
            proxy_burn(state, creature_power(state, t))

    elif "storm_burn" in tags:
        # Storm real: "copy for each spell cast BEFORE it this turn."
        # `spells_cast_this_turn` ja foi incrementado (inclui o proprio
        # Grapeshot) por `on_spell_event()` antes deste dispatch rodar --
        # dano total = 1 (original) + copias = o proprio contador.
        damage = state.spells_cast_this_turn
        proxy_burn(state, damage)
        state.storm_grapeshot_events_total += 1
        state.storm_grapeshot_max_damage = max(state.storm_grapeshot_max_damage, damage)

    elif "reanimate_own_creature" in tags:
        pool = [c for c in state.graveyard if is_creature_card(c)]
        if pool:
            best = max(pool, key=lambda n: CARD_DB[n].mv)
            state.graveyard.remove(best)
            enter_battlefield(state, best, log, free=True)
            state.recursion_events_total += 1

    elif "invoke_calamity" in tags:
        # "cast up to two instant/sorcery mv total <=6 from GY/hand free"
        pool = [c for c in (state.graveyard + state.hand)
                if c in CARD_DB and CARD_DB[c].ctype in ("instant", "sorcery") and c != name]
        pool.sort(key=lambda n: -CARD_DB[n].mv)
        chosen, total = [], 0
        for c in pool:
            if total + CARD_DB[c].mv <= 6 and len(chosen) < 2:
                chosen.append(c)
                total += CARD_DB[c].mv
        for c in chosen:
            if c in state.graveyard:
                state.graveyard.remove(c)
            elif c in state.hand:
                state.hand.remove(c)
            cast_free_instant_sorcery(state, c, log)

    elif "ritual_rrrrr" in tags:
        state.bonus_mana_pool += 5

    elif "grant_flashback" in tags:
        # Achado real (varredura de tags orfas): a carta "Flashback"
        # ({R} instant, "target instant/sorcery in your graveyard gains
        # flashback until end of turn, flashback cost = mana cost") era
        # so' um dreno de mana sem efeito nenhum -- nunca concedia nem
        # conjurava nada. Corrigido: concede + conjura de imediato (mesmo
        # turno, unica janela em que a flashback concedida existe) o
        # instant/sorcery de maior mv castavel no cemiterio.
        pool = [c for c in state.graveyard if c in CARD_DB and CARD_DB[c].ctype in ("instant", "sorcery")
                and c != "Flashback" and remaining_mana(state) >= effective_cost(state, c)]
        if pool:
            pick = max(pool, key=lambda n: CARD_DB[n].mv)
            state.graveyard.remove(pick)
            cast_via_flashback(state, pick, log)


def cast_via_flashback(state: GameState, name: str, log: list):
    """Conjura `name` do cemiterio pagando seu custo normal (flashback
    concedida pela carta 'Flashback'), exilando ao final em vez de voltar
    ao cemiterio (regra real de flashback)."""
    cost = effective_cost(state, name)
    if remaining_mana(state) < cost:
        return
    spend_mana(state, cost)
    tags = CARD_DB[name].tags
    on_spell_event(state, name, log, kind="cast")
    trigger_prowess(state, name, log, is_instsorc=True)
    if tags & SINGLE_TARGET_TAGS:
        has_zada = "Zada, Hedron Grinder" in state.battlefield
        others = other_creatures_count(state, "Zada, Hedron Grinder")
        mult = veyran_multiplier(state)
        if "single_target_pump_x_fs" in tags:
            x_value = max(0, remaining_mana(state))
            spend_mana(state, x_value)  # achado real: mesmo bug do X nunca gasto, ver cast_single_target_spell
        else:
            x_value = None
        if has_zada and others > 0:
            resolve_single_target_effect(state, name, "Zada, Hedron Grinder", log, x_value=x_value)
            other_names = [n for n in state.battlefield if is_creature_card(n) and n != "Zada, Hedron Grinder"]
            for i in range(others * mult):
                on_spell_event(state, name, log, kind="copy")
                resolve_single_target_effect(state, name, other_names[i % len(other_names)], log, x_value=x_value)
        else:
            target = COMMANDER if COMMANDER in state.battlefield else best_pump_target(state)
            resolve_single_target_effect(state, name, target, log, x_value=x_value)
    else:
        resolve_instant_sorcery(state, name, log)
    # exilado (regra real de flashback) -- nao volta pro cemiterio


def discard_worst_and_draw(state: GameState, discard_n: int, draw_n: int):
    draw_cards(state, draw_n)
    for _ in range(discard_n):
        if not state.hand:
            break
        worst = min(state.hand, key=lambda c: CARD_DB[c].mv if c in CARD_DB else 0)
        state.hand.remove(worst)
        state.graveyard.append(worst)


# ---------------------------------------------------------------------------
# Entrar em campo (criaturas/artefatos/encantamentos)
# ---------------------------------------------------------------------------

def enter_battlefield(state: GameState, name: str, log: list, free: bool = False):
    state.battlefield.append(name)
    if is_creature_card(name):
        state.creature_cast_turn[name] = state.turn
    resolve_etb(state, name, log)


def cast_permanent(state: GameState, name: str, log: list):
    cost = effective_cost(state, name)
    spend_mana(state, cost)
    state.hand.remove(name)
    if name == COMMANDER:
        state.commander_in_play = True
        state.commander_cast_count += 1
        if state.commander_cast_turn is None:
            state.commander_cast_turn = state.turn
    enter_battlefield(state, name, log)
    if CARD_DB[name].ctype != "creature":
        trigger_prowess(state, name, log, is_instsorc=False)


def cast_card(state: GameState, name: str, log: list):
    ctype = CARD_DB[name].ctype
    if ctype == "land":
        return
    if ctype in ("creature", "artifact", "enchantment"):
        cast_permanent(state, name, log)
        return
    tags = CARD_DB[name].tags
    if tags & SINGLE_TARGET_TAGS:
        cast_single_target_spell(state, name, log)
        return
    cost = effective_cost(state, name)
    spend_mana(state, cost)
    state.hand.remove(name)
    on_spell_event(state, name, log, kind="cast")
    trigger_prowess(state, name, log, is_instsorc=True)
    resolve_instant_sorcery(state, name, log)
    if "invoke_calamity" not in tags:
        state.graveyard.append(name)


# ---------------------------------------------------------------------------
# Terreno
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Terreno virado primeiro em T1/T2 -- correcao de 2026-10-05 (mesma regra do Vihaan/Megatron)
# ---------------------------------------------------------------------------
# Antes: `play_land` jogava SEMPRE o primeiro terreno da ordem propria do deck (desvirado antes de virado); a mana de um turno sem jogada era desperdicada e o
# terreno virado ficava pra um turno em que ele custa desenvolvimento. Agora, em T1..TAPPED_LAND_FIRST_MAX_TURN, havendo terreno virado E desvirado na mao, joga o
# virado, salvo se isso custar desenvolvimento: o teste e' um ENSAIO a seco da propria fase de conjuracao pre-combate (copia profunda do estado), comparando o MV
# total das cartas que saem da mao com cada candidato. Empate -> o virado. Com a chave em False o comportamento e' o antigo, bit a bit.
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
T1_MANA_GENERATORS = frozenset(('Sol Ring',))
T1_MANA_GENERATORS_IMPORTANT = True
T1_ALL_ONE_DROPS_IMPORTANT = False
T1_POLICY_DIAG = False              # so' validacao: conta em T1_POLICY_CHANGES_ANYWHERE as escolhas em que a politica nova difere da anterior (inclusive em copias de ensaio a seco); nao muda o jogo
T1_POLICY_CHANGES_ANYWHERE = 0


def _tl_is_tapped(state, name: str) -> bool:
    return land_enters_tapped(state, name)


def _tl_develop(sim, log: list):
    """Fase de conjuracao pre-combate do turno: a mesma sequencia que o turno roda logo depois de `play_land`."""
    try_cast_commander(sim, log)
    try_cast_permanents(sim, log)
    try_cast_nontarget_value(sim, log)
    try_cast_mdfc_instant_side(sim, log)
    try_activated_abilities(sim, log)
    try_cast_commander(sim, log)
    try_cast_permanents(sim, log)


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
    hand_lands = [n for n in state.hand if n in LAND_NAMES or n in MDFC_LAND_FACES]
    if not hand_lands:
        return

    def score(n):
        if n in MDFC_LAND_FACES:
            return 1
        return 1 if land_enters_tapped(state, n) else 0

    hand_lands.sort(key=score)
    pick = hand_lands[0]
    if TAPPED_LAND_FIRST_ENABLED and pick not in MDFC_LAND_FACES:
        # face de MDFC como terreno e' outra decisao (perde a magica): fica fora do dilema virado x desvirado
        pick = tapped_first_pick(state, [n for n in hand_lands if n not in MDFC_LAND_FACES])
    state.hand.remove(pick)
    state.lands_played_this_turn += 1
    if pick in MDFC_LAND_FACES:
        state.battlefield.append(pick)
        state.tapped_land_this_turn = pick
        return
    if "sac_fetch_ubr" in CARD_DB[pick].tags:
        if pick == "Grixis Panorama":
            # Achado real: Grixis Panorama cracka por "{1}, T, Sacrifice" (custo
            # extra de 1 mana), diferente de Seething Landscape ("T, Sacrifice",
            # sem custo extra) -- as duas compartilhavam a mesma tag e nenhuma
            # pagava o {1}. Sem mana sobrando, fica em campo batendo por {C}.
            if remaining_mana(state) >= 1:
                spend_mana(state, 1)
                crack_fetch(state)
            else:
                state.battlefield.append(pick)
        else:
            crack_fetch(state)
        return
    tapped = land_enters_tapped(state, pick)
    state.battlefield.append(pick)
    if tapped:
        state.tapped_land_this_turn = pick


# ---------------------------------------------------------------------------
# Rampa/permanentes/valor-nao-alvo-unico (main phase 1 e sobra do main 2)
# ---------------------------------------------------------------------------

ROCK_TAGS = {"rock_identity", "rock_cc", "rock_pain_ub", "tablet_discovery"}
ENGINE_CREATURES = {
    "Zada, Hedron Grinder", "Veyran, Voice of Duality", "Baral, Chief of Compliance",
    "Goblin Electromancer", "Archmage of Runes", "Stormcatch Mentor", "Nightscape Familiar",
    "Archmage Emeritus", "Storm-Kiln Artist",
}
NONTARGET_VALUE_TAGS = {
    "discard_opt_draw2", "discard_cost_draw2_treasure2", "sac_artifact_or_discard_draw2",
    "discard_cost_draw2_gift", "draw2_discard2_untap3", "mill2_draw1", "discard_cost_draw2",
    "reanimate_own_creature",
}


def try_cast_permanents(state: GameState, log: list):
    changed = True
    while changed:
        changed = False
        candidates = [n for n in state.hand if CARD_DB[n].ctype in ("creature", "artifact", "enchantment")
                      and can_cast(state, n)]
        if not candidates:
            break

        def prio(n):
            if n == COMMANDER:
                return 0
            if CARD_DB[n].tags & ROCK_TAGS:
                return 1
            if n in ENGINE_CREATURES:
                return 2
            return 3

        pick = min(candidates, key=lambda n: (prio(n), effective_cost(state, n)))
        cast_permanent(state, pick, log)
        changed = True


def try_cast_nontarget_value(state: GameState, log: list):
    changed = True
    while changed:
        changed = False
        candidates = [n for n in state.hand if CARD_DB[n].tags & NONTARGET_VALUE_TAGS and can_cast(state, n)]
        if state.firesinger_prepared and remaining_mana(state) >= 3:
            # Blazing Firesinger preparada: "cast a copy" de Seething Song
            # (leitura literal do oraculo -- reminder text NAO diz "without
            # paying its mana cost", diferente do padrao usado noutras
            # mecanicas free-cast -- entao paga o custo normal {2}{R}).
            # Ritual real: +2 de mana liquido, e' um CAST de verdade (conta
            # pra storm/magecraft).
            spend_mana(state, 3)
            state.firesinger_prepared = False
            on_spell_event(state, "Seething Song", log, kind="cast")
            state.bonus_mana_pool += 5
            changed = True
            continue
        if not candidates:
            break
        pick = min(candidates, key=lambda n: effective_cost(state, n))
        cast_card(state, pick, log)
        changed = True


def try_cast_mdfc_instant_side(state: GameState, log: list):
    name = "Waterlogged Teachings // Inundated Archive"
    if name in state.hand and can_cast(state, name):
        spend_mana(state, effective_cost(state, name))
        state.hand.remove(name)
        on_spell_event(state, name, log, kind="cast")
        pool = [c for c in state.library if c in CARD_DB
                and (CARD_DB[c].ctype == "instant" or "flash" in CARD_DB[c].tags)]
        if pool:
            pick = max(pool, key=lambda n: CARD_DB[n].mv)
            state.library.remove(pick)
            state.hand.append(pick)
        state.graveyard.append(name)


# ---------------------------------------------------------------------------
# Combate
# ---------------------------------------------------------------------------

def try_cast_single_target_tricks(state: GameState, log: list):
    changed = True
    while changed:
        changed = False
        candidates = [n for n in state.hand if (CARD_DB[n].tags & SINGLE_TARGET_TAGS) and can_cast(state, n)]
        if not candidates:
            break
        pick = min(candidates, key=lambda n: effective_cost(state, n))
        cast_single_target_spell(state, pick, log)
        changed = True


def combat_step(state: GameState, log: list):
    attackers = ready_creatures(state)
    if not attackers:
        return
    state.azula_attacking_this_combat = COMMANDER in attackers
    if state.azula_attacking_this_combat:
        # Achado real 2026-09-18 (regra de commander damage, CR 903.10a):
        # "if a player has been dealt 21 or more combat damage by the same
        # commander since the game started, that player loses the game" --
        # nunca modelada. Acumula o poder real da Azula (com pumps/buffs
        # ja aplicados via `creature_power`) cada combate que ela ataca,
        # como se sempre focada no mesmo oponente (linha real disponivel
        # pro piloto).
        state.azula_commander_damage_dealt += creature_power(state, COMMANDER)
        if state.azula_commander_damage_dealt >= 21:
            state.commander_damage_win = True

    for n in attackers:
        # Achado real: o token do Firebender Ascension carrega a tag
        # "firebending1" (so' usada ate' agora pra contar quest counters),
        # mas nunca gerava o {R} que "whenever this attacks, add R" concede
        # de verdade -- Firebending 2 (Azula) generalizado pro mesmo loop.
        atk_tags = CARD_DB[n].tags
        if "firebending1" in atk_tags:
            state.bonus_mana_pool += 1
        if "firebending2" in atk_tags:
            state.bonus_mana_pool += 2

    if state.azula_attacking_this_combat:
        if ("Fire Nation Palace" in state.battlefield and remaining_mana(state) >= 2
                and color_sources(state, "R") >= 1):
            spend_mana(state, 2)
            state.bonus_mana_pool += 4  # firebending 4 concedida, dispara junto com o ataque

    try_cast_single_target_tricks(state, log)

    total_power = sum(creature_power(state, n) for n in attackers)
    proxy_burn(state, total_power)

    if state.frostcliff_mode == "jeskai" and total_power > 0:
        draw_cards(state, 1)

    if "Giggling Skitterspike" in attackers:
        proxy_burn(state, creature_power(state, "Giggling Skitterspike"))
        state.skitterspike_pings_total += 1

    fb_attackers = [n for n in attackers if CARD_DB[n].tags & {"firebending2", "firebending1"}]
    if "Firebender Ascension" in state.battlefield and fb_attackers:
        # "whenever a creature you control attacking causes a triggered
        # ability of that creature to trigger, put a quest counter. At 4+,
        # copy that ability." Aproximado: cada permanente com Firebending
        # que ataca conta 1 quest counter (o proprio gatilho de Firebending
        # e' a triggered ability em questao); ao acumular 4, "copia" um
        # desses gatilhos -- aproximado como +2 de dano proxy (equivalente
        # a mais uma rodada pequena de Firebending convertida em valor),
        # mesmo padrao de aproximacao documentada do Ba Sing Se no Kutzil.
        state.ascension_quest_counters += len(fb_attackers)
        while state.ascension_quest_counters >= 4:
            state.ascension_quest_counters -= 4
            state.ascension_copies_total += 1
            proxy_burn(state, 2)

    state.azula_attacking_this_combat = False


# ---------------------------------------------------------------------------
# Finalizador de storm (Grapeshot + Narset's Reversal/Reiterate)
# ---------------------------------------------------------------------------

def try_storm_finish(state: GameState, log: list):
    if "Grapeshot" in state.hand and can_cast(state, "Grapeshot"):
        cast_card(state, "Grapeshot", log)
        grapeshot_damage = state.storm_grapeshot_max_damage
        for copier, flagname in (("Narset's Reversal", "narset_used_this_turn"),
                                  ("Reiterate", "reiterate_used_this_turn")):
            if (copier in state.hand and can_cast(state, copier) and not getattr(state, flagname)
                    and "Grapeshot" in state.graveyard):
                spend_mana(state, effective_cost(state, copier))
                state.hand.remove(copier)
                on_spell_event(state, copier, log, kind="cast")
                on_spell_event(state, "Grapeshot", log, kind="copy")
                proxy_burn(state, grapeshot_damage)
                state.graveyard.append(copier)
                setattr(state, flagname, True)


def try_cast_remaining_value(state: GameState, log: list):
    changed = True
    while changed:
        changed = False
        candidates = [n for n in state.hand if CARD_DB[n].ctype in ("instant", "sorcery")
                      and n != "Grapeshot" and not (CARD_DB[n].tags & SINGLE_TARGET_TAGS)
                      and can_cast(state, n)]
        if not candidates:
            break
        pick = min(candidates, key=lambda n: effective_cost(state, n))
        cast_card(state, pick, log)
        changed = True


# ---------------------------------------------------------------------------
# Ativacoes diversas (Skitterspike monstrosity)
# ---------------------------------------------------------------------------

def try_activated_abilities(state: GameState, log: list):
    if ("Giggling Skitterspike" in state.battlefield and not state.skitterspike_monstrous
            and remaining_mana(state) >= 5):
        spend_mana(state, 5)
        state.skitterspike_counters += 5
        state.skitterspike_monstrous = True


# ---------------------------------------------------------------------------
# Turno completo
# ---------------------------------------------------------------------------

def cleanup_lava_tubes(state: GameState):
    if "Lava Tubes" not in state.battlefield:
        return
    if state.lava_tubes_depleted:
        state.lava_tubes_depleted = False
        return
    if state.mana_spent_this_turn >= lands_available(state) + rocks_mana(state) + state.treasures:
        state.lava_tubes_depleted = True


def try_cast_commander(state: GameState, log: list):
    """Azula vem da zona de comando, NAO da biblioteca (BASE_LIBRARY tem
    so' as 99 cartas de deck, sem o comandante -- mesmo padrao usado no
    Kutzil/Megatron desta sessao). Achado real (varredura de conjuracao
    fim-a-fim): sem este passo dedicado, `try_cast_permanents()` nunca
    conjura Azula (ela nunca esta em `state.hand`), entao ela NUNCA entra
    em campo -- bug real que zerava o motor inteiro do comandante (sem
    Azula em campo, Firebending e o gatilho de copia dela nunca disparam)."""
    if state.commander_in_play or not can_cast(state, COMMANDER):
        return
    cost = effective_cost(state, COMMANDER)
    spend_mana(state, cost)
    state.commander_cast_count += 1
    # Contra-ataque (`try_smart_opponent_counter`, 7a categoria do modo de
    # resiliencia -- so' faz sentido no exato momento do cast, mesma
    # logica do Megatron/Ur-Dragon/Hei Bai/Edgar Markov/Vihaan/Nekusar):
    # mana e taxa ja' foram gastos ACIMA (CR 903.10a/608.2b contam
    # "cast", nao "resolved") -- so' mira o comandante, e' o motor de
    # Firebending/copia inteiro do deck. `interaction_rng is None` (modo
    # padrao) faz isso ser sempre False, sem custo nenhum de
    # bit-identidade. `try_cast_commander` roda 2x por turno (ver
    # `run_turn`) -- se contra-atacada na 1a chamada, a 2a tenta de novo
    # mais tarde no mesmo turno se sobrar mana, com a taxa ja' maior
    # (`commander_cast_count` ja' incrementado) -- comportamento real
    # (um jogador tentaria de novo se achasse mais mana).
    if try_smart_opponent_counter(state):
        return
    state.commander_in_play = True
    if state.commander_cast_turn is None:
        state.commander_cast_turn = state.turn
    enter_battlefield(state, COMMANDER, log)


def run_turn(state: GameState, log: list):
    state.turn += 1
    state.lands_played_this_turn = 0
    state.tapped_land_this_turn = None
    state.mana_spent_this_turn = 0
    state.bonus_mana_pool = 0
    state.creature_power_mods = {}
    state.spells_cast_this_turn = 0
    state.haste_grants_this_turn = set()
    state.reiterate_used_this_turn = False
    state.narset_used_this_turn = False
    state.cards_drawn_this_turn = 0

    draw_cards(state, 1)
    play_land(state, log)
    try_cast_commander(state, log)
    try_cast_permanents(state, log)
    try_cast_nontarget_value(state, log)
    try_cast_mdfc_instant_side(state, log)
    try_activated_abilities(state, log)
    try_cast_commander(state, log)  # pode ter ficado castavel so' depois dos rituais/rocks acima
    try_cast_permanents(state, log)  # mana liberada por rituais pode abrir mais permanentes

    combat_step(state, log)

    try_cast_nontarget_value(state, log)
    try_cast_remaining_value(state, log)
    try_cast_single_target_tricks(state, log)
    try_bulk_up_flashback(state, log)
    try_storm_finish(state, log)
    try_cast_remaining_value(state, log)

    while len(state.hand) > 7:
        worst = min(state.hand, key=lambda c: CARD_DB[c].mv if c in CARD_DB else 0)
        state.hand.remove(worst)
        state.graveyard.append(worst)

    cleanup_lava_tubes(state)


# ---------------------------------------------------------------------------
# Decklist
# ---------------------------------------------------------------------------

DECKLIST_TEXT = """
1 Abandon Attachments
1 An Offer You Can't Refuse
1 Ancestors' Aid
1 Arcane Signet
1 Archmage Emeritus
1 Archmage of Runes
1 Baral, Chief of Compliance
1 Big Score
1 Blazing Firesinger // Seething Song
1 Borne Upon a Wind
1 Brute Force
1 Bulk Up
1 Chandra's Ignition
1 Chaos Warp
1 Counterspell
1 Crimson Wisps
1 Demand Answers
1 Dreadmaw's Ire
1 Electrodominance
1 Expedite
1 Firebender Ascension
1 Fists of Flame
1 Flashback
1 Frantic Search
1 Frostcliff Siege
1 Geth's Summons
1 Giggling Skitterspike
1 Gingerbrute
1 Goblin Electromancer
1 Grapeshot
1 Innocent Blood
1 Invigorated Rampage
1 Invoke Calamity
1 Kediss, Emberclaw Familiar
1 Leap
1 Leyline of Anticipation
1 Lightning Bolt
1 Lunar Frenzy
1 Narset's Reversal
1 Nightscape Familiar
1 Reiterate
1 Run Amok
1 Sazacap's Brew
1 Seething Song
1 Shadow Rift
1 Snap
1 Sol Ring
1 Soul's Fire
1 Storm-Kiln Artist
1 Stormcatch Mentor
1 Tablet of Discovery
1 Talisman of Dominance
1 Temur Battle Rage
1 Thought Scour
1 Thrill of Possibility
1 Titan's Strength
1 Torrential Gearhulk
1 Unexpected Windfall
1 Unleash Fury
1 Veyran, Voice of Duality
1 Wash Away
1 Waterlogged Teachings // Inundated Archive
1 Zada, Hedron Grinder
1 Choked Estuary
1 Command Tower
1 Darkwater Catacombs
1 Dragonskull Summit
1 Drowned Catacomb
1 Emergence Zone
1 Exotic Orchard
1 Fire Nation Palace
1 Frostboil Snarl
1 Grixis Panorama
6 Island
1 Lava Tubes
5 Mountain
1 Opal Palace
1 Secret Tunnel
1 Seething Landscape
1 Shadowblood Ridge
1 Shivan Reef
1 Soaring Seacliff
1 Sunken Hollow
5 Swamp
1 Underground River
1 Watery Grave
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

KEEPERS = {"Sol Ring", "Arcane Signet", "Talisman of Dominance", COMMANDER}


def should_keep(hand: list, mulligans: int) -> bool:
    lands = sum(1 for c in hand if c in LAND_NAMES or c in MDFC_LAND_FACES)
    if mulligans >= 3:
        return True
    if lands < 2 or lands > 5:
        return False
    return True


def bottom_priority(card: str) -> int:
    if card in LAND_NAMES or card in MDFC_LAND_FACES:
        return 0
    if card == COMMANDER:
        return 5
    return CARD_DB[card].mv if card in CARD_DB else 1


def mulligan(state: GameState):
    # Achado real 2026-09-18 (mesma convencao usada em todos os goldfishes
    # manuais do usuario no Archidekt): o 1o mulligan e' GRATIS -- mao final
    # continua com 7 cartas. So' a partir do 2o mulligan a punicao real do
    # London Mulligan (bottom N-1 cartas) entra.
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
# Modo de resiliencia (interacao de oponente) — 2026-09-21
# ---------------------------------------------------------------------------
# Porte completo do design FINAL ja' validado nos outros 11 decks desta
# sessao (Megatron/Ur-Dragon/Hei Bai/Edgar Markov/Ulalek/Toph/Prismatic
# Bridge/Maralen/Rat King Verminister/Vihaan/Nekusar). 7 categorias
# padronizadas (removal/attack/discard/wipe/graveyard-wipe/
# graveyard-snipe/counterspell), 1 rolagem "algum wipe acontece" +
# escolha ponderada de 1 TIPO so', gate de atencao por oponente,
# supressao de ataque pos-wipe simetrico.
#
# Igual ao Vihaan/Nekusar (os outros 2 decks desta sessao a nascer sem
# retrofit): ja' nasce com a correcao de CR 903.9a aplicada desde a 1a
# linha (`remove_permanent`, ver docstring) -- mas SEM nenhum efeito
# numerico, ja' que este e' um deck spellslinger/magecraft/storm, com
# ZERO cartas "creature dies" (grep confirmado) e ZERO motor de
# aristocrata/sacrificio -- mais proximo do Ur-Dragon/Hei Bai/Ulalek
# (correcao estrutural). Tem 1 token agregado real (`state.treasures`,
# igual ao Vihaan) -- o wipe de artefato zera ele tambem.

NUM_OPPONENTS = 3  # premissa declarada (mesa de 4), mesma convencao dos outros 11 decks

INTERACTION_SETUP_TURNS = 2
# Turnos 1-2 sao sempre setup, sem chance de reacao nenhuma -- o
# oponente ainda nao tem motivo/mana pra reagir.


def interaction_chance(state: GameState) -> float:
    """Formula compartilhada de 'chance do oponente reagir esse turno' --
    identica aos outros 11 decks: escala com o impacto do meu proprio
    board (permanentes nao-terreno em campo). Treasures somam ao
    impacto tambem -- sao permanentes reais na mesa, so' nao tem entrada
    nomeada em `state.battlefield`."""
    board_impact = sum(1 for n in state.battlefield if n not in LAND_NAMES) + state.treasures
    return min(0.10 + 0.03 * board_impact, 0.75)


OPPONENT_ATTENTION_CHANCE = 1.0 / NUM_OPPONENTS
# Gate de "esse oponente esta' de olho em mim esse turno" -- chance
# BASE de que um turno de oponente qualquer seja sobre MIM, antes de
# qualquer ajuste por ameaca de board (que ja' fica dentro de
# `interaction_chance()`). Rolado 1x no INICIO de `try_smart_opponent_
# turn`, antes de qualquer categoria.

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
# Pesos relativos de cada TIPO de sweeper (criatura/artefato/
# encantamento) -- design final ja' validado nos outros 11 decks: 1
# rolagem "algum wipe acontece" (soma dos 3 pesos) + SO' DEPOIS escolha
# ponderada de qual TIPO, restrita aos tipos com pelo menos 1 alvo legal
# em campo (incluindo Treasures agregados). Wipe de criatura muito mais
# comum numa lista real que artefato/encantamento.
WIPE_TYPE_WEIGHTS = {
    "creature": BOARD_WIPE_CHANCE_FACTOR,
    "artifact": ARTIFACT_WIPE_CHANCE_FACTOR,
    "enchantment": ENCHANTMENT_WIPE_CHANCE_FACTOR,
}
TOTAL_WIPE_CHANCE_FACTOR = sum(WIPE_TYPE_WEIGHTS.values())

INTERACTION_ENGINE_PRIORITY = [
    "Veyran, Voice of Duality",
    "Zada, Hedron Grinder",
    "Storm-Kiln Artist",
    "Archmage Emeritus",
    "Archmage of Runes",
    "Baral, Chief of Compliance",
    "Goblin Electromancer",
    "Stormcatch Mentor",
    "Nightscape Familiar",
]
# Mesmo conjunto curado de `ENGINE_CREATURES` (ja' existente no
# arquivo, usado por `try_cast_permanents` pra priorizar conjuracao) --
# reordenado por prioridade de ameaca real: Veyran (dobra QUALQUER
# gatilho de magecraft) > Zada (motor de copia central do deck) >
# Storm-Kiln Artist (Treasure + corpo escalavel) > Archmage
# Emeritus/Archmage of Runes (draw/mana recorrente) > Baral/Goblin
# Electromancer (reducao de custo recorrente) > Stormcatch
# Mentor/Nightscape Familiar. O proprio Azula fica DE FORA de proposito
# -- ja' tem categoria dedicada (`try_smart_opponent_counter`, mira o
# CAST dela especificamente) e remocao pontual nao a mata de verdade
# mesmo (vai pra zona de comando via `remove_permanent`, recastavel
# depois pagando a taxa de novo), entao um oponente esperto prefere
# gastar a remocao pontual numa peca irrecuperavel.

OPPONENT_ATTACKER_PROFILES = [
    ("Knight Token", 2), ("Saproling Token", 1), ("Vampire Token", 1),
    ("Zombie Token", 2), ("Soldier Token", 1), ("Goblin Token", 1),
    ("Elemental Token", 3),
]
# Mesmos perfis genericos ja' validados nos outros 11 decks -- sem
# toughness, este arquivo nao modela bloqueio de um oponente de
# verdade. Todo ataque conecta.


def try_smart_opponent_removal(state: GameState) -> Optional[str]:
    """Remocao 'inteligente' -- mira sempre a peca-motor de maior
    prioridade presente em campo (`INTERACTION_ENGINE_PRIORITY`), nunca
    aleatorio."""
    if state.interaction_rng is None or state.turn <= INTERACTION_SETUP_TURNS:
        return None
    present = [n for n in INTERACTION_ENGINE_PRIORITY if n in state.battlefield]
    if not present:
        return None
    if state.interaction_rng.random() >= interaction_chance(state):
        return None
    target = present[0]
    remove_permanent(state, target, source="opponent_removal")
    state.smart_removals_total += 1
    state.smart_removal_log.append((state.turn, target))
    return target


def try_smart_opponent_attack(state: GameState) -> Optional[str]:
    """Ataque de oponente -- SEM bloqueio (limitacao estrutural: este
    arquivo nao modela bloqueio de nenhum tipo). Sempre conecta em
    `state.life`.

    Se `state.wiped_this_round` (algum wipe ja' disparou nesta rodada,
    de qualquer oponente, incluindo este mesmo turno) a chance cai pra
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
    """Discard aleatorio -- mesma logica dos outros 11 decks (alvo
    puramente ao acaso na mao, sem filtro nenhum)."""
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
    comandante->zona de comando). Azula nunca e' artefato/encantamento
    (Legendary Creature, tags {"commander", "firebending2",
    "azula_copy_trigger"}, confirmado no CARD_DB), entao so' e' alvo do
    wipe de criatura -- exatamente como deveria (CR 903.9a: ela
    genuinamente morre nesse caso, so' depois volta pra zona de
    comando).

    Design de 2 passos (nao 3 rolagens independentes): 1) rola 1x se
    ALGUM wipe acontece esse turno de oponente, chance =
    `interaction_chance() * TOTAL_WIPE_CHANCE_FACTOR`; 2) SO' se isso
    disparar, escolhe qual TIPO de sweeper via escolha ponderada
    (`state.interaction_rng.choices`) restrita aos tipos que tem pelo
    menos 1 alvo legal em campo (incluindo Treasures agregados pro tipo
    'artifact'). Sem nenhum gatilho de morte pra disparar neste deck
    (ver nota estrutural no topo da secao)."""
    if state.interaction_rng is None or state.turn <= INTERACTION_SETUP_TURNS:
        return None
    if state.interaction_rng.random() >= interaction_chance(state) * TOTAL_WIPE_CHANCE_FACTOR:
        return None
    has_artifact_tokens = state.treasures > 0
    candidates = {
        "creature": [n for n in state.battlefield if is_creature_card(n)],
        "artifact": [n for n in state.battlefield if is_artifact_card(n)],
        "enchantment": [n for n in state.battlefield if is_enchantment_card(n)],
    }
    available = [t for t in candidates if candidates[t]]
    if has_artifact_tokens and "artifact" not in available:
        available.append("artifact")
    if not available:
        return None
    wipe_type = state.interaction_rng.choices(available, weights=[WIPE_TYPE_WEIGHTS[t] for t in available])[0]
    targets = candidates[wipe_type]
    hit_creature = any(is_creature_card(n) for n in targets)
    for n in targets:
        remove_permanent(state, n, source=f"opponent_{wipe_type}_wipe")
    log_targets = targets[:]
    if wipe_type == "creature":
        state.smart_wipes_total += 1
        state.smart_wipe_log.append((state.turn, log_targets))
    elif wipe_type == "artifact":
        if state.treasures:
            log_targets = targets + [f"{state.treasures} treasure(s)"]
            state.treasures = 0
        state.smart_artifact_wipes_total += 1
        state.smart_artifact_wipe_log.append((state.turn, log_targets))
    else:
        state.smart_enchantment_wipes_total += 1
        state.smart_enchantment_wipe_log.append((state.turn, log_targets))
    if hit_creature:
        state.wiped_this_round = True
    return log_targets


def try_smart_opponent_graveyard_wipe(state: GameState) -> Optional[list]:
    """Graveyard hate, modelo MASS EXILE (Bojuka Bog/Soul-Guide
    Lantern-style) -- dispara NO MAXIMO 1x por partida inteira
    (`state.graveyard_wipe_used`). Relevante de verdade neste deck --
    Bulk Up (flashback) e Flashback dependem do cemiterio."""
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
    Ooze/Cease-style) -- repetivel todo turno. Alvo SMART: maior MV
    entre criatura no cemiterio."""
    if state.interaction_rng is None or state.turn <= INTERACTION_SETUP_TURNS:
        return None
    candidates = [c for c in state.graveyard if is_creature_card(c)]
    if not candidates:
        return None
    if state.interaction_rng.random() >= interaction_chance(state) * GRAVEYARD_SNIPE_CHANCE_FACTOR:
        return None
    target = max(candidates, key=lambda n: CARD_DB[n].mv)
    state.graveyard.remove(target)
    state.smart_graveyard_snipes_total += 1
    state.smart_graveyard_snipe_log.append((state.turn, target))
    return target


def try_smart_opponent_counter(state: GameState) -> bool:
    """Counterspell -- so' mira a conjuracao do proprio Azula (mesma
    logica dos outros 11 decks: o motor inteiro do deck depende do
    comandante resolver -- Firebending + gatilho de copia). Chamada de
    dentro de `try_cast_commander()`, nao do loop de `simulate_one_
    with_interaction` -- so' faz sentido no exato momento do cast,
    dentro do MEU turno."""
    if state.interaction_rng is None or state.turn <= INTERACTION_SETUP_TURNS:
        return False
    if state.interaction_rng.random() >= interaction_chance(state) * COUNTERSPELL_CHANCE_FACTOR:
        return False
    state.smart_counters_total += 1
    state.smart_counter_log.append(state.turn)
    return True


def try_smart_opponent_turn(state: GameState):
    """Simula O TURNO DE UM oponente dentro da rodada entre os meus
    turnos (Regra #6 do CLAUDE.md: bug de orquestracao de turno que
    auditoria carta-a-carta nao pega). Chamada `NUM_OPPONENTS` vezes por
    rodada -- um wipe de um oponente ANTERIOR na rodada continua
    afetando corretamente o ataque de um oponente POSTERIOR na MESMA
    rodada (chamadas em sequencia, mesmo `state`).

    Gate de atencao: antes de rolar QUALQUER categoria, este turno de
    oponente precisa passar em `OPPONENT_ATTENTION_CHANCE`. Wipe e
    ataque nao precisam de exclusao mutua manual aqui: `try_smart_
    opponent_attack` ja' se auto-regula via `state.wiped_this_round`
    (setado por `try_smart_opponent_wipe`, que roda antes, dentro desta
    mesma chamada)."""
    if state.turn > INTERACTION_SETUP_TURNS and state.interaction_rng.random() >= OPPONENT_ATTENTION_CHANCE:
        return
    try_smart_opponent_wipe(state)
    try_smart_opponent_attack(state)
    try_smart_opponent_graveyard_wipe(state)
    try_smart_opponent_graveyard_snipe(state)
    try_smart_opponent_removal(state)
    try_smart_opponent_discard(state)


def simulate_one_with_interaction(seed: int, turns: int = 10) -> GameState:
    """Mesmo goldfish de `simulate_one`, mas com `NUM_OPPONENTS` turnos
    de oponente de verdade simulados (`try_smart_opponent_turn`) a cada
    rodada entre os meus turnos. Counterspell (7a categoria) NAO mora
    neste loop -- ver `try_smart_opponent_counter`, chamada de dentro de
    `try_cast_commander()` no exato momento do cast do comandante.

    NUNCA chamado por `run_batch`/`simulate_one` padrao (nem o loop
    aqui, nem o counter dentro de `try_cast_commander` -- ambos ficam
    inertes sem `interaction_rng`). Retorna o `GameState` bruto (nao um
    resumo), mesma convencao dos outros 11 decks, pra inspecao
    detalhada das metricas de resiliencia."""
    state = GameState(rng=random.Random(seed), interaction_rng=random.Random(seed + 999_999))
    state.library = BASE_LIBRARY[:]
    state.rng.shuffle(state.library)
    mulligan(state)
    if "Leyline of Anticipation" in state.hand:
        state.hand.remove("Leyline of Anticipation")
        state.battlefield.append("Leyline of Anticipation")
    log = []
    for t in range(turns):
        run_turn(state, log)
        state.wiped_this_round = False
        for _ in range(NUM_OPPONENTS):
            try_smart_opponent_turn(state)
    return state


def run_batch_with_interaction(n=2000, turns=10, seed_base=6000000):
    """Batch do modo de resiliencia -- reporta so' as metricas
    relevantes pra 'o motor aguenta perder a peca central?', nao
    duplica o relatorio inteiro do `run_batch` padrao."""
    states = [simulate_one_with_interaction(seed_base + i, turns=turns) for i in range(n)]

    def avg(vals):
        return sum(vals) / len(vals) if vals else 0.0

    print(f"n={n}, seed_base={seed_base}, turns={turns} (MODO RESILIENCIA -- wipe + graveyard hate + "
          f"remocao + ataque + discard aleatorio + counterspell de oponente)")
    print(f"Avg counterspells sofridos (so' mira a conjuracao da Azula): "
          f"{avg([s.smart_counters_total for s in states]):.2f}")
    cmd_cast = [s.commander_cast_turn for s in states if s.commander_cast_turn is not None]
    print(f"  -- Turno medio de conjuracao QUE RESOLVEU: {avg(cmd_cast):.2f} | "
          f"nunca resolveu em {turns} turnos: {100*(n-len(cmd_cast))/n:.1f}%")
    print(f"Avg board wipes sofridos: {avg([s.smart_wipes_total for s in states]):.2f}")
    print(f"Avg artifact wipes sofridos: {avg([s.smart_artifact_wipes_total for s in states]):.2f}")
    print(f"Avg enchantment wipes sofridos: {avg([s.smart_enchantment_wipes_total for s in states]):.2f}")
    gy_wiped = sum(1 for s in states if s.smart_graveyard_wipes_total > 0)
    print(f"Partidas com graveyard wipe sofrido (no maximo 1x/partida): {100*gy_wiped/n:.1f}%")
    print(f"Avg graveyard snipes sofridos (sempre a maior MV criatura): "
          f"{avg([s.smart_graveyard_snipes_total for s in states]):.2f}")
    print(f"Avg remocoes inteligentes sofridas: {avg([s.smart_removals_total for s in states]):.2f}")
    print(f"Avg ataques sofridos: {avg([s.smart_attacks_taken_total for s in states]):.2f}")
    print(f"Avg descartes sofridos: {avg([s.smart_discards_total for s in states]):.2f}")
    return states


# ---------------------------------------------------------------------------
# Simulacao
# ---------------------------------------------------------------------------

def simulate_one(seed: int, turns: int = 10) -> GameState:
    state = GameState(rng=random.Random(seed))
    state.library = BASE_LIBRARY[:]
    state.rng.shuffle(state.library)
    mulligan(state)

    if "Leyline of Anticipation" in state.hand:
        state.hand.remove("Leyline of Anticipation")
        state.battlefield.append("Leyline of Anticipation")

    log = []
    for _ in range(turns):
        run_turn(state, log)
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
    print(f"Treasures criados (media): {avg(lambda s: s.treasures_created_total):.1f}")
    print(f"Eventos de copia Zada (media): {avg(lambda s: s.zada_copy_events_total):.1f}")
    print(f"Draws extra via Zada (media): {avg(lambda s: s.zada_extra_draws_total):.1f}")
    print(f"Copias via Azula atacando (media): {avg(lambda s: s.azula_copy_events_total):.1f}")
    print(f"Dobras via Veyran (media): {avg(lambda s: s.veyran_doubles_total):.1f}")
    print(f"Grapeshots conjurados (media): {avg(lambda s: s.storm_grapeshot_events_total):.2f}")
    print(f"Maior dano de 1 Grapeshot (max entre partidas): {max(s.storm_grapeshot_max_damage for s in results)}")
    print(f"Interacao jogada (media): {avg(lambda s: s.interaction_plays):.1f}")
    print(f"Mulligans (media): {avg(lambda s: s.mulligans):.2f}")
    cmd_dmg = sum(1 for s in results if s.commander_damage_win)
    print(f"Auto-win via commander damage (21+ da propria Azula, CR 903.10a): {100*cmd_dmg/n:.1f}% "
          f"| Dano de commander acumulado (media): {avg(lambda s: s.azula_commander_damage_dealt):.2f}")
    print(f"Biblioteca esgotada em: {sum(1 for s in results if s.library_emptied)}/{n}")

    if out_path:
        with open(out_path, "w") as f:
            for s in results:
                row = {
                    "proxy_damage_total": s.proxy_damage_total,
                    "cards_drawn_extra": s.cards_drawn_extra,
                    "treasures_created_total": s.treasures_created_total,
                    "zada_copy_events_total": s.zada_copy_events_total,
                    "zada_extra_draws_total": s.zada_extra_draws_total,
                    "azula_copy_events_total": s.azula_copy_events_total,
                    "veyran_doubles_total": s.veyran_doubles_total,
                    "storm_grapeshot_events_total": s.storm_grapeshot_events_total,
                    "storm_grapeshot_max_damage": s.storm_grapeshot_max_damage,
                    "interaction_plays": s.interaction_plays,
                    "mulligans": s.mulligans,
                    "library_emptied": s.library_emptied,
                }
                f.write(json.dumps(row) + "\n")
    return results


if __name__ == "__main__":
    import os
    out = os.path.join(os.path.dirname(__file__), "azula_v1_runs.jsonl")
    run_batch(3000, seed_base=1_000_000, turns=8, out_path=out)
