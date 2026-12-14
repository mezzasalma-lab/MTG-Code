#!/usr/bin/env python3
"""
Beorn the Fierce — Goldfish Simulator v1
Escrito por Claude (nao pelo usuario). Heuristico, nao e um motor de regras completo.
Tags derivadas de oracle_text real (Scryfall), nao inventadas.
Modelo de mana simplificado por ser mono-verde: total de fontes de mana (contagem),
mais uma checagem separada de "fontes verdes" pra cartas com pip GG/GGG/GGGG,
ja que 4 terrenos do deck (War Room, Scavenger Grounds, Nykthos, Reliquary Tower)
so produzem incolor como habilidade basica, a menos que Yavimaya (que faz todo
terreno virar Floresta) esteja em campo - Nykthos tem uma segunda habilidade
ativada (devocao) e War Room uma ativacao de compra, ambas implementadas a parte.
Auditoria de gatilhos: toda carta foi conferida contra o oracle_text real
(scryfall-cache/oracle-cache.json). Gaps conscientemente fora de escopo (exigem
inventar estado de oponente, ou modelar um 2o modo de cast pra MDFC/Aventura) estao
documentados inline onde aparecem - ver goldfish-log.md, Correcao #5, pra a lista
completa.
"""

from __future__ import annotations
import copy, random, json, statistics
from collections import Counter
from dataclasses import dataclass, field
from typing import Dict, List, Set, Optional

COMMANDER = "Beorn the Fierce"

DECKLIST_TEXT = r"""
1 Ambush Viper
1 Archdruid's Charm
1 Ayula, Queen Among Bears
1 Ayula's Influence
1 Bala Ged Recovery // Bala Ged Sanctuary
1 Beast Whisperer
1 Beast Within
1 Beorn, Reluctant Host // Till and Tend
1 Beorn's Hospitality
1 Birds of Paradise
1 Chameleon Colossus
1 Chronicle of Victory
1 Cultivate
1 Craterhoof Behemoth
1 Dancing from Dark to Dawn
1 Emerald Medallion
1 Eternal Witness
1 Ezuri's Predation
1 Firdoch Core
1 Forgotten Ancient
1 Lumra, Bellow of the Woods
1 Garruk's Uprising
1 Genji Glove
1 Germination Practicum
1 The Great Henge
1 Ghalta, Primal Hunger
1 Gigantic Big Bear
1 Goreclaw, Terror of Qal Sisma
1 Haywire Mite
1 Heroic Intervention
1 Allosaurus Shepherd
1 Last March of the Ents
1 Lightning Greaves
1 Little Bear
1 Llanowar Elves
1 Lotus Cobra
1 Managorger Hydra
1 Maskwood Nexus
1 Necklace of Girion
1 Natural Order
1 Obscuring Haze
1 Ohran Frostfang
1 Patchwork Banner
1 Radagast of Rhosgobel
1 Defiler of Vigor
1 Return of the Wildspeaker
1 Roaming Throne
1 Herd Heirloom
1 Selvala, Heart of the Wilds
1 Shamanic Revelation
1 Sol Ring
1 Solemn Simulacrum
1 Song of the Dryads
1 Thought Vessel
1 Springleaf Parade
1 Three Visits
1 Tireless Provisioner
1 Tireless Tracker
1 Titania's Command
1 Toski, Bearer of Secrets
1 Tribute to the World Tree
1 Unnatural Growth
1 War Room
1 Scavenger Grounds
1 Nykthos, Shrine to Nyx
1 Yavimaya, Cradle of Growth
1 Reliquary Tower
1 Boseiju, Who Endures
31 Forest
"""

# ---------------------------------------------------------------------------
# Chaves da rodada de 2026-10-23 (troca Ram Through -> Herd Heirloom, pedida pelo usuario: "troquei o Ram Through por Herd Heirloom para dar Trample e compra de cartas")
# ---------------------------------------------------------------------------
# `HERD_HEIRLOOM_IN_DECK`: composicao do baralho. True = a lista de hoje (Herd Heirloom); False = a lista de antes (Ram Through, NA MESMA posicao do DECKLIST_TEXT, para o embaralhamento
#   da mesma semente cair igual: o A/B fica pareado carta-a-carta).
# `HERD_HEIRLOOM_MANA` (habilidade 1: "{T}: Add one mana of any color. Spend this mana only to cast a creature spell.") e `HERD_HEIRLOOM_DRAW` (habilidade 2: "{T}: Until end of turn, target creature you
#   control with power 4 or greater gains trample and 'Whenever this creature deals combat damage to a player, draw a card.'"): as duas usam o MESMO {T}, uma por turno. False = a habilidade nao existe.
# `BEORN_TRIGGER_AT_BEGINNING_OF_COMBAT` (achado de leitura de clausula, 2026-10-23, nao e' da troca): o gatilho da Beorn e' "At the beginning of combat on your turn" (oraculo + ruling 2026-06-29),
#   NAO "whenever Beorn attacks": dispara com a Beorn em campo mesmo doente de invocacao e mesmo sem atacar. O codigo exigia `can_attack(Beorn)`. False = o comportamento de antes.
HERD_HEIRLOOM_IN_DECK = True
HERD_HEIRLOOM_MANA = True
HERD_HEIRLOOM_DRAW = True
BEORN_TRIGGER_AT_BEGINNING_OF_COMBAT = True


def current_decklist() -> List[str]:
    """Lista de 99 do jogo. Com HERD_HEIRLOOM_IN_DECK=False troca a linha do Herd Heirloom pela do Ram Through (mesma posicao => mesma permutacao da semente)."""
    text = DECKLIST_TEXT if HERD_HEIRLOOM_IN_DECK else DECKLIST_TEXT.replace("1 Herd Heirloom", "1 Ram Through")
    return parse_decklist(text)

# =========================================================
# CARD MODEL
# =========================================================

@dataclass
class Card:
    name: str
    mv: int
    types: Set[str]
    tags: Set[str] = field(default_factory=set)
    g_pips: int = 0          # quantos simbolos {G} no custo (0 pra terrenos/rocks incolores)
    notes: Dict = field(default_factory=dict)

CARD_DB: Dict[str, Card] = {}

def add(name, mv, types, tags=None, g_pips=0, notes=None):
    CARD_DB[name] = Card(name, mv, set(types), set(tags or []), g_pips, dict(notes or {}))

def C(name: str) -> Card:
    return CARD_DB.get(name, Card(name, 3, {"Spell"}))

def is_land(name): return "Land" in C(name).types
def is_creature(name): return "Creature" in C(name).types
def is_artifact(name): return "Artifact" in C(name).types
def is_enchantment(name): return "Enchantment" in C(name).types
def is_spell(name): return not is_land(name)
def has_tag(name, tag): return tag in C(name).tags

# Commander — Beorn the Fierce {3}{G}{G}
add(COMMANDER, 5, {"Creature"}, {"commander","bear"}, g_pips=2,
    notes={"anthem_bear": True})

# -------- Lands --------
# green_source: produz G diretamente. c_only: so incolor a menos que Yavimaya esteja em campo.
land_defs = [
    ("War Room", {"c_only"}),
    ("Scavenger Grounds", {"c_only"}),
    ("Nykthos, Shrine to Nyx", {"c_only"}),
    ("Yavimaya, Cradle of Growth", {"green_source","makes_all_forests"}),
    ("Reliquary Tower", {"c_only","no_max_hand"}),
    # Channel - "{1}{G}, Discard this card: Destroy target artifact,
    # enchantment, or nonbasic land AN OPPONENT CONTROLS." Tag
    # "removal_channel" documentada mas sem dispatch de proposito: exige
    # alvo de oponente que este goldfish solo nao modela (mesma classe de
    # "opponent_dependent" ja usada noutras cartas) - conferido/documentado
    # 2026-08-30, nao e' lacuna silenciosa.
    ("Boseiju, Who Endures", {"green_source","removal_channel"}),
    ("Forest", {"green_source","basic"}),
    ("Bala Ged Recovery // Bala Ged Sanctuary", {"green_source"}),  # land side (Sanctuary)
]
for name, tags in land_defs:
    add(name, 0, {"Land"}, tags)

# -------- Ramp / mana --------
ramp_defs = [
    ("Birds of Paradise", 1, {"Creature"}, {"ramp","green_source_any"}),
    ("Llanowar Elves", 1, {"Creature"}, {"ramp","green_source"}),
    ("Sol Ring", 1, {"Artifact"}, {"ramp","fast_mana","c_only"}),
    ("Lotus Cobra", 2, {"Creature"}, {"ramp","landfall_mana"}),
    ("Selvala, Heart of the Wilds", 3, {"Creature"}, {"ramp","green_source_any","legendary","draw_engine_conditional"}),
    ("Thought Vessel", 2, {"Artifact"}, {"ramp","c_only","no_max_hand"}),
    # "{4}: This artifact becomes a 4/4 artifact creature until end of turn."
    # Nao modelada (2026-08-30, auditoria completa): ja conta como corpo
    # Bear (changeling) e fonte de mana pra tudo que checa "criatura Bear
    # em campo"; virar criatura por 4 mana so' importa pra atacar, e este
    # simulador nao modela dano de combate exato por criatura individual -
    # decisao de escopo documentada, nao esquecimento.
    ("Firdoch Core", 3, {"Artifact"}, {"ramp","green_source_any","changeling","bear_type"}),
    ("Necklace of Girion", 3, {"Artifact"}, {"ramp","green_source","legendary","counters_engine"}),
    ("Patchwork Banner", 3, {"Artifact"}, {"ramp","green_source_any","anthem_tribal"}),
    ("Cultivate", 3, {"Sorcery"}, {"ramp","land_ramp"}),
    ("Sakura-Tribe Elder", 1, {"Creature"}, {"ramp","land_ramp","chump"}),
    ("Three Visits", 2, {"Sorcery"}, {"ramp","land_ramp"}),
    ("Solemn Simulacrum", 4, {"Creature"}, {"ramp","land_ramp","draw_on_death"}),
    ("Emerald Medallion", 2, {"Artifact"}, {"cost_reducer"}),
    ("Radagast of Rhosgobel", 4, {"Creature"}, {"cost_reducer","legendary"}),
    # Herd Heirloom {1}{G} Artifact (oraculo + ruling lidos ao vivo em 2026-10-23, dados/scryfall_oraculo_rulings_2026-10-23.json):
    #   "{T}: Add one mana of any color. Spend this mana only to cast a creature spell."
    #   "{T}: Until end of turn, target creature you control with power 4 or greater gains trample and 'Whenever this creature deals combat damage to a player, draw a card.'"
    #   ruling 2025-04-04: depois que a 2a habilidade resolve, baixar o poder da criatura abaixo de 4 nao tira as habilidades.
    # NAO leva a tag "ramp": o mana dela so' paga magia de CRIATURA (`creature_mana_bonus`, `can_cast`, `spend_for_spell`), nao entra em total_mana(). As 2 habilidades dividem o mesmo {T}.
    # Artefato nao-criatura: sem doenca de invocacao (CR 302.6 so' vale para criatura).
    ("Herd Heirloom", 2, {"Artifact"}, {"creature_mana_rock", "combat_draw_enabler"}),
]
for name, mv, typ, tags in ramp_defs:
    add(name, mv, typ, tags, g_pips=(1 if "green_source" in tags and "green_source_any" not in tags else 0))

# -------- Card draw --------
draw_defs = [
    ("Beast Whisperer", 4, {"Creature"}, {"draw_engine"}),
    ("Garruk's Uprising", 3, {"Enchantment"}, {"draw_engine","trample_anthem"}),
    ("Ohran Frostfang", 5, {"Creature"}, {"draw_engine","deathtouch_anthem"}),
    ("Toski, Bearer of Secrets", 4, {"Creature"}, {"draw_engine","legendary","indestructible"}),
    ("Return of the Wildspeaker", 5, {"Instant"}, {"burst_draw"}),
    ("Shamanic Revelation", 5, {"Sorcery"}, {"burst_draw"}),
    ("The Great Henge", 9, {"Artifact"}, {"draw_engine","legendary","cost_reducer_power","counters_engine"}),
    ("Tireless Tracker", 3, {"Creature"}, {"draw_engine","landfall"}),
    ("Last March of the Ents", 8, {"Sorcery"}, {"burst_draw","cheat_into_play","finisher_setup"}),
]
for name, mv, typ, tags in draw_defs:
    add(name, mv, typ, tags, g_pips=1)

# -------- Removal --------
removal_defs = [
    ("Beast Within", 3, {"Instant"}, {"removal"}),
    ("Song of the Dryads", 3, {"Enchantment"}, {"removal"}),
    # [2026-10-23] Ram Through saiu da lista (o usuario o trocou pelo Herd Heirloom); a entrada fica no CARD_DB so' para o baralho de ANTES
    # (HERD_HEIRLOOM_IN_DECK=False, bit-identidade com o snapshot e A/B).
    # Ram Through (achado real 2026-08-31, troca pedida pelo usuario no lugar
    # do Sakura-Tribe Elder - reforca o pacote de remocao, 5->6 efeitos, sem
    # mudar Bracket): "{1}{G} instant - target creature you control deals
    # damage equal to its power to target creature you don't control (excesso
    # vai na cara do oponente se tiver trample)." Encaixe direto no plano do
    # deck (poder alto via counters/Craterhoof/Ghalta, trample comum via
    # Beorn/Craterhoof) - mesma convencao "removal" das outras (Regra 1: sem
    # oponente real, conta como conjurada quando ha mana sobrando, sem efeito
    # de combate real).
    ("Ram Through", 2, {"Instant"}, {"removal"}),
    # Sem "removal": dos 3 modos reais (tutor criatura/terreno; +1/+1 counter e fight
    # numa criatura do oponente; exilar artefato/encantamento do oponente), so o modo
    # tutor nao exige inventar alvo/estado do oponente (regra permanente "nunca
    # inventar estado do oponente") - e o unico modo que essa IA pode escolher de
    # forma legitima, entao a carta nunca executa remocao de verdade nesse motor.
    ("Archdruid's Charm", 3, {"Instant"}, {"tutor_modal"}),
    ("Ezuri's Predation", 8, {"Sorcery"}, {"removal","mass_removal","finisher_adjacent"}),
    ("Haywire Mite", 1, {"Creature"}, {"removal","narrow"}),
]
for name, mv, typ, tags in removal_defs:
    add(name, mv, typ, tags, g_pips=1)

# -------- Protection --------
protection_defs = [
    ("Heroic Intervention", 2, {"Instant"}, {"protection"}),
    ("Lightning Greaves", 2, {"Artifact"}, {"protection","c_only"}),
    ("Obscuring Haze", 3, {"Instant"}, {"protection","fog","free_with_commander"}),
    # Achado real: oraculo real e' "Hexproof, HASTE" -- a tag "haste" nunca
    # tinha sido atribuida (so' Craterhoof tinha), entao can_attack() tratava
    # essa criatura de 10 mana como doente de invocacao no turno em que
    # entra, atrasando incorretamente os gatilhos de combate (Ohran/Toski/
    # Beorn) em 1 turno inteiro.
    ("Gigantic Big Bear", 7, {"Creature"}, {"protection_self","hexproof","bear","haste"}),
    ("Allosaurus Shepherd", 1, {"Creature"}, {"protection_spells"}),
]
for name, mv, typ, tags in protection_defs:
    add(name, mv, typ, tags, g_pips=1)

# -------- Bear makers / tribal enablers --------
bear_defs = [
    ("Ayula, Queen Among Bears", 2, {"Creature"}, {"bear","bear_payoff","legendary"}),
    ("Ayula's Influence", 3, {"Enchantment"}, {"bear_maker"}),
    ("Beorn, Reluctant Host // Till and Tend", 5, {"Creature"}, {"bear","legendary"}),
    ("Beorn's Hospitality", 2, {"Enchantment"}, {"landfall_counters","bear_late"}),
    ("Chameleon Colossus", 4, {"Creature"}, {"changeling","bear_type"}),
    ("Chronicle of Victory", 6, {"Artifact"}, {"anthem_tribal","draw_engine_conditional"}),
    ("Dancing from Dark to Dawn", 5, {"Enchantment"}, {"bear_maker","counters_engine","landfall"}),
    ("Little Bear", 3, {"Creature"}, {"bear","counters_engine","untap"}),
    ("Maskwood Nexus", 4, {"Artifact"}, {"changeling_global","token_maker"}),
    # Achado real 2026-09-14 (usuario perguntou se Roaming Throne tambem dobra
    # gatilhos de OUTROS Ursos, nao so' da Beorn): oraculo real confirma que
    # Roaming Throne e' "Artifact CREATURE - Golem" (nao so' artefato) e "As
    # this creature enters, choose a creature type. This creature is the
    # chosen type in addition to its other types." - ela mesma se torna um
    # Urso (mesma convencao ja documentada de sempre escolher Bear). ctype
    # antigo {"Artifact"} e tags sem nenhum marcador de Bear a excluiam de
    # bears_in_play() (o proprio "controle 3+ Ursos" da Beorn) e de qualquer
    # outro lugar que conte Ursos - ela e' uma 4a fonte "de graca" sempre
    # presente quando resolve, nao so' um multiplicador de gatilho de outros.
    ("Roaming Throne", 4, {"Artifact", "Creature"}, {"anthem_tribal","double_trigger","bear_type"}),
    # Achado real 2026-09-14: "changeling" pertence aos TOKENS que ela cria
    # ("...tokens with changeling"), nao ao proprio encantamento (que nunca
    # e' criatura) - a tag estava na carta errada, o que fazia is_bear()
    # contar o proprio Springleaf Parade como Urso incorretamente (ver
    # bears_in_play() e a correcao do Firdoch Core no mesmo commit). O token
    # ja tem sua propria entrada correta em "Springleaf Parade Token" (linha
    # ~286), com "changeling"/"bear_type".
    ("Springleaf Parade", 3, {"Enchantment"}, {"token_maker"}),
    ("Titania's Command", 6, {"Sorcery"}, {"bear_maker","counters_engine","land_ramp","graveyard_hate"}),
    ("Tribute to the World Tree", 4, {"Enchantment"}, {"counters_engine","draw_engine_conditional"}),
    ("Tireless Provisioner", 3, {"Creature"}, {"landfall","treasure"}),
]
for name, mv, typ, tags in bear_defs:
    add(name, mv, typ, tags, g_pips=1)

# -------- Counters engine (nao-bear-specific) --------
counters_defs = [
    ("Managorger Hydra", 3, {"Creature"}, {"counters_engine","trample"}),
    ("Forgotten Ancient", 4, {"Creature"}, {"counters_engine"}),
    ("Germination Practicum", 5, {"Sorcery"}, {"counters_engine","recast"}),
]
for name, mv, typ, tags in counters_defs:
    add(name, mv, typ, tags, g_pips=1)

# -------- Finishers / win conditions --------
finisher_defs = [
    ("Craterhoof Behemoth", 8, {"Creature"}, {"finisher","haste","team_pump"}),
    ("Unnatural Growth", 5, {"Enchantment"}, {"finisher","team_pump_repeatable"}),
    ("Genji Glove", 5, {"Artifact"}, {"finisher","extra_combat_equip"}),
    ("Ghalta, Primal Hunger", 12, {"Creature"}, {"finisher","cost_reduction_power"}),
    ("Goreclaw, Terror of Qal Sisma", 4, {"Creature"}, {"finisher_support","cost_reducer","legendary"}),
    ("Lumra, Bellow of the Woods", 6, {"Creature"}, {"finisher_support","land_ramp","legendary"}),
    ("Defiler of Vigor", 5, {"Creature"}, {"counters_engine","cost_reducer_life"}),
    ("Eternal Witness", 3, {"Creature"}, {"recursion"}),
    ("Ambush Viper", 2, {"Creature"}, {"removal_creature_only","flash"}),
    ("Natural Order", 4, {"Sorcery"}, {"tutor_cheat","finisher_setup"}),
]
for name, mv, typ, tags in finisher_defs:
    add(name, mv, typ, tags, g_pips=1)

# -------- Tokens --------
add("Bear Token", 0, {"Creature"}, {"bear","token"})
# Springleaf Parade: token 1/1 Shapeshifter incolor com changeling (todo tipo de
# criatura, Bear incluso -> conta como is_bear). A tag "token" e o que faz esse (e
# qualquer outro token-criatura, como Bear Token) ganhar a habilidade de mana
# concedida pelo estatico da propria Springleaf Parade quando ela esta em campo
# (checagem dedicada em total_mana()/green_sources(), nao um tag "ramp" generico).
add("Springleaf Parade Token", 0, {"Creature"}, {"token","changeling","bear_type"})

# -------- Correcao de g_pips reais --------
# Os blocos acima (draw_defs, removal_defs, protection_defs, bear_defs,
# counters_defs, finisher_defs) davam g_pips=1 pra TODA carta do grupo, sem olhar
# o custo de mana real - errado tanto pra cartas incolores (Chronicle of Victory
# {6}, Genji Glove {5}, Roaming Throne {4}, etc, que nao deveriam exigir nenhuma
# fonte verde) quanto pra cartas GG/GGG/GGGG (Craterhoof {G}{G}{G}, Great Henge
# {G}{G}, Ghalta {G}{G}, Unnatural Growth {G}{G}{G}{G}, etc, que exigiam so 1
# fonte verde quando deveriam exigir 2-4). ramp_defs tinha uma formula diferente
# mas tambem errada pro Radagast (conflava "produz mana verde" com "custa mana
# verde" - Radagast nao produz mana mas custa {2}{G}{G}). Corrigido aqui com os
# pips reais de cada carta (contagem de {G} no mana_cost real, Scryfall).
REAL_G_PIPS = {
    "Ambush Viper": 1, "Archdruid's Charm": 3, "Ayula, Queen Among Bears": 1,
    "Ayula's Influence": 3, "Beast Whisperer": 2, "Beast Within": 1,
    "Beorn, Reluctant Host // Till and Tend": 1, "Beorn's Hospitality": 1, "Chameleon Colossus": 2,
    "Chronicle of Victory": 0, "Cultivate": 1, "Craterhoof Behemoth": 3,
    "Dancing from Dark to Dawn": 2, "Emerald Medallion": 0, "Eternal Witness": 2,
    "Ezuri's Predation": 3, "Firdoch Core": 0, "Forgotten Ancient": 1,
    "Lumra, Bellow of the Woods": 2, "Garruk's Uprising": 1, "Genji Glove": 0,
    "Germination Practicum": 2, "The Great Henge": 2, "Ghalta, Primal Hunger": 2,
    "Gigantic Big Bear": 2, "Goreclaw, Terror of Qal Sisma": 1, "Haywire Mite": 0,
    "Heroic Intervention": 1, "Allosaurus Shepherd": 1, "Last March of the Ents": 2,
    "Lightning Greaves": 0, "Little Bear": 1, "Llanowar Elves": 1, "Lotus Cobra": 1,
    "Managorger Hydra": 1, "Maskwood Nexus": 0, "Necklace of Girion": 1,
    "Natural Order": 2, "Obscuring Haze": 1, "Ohran Frostfang": 2,
    "Patchwork Banner": 0, "Radagast of Rhosgobel": 2, "Defiler of Vigor": 2, "Herd Heirloom": 1,
    "Return of the Wildspeaker": 1, "Roaming Throne": 0, "Sakura-Tribe Elder": 1,
    "Selvala, Heart of the Wilds": 2, "Shamanic Revelation": 2, "Sol Ring": 0,
    "Solemn Simulacrum": 0, "Song of the Dryads": 1, "Thought Vessel": 0,
    "Springleaf Parade": 2, "Three Visits": 1, "Tireless Provisioner": 1,
    "Tireless Tracker": 1, "Titania's Command": 2, "Toski, Bearer of Secrets": 1,
    "Tribute to the World Tree": 3, "Unnatural Growth": 4,
}
for _name, _pips in REAL_G_PIPS.items():
    CARD_DB[_name].g_pips = _pips

# =========================================================
# PARSING
# =========================================================

def parse_decklist(text: str) -> List[str]:
    deck = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        qty, name = line.split(" ", 1)
        deck.extend([name.strip()] * int(qty))
    return deck

# =========================================================
# GAME STATE
# =========================================================

@dataclass
class GameState:
    rng: random.Random
    library: List[str]
    hand: List[str] = field(default_factory=list)
    battlefield: List[str] = field(default_factory=list)
    graveyard: List[str] = field(default_factory=list)

    turn: int = 0
    land_played: bool = False
    payoff_first_casts: int = 0   # correcao de 2026-10-07 (LANDFALL_PAYOFF_FIRST): vezes em que um payoff de landfall foi conjurado ANTES do terreno do turno
    # Herd Heirloom (2026-10-23). As 2 habilidades dividem o MESMO {T}: `heirloom_tapped_this_turn` marca que o {T} ja' foi usado (mana OU habilidade de compra) e
    # `heirloom_mana_armed` que o mana (1, qualquer cor, so' para magia de criatura) esta' disponivel agora. Os dois voltam a False no comeco de cada turno (play_turn).
    heirloom_tapped_this_turn: bool = False
    heirloom_mana_armed: bool = False
    heirloom_cast_turn: Optional[int] = None
    heirloom_mana_uses: int = 0            # vezes em que o mana do Heirloom pagou parte de uma magia de criatura
    heirloom_draw_activations: int = 0     # vezes em que a habilidade 2 (trample + compra por dano de combate) foi ativada
    heirloom_draws: int = 0                # cartas compradas pelo gatilho concedido pelo Heirloom (inclui a dobra do Roaming Throne)
    heirloom_mana_turns_reserved_for_draw: int = 0   # turnos em que o {T} foi guardado para a habilidade 2 em vez do mana
    beorn_host_exiled: bool = False  # Till and Tend conjurada, criatura esperando no exilio
    max_hand_size: int = 7
    mana_spent_this_turn: int = 0

    commander_in_play: bool = False
    commander_cast_turn: Optional[int] = None
    commander_cast_count: int = 0  # CR 903.8 (taxa de comandante), ver effective_cost

    spells_cast: int = 0
    extra_draws: int = 0
    lands_played_total: int = 0

    # Achado real 2026-09-02 (usuario apontou): `bear_count` era um
    # acumulador incrementado manualmente (nunca decrementado quando uma
    # criatura Bear morre/sai de campo - Sakura-Tribe Elder, Wildwood
    # Rebirth sac_target, Managorger Hydra removido - todos podem levar
    # embora um Bear sem o contador refletir isso) E, mais grave, o
    # gatilho de combate da propria Beorn ("It becomes a Bear in addition
    # to its other types") nunca marcava a criatura convertida de forma
    # PERSISTENTE - is_bear() so checava tags estaticas do CARD_DB, entao
    # a criatura convertida nunca contava pros anthems reais (Beorn/
    # Chronicle of Victory/Patchwork Banner, ver effective_power()) nem
    # pro escopo maior do Roaming Throne, E o mesmo alvo de maior MV era
    # re-selecionado turno apos turno (nunca reconhecido como ja Bear).
    # Corrigido: `converted_to_bear` rastreia de verdade quais criaturas
    # foram convertidas (persistente, checado em is_bear()), e bear_count
    # deixa de ser um campo mantido a mao - vira `bears_in_play()`,
    # calculado ao vivo a partir do battlefield real (elimina as duas
    # classes de staleness de uma vez).
    converted_to_bear: set = field(default_factory=set)
    beorn_bear_draws: int = 0          # vezes que o gatilho "3+ Bears -> draw 2" disparou
    beorn_combat_triggers: int = 0     # vezes que Beorn converteu uma criatura em Bear
    counters_on_board: int = 0         # soma aproximada de +1/+1 counters distribuidos

    finishers_resolved: List[str] = field(default_factory=list)
    finisher_turn: Optional[int] = None

    ramp_pieces_in_play: int = 0
    removal_cast: int = 0

    cards_discarded_to_hand_size: int = 0

    # Managorger Hydra: "Whenever a player casts a spell, put a +1/+1 counter on this creature."
    # Premissa explicita (pedida pelo usuario, nao e dado real): 2 spells de oponentes por turno em media,
    # e sobrevive em media 4 dos seus turnos antes de virar alvo de remocao pontual (e um corpo gigante e obvio).
    managorger_in_play: bool = False
    managorger_counters: int = 0
    managorger_last_turn_alive: Optional[int] = None
    managorger_death_turn: Optional[int] = None
    managorger_was_cast: bool = False

    # Roaming Throne: "If a triggered ability of another creature you control of
    # the chosen type triggers, it triggers an additional time." Premissa: tipo
    # escolhido sempre "Bear" (unica escolha sensata nesse deck). A propria Beorn
    # e do tipo Bear (Legendary Creature - Bear Shapeshifter Warrior), entao o
    # proprio gatilho de combate dela (converte criatura em Urso + checa 3+ Ursos)
    # dispara uma segunda vez completa quando o Roaming Throne esta em campo.
    # Regra permanente pra qualquer simulador com essa carta: ver
    # references/goldfish-sim-card-rules.md
    roaming_throne_doublings: int = 0

    # Germination Practicum: "Put two +1/+1 counters on each creature you control."
    # Paradigm: recast de graca do exilio no inicio de cada primeiro main phase seu, a partir do turno seguinte.
    germination_practicum_active: bool = False
    germination_practicum_cast_turn: Optional[int] = None

    # Genji Glove: {5} pra conjurar, Equip {3} separado. So da o combate extra
    # quando efetivamente equipada numa criatura que ataca - nao no momento do cast.
    genji_glove_in_play: bool = False
    genji_glove_equipped: bool = False
    genji_glove_equipped_turn: Optional[int] = None

    # Terrenos que entraram tapped ESTE turno (Regra 12: nenhum mecanismo de
    # "enters tapped" era modelado neste arquivo - achado real 2026-08-30,
    # auditoria completa de oraculo). So Bala Ged Sanctuary (lado terreno do
    # MDFC) tem essa condicao real na manabase deste deck.
    tapped_lands_this_turn: Set[str] = field(default_factory=set)
    own_interaction_used: int = 0             # nossa carta de remocao usada, premissa fixa 1/3 turnos

    # Contador (nao set por nome) de terrenos buscados/retornados que
    # entraram tapped este turno -- achado real: Cultivate, Titania's
    # Command, Archdruid's Charm (modo terreno), Solemn Simulacrum,
    # Sakura-Tribe Elder e o retorno de terrenos da Lumra todos tem oraculo
    # real "put/return onto the battlefield tapped", mas nenhum marcava
    # isso. A maioria busca "Forest" (31 copias no decklist) -- um set por
    # nome (como `tapped_lands_this_turn`, usado so' pro singleton Bala Ged
    # Sanctuary) marcaria TODAS as copias como tapped de uma vez; a Lumra
    # tambem pode devolver terrenos nao-basicos do cemiterio, entao um
    # contador generico (sem distinguir por nome) cobre os 2 casos sem
    # risco de colisao, subtraido em `total_mana()`. Separado de
    # `tapped_green_this_turn` porque a Lumra pode devolver terrenos
    # NAO-verdes do cemiterio (War Room, Boseiju, etc.) -- subtrair o mesmo
    # contador de `green_sources()` contaria uma fonte verde a menos do
    # que devia sempre que um desses terrenos incolores fosse um dos
    # "tapped" (a Forest, Sakura-Tribe Elder, Solemn Simulacrum, Titania's
    # Command e Archdruid's Charm so' buscam Forest, entao sempre incrementam
    # os 2 juntos).
    tapped_basics_this_turn: int = 0
    tapped_green_this_turn: int = 0

    # Chameleon Colossus, "{2}{G}{G}: This creature gets +X/+X until end of turn,
    # where X is its power" - achado real 2026-08-30 (auditoria completa de oraculo):
    # so as estaticas (changeling, protection from black) estavam modeladas, a
    # ativacao repetivel nunca foi implementada.
    chameleon_colossus_activations: int = 0
    chameleon_colossus_first_turn: Optional[int] = None

    # Beorn's Hospitality, "{5}{G}{G}: This enchantment becomes a Bear creature...
    # power/toughness equal to lands you control. (This effect doesn't end.)" -
    # achado real 2026-08-30: so a metade landfall estava modelada, o animate
    # (efeito permanente, uma unica ativacao) nunca foi implementado.
    beorns_hospitality_animated: bool = False
    beorns_hospitality_animated_turn: Optional[int] = None

    # Doenca de invocacao: criaturas mana-dork (Birds of Paradise, Llanowar Elves,
    # Lotus Cobra, Selvala) nao podem usar habilidade de {T} no turno em que entram.
    # Mapeia nome -> turno de entrada; se turno == state.turn, ainda esta doente.
    dork_entered_turn: Dict[str, int] = field(default_factory=dict)

    # Mana "avulsa" gerada por landfall no proprio turno (Lotus Cobra, Tireless
    # Provisioner cracker), somada em remaining_mana() e resetada a cada turno.
    bonus_mana_this_turn: int = 0


    # Clues da Tireless Tracker (investigate via landfall), gastos com mana sobrando.
    clues: int = 0

    # Radagast of Rhosgobel: "The first creature spell you cast each turn costs {2}
    # less." Resetado True a cada turno, consumido no primeiro creature spell pago.
    radagast_discount_available: bool = True

    # Turno em que cada criatura (real ou token) entrou em campo - usado pra doenca
    # de invocacao de ATAQUE (can_attack), independente do dork_entered_turn (que so
    # rastreia criaturas com habilidade de mana). Populado em on_creature_enters pra
    # TODA criatura, cobrindo todos os pontos de ETB do arquivo.
    creature_entered_turn: Dict[str, int] = field(default_factory=dict)

    # Ohran Frostfang / Toski, Bearer of Secrets: "Whenever a creature you control
    # deals combat damage to a player, draw a card." Modelado com a mesma convencao
    # ja usada em outros decks da sessao: assume-se que toda criatura apta a atacar
    # (nao doente, sem bloqueio de oponente modelado) ataca desimpedida a cada turno.
    combat_damage_draws: int = 0

    # War Room: "{3}, {T}, pague vida = cores na identidade de cor do comandante:
    # compre uma carta." Identidade de cor da Beorn = mono-verde = 1 cor = 1 vida.
    war_room_used_this_turn: bool = False
    war_room_draws: int = 0

    # Nykthos, Shrine to Nyx: "{2}, {T}: Escolha uma cor, adicione mana igual a sua
    # devocao aquela cor." So compensa (perde a mana normal de 1 + paga {2}) quando
    # devocao >= 4.
    nykthos_used_this_turn: bool = False
    nykthos_activations: int = 0

    # Bala Ged Recovery // Bala Ged Sanctuary: MDFC verdadeiro (layout real
    # "modal_dfc", achado real 2026-08-28, regra nova de conferir layout de
    # cartas multi-face). Rastreia se o lado Sorcery (recursao) foi
    # conjurado - nesse caso nunca mais e' jogavel como land no resto do jogo.
    bala_ged_recovery_cast: bool = False
    bala_ged_recovery_returned: Optional[str] = None

    # Natural Order / Lumra / Titania's Command / Archdruid's Charm / Eternal Witness /
    # Springleaf Parade - contadores de uso pra reportar no batch summary.
    natural_order_cast: bool = False
    natural_order_fetched: Optional[str] = None
    lumra_lands_returned_total: int = 0
    titanias_command_cast: bool = False
    archdruids_charm_mode: Optional[str] = None
    eternal_witness_returned: bool = False
    springleaf_parade_cast: bool = False

    # Achados reais 2026-09-01 (leitura linha-a-linha completa do oraculo,
    # pedida explicitamente pelo usuario apos o mesmo trabalho no Toph):
    # Lightning Greaves nunca era equipada em lugar nenhum (Equip {0}, sem
    # custo algum, dava haste de graca e nunca era usada); rastreia o nome
    # da criatura atualmente equipada (unica copia, decklist singleton).
    lightning_greaves_equipped_to: Optional[str] = None
    lightning_greaves_equip_count: int = 0

    # Allosaurus Shepherd: "{4}{G}{G}: Until end of turn, each Elf creature
    # you control has base power/toughness 5/5 and becomes a Dinosaur." Gap
    # 100% ausente ate esta correcao (so as estaticas "cant be countered"
    # estavam modeladas). Mesmo tratamento ja usado pro Chameleon Colossus:
    # rastreado como metrica de ativacao (mana sink real), sem propagar pra
    # BASE_POWER (buff temporario ate o fim do turno, este sim nao rastreia
    # P/T por criatura fora do agregado counters_on_board).
    allosaurus_shepherd_activations: int = 0

    # Return of the Wildspeaker: "Draw cards equal to the greatest power
    # among NON-HUMAN creatures you control" - achado real 2026-09-01, o
    # codigo anterior conflava com a formula (bem diferente) da Shamanic
    # Revelation ("draw a card for each creature", sem filtro de tipo).
    return_of_wildspeaker_cast: bool = False

    # Obscuring Haze: "If you control a commander, you may cast this spell
    # WITHOUT PAYING ITS MANA COST." Achado real 2026-09-01 - o sim cobrava
    # o custo impresso ({2}{G}) sempre, ignorando o alt-cost gratis (quase
    # sempre disponivel, ja que o comandante fica em campo a maior parte do jogo).
    obscuring_haze_cast_free: bool = False

    # Achado real durante o porte do modo de resiliencia (2026-09-21):
    # este arquivo nunca rastreou a propria vida (mesmo achado do Azula,
    # mesma sessao) -- simplificacao pre-existente, fora de escopo mudar
    # isso agora. Campo adicionado so' pra suportar a categoria "ataque
    # de oponente" do modo de resiliencia, mesma convencao (`life: int =
    # 40`) ja' usada nos outros 12 decks -- nada mais no arquivo le/
    # escreve este campo, entao adiciona-lo nao muda NENHUM comportamento
    # pre-existente.
    life: int = 40

    # Modo de resiliencia (interacao de oponente) — 2026-09-21, porte do
    # Megatron/Ur-Dragon/Hei Bai/Edgar Markov/Ulalek/Toph/Prismatic
    # Bridge/Maralen/Rat King Verminister/Vihaan/Nekusar/Azula.
    # `interaction_rng` None = modo padrao, totalmente inerte (bit-
    # identico ao motor sem estas categorias). NAO e' uma reintroducao
    # do `apply_opponent_interaction()` revertido em 2026-08-30 (ver
    # checklist-oraculo.md) -- aquele rodava incondicionalmente DENTRO
    # do modo padrao por mal-entendido de pedido ("nos' usamos nossa
    # remocao" foi lido como "oponente usa remocao contra nos'"); este
    # e' um modo OPCIONAL e completamente separado (`simulate_one_with_
    # interaction`), nunca chamado por `simulate_one`/`run_batch`
    # padrao, mesmo framework ja' pedido e validado explicitamente pelo
    # usuario nos outros 12 decks desta sessao.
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

    def draw(self, n=1, source="draw"):
        got = 0
        for _ in range(n):
            if self.library:
                self.hand.append(self.library.pop(0))
                got += 1
        if source != "normal":
            self.extra_draws += got

    def has(self, name: str) -> bool:
        return name in self.battlefield

    def roaming_throne_active(self) -> bool:
        return self.has("Roaming Throne")

    def cleanup_hand_size(self):
        if self.has("Reliquary Tower") or self.has("Thought Vessel"):
            return
        while len(self.hand) > self.max_hand_size:
            # descarta a carta de menor prioridade (maior CMC, heuristica simples)
            self.hand.sort(key=lambda c: -C(c).mv)
            self.hand.pop(0)
            self.cards_discarded_to_hand_size += 1

# =========================================================
# MANA MODEL (mono-verde: contagem total + contagem de fontes verdes)
# =========================================================

def is_summoning_sick_dork(state: GameState, card: str) -> bool:
    return "Creature" in C(card).types and state.dork_entered_turn.get(card) == state.turn

def total_mana(state: GameState) -> int:
    total = 0
    for card in state.battlefield:
        if is_land(card):
            if card in state.tapped_lands_this_turn:
                continue
            total += 1
        elif card == "Sol Ring":
            total += 2
        elif card == "The Great Henge":
            # "{T}: Add {G}{G}." Artefato, sem doenca de invocacao (CR 302.6 so vale
            # pra criaturas). Gap 100% ausente ate essa correcao - so a metade
            # "draw+counter no ETB" estava implementada.
            total += 2
        elif card == "Selvala, Heart of the Wilds":
            # Achado real 2026-09-01: oraculo real e' "{G}, {T}: Add X mana in any
            # combination of colors, where X is the greatest power among creatures
            # you control" - NAO um dork generico de 1 mana. Antes caia no ramo
            # generico de "ramp" abaixo (+1 fixo), subestimando MUITO o valor real
            # (X escala com counters_on_board/anthems/finishers, facilmente 4-12+
            # nesse deck). Ganho liquido = X - 1 (paga 1 verde pra receber X).
            if is_summoning_sick_dork(state, card):
                continue
            total += max(0, greatest_power_in_play(state) - 1)
        elif has_tag(card, "ramp") and not is_land(card):
            if is_summoning_sick_dork(state, card):
                continue
            total += 1
        elif state.has("Springleaf Parade") and has_tag(card, "token") and is_creature(card):
            # Springleaf Parade: "Creature tokens you control have '{T}: Add one mana
            # of any color.'" Vale pra QUALQUER token-criatura (Bear Token incluso,
            # nao so o proprio token da Springleaf). Aproximacao documentada: doenca de
            # invocacao rastreada por NOME (dork_entered_turn), entao se um token dessa
            # mesma carta entrou nesse turno, todas as copias em campo sao tratadas como
            # doentes ate o proximo turno (subestima levemente, nunca superestima).
            if is_summoning_sick_dork(state, card):
                continue
            total += 1
    total -= state.tapped_basics_this_turn
    return total

def green_sources(state: GameState) -> int:
    yavimaya = state.has("Yavimaya, Cradle of Growth")
    g = 0
    for card in state.battlefield:
        if is_land(card):
            if card in state.tapped_lands_this_turn:
                continue
            if has_tag(card, "green_source") or yavimaya:
                g += 1
        elif card == "The Great Henge":
            g += 2
        elif has_tag(card, "green_source") or has_tag(card, "green_source_any"):
            if is_summoning_sick_dork(state, card):
                continue
            g += 1
        elif state.has("Springleaf Parade") and has_tag(card, "token") and is_creature(card):
            if is_summoning_sick_dork(state, card):
                continue
            g += 1
    g -= state.tapped_green_this_turn
    return g

def remaining_mana(state: GameState) -> int:
    return total_mana(state) + state.bonus_mana_this_turn - state.mana_spent_this_turn

# ---------------------------------------------------------------------------
# Herd Heirloom (2026-10-23): mana restrito (so' magia de criatura) + compra por dano de combate. As 2 habilidades dividem o mesmo {T}.
# ---------------------------------------------------------------------------

def creature_mana_bonus(state: GameState) -> int:
    """1 se o mana do Herd Heirloom ("one mana of any color. Spend this mana only to cast a creature spell") esta' disponivel agora, senao 0. Nunca entra em
    remaining_mana(): so' `can_cast`/`spend_for_spell` o usam, e so' para magia de CRIATURA (habilidades ativadas e magias nao-criatura nao podem gasta-lo)."""
    return 1 if state.heirloom_mana_armed else 0


def spend_for_spell(state: GameState, card: str, cost: int):
    """Paga `cost` de uma magia. Se o mana restrito do Heirloom esta' disponivel e a magia e' de criatura, ele paga 1 primeiro (e' o melhor uso do mana restrito: poupa o mana livre
    para o que vier depois) e o {T} do Heirloom fica gasto neste turno. Sem Heirloom em jogo e' exatamente `mana_spent_this_turn += cost`."""
    if state.heirloom_mana_armed and cost >= 1 and is_creature(card):
        state.heirloom_mana_armed = False
        state.heirloom_tapped_this_turn = True
        state.heirloom_mana_uses += 1
        cost -= 1
    state.mana_spent_this_turn += cost


def heirloom_target_power(state: GameState, card: str) -> int:
    """Poder para a regra "power 4 or greater" da habilidade 2: poder efetivo (impresso + anthems de Bear) mais os contadores agregados SE a criatura e' uma das de maior poder em campo
    (mesma convencao de `greatest_power_in_play`: o simulador nao atribui contador por criatura; assume que foram para a maior)."""
    p = effective_power(state, card)
    top = max(effective_power(state, c) for c in state.battlefield if is_creature(c))
    return p + (state.counters_on_board if p == top else 0)


def heirloom_draw_target(state: GameState) -> Optional[str]:
    """Alvo da habilidade 2: criatura minha, apta a atacar (sem doenca de invocacao, ou com haste/Greaves) e com poder >= 4. Entre as elegiveis, prefere a que o Roaming Throne dobra
    (Urso que nao e' o proprio Throne: o gatilho concedido e' "a triggered ability of another creature you control of the chosen type"), depois o maior poder, depois o nome."""
    cands = [c for c in state.battlefield if is_creature(c) and can_attack(state, c) and heirloom_target_power(state, c) >= 4]
    if not cands:
        return None
    return max(cands, key=lambda c: (bear_trigger_times(state, c), heirloom_target_power(state, c), c))


def arm_heirloom(state: GameState):
    """Decide para que o {T} do Heirloom serve neste turno (chamada no inicio do turno e quando o Heirloom entra em jogo). Habilidade 2 (compra) vale mais que 1 mana restrito: se ja' ha uma criatura
    elegivel para atacar, guarda o {T} para ela, EXCETO se a Beorn (comandante, motor do deck) ainda nao esta' em jogo, o turno ja' e' >= 3 e ela so' cabe com o mana do Heirloom.
    Sem alvo elegivel, o mana fica disponivel para a primeira magia de criatura do turno (`spend_for_spell`)."""
    if not HERD_HEIRLOOM_MANA or not state.has("Herd Heirloom") or state.heirloom_tapped_this_turn:
        return
    reserve = HERD_HEIRLOOM_DRAW and heirloom_draw_target(state) is not None
    if reserve and not state.commander_in_play and state.turn >= 3:
        state.heirloom_mana_armed = True
        cabe_com = commander_can_be_cast(state)
        state.heirloom_mana_armed = False
        cabe_sem = commander_can_be_cast(state)
        if cabe_com and not cabe_sem:
            reserve = False
    if reserve:
        state.heirloom_mana_turns_reserved_for_draw += 1
        return
    state.heirloom_mana_armed = True


def try_heirloom_draw(state: GameState, log: List[Dict]):
    """Habilidade 2 do Herd Heirloom, ativada no inicio do combate (depois do gatilho da Beorn, que pode transformar uma criatura em Urso +2/+2 e leva-la a poder >= 4): a criatura alvo ganha
    trample (sem bloqueio modelado, nao muda nada neste goldfish) e "whenever this creature deals combat damage to a player, draw a card". Toda criatura apta a atacar conecta (convencao do
    arquivo, igual a Ohran/Toski), entao compra 1; sob Roaming Throne o gatilho concedido (de OUTRA criatura Urso minha) dispara uma vez a mais (`bear_trigger_times`)."""
    if not HERD_HEIRLOOM_DRAW or not state.has("Herd Heirloom") or state.heirloom_tapped_this_turn:
        return
    target = heirloom_draw_target(state)
    if target is None:
        return
    state.heirloom_tapped_this_turn = True
    state.heirloom_mana_armed = False
    times = bear_trigger_times(state, target)
    if times == 2:
        state.roaming_throne_doublings += 1
    state.heirloom_draw_activations += 1
    state.heirloom_draws += times
    state.draw(times, source="Herd Heirloom combat damage")
    log.append({"trigger": "herd_heirloom_draw", "target": target, "draws": times, "turn": state.turn})

# Poder base real (P/T impresso, sem contar +1/+1 counters - o sim so rastreia
# counters_on_board como um total agregado, nao por criatura). Usado pra Garruk's
# Uprising, Tribute to the World Tree e Selvala (comparacoes de "poder >= X").
BASE_POWER: Dict[str, int] = {
    "Beorn the Fierce": 6, "Ambush Viper": 2, "Ayula, Queen Among Bears": 2,
    "Beast Whisperer": 2, "Beorn, Reluctant Host // Till and Tend": 5, "Birds of Paradise": 0,
    "Chameleon Colossus": 4, "Craterhoof Behemoth": 5, "Eternal Witness": 2,
    "Firdoch Core": 4, "Forgotten Ancient": 0, "Lumra, Bellow of the Woods": 0,
    "Genji Glove": 0, "Ghalta, Primal Hunger": 12, "Gigantic Big Bear": 10,
    "Goreclaw, Terror of Qal Sisma": 4, "Haywire Mite": 1, "Allosaurus Shepherd": 1,
    "Little Bear": 3, "Llanowar Elves": 1, "Lotus Cobra": 2, "Managorger Hydra": 1,
    "Ohran Frostfang": 2, "Radagast of Rhosgobel": 2, "Defiler of Vigor": 6,
    "Roaming Throne": 4, "Sakura-Tribe Elder": 1, "Selvala, Heart of the Wilds": 2,
    "Solemn Simulacrum": 2, "Tireless Provisioner": 3, "Tireless Tracker": 3,
    "Toski, Bearer of Secrets": 1, "Bear Token": 2, "Springleaf Parade Token": 1,
}

# Toughness base real (P/T impresso, mesma ressalva de nao contar counters).
# Usado por Last March of the Ents ("greatest toughness among creatures you control").
BASE_TOUGHNESS: Dict[str, int] = {
    "Beorn the Fierce": 6, "Ambush Viper": 1, "Ayula, Queen Among Bears": 2,
    "Beast Whisperer": 3, "Beorn, Reluctant Host // Till and Tend": 5, "Birds of Paradise": 1,
    "Chameleon Colossus": 4, "Craterhoof Behemoth": 5, "Eternal Witness": 1,
    "Firdoch Core": 4, "Forgotten Ancient": 3, "Lumra, Bellow of the Woods": 0,
    "Ghalta, Primal Hunger": 12, "Gigantic Big Bear": 7,
    "Goreclaw, Terror of Qal Sisma": 3, "Haywire Mite": 1, "Allosaurus Shepherd": 1,
    "Little Bear": 2, "Llanowar Elves": 1, "Lotus Cobra": 1, "Managorger Hydra": 1,
    "Ohran Frostfang": 6, "Radagast of Rhosgobel": 5, "Defiler of Vigor": 6,
    "Roaming Throne": 4, "Sakura-Tribe Elder": 1, "Selvala, Heart of the Wilds": 3,
    "Solemn Simulacrum": 2, "Tireless Provisioner": 2, "Tireless Tracker": 2,
    "Toski, Bearer of Secrets": 1, "Bear Token": 2, "Springleaf Parade Token": 1,
}

def is_bear(state: GameState, card: str) -> bool:
    if has_tag(card, "bear") or has_tag(card, "bear_type") or has_tag(card, "changeling"):
        return True
    # Maskwood Nexus: "Creatures you control are every creature type" - Bear incluido.
    if state.has("Maskwood Nexus") and is_creature(card):
        return True
    # Beorn the Fierce: "It becomes a Bear in addition to its other types" -
    # mudanca de tipo PERMANENTE (nao "until end of turn"), rastreada em
    # converted_to_bear (ver combat_step). Achado real 2026-09-02.
    if card in state.converted_to_bear:
        return True
    return False


def bears_in_play(state: GameState) -> int:
    """Contagem real de Bears em campo, calculada ao vivo (nao um
    acumulador mantido a mao) - conta todo PERMANENTE no battlefield que
    is_bear() reconhece, incluindo convertidas pela Beorn. Achado real
    2026-09-02: o campo antigo `bear_count` nunca era decrementado quando
    um Bear saia de campo (Sakura-Tribe Elder, Wildwood Rebirth sac,
    Managorger Hydra removido), ficando stale.

    Achado real 2026-09-14 (usuario apontou na propria mesa): o oraculo da
    Beorn diz "if you control three or more Bears" - SEM exigir que sejam
    criaturas. Firdoch Core tem Changeling ("This card is every creature
    type") e a ruling oficial confirma que isso vale mesmo fora de
    criatura ("Kindred is a card type that allows noncreature cards to
    have creature types... an Elf (although not a creature) while on the
    battlefield" - ruling real do Firdoch Core via Scryfall). Ou seja,
    Firdoch Core E' um Urso o tempo todo, mesmo so' como rock de mana
    (raramente pago o {4} pra animar) - a checagem antiga exigia
    is_creature(c) ANTES de is_bear(), excluindo Firdoch Core do
    "controle 3+ Ursos" sempre que nao animado. is_bear() ja trata
    corretamente os outros casos (Maskwood Nexus so' afeta criatura,
    converted_to_bear so' se aplica a algo que ja era criatura ao ser
    convertido) - remover o filtro extra aqui e' seguro."""
    n = sum(1 for c in state.battlefield if is_bear(state, c))
    if state.beorns_hospitality_animated and "Beorn's Hospitality" in state.battlefield:
        # "{5}{G}{G}: This enchantment becomes a Bear creature..." - nao e'
        # ctype "Creature" no CARD_DB (permanece Enchantment estaticamente),
        # entao precisa de checagem explicita aqui (ver try_beorns_hospitality_animate).
        n += 1
    return n

def bear_trigger_times(state: GameState, source_card: str) -> int:
    """Roaming Throne: "If a triggered ability of another creature you
    control of the chosen type [Bear] triggers, it triggers an additional
    time." Achado real 2026-09-14 (usuario perguntou se ela dobra os
    gatilhos de OUTROS Ursos, nao so' o combate da Beorn) - antes dessa
    correcao, a dobra so' era aplicada manualmente pro combate da Beorn e
    pro ETB da Ayula (os 2 unicos casos ja escritos a mao). Qualquer OUTRA
    criatura que vira Bear ao longo do jogo (`converted_to_bear`, pelo
    proprio combate da Beorn) e tem sua propria habilidade disparada
    (Little Bear ETB, Forgotten Ancient/Tireless Tracker/Beast Whisperer/
    Selvala/Ohran/Toski se forem convertidas) tambem deveria dobrar - e
    nao dobrava, por nao existir um ponto central pra essa checagem. Esta
    funcao centraliza: a FONTE da habilidade (nao o alvo/gatilho-condicao)
    precisa ser uma criatura E ser um Urso; fontes nao-criatura (The Great
    Henge, Chronicle of Victory, Garruk's Uprising, Tribute to the World
    Tree, Patchwork Banner - todos Artifact/Enchantment) nunca dobram,
    mesmo escolhendo Bear como tipo, porque o oraculo exige "another
    CREATURE"."""
    if not state.roaming_throne_active():
        return 1
    if not is_creature(source_card):
        return 1
    # "another creature you control": o proprio Roaming Throne (Artifact Creature, escolhe Bear) nunca dobra o gatilho dele mesmo. Nenhum chamador antigo passava a Throne
    # como fonte (so' Ayula/Beorn/Selvala/...), entao isto nao muda nenhum resultado anterior; passou a importar com o gatilho concedido pelo Herd Heirloom (2026-10-23).
    if source_card == "Roaming Throne":
        return 1
    if not is_bear(state, source_card):
        return 1
    return 2

# Achado real 2026-09-01 (leitura linha-a-linha do oraculo completo): Beorn
# the Fierce ("Other Bears you control get +2/+2"), The Chronicle of Victory
# ("Creatures you control of the chosen type get +2/+2...") e Patchwork
# Banner ("Creatures you control of the chosen type get +1/+1") sao 3
# anthems reais que afetam poder de verdade - mas so o anthem da Beorn era
# somado (localmente, so dentro de on_creature_enters, nunca propagado pra
# total_power_in_play/greatest_power_in_play/effective_cost). Chronicle of
# Victory e Patchwork Banner nao tinham NENHUM efeito de poder modelado.
# Convencao ja usada nesse arquivo pra "tipo escolhido" (Chronicle, Roaming
# Throne): sempre Bear, unica escolha sensata num deck tribal Bear.
def lands_in_play(state: GameState) -> int:
    return sum(1 for c in state.battlefield if is_land(c))

def effective_power(state: GameState, card: str) -> int:
    # Achado real: Lumra, Bellow of the Woods tem uma CDA real ("Lumra's
    # power and toughness are each equal to the number of lands you
    # control"), nao um P/T impresso fixo -- BASE_POWER tinha ela hardcoded
    # em 0, zerando ela em TODO calculo que usa effective_power (Garruk's
    # Uprising/Tribute to the World Tree power>=X, Goreclaw cost reduction,
    # Great Henge/Selvala greatest-power, total_power_in_play), apesar dela
    # normalmente ser um dos maiores corpos do deck (poder = terrenos em
    # campo, frequentemente 8-15+).
    if card == "Lumra, Bellow of the Woods":
        p = lands_in_play(state)
    else:
        p = BASE_POWER.get(card, 0)
    if not is_creature(card) or not is_bear(state, card):
        return p
    if card != COMMANDER and state.commander_in_play:
        p += 2  # Beorn the Fierce: Other Bears you control get +2/+2
    if card != "Chronicle of Victory" and state.has("Chronicle of Victory"):
        p += 2  # Chronicle of Victory (tipo escolhido Bear): +2/+2
    if card != "Patchwork Banner" and state.has("Patchwork Banner"):
        p += 1  # Patchwork Banner (tipo escolhido Bear): +1/+1
    return p

# Achado real: os 3 anthems reais (Beorn +2/+2, Chronicle of Victory +2/+2,
# Patchwork Banner +1/+1) ja eram propagados pro PODER via effective_power()
# (ver comentario acima), mas a TOUGHNESS ficava de fora - usada so' por Last
# March of the Ents ("greatest toughness among creatures you control"), que
# lia BASE_TOUGHNESS bruto sem nenhum anthem nem os +1/+1 counters agregados
# (mesma premissa ja documentada em greatest_power_in_play: assume que os
# contadores foram pra maior criatura).
def effective_toughness(state: GameState, card: str) -> int:
    if card == "Lumra, Bellow of the Woods":
        t = lands_in_play(state)
    else:
        t = BASE_TOUGHNESS.get(card, 0)
    if not is_creature(card) or not is_bear(state, card):
        return t
    if card != COMMANDER and state.commander_in_play:
        t += 2
    if card != "Chronicle of Victory" and state.has("Chronicle of Victory"):
        t += 2
    if card != "Patchwork Banner" and state.has("Patchwork Banner"):
        t += 1
    return t

# Return of the Wildspeaker: "Draw cards equal to the greatest power among
# NON-HUMAN creatures you control." Tipos reais (Scryfall, nao memoria) das
# 3 criaturas Humanas do decklist - achado real 2026-09-01, o codigo
# anterior nao distinguia tipo nenhum (formula errada, ver cast_spell).
HUMAN_CREATURES = {
    "Beorn, Reluctant Host // Till and Tend", "Eternal Witness", "Tireless Tracker",
}

def is_human(state: GameState, card: str) -> bool:
    # Maskwood Nexus: "Creatures you control are every creature type" - Human incluido,
    # entao NENHUMA criatura sua conta como "non-Human" pra Return of the Wildspeaker
    # enquanto ele estiver em campo (interacao real, nao um bug).
    if state.has("Maskwood Nexus"):
        return True
    return card in HUMAN_CREATURES

def is_forest_for_landfall(state: GameState, card: str) -> bool:
    # Yavimaya, Cradle of Growth: "Each land is a Forest in addition to its other
    # land types" - qualquer terreno entrando conta como Floresta enquanto ela estiver em campo.
    return card == "Forest" or state.has("Yavimaya, Cradle of Growth")

def green_devotion(state: GameState) -> int:
    # Nykthos, Shrine to Nyx: devocao ao verde = soma de pips {G} no custo de mana
    # de TODOS os permanentes que voce controla (terrenos tem g_pips=0 por definicao,
    # entao ja ficam de fora naturalmente, sem precisar filtrar is_land).
    return sum(C(c).g_pips for c in state.battlefield)

def can_attack(state: GameState, card: str) -> bool:
    # Doenca de invocacao pra ataque (CR 302.6): criatura so pode atacar se nao
    # entrou em campo NESSE turno, a menos que tenha haste. Usa creature_entered_turn
    # (populado em on_creature_enters pra TODA criatura, token ou nao).
    if not is_creature(card):
        return False
    if has_tag(card, "haste"):
        return True
    # Lightning Greaves: "Equipped creature has haste and shroud." Achado real
    # 2026-09-01 - Equip {0} nunca era ativado em lugar nenhum (ver
    # try_lightning_greaves_equip), entao o haste que ela concede nunca se
    # aplicava a NENHUMA criatura, apesar do custo zero.
    if card == state.lightning_greaves_equipped_to:
        return True
    return state.creature_entered_turn.get(card) != state.turn

# =========================================================
# REDUCAO DE CUSTO (Ghalta, Great Henge, Goreclaw, Defiler of Vigor,
# Radagast, Emerald Medallion)
# =========================================================
#
# Poder total em campo = soma do BASE_POWER de cada criatura + counters_on_board
# inteiro. Isso e EXATO pra poder total (nao importa em qual criatura o contador
# esta - a soma e a mesma), entao nao e uma premissa, e so aritmetica.
#
# Ja "maior poder em campo" (usado pelo Great Henge) exige saber ONDE os
# contadores agregados foram parar, o que esse motor nao rastreia por criatura.
# Premissa explicita (nao e dado real, mas e otimista/realista): assume que todos
# os contadores dispendidos foram pra sua MAIOR criatura, que e exatamente o que
# um jogador otimo faria em qualquer gatilho com "target creature you control"
# (a grande maioria dos geradores de contador desse deck).

def total_power_in_play(state: GameState) -> int:
    return sum(effective_power(state, c) for c in state.battlefield if is_creature(c)) + state.counters_on_board

def greatest_power_in_play(state: GameState) -> int:
    creatures = [c for c in state.battlefield if is_creature(c)]
    if not creatures:
        return 0
    return max(effective_power(state, c) for c in creatures) + state.counters_on_board

def effective_cost(state: GameState, card: str) -> int:
    # Obscuring Haze: "If you control a commander, you may cast this spell
    # WITHOUT PAYING ITS MANA COST." Achado real 2026-09-01 - alt-cost
    # gratis nunca modelado, o sim cobrava o custo impresso ({2}{G}) sempre.
    # O comandante fica em campo a maior parte do jogo (turno medio de cast
    # ~3-4 nesses decks), entao esse alt-cost e' quase sempre o caminho real.
    if card == "Obscuring Haze" and state.commander_in_play:
        return 0

    mv = C(card).mv
    reduction = 0

    if card == "Ghalta, Primal Hunger":
        reduction += total_power_in_play(state)

    if card == "The Great Henge":
        reduction += greatest_power_in_play(state)

    # Goreclaw: "Creature spells you cast with power 4 or greater cost {2} less."
    # Usa effective_power() (achado 2026-09-01: anthems da Beorn/Chronicle of
    # Victory/Patchwork Banner ja em campo contam pro poder do spell que ESTA
    # sendo conjurado, nao so BASE_POWER impresso).
    if state.has("Goreclaw, Terror of Qal Sisma") and card != "Goreclaw, Terror of Qal Sisma" \
            and is_creature(card) and effective_power(state, card) >= 4:
        reduction += 2

    # Emerald Medallion: "Green spells you cast cost {1} less to cast."
    if state.has("Emerald Medallion") and C(card).g_pips >= 1:
        reduction += 1

    # Defiler of Vigor: "you may pay 2 life... those spells cost {G} less."
    # Sim nao rastreia vida - premissa: sempre paga (vida nao e um recurso escasso
    # nesse modelo), entao green permanent spells sempre levam o desconto.
    if state.has("Defiler of Vigor") and card != "Defiler of Vigor" and C(card).g_pips >= 1 \
            and not ({"Instant", "Sorcery"} & C(card).types):
        reduction += 1

    # Radagast: "The first creature spell you cast each turn costs {2} less to
    # cast AND CAN BE CAST AS THOUGH IT HAD FLASH." So o desconto e modelado
    # aqui - a metade "flash" nao tem efeito simulavel nesse motor, que so
    # conjura na main phase do proprio turno e nao modela janelas de
    # instant-speed/turno do oponente (mesma ressalva ja documentada pro
    # "untap" do Little Bear). Documentado explicitamente, nao omitido.
    if state.radagast_discount_available and state.has("Radagast of Rhosgobel") \
            and card != "Radagast of Rhosgobel" and is_creature(card):
        reduction += 2

    # Achado real durante o porte do modo de resiliencia (2026-09-21):
    # a taxa de comandante (CR 903.8, "+{2} pra cada vez anterior que foi
    # conjurada da zona de comando") NUNCA foi modelada neste arquivo --
    # bug pre-existente que nunca importava na PRATICA antes de hoje,
    # porque nada neste simulador jamais fazia o comandante sair de
    # campo (ela era conjurada no maximo 1x/partida, sempre pelo custo
    # base). Agora que `remove_permanent`/o modo de resiliencia podem
    # destrui-la de verdade, um recast sem a taxa estaria modelando a
    # regra errada exatamente no cenario que estou introduzindo -- mesma
    # categoria de "achado real pre-existente que so' aparece com
    # validacao rigorosa" ja vista no loop infinito do Maralen e no
    # mulligan nao-deterministico do Azula nesta sessao.
    if card == COMMANDER:
        mv += 2 * state.commander_cast_count

    # Reducao generica nunca reduz abaixo dos pips coloridos do custo (CR 601.2f).
    return max(C(card).g_pips, mv - reduction)

def can_cast(state: GameState, card: str) -> bool:
    if card == "Obscuring Haze" and state.commander_in_play:
        # "Without paying its mana cost" ignora tanto o custo total quanto os
        # pips coloridos (CR 601.2g) - sempre castavel de graca com comandante em campo.
        return True
    if card == "Natural Order":
        # "As an additional cost to cast this spell, sacrifice a green creature."
        # Sem uma criatura verde em campo pra sacrificar, a carta e incastavel de
        # verdade - nao so uma questao de mana.
        if not any(is_creature(c) for c in state.battlefield if c != card and C(c).g_pips >= 1):
            return False
    # Herd Heirloom: o mana restrito (1, qualquer cor, so' magia de criatura) soma para criatura e para ela so'. Sem o Heirloom armado `extra` e' 0 e nada muda.
    extra = creature_mana_bonus(state) if is_creature(card) else 0
    if remaining_mana(state) + extra < effective_cost(state, card):
        return False
    pips = C(card).g_pips
    if pips >= 2:
        return green_sources(state) + extra >= pips
    if pips == 1:
        return green_sources(state) + extra >= 1
    return True

def commander_can_be_cast(state: GameState) -> bool:
    return can_cast(state, COMMANDER)

# =========================================================
# MULLIGAN
# =========================================================

KEEPERS = {"Sol Ring", "Llanowar Elves", "Birds of Paradise", "Thought Vessel", "Cultivate", "Three Visits"}

def should_keep(hand: List[str]) -> bool:
    lands = sum(1 for c in hand if is_land(c))
    keepers = sum(1 for c in hand if c in KEEPERS)
    if lands < 2 or lands > 5:
        return False
    if keepers >= 1:
        return True
    return lands >= 3

def bottom_priority(card: str) -> tuple:
    if is_land(card):
        return (3, 0)
    if card in KEEPERS:
        return (0, C(card).mv)
    if has_tag(card, "ramp") or has_tag(card, "draw_engine"):
        return (1, C(card).mv)
    if has_tag(card, "finisher"):
        return (4, -C(card).mv)
    return (2, C(card).mv)

def choose_bottom(hand: List[str], n: int) -> List[str]:
    ordered = sorted(hand, key=bottom_priority, reverse=True)
    return ordered[:n]

# =========================================================
# LAND PLAY
# =========================================================

LAND_PRIORITY = [
    "Forest", "Bala Ged Recovery // Bala Ged Sanctuary", "Yavimaya, Cradle of Growth",
    "Boseiju, Who Endures", "War Room", "Scavenger Grounds", "Nykthos, Shrine to Nyx", "Reliquary Tower",
]

def choose_land_to_play(state: GameState) -> Optional[str]:
    lands = [c for c in state.hand if is_land(c)]
    if not lands:
        return None
    g_in_play = green_sources(state)
    if g_in_play == 0:
        for name in ["Forest", "Bala Ged Recovery // Bala Ged Sanctuary", "Yavimaya, Cradle of Growth", "Boseiju, Who Endures"]:
            if name in lands:
                return name
    for p in LAND_PRIORITY:
        if p in lands:
            return p
    return lands[0]

def try_bala_ged_recovery(state: GameState, log: List[Dict]):
    # Bala Ged Recovery // Bala Ged Sanctuary e' um MDFC verdadeiro (layout
    # real "modal_dfc", confirmado via API do Scryfall - achado real
    # 2026-08-28, regra nova de conferir layout de toda carta multi-face
    # antes de assumir qual face e' jogavel). Jogar sempre como o verso
    # (Bala Ged Sanctuary, land) e' uma escolha LEGITIMA (nao e' ilegal,
    # diferente do achado no Edgar Markov com cartas "transform"), mas a
    # frente ({2}{G}, "Return target card from your graveyard to your
    # hand") e' um efeito de recursao real que nunca era sequer
    # considerado. So vale abrir mao do land drop se o cemiterio tiver uma
    # carta de MV alto o bastante pra compensar.
    name = "Bala Ged Recovery // Bala Ged Sanctuary"
    if name not in state.hand or state.bala_ged_recovery_cast:
        return
    if not state.graveyard:
        return
    best = max(state.graveyard, key=lambda c: C(c).mv)
    if C(best).mv < 3:
        return
    if remaining_mana(state) < 3 or green_sources(state) < 1:
        return
    state.hand.remove(name)
    state.bala_ged_recovery_cast = True
    state.mana_spent_this_turn += 3
    state.graveyard.remove(best)
    state.hand.append(best)
    state.bala_ged_recovery_returned = best
    log.append({"action": "bala_ged_recovery_cast", "returned": best, "turn": state.turn})

# ---------------------------------------------------------------------------
# Payoff de landfall ANTES do terreno -- correcao de 2026-10-07 (classe achada no Mothman em 2026-10-06, ordem terreno x payoff)
# ---------------------------------------------------------------------------
# Antes: `play_turn` jogava o terreno (`play_land`) ANTES de `main_phase`, entao Lotus Cobra / Tireless Provisioner / Tireless Tracker / Dancing from Dark to Dawn etc. so'
# entravam DEPOIS do terreno do turno e esse terreno nunca disparava o landfall deles (Cobra: nenhuma mana extra do terreno do turno). O jogador real conjura o payoff
# primeiro quando o mana de AGORA ja' o paga. Agora, com o terreno do turno ainda por jogar, conjura antes (na ordem de `priority`) os payoffs que o mana de agora paga.
# So' muda a ORDEM de cartas que o turno ja' conjuraria; o comandante tem prioridade (nao o deslocamos). Com a chave em False o comportamento e' o antigo, bit a bit.
LANDFALL_PAYOFF_FIRST = True
LANDFALL_PAYOFFS = frozenset({
    "Lotus Cobra", "Tireless Provisioner", "Tireless Tracker", "Beorn's Hospitality", "Dancing from Dark to Dawn", "Necklace of Girion",
})   # as cartas que `on_land_enters` trata


def _hoist_loses_a_play(state: GameState, choice: str) -> bool:
    """Ensaio a seco (copia profunda; `random` global restaurado) do RESTO da fase pre-combate nas duas ordens: na ANTIGA (terreno, depois o resto do turno) e na NOVA (`choice` conjurado ANTES do terreno, depois o
    mesmo resto). O payoff so' passa na frente se nada que a ordem antiga conjuraria/jogaria neste turno (inclusive o comandante) deixar de acontecer na nova: protege o comandante, as rochas de mana e qualquer jogada
    de prioridade maior que a do payoff, contando o mana de landfall que ja' esta em campo e os land drops extras (o que a formula `mana de agora + 1` nao conta)."""
    def resto(s):
        play_land(s, [])
        try_use_own_interaction(s, [])
        main_phase(s, [])
    saved = random.getstate()
    try:
        mao0 = Counter(state.hand)
        antiga = copy.deepcopy(state)
        resto(antiga)
        nova = copy.deepcopy(state)
        cast_spell(nova, choice, [])
        resto(nova)
        perdeu = (mao0 - Counter(antiga.hand)) - (mao0 - Counter(nova.hand))
        return bool(perdeu) or (antiga.commander_in_play and not nova.commander_in_play)
    finally:
        random.setstate(saved)


def cast_landfall_payoffs_first(state: GameState, log: List[Dict]):
    """Com o terreno do turno ainda por jogar, conjura ANTES os payoffs de landfall que o mana de agora paga (ordem de `priority`), para o terreno disparar o landfall deles.
    Nao perde jogada: verificado por ensaio a seco (`_hoist_loses_a_play`; protege o comandante e as rochas de mana)."""
    if not LANDFALL_PAYOFF_FIRST:
        return
    for _ in range(4):
        if state.land_played or choose_land_to_play(state) is None:
            return
        cands = [c for c in state.hand if c in LANDFALL_PAYOFFS and is_spell(c) and can_cast(state, c)]
        if not cands:
            return
        cands.sort(key=lambda c: priority(state, c))
        choice = cands[0]
        if _hoist_loses_a_play(state, choice):
            return                        # o payoff antes do terreno faria o turno perder uma jogada (comandante, rocha de mana...): fica na ordem antiga
        cast_spell(state, choice, log)
        state.payoff_first_casts += 1


# ---------------------------------------------------------------------------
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
T1_MANA_GENERATORS = frozenset(('Birds of Paradise', 'Llanowar Elves', 'Sol Ring'))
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


def play_land(state: GameState, log: List[Dict]):
    global _T1_FORCED
    card = choose_land_to_play(state)
    if card:
        if _T1_FORCED is not None and _T1_FORCED in state.hand:
            card = _T1_FORCED                  # T1_TAPPED_LAND_FIRST: terreno imposto pelo ensaio a seco
            _T1_FORCED = None
        elif T1_TAPPED_LAND_FIRST and state.turn == 1 and not _T1_BUSY and not state.land_played:
            card = _t1_land_pick(state, card)
        state.hand.remove(card)
        state.battlefield.append(card)
        state.land_played = True
        state.lands_played_total += 1
        if card == "Bala Ged Recovery // Bala Ged Sanctuary":
            # Oraculo real: "Bala Ged Sanctuary (): This land enters
            # tapped." Incondicional - achado real 2026-08-30.
            state.tapped_lands_this_turn.add(card)
        log.append({"action":"play_land","card":card})
        on_land_enters(state, card, log)


def try_till_and_tend(state: GameState, log: List[Dict]):
    """Beorn, Reluctant Host // Till and Tend (achado real 2026-08-31,
    varredura de nomes de carta de face multipla no repo inteiro): o nome
    estava truncado (so' a face criatura registrada) e a metade Adventure
    nunca existia. Oraculo real: 'Till and Tend {1}{G} Sorcery - Adventure
    - You may play an additional land this turn.' Heuristica: so' vale a
    pena conjurar como Till and Tend se ja jogamos o land normal do turno
    E ha outro terreno sobrando na mao pra aproveitar o drop extra - senao
    a carta so' entra como a criatura direto (sem passar pelo Adventure),
    tratado normalmente pelo loop generico de conjuracao."""
    name = "Beorn, Reluctant Host // Till and Tend"
    if state.beorn_host_exiled or name not in state.hand:
        return
    if not state.land_played:
        return
    if not any(is_land(c) for c in state.hand if c != name):
        return
    if remaining_mana(state) < 2:
        return
    state.hand.remove(name)
    state.mana_spent_this_turn += 2
    state.spells_cast += 1
    if state.managorger_in_play:
        state.managorger_counters += 1
    state.beorn_host_exiled = True
    log.append({"action": "till_and_tend_cast", "turn": state.turn})
    play_land(state, log)


def try_cast_beorn_host_from_exile(state: GameState, log: List[Dict]):
    """Segunda metade do Adventure: depois de conjurar Till and Tend, a
    criatura fica disponivel no exilio pra ser conjurada mais tarde (custo
    real da criatura, {4}{G}=5, nao e' de graca)."""
    name = "Beorn, Reluctant Host // Till and Tend"
    if not state.beorn_host_exiled:
        return
    if remaining_mana(state) + creature_mana_bonus(state) < 5:
        return
    spend_for_spell(state, name, 5)
    state.spells_cast += 1
    if state.managorger_in_play:
        state.managorger_counters += 1
    # Achado real 2026-09-14: conjurar a criatura do exilio (metade Adventure)
    # e' um cast de spell de criatura verde de verdade - faltava disparar Beast
    # Whisperer/Necklace of Girion/Dancing from Dark to Dawn, so' Managorger
    # (acima) ja estava coberto. Mesmo hook central usado em cast_spell().
    on_spell_cast_effects(state, name, log)
    state.beorn_host_exiled = False
    state.battlefield.append(name)
    on_creature_enters(state, name, log)
    log.append({"action": "cast_from_exile", "card": name, "turn": state.turn})

# =========================================================
# CASTING PRIORITY
# =========================================================

def priority(state: GameState, card: str) -> tuple:
    if card == "Sol Ring":
        return (0, 0)
    if card == "Herd Heirloom":
        return (1, C(card).mv)          # rocha de mana barata: entra cedo, junto com os dorks de 1-2 mana (a tag "ramp" nao se aplica: o mana dela e' restrito)
    if has_tag(card, "ramp") and C(card).mv <= 2:
        return (1, C(card).mv)
    if card == COMMANDER:
        return (2, 5)
    if has_tag(card, "ramp"):
        return (3, C(card).mv)
    if has_tag(card, "draw_engine"):
        return (4, C(card).mv)
    if has_tag(card, "bear_maker") or has_tag(card, "bear"):
        return (5, C(card).mv)
    # Remocao pura (nao mass_removal/nao criatura) nunca chega aqui -
    # filtrada do loop guloso em main_phase(), so' conjurada via
    # try_use_own_interaction().
    if has_tag(card, "finisher"):
        return (7, -C(card).mv)  # segura finishers pra depois, prioriza os mais baratos primeiro dentro do grupo
    return (6, C(card).mv)

def main_phase(state: GameState, log: List[Dict]):
    # Paradigm da Germination Practicum: a partir do turno SEGUINTE ao cast original,
    # recasta de graca do exilio no inicio de cada primeiro main phase seu.
    if state.germination_practicum_active and state.turn > state.germination_practicum_cast_turn:
        creatures_now = sum(1 for c in state.battlefield if is_creature(c))
        state.counters_on_board += 2 * creatures_now
        state.spells_cast += 1  # e uma copia sendo conjurada de verdade, conta pra Managorger etc.
        if state.managorger_in_play:
            state.managorger_counters += 1
        # Achado real 2026-09-14: Germination Practicum e' Sorcery {3}{G}{G} - nao
        # dispara Beast Whisperer/Dancing (nao e' criatura, on_spell_cast_effects
        # ja filtra certo por dentro), mas E' um spell verde real - deveria disparar
        # Necklace of Girion ("whenever you cast a green spell") toda vez que a
        # copia gratis via Paradigm e' conjurada, nao so' no cast original.
        on_spell_cast_effects(state, "Germination Practicum", log)
        log.append({"trigger": "germination_practicum_paradigm", "turn": state.turn, "creatures_buffed": creatures_now})

    if not state.commander_in_play and state.turn >= 3:
        if commander_can_be_cast(state):
            state.spells_cast += 1
            spend_for_spell(state, COMMANDER, effective_cost(state, COMMANDER))
            state.commander_cast_count += 1
            # Contra-ataque (`try_smart_opponent_counter`, 7a categoria do modo
            # de resiliencia -- so' faz sentido no exato momento do cast, mesma
            # logica dos outros 12 decks): mana e taxa ja' foram gastos ACIMA
            # (CR 903.10a/608.2b contam "cast", nao "resolved"). `interaction_
            # rng is None` (modo padrao) faz isso ser sempre False, sem custo
            # nenhum de bit-identidade.
            if try_smart_opponent_counter(state):
                log.append({"action":"cast_commander_countered","turn":state.turn})
            else:
                state.commander_in_play = True
                state.commander_cast_turn = state.turn
                state.battlefield.append(COMMANDER)
                # Achado real 2026-09-14 (usuario apontou Beast Whisperer + Beorn na
                # mesma mesa): conjurar a PROPRIA Beorn e' conjurar um spell de criatura
                # verde {3}{G}{G} - deveria disparar Beast Whisperer ("whenever you
                # cast a creature spell, draw a card") e Necklace of Girion ("whenever
                # you cast a green spell") se ja estiverem em campo, alem de contar pra
                # Managorger Hydra - nenhum dos 3 disparava aqui, so' em cast_spell()
                # (que so' cobre cartas conjuradas da mao pelo loop guloso, nao o cast
                # dedicado do comandante). Corrigido chamando o mesmo hook central.
                on_spell_cast_effects(state, COMMANDER, log)
                if state.managorger_in_play:
                    state.managorger_counters += 1
                on_creature_enters(state, COMMANDER, log)
                log.append({"action":"cast_commander","turn":state.turn})

    try_till_and_tend(state, log)

    for _ in range(5):
        # Remocao fica de fora do loop guloso normal - so' conjurada via
        # try_use_own_interaction() (1x/3 turnos, alvo real nesse ritmo).
        # Achado real: "mass_removal" (Ezuri's Predation, "for each creature
        # your opponents control...") NAO era excluida daqui - so' da
        # try_use_own_interaction() - entao o loop guloso normal podia
        # conjura-la de qualquer jeito. Sem oponente modelado ela sempre
        # cria 0 tokens e nao faz NADA (literal: 0 criaturas do oponente =
        # 0 tokens), entao 8 mana eram desperdicados sem efeito real algum.
        castables = [c for c in state.hand if is_spell(c) and can_cast(state, c)
                     and not has_tag(c, "mass_removal")
                     and not (has_tag(c, "removal") and not is_creature(c))]
        if not castables:
            break
        castables.sort(key=lambda c: priority(state, c))
        choice = castables[0]
        cast_spell(state, choice, log)

        if not state.commander_in_play and state.turn >= 3 and commander_can_be_cast(state):
            state.spells_cast += 1
            spend_for_spell(state, COMMANDER, effective_cost(state, COMMANDER))
            state.commander_cast_count += 1
            # Contra-ataque -- mesmo tratamento do outro ponto de cast do
            # comandante (ver comentario acima).
            if try_smart_opponent_counter(state):
                log.append({"action":"cast_commander_countered","turn":state.turn})
            else:
                state.commander_in_play = True
                state.commander_cast_turn = state.turn
                state.battlefield.append(COMMANDER)
                # Mesmo achado real 2026-09-14 do outro ponto de cast do comandante
                # (ver comentario acima) - esse 2o ponto (depois do loop guloso ja ter
                # conjurado algo) tinha o MESMO gap.
                on_spell_cast_effects(state, COMMANDER, log)
                if state.managorger_in_play:
                    state.managorger_counters += 1
                on_creature_enters(state, COMMANDER, log)
                log.append({"action":"cast_commander","turn":state.turn})

    try_cast_beorn_host_from_exile(state, log)

    # Ativacoes repetiveis com mana/recursos sobrando, depois de todo o resto ja
    # conjurado no turno (mesma ordem de prioridade: desenvolver o board primeiro).
    # Nykthos primeiro pois gera mana avulsa (bonus_mana_this_turn) que as ativacoes
    # seguintes podem gastar.
    try_nykthos(state, log)
    try_war_room(state, log)
    try_crack_clues(state, log)
    try_ayula_influence(state, log)
    try_maskwood_nexus(state, log)
    try_chameleon_colossus_pump(state, log)
    try_allosaurus_shepherd_pump(state, log)
    try_beorns_hospitality_animate(state, log)
    try_lightning_greaves_equip(state, log)

    # Genji Glove: Equip {3} e um custo separado do cast ({5}). Agora que o motor rastreia
    # mana gasta no turno (mana_spent_this_turn), equipa assim que sobrar mana suficiente -
    # seja no mesmo turno do cast (depois de pagar o cast) ou num turno seguinte.
    if state.genji_glove_in_play and not state.genji_glove_equipped and any(is_creature(c) for c in state.battlefield):
        if remaining_mana(state) >= 3:
            state.mana_spent_this_turn += 3
            state.genji_glove_equipped = True
            state.genji_glove_equipped_turn = state.turn
            log.append({"action": "genji_glove_equipped", "turn": state.turn})

# =========================================================
# REMOCAO CENTRAL (modo de resiliencia) — 2026-09-21
# =========================================================

def remove_permanent(state: GameState, name: str, source: str = "opponent"):
    """Ponto central de remocao de permanente NOMEADO do campo por acao de
    OPONENTE (wipe/remocao do modo de resiliencia, 2026-09-21 -- porte do
    Megatron/Ur-Dragon/Hei Bai/Edgar Markov/Ulalek/Toph/Prismatic
    Bridge/Maralen/Rat King Verminister/Vihaan/Nekusar/Azula, ja'
    incorporando desde o inicio a correcao de CR 903.9a validada nesta
    sessao).

    Comandante: CR 903.9a (cemiterio/exilio, o caso de MORTE) e' ACAO
    BASEADA EM ESTADO (CR 704), NAO substituicao -- ver
    `rules-cache/comprehensive-rules.txt` linhas 6888-6896, Regra 18 de
    `references/user-standing-rules.md`. Beorn vai pro cemiterio DE
    VERDADE primeiro (CR 700.4, 'dies'), so' DEPOIS e' removida de la'
    pra representar a escolha do dono de move-la pra zona de comando.
    Sem efeito NUMERICO aqui -- **0 cartas 'creature dies' neste deck**
    (grep confirmado antes de escrever esta funcao: e' um deck
    ramp/stompy mono-verde, sem NENHUM motor de aristocrata/sacrificio
    reagindo a morte alheia) -- mas corrigido por consistencia
    estrutural desde a 1a linha, nao como retrofit.

    'Bear Token' (unico token nomeado deste deck, ao contrario de
    Vihaan/Azula que tem contador agregado de Treasure): vive como
    entrada de string normal em `state.battlefield`, uma por copia --
    `.remove(name)` ja remove exatamente 1 instancia fisica de cada vez,
    sem necessidade de bucket agregado separado."""
    if name not in state.battlefield:
        return
    state.battlefield.remove(name)
    state.graveyard.append(name)
    if name == COMMANDER:
        if name in state.graveyard:
            state.graveyard.remove(name)
        state.commander_in_play = False


# =========================================================
# GATILHOS CENTRALIZADOS (ETB de criatura, cast, landfall)
# =========================================================

def make_bear_token(state: GameState, log: List[Dict], source: str):
    state.battlefield.append("Bear Token")
    # Rastreado em dork_entered_turn (nao so creature_entered_turn) pra alimentar a
    # doenca de invocacao da habilidade de mana que Springleaf Parade concede a
    # tokens-criatura, se estiver em campo (ver total_mana/green_sources).
    state.dork_entered_turn["Bear Token"] = state.turn
    log.append({"action": "make_bear_token", "source": source, "turn": state.turn})
    on_creature_enters(state, "Bear Token", log)

def on_creature_enters(state: GameState, card: str, log: List[Dict], nontoken: bool = True):
    """Gatilhos de 'quando uma criatura entra em campo' que dependem de permanentes
    ja em campo. Chamado tanto pra criaturas de verdade quanto pra tokens (Bear Token)."""
    state.creature_entered_turn[card] = state.turn
    # power ja inclui os 3 anthems reais de Bear (Beorn +2/+2, Chronicle of
    # Victory +2/+2, Patchwork Banner +1/+1 - achado real 2026-09-01, ver
    # effective_power()). Antes so o anthem da Beorn era somado, e so aqui -
    # nunca propagado pro resto do arquivo (corrigido tambem em
    # total_power_in_play/greatest_power_in_play/effective_cost).
    power = effective_power(state, card)

    # Ayula, Queen Among Bears: "Whenever ANOTHER Bear you control enters, choose one -
    # put two +1/+1 counters on target Bear / fight." So Ayula pra baixo em dano ainda
    # nao e modelada nesse sim (sem combate criatura-a-criatura fora do turno), entao
    # a IA sempre escolhe o modo de contadores (mais seguro e sempre relevante).
    # Roaming Throne (achado real 2026-09-01): "If a triggered ability of ANOTHER
    # creature you control of the chosen type [Bear] triggers, it triggers an
    # additional time." Ayula e' ela mesma um Bear - o proprio gatilho dela
    # dobra sob Roaming Throne, exatamente como ja acontecia so' pro combate da
    # Beorn (unico caso antes coberto).
    if state.has("Ayula, Queen Among Bears") and card != "Ayula, Queen Among Bears" and is_bear(state, card):
        times = bear_trigger_times(state, "Ayula, Queen Among Bears")
        if times == 2:
            state.roaming_throne_doublings += 1
        state.counters_on_board += 2 * times
        log.append({"trigger": "ayula_bear_etb", "card": card, "turn": state.turn, "roaming_throne_x2": times == 2})

    # Garruk's Uprising: "Whenever a creature you control with power 4+ enters, draw a card."
    if state.has("Garruk's Uprising") and power >= 4:
        state.draw(1, source="Garruk's Uprising")

    # Tribute to the World Tree: draw se poder>=3, senao 2 contadores +1/+1.
    if state.has("Tribute to the World Tree") and card != "Tribute to the World Tree":
        if power >= 3:
            state.draw(1, source="Tribute to the World Tree")
        else:
            state.counters_on_board += 2

    # The Great Henge: "Whenever a NONTOKEN creature you control enters, put a +1/+1
    # counter on it and draw a card." Tokens (Bear Token) nao contam.
    if state.has("The Great Henge") and nontoken and card != "The Great Henge":
        state.counters_on_board += 1
        state.draw(1, source="The Great Henge")

    # Selvala, Heart of the Wilds: "its controller may draw a card if its power is
    # greater than each other creature's power." Achado real 2026-09-14: o oraculo
    # compara contra as OUTRAS criaturas ATUALMENTE em campo, nao um "maior poder ja
    # visto" historico - a versao anterior usava um acumulador monotonico
    # (`max_power_seen`) que nunca diminuia quando a criatura-recorde saia de campo
    # (morte/bounce/exilio), tornando o gatilho artificialmente mais dificil de
    # disparar depois que a maior criatura do jogo ja tivesse saido. Corrigido
    # comparando ao vivo contra o maior effective_power entre as OUTRAS criaturas
    # (mesma convencao de counters_on_board nao-atribuido por criatura ja
    # documentada em greatest_power_in_play() - nao somamos o agregado aqui pra nao
    # fabricar uma atribuicao que nao temos como saber se pertence a criatura certa).
    if state.has("Selvala, Heart of the Wilds") and card != "Selvala, Heart of the Wilds":
        others_power = [effective_power(state, c) for c in state.battlefield
                        if is_creature(c) and c != card]
        others_max = max(others_power) if others_power else 0
        if power > others_max:
            # Achado real 2026-09-14: se a propria Selvala ja tiver sido
            # convertida em Urso por um combate anterior da Beorn
            # (`converted_to_bear`), o proprio gatilho DELA dobra sob
            # Roaming Throne, mesma logica ja aplicada ao combate da Beorn
            # e ao ETB da Ayula (ver bear_trigger_times()).
            times = bear_trigger_times(state, "Selvala, Heart of the Wilds")
            if times == 2:
                state.roaming_throne_doublings += 1
            state.draw(times, source="Selvala draw")

def on_spell_cast_effects(state: GameState, card: str, log: List[Dict]):
    """Gatilhos de 'quando voce conjura um spell/criatura/spell verde/do tipo X'."""
    is_creature_spell = "Creature" in C(card).types

    # Beast Whisperer: "Whenever you cast a creature spell, draw a card."
    # Achado real 2026-09-14: dobra sob Roaming Throne se a propria Beast
    # Whisperer ja tiver sido convertida em Urso (ver bear_trigger_times()).
    if state.has("Beast Whisperer") and is_creature_spell and card != "Beast Whisperer":
        times = bear_trigger_times(state, "Beast Whisperer")
        if times == 2:
            state.roaming_throne_doublings += 1
        state.draw(times, source="Beast Whisperer")

    # Necklace of Girion: "Whenever you cast a green spell... put a +1/+1 counter."
    # Spell verde = tem pip {G} no custo (g_pips >= 1), nao e terreno.
    if state.has("Necklace of Girion") and C(card).g_pips >= 1 and card != "Necklace of Girion":
        state.counters_on_board += 1

    # Dancing from Dark to Dawn: "Whenever you cast a creature spell, put X +1/+1
    # counters on target creature, where X is that spell's mana value."
    if state.has("Dancing from Dark to Dawn") and is_creature_spell:
        state.counters_on_board += C(card).mv

    # Chronicle of Victory (tipo escolhido: Bear, mesma convencao da Roaming Throne):
    # "Whenever you cast a spell of the chosen type, draw a card."
    if state.has("Chronicle of Victory") and is_bear(state, card):
        state.draw(1, source="Chronicle of Victory")

    # Forgotten Ancient: "Whenever a player casts a spell, you may put a +1/+1
    # counter on this creature." Conta os seus proprios casts aqui; casts dos
    # oponentes usam a mesma premissa agregada da Managorger Hydra (+2/turno no
    # fim do seu turno, ver play_turn). Achado real 2026-09-14: dobra sob
    # Roaming Throne se o proprio Forgotten Ancient ja tiver sido convertido
    # em Urso (ver bear_trigger_times()).
    if state.has("Forgotten Ancient") and card != "Forgotten Ancient":
        fa_times = bear_trigger_times(state, "Forgotten Ancient")
        if fa_times == 2:
            state.roaming_throne_doublings += 1
        state.counters_on_board += fa_times

    # Defiler of Vigor: "Whenever you cast a green permanent spell, put a +1/+1
    # counter on each creature you control." Gap 100% ausente ate essa correcao -
    # so a metade de reducao de custo estava implementada. "Green permanent spell":
    # tem pip {G} (g_pips>=1) e nao e Instant/Sorcery, mesma checagem ja usada em
    # effective_cost() pra elegibilidade do desconto. Conta as criaturas ja em campo
    # ANTES do spell resolver (a nova criatura ainda nao entrou nesse momento).
    if state.has("Defiler of Vigor") and card != "Defiler of Vigor" and C(card).g_pips >= 1 \
            and not ({"Instant", "Sorcery"} & C(card).types):
        # Achado real 2026-09-14: Defiler of Vigor E' criatura - dobra sob
        # Roaming Throne se ela mesma ja tiver sido convertida em Urso.
        creatures_now = sum(1 for c in state.battlefield if is_creature(c))
        dov_times = bear_trigger_times(state, "Defiler of Vigor")
        if dov_times == 2:
            state.roaming_throne_doublings += 1
        state.counters_on_board += creatures_now * dov_times

def on_land_enters(state: GameState, card: str, log: List[Dict]):
    """Landfall - chamado tanto no land-drop normal quanto em terrenos buscados por
    ramp (Cultivate, Three Visits, Sakura-Tribe Elder, Solemn Simulacrum, Titania's
    Command), ja que a regra de landfall nao distingue a origem do terreno."""
    # Lotus Cobra: "Landfall - add one mana of any color." Mana avulsa so nesse turno.
    if state.has("Lotus Cobra"):
        state.bonus_mana_this_turn += 1

    # Tireless Provisioner: "Landfall - create a Food or Treasure token." A IA sempre
    # escolhe Treasure (mais util pra esse deck faminto por mana) e cracka no mesmo
    # turno - modelado como mana avulsa igual a Lotus Cobra (premissa: sempre crackada
    # na hora, nunca guardada pra depois).
    if state.has("Tireless Provisioner"):
        state.bonus_mana_this_turn += 1

    # Tireless Tracker: "Landfall - investigate." Guarda o Clue pra ser craqueado
    # depois com mana sobrando (try_crack_clues, chamado no fim do main_phase).
    if state.has("Tireless Tracker"):
        state.clues += 1

    # Beorn's Hospitality: "Landfall - put a +1/+1 counter on target creature you
    # control." So dispara se ha alguma criatura em campo pra receber o contador.
    if state.has("Beorn's Hospitality") and any(is_creature(c) for c in state.battlefield):
        state.counters_on_board += 1

    # Dancing from Dark to Dawn: "Landfall - create a 2/2 green Bear creature token."
    if state.has("Dancing from Dark to Dawn"):
        make_bear_token(state, log, source="Dancing from Dark to Dawn landfall")

    # Necklace of Girion: "...and whenever a Forest you control enters, put a +1/+1
    # counter on target creature you control." (Yavimaya faz todo terreno virar Floresta.)
    if state.has("Necklace of Girion") and is_forest_for_landfall(state, card):
        state.counters_on_board += 1

def try_crack_clues(state: GameState, log: List[Dict]):
    while state.clues > 0 and remaining_mana(state) >= 2:
        state.clues -= 1
        state.mana_spent_this_turn += 2
        # A compra e' habilidade do proprio token Clue (artefato, nunca dobra por
        # Roaming Throne). O contador e' "whenever you sacrifice a Clue, put a
        # +1/+1 counter on THIS creature" - fonte e' a Tireless Tracker, dobra se
        # ela ja tiver sido convertida em Urso (achado real 2026-09-14).
        state.draw(1, source="Tireless Tracker clue")
        tt_times = bear_trigger_times(state, "Tireless Tracker")
        if tt_times == 2:
            state.roaming_throne_doublings += 1
        state.counters_on_board += tt_times
        log.append({"action": "crack_clue", "turn": state.turn})

def try_ayula_influence(state: GameState, log: List[Dict]):
    # Ayula's Influence: "Discard a land card: Create a 2/2 green Bear creature
    # token." Ativa repetivel, sem custo de mana. Premissa conservadora: so ativa
    # se sobrarem 2+ terrenos na mao (nunca descarta o ultimo terreno na mao).
    if not state.has("Ayula's Influence"):
        return
    while True:
        lands_in_hand = [c for c in state.hand if is_land(c)]
        if len(lands_in_hand) < 2:
            break
        state.hand.remove(lands_in_hand[0])
        make_bear_token(state, log, source="Ayula's Influence")

def try_maskwood_nexus(state: GameState, log: List[Dict]):
    # Maskwood Nexus: "{3}, {T}: Create a 2/2 blue Shapeshifter creature token with
    # changeling." So ativa uma vez por turno (tem {T} na ativacao) com mana sobrando.
    if not state.has("Maskwood Nexus"):
        return
    if remaining_mana(state) >= 3:
        state.mana_spent_this_turn += 3
        make_bear_token(state, log, source="Maskwood Nexus activated")

def try_war_room(state: GameState, log: List[Dict]):
    # War Room: "{3}, {T}, Pay life equal to the number of colors among your
    # commander's color identity: Draw a card." Beorn e mono-verde -> 1 vida. Gap
    # 100% ausente ate essa correcao. Esse arquivo nao rastreia vida (mono-verde,
    # sempre considerada abundante o bastante), entao o custo de vida nao e um
    # gargalo modelado - so o {3} + {T} importam.
    if state.war_room_used_this_turn or not state.has("War Room"):
        return
    if remaining_mana(state) >= 3:
        state.mana_spent_this_turn += 3
        state.war_room_used_this_turn = True
        state.war_room_draws += 1
        state.draw(1, source="War Room")
        log.append({"action": "war_room_draw", "turn": state.turn})

def try_chameleon_colossus_pump(state: GameState, log: List[Dict]):
    # "{2}{G}{G}: This creature gets +X/+X until end of turn, where X is its
    # power." Sem {T} no custo, entao sem doenca de invocacao (CR 302.6 so
    # se aplica a custos com {T}/{Q}). Ativa 1x por turno quando ha mana
    # sobrando - repeticoes adicionais no mesmo turno exigiriam rastrear o
    # poder atual pos-pump pra calcular o proximo X, fora do escopo deste
    # simulador (nao rastreia stats individuais por criatura).
    if "Chameleon Colossus" not in state.battlefield:
        return
    if remaining_mana(state) >= 4:
        state.mana_spent_this_turn += 4
        state.chameleon_colossus_activations += 1
        if state.chameleon_colossus_first_turn is None:
            state.chameleon_colossus_first_turn = state.turn
        if "Chameleon Colossus" not in state.finishers_resolved:
            state.finishers_resolved.append("Chameleon Colossus")
            if state.finisher_turn is None:
                state.finisher_turn = state.turn
        log.append({"action": "chameleon_colossus_pump", "turn": state.turn})

ELF_CREATURES = {"Allosaurus Shepherd", "Beast Whisperer", "Llanowar Elves", "Selvala, Heart of the Wilds"}

def try_allosaurus_shepherd_pump(state: GameState, log: List[Dict]):
    # Achado real 2026-09-01 (leitura linha-a-linha do oraculo completo): "{4}{G}{G}:
    # Until end of turn, each Elf creature you control has base power and toughness
    # 5/5 and becomes a Dinosaur in addition to its other creature types." Gap 100%
    # ausente ate esta correcao - so as estaticas ("can't be countered", proprio e
    # dos spells verdes) estavam modeladas. Mesmo tratamento ja usado pro Chameleon
    # Colossus: rastreado como metrica de ativacao (mana sink real, sem {T} no
    # custo -> sem doenca de invocacao, CR 302.6), sem propagar pra BASE_POWER (buff
    # temporario ate o fim do turno, fora do escopo de rastreio por criatura deste sim).
    # So compensa com 2+ Elfos em campo (senao vira 6 mana por +4/+4 numa unica
    # criatura, pior que qualquer outra linha de jogo disponivel nesse turno).
    if "Allosaurus Shepherd" not in state.battlefield:
        return
    elves_in_play = sum(1 for c in state.battlefield if c in ELF_CREATURES)
    if elves_in_play < 2:
        return
    if remaining_mana(state) >= 6:
        state.mana_spent_this_turn += 6
        state.allosaurus_shepherd_activations += 1
        log.append({"action": "allosaurus_shepherd_pump", "elves_buffed": elves_in_play, "turn": state.turn})

def try_lightning_greaves_equip(state: GameState, log: List[Dict]):
    # Achado real 2026-09-01 (leitura linha-a-linha completa do oraculo): "Equipped
    # creature has haste and shroud. Equip {0}." Gap 100% ausente ate esta correcao -
    # a carta era conjurada (fica em campo) mas NUNCA equipada em nada, entao o
    # haste que ela concede de graca nunca beneficiava nenhuma criatura (shroud/
    # protecao contra remocao continua N/A, sem oponente removendo nada nesse sim).
    # Equip nao tem {T} no custo -> reativavel a cada turno sem limite (CR 301.5c),
    # sempre pra criatura doente de invocacao mais valiosa (a que mais se beneficia
    # de atacar no MESMO turno em que entrou - alimenta Ohran/Toski/Beorn/Goreclaw,
    # todos gatilhos de ataque/combate).
    if "Lightning Greaves" not in state.battlefield:
        return
    sick_creatures = [c for c in state.battlefield if is_creature(c)
                      and state.creature_entered_turn.get(c) == state.turn
                      and c != state.lightning_greaves_equipped_to]
    if not sick_creatures:
        return
    sick_creatures.sort(key=lambda c: -effective_power(state, c))
    target = sick_creatures[0]
    state.lightning_greaves_equipped_to = target
    state.lightning_greaves_equip_count += 1
    log.append({"action": "lightning_greaves_equip", "card": target, "turn": state.turn})

def try_beorns_hospitality_animate(state: GameState, log: List[Dict]):
    # "{5}{G}{G}: This enchantment becomes a Bear creature in addition to its
    # other types and gains 'This creature's power and toughness are each
    # equal to the number of lands you control.' (This effect doesn't end.)"
    # Ativacao unica (efeito permanente, nao precisa repetir).
    if state.beorns_hospitality_animated or "Beorn's Hospitality" not in state.battlefield:
        return
    if remaining_mana(state) >= 7:
        state.mana_spent_this_turn += 7
        state.beorns_hospitality_animated = True
        state.beorns_hospitality_animated_turn = state.turn
        if "Beorn's Hospitality" not in state.finishers_resolved:
            state.finishers_resolved.append("Beorn's Hospitality")
            if state.finisher_turn is None:
                state.finisher_turn = state.turn
        log.append({"action": "beorns_hospitality_animate", "turn": state.turn})

def try_nykthos(state: GameState, log: List[Dict]):
    # Nykthos, Shrine to Nyx: "{2}, {T}: Choose a color, add mana of that color
    # equal to your devotion to that color." Escolha sempre verde (mono-verde). Gap
    # 100% ausente ate essa correcao. So compensa ativar em vez de so usar como
    # terreno incolor normal quando devocao >= 4 (perde a 1 mana base do terreno +
    # paga {2} adicional, entao o ganho liquido so e positivo a partir dai).
    if state.nykthos_used_this_turn or not state.has("Nykthos, Shrine to Nyx"):
        return
    devotion = green_devotion(state)
    if devotion >= 4 and remaining_mana(state) >= 2:
        state.mana_spent_this_turn += 2
        state.bonus_mana_this_turn += (devotion - 1)  # -1 = substitui a mana base do terreno, ja contada
        state.nykthos_used_this_turn = True
        state.nykthos_activations += 1
        log.append({"action": "nykthos_devotion", "devotion": devotion, "turn": state.turn})

def cast_spell(state: GameState, card: str, log: List[Dict]):
    on_spell_cast_effects(state, card, log)
    # Managorger Hydra ja em campo: cresce com QUALQUER spell seu conjurado depois dela
    # (nao conta o proprio cast dela, que ainda nao esta em campo nesse momento).
    if state.managorger_in_play:
        state.managorger_counters += 1

    cost = effective_cost(state, card)
    if state.radagast_discount_available and state.has("Radagast of Rhosgobel") \
            and card != "Radagast of Rhosgobel" and is_creature(card):
        state.radagast_discount_available = False

    state.hand.remove(card)
    state.spells_cast += 1
    spend_for_spell(state, card, cost)

    if "Instant" in C(card).types or "Sorcery" in C(card).types:
        if card != "Germination Practicum":  # ela e exilada, nao vai pro cemiterio
            state.graveyard.append(card)
    else:
        state.battlefield.append(card)
        if is_creature(card):
            on_creature_enters(state, card, log)

    if card == "Managorger Hydra":
        state.managorger_in_play = True
        state.managorger_was_cast = True
        # Premissa explicita: sobrevive em media 4 dos seus turnos (randint(1,7), media=4)
        # antes de cair pra remocao pontual - e um alvo grande e obvio na mesa.
        lifespan = state.rng.randint(1, 7)
        state.managorger_last_turn_alive = state.turn + lifespan - 1
        log.append({"action": "managorger_enters", "turn": state.turn, "assumed_lifespan_turns": lifespan})

    if card == "Germination Practicum":
        creatures_now = sum(1 for c in state.battlefield if is_creature(c))
        state.counters_on_board += 2 * creatures_now
        state.germination_practicum_active = True
        state.germination_practicum_cast_turn = state.turn
        log.append({"action": "germination_practicum_cast", "turn": state.turn, "creatures_buffed": creatures_now})

    if card == "Obscuring Haze" and state.commander_in_play:
        state.obscuring_haze_cast_free = True

    if card == "Genji Glove":
        state.genji_glove_in_play = True

    if has_tag(card, "ramp"):
        state.ramp_pieces_in_play += 1
        if "Creature" in C(card).types:
            state.dork_entered_turn[card] = state.turn

    if card == "Herd Heirloom":
        # Rocha de mana (restrita) do deck: conta como peca de rampa; artefato sem doenca de invocacao, entao o {T} ja' serve neste turno.
        state.ramp_pieces_in_play += 1
        state.heirloom_cast_turn = state.turn
        arm_heirloom(state)

    if has_tag(card, "removal"):
        state.removal_cast += 1

    # Cultivate/Solemn Simulacrum buscam land basica de verdade - nesse decklist a
    # UNICA carta basica/Forest e "Forest" (as outras 6 sao terrenos nomeados
    # nao-basicos). Terreno buscado entra em campo -> landfall.
    if card in {"Cultivate", "Three Visits"}:
        target = next((c for c in state.library if c == "Forest"), None)
        if target:
            state.library.remove(target)
            state.battlefield.append(target)
            if card == "Cultivate":
                # Achado real: Cultivate diz "put one onto the battlefield
                # TAPPED" -- Three Visits NAO tem essa clausula ("put it onto
                # the battlefield", sem "tapped"). As 2 compartilhavam este
                # bloco e nenhuma marcava o terreno buscado como tapped,
                # deixando ele produzir mana de graca no turno em que entra
                # (mana fantasma). Usa `tapped_basics_this_turn` (contador,
                # nao o set `tapped_lands_this_turn` por NOME) porque "Forest"
                # tem 31 copias no decklist -- um set por nome marcaria TODAS
                # como tapped, nao so a buscada.
                state.tapped_basics_this_turn += 1
                state.tapped_green_this_turn += 1  # Forest e' sempre fonte verde
            log.append({"action":"land_ramp_proxy","card":card,"target":target})
            on_land_enters(state, target, log)
        if card == "Cultivate":
            target2 = next((c for c in state.library if c == "Forest"), None)
            if target2:
                state.library.remove(target2)
                state.hand.append(target2)
                log.append({"action":"land_ramp_proxy_to_hand","card":card,"target":target2})

    if card == "Sakura-Tribe Elder":
        # Oracle text real: "Sacrifice this creature: Search your library for a
        # basic land card, put it onto the battlefield tapped." NAO e ETB - e uma
        # habilidade ativada de sacrificio. O codigo anterior conflava com o ETB do
        # Cultivate, buscando o terreno E deixando o corpo 1/1 permanente em campo
        # pra sempre (double-dip irreal - na Magic de verdade voce escolhe manter o
        # corpo OU sacrificar pelo terreno). Corrigido: como essa carta so entra no
        # decklist com a tag "ramp" (papel de rampa, nao de bloqueador), a IA
        # sacrifica imediatamente no mesmo turno em que e conjurada.
        if "Sakura-Tribe Elder" in state.battlefield:
            state.battlefield.remove("Sakura-Tribe Elder")
            state.graveyard.append("Sakura-Tribe Elder")
        target = next((c for c in state.library if c == "Forest"), None)
        if target:
            state.library.remove(target)
            state.battlefield.append(target)
            state.tapped_basics_this_turn += 1  # oraculo real: "put it onto the battlefield tapped"
            state.tapped_green_this_turn += 1
            log.append({"action": "sakura_tribe_elder_sac", "target": target, "turn": state.turn})
            on_land_enters(state, target, log)

    if card == "Eternal Witness":
        # ETB: "you may return target card from your graveyard to your hand." Gap
        # 100% ausente ate essa correcao. Heuristica: recupera a carta de maior CMC
        # no cemiterio (o recurso mais valioso a reaver).
        if state.graveyard:
            best = max(state.graveyard, key=lambda c: C(c).mv)
            state.graveyard.remove(best)
            state.hand.append(best)
            state.eternal_witness_returned = True
            log.append({"action": "eternal_witness_return", "card": best, "turn": state.turn})

    if card == "Natural Order":
        # "As an additional cost to cast this spell, sacrifice a green creature.
        # Search your library for a green creature card, put it onto the
        # battlefield." Gap 100% ausente ate essa correcao. can_cast() ja garante
        # que existe uma criatura verde em campo pra sacrificar antes de chegar aqui.
        green_creatures = [c for c in state.battlefield if is_creature(c) and c != card and C(c).g_pips >= 1]
        if green_creatures:
            # Sacrifica a de menor poder (perde o menos possivel). Usa
            # effective_power() (achado real: BASE_POWER bruto ignorava a
            # CDA da Lumra e os 3 anthems de Bear, podendo escolher errado).
            #
            # Achado real 2026-09-21 (mesma rodada do porte de CR 903.9a --
            # mesmo padrao de bug ja achado no Vihaan/Deadly Dispute): o
            # pool nao deprioritizava o proprio comandante -- um jogador
            # racional nunca sacrifica a propria Beorn (motor de anthem +
            # gatilho de combate + escala de Roaming Throne) como custo do
            # Natural Order quando qualquer outra criatura verde real
            # serve, mesmo que ela tecnicamente tenha o menor poder entre
            # as opcoes (raro na pratica -- so' dorks pequenos costumam ser
            # mais fracos que ela -- mas corrigido por principio, Regra #1
            # do CLAUDE.md: nunca decidir que um caso raro "nao vale a
            # pena" corrigir). So' usa o comandante se for genuinamente a
            # UNICA criatura verde em campo (custo e' mandatorio, sem
            # alternativa de nao pagar).
            non_commander_green = [c for c in green_creatures if c != COMMANDER]
            pool = non_commander_green if non_commander_green else green_creatures
            sac_target = min(pool, key=lambda c: effective_power(state, c))
            # `remove_permanent` (nao um remove/append direto) -- se
            # sac_target acabar sendo o proprio comandante (ultimo
            # recurso, ver comentario acima), CR 903.9a exige que ela va'
            # pro cemiterio de verdade antes de representar a escolha do
            # dono de move-la pra zona de comando, nao ficar presa la'.
            remove_permanent(state, sac_target, source="natural_order_sacrifice")
            # Busca a melhor criatura verde disponivel - prioriza os finishers.
            priority_targets = ["Craterhoof Behemoth", "Ghalta, Primal Hunger", "Gigantic Big Bear"]
            fetched = next((t for t in priority_targets if t in state.library), None)
            if not fetched:
                fetched = next((c for c in state.library if is_creature(c) and C(c).g_pips >= 1), None)
            state.natural_order_cast = True
            if fetched:
                state.library.remove(fetched)
                state.battlefield.append(fetched)
                state.natural_order_fetched = fetched
                log.append({"action": "natural_order_fetch", "sacrificed": sac_target,
                             "fetched": fetched, "turn": state.turn})
                on_creature_enters(state, fetched, log)
                if has_tag(fetched, "finisher") or fetched in {"Craterhoof Behemoth", "Ghalta, Primal Hunger"}:
                    state.finishers_resolved.append(fetched)
                    if state.finisher_turn is None and fetched in {"Craterhoof Behemoth", "Ghalta, Primal Hunger", "Unnatural Growth"}:
                        state.finisher_turn = state.turn

    if card == "Lumra, Bellow of the Woods":
        # ETB: "mill four cards, then return all land cards from your graveyard to
        # the battlefield tapped." Gap 100% ausente ate essa correcao. Terrenos
        # retornados disparam landfall normalmente (regra de landfall nao distingue origem).
        milled = state.library[:4]
        state.library = state.library[4:]
        state.graveyard.extend(milled)
        lands_returned = [c for c in milled if is_land(c)]
        for ln in lands_returned:
            state.graveyard.remove(ln)
            state.battlefield.append(ln)
            state.tapped_basics_this_turn += 1  # oraculo real: "onto the battlefield tapped"
            if has_tag(ln, "green_source") or state.has("Yavimaya, Cradle of Growth"):
                state.tapped_green_this_turn += 1
            state.lumra_lands_returned_total += 1
            log.append({"action": "lumra_land_return", "card": ln, "turn": state.turn})
            on_land_enters(state, ln, log)
        log.append({"action": "lumra_mill", "milled": len(milled), "lands_returned": len(lands_returned), "turn": state.turn})

    if card == "Titania's Command":
        # "Choose two -" dos 4 modos reais (exilar cemiterio de um oponente e ganhar
        # vida / buscar ate 2 terrenos tapped / criar 2 Bears 2/2 / por 2 contadores
        # em cada criatura). Premissa explicita: a IA sempre escolhe "buscar 2
        # terrenos" + "criar 2 Bears" - os 2 modos mais consistentemente uteis
        # (rampa + board) que nao dependem de estado do oponente (o modo de exilar
        # cemiterio exigiria inventar o cemiterio de um oponente).
        state.titanias_command_cast = True
        for _ in range(2):
            target = next((c for c in state.library if c == "Forest"), None)
            if target:
                state.library.remove(target)
                state.battlefield.append(target)
                state.tapped_basics_this_turn += 1  # oraculo real: "put them onto the battlefield tapped"
                state.tapped_green_this_turn += 1
                log.append({"action": "titanias_command_land", "card": target, "turn": state.turn})
                on_land_enters(state, target, log)
        make_bear_token(state, log, source="Titania's Command")
        make_bear_token(state, log, source="Titania's Command")

    if card == "Archdruid's Charm":
        # "Choose one -" dos 3 modos reais (tutor criatura/terreno; +1/+1 counter +
        # fight numa criatura do oponente; exilar artefato/encantamento do oponente).
        # So o modo de tutor nao exige alvo do oponente (ver tags acima). Heuristica:
        # busca um terreno (Forest, tapped) se ainda tem menos de 4 fontes verdes em
        # campo (rampa prioritaria no early game), senao busca a melhor criatura verde
        # disponivel pra mao.
        if green_sources(state) < 4:
            target = next((c for c in state.library if c == "Forest"), None)
        else:
            target = None
        if target:
            state.library.remove(target)
            state.battlefield.append(target)
            state.tapped_basics_this_turn += 1  # oraculo real: "put it onto the battlefield tapped if it's a land card"
            state.tapped_green_this_turn += 1
            state.archdruids_charm_mode = "land"
            log.append({"action": "archdruids_charm_land", "card": target, "turn": state.turn})
            on_land_enters(state, target, log)
        else:
            creature = next((c for c in state.library if is_creature(c) and C(c).g_pips >= 1), None)
            if creature:
                state.library.remove(creature)
                state.hand.append(creature)
                state.archdruids_charm_mode = "creature"
                log.append({"action": "archdruids_charm_creature", "card": creature, "turn": state.turn})

    if card == "Springleaf Parade":
        # ETB: "create X 1/1 colorless Shapeshifter creature tokens with changeling"
        # onde X = quanto foi pago pelo {X}. Mesma convencao ja usada nesse arquivo
        # pra mv de cartas com custo {X}: mv=3 ja assume X=1 (custo minimo {G}{G} + X=1).
        # Estatico: "Creature tokens you control have '{T}: Add one mana of any
        # color'" - modelado em total_mana()/green_sources() (vale pra Bear Token
        # tambem, nao so pro proprio token dessa carta).
        state.springleaf_parade_cast = True
        state.battlefield.append("Springleaf Parade Token")
        state.dork_entered_turn["Springleaf Parade Token"] = state.turn
        log.append({"action": "springleaf_parade_token", "turn": state.turn})
        on_creature_enters(state, "Springleaf Parade Token", log)

    if card == "Solemn Simulacrum":
        target = next((c for c in state.library if c == "Forest"), None)
        if target:
            state.library.remove(target)
            state.battlefield.append(target)
            state.tapped_basics_this_turn += 1  # oraculo real: "put that card onto the battlefield tapped"
            state.tapped_green_this_turn += 1
            on_land_enters(state, target, log)

    if card == "Garruk's Uprising":
        # ETB proprio (unico, distinto do gatilho recorrente ja tratado em
        # on_creature_enters pra criaturas que entram DEPOIS dela em campo).
        # Usa effective_power() (achado real: BASE_POWER bruto ignorava a
        # CDA da Lumra e os 3 anthems de Bear).
        if any(effective_power(state, c) >= 4 for c in state.battlefield if is_creature(c) and c != card):
            state.draw(1, source="Garruk's Uprising ETB")

    if card == "Little Bear":
        # ETB: "untap another target creature you control. If that creature is a
        # Bear, put a +1/+1 counter on it." A parte de untap nao tem efeito
        # modelavel nesse sim (sem rastreio de status tapped por criatura) - so a
        # parte de contador e representada, condicionada a existir outro Bear em campo.
        # Little Bear e' ela mesma um Bear (nato) - o proprio ETB dela dobra sob
        # Roaming Throne (achado real 2026-09-14, ver bear_trigger_times()).
        if any(is_bear(state, c) for c in state.battlefield if c != "Little Bear"):
            lb_times = bear_trigger_times(state, "Little Bear")
            if lb_times == 2:
                state.roaming_throne_doublings += 1
            state.counters_on_board += lb_times

    if card == "Shamanic Revelation":
        # Achado real: oraculo literal e' "draw a card for each creature you
        # control" -- sem piso de 1. O `max(1, ...)` dava uma carta de graca
        # mesmo com 0 criaturas em campo (cenario raro mas incorreto).
        creatures = sum(1 for c in state.battlefield if is_creature(c))
        state.draw(creatures, source=card)

    if card == "Return of the Wildspeaker":
        # Achado real 2026-09-01: formula ERRADA ate esta correcao - estava
        # conflada com a de Shamanic Revelation ("draw per creature"). Oraculo
        # real: "Draw cards equal to the greatest power among NON-HUMAN
        # creatures you control" (modo escolhido; o outro modo, +3/+3 ate o
        # fim do turno, e' um buff temporario de combate - fora de escopo,
        # mesma familia de Craterhoof/Unnatural Growth/Goreclaw combate).
        non_human = [c for c in state.battlefield if is_creature(c) and c != card and not is_human(state, c)]
        amount = max((effective_power(state, c) for c in non_human), default=0)
        state.return_of_wildspeaker_cast = True
        state.draw(amount, source=card)

    if card == "Last March of the Ents":
        # "Draw cards equal to the greatest toughness among creatures you control,
        # then put any number of creature cards from hand onto the battlefield."
        # Achado real: usa effective_toughness() (anthems reais de Bear) +
        # counters_on_board (mesma premissa ja usada em greatest_power_in_play:
        # assume que os contadores foram pra maior criatura) em vez do
        # BASE_TOUGHNESS bruto, que ignorava os 2.
        creatures_now = [c for c in state.battlefield if is_creature(c)]
        toughness = (max((effective_toughness(state, c) for c in creatures_now), default=0)
                     + (state.counters_on_board if creatures_now else 0))
        state.draw(toughness, source="Last March of the Ents")
        cheated = [c for c in state.hand if is_creature(c)]
        for c in cheated:
            state.hand.remove(c)
            state.battlefield.append(c)
            log.append({"action": "last_march_free_creature", "card": c, "turn": state.turn})
            on_creature_enters(state, c, log)

    if card != "Genji Glove" and (has_tag(card, "finisher") or card in {"Craterhoof Behemoth", "Ghalta, Primal Hunger"}):
        # Genji Glove nao resolve no cast: precisa ser equipada (Equip {3}, custo separado) e
        # atacar de verdade pra valer como finisher - tratado em main_phase/combat_step.
        state.finishers_resolved.append(card)
        if state.finisher_turn is None and card in {"Craterhoof Behemoth", "Ghalta, Primal Hunger", "Unnatural Growth"}:
            state.finisher_turn = state.turn

    log.append({"action":"cast","card":card,"turn":state.turn})

# =========================================================
# COMBAT (gatilho do Beorn)
# =========================================================

def combat_step(state: GameState, log: List[Dict]):
    # Genji Glove: so entrega o combate extra quando equipada (Equip {3} pago) E existe
    # criatura pra atacar. Independente da Beorn estar em campo ou nao.
    if state.genji_glove_equipped and any(is_creature(c) for c in state.battlefield):
        if "Genji Glove" not in state.finishers_resolved:
            state.finishers_resolved.append("Genji Glove")
            if state.finisher_turn is None:
                state.finisher_turn = state.turn
        log.append({"trigger": "genji_glove_extra_combat", "turn": state.turn})

    # Beorn e do tipo Bear - Roaming Throne (tipo escolhido: Bear) dispara o
    # gatilho de combate dela uma segunda vez completa (converte outra criatura
    # em Urso, recheca 3+ Ursos de novo). Ver references/goldfish-sim-card-rules.md.
    # [2026-10-23, BEORN_TRIGGER_AT_BEGINNING_OF_COMBAT] LEITURA DE CLAUSULA CORRIGIDA: o oraculo real e' "At the beginning of combat on your turn, put a trample counter on up to one
    # target creature you control. It becomes a Bear in addition to its other types. Then if you control three or more Bears, draw two cards." (ruling 2026-06-29: o tipo dura para
    # sempre). E' gatilho de INICIO DE COMBATE, nao "Whenever Beorn attacks": dispara com a Beorn em campo, doente de invocacao ou nao, e mesmo que ela nao ataque; a doenca de invocacao
    # (CR 302.6) so' impede atacar/usar {T}. O comentario antigo ("Whenever Beorn attacks ... ilegal no turno do cast") confundia os dois e custava o 1o gatilho (conversao + compra de 2).
    # Com a chave em False o comportamento e' o de antes (exige can_attack), bit a bit.
    if state.commander_in_play and (BEORN_TRIGGER_AT_BEGINNING_OF_COMBAT or can_attack(state, COMMANDER)):
        times = bear_trigger_times(state, COMMANDER)
        if times == 2:
            state.roaming_throne_doublings += 1
        for _ in range(times):
            # Achado real 2026-09-02 (usuario apontou): "It becomes a Bear
            # in addition to its other types" e' uma mudanca de tipo
            # PERMANENTE (nao "until end of turn") - antes so incrementava
            # um contador abstrato, sem marcar QUAL criatura virou Bear.
            # Isso tinha 2 efeitos reais perdidos: (1) a criatura convertida
            # nunca se beneficiava dos anthems reais (Beorn/Chronicle of
            # Victory/Patchwork Banner, ver effective_power()) nem do
            # escopo maior de qualquer outra sinergia tribal de Bear
            # (Roaming Throne incluso); (2) como is_bear() nunca reconhecia
            # a conversao, a MESMA criatura de maior MV era re-selecionada
            # como alvo todo combate (nunca "gastava" o alvo de verdade).
            # Corrigido com `converted_to_bear` (persistente, checado em
            # is_bear()) - agora cada combate converte uma criatura NOVA.
            creatures_not_bear = [c for c in state.battlefield if is_creature(c) and not is_bear(state, c)]
            if creatures_not_bear:
                target = max(creatures_not_bear, key=lambda c: C(c).mv)
                state.converted_to_bear.add(target)
                state.beorn_combat_triggers += 1
                log.append({"trigger":"Beorn combat","made_bear":target})

            if bears_in_play(state) >= 3:
                state.draw(2, source="Beorn 3+ Bears")
                state.beorn_bear_draws += 1
                log.append({"trigger":"Beorn draw2","bear_count":bears_in_play(state)})

    # Herd Heirloom, habilidade 2: depois do gatilho da Beorn (que pode levar uma criatura a poder >= 4 ao vira-la Urso, +2/+2) e antes do dano.
    try_heirloom_draw(state, log)

    # Ohran Frostfang / Toski, Bearer of Secrets: "Whenever a creature you control
    # deals combat damage to a player, draw a card." Gap 100% ausente ate essa
    # correcao (nao existia nenhum modelo generico de combate/ataque nesse arquivo).
    # Convencao ja usada em outros decks da sessao: toda criatura apta a atacar
    # (sem doenca de invocacao) ataca desimpedida e conecta - esse motor solo-goldfish
    # nao modela bloqueadores do oponente. Se Ohran E Toski estao ambos em campo, o
    # gatilho dispara 2x por criatura atacante (2 fontes independentes do mesmo
    # gatilho, uma pra cada carta).
    # Achado real 2026-09-14: cada fonte dobra SEPARADAMENTE sob Roaming Throne
    # se ELA MESMA ja tiver sido convertida em Urso (Ohran/Toski nao sao Bears
    # natos) - por isso soma bear_trigger_times() por fonte em vez de um
    # multiplicador fixo "2 fontes = x2" (uma pode estar convertida e a outra
    # nao, ver bear_trigger_times()).
    draw_sources_present = [src for src in ("Ohran Frostfang", "Toski, Bearer of Secrets") if state.has(src)]
    if draw_sources_present:
        state.roaming_throne_doublings += sum(1 for src in draw_sources_present if bear_trigger_times(state, src) == 2)
        per_attacker = sum(bear_trigger_times(state, src) for src in draw_sources_present)
        attackers = [c for c in state.battlefield if can_attack(state, c)]
        if attackers:
            amount = len(attackers) * per_attacker
            state.draw(amount, source="Ohran Frostfang/Toski combat damage")
            state.combat_damage_draws += amount
            log.append({"trigger": "combat_damage_draw", "attackers": len(attackers),
                        "sources": len(draw_sources_present), "turn": state.turn})

# =========================================================
# TURN STRUCTURE
# =========================================================

INTERACTION_TAGS = {"removal"}

def try_use_own_interaction(state: GameState, log: List[Dict]):
    """Correcao 2026-08-30 (usuario apontou que eu tinha entendido errado
    o pedido anterior): "era para o goldfish usar a carta de interacao na
    NOSSA mao uma vez a cada tres turnos, seja counterspell ou remocao" -
    nao o oponente removendo NOSSAS permanentes (mecanica anterior,
    apply_opponent_interaction, removida). A cada 3 turnos, se a mao tiver
    uma carta de remocao castavel, ela e conjurada de verdade (via
    cast_spell). Beorn nao tem counterspell (mono-verde). Excluidas do
    pool: criaturas com tag "removal" incidental (Haywire Mite - a
    remocao real dela e uma habilidade ativada separada, nao o cast) e
    "mass_removal" (Ezuri's Predation - efeito simetrico que depende de
    quantas criaturas o OPONENTE controla, zero valor garantido sem
    modelar isso, diferente de "aqui esta um alvo real")."""
    if state.turn % 3 != 0:
        return
    candidates = [c for c in state.hand
                  if (C(c).tags & INTERACTION_TAGS) and not has_tag(c, "mass_removal")
                  and not is_creature(c) and can_cast(state, c)]
    if not candidates:
        return
    candidates.sort(key=lambda c: C(c).mv)
    cast_spell(state, candidates[0], log)
    state.own_interaction_used += 1


def play_turn(state: GameState, turn: int, game_log: List[List[Dict]]):
    state.turn = turn
    state.land_played = False
    state.tapped_lands_this_turn = set()  # terreno tapped do turno anterior destrava agora
    state.tapped_basics_this_turn = 0
    state.mana_spent_this_turn = 0
    state.bonus_mana_this_turn = 0
    state.radagast_discount_available = True
    state.war_room_used_this_turn = False
    state.nykthos_used_this_turn = False
    state.heirloom_tapped_this_turn = False
    state.heirloom_mana_armed = False

    log = [{"turn": turn, "phase": "start", "hand_size": len(state.hand),
            "battlefield_count": len(state.battlefield), "mana_est": total_mana(state)}]

    # Commander e sempre multiplayer (3+ jogadores) - a regra que pula a 1a compra de quem
    # comeca (CR 103.8a) so vale em jogos de 2 jogadores. Aqui sempre compra, mesmo no T1.
    state.draw(1, source="normal")

    arm_heirloom(state)                       # 2026-10-23: para que serve o {T} do Herd Heirloom neste turno (mana de criatura ou compra por dano de combate)
    try_bala_ged_recovery(state, log)
    cast_landfall_payoffs_first(state, log)   # 2026-10-07: payoff de landfall antes do terreno (chave LANDFALL_PAYOFF_FIRST)
    play_land(state, log)
    try_use_own_interaction(state, log)
    main_phase(state, log)
    combat_step(state, log)
    state.cleanup_hand_size()

    if state.has("Forgotten Ancient"):
        # Mesma premissa da Managorger: 2 spells de oponentes por turno em media
        # tambem colocam contador na Forgotten Ancient (gatilho e "a player", nao "you").
        # Mesma fonte do achado 2026-09-14 em on_spell_cast_effects - dobra sob
        # Roaming Throne se convertida em Urso (bear_trigger_times()).
        fa_times2 = bear_trigger_times(state, "Forgotten Ancient")
        if fa_times2 == 2:
            state.roaming_throne_doublings += 1
        state.counters_on_board += 2 * fa_times2

    if state.managorger_in_play:
        # Premissa explicita (nao e dado real): 2 spells de oponentes por turno em media,
        # representando a rodada dos outros jogadores ate o seu proximo turno.
        state.managorger_counters += 2
        if state.turn >= state.managorger_last_turn_alive:
            if "Managorger Hydra" in state.battlefield:
                state.battlefield.remove("Managorger Hydra")
            state.managorger_death_turn = state.turn
            log.append({"action": "managorger_removed", "turn": state.turn,
                        "final_counters": state.managorger_counters})
            state.managorger_in_play = False

    log.append({"turn": turn, "phase": "end", "hand_size": len(state.hand),
                "battlefield_count": len(state.battlefield), "bear_count": bears_in_play(state),
                "spells_cast": state.spells_cast, "beorn_bear_draws": state.beorn_bear_draws})
    game_log.append(log)

# =========================================================
# MODO DE RESILIENCIA (interacao de oponente) — 2026-09-21
# =========================================================
# Porte completo do design FINAL ja' validado nos outros 12 decks desta
# sessao (Megatron/Ur-Dragon/Hei Bai/Edgar Markov/Ulalek/Toph/Prismatic
# Bridge/Maralen/Rat King Verminister/Vihaan/Nekusar/Azula). 7
# categorias padronizadas (removal/attack/discard/wipe/graveyard-wipe/
# graveyard-snipe/counterspell), 1 rolagem "algum wipe acontece" +
# escolha ponderada de 1 TIPO so', gate de atencao por oponente,
# supressao de ataque pos-wipe simetrico.
#
# NAO e' uma reintroducao do `apply_opponent_interaction()` revertido
# em 2026-08-30 (ver checklist-oraculo.md e comentario em GameState) --
# este e' um modo OPCIONAL e completamente separado (`simulate_one_
# with_interaction`), nunca chamado por `simulate_one`/`run_batch`
# padrao.
#
# Ja' nasce com a correcao de CR 903.9a aplicada desde a 1a linha
# (`remove_permanent`, ver docstring) -- mas SEM nenhum efeito
# numerico, ja' que este e' um deck ramp/stompy mono-verde, com ZERO
# cartas "creature dies" (grep confirmado) e ZERO motor de
# aristocrata/sacrificio -- mais proximo do Ur-Dragon/Hei Bai/Ulalek/
# Nekusar/Azula (correcao estrutural).

NUM_OPPONENTS = 3  # premissa declarada (mesa de 4), mesma convencao dos outros 12 decks

INTERACTION_SETUP_TURNS = 2
# Turnos 1-2 sao sempre setup, sem chance de reacao nenhuma -- o
# oponente ainda nao tem motivo/mana pra reagir.


def interaction_chance(state: GameState) -> float:
    """Formula compartilhada de 'chance do oponente reagir esse turno' --
    identica aos outros 12 decks: escala com o impacto do meu proprio
    board (permanentes nao-terreno em campo)."""
    board_impact = sum(1 for c in state.battlefield if not is_land(c))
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
# encantamento) -- design final ja' validado nos outros 12 decks: 1
# rolagem "algum wipe acontece" (soma dos 3 pesos) + SO' DEPOIS escolha
# ponderada de qual TIPO, restrita aos tipos com pelo menos 1 alvo legal
# em campo. Wipe de criatura muito mais comum numa lista real que
# artefato/encantamento.
WIPE_TYPE_WEIGHTS = {
    "creature": BOARD_WIPE_CHANCE_FACTOR,
    "artifact": ARTIFACT_WIPE_CHANCE_FACTOR,
    "enchantment": ENCHANTMENT_WIPE_CHANCE_FACTOR,
}
TOTAL_WIPE_CHANCE_FACTOR = sum(WIPE_TYPE_WEIGHTS.values())

INTERACTION_ENGINE_PRIORITY = [
    "The Great Henge",
    "Roaming Throne",
    "Beast Whisperer",
    "Tireless Tracker",
    "Garruk's Uprising",
    "Ohran Frostfang",
    "Toski, Bearer of Secrets",
    "Chronicle of Victory",
    "Forgotten Ancient",
    "Patchwork Banner",
]
# Lista curada por prioridade (a mais critica primeiro) -- so' cartas
# que sao motor RECORRENTE de valor (draw/anthem/dobra de gatilho
# repetivel), nao corpos grandes isolados. Managorger Hydra fica DE
# FORA de proposito -- ja' tem logica PROPRIA de "removida no turno
# estimado" (`managorger_last_turn_alive`, simulacao deterministica
# pre-existente e separada), somar minha remocao pontual em cima dela
# seria redundante/duplicado. O proprio Beorn fica DE FORA de proposito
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
# Mesmos perfis genericos ja' validados nos outros 12 decks -- sem
# toughness, este arquivo nao modela bloqueio de um oponente de
# verdade. Todo ataque conecta.


def try_smart_opponent_removal(state: GameState) -> Optional[str]:
    """Remocao 'inteligente' -- mira sempre a peca-motor de maior
    prioridade presente em campo (`INTERACTION_ENGINE_PRIORITY`), nunca
    aleatorio."""
    if state.interaction_rng is None or state.turn <= INTERACTION_SETUP_TURNS:
        return None
    present = [n for n in INTERACTION_ENGINE_PRIORITY if state.has(n)]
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
    arquivo nao modela bloqueio de um oponente de verdade, so' gatilhos
    de 'EU ataquei'). Sempre conecta em `state.life`.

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
    """Discard aleatorio -- mesma logica dos outros 12 decks (alvo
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
    comandante->zona de comando). Beorn nunca e' artefato/encantamento
    (Legendary Creature, tags {"commander", "bear"}, confirmado no
    CARD_DB), entao so' e' alvo do wipe de criatura -- exatamente como
    deveria (CR 903.9a: ela genuinamente morre nesse caso, so' depois
    volta pra zona de comando).

    Design de 2 passos (nao 3 rolagens independentes): 1) rola 1x se
    ALGUM wipe acontece esse turno de oponente, chance =
    `interaction_chance() * TOTAL_WIPE_CHANCE_FACTOR`; 2) SO' se isso
    disparar, escolhe qual TIPO de sweeper via escolha ponderada
    (`state.interaction_rng.choices`) restrita aos tipos que tem pelo
    menos 1 alvo legal em campo. Sem nenhum gatilho de morte pra
    disparar neste deck (ver nota estrutural no topo da secao). 'Bear
    Token' (unico token nomeado) e' capturado normalmente pelo
    candidate list de criatura -- ver docstring de `remove_permanent`."""
    if state.interaction_rng is None or state.turn <= INTERACTION_SETUP_TURNS:
        return None
    if state.interaction_rng.random() >= interaction_chance(state) * TOTAL_WIPE_CHANCE_FACTOR:
        return None
    candidates = {
        "creature": [c for c in state.battlefield if is_creature(c)],
        "artifact": [c for c in state.battlefield if is_artifact(c)],
        "enchantment": [c for c in state.battlefield if is_enchantment(c)],
    }
    available = [t for t in candidates if candidates[t]]
    if not available:
        return None
    wipe_type = state.interaction_rng.choices(available, weights=[WIPE_TYPE_WEIGHTS[t] for t in available])[0]
    targets = candidates[wipe_type]
    hit_creature = any(is_creature(c) for c in targets)
    for n in targets:
        remove_permanent(state, n, source=f"opponent_{wipe_type}_wipe")
    if wipe_type == "creature":
        state.smart_wipes_total += 1
        state.smart_wipe_log.append((state.turn, targets))
    elif wipe_type == "artifact":
        state.smart_artifact_wipes_total += 1
        state.smart_artifact_wipe_log.append((state.turn, targets))
    else:
        state.smart_enchantment_wipes_total += 1
        state.smart_enchantment_wipe_log.append((state.turn, targets))
    if hit_creature:
        state.wiped_this_round = True
    return targets


def try_smart_opponent_graveyard_wipe(state: GameState) -> Optional[list]:
    """Graveyard hate, modelo MASS EXILE (Bojuka Bog/Soul-Guide
    Lantern-style) -- dispara NO MAXIMO 1x por partida inteira
    (`state.graveyard_wipe_used`). Relevante de verdade neste deck --
    Eternal Witness/Bala Ged Recovery/Springleaf Parade dependem do
    cemiterio."""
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
    candidates = [c for c in state.graveyard if is_creature(c)]
    if not candidates:
        return None
    if state.interaction_rng.random() >= interaction_chance(state) * GRAVEYARD_SNIPE_CHANCE_FACTOR:
        return None
    target = max(candidates, key=lambda c: C(c).mv)
    state.graveyard.remove(target)
    state.smart_graveyard_snipes_total += 1
    state.smart_graveyard_snipe_log.append((state.turn, target))
    return target


def try_smart_opponent_counter(state: GameState) -> bool:
    """Counterspell -- so' mira a conjuracao do proprio Beorn (mesma
    logica dos outros 12 decks: o motor inteiro do deck depende do
    comandante resolver -- anthem + gatilho de combate + escala de
    Roaming Throne). Chamada de dentro de `main_phase()` (nos 2 pontos
    de cast do comandante -- ver docstring la), nao do loop de
    `simulate_one_with_interaction` -- so' faz sentido no exato momento
    do cast, dentro do MEU turno."""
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


def simulate_one_with_interaction(seed: int, turns: int = 8) -> GameState:
    """Mesmo goldfish de `simulate_one`, mas com `NUM_OPPONENTS` turnos
    de oponente de verdade simulados (`try_smart_opponent_turn`) a cada
    rodada entre os meus turnos. Counterspell (7a categoria) NAO mora
    neste loop -- ver `try_smart_opponent_counter`, chamada de dentro de
    `main_phase()` no exato momento do cast do comandante.

    NUNCA chamado por `run_batch`/`simulate_one` padrao (nem o loop
    aqui, nem o counter dentro de `main_phase` -- ambos ficam inertes
    sem `interaction_rng`). Retorna o `GameState` bruto (nao um dict
    resumido como `simulate_one`), mesma convencao dos outros 12 decks,
    pra inspecao detalhada das metricas de resiliencia."""
    rng = random.Random(seed)
    deck = current_decklist()
    assert len(deck) == 99, f"Mainboard deveria ser 99, deu {len(deck)}"
    rng.shuffle(deck)
    state = GameState(rng=rng, library=deck, interaction_rng=random.Random(seed + 999_999))

    mulligans = 0
    while True:
        state.hand = []
        state.draw(7, source="normal")
        if should_keep(state.hand) or mulligans >= 2:
            break
        mulligans += 1
        state.library.extend(state.hand)
        state.hand = []
        rng.shuffle(state.library)
    mulligan_penalty = max(0, mulligans - 1)
    if mulligan_penalty:
        # London mulligan (CR 103.5): as cartas vao pro FUNDO do grimorio,
        # sem embaralhar depois. CORRIGIDO 2026-09-24: havia um
        # `rng.shuffle(state.library)` aqui que devolvia as cartas do fundo
        # pra posicoes aleatorias (mesmo bug achado no Prismatic Bridge).
        bottoms = choose_bottom(state.hand, mulligan_penalty)
        for c in bottoms:
            state.hand.remove(c)
            state.library.append(c)

    game_log = [[{"seed": seed, "mulligans": mulligans, "starting_hand": list(state.hand)}]]
    for t in range(1, turns + 1):
        play_turn(state, t, game_log)
        state.wiped_this_round = False
        for _ in range(NUM_OPPONENTS):
            try_smart_opponent_turn(state)
    return state


def run_batch_with_interaction(n=2000, turns=8, seed_base=6000000):
    """Batch do modo de resiliencia -- reporta so' as metricas
    relevantes pra 'o motor aguenta perder a peca central?', nao
    duplica o relatorio inteiro do `run_batch` padrao."""
    states = [simulate_one_with_interaction(seed_base + i, turns=turns) for i in range(n)]

    def avg(vals):
        return sum(vals) / len(vals) if vals else 0.0

    print(f"n={n}, seed_base={seed_base}, turns={turns} (MODO RESILIENCIA -- wipe + graveyard hate + "
          f"remocao + ataque + discard aleatorio + counterspell de oponente)")
    print(f"Avg counterspells sofridos (so' mira a conjuracao da Beorn): "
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


# =========================================================
# SIMULATION
# =========================================================

def simulate_one(seed: int, turns: int = 8) -> Dict:
    rng = random.Random(seed)
    deck = current_decklist()
    assert len(deck) == 99, f"Mainboard deveria ser 99, deu {len(deck)}"

    rng.shuffle(deck)
    state = GameState(rng=rng, library=deck)

    mulligans = 0
    while True:
        state.hand = []
        state.draw(7, source="normal")
        if should_keep(state.hand) or mulligans >= 2:
            break
        mulligans += 1
        state.library.extend(state.hand)
        state.hand = []
        rng.shuffle(state.library)

    # Achado real 2026-09-18 (mesma convencao dos goldfishes manuais do
    # usuario no Archidekt): 1o mulligan e' GRATIS, mao final continua
    # com 7 -- so' a partir do 2o entra a punicao real do London Mulligan.
    mulligan_penalty = max(0, mulligans - 1)
    if mulligan_penalty:
        # London mulligan (CR 103.5): as cartas vao pro FUNDO do grimorio,
        # sem embaralhar depois. CORRIGIDO 2026-09-24: havia um
        # `rng.shuffle(state.library)` aqui que devolvia as cartas do fundo
        # pra posicoes aleatorias (mesmo bug achado no Prismatic Bridge).
        bottoms = choose_bottom(state.hand, mulligan_penalty)
        for c in bottoms:
            state.hand.remove(c)
            state.library.append(c)

    game_log = [[{"seed": seed, "mulligans": mulligans, "starting_hand": list(state.hand)}]]

    for t in range(1, turns + 1):
        play_turn(state, t, game_log)

    return {
        "seed": seed,
        "mulligans": mulligans,
        "commander_cast_turn": state.commander_cast_turn,
        "spells_cast": state.spells_cast,
        "extra_draws": state.extra_draws,
        "bear_count_final": bears_in_play(state),
        "beorn_bear_draws": state.beorn_bear_draws,
        "beorn_combat_triggers": state.beorn_combat_triggers,
        "ramp_pieces_in_play": state.ramp_pieces_in_play,
        "removal_cast": state.removal_cast,
        "finishers_resolved": len(state.finishers_resolved),
        "finisher_turn": state.finisher_turn,
        "cards_discarded_to_hand_size": state.cards_discarded_to_hand_size,
        "battlefield_count": len(state.battlefield),
        "hand_size": len(state.hand),
        "lands_played_total": state.lands_played_total,
        "managorger_was_cast": state.managorger_was_cast,
        "managorger_final_counters": state.managorger_counters if state.managorger_was_cast else None,
        "managorger_death_turn": state.managorger_death_turn,
        "counters_on_board_final": state.counters_on_board,
        "germination_practicum_cast": state.germination_practicum_active,
        "genji_glove_cast": state.genji_glove_in_play,
        "genji_glove_equipped": state.genji_glove_equipped,
        "genji_glove_equipped_turn": state.genji_glove_equipped_turn,
        "chameleon_colossus_activations": state.chameleon_colossus_activations,
        "beorns_hospitality_animated": state.beorns_hospitality_animated,
        "roaming_throne_in_play": state.has("Roaming Throne"),
        "roaming_throne_doublings": state.roaming_throne_doublings,
        "combat_damage_draws": state.combat_damage_draws,
        "war_room_draws": state.war_room_draws,
        "nykthos_activations": state.nykthos_activations,
        "natural_order_cast": state.natural_order_cast,
        "natural_order_fetched": state.natural_order_fetched,
        "lumra_lands_returned_total": state.lumra_lands_returned_total,
        "titanias_command_cast": state.titanias_command_cast,
        "archdruids_charm_mode": state.archdruids_charm_mode,
        "eternal_witness_returned": state.eternal_witness_returned,
        "springleaf_parade_cast": state.springleaf_parade_cast,
        "bala_ged_recovery_cast": state.bala_ged_recovery_cast,
        "own_interaction_used": state.own_interaction_used,
        # Achados reais 2026-09-01 (leitura linha-a-linha completa do oraculo):
        "lightning_greaves_equip_count": state.lightning_greaves_equip_count,
        "allosaurus_shepherd_activations": state.allosaurus_shepherd_activations,
        "return_of_wildspeaker_cast": state.return_of_wildspeaker_cast,
        "obscuring_haze_cast_free": state.obscuring_haze_cast_free,
        "payoff_first_casts": state.payoff_first_casts,
        # Herd Heirloom (2026-10-23)
        "heirloom_cast_turn": state.heirloom_cast_turn,
        "heirloom_mana_uses": state.heirloom_mana_uses,
        "heirloom_draw_activations": state.heirloom_draw_activations,
        "heirloom_draws": state.heirloom_draws,
        "heirloom_mana_turns_reserved_for_draw": state.heirloom_mana_turns_reserved_for_draw,
    }

def run_batch(n=500, turns=8, out_jsonl="beorn_v1_runs.jsonl", seed_base=91000):
    results = []
    with open(out_jsonl, "w", encoding="utf-8") as f:
        for i in range(n):
            res = simulate_one(seed=seed_base + i, turns=turns)
            results.append(res)
            f.write(json.dumps(res, ensure_ascii=False) + "\n")

    def avg(key):
        vals = [r[key] for r in results if r[key] is not None]
        return statistics.mean(vals) if vals else 0.0

    cmd_turns = [r["commander_cast_turn"] for r in results if r["commander_cast_turn"] is not None]
    fin_turns = [r["finisher_turn"] for r in results if r["finisher_turn"] is not None]

    print("=== Beorn the Fierce — Goldfish Summary v1 (simulado por Claude) ===")
    print(f"Games: {n} | Turns: {turns} | Multiplayer (compra sempre no T1, CR 103.8a)")
    print()
    print(f"Avg mulligans: {avg('mulligans'):.2f}")
    if cmd_turns:
        print(f"Avg commander cast turn: {statistics.mean(cmd_turns):.2f}")
        print(f"Commander cast by turn 4: {100*sum(1 for t in cmd_turns if t<=4)/n:.1f}%")
        print(f"Commander cast by turn 5: {100*sum(1 for t in cmd_turns if t<=5)/n:.1f}%")
    else:
        print("Commander nunca conjurado na amostra.")
    print()
    print(f"Avg spells cast: {avg('spells_cast'):.2f}")
    print(f"Avg extra draws (gatilhos): {avg('extra_draws'):.2f}")
    print(f"Avg Bear count final: {avg('bear_count_final'):.2f}")
    print(f"Avg Beorn 'draw 2' triggers (3+ Bears): {avg('beorn_bear_draws'):.2f}")
    print(f"Avg Beorn combat triggers (converteu em Bear): {avg('beorn_combat_triggers'):.2f}")
    print(f"Avg ramp pieces em campo: {avg('ramp_pieces_in_play'):.2f}")
    print(f"Avg remocao conjurada: {avg('removal_cast'):.2f}")
    print(f"Avg finishers resolvidos: {avg('finishers_resolved'):.2f}")
    if fin_turns:
        print(f"Avg turno do 1o finisher relevante: {statistics.mean(fin_turns):.2f}")
        print(f"% de jogos com finisher ate T8: {100*len(fin_turns)/n:.1f}%")
    print(f"Avg cartas descartadas por limite de mao: {avg('cards_discarded_to_hand_size'):.2f}")
    print(f"Avg battlefield final: {avg('battlefield_count'):.2f}")

    mg_cast = [r for r in results if r["managorger_was_cast"]]
    if mg_cast:
        mg_counters = [r["managorger_final_counters"] for r in mg_cast]
        mg_deaths = [r["managorger_death_turn"] for r in mg_cast if r["managorger_death_turn"] is not None]
        print()
        print(f"Managorger Hydra conjurada em {100*len(mg_cast)/n:.1f}% dos jogos")
        print(f"  Avg contadores +1/+1 finais (spells seus + 2/turno de oponentes assumido): {statistics.mean(mg_counters):.2f}")
        if mg_deaths:
            print(f"  Removida por remocao (premissa de ~4 turnos vivos) em {100*len(mg_deaths)/len(mg_cast):.1f}% dos jogos em que foi conjurada, turno medio: {statistics.mean(mg_deaths):.2f}")

    gp_cast = [r for r in results if r["germination_practicum_cast"]]
    print()
    print(f"Germination Practicum conjurada em {100*len(gp_cast)/n:.1f}% dos jogos")
    print(f"Avg contadores +1/+1 totais no board (soma de TODAS as fontes: Ayula, Tribute to the World Tree,")
    print(f"  Great Henge, Necklace of Girion, Dancing from Dark to Dawn, Little Bear, Forgotten Ancient,")
    print(f"  Germination Practicum, Beorn's Hospitality, Defiler of Vigor): {avg('counters_on_board_final'):.2f}")

    print()
    no_cast = [r for r in results if r["natural_order_cast"]]
    print(f"Natural Order conjurada em {100*len(no_cast)/n:.1f}% dos jogos")
    if no_cast:
        fetch_counts = Counter(r["natural_order_fetched"] for r in no_cast if r["natural_order_fetched"])
        print(f"  Criaturas buscadas: {dict(fetch_counts)}")

    lumra_games = [r for r in results if r["lumra_lands_returned_total"] > 0]
    if lumra_games:
        lumra_counts = [r["lumra_lands_returned_total"] for r in lumra_games]
        print(f"Lumra: terrenos devolvidos do cemiterio em {100*len(lumra_games)/n:.1f}% dos jogos, "
              f"media de {statistics.mean(lumra_counts):.2f} por jogo em que resolveu")

    tc_cast = [r for r in results if r["titanias_command_cast"]]
    if tc_cast:
        print(f"Titania's Command conjurada em {100*len(tc_cast)/n:.1f}% dos jogos (modos: buscar 2 terrenos + criar 2 Bears)")

    ac_modes = Counter(r["archdruids_charm_mode"] for r in results if r["archdruids_charm_mode"])
    if ac_modes:
        print(f"Archdruid's Charm conjurada: modos escolhidos {dict(ac_modes)}")

    ew_games = [r for r in results if r["eternal_witness_returned"]]
    if ew_games:
        print(f"Eternal Witness devolveu carta do cemiterio em {100*len(ew_games)/n:.1f}% dos jogos")

    sp_cast = [r for r in results if r["springleaf_parade_cast"]]
    if sp_cast:
        print(f"Springleaf Parade conjurada em {100*len(sp_cast)/n:.1f}% dos jogos (cria 1 token Shapeshifter, X=1)")

    cdd_games = [r for r in results if r["combat_damage_draws"] > 0]
    if cdd_games:
        print()
        print(f"Ohran Frostfang/Toski (dano de combate -> compra) ativo em {100*len(cdd_games)/n:.1f}% dos jogos")
        print(f"  Avg cartas compradas via dano de combate: {avg('combat_damage_draws'):.2f}")

    wr_games = [r for r in results if r["war_room_draws"] > 0]
    if wr_games:
        print(f"War Room ativada em {100*len(wr_games)/n:.1f}% dos jogos, avg compras: {avg('war_room_draws'):.2f}")

    ny_games = [r for r in results if r["nykthos_activations"] > 0]
    if ny_games:
        print(f"Nykthos (devocao >= 4) ativada em {100*len(ny_games)/n:.1f}% dos jogos, avg ativacoes: {avg('nykthos_activations'):.2f}")

    gg_cast = [r for r in results if r["genji_glove_cast"]]
    gg_equipped = [r for r in results if r["genji_glove_equipped"]]
    if gg_cast:
        print()
        print(f"Genji Glove conjurada em {100*len(gg_cast)/n:.1f}% dos jogos")
        print(f"  Equipada de fato (Equip {{3}} pago) em {100*len(gg_equipped)/len(gg_cast):.1f}% dos jogos em que foi conjurada")
        if gg_equipped:
            eq_turns = [r["genji_glove_equipped_turn"] for r in gg_equipped]
            print(f"  Avg turno em que equipou: {statistics.mean(eq_turns):.2f}")

    cc_games = [r for r in results if r["chameleon_colossus_activations"] > 0]
    print(f"Chameleon Colossus pump ({{2}}{{G}}{{G}}) ativado em {100*len(cc_games)/n:.1f}% dos jogos, avg {avg('chameleon_colossus_activations'):.2f} ativacoes/partida")
    bh_games = [r for r in results if r["beorns_hospitality_animated"]]
    print(f"Beorn's Hospitality animada (vira criatura Bear) em {100*len(bh_games)/n:.1f}% dos jogos")
    print(f"Avg vezes que usamos nossa propria remocao/interacao (1/3 turnos, premissa corrigida): {avg('own_interaction_used'):.2f}")

    print()
    print("--- Achados 2026-09-01 (leitura linha-a-linha completa do oraculo, pedida pelo usuario) ---")
    lg_games = [r for r in results if r["lightning_greaves_equip_count"] > 0]
    print(f"Lightning Greaves equipada (Equip {{0}}, concede haste) em {100*len(lg_games)/n:.1f}% dos jogos, avg {avg('lightning_greaves_equip_count'):.2f} equips/partida")
    as_games = [r for r in results if r["allosaurus_shepherd_activations"] > 0]
    print(f"Allosaurus Shepherd pump ({{4}}{{G}}{{G}}, 2+ Elfos) ativado em {100*len(as_games)/n:.1f}% dos jogos, avg {avg('allosaurus_shepherd_activations'):.2f} ativacoes/partida")
    rw_games = [r for r in results if r["return_of_wildspeaker_cast"]]
    print(f"Return of the Wildspeaker conjurada em {100*len(rw_games)/n:.1f}% dos jogos (formula corrigida: maior poder entre criaturas nao-Humanas, nao mais contagem de criaturas)")
    oh_games = [r for r in results if r["obscuring_haze_cast_free"]]
    print(f"Obscuring Haze conjurada de graca (comandante em campo) em {100*len(oh_games)/n:.1f}% dos jogos")

    hh_games = [r for r in results if r["heirloom_cast_turn"] is not None]
    if hh_games:
        print()
        print(f"Herd Heirloom conjurado em {100*len(hh_games)/n:.1f}% dos jogos (turno medio {statistics.mean([r['heirloom_cast_turn'] for r in hh_games]):.2f}); "
              f"mana de criatura usado {avg('heirloom_mana_uses'):.2f}x/partida, compra por dano de combate ativada {avg('heirloom_draw_activations'):.2f}x/partida "
              f"({avg('heirloom_draws'):.2f} cartas/partida), {{T}} guardado para a compra em {avg('heirloom_mana_turns_reserved_for_draw'):.2f} turnos/partida")

    print(f"Avg mao final: {avg('hand_size'):.2f}")
    print(f"Avg terrenos jogados: {avg('lands_played_total'):.2f}")

    rt_games = [r for r in results if r["roaming_throne_in_play"]]
    if rt_games:
        print()
        print(f"Roaming Throne em campo em {100*len(rt_games)/n:.1f}% dos jogos (tipo escolhido: Bear)")
        print(f"  Avg gatilhos dobrados por partida (combate da Beorn + ETB da Ayula, achado real 2026-09-01"
              f" -- Ayula tambem e' Bear, seu proprio gatilho dobra igual ao da Beorn): "
              f"{statistics.mean([r['roaming_throne_doublings'] for r in rt_games]):.2f}")

    # Achado real 2026-08-28 (usuario: "acrescente a variavel recursao e
    # interacao a lista de variaveis pra avaliar/medir/registrar em todos
    # os decks"): Beorn foi concluido ANTES da regra das 5 metricas basicas
    # obrigatorias (ramp/draw/interaction/recursion/finisher-lethality)
    # existir - nunca tinha esse bloco resumido, so metricas espalhadas.
    # Adicionado retroativamente aqui.
    print()
    print("--- Metricas basicas (checklist obrigatoria) ---")
    print(f"RAMP: avg pecas de rampa em campo: {avg('ramp_pieces_in_play'):.2f}")
    print(f"DRAW: avg compras extras totais (soma de todos os motores): {avg('extra_draws'):.2f}")
    print(f"INTERACTION: avg remocao conjurada (Beast Within, Song of the Dryads, Ezuri's Predation, "
          f"Haywire Mite, Ram Through (so' no baralho de antes da troca de 2026-10-23) - Archdruid's Charm excluida, nunca remove de verdade nesse motor, so tutora): "
          f"{avg('removal_cast'):.2f}")
    recursion_vals = [(1 if r["eternal_witness_returned"] else 0) + r["lumra_lands_returned_total"]
                       + (1 if r["bala_ged_recovery_cast"] else 0) for r in results]
    print(f"RECURSION: avg cartas recuperadas do cemiterio (Eternal Witness -> mao + Lumra -> campo, "
          f"terrenos + Bala Ged Recovery -> mao): {statistics.mean(recursion_vals):.2f}")
    print(f"FINISHER/LETHALITY: avg finishers resolvidos {avg('finishers_resolved'):.2f}, "
          f"{100*len(fin_turns)/n:.1f}% dos jogos com finisher ate T8"
          + (f", turno medio {statistics.mean(fin_turns):.2f}" if fin_turns else "") + ".")

    print()
    print(f"Logs salvos em: {out_jsonl}")

if __name__ == "__main__":
    run_batch(n=500, turns=8, out_jsonl="/tmp/beorn_v1_runs.jsonl")
