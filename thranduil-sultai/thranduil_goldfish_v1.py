"""
Goldfish simulator - Thranduil, the Elvenking (Sultai B/G/U)
Escrito e executado por Claude, nos mesmos moldes do beorn_goldfish_v1.py.

Metodologia (igual ao script do Beorn):
- Tags de cada carta derivadas do oracle_text real (Scryfall, cache local
  /tmp/scryfall_cache/thranduil_full.json), nao inventadas.
- Modelo de mana: como o deck e tricolor (B/G/U), em vez do modelo mono-verde
  do Beorn (total + fontes verdes), aqui rastreamos total_mana + fontes de
  cada cor separadamente (green_sources/black_sources/blue_sources), com base
  na habilidade real de cada terreno. Simplificacoes: land-tapped-conditions
  (ex: "a menos que controle 2+ terrenos") sao ignoradas, igual ja era feito
  no script do Beorn pra outras condicoes. Command Tower e' fonte das 3
  cores. Reflecting Pool e' dinamica (uniao de cores dos OUTROS terrenos em
  campo, texto real - corrigido 2026-08-28, antes era fixa {B,G,U}). Cavern
  of Souls e' fonte real de qualquer cor, mas so' pra spells de criatura
  Elfo (mesma logica ja aplicada no Ur-Dragon/Edgar Markov pra terrenos
  restritos ao tipo tribal central do deck - corrigido 2026-08-28, antes
  tratada como incolor). Three Tree City continua so' incolor nesta rodada
  (a 2a habilidade dele exigiria uma pool de mana colorida que este arquivo
  nao tem, documentado como decisao de escopo, nao esquecimento).
- Elfos lendarios (15 no deck) disparam o gatilho do proprio Thranduil
  (compra 2, descarta 1) quando entram.
- "Elfos no cemiterio" e rastreado somando os efeitos reais de mill/self-GY
  (Buried Alive, Trystan, Lluwen, Awaken the Honored Dead cap.II, Silvan
  Rally, Tyvar Jubilant Brawler -2, filtragem do Underrealm Lich) - so
  conta cartas de Elfo entre o que foi de fato milhado/descartado, nao
  card por card real (proxy: assume que uma fracao das cartas milhadas
  sao Elfos, proporcional a densidade real de Elfos no deck). CORRECAO
  2026-08-30: "Takenuma channel" estava citado aqui mas NUNCA foi
  implementado de verdade (achado na auditoria completa de oraculo) -
  removido da lista ate ser implementado (ver nota no add() do Takenuma).
- Finishers: os 3 overruns repetiveis (Tyvar the Pummeler, Ezuri Renegade
  Leader, Elvish Warmaster) sao tratados como "finisher ativado" na primeira
  vez que ha mana sobrando pra pagar o custo de ativacao E ha criaturas em
  campo pra se beneficiar. Jarad e Lathril (dreno) sao tratados a parte.
"""

import collections
import copy
import random
import statistics
import json
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set

# =========================================================
# DECKLIST (fonte: lista.md)
# =========================================================

COMMANDER = "Thranduil, the Elvenking"

DECKLIST_TEXT = """
1 Agatha's Soul Cauldron
1 Allosaurus Shepherd
1 Arbor Elf
1 Arcane Signet
1 Arwen, Weaver of Hope
1 Assassin's Trophy
1 Awaken the Honored Dead
1 Beast Whisperer
1 Bloodline Bidding
1 Bloom Tender
1 Breeding Pool
1 Buried Alive
1 Cavern of Souls
1 Champions of the Perfect
1 Command Tower
1 Botanical Sanctum
1 Deadly Rollick
1 Deathbloom Ritualist
1 Devoted Druid
1 Dionus, Elvish Archdruid
1 Eclipsed Realms
1 Edric, Spymaster of Trest
1 Eladamri, Korvecdal
1 Elrond, Moon-Reader
1 Elvenking's Halls
1 Elves of Deep Shadow
1 Elvish Archdruid
1 Elvish Mystic
1 Elvish Warmaster
1 Ezuri, Renegade Leader
1 Fauna Shaman
1 Finale of Devastation
7 Forest
1 Gilt-Leaf Palace
1 Glissa Sunslayer
1 Gwenna, Eyes of Gaea
1 Heroic Intervention
1 High Perfect Morcant
1 Hinterland Harbor
1 Immaculate Magistrate
1 Imperious Perfect
1 Incubation Druid
1 Iron-Shield Elf
1 Island
1 Jarad, Golgari Lich Lord
1 Kindred Dominance
1 Kindred Summons
1 Lathril, Blade of the Elves
1 Lightning Greaves
1 Llanowar Elves
1 Lluwen, Imperfect Naturalist
1 Malakir Rebirth // Malakir Mire
1 Maralen, Fae Ascendant
1 Marwyn, the Nurturer
1 Nurturing Peatland
1 Overgrown Tomb
1 Oversold Cemetery
1 Priest of Titania
1 Prime Speaker Vannifar
1 Raise the Palisade
1 Reflecting Pool
1 Rejuvenating Springs
1 Revitalizing Repast // Old-Growth Grove
1 Rhystic Study
1 Roaming Throne
1 Ruthless Winnower
1 Selfless Safewright
1 Selvala, Heart of the Wilds
1 Sol Ring
4 Swamp
1 Takenuma, Abandoned Mire
1 Thranduil's Company
1 Thranduil, Sindarin Liege // Silvan Rally
1 Three Tree City
1 Trystan's Command
1 Trystan, Callous Cultivator // Trystan, Penitent Culler
1 Tyvar the Bellicose
1 Tyvar, Jubilant Brawler
1 Tyvar, the Pummeler
1 Underground River
1 Underrealm Lich
1 Wastewood Verge
1 Waterlogged Grove
1 Watery Grave
1 Willowrush Verge
1 Wirewood Channeler
1 Wirewood Lodge
1 Yavimaya Coast
1 Yavimaya, Cradle of Growth
1 Zagoth Triome
"""

# =========================================================
# CARD DATABASE (mv, types, tags, g_pips/b_pips/u_pips, color_sources)
# Tags derivadas do oracle_text real (ver comentario no topo do arquivo).
# =========================================================

@dataclass
class Card:
    name: str
    mv: int
    types: Set[str]
    tags: Set[str] = field(default_factory=set)
    colors: Set[str] = field(default_factory=set)          # cor(es) exigidas pra conjurar (pips)
    produces: Set[str] = field(default_factory=set)        # cores que a carta (terreno/dork) produz
    is_legendary_elf: bool = False
    activation_cost: int = 0                                 # custo de ativacao (finishers/engines)
    mill_amount: int = 0                                     # cartas milhadas quando resolve
    power: int = 0                                           # poder impresso (0 = nao rastreado/irrelevante)

CARD_DB: Dict[str, Card] = {}

def add(name, mv, types, tags=None, colors=None, produces=None, legendary_elf=False, activation_cost=0, mill=0, power=0):
    CARD_DB[name] = Card(
        name=name, mv=mv, types=set(types), tags=set(tags or []),
        colors=set(colors or []), produces=set(produces or []),
        is_legendary_elf=legendary_elf, activation_cost=activation_cost, mill_amount=mill, power=power,
    )

# -------- Lands --------
add("Forest", 0, {"Land"}, produces={"G"})
add("Island", 0, {"Land"}, produces={"U"})
add("Swamp", 0, {"Land"}, produces={"B"})
add("Breeding Pool", 0, {"Land"}, produces={"G", "U"})
add("Cavern of Souls", 0, {"Land"}, produces={"B", "G", "U"}, tags={"elf_only_color"})
# Achado real 2026-08-28 (auditoria de checklist de mecanica): o docstring
# original tratava isso como "condicional demais pra modelar", mas a mesma
# situacao no Ur-Dragon (user-standing-rules.md regra #6 adendo) ja
# estabeleceu que, num deck tribal com tipo escolhido obvio (aqui: Elfo,
# tema central do deck), a restricao vira fixacao REAL pra esse
# subconjunto de spells, nao deve ser tratada como incolor. Corrigido:
# tag "elf_only_color", so conta em color_sources() pra spells de
# criatura Elfo (mesma logica ja usada na Cavern do Edgar Markov, tipo
# Vampiro).
add("Command Tower", 0, {"Land"}, produces={"B", "G", "U"})
add("Deathcap Glade", 0, {"Land"}, produces={"B", "G"})  # nao esta mais na lista (saiu p/ Botanical Sanctum), entrada mantida sem uso
add("Botanical Sanctum", 0, {"Land"}, produces={"G", "U"})
add("Hinterland Harbor", 0, {"Land"}, produces={"G", "U"})
add("Eclipsed Realms", 0, {"Land"}, produces={"B", "G", "U"}, tags={"elf_only_color"})
# Achado real 2026-08-30 (auditoria completa de oraculo): "As this land
# enters, choose [tipo]. {T}: Add one mana of any color. Spend this mana
# only to cast a spell of the chosen type or activate an ability of a
# source of the chosen type." Tratada como incolor pura antes - mesma
# classe de erro ja corrigida na Cavern of Souls (Regra 6 adendo). Escolha
# obvia = Elfo (tema central do deck). O texto real tambem cobre "ativar
# habilidade de fonte do tipo escolhido", nao so' spells - simplificacao
# documentada: so' o lado "cast a creature spell" e modelado (mesmo escopo
# ja usado pra Cavern), a cobertura de ativadas fica de fora.
add("Elvenking's Halls", 0, {"Land"}, produces={"G", "U"})
add("Gilt-Leaf Palace", 0, {"Land"}, produces={"B", "G"})
add("Llanowar Wastes", 0, {"Land"}, produces={"B", "G"})
add("Underground River", 0, {"Land"}, produces={"B", "U"})
add("Nurturing Peatland", 0, {"Land"}, produces={"B", "G"})
add("Overgrown Tomb", 0, {"Land"}, produces={"B", "G"})
add("Reflecting Pool", 0, {"Land"}, produces={"B", "G", "U"})
add("Rejuvenating Springs", 0, {"Land"}, produces={"G", "U"})
add("Takenuma, Abandoned Mire", 0, {"Land"}, produces={"B"}, tags={"gy_engine"})
# Achado real 2026-08-30 (auditoria completa de oraculo): "Channel - {3}{B},
# Discard this card: Mill three cards, then return a creature or
# planeswalker card from your graveyard to your hand. Costs {1} less for
# each legendary creature you control." O cabecalho do arquivo CITAVA essa
# habilidade como contabilizada no proxy de mill - mentira, nunca foi
# implementada (corrigido a citacao). Implementado de verdade em
# 2026-09-01 (`try_takenuma_channel()`, chamado antes de `play_land()`):
# so descarta em vez de jogar como terreno quando sobra OUTRO terreno na
# mao nesse turno, pra nao perder o land drop.
add("Three Tree City", 0, {"Land"}, produces=set())
# {T}: Add {C} incondicional (produces vazio == so' o generico de is_land()
# em total_mana(), correto). A 2a habilidade real ("{2},{T}: choose a
# color, add mana of that color equal to creatures of chosen type you
# control" - Elfo, escalavel) fica DE FORA nesta rodada por decisao de
# escopo (achado 2026-08-28, auditoria de checklist): exigiria uma pool de
# mana colorida separada que este arquivo nao tem (ao contrario de outros
# decks desta sessao), fica pra uma rodada dedicada se o usuario quiser.
add("Undergrowth Stadium", 0, {"Land"}, produces={"B", "G"})
add("Wastewood Verge", 0, {"Land"}, produces={"B", "G"})
add("Waterlogged Grove", 0, {"Land"}, produces={"G", "U"})
add("Watery Grave", 0, {"Land"}, produces={"B", "U"})
add("Willowrush Verge", 0, {"Land"}, produces={"G", "U"})
add("Wirewood Lodge", 0, {"Land"}, produces=set())
add("Yavimaya Coast", 0, {"Land"}, produces={"G", "U"})
add("Yavimaya, Cradle of Growth", 0, {"Land"}, produces={"G"})
add("Zagoth Triome", 0, {"Land"}, produces={"B", "G", "U"})
# MDFCs com verso terreno - tratados como terreno (simplificacao: sempre jogados como land)
add("Malakir Rebirth // Malakir Mire", 0, {"Land"}, produces={"B"})
add("Revitalizing Repast // Old-Growth Grove", 0, {"Land"}, produces={"B", "G"})  # achado real 2026-08-28: faltava o modo B ("{T}: Add {B} or {G}")

# -------- Ramp / mana dorks --------
add("Sol Ring", 1, {"Artifact"}, tags={"ramp"})
add("Elvish Mystic", 1, {"Creature"}, tags={"ramp", "elf"}, colors={"G"}, produces={"G"})
add("Llanowar Elves", 1, {"Creature"}, tags={"ramp", "elf"}, colors={"G"}, produces={"G"})
add("Arbor Elf", 1, {"Creature"}, tags={"ramp", "elf"}, colors={"G"}, produces={"G"})
add("Elves of Deep Shadow", 1, {"Creature"}, tags={"ramp", "elf"}, colors={"G"}, produces={"B"})
add("Bloom Tender", 2, {"Creature"}, tags={"ramp", "elf"}, colors={"G"}, produces={"B", "G", "U"})
add("Incubation Druid", 2, {"Creature"}, tags={"ramp", "elf"}, colors={"G"}, produces={"B", "G", "U"})
add("Priest of Titania", 2, {"Creature"}, tags={"ramp", "elf", "elf_scaling"}, colors={"G"}, produces={"G"})
add("Elvish Archdruid", 3, {"Creature"}, tags={"ramp", "elf", "elf_scaling", "anthem"}, colors={"G"}, produces={"G"})
add("Wirewood Channeler", 4, {"Creature"}, tags={"ramp", "elf", "elf_scaling"}, colors={"G"}, produces={"B", "G", "U"})
add("Marwyn, the Nurturer", 3, {"Creature"}, tags={"ramp", "elf", "power_scaling"}, colors={"G"}, produces={"G"}, legendary_elf=True)
add("Selvala, Heart of the Wilds", 3, {"Creature"}, tags={"ramp", "elf", "power_scaling", "draw_conditional"}, colors={"G"}, produces={"B", "G", "U"}, legendary_elf=True)
add("Deathbloom Ritualist", 5, {"Creature"}, tags={"ramp", "elf", "gy_scaling"}, colors={"B", "G"}, produces={"B", "G", "U"})
add("Gwenna, Eyes of Gaea", 3, {"Creature"}, tags={"ramp", "elf"}, colors={"G"}, produces={"B", "G", "U"}, legendary_elf=True)

# -------- Card draw --------
# Rhystic Study: dispara com spells de OPONENTES - premissa explicita, ver ativa_rhystic_study().
add("Rhystic Study", 3, {"Enchantment"}, tags={"draw_engine", "opponent_dependent"}, colors={"U"})
# Beast Whisperer / Champions of the Perfect: "whenever you cast a creature spell, draw a card" -
# rigoroso, sem premissa, ver cast_spell().
add("Beast Whisperer", 4, {"Creature"}, tags={"draw_engine", "creature_draw_engine", "elf"}, colors={"G"})
add("Champions of the Perfect", 4, {"Creature"}, tags={"draw_engine", "creature_draw_engine", "elf"}, colors={"G"})
# Edric: "whenever a creature deals combat damage to a player, its controller may draw" - via combat_step().
add("Edric, Spymaster of Trest", 3, {"Creature"}, tags={"draw_engine", "combat_damage_draw", "elf"}, colors={"G", "U"}, legendary_elf=True)
add("Elrond, Moon-Reader", 3, {"Creature"}, tags={"draw_engine", "elf"}, colors={"U"}, legendary_elf=True)
# Achado real 2026-08-30 (auditoria completa de oraculo): so' a triggered
# "whenever you activate an ability of a creature, draw a card" esta
# modelada (via _elrond_ability_activated). A segunda habilidade real,
# "{5}{U}{U}: Exile up to two other target nonland permanents you control.
# Return those cards to the battlefield under their owner's control at the
# beginning of the next end step", NAO esta implementada - decisao de
# escopo documentada: reproduziria re-disparar ETBs de outras cartas (um
# flicker de verdade), exigiria uma segunda passada pela logica de
# _apply_etb/_creature_cast_engines_trigger no fim do turno, mudanca
# estrutural maior que o resto das correcoes desta rodada, fica pra uma
# rodada dedicada.
add("Harmonized Crescendo", 6, {"Instant"}, tags={"draw_burst"}, colors={"U"})
# Underrealm Lich: substitui TODAS as suas compras por "olhe 3, 1 pra mao, 2 pro cemiterio" - ver GameState.draw().
add("Underrealm Lich", 5, {"Creature"}, tags={"draw_filter", "elf", "gy_fill_passive"}, colors={"B", "G"})
add("Elf Warrior Token", 0, {"Creature"}, tags={"elf", "token"})  # token gerado por Lathril em combate

# -------- Removal --------
add("Assassin's Trophy", 2, {"Instant"}, tags={"removal"}, colors={"B", "G"})
add("Awaken the Honored Dead", 3, {"Enchantment"}, tags={"removal", "gy_fill", "recursion"}, colors={"B", "G", "U"}, mill=3)
# Achado real 2026-08-30 (auditoria completa de oraculo), Saga de 3
# capitulos: I - destroy nonland permanent (opponent_dependent, N/A sem
# oponente real); II - mill three cards (ja coberto por mill=3 generico);
# III - "You may discard a card. When you do, return target creature or
# land card from your graveyard to your hand" - RECURSAO REAL, nunca
# implementada. Simplificacao documentada: os 3 capitulos de verdade
# resolvem em upkeeps separados (3 dos SEUS turnos), este simulador
# comprime tudo pro momento do cast (mesmo nivel de simplificacao ja usado
# noutros efeitos "instantaneos" deste arquivo) - ver _apply_etb.
add("Trystan's Command", 6, {"Sorcery"}, tags={"modal_command", "recursion"}, colors={"B", "G"})
# Achado real 2026-08-30 (auditoria completa de oraculo): "Choose two -
# create a token copy of target Elf you control / return one or two target
# permanent cards from your graveyard to your hand / destroy target
# creature or enchantment / creatures target player controls get +3/+3 and
# untap them." So tinha a tag generica "removal" (1 dos 4 modos, sem alvo
# real em goldfish solo). Modos "destroy"/"+3/+3 pra oponente" ficam de
# fora (sem oponente real); implementados os 2 modos com valor real e
# quantificavel no goldfish solo: copiar Elfo + recursao de permanentes da
# GY (ver _apply_etb).
add("Ruthless Winnower", 5, {"Creature"}, tags={"removal_repeatable", "elf"}, colors={"B"})
add("Kindred Dominance", 7, {"Sorcery"}, tags={"wipe_asymmetric"}, colors={"B"})
add("Raise the Palisade", 5, {"Sorcery"}, tags={"bounce_asymmetric"}, colors={"U"})
# Adicionadas na troca pedida pelo usuario (ver auditoria.md) - cobrem lacunas reais
# confirmadas pela auditoria: nenhuma remocao dedicada de artefato ou encantamento.
add("Deadly Rollick", 4, {"Instant"}, tags={"removal", "removal_exile"}, colors={"B"})  # custo real {3}{B}=MV4; free-cast-com-comandante agora dinamico de verdade via effective_mv() (achado real 2026-09-01, ver comentario la)
add("Putrefy", 2, {"Instant"}, tags={"removal", "removal_artifact"}, colors={"B", "G"})
add("Feed the Swarm", 2, {"Instant"}, tags={"removal", "removal_enchantment"}, colors={"B"})
# Candidatas a adicao avaliadas depois - ver thranduil_synergy_matrix.py --with-candidates
add("Devoted Druid", 2, {"Creature"}, tags={"ramp", "elf"}, colors={"G"}, produces={"G"})
# Oraculo real (Scryfall): "{T}: Add {G}. Put a -1/-1 counter on this
# creature: Untap this creature." O {T}: Add {G} normal ja e' modelado via
# tag "ramp". A 2a linha (burst de 1 G extra, sacrificando o dork - 1/1
# base, um -1/-1 counter mata) implementada em try_devoted_druid_burst()
# (pedido explicito do usuario 2026-08-30, "efeito de todas as criaturas
# implementado") - so ativa quando destrava uma carta da mao que esta
# exatamente 1 mana curta.
add("Formidable Speaker", 3, {"Creature"}, tags={"tutor", "gy_fill", "elf"}, colors={"G"})
add("Arcane Signet", 2, {"Artifact"}, tags={"ramp"}, produces={"B", "G", "U"})
add("Imperious Perfect", 3, {"Creature"}, tags={"anthem", "token_maker", "elf"}, colors={"G"})

# -------- Protecao --------
add("Heroic Intervention", 2, {"Instant"}, tags={"protection"}, colors={"G"})
add("Lightning Greaves", 2, {"Artifact"}, tags={"protection"})
add("Iron-Shield Elf", 2, {"Creature"}, tags={"protection", "elf"}, colors={"B"})
add("Selfless Safewright", 5, {"Creature"}, tags={"protection", "elf"}, colors={"G"})

# -------- Tutores --------
add("Fauna Shaman", 2, {"Creature"}, tags={"tutor", "elf"}, colors={"G"})
add("Buried Alive", 3, {"Sorcery"}, tags={"tutor_gy", "gy_fill"}, colors={"B"}, mill=3)
add("Finale of Devastation", 2, {"Sorcery"}, tags={"tutor", "finisher_xspell"}, colors={"G"})  # custo real e X+GG, X variavel
add("Prime Speaker Vannifar", 3, {"Creature"}, tags={"tutor", "sac_outlet", "elf"}, colors={"G", "U"}, legendary_elf=True)
add("Eladamri, Korvecdal", 3, {"Creature"}, tags={"tutor_passive", "elf"}, colors={"G"}, legendary_elf=True)

# -------- Geradores de token de Elfo --------
add("Elvish Warmaster", 2, {"Creature"}, tags={"token_maker", "elf", "finisher_repeatable"}, colors={"G"}, activation_cost=7)
add("Lys Alana Huntmaster", 4, {"Creature"}, tags={"token_maker", "elf"}, colors={"G"})
add("Lathril, Blade of the Elves", 4, {"Creature"}, tags={"token_maker", "elf", "finisher_drain"}, colors={"B", "G"}, legendary_elf=True, activation_cost=0)
add("Thranduil, Sindarin Liege // Silvan Rally", 4, {"Creature"}, tags={"token_maker", "elf", "anthem", "gy_fill"}, colors={"G", "U"}, legendary_elf=True, mill=4)

# -------- Finishers (overruns repetiveis + drenos) --------
add("Tyvar, the Pummeler", 3, {"Creature"}, tags={"elf", "finisher_repeatable", "self_protect"}, colors={"G"}, legendary_elf=True, activation_cost=5)
add("Ezuri, Renegade Leader", 3, {"Creature"}, tags={"elf", "finisher_repeatable"}, colors={"G"}, legendary_elf=True, activation_cost=5)
add("Jarad, Golgari Lich Lord", 4, {"Creature"}, tags={"elf", "finisher_drain", "sac_outlet"}, colors={"B", "G"}, legendary_elf=True, activation_cost=3)
# BUG GRAVE corrigido 2026-09-14 (leitura linha-a-linha, mesma classe de
# bug ja corrigida pra Immaculate Magistrate em 2026-08-30, "tag de mana
# aplicada numa carta sem habilidade de mana nenhuma"): Jarad tinha a tag
# "gy_scaling" -- usada por total_mana() pra dar mana a Deathbloom
# Ritualist -- mas o oraculo real de Jarad ("Jarad gets +1/+1 for each
# creature card in your graveyard. {1}{B}{G}, Sacrifice another creature:
# ... . Sacrifice a Swamp and a Forest: Return this card...") NAO TEM
# NENHUMA habilidade de mana. Jarad estava gerando mana fantasma (ate
# len(graveyard)//3) todo turno em que ficava em campo, so por ter essa
# tag errada. Tag removida; o "+1/+1 for each creature card in your
# graveyard" (CDA real) implementado via effective_power() abaixo, usado
# nos gatilhos de Gwenna/Selvala que leem poder de criatura.
add("Tyvar the Bellicose", 4, {"Creature"}, tags={"elf", "anthem_combat", "counter_engine"}, colors={"B", "G"}, legendary_elf=True)
add("Tyvar, Jubilant Brawler", 3, {"Planeswalker"}, tags={"gy_fill", "recursion"}, colors={"B", "G"})
add("Kindred Summons", 7, {"Instant"}, tags={"finisher_burst", "reinforcement"}, colors={"G"})
add("Bloodline Bidding", 8, {"Sorcery"}, tags={"finisher_burst", "reanimation_mass", "gy_payoff"}, colors={"B"})

# -------- Anthems / engines de contador --------
add("Dionus, Elvish Archdruid", 4, {"Creature"}, tags={"elf", "counter_engine"}, colors={"G"}, legendary_elf=True)
add("Arwen, Weaver of Hope", 3, {"Creature"}, tags={"elf", "counter_engine"}, colors={"G"}, legendary_elf=True)
add("Immaculate Magistrate", 4, {"Creature"}, tags={"elf", "counter_engine"}, colors={"G"})
# BUG GRAVE corrigido 2026-08-30 (auditoria completa de oraculo): estava
# marcada "elf_scaling", a MESMA tag usada por Priest of Titania/Elvish
# Archdruid/Wirewood Channeler pra escalar mana mining com contagem de
# Elfos - mas o oraculo real da Immaculate Magistrate ("{T}: Put a +1/+1
# counter on target creature for each Elf you control") NAO produz mana
# nenhuma. total_mana() tratava QUALQUER carta com essa tag como fonte de
# mana igual aos dorks reais - Immaculate Magistrate estava inflando o
# mana disponivel todo turno em que resolvia, sem nunca ter essa
# habilidade de verdade. Tag removida; habilidade real implementada em
# try_immaculate_magistrate() (ver main_phase).
add("High Perfect Morcant", 4, {"Creature"}, tags={"elf", "opponent_disruption"}, colors={"B", "G"}, legendary_elf=True)
add("Glissa Sunslayer", 3, {"Creature"}, tags={"elf", "removal_combat", "draw_conditional"}, colors={"B", "G"}, legendary_elf=True)
add("Maralen, Fae Ascendant", 5, {"Creature"}, tags={"elf", "disruption", "free_cast_engine"}, colors={"B", "G", "U"}, legendary_elf=True)

# -------- GY fill (elfos no cemiterio) --------
add("Lluwen, Imperfect Naturalist", 2, {"Creature"}, tags={"elf", "gy_fill"}, colors={"B", "G"}, mill=4, legendary_elf=True)
add("Trystan, Callous Cultivator // Trystan, Penitent Culler", 3, {"Creature"}, tags={"elf", "gy_fill"}, colors=set(), mill=3, legendary_elf=True)
add("Oversold Cemetery", 2, {"Enchantment"}, tags={"recursion"}, colors={"B"})  # 4+ CRIATURAS na GY, sem exigir Elfo

# -------- Diversos / suporte --------
add("Agatha's Soul Cauldron", 2, {"Artifact"}, tags={"gy_hate"})  # exila carta de QUALQUER cemiterio, nao so o seu
add("Allosaurus Shepherd", 1, {"Creature"}, tags={"elf", "protection_counterspell", "finisher_repeatable"}, colors={"G"}, activation_cost=6)
# Achado real 2026-08-30 (auditoria completa de oraculo): so' a estatica de
# protecao contra counterspell estava modelada. "{4}{G}{G}: Until end of
# turn, each Elf creature you control has base power and toughness 5/5 and
# becomes a Dinosaur in addition to its other creature types" nunca tinha
# sido registrada - e' um overrun real (mesma familia de Tyvar the
# Pummeler/Ezuri/Elvish Warmaster), agora tratada como finisher_repeatable,
# custo 6 ({4}{G}{G}).
add("Eclipsed Elf", 3, {"Creature"}, tags={"elf", "card_selection"}, colors={"B", "G"})
add("Roaming Throne", 4, {"Creature"}, tags={"trigger_doubler", "elf"})  # "is the chosen type in addition to its other types" - premissa Elf, entao ela mesma vira Elfo
add("Urza's Incubator", 3, {"Artifact"}, tags={"cost_reducer"})
add("Thranduil's Company", 4, {"Creature"}, tags={"elf", "land_ramp", "counter_engine"}, colors={"G", "U"})

# -------- Comandante --------
add(COMMANDER, 5, {"Creature"}, tags={"elf"}, colors={"B", "G", "U"}, legendary_elf=True)

# -------- Poder impresso (via cache do Scryfall) --------
# Populado automaticamente pra todas as criaturas, em vez de editar cada add()
# uma por uma - usado por Selvala (maior poder em campo) e Gwenna (poder >=5).
import json as _json
try:
    _oracle_cache = _json.load(open("/tmp/scryfall_cache/thranduil_full.json"))
except FileNotFoundError:
    _oracle_cache = {}

for _name, _card in CARD_DB.items():
    if "Creature" not in _card.types:
        continue
    _o = _oracle_cache.get(_name) or _oracle_cache.get(_name.split(" // ")[0])
    if not _o:
        continue
    _p = _o.get("power")
    if _p is None and "card_faces" in _o:
        _p = _o["card_faces"][0].get("power")
    try:
        _card.power = int(_p)
    except (TypeError, ValueError):
        pass  # poder variavel (ex: "*") ou nao numerico - fica 0

DENSITY_ELF = 15 / 91  # ~15 elfos lendarios + varios outros elfos nao-lendarios entre as 91 nao-terrenos; usado so como proxy de "chance de milhar um elfo"

# Premissas explicitas pra Rhystic Study (carta depende de spells de OPONENTES, que um goldfish solo
# nao tem como observar de verdade - mesma limitacao estrutural do Managorger Hydra no Beorn):
ASSUMED_EDRIC_LIFESPAN_TURNS_MEAN = 2  # validada por voce - Edric sobrevive em media 2 dos seus turnos antes de ser removido (randint(1,3))

def C(name: str) -> Card:
    return CARD_DB[name]

def parse_decklist(text: str) -> List[str]:
    cards = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split(" ", 1)
        qty = int(parts[0])
        name = parts[1]
        cards.extend([name] * qty)
    return cards

def is_land(card: str) -> bool:
    return "Land" in C(card).types

def is_creature(card: str) -> bool:
    return "Creature" in C(card).types

def is_spell(card: str) -> bool:
    return not is_land(card)

def is_artifact(card: str) -> bool:
    return "Artifact" in C(card).types

def is_enchantment(card: str) -> bool:
    return "Enchantment" in C(card).types

def has_tag(card: str, tag: str) -> bool:
    return tag in C(card).tags

def is_elf(card: str) -> bool:
    return has_tag(card, "elf") or card == COMMANDER

def is_elf_card(card: str) -> bool:
    """Achado real 2026-09-14 (mesma classe de bug encontrada e corrigida
    hoje no Beorn/Edgar Markov/Ur-Dragon/Ulalek pra Roaming Throne):
    is_elf() reconhece Roaming Throne como Elfo porque "as this creature
    enters, choose a creature type" e' um efeito de ETB - correto pra
    checagens de BATALHA, mas ERRADO fora dela: uma carta na mao/cemiterio
    ainda nao resolveu, ainda nao escolheu tipo nenhum (nao e' Changeling,
    que valeria em qualquer zona). Usado nos pontos reais que exigem "an
    Elf CARD" fora do campo (custo adicional de Champions of the Perfect,
    revelar Elfo pro Gilt-Leaf Palace nao entrar tapped)."""
    return is_elf(card) and card != "Roaming Throne"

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
    lands_played_this_turn: int = 0  # Thranduil's Company permite um 2o land drop condicional
    payoff_first_casts: int = 0      # correcao de 2026-10-07 (LANDFALL_PAYOFF_FIRST): vezes em que um payoff de landfall foi conjurado ANTES do terreno do turno
    tapped_lands_this_turn: Set[str] = field(default_factory=set)  # terrenos que entraram tapped ESTE turno - achado real 2026-08-30, nunca modelado (Regra 12)
    tapped_land_first_plays_total: int = 0   # correcao de 2026-10-05: vezes em que T1/T2 jogou o terreno virado primeiro
    tapped_land_skipped_for_play_total: int = 0   # ... e vezes em que o ensaio mostrou que isso custaria uma jogada e jogou o desvirado
    creature_cast_turn: Dict[str, int] = field(default_factory=dict)  # doenca de invocacao pros mana dorks
    max_hand_size: int = 7

    commander_in_play: bool = False
    commander_cast_turn: Optional[int] = None
    commander_cast_count: int = 0  # CR 903.8 (taxa de comandante), ver effective_mv

    spells_cast: int = 0
    extra_draws: int = 0
    lands_played_total: int = 0

    ramp_pieces_in_play: int = 0
    removal_cast: int = 0
    cards_discarded_to_hand_size: int = 0

    thranduil_legendary_elf_triggers: int = 0
    elves_milled_to_gy: int = 0          # proxy: fracao de cartas milhadas que seriam Elfos
    cards_milled_total: int = 0

    trystan_transformed: bool = False    # False = Callous Cultivator (frente), True = Penitent Culler (verso)
    trystan_transforms_total: int = 0
    trystan_lifegain_events: int = 0
    trystan_drain_events: int = 0

    finishers_activated: List[str] = field(default_factory=list)
    finisher_turn: Optional[int] = None

    # Engines de draw (ver comentario no topo do arquivo sobre cada uma)
    creature_engine_draws: int = 0          # Beast Whisperer / Champions of the Perfect
    combat_damage_draws: int = 0            # Edric, Spymaster of Trest
    lathril_tokens_created: int = 0         # tokens de Elfo via dano de combate do Lathril
    rhystic_study_opportunities: int = 0
    rhystic_study_draws: int = 0
    rhystic_study_denied: int = 0

    # Edric: alvo obvio de remocao assim que o motor liga - premissa explicita
    # (pedida por voce): sobrevive em media 2 dos seus turnos antes de ser removido.
    edric_was_cast: bool = False
    edric_in_play: bool = False
    edric_last_turn_alive: Optional[int] = None
    edric_death_turn: Optional[int] = None

    # Teto real de mana por turno (corrige a mesma limitacao ja corrigida no Beorn:
    # antes, cada carta era checada contra total_mana() de forma independente, sem
    # descontar o que ja tinha sido gasto no mesmo turno).
    mana_spent_this_turn: int = 0

    # Color screw de azul: quantos turnos o jogador tinha mana total suficiente pra
    # conjurar o comandante (5) mas nao tinha nenhuma fonte de U disponivel.
    blue_screw_turns: int = 0
    first_blue_screw_turn: Optional[int] = None

    # Roaming Throne: "If a triggered ability of another creature you control of
    # the chosen type triggers, it triggers an additional time." Premissa: sempre
    # escolhe Elf (unica escolha sensata nesse deck). So dobra habilidades
    # GATILHADAS ("Whenever"/"At the beginning of"/"When ... enters") - NUNCA
    # habilidades ativadas ({custo}: efeito), de nenhuma carta (Selvala, Marwyn,
    # Elrond etc tem as duas; so a gatilhada dobra).
    roaming_throne_doublings: int = 0

    def roaming_throne_active(self) -> bool:
        return self.has("Roaming Throne")

    # -------- Elfos com gatilho proprio implementados a pedido do usuario --------
    # (todos exceto Selfless Safewright - dobrar hexproof/indestructible nao muda nada)
    marwyn_counters: int = 0                  # Marwyn: outro Elfo entra -> +1/+1 nela
    landfall_elf_tokens: int = 0              # Thranduil, Sindarin Liege: landfall -> token Elfo 1/1
    thranduils_company_counters: int = 0      # Thranduil's Company: landfall -> 2 contadores +1/+1
    imperious_perfect_tokens: int = 0         # Imperious Perfect: {G},{T} -> token Elfo 1/1
    selvala_draws: int = 0                    # Selvala: criatura entra com maior poder -> compra
    elrond_draws: int = 0                     # Elrond: ativa habilidade de criatura -> compra (1x/turno)
    elrond_triggered_this_turn: bool = False
    elvish_warmaster_tokens: int = 0          # Elvish Warmaster: 1+ Elfo entra -> token (1x/turno)
    elvish_warmaster_triggered_this_turn: bool = False
    glissa_draws: int = 0                     # Glissa: dano de combate -> modo "compre 1, perca 1 vida" (unico modo com efeito numerico sem oponente real)
    gwenna_counters: int = 0                  # Gwenna: conjura criatura poder>=5 -> contador+destapa
    high_perfect_morcant_triggers: int = 0    # blight no oponente - sem consequencia numerica no goldfish solo
    maralen_triggers: int = 0                 # exila biblioteca do oponente - sem consequencia numerica
    ruthless_winnower_self_sacs: int = 0      # sacrifica seu proprio nao-Elfo no upkeep - dobrar isso e RUIM pra voce
    tyvar_bellicose_triggers: int = 0         # deathtouch em combate - sem consequencia numerica (sem bloqueadores modelados)
    oversold_cemetery_returns: int = 0        # Oversold Cemetery: upkeep, 4+ criaturas na GY -> devolve 1 pra mao
    tyvar_jubilant_reanimations: int = 0      # Tyvar, Jubilant Brawler -2: mill 3, devolve criatura mv<=2 da GY pro campo
    agathas_cauldron_counters: int = 0        # Agatha's Soul Cauldron {T}: exila criatura da GY -> +1/+1 num alvo
    thranduil_gy_ability_borrows: int = 0     # Thranduil comandante: "has all activated abilities of all Elf cards in your graveyard"
    immaculate_magistrate_counters: int = 0   # Immaculate Magistrate {T}: +1/+1 num alvo por Elfo controlado
    trystans_command_copy_tokens: int = 0     # Trystan's Command modo 1: token copia de Elfo nao-lendario
    trystans_command_gy_returns: int = 0      # Trystan's Command modo 2: ate 2 permanentes da GY pra mao
    awaken_honored_dead_returns: int = 0      # Awaken the Honored Dead capitulo III: descarta 1, devolve criatura/terreno da GY
    fauna_shaman_tutors: int = 0              # Fauna Shaman: descarta criatura, tutora criatura da biblioteca pra mao
    vannifar_evolves: int = 0                 # Prime Speaker Vannifar: sacrifica criatura, tutora outra (mv+1) pro campo
    eladamri_free_creatures: int = 0          # Eladamri: revela criatura da mao, poe em campo de graca
    devoted_druid_bursts: int = 0             # Devoted Druid: sacrifica-se (via -1/-1) por 1 G extra no turno
    elrond_flickers: int = 0                  # Elrond {5}{U}{U}: flicker de ate 2 permanentes, re-dispara ETB
    eladamri_library_top_casts: int = 0       # Eladamri: conjurou criatura do topo da biblioteca (estatica passiva)
    own_interaction_used: int = 0             # nossa carta de remocao/interacao usada, premissa fixa 1/3 turnos
    eclipsed_elf_hits: int = 0                # Eclipsed Elf ETB: look 4, reveal Elf/Swamp/Forest -> mao
    harmonized_crescendo_draws: int = 0       # Harmonized Crescendo: compra 1 por permanente Elfo controlado
    kindred_dominance_cast: int = 0           # Kindred Dominance: conjuravel, sem destruir o proprio board (Regra 1)
    raise_the_palisade_cast: int = 0          # Raise the Palisade: conjuravel, sem devolver o proprio board (Regra 1)
    takenuma_channel_activations: int = 0     # Takenuma Channel: mill 3 + devolve criatura/planeswalker

    # Achados reais 2026-09-14 (leitura linha-a-linha desta rodada, ver checklist-oraculo.md)
    lightning_greaves_equipped_to: Optional[str] = None  # alvo atual do Equip {0} (bypassa doenca de invocacao)
    lightning_greaves_haste_grants: int = 0               # quantas vezes o haste destravou uma habilidade no mesmo turno
    wirewood_lodge_untaps: int = 0            # Wirewood Lodge {G},{T}: untap Elf -> reativa 1 habilidade extra/turno
    tyvar_bellicose_mana_counters: int = 0    # Tyvar the Bellicose 2a habilidade: +1/+1 por mana produzida por criatura, 1x/turno
    champions_of_the_perfect_costs_paid: int = 0  # custo adicional real ("behold an Elf and exile it") pago de verdade
    horizon_land_draws: int = 0               # Nurturing Peatland/Waterlogged Grove: {1},{T},sacrifice -> draw a card

    # Achado real durante o porte do modo de resiliencia (2026-09-21): este
    # arquivo nunca rastreou a propria vida -- mesmo achado ja documentado
    # no Azula/Beorn nesta sessao. Campo adicionado so' pra suportar a
    # categoria "ataque de oponente" do modo de resiliencia, mesma
    # convencao (`life: int = 40`) ja' usada nos outros decks -- nada mais
    # no arquivo le/escreve este campo, entao adiciona-lo nao muda NENHUM
    # comportamento pre-existente.
    life: int = 40

    # Modo de resiliencia (interacao de oponente) — 2026-09-21, porte do
    # design final ja' validado em Megatron/Ur-Dragon/Hei Bai/Edgar Markov/
    # Ulalek/Toph/Prismatic Bridge/Maralen/Rat King Verminister/Vihaan/
    # Nekusar/Azula/Beorn. `interaction_rng` None = modo padrao,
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

    def draw(self, n=1, source="draw"):
        got = 0
        lich = self.has("Underrealm Lich")
        for _ in range(n):
            if not self.library:
                break
            if lich:
                # "If you would draw a card, instead look at top 3, put 1 into hand, rest into graveyard."
                look = self.library[:3]
                del self.library[:3]
                if not look:
                    break
                self.hand.append(look[0])
                got += 1
                for c in look[1:]:
                    self.graveyard.append(c)
                    self.cards_milled_total += 1
                    if self.rng.random() < DENSITY_ELF:
                        self.elves_milled_to_gy += 1
            else:
                self.hand.append(self.library.pop(0))
                got += 1
        if source != "normal":
            self.extra_draws += got
        return got

    def mill(self, n=1):
        milled = 0
        for _ in range(n):
            if self.library:
                card = self.library.pop(0)
                self.graveyard.append(card)
                milled += 1
                self.cards_milled_total += 1
                # proxy: cada carta milhada tem chance DENSITY_ELF de ser Elfo
                if self.rng.random() < DENSITY_ELF:
                    self.elves_milled_to_gy += 1
        return milled

    def has(self, name: str) -> bool:
        return name in self.battlefield

    def cleanup_hand_size(self):
        while len(self.hand) > self.max_hand_size:
            self.hand.sort(key=lambda c: -C(c).mv)
            self.hand.pop(0)
            self.cards_discarded_to_hand_size += 1

# =========================================================
# MANA MODEL (tricolor: total + fontes de cada cor)
# =========================================================

def _dork_ready(state: GameState, card: str) -> bool:
    # Tyvar, Jubilant Brawler: "You may activate abilities of creatures you
    # control as though those creatures had haste." Estatica, sem custo -
    # bypassa a doenca de invocacao pra qualquer habilidade ativada de
    # criatura enquanto ele estiver em campo (aqui aplicada ao caso mais
    # quantificavel: mana dorks). Achado real 2026-08-29, nunca modelado.
    if state.has("Tyvar, Jubilant Brawler"):
        return True
    # Lightning Greaves: "Equipped creature has haste... Equip {0}." Achado
    # real 2026-09-14: 100% ausente antes (tag "protection" nunca lida em
    # lugar nenhum) - mesmo bug ja documentado no Beorn pra essa MESMA
    # carta. Ver try_lightning_greaves_equip().
    if card == state.lightning_greaves_equipped_to:
        return True
    return state.creature_cast_turn.get(card, -1) < state.turn

def effective_power(state: GameState, card: str) -> int:
    """Poder efetivo de uma criatura, cobrindo os CDAs/estaticas reais que
    este arquivo ja precisa comparar em gatilhos (Gwenna "power>=5"/Selvala
    "power > outras") mas que so usavam C(card).power bruto (poder
    IMPRESSO, populado 1x via Scryfall no import - fica congelado mesmo
    quando o poder real da carta cresce em jogo). Achado real 2026-09-14,
    mesma classe de bug ja documentada no Beorn pra Lumra ("CDA real
    hardcoded em 0/2 bruto, quebrando toda comparacao de poder"):
    - Jarad, Golgari Lich Lord: "Jarad gets +1/+1 for each creature card in
      your graveyard" - poder impresso e' so' a base (2).
    - Marwyn, the Nurturer: contadores reais ja rastreados em
      state.marwyn_counters ("whenever another Elf enters, +1/+1 on
      Marwyn") nunca eram somados ao poder dela em lugar nenhum."""
    p = C(card).power
    if card == "Jarad, Golgari Lich Lord":
        p += sum(1 for c in state.graveyard if is_creature(c))
    if card == "Marwyn, the Nurturer":
        p += state.marwyn_counters
    return p

def greatest_power_in_play(state: GameState) -> int:
    """Maior poder entre criaturas em campo - usado pela mana ability REAL
    de Selvala ("{G},{T}: Add X mana... X = greatest power among creatures
    you control"), que antes caia no mesmo balde generico "power_scaling"
    de Marwyn com uma media fixa de 2 (achado real 2026-09-14, mesmo bug
    documentado no Beorn pra Selvala: "subestimava MUITO o valor real -
    X escala com counters/anthems"). Convencao: effective_power() (cobre
    Jarad/Marwyn acima) + bonus de anthem (Elvish Archdruid/Imperious
    Perfect, +1/+1 pra outros Elfos - mesma contagem ja usada em
    combat_step() pro poder da Lathril) pras criaturas Elfo. Aproximacao
    aceita: nao inclui os contadores agregados de destino ambiguo
    (Immaculate Magistrate/Agatha's Cauldron/Thranduil's Company -
    "target creature", nao rastreado por criatura individual neste
    motor)."""
    creatures = [c for c in state.battlefield if is_creature(c)]
    if not creatures:
        return 0
    anthem_bonus = sum(1 for c in state.battlefield if has_tag(c, "anthem"))
    return max(effective_power(state, c) + (anthem_bonus if is_elf(c) else 0) for c in creatures)

def distinct_permanent_colors(state: GameState) -> int:
    """Numero de cores distintas entre os permanentes NAO-terreno
    controlados - usado pela mana ability real do Bloom Tender ("Vivid -
    {T}: For each color among permanents you control, add one mana of
    that color"). Terrenos sao incolores (cor de permanente != cor que ele
    produz) e nao contam."""
    colors = set()
    for c in state.battlefield:
        if not is_land(c):
            colors |= C(c).colors
    return len(colors)

def total_mana(state: GameState) -> int:
    total = 0
    for card in state.battlefield:
        if is_land(card):
            if card in state.tapped_lands_this_turn:
                continue
            total += 1
        elif card == "Sol Ring":
            total += 2
        elif "Creature" in C(card).types and not _dork_ready(state, card):
            continue  # doenca de invocacao (CR 302.6) - achado real 2026-08-28, nunca existia antes
        elif has_tag(card, "elf_scaling"):
            elves = sum(1 for c in state.battlefield if is_elf(c))
            total += max(1, elves)
        elif card == "Gwenna, Eyes of Gaea":
            # Achado real 2026-08-28: "{T}: Add TWO mana in any combination
            # of colors" - tratada como ramp generico (+1) antes. A
            # restricao "spend only on creature spells/abilities" nao e'
            # modelada (deck e' quase todo criatura, baixo impacto real).
            total += 2
        elif card == "Selvala, Heart of the Wilds":
            # Achado real 2026-09-14 (ver greatest_power_in_play acima):
            # "-1" e' o {G} que a propria ativacao consome.
            total += max(0, greatest_power_in_play(state) - 1)
        elif card == "Marwyn, the Nurturer":
            # Achado real 2026-09-14: "{T}: Add G equal to Marwyn's power" -
            # sem custo extra de mana (so' {T}).
            total += effective_power(state, card)
        elif card == "Bloom Tender":
            # Achado real 2026-09-14 (ver distinct_permanent_colors acima):
            # "Vivid" produz 1 mana POR COR entre os permanentes
            # controlados, nao 1 fixo (media MUITO baixa num deck tricolor
            # que quase sempre tem 2-3 cores em permanentes por T3+).
            total += distinct_permanent_colors(state)
        elif has_tag(card, "gy_scaling"):
            # Achado real 2026-09-14: formula real e' "numero de CARTAS DE
            # CRIATURA no cemiterio" (Deathbloom Ritualist), nao um proxy
            # de "cartas totais no cemiterio // 3" (cemiterio tem terrenos/
            # sorceries tambem, nao so' criaturas).
            total += max(1, sum(1 for c in state.graveyard if is_creature(c)))
        elif has_tag(card, "ramp"):
            total += 1
    return total

def creature_mana_produced(state: GameState) -> int:
    """Soma da mana produzida so' por CRIATURAS (dorks) neste turno -
    espelha os ramos relevantes de total_mana() acima, filtrado a
    criaturas prontas (sem doenca de invocacao). Usado pela 2a habilidade
    real do Tyvar the Bellicose (ver try_tyvar_bellicose_counters)."""
    total = 0
    for card in state.battlefield:
        if "Creature" not in C(card).types or not _dork_ready(state, card):
            continue
        if has_tag(card, "elf_scaling"):
            elves = sum(1 for c in state.battlefield if is_elf(c))
            total += max(1, elves)
        elif card == "Gwenna, Eyes of Gaea":
            total += 2
        elif card == "Selvala, Heart of the Wilds":
            total += max(0, greatest_power_in_play(state) - 1)
        elif card == "Marwyn, the Nurturer":
            total += effective_power(state, card)
        elif card == "Bloom Tender":
            total += distinct_permanent_colors(state)
        elif has_tag(card, "gy_scaling"):
            total += max(1, sum(1 for c in state.graveyard if is_creature(c)))
        elif has_tag(card, "ramp"):
            total += 1
    return total

def color_sources(state: GameState, color: str, elf_creature_spell: bool = False) -> int:
    n = 0
    yavimaya = state.has("Yavimaya, Cradle of Growth")
    for card in state.battlefield:
        if is_land(card):
            if card in state.tapped_lands_this_turn:
                continue
            # Yavimaya: "Each land is a Forest in addition to its other
            # land types" - achado real 2026-08-28, nunca implementada.
            if color == "G" and yavimaya:
                n += 1
                continue
            if card == "Wastewood Verge" and color == "B":
                # "{T}: Add {B}. Activate only if you control a Swamp or a
                # Forest." Achado real 2026-08-30: tratada como sempre
                # destravada antes. G da mesma carta e' incondicional.
                if not (has_land_subtype(state, "Swamp") or has_land_subtype(state, "Forest")):
                    continue
                n += 1
                continue
            if card == "Willowrush Verge" and color == "G":
                # "{T}: Add {G}. Activate only if you control a Forest or
                # an Island." U da mesma carta e' incondicional.
                if not (has_land_subtype(state, "Forest") or has_land_subtype(state, "Island")):
                    continue
                n += 1
                continue
            if card == "Reflecting Pool":
                # "Add one mana of any type that a land you control could
                # produce." Achado real 2026-08-28: era fixa {B,G,U},
                # deveria ser a uniao dinamica dos OUTROS terrenos em campo.
                others = {c for other in state.battlefield if other != card and is_land(other)
                          for c in C(other).produces}
                if color in others:
                    n += 1
                continue
            if color in C(card).produces:
                n += 1
        else:
            if "Creature" in C(card).types and not _dork_ready(state, card):
                continue
            if color not in C(card).produces:
                continue
            if has_tag(card, "elf_only_color") and not elf_creature_spell:
                continue
            n += 1
    return n

def remaining_mana(state: GameState) -> int:
    return total_mana(state) - state.mana_spent_this_turn

def effective_mv(state: GameState, card: str) -> int:
    cost = C(card).mv
    if state.has("Urza's Incubator") and is_elf(card) and is_creature(card):
        # Achado real 2026-09-01 (leitura linha-a-linha, "compile TUDO"):
        # oraculo real "As this artifact enters, choose a creature type.
        # Creature spells of the chosen type cost {2} less to cast." --
        # tag "cost_reducer" nunca lida em lugar nenhum. Tipo escolhido =
        # Elfo (tema central do deck).
        cost = max(0, cost - 2)
    if card == "Deadly Rollick" and state.commander_in_play:
        # Achado real 2026-09-01 (leitura linha-a-linha, "compile TUDO"):
        # oraculo real "If you control a commander, you may cast this
        # spell without paying its mana cost. Exile target creature."
        # (custo impresso real {3}{B}, MV4 -- confirmado via Scryfall). A
        # entrada em CARD_DB tinha mv=2 como uma MEDIA aproximada ("quase
        # sempre paga {1}{B}, controla comandante") em vez de checar a
        # condicao de verdade -- exatamente o tipo de julgamento de valor
        # proibido. Corrigido pra 0/4 dinamico real, condicionado ao
        # estado real do comandante.
        return 0
    if card == COMMANDER:
        cost += 2 * state.commander_cast_count  # CR 903.8 (taxa de comandante)
    return cost

def _champions_of_the_perfect_exile_candidate(state: GameState) -> Optional[str]:
    # Champions of the Perfect: "As an additional cost to cast this spell,
    # behold an Elf and exile it (exile an Elf you control or an Elf card
    # from your hand)." Achado real 2026-09-14: custo adicional 100%
    # ausente antes (a magia era conjurada de graca sem nunca pagar o
    # Elfo exigido). Preferencia: exila da MAO (nao gasta um corpo em
    # campo) se houver outro Elfo la, senao exila o Elfo mais fraco em
    # campo (token/dork, nao um lendario).
    hand_elf = next((c for c in state.hand if is_elf_card(c) and c != "Champions of the Perfect"), None)
    if hand_elf:
        return hand_elf
    bf_elves = [c for c in state.battlefield if is_elf(c) and is_creature(c)]
    if bf_elves:
        bf_elves.sort(key=lambda c: (C(c).is_legendary_elf, C(c).mv))  # nao-lendario/barato primeiro
        return bf_elves[0]
    return None

def can_cast(state: GameState, card: str) -> bool:
    if remaining_mana(state) < effective_mv(state, card):
        return False
    if card == "Champions of the Perfect" and _champions_of_the_perfect_exile_candidate(state) is None:
        return False
    elf_spell = is_elf(card) and "Creature" in C(card).types
    for color in C(card).colors:
        if color_sources(state, color, elf_creature_spell=elf_spell) < 1:
            return False
    return True

def commander_can_be_cast(state: GameState) -> bool:
    return can_cast(state, COMMANDER)

# =========================================================
# MULLIGAN
# =========================================================

KEEPERS = {"Sol Ring", "Elvish Mystic", "Llanowar Elves", "Arbor Elf", "Priest of Titania", "Bloom Tender", "Arcane Signet"}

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
    if has_tag(card, "finisher_repeatable") or has_tag(card, "finisher_burst"):
        return (4, -C(card).mv)
    return (2, C(card).mv)

def choose_bottom(hand: List[str], n: int) -> List[str]:
    ordered = sorted(hand, key=bottom_priority, reverse=True)
    return ordered[:n]

# =========================================================
# LAND DROP / CASTING PRIORITY
# =========================================================

# Regra 12 (user-standing-rules.md): todo tipo de terreno precisa do
# mecanismo de entrada REAL verificado no oraculo, nao presumido. Auditoria
# completa 2026-08-30 (Scryfall, lote via /cards/collection) contra a
# manabase inteira do Thranduil - achado real: NENHUM terreno tinha
# condicao de "enters tapped" modelada neste arquivo (o docstring do
# cabecalho ate documentava isso como simplificacao deliberada, seguindo o
# Beorn - mas o Beorn e mono-verde sem terrenos condicionais reais, e o
# Ur-Dragon ja tinha implementado o mecanismo pra sua propria manabase).
# Classificacao por arquetipo (oraculo real, Scryfall):
#   - SEMPRE tapped, sem condicao: Elvenking's Halls, Zagoth Triome (Triome
#     classico), e a face-terreno de Malakir Rebirth//Malakir Mire e
#     Revitalizing Repast//Old-Growth Grove (MDFCs, "This land enters
#     tapped" incondicional no verso).
#   - Fast land (Botanical Sanctum): "enters tapped unless you control two
#     or fewer other lands" - so' destravada nos primeiros 3 land drops.
#   - Check land (Hinterland Harbor): "enters tapped unless you control a
#     Forest or an Island" - precisa checagem real de SUBTIPO de terreno em
#     campo (ver LAND_SUBTYPES/has_land_subtype abaixo).
#   - Reveal land (Gilt-Leaf Palace): "you may reveal an Elf card from your
#     hand. If you don't, this land enters tapped" - checagem real da mao.
#   - Shock lands (Breeding Pool, Overgrown Tomb, Watery Grave): "pay 2
#     life. If you don't, it enters tapped" - premissa ja estabelecida
#     nesta sessao pra outros decks (Ur-Dragon): vida nunca e' um fator
#     rastreado, sempre paga => sempre destravada. Documentado, nao
#     silencioso.
#   - Rejuvenating Springs ("unless you have two or more opponents"): numa
#     mesa multiplayer real (o proprio cabecalho do simulador assume CR
#     103.8a multiplayer, 3+ oponentes), a condicao esta SEMPRE satisfeita
#     => sempre destravada. Documentado, nao silencioso.
#   - Pain lands / Verges sem condicao de ETB (Underground River, Yavimaya
#     Coast, Nurturing Peatland, Waterlogged Grove, Wastewood Verge,
#     Willowrush Verge): nenhuma delas tem "enters tapped" no oraculo -
#     sempre destravadas, corretamente ja tratadas como tal.
ALWAYS_TAPPED_LANDS = {
    "Elvenking's Halls", "Zagoth Triome",
    "Malakir Rebirth // Malakir Mire", "Revitalizing Repast // Old-Growth Grove",
}

LAND_SUBTYPES = {
    "Forest": {"Forest", "Breeding Pool", "Overgrown Tomb", "Zagoth Triome"},
    "Island": {"Island", "Breeding Pool", "Watery Grave", "Zagoth Triome"},
    "Swamp": {"Swamp", "Overgrown Tomb", "Watery Grave", "Zagoth Triome"},
}

def has_land_subtype(state: GameState, subtype: str) -> bool:
    # Yavimaya, Cradle of Growth: "Each land is a Forest in addition to its
    # other land types" - estatica real, ja aplicada em color_sources() pra
    # producao de mana G; aqui estende o MESMO efeito pra qualquer checagem
    # de subtipo "Forest" (ex: condicao de tapped do Hinterland Harbor).
    if subtype == "Forest" and state.has("Yavimaya, Cradle of Growth"):
        return any(is_land(c) for c in state.battlefield)
    return any(c in LAND_SUBTYPES.get(subtype, set()) for c in state.battlefield)

def _land_enters_tapped(state: GameState, card: str, other_lands_before: int) -> bool:
    if card in ALWAYS_TAPPED_LANDS:
        return True
    if card == "Botanical Sanctum":
        return other_lands_before > 2
    if card == "Hinterland Harbor":
        return not (has_land_subtype(state, "Forest") or has_land_subtype(state, "Island"))
    if card == "Gilt-Leaf Palace":
        has_elf_in_hand = any(is_elf_card(c) for c in state.hand if c != card)
        return not has_elf_in_hand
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
T1_MANA_GENERATORS = frozenset(('Elves of Deep Shadow', 'Elvish Mystic', 'Llanowar Elves', 'Sol Ring'))
T1_MANA_GENERATORS_IMPORTANT = True
T1_ALL_ONE_DROPS_IMPORTANT = False
T1_POLICY_DIAG = False              # so' validacao: conta em T1_POLICY_CHANGES_ANYWHERE as escolhas em que a politica nova difere da anterior (inclusive em copias de ensaio a seco); nao muda o jogo
T1_POLICY_CHANGES_ANYWHERE = 0


def _tl_is_tapped(state, name: str) -> bool:
    return _land_enters_tapped(state, name, sum(1 for c in state.battlefield if is_land(c)))


def _tl_develop(sim, log: list):
    """Fase de conjuracao pre-combate do turno: a mesma sequencia que o turno roda logo depois de `play_land`."""
    try_use_own_interaction(sim, log)
    main_phase(sim, log)
    try_horizon_land_sac(sim, log)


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
    if is_land(name):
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


# ---------------------------------------------------------------------------
# Payoff de landfall ANTES do terreno -- correcao de 2026-10-07 (classe achada no Mothman em 2026-10-06, ordem terreno x payoff)
# ---------------------------------------------------------------------------
# Antes: `play_turn` jogava os terrenos (`play_land`, duas vezes) ANTES de `main_phase`, entao Thranduil's Company e Thranduil, Sindarin Liege so' entravam DEPOIS dos
# terrenos do turno: o terreno nunca disparava o landfall deles (token de Elfo / 2 contadores) e, pior, o 2o land drop que a Company concede ("you may play an additional land")
# nunca era usado no turno em que ela entra. O jogador real conjura o payoff primeiro quando o mana de AGORA ja' o paga. Agora, com o terreno do turno ainda por jogar,
# conjura antes (na ordem de `priority`) os payoffs que o mana de agora paga. So' muda a ORDEM de cartas que o turno ja' conjuraria; o comandante tem prioridade
# (nao o deslocamos). Com a chave em False o comportamento e' o antigo, bit a bit.
LANDFALL_PAYOFF_FIRST = True
LANDFALL_PAYOFFS = frozenset({"Thranduil's Company", "Thranduil, Sindarin Liege // Silvan Rally"})   # as cartas com gatilho de landfall que `play_land` trata


def _hoist_loses_a_play(state: GameState, choice: str) -> bool:
    """Ensaio a seco (copia profunda; `random` global restaurado) do RESTO da fase pre-combate nas duas ordens: na ANTIGA (terreno, depois o resto do turno) e na NOVA (`choice` conjurado ANTES do terreno, depois o
    mesmo resto). O payoff so' passa na frente se nada que a ordem antiga conjuraria/jogaria neste turno (inclusive o comandante) deixar de acontecer na nova: protege o comandante, as rochas de mana e qualquer jogada
    de prioridade maior que a do payoff, contando o mana de landfall que ja' esta em campo e os land drops extras (o que a formula `mana de agora + 1` nao conta)."""
    def resto(s):
        play_land(s, [])
        play_land(s, [])
        try_use_own_interaction(s, [])
        main_phase(s, [])
    saved = random.getstate()
    try:
        mao0 = collections.Counter(state.hand)
        antiga = copy.deepcopy(state)
        resto(antiga)
        nova = copy.deepcopy(state)
        cast_spell(nova, choice, [])
        resto(nova)
        perdeu = (mao0 - collections.Counter(antiga.hand)) - (mao0 - collections.Counter(nova.hand))
        return bool(perdeu) or (antiga.commander_in_play and not nova.commander_in_play)
    finally:
        random.setstate(saved)


def cast_landfall_payoffs_first(state: GameState, log: List[Dict]):
    """Com o primeiro terreno do turno ainda por jogar, conjura ANTES os payoffs de landfall que o mana de agora paga (ordem de `priority`), para que os terrenos do turno
    disparem o landfall deles (e a Company libere o 2o land drop). Nao perde jogada: verificado por ensaio a seco
    (`_hoist_loses_a_play`; protege o comandante e as rochas de mana)."""
    if not LANDFALL_PAYOFF_FIRST:
        return
    for _ in range(4):
        if state.lands_played_this_turn >= 1 or not any(is_land(c) for c in state.hand):
            return
        cands = [c for c in state.hand if c in LANDFALL_PAYOFFS and can_cast(state, c)]
        if not cands:
            return
        cands.sort(key=lambda c: priority(state, c))
        choice = cands[0]
        if _hoist_loses_a_play(state, choice):
            return                        # o payoff antes dos terrenos faria o turno perder uma jogada (comandante, rocha de mana...): fica na ordem antiga
        cast_spell(state, choice, log)
        state.payoff_first_casts += 1


def play_land(state: GameState, log: List[Dict]):
    # Thranduil's Company: "As long as you control another Elf, you may
    # play an additional land on each of your turns." Achado real
    # 2026-08-28 (auditoria de checklist de mecanica): o guard
    # `if state.land_played: return` bloqueava QUALQUER segundo land drop
    # incondicionalmente, mesmo com o Company em campo. Corrigido: teto de
    # lands por turno passa a ser 2 se o Company estiver em campo E houver
    # outro Elfo controlado (checagem real, nao assumida).
    max_lands = 1
    if state.has("Thranduil's Company"):
        other_elves = sum(1 for c in state.battlefield if is_elf(c) and c != "Thranduil's Company")
        if other_elves > 0:
            max_lands = 2
    if state.lands_played_this_turn >= max_lands:
        return
    lands_in_hand = [c for c in state.hand if is_land(c)]
    if not lands_in_hand:
        return
    # prioriza terreno que resolve a cor mais escassa em jogo
    def missing_score(card):
        score = 0
        for color in ("B", "G", "U"):
            if color_sources(state, color) < 2 and color in C(card).produces:
                score += 1
        return -score
    lands_in_hand.sort(key=missing_score)
    choice = tapped_first_pick(state, lands_in_hand)
    other_lands_before = sum(1 for c in state.battlefield if is_land(c))
    state.hand.remove(choice)
    state.battlefield.append(choice)
    state.land_played = True
    state.lands_played_this_turn += 1
    state.lands_played_total += 1

    if _land_enters_tapped(state, choice, other_lands_before):
        state.tapped_lands_this_turn.add(choice)
        log.append({"trigger": "land_enters_tapped", "card": choice, "turn": state.turn})

    # Thranduil, Sindarin Liege: "Landfall - Whenever a land you control
    # enters, create a 1/1 green Elf creature token." Achado real
    # 2026-08-28: so' logava o gatilho, nunca criava o token de verdade.
    if state.has("Thranduil, Sindarin Liege // Silvan Rally"):
        times_rt = 2 if (state.roaming_throne_active() and is_elf("Thranduil, Sindarin Liege // Silvan Rally")) else 1
        for _ in range(times_rt):
            state.battlefield.append("Elf Warrior Token")
            state.landfall_elf_tokens += 1
        log.append({"trigger": "landfall_elf_token", "times": times_rt, "turn": state.turn})

    # Thranduil's Company: "Landfall - ... put two +1/+1 counters on target
    # creature you control. It gains vigilance until end of turn."
    # Achado real 2026-08-28: 100% ausente (so' a tag "land_ramp" existia,
    # nunca lida pra esse efeito). Contador agregado (esse motor nao
    # rastreia +1/+1 counters por criatura individual, mesma convencao ja
    # documentada alhures neste arquivo).
    if state.has("Thranduil's Company") and any(is_creature(c) for c in state.battlefield):
        state.thranduils_company_counters += 2

    log.append({"action": "land", "card": choice, "turn": state.turn})

def priority(state: GameState, card: str) -> tuple:
    if card == COMMANDER:
        return (2, 5)
    if has_tag(card, "ramp"):
        return (1, C(card).mv)
    if has_tag(card, "draw_engine") and state.turn <= 5:
        return (3, C(card).mv)
    # Removal/interacao (INTERACTION_TAGS) nunca chega aqui - filtrado do
    # loop guloso em main_phase(), so' conjurado via try_use_own_interaction().
    if has_tag(card, "token_maker") or has_tag(card, "anthem") or has_tag(card, "counter_engine"):
        return (5, C(card).mv)
    if has_tag(card, "gy_fill"):
        return (5, C(card).mv)
    if has_tag(card, "finisher_repeatable") or has_tag(card, "finisher_drain") or has_tag(card, "finisher_burst"):
        return (7, -C(card).mv)  # segura finishers pra depois
    return (6, C(card).mv)

def try_devoted_druid_burst(state: GameState, log: List[Dict]):
    """Devoted Druid, "Put a -1/-1 counter on this creature: Untap this
    creature." Achado real 2026-08-30 (pedido explicito do usuario: "efeito
    de todas as criaturas implementado"). Devoted Druid e' 1/1 base - um
    -1/-1 counter mata (0/0), entao e' um uso UNICO por partida (tap normal
    +1 G, sacrifica-se pra destravar o {T} de novo, +1 G extra, morre).
    Heuristica: so vale a pena se essa 1 mana extra destrava alguma carta
    da mao que esta exatamente 1 mana curta agora (simplificacao
    documentada: checa so o total de mana, nao a cor exata do pip faltante
    - Devoted Druid so produz G, entao subestima levemente quando o pip
    faltante nao e verde)."""
    if "Devoted Druid" not in state.battlefield or not _dork_ready(state, "Devoted Druid"):
        return
    need = remaining_mana(state) + 1
    if not any(is_spell(c) and C(c).mv == need for c in state.hand):
        return
    state.battlefield.remove("Devoted Druid")
    state.mana_spent_this_turn -= 1
    state.devoted_druid_bursts += 1
    log.append({"trigger": "devoted_druid_burst", "turn": state.turn})


def try_eladamri_library_top(state: GameState, log: List[Dict]):
    """Eladamri, Korvecdal, estatica: "You may look at the top card of
    your library any time. You may cast creature spells from the top of
    your library." Se o topo for uma criatura castavel, move pra mao antes
    de resolver o cast normal (mesmo efeito final - a carta sai da
    biblioteca e e conjurada - implementacao mais simples e segura que
    desviar toda a logica de cast_spell pra ler direto da biblioteca)."""
    if "Eladamri, Korvecdal" not in state.battlefield or not state.library:
        return
    top = state.library[0]
    if is_creature(top) and can_cast(state, top):
        state.library.pop(0)
        state.hand.append(top)
        state.eladamri_library_top_casts += 1
        log.append({"trigger": "eladamri_library_top_reveal", "card": top, "turn": state.turn})


# Habilidades de {T} de criatura que fazem sentido reativar via
# Wirewood Lodge/Lightning Greaves - todas ja tem funcao dedicada,
# chamada normalmente so 1x/turno em main_phase (mesma logica do {T} real
# de cada uma).
_TAP_ABILITY_TAGS = {"tutor", "tutor_passive", "sac_outlet", "gy_scaling", "power_scaling"}
_TAP_ABILITY_NAMES = {"Imperious Perfect", "Immaculate Magistrate", "Agatha's Soul Cauldron"}

def _has_reactivatable_tap_ability(card: str) -> bool:
    return (C(card).tags & _TAP_ABILITY_TAGS) or card in _TAP_ABILITY_NAMES

def try_lightning_greaves_equip(state: GameState, log: List[Dict]):
    """Lightning Greaves, real: "Equipped creature has haste and shroud.
    Equip {0}." Achado real 2026-09-14: tag "protection" nunca lida em
    lugar nenhum -- nem o Equip {0} nem o haste concedido tinham qualquer
    efeito (mesmo bug ja documentado no arquivo irmao beorn_goldfish_v1.py
    pra essa MESMA carta: "o haste que ela concede de graca nunca
    beneficiava nenhuma criatura"). Equip {0} e' de graca e "activate only
    as a sorcery" sem limite de vezes por turno -- move pra melhor alvo a
    cada turno: prioriza uma criatura conjurada NESTE turno (doenca de
    invocacao real) que tenha uma habilidade de {T} relevante ja
    modelada neste arquivo, destravando o uso dela no mesmo turno em que
    entrou. Shroud (a outra metade do texto) e' protecao pura, sem efeito
    numerico modelavel sem remocao de oponente (mesma classe de N/A ja
    documentada pra Heroic Intervention/Iron-Shield Elf)."""
    if "Lightning Greaves" not in state.battlefield:
        return
    sick_targets = [c for c in state.battlefield
                    if is_creature(c) and state.creature_cast_turn.get(c, -1) == state.turn
                    and _has_reactivatable_tap_ability(c)]
    if not sick_targets:
        state.lightning_greaves_equipped_to = None
        return
    target = sick_targets[0]
    if state.lightning_greaves_equipped_to != target:
        state.lightning_greaves_equipped_to = target
        state.lightning_greaves_haste_grants += 1
        log.append({"trigger": "lightning_greaves_equip", "target": target, "turn": state.turn})


def try_wirewood_lodge_untap(state: GameState, log: List[Dict]):
    """Wirewood Lodge, 2a habilidade real: "{G}, {T}: Untap target Elf."
    Achado real 2026-09-14: so' o "{T}: Add {C}" generico estava coberto
    (via produces=set() + is_land() em total_mana()) -- essa segunda linha
    nunca foi lida em lugar nenhum. Efeito real: permite reativar UMA
    habilidade de {T} de Elfo (Fauna Shaman/Immaculate Magistrate/Prime
    Speaker Vannifar/Eladamri/Imperious Perfect - todas ja tem funcao
    dedicada em main_phase, chamada so' 1x/turno) uma segunda vez no mesmo
    turno, pagando {G}. Este motor nao rastreia estado tapped/untapped por
    criatura individual (limitacao estrutural documentada em varios
    lugares do arquivo) -- aproximacao: reserva o {G}, tenta reativar em
    ordem de prioridade a PRIMEIRA das 5 funcoes que ache uma acao real
    disponivel (cada uma ja faz sua propria checagem completa de
    pre-condicoes); se nenhuma achar nada pra fazer, devolve o {G}
    reservado (nao paga por um alvo que nao existe)."""
    if "Wirewood Lodge" not in state.battlefield:
        return
    if remaining_mana(state) < 1 or color_sources(state, "G") < 1:
        return
    reactivate_order = [
        ("fauna_shaman_tutors", try_fauna_shaman),
        ("immaculate_magistrate_counters", try_immaculate_magistrate),
        ("vannifar_evolves", try_prime_speaker_vannifar),
        ("eladamri_free_creatures", try_eladamri),
        ("imperious_perfect_tokens", try_imperious_perfect),
    ]
    reserved = state.mana_spent_this_turn
    state.mana_spent_this_turn += 1  # reserva o {G} ANTES, pra funcao reativada nao gastar essa mesma mana de novo
    for counter_name, fn in reactivate_order:
        before = getattr(state, counter_name)
        fn(state, log)
        if getattr(state, counter_name) != before:
            state.wirewood_lodge_untaps += 1
            log.append({"trigger": "wirewood_lodge_untap", "reactivated": fn.__name__, "turn": state.turn})
            return
    state.mana_spent_this_turn = reserved  # nenhum alvo real - devolve o {G}


def try_tyvar_bellicose_counters(state: GameState, log: List[Dict]):
    """Tyvar the Bellicose, 2a habilidade real (estatica concedida a toda
    criatura que voce controla): "Whenever a mana ability of this creature
    resolves, put a number of +1/+1 counters on it equal to the amount of
    mana this creature produced. This ability triggers only once each
    turn." Achado real 2026-09-14: so' a 1a habilidade (deathtouch em
    ataque) estava modelada (combat_step) -- este motor de contadores
    real, disparando toda vez que um dork ativa, nunca tinha efeito
    nenhum. Aproximacao: soma agregada (mesmo padrao ja usado pra Marwyn/
    Immaculate Magistrate/Agatha's Cauldron neste arquivo - sem rastrear
    contador por criatura individual); o "1x/turno" e' por CRIATURA, e
    como a mana de cada dork ja e' contabilizada no maximo 1x por turno
    neste motor (mesma premissa de _dork_ready), a soma agregada ja
    respeita esse limite por natureza."""
    if "Tyvar the Bellicose" not in state.battlefield:
        return
    produced = creature_mana_produced(state)
    if produced <= 0:
        return
    state.tyvar_bellicose_mana_counters += produced
    log.append({"trigger": "tyvar_bellicose_mana_counters", "amount": produced, "turn": state.turn})


def try_horizon_land_sac(state: GameState, log: List[Dict]):
    """Nurturing Peatland / Waterlogged Grove, 2a habilidade real: "{1},
    {T}, Sacrifice this land: Draw a card." Achado real 2026-09-14: so' o
    "{T}, pay 1 life: Add [cor] or [cor]" generico estava modelado (via
    produces() - vida nunca e' rastreada neste arquivo, mesma premissa ja
    usada pro dano de Underground River/Yavimaya Coast). Canopy land
    classica: so' sacrifica quando ja' ha' terrenos de sobra em campo (7+,
    land flood real) e mana disponivel pra pagar o {1} - nunca corta a
    propria base de mana enquanto ela ainda importa."""
    if remaining_mana(state) < 1:
        return
    if sum(1 for c in state.battlefield if is_land(c)) < 7:
        return
    for name in ("Nurturing Peatland", "Waterlogged Grove"):
        if name in state.battlefield:
            state.battlefield.remove(name)
            state.mana_spent_this_turn += 1
            got = state.draw(1, source=f"{name} sac draw")
            state.horizon_land_draws += got
            log.append({"trigger": "horizon_land_sac_draw", "card": name, "turn": state.turn})
            return  # 1 por turno (mesma premissa de "utilidade de terreno" ja usada no resto do arquivo)


def main_phase(state: GameState, log: List[Dict]):
    if not state.commander_in_play and state.turn >= 3:
        if commander_can_be_cast(state):
            _resolve_cast(state, COMMANDER, log, from_hand=False)

    try_devoted_druid_burst(state, log)

    for _ in range(6):
        try_eladamri_library_top(state, log)
        # Cartas de remocao/interacao ficam de fora do loop guloso normal -
        # so' sao conjuradas via try_use_own_interaction() (1x/3 turnos,
        # representando um alvo real aparecendo nesse ritmo). Sem isso, a
        # IA gulosa competia por prioridade cedo gastando a carta+mana sem
        # nenhum alvo real (mesmo achado ja documentado no Ur-Dragon).
        castables = [c for c in state.hand if is_spell(c) and can_cast(state, c)
                     and not (C(c).tags & INTERACTION_TAGS)]
        if not castables:
            break
        castables.sort(key=lambda c: priority(state, c))
        choice = castables[0]
        cast_spell(state, choice, log)

        if not state.commander_in_play and state.turn >= 3 and commander_can_be_cast(state):
            _resolve_cast(state, COMMANDER, log, from_hand=False)

    try_lightning_greaves_equip(state, log)

    # Ativa finishers repetiveis se sobrar mana e houver board relevante
    activate_finishers(state, log)
    try_trystan_transform(state, log)
    try_imperious_perfect(state, log)
    try_agathas_soul_cauldron(state, log)
    try_immaculate_magistrate(state, log)
    try_fauna_shaman(state, log)
    try_prime_speaker_vannifar(state, log)
    try_eladamri(state, log)
    try_elrond_flicker(state, log)
    try_wirewood_lodge_untap(state, log)
    try_tyvar_bellicose_counters(state, log)

def _creature_cast_engines_trigger(state: GameState, card: str, log: List[Dict]):
    # Beast Whisperer / Champions of the Perfect: "whenever you cast a creature spell, draw a card".
    # Checado ANTES de "card" entrar no campo, entao a propria carta nao dispara suas proprias copias.
    if not is_creature(card):
        return
    engines = [c for c in state.battlefield if has_tag(c, "creature_draw_engine")]
    for eng in engines:
        state.draw(1, source=f"{eng} (creature cast trigger)")
        state.creature_engine_draws += 1
        if state.roaming_throne_active():
            state.draw(1, source=f"{eng} (Roaming Throne dobra)")
            state.creature_engine_draws += 1
            state.roaming_throne_doublings += 1
    if engines:
        log.append({"trigger": "creature_draw_engine", "card": card, "engines": engines, "turn": state.turn})

    times_rt = 2 if state.roaming_throne_active() else 1

    # Gwenna: "whenever you cast a creature spell with power 5 or greater, put
    # a +1/+1 counter on Gwenna and untap it." So a parte do contador tem
    # numero acumulavel (untap repetido nao muda nada).
    if state.has("Gwenna, Eyes of Gaea") and card != "Gwenna, Eyes of Gaea" and effective_power(state, card) >= 5:
        for i in range(times_rt):
            state.gwenna_counters += 1
        if times_rt == 2:
            state.roaming_throne_doublings += 1
        log.append({"trigger": "gwenna_counter", "card": card, "times": times_rt, "turn": state.turn})

    # Selvala: "whenever another creature enters, its controller may draw a
    # card if its power is greater than each other creature's power." Battlefield
    # aqui ainda NAO tem "card" (hook roda antes do append), entao "outras
    # criaturas" = state.battlefield no momento desta checagem.
    if state.has("Selvala, Heart of the Wilds") and card != "Selvala, Heart of the Wilds":
        others_power = [effective_power(state, c) for c in state.battlefield if is_creature(c)]
        max_other = max(others_power) if others_power else 0
        if effective_power(state, card) > max_other:
            for i in range(times_rt):
                state.draw(1, source="Selvala ETB draw" if i == 0 else "Selvala ETB draw (Roaming Throne dobra)")
                state.selvala_draws += 1
            if times_rt == 2:
                state.roaming_throne_doublings += 1
            log.append({"trigger": "selvala_draw", "card": card, "times": times_rt, "turn": state.turn})

    if is_elf(card):
        # Marwyn: "whenever another Elf you control enters, put a +1/+1
        # counter on Marwyn."
        if state.has("Marwyn, the Nurturer") and card != "Marwyn, the Nurturer":
            for i in range(times_rt):
                state.marwyn_counters += 1
            if times_rt == 2:
                state.roaming_throne_doublings += 1
            log.append({"trigger": "marwyn_counter", "card": card, "times": times_rt, "turn": state.turn})

        # Elvish Warmaster: "whenever one or more other Elves you control
        # enter, create a 1/1 green Elf Warrior creature token. This ability
        # triggers only once each turn." O "1x/turno" e do proprio texto -
        # Roaming Throne dispara a instancia que ja aconteceu uma vez a mais,
        # nao permite burlar o limite fazendo ela checar de novo.
        if (state.has("Elvish Warmaster") and card != "Elvish Warmaster"
                and not state.elvish_warmaster_triggered_this_turn):
            state.elvish_warmaster_triggered_this_turn = True
            for i in range(times_rt):
                state.battlefield.append("Elf Warrior Token")
                state.elvish_warmaster_tokens += 1
            if times_rt == 2:
                state.roaming_throne_doublings += 1
            log.append({"trigger": "elvish_warmaster_token", "card": card, "times": times_rt, "turn": state.turn})

        # High Perfect Morcant: "whenever [ela] ou outro Elfo entra, cada
        # oponente sofre blight 1." Sem oponente real no goldfish solo - so
        # contador, sem efeito numerico no proprio estado. Limitacao conhecida:
        # esse hook roda ANTES da carta entrar em campo, entao a propria
        # Morcant nao dispara o proprio ETB dela mesma (so o "outro Elfo" e
        # capturado) - perde 1 disparo possivel por partida, aceitavel.
        if state.has("High Perfect Morcant"):
            for i in range(times_rt):
                state.high_perfect_morcant_triggers += 1
            if times_rt == 2:
                state.roaming_throne_doublings += 1

        # Maralen: "whenever [ela] or another Elf or Faerie you control
        # enters, exile the top two cards of target opponent's library." Sem
        # oponente real - so contador.
        if state.has("Maralen, Fae Ascendant"):
            for i in range(times_rt):
                state.maralen_triggers += 1
            if times_rt == 2:
                state.roaming_throne_doublings += 1

def _resolve_cast(state: GameState, card: str, log: List[Dict], from_hand: bool):
    if from_hand:
        state.hand.remove(card)
    state.spells_cast += 1
    state.mana_spent_this_turn += effective_mv(state, card)
    if card == COMMANDER:
        state.commander_cast_count += 1
        # Contra-ataque (`try_smart_opponent_counter`, 7a categoria do modo
        # de resiliencia -- so' faz sentido no exato momento do cast, mesma
        # logica dos outros decks ja portados nesta sessao): mana e taxa ja'
        # foram gastos ACIMA (CR 903.10a/608.2b contam "cast", nao
        # "resolved"). `interaction_rng is None` (modo padrao) faz isso ser
        # sempre False, sem custo nenhum de bit-identidade.
        if try_smart_opponent_counter(state):
            log.append({"action": "cast_commander_countered", "turn": state.turn})
            return
    _creature_cast_engines_trigger(state, card, log)
    state.battlefield.append(card)
    if "Creature" in C(card).types:
        state.creature_cast_turn[card] = state.turn
    if card == COMMANDER:
        state.commander_in_play = True
        state.commander_cast_turn = state.turn
        log.append({"action": "cast_commander", "turn": state.turn})
    _apply_etb(state, card, log)

def cast_spell(state: GameState, card: str, log: List[Dict]):
    state.hand.remove(card)

    if card == "Champions of the Perfect":
        # Custo adicional real pago de verdade (ver _champions_of_the_perfect_exile_candidate/can_cast).
        exiled = _champions_of_the_perfect_exile_candidate(state)
        if exiled in state.hand:
            state.hand.remove(exiled)
        elif exiled in state.battlefield:
            state.battlefield.remove(exiled)
        state.champions_of_the_perfect_costs_paid += 1
        log.append({"trigger": "champions_of_the_perfect_exile_cost", "exiled": exiled, "turn": state.turn})

    _creature_cast_engines_trigger(state, card, log)
    state.spells_cast += 1
    state.mana_spent_this_turn += effective_mv(state, card)

    if "Instant" in C(card).types or "Sorcery" in C(card).types:
        state.graveyard.append(card)
    else:
        state.battlefield.append(card)
        if "Creature" in C(card).types:
            state.creature_cast_turn[card] = state.turn

    if has_tag(card, "ramp"):
        state.ramp_pieces_in_play += 1
    if has_tag(card, "removal") or has_tag(card, "removal_repeatable"):
        state.removal_cast += 1

    _apply_etb(state, card, log)
    log.append({"action": "cast", "card": card, "turn": state.turn})

def _apply_etb(state: GameState, card: str, log: List[Dict]):
    # Gatilho do proprio Thranduil: elfo lendario entra -> compra 2, descarta 1.
    # Roaming Throne (Elf escolhido) faz o gatilho disparar uma vez A MAIS -
    # e um segundo disparo completo (compra 2 + descarta 1 de novo), nao so
    # dobrar os numeros de um disparo so.
    if state.commander_in_play and card != COMMANDER and C(card).is_legendary_elf:
        times = 2 if state.roaming_throne_active() else 1
        for i in range(times):
            state.draw(2, source="Thranduil ETB" if i == 0 else "Thranduil ETB (Roaming Throne dobra)")
            state.thranduil_legendary_elf_triggers += 1
            if i == 1:
                state.roaming_throne_doublings += 1
            if state.hand:
                state.hand.sort(key=lambda c: -C(c).mv)
                discarded = state.hand.pop(0)
                state.graveyard.append(discarded)
                if is_elf(discarded) and discarded != COMMANDER:
                    pass  # ja rastreado via mill() pra fontes de mill; descarte manual nao conta como "milhado"
        log.append({"trigger": "thranduil_legendary_elf", "card": card, "times": times, "turn": state.turn})

    if card == "Edric, Spymaster of Trest":
        state.edric_was_cast = True
        state.edric_in_play = True
        # Premissa explicita (pedida por voce): sobrevive em media 2 dos seus turnos
        # antes de cair pra remocao pontual - e alvo obvio assim que o motor liga.
        lifespan = state.rng.randint(1, 2 * ASSUMED_EDRIC_LIFESPAN_TURNS_MEAN - 1)
        state.edric_last_turn_alive = state.turn + lifespan - 1
        log.append({"action": "edric_enters", "turn": state.turn, "assumed_lifespan_turns": lifespan})

    # Tyvar, Jubilant Brawler: planeswalker, entra com 3 lealdade. Premissa
    # (mesma classe de "sempre usa a linha de maior valor" ja aplicada a
    # outros planeswalkers/ativadas neste repositorio): ativa o -2 no
    # proprio turno que resolve (3-2=1, legal) em vez do +1 (so untap),
    # porque reanimar um corpo real vale mais que guardar lealdade num
    # goldfish solo sem ataques de oponente pra remover o PW. "Mill three
    # cards, then you may return a creature card with mana value 2 or less
    # from your graveyard to the battlefield."
    if card == "Tyvar, Jubilant Brawler":
        state.mill(3)
        candidates = [c for c in state.graveyard if is_creature(c) and C(c).mv <= 2]
        if candidates:
            candidates.sort(key=lambda c: -C(c).mv)  # devolve a mais cara dentro do limite
            best = candidates[0]
            state.graveyard.remove(best)
            state.battlefield.append(best)
            state.creature_cast_turn[best] = state.turn
            state.tyvar_jubilant_reanimations += 1
            log.append({"trigger": "tyvar_jubilant_reanimate", "returned": best, "turn": state.turn})

    # GY fill (mill). Se a fonte e criatura Elfo (Lluwen: "When Lluwen enters,
    # mill four cards"), o Roaming Throne dobra o gatilho (mill de novo). Nao
    # dobra fontes nao-criatura como Awaken the Honored Dead (Saga) ou Buried
    # Alive (Sorcery) - Roaming Throne so afeta gatilho de CRIATURA.
    if C(card).mill_amount > 0:
        state.mill(C(card).mill_amount)
        times_mill = 1
        if is_creature(card) and is_elf(card) and state.roaming_throne_active():
            state.mill(C(card).mill_amount)
            state.roaming_throne_doublings += 1
            times_mill = 2
        log.append({"trigger": "mill", "card": card, "amount": C(card).mill_amount, "times": times_mill, "turn": state.turn})

    # Buried Alive: mill dedicado (nao e mill aleatorio, mas modelado como tal pra simplificar)
    if card == "Buried Alive":
        pass  # ja coberto por mill_amount acima

    # Awaken the Honored Dead, capitulo III (comprimido pro cast - ver nota
    # no add()): descarta a pior carta da mao, devolve a melhor
    # criatura/terreno do cemiterio pra mao.
    if card == "Awaken the Honored Dead" and state.hand:
        state.hand.sort(key=lambda c: -C(c).mv)
        discarded = state.hand.pop(0)
        state.graveyard.append(discarded)
        candidates = [c for c in state.graveyard if is_creature(c) or is_land(c)]
        if candidates:
            candidates.sort(key=lambda c: -C(c).mv)
            best = candidates[0]
            state.graveyard.remove(best)
            state.hand.append(best)
            state.awaken_honored_dead_returns += 1
            log.append({"trigger": "awaken_honored_dead_return", "discarded": discarded, "returned": best, "turn": state.turn})

    # Finale of Devastation com X>=10 tratado como finisher burst direto (raro, poucas vezes acontece)
    if card == "Finale of Devastation" and total_mana(state) >= 12:
        state.finishers_activated.append("Finale of Devastation (X>=10)")
        if state.finisher_turn is None:
            state.finisher_turn = state.turn

    if card in {"Kindred Summons", "Bloodline Bidding"}:
        state.finishers_activated.append(card)
        if state.finisher_turn is None:
            state.finisher_turn = state.turn

    # Trystan's Command: "Choose two." Premissa (goldfish solo, sem
    # oponente): sempre escolhe copiar Elfo + recursao de GY (os 2 modos
    # com valor real quantificavel sem alvo de oponente).
    if card == "Trystan's Command":
        non_legendary_elves = [c for c in state.battlefield
                                if is_elf(c) and is_creature(c) and not C(c).is_legendary_elf]
        if non_legendary_elves:
            non_legendary_elves.sort(key=lambda c: -C(c).mv)
            copied = non_legendary_elves[0]
            state.battlefield.append(copied)
            state.trystans_command_copy_tokens += 1
            log.append({"trigger": "trystans_command_copy", "copied": copied, "turn": state.turn})
        gy_permanents = [c for c in state.graveyard if is_creature(c) or is_land(c)]
        if gy_permanents:
            gy_permanents.sort(key=lambda c: -C(c).mv)
            returned = gy_permanents[:2]
            for c in returned:
                state.graveyard.remove(c)
                state.hand.append(c)
            state.trystans_command_gy_returns += len(returned)
            log.append({"trigger": "trystans_command_gy_return", "returned": returned, "turn": state.turn})

    # Achado real 2026-09-01 (leitura linha-a-linha, "compile TUDO"): as 4
    # tags a seguir (card_selection/draw_burst/wipe_asymmetric/bounce_asymmetric)
    # so apareciam no proprio add() -- nunca despachadas em lugar nenhum.

    if card == "Eclipsed Elf":
        # Oraculo real: "When this creature enters, look at the top four
        # cards of your library. You may reveal an Elf, Swamp, or Forest
        # card from among them and put it into your hand. Put the rest on
        # the bottom of your library in a random order."
        top4 = state.library[:4]
        del state.library[:4]
        hit = next((c for c in top4 if is_elf(c) or c in LAND_SUBTYPES["Forest"] or c in LAND_SUBTYPES["Swamp"]), None)
        if hit:
            top4.remove(hit)
            state.hand.append(hit)
            state.eclipsed_elf_hits += 1
            log.append({"trigger": "eclipsed_elf_hit", "card": hit, "turn": state.turn})
        state.rng.shuffle(top4)
        state.library.extend(top4)

    if card == "Harmonized Crescendo":
        # Oraculo real: "Convoke. Choose a creature type. Draw a card for
        # each permanent you control of that type." Tipo escolhido = Elfo
        # (tema central do deck). Convoke (tap creatures pra ajudar a pagar)
        # nao e modelado -- este arquivo nao rastreia criaturas tapadas pra
        # mana em NENHUM outro lugar (limitacao estrutural do motor de mana
        # como um todo, nao um recorte especifico desta carta); paga o
        # custo cheio em mana normal, ja coberto por effective_mv/cast_spell.
        elf_permanents = sum(1 for c in state.battlefield if is_elf(c))
        if elf_permanents > 0:
            got = state.draw(elf_permanents, source="Harmonized Crescendo")
            state.harmonized_crescendo_draws += got
            log.append({"trigger": "harmonized_crescendo_draw", "n": got, "turn": state.turn})

    if card == "Kindred Dominance":
        # Oraculo real: "Choose a creature type. Destroy all creatures
        # that aren't of the chosen type." Tipo escolhido = Elfo. Mesma
        # convencao ja aplicada consistentemente nesta sessao (Rat King,
        # Verminister: Kindred Dominance/Swarmyard Massacre/Damnation) pra
        # wipes assimetricos sem oponente real: destruiria as PROPRIAS
        # criaturas nao-Elfo sem nenhum ganho equivalente (nenhum piloto
        # racional faria isso de proposito) -- conta como "conjuravel"
        # (mana gasta, metrica de interacao via removal_cast ja soma pelo
        # cast_spell), sem o efeito de destruicao no proprio board.
        state.kindred_dominance_cast += 1

    if card == "Raise the Palisade":
        # Oraculo real: "Choose a creature type. Return all creatures that
        # aren't of the chosen type to their owners' hands." Tipo escolhido
        # = Elfo. Mesma logica do Kindred Dominance acima (bounce
        # assimetrico das PROPRIAS criaturas nao-Elfo, sem oponente real
        # pra justificar) -- conjuravel, sem o efeito no proprio board.
        state.raise_the_palisade_cast += 1

def _elrond_ability_activated(state: GameState, source: str, log: List[Dict]):
    # Elrond: "Whenever you activate an ability of a creature, draw a card.
    # This ability triggers only once each turn." Roaming Throne dispara
    # essa UNICA instancia de novo (nao permite burlar o "1x/turno" da
    # propria carta gerando um novo disparo por ativacao subsequente).
    if not state.has("Elrond, Moon-Reader") or state.elrond_triggered_this_turn:
        return
    state.elrond_triggered_this_turn = True
    times_rt = 2 if state.roaming_throne_active() else 1
    for i in range(times_rt):
        state.draw(1, source=f"Elrond ({source})" if i == 0 else f"Elrond ({source}, Roaming Throne dobra)")
        state.elrond_draws += 1
    if times_rt == 2:
        state.roaming_throne_doublings += 1
    log.append({"trigger": "elrond_draw", "source": source, "times": times_rt, "turn": state.turn})

def try_trystan_transform(state: GameState, log: List[Dict]):
    """Trystan, Callous Cultivator // Trystan, Penitent Culler (layout
    `transform`, achado real 2026-08-31 - varredura de nomes de carta
    multi-face em todo o repositorio, motivada pelo usuario questionando
    se a lista estava 100% auditada). O nome estava truncado (so' a face
    da frente cadastrada) e so' o mill-3 do ETB (tag generica `mill`,
    compartilhada com Lluwen) estava modelado - a habilidade de
    transformar em si nunca existia. Oraculo real:

    Callous Cultivator (frente): "Whenever this creature enters or
    transforms into Trystan, Callous Cultivator, mill three cards. Then
    if there is an Elf card in your graveyard, you gain 2 life. At the
    beginning of your first main phase, you may pay {B}. If you do,
    transform Trystan."
    Penitent Culler (verso): "Whenever this creature transforms into
    Trystan, Penitent Culler, mill three cards, then you may exile an Elf
    card from your graveyard. If you do, each opponent loses 2 life. At
    the beginning of your first main phase, you may pay {G}. If you do,
    transform Trystan."

    Motor de valor repetivel barato (1 mana colorida por turno) - heuristica
    "maximiza valor sempre" ja usada no resto do arquivo: transforma toda
    vez que a cor certa esta disponivel. "Elfo no cemiterio" usa o mesmo
    proxy estatistico (`elves_milled_to_gy`) ja estabelecido no resto do
    arquivo pra essa mesma pergunta (nao ha rastreamento carta-a-carta real
    do cemiterio pra isso). Vida nao e' um total agregado rastreado neste
    simulador (nenhuma outra carta do deck rastreia isso) - os dois lados
    contam como EVENTOS (`trystan_lifegain_events`/`trystan_drain_events`),
    nao como total de vida ganha/perdida.
    """
    name = "Trystan, Callous Cultivator // Trystan, Penitent Culler"
    if not state.has(name):
        return
    needed_color = "G" if state.trystan_transformed else "B"
    if remaining_mana(state) < 1 or color_sources(state, needed_color) < 1:
        return
    state.mana_spent_this_turn += 1
    state.trystan_transformed = not state.trystan_transformed
    state.trystan_transforms_total += 1

    # "mill three cards" - gatilho triggered de uma criatura Elfo, dobrado
    # pelo Roaming Throne igual ao mill do ETB (mesma checagem ja usada no
    # dispatch generico de mill_amount acima).
    state.mill(3)
    if state.roaming_throne_active() and is_elf(name):
        state.mill(3)
        state.roaming_throne_doublings += 1

    if state.trystan_transformed:
        # virou Penitent Culler: pode exilar um Elfo do cemiterio pra
        # cada oponente perder 2 de vida.
        if state.elves_milled_to_gy > 0:
            state.trystan_drain_events += 1
            log.append({"trigger": "trystan_penitent_drain", "turn": state.turn})
    else:
        # voltou pra Callous Cultivator: ganha 2 de vida se houver Elfo no cemiterio.
        if state.elves_milled_to_gy > 0:
            state.trystan_lifegain_events += 1
            log.append({"trigger": "trystan_callous_lifegain", "turn": state.turn})

    log.append({"trigger": "trystan_transform", "turn": state.turn,
                "now": "Penitent Culler" if state.trystan_transformed else "Callous Cultivator"})


def try_imperious_perfect(state: GameState, log: List[Dict]):
    """"{G}, {T}: Create a 1/1 green Elf Warrior creature token." Achado
    real 2026-08-28 (auditoria de checklist de mecanica): tagueada
    "token_maker" mas activation_cost nunca setado (default 0), e
    activate_finishers() pula qualquer carta com cost<=0 - nunca
    disparava. {T} = 1 ativacao por turno.
    Achado real 2026-08-30 (auditoria completa de oraculo): a dobra de
    Roaming Throne aplicada aqui estava ERRADA - RT so' dobra habilidade
    TRIGGERED ("if a triggered ability... triggers, it triggers an
    additional time"), nunca ativada. Isso e' uma habilidade ativada
    ({G},{T}: efeito), nunca deveria ter sido dobrada. Removido."""
    if "Imperious Perfect" not in state.battlefield:
        return
    if not _dork_ready(state, "Imperious Perfect"):
        return
    if remaining_mana(state) < 1 or color_sources(state, "G") < 1:
        return
    state.mana_spent_this_turn += 1
    state.battlefield.append("Elf Warrior Token")
    state.imperious_perfect_tokens += 1
    log.append({"trigger": "imperious_perfect_token", "turn": state.turn})


def try_agathas_soul_cauldron(state: GameState, log: List[Dict]):
    """Agatha's Soul Cauldron, {T}: "Exile target card from a graveyard.
    When a creature card is exiled this way, put a +1/+1 counter on target
    creature you control." Achado real 2026-08-29: cadastrada so com tag
    "gy_hate", zero efeito implementado. Sua propria GY e o unico alvo real
    no goldfish solo (sem oponente). O static "creatures you control with
    +1/+1 counters have all activated abilities of all creature cards
    exiled with this" NAO e modelado numericamente - efeito qualitativo
    demais pra esse simulador (mesma classe de simplificacao ja documentada
    em Smuggler's Surprise/Scalelord Reckoner); so o contador concreto e
    contabilizado."""
    if "Agatha's Soul Cauldron" not in state.battlefield:
        return
    gy_creatures = [c for c in state.graveyard if is_creature(c)]
    if not gy_creatures:
        return
    gy_creatures.sort(key=lambda c: -C(c).mv)
    best = gy_creatures[0]
    state.graveyard.remove(best)
    state.agathas_cauldron_counters += 1
    log.append({"trigger": "agathas_cauldron_exile", "exiled": best, "turn": state.turn})


def try_immaculate_magistrate(state: GameState, log: List[Dict]):
    """Immaculate Magistrate, {T}: "Put a +1/+1 counter on target creature
    for each Elf you control." Achado real 2026-08-30: estava marcada com a
    tag "elf_scaling" errada (tratada como mana dork, nunca produziu mana
    de verdade - ver correcao no add()). {T} = 1 ativacao por turno, sem
    custo de mana. E' habilidade ATIVADA, nao triggered - Roaming Throne
    nunca dobra (mesmo achado de bug aplicado ao Imperious Perfect, ver
    try_imperious_perfect())."""
    if "Immaculate Magistrate" not in state.battlefield:
        return
    if not _dork_ready(state, "Immaculate Magistrate"):
        return
    elves = sum(1 for c in state.battlefield if is_elf(c))
    if elves <= 0:
        return
    state.immaculate_magistrate_counters += elves
    log.append({"trigger": "immaculate_magistrate_counters", "amount": elves, "turn": state.turn})


def try_fauna_shaman(state: GameState, log: List[Dict]):
    """Fauna Shaman, {G}, {T}, Discard a creature card: Search your library
    for a creature card, reveal it, put it into your hand, then shuffle.
    Achado real 2026-08-30 (auditoria completa de oraculo): tagueada
    "tutor" mas zero efeito implementado ate agora - mesma classe de tag
    morta ja corrigida em Imperious Perfect/Immaculate Magistrate."""
    if "Fauna Shaman" not in state.battlefield:
        return
    if not _dork_ready(state, "Fauna Shaman"):
        return
    discardable = [c for c in state.hand if is_creature(c)]
    if not discardable or remaining_mana(state) < 1:
        return
    library_creatures = [c for c in state.library if is_creature(c)]
    if not library_creatures:
        return
    discardable.sort(key=lambda c: C(c).mv)  # descarta a pior criatura da mao
    discarded = discardable[0]
    state.hand.remove(discarded)
    state.graveyard.append(discarded)
    state.mana_spent_this_turn += 1
    library_creatures.sort(key=lambda c: -C(c).mv)  # tutora a melhor disponivel
    target = library_creatures[0]
    state.library.remove(target)
    state.hand.append(target)
    state.rng.shuffle(state.library)
    state.fauna_shaman_tutors += 1
    log.append({"trigger": "fauna_shaman_tutor", "discarded": discarded, "tutored": target, "turn": state.turn})


def try_prime_speaker_vannifar(state: GameState, log: List[Dict]):
    """Prime Speaker Vannifar, {T}, Sacrifice another creature: Search your
    library for a creature card with mana value equal to 1 plus the
    sacrificed creature's mana value, put that card onto the battlefield,
    then shuffle. Achado real 2026-08-30: tag "tutor"/"sac_outlet" sem
    nenhum efeito implementado."""
    if "Prime Speaker Vannifar" not in state.battlefield:
        return
    if not _dork_ready(state, "Prime Speaker Vannifar"):
        return
    sac_candidates = [c for c in state.battlefield if is_creature(c) and c != "Prime Speaker Vannifar"]
    if not sac_candidates:
        return
    # Achado real 2026-09-21 (mesma classe de bug ja' corrigida em Vihaan/
    # Beorn nesta sessao): o pool de sacrificio nao deprioritizava o
    # COMANDANTE -- ela e' sempre a criatura mais BARATA em relacao aos
    # corpos tutorados por esta mesma habilidade (MV5 costuma perder pra
    # dorks/utility de MV1-2), entao seria escolhida "pra maximizar o alvo
    # buscado" com frequencia real. Agravante: a remocao original era
    # `state.battlefield.remove` cru, SEM graveyard.append e SEM resetar
    # `commander_in_play` -- ela sumiria do jogo pra sempre, nunca
    # recastavel. Corrigido: prefere sacrificar qualquer coisa QUE NAO seja
    # o comandante; so' cai pra ela como ultimo recurso se for a UNICA
    # criatura elegivel (mesmo padrao do Natural Order do Beorn), e a
    # remocao agora passa por `remove_permanent` (CR 903.9a correta).
    non_commander = [c for c in sac_candidates if c != COMMANDER]
    pool = non_commander if non_commander else sac_candidates
    pool.sort(key=lambda c: C(c).mv)  # sacrifica a de menor valor pra maximizar o alvo buscado
    sacrificed = pool[0]
    target_mv = C(sacrificed).mv + 1
    library_targets = [c for c in state.library if is_creature(c) and C(c).mv == target_mv]
    if not library_targets:
        return
    remove_permanent(state, sacrificed, source="vannifar_sacrifice")
    library_targets.sort(key=lambda c: -C(c).mv)
    target = library_targets[0]
    state.library.remove(target)
    state.battlefield.append(target)
    state.creature_cast_turn[target] = state.turn
    state.rng.shuffle(state.library)
    state.vannifar_evolves += 1
    log.append({"trigger": "vannifar_evolve", "sacrificed": sacrificed, "found": target, "turn": state.turn})


def try_eladamri(state: GameState, log: List[Dict]):
    """Eladamri, Korvecdal, {G}, {T}, Tap two untapped creatures you
    control: Reveal a card from your hand or the top of your library. If
    you reveal a creature card this way, put it onto the battlefield.
    Achado real 2026-08-30: tag "tutor_passive" sem nenhum efeito
    implementado. Simplificacoes documentadas: (1) o custo real de
    "tap two untapped creatures" e aproximado por "3+ criaturas em campo
    (Eladamri + 2 outras)" - este simulador nao rastreia estado
    tapped/untapped por criatura individual, mesmo nivel de abstracao ja
    usado no resto do arquivo; (2) so' o modo "reveal a card from your
    hand" e modelado (mais seguro/melhor que revelar do topo aleatorio da
    biblioteca). (3) A estatica "may cast creature spells from the top of
    your library" AGORA esta implementada (pedido explicito do usuario
    2026-08-30, "efeito de todas as criaturas") - ver try_eladamri_library_top(),
    chamada a cada iteracao do loop de cast em main_phase."""
    if "Eladamri, Korvecdal" not in state.battlefield:
        return
    if not _dork_ready(state, "Eladamri, Korvecdal"):
        return
    other_creatures = sum(1 for c in state.battlefield if is_creature(c) and c != "Eladamri, Korvecdal")
    if other_creatures < 2 or remaining_mana(state) < 1:
        return
    hand_creatures = [c for c in state.hand if is_creature(c)]
    if not hand_creatures:
        return
    state.mana_spent_this_turn += 1
    hand_creatures.sort(key=lambda c: -C(c).mv)
    target = hand_creatures[0]
    state.hand.remove(target)
    state.battlefield.append(target)
    state.creature_cast_turn[target] = state.turn
    state.eladamri_free_creatures += 1
    log.append({"trigger": "eladamri_free_creature", "card": target, "turn": state.turn})


def try_elrond_flicker(state: GameState, log: List[Dict]):
    """Elrond, Moon-Reader, "{5}{U}{U}: Exile up to two other target
    nonland permanents you control. Return those cards to the battlefield
    under their owner's control at the beginning of the next end step."
    Achado real 2026-08-30 (pedido explicito: "efeito de todas as
    criaturas implementado"). Simplificacao documentada: resolvido no
    mesmo momento do cast em vez de esperar o fim do turno (mesmo nivel de
    compressao temporal ja usado noutros efeitos "delayed" deste arquivo),
    e os 2 alvos "flickados" tem seus gatilhos de ETB re-disparados de
    verdade via _apply_etb/_creature_cast_engines_trigger - sem removÃªlos
    fisicamente do battlefield (nao muda a lista, so reaplica o efeito de
    entrada). Prioriza Elfos lendarios (redispara o "compre 2, descarte 1"
    do proprio Thranduil) e fontes de mill."""
    if "Elrond, Moon-Reader" not in state.battlefield or not _dork_ready(state, "Elrond, Moon-Reader"):
        return
    if remaining_mana(state) < 7 or color_sources(state, "U") < 2:
        return
    candidates = [c for c in state.battlefield
                  if c not in {"Elrond, Moon-Reader"} and not is_land(c)]
    if not candidates:
        return
    candidates.sort(key=lambda c: (C(c).is_legendary_elf, C(c).mill_amount), reverse=True)
    targets = candidates[:2]
    state.mana_spent_this_turn += 7
    for t in targets:
        # Remove-e-readiciona (exila e retorna de verdade) pra que gatilhos
        # do tipo "whenever ANOTHER creature enters" comparem contra o
        # estado correto (sem a propria carta ja contando como "outra").
        state.battlefield.remove(t)
        _creature_cast_engines_trigger(state, t, log)
        state.battlefield.append(t)
        state.creature_cast_turn[t] = state.turn
        _apply_etb(state, t, log)
    state.elrond_flickers += 1
    log.append({"trigger": "elrond_flicker", "targets": targets, "turn": state.turn})

def activate_finishers(state: GameState, log: List[Dict]):
    creatures_in_play = sum(1 for c in state.battlefield if is_creature(c))
    if creatures_in_play == 0:
        return

    # Thranduil, the Elvenking: "Thranduil has all activated abilities of
    # all Elf cards in your graveyard." Achado real 2026-08-30 (apontado
    # pelo usuario - faltava por completo, so a ETB "elfo lendario entra"
    # estava modelada). O corpo original NAO precisa estar vivo - Thranduil
    # "empresta" a habilidade de qualquer Elfo no seu cemiterio, pagando o
    # mesmo custo. Cobre as ativadas ja tagueadas (finisher_repeatable/
    # finisher_drain) achando o CARTAO no cemiterio em vez do battlefield -
    # ex.: Elvish Warmaster ("{5}{G}{G}: Elves you control get +2/+2 and
    # gain deathtouch") vira utilizavel via Thranduil mesmo morto/descartado.
    gy_borrow_sources = set()
    if state.commander_in_play:
        gy_borrow_sources = {c for c in state.graveyard if is_elf(c) and C(c).activation_cost > 0}

    # ordem das fontes emprestadas: a do cemiterio (antes: ordem do hash do set; com mana limitada a ordem decide qual finisher ativa)
    gy_borrow_order = [c for c in dict.fromkeys(state.graveyard) if c in gy_borrow_sources] if DETERMINISTIC_SET_ORDER_ENABLED else list(gy_borrow_sources)
    for card in list(state.battlefield) + gy_borrow_order:
        cost = C(card).activation_cost
        if cost <= 0:
            continue
        via_gy = card in gy_borrow_sources and card not in state.battlefield
        if has_tag(card, "finisher_repeatable") and remaining_mana(state) >= cost:
            state.mana_spent_this_turn += cost
            state.finishers_activated.append(card)
            if state.finisher_turn is None:
                state.finisher_turn = state.turn
            if via_gy:
                state.thranduil_gy_ability_borrows += 1
            log.append({"trigger": "finisher_activated", "card": card, "turn": state.turn, "via_thranduil_gy": via_gy})
            # Elrond ("whenever you activate an ability of a creature, draw a
            # card"): a habilidade emprestada pertence a Thranduil (que E uma
            # criatura em campo), nao ao cartao original no cemiterio - dispara
            # igual, via_gy ou nao (CR 602.5b, habilidade concedida pertence a
            # quem a ganhou).
            _elrond_ability_activated(state, card, log)
        elif has_tag(card, "finisher_drain") and card == "Jarad, Golgari Lich Lord" and remaining_mana(state) >= cost:
            state.mana_spent_this_turn += cost
            state.finishers_activated.append(card)
            if state.finisher_turn is None:
                state.finisher_turn = state.turn
            if via_gy:
                state.thranduil_gy_ability_borrows += 1
            log.append({"trigger": "finisher_activated", "card": card, "turn": state.turn, "via_thranduil_gy": via_gy})
            _elrond_ability_activated(state, card, log)
        elif card == "Lathril, Blade of the Elves" and not via_gy:
            elves_untapped_proxy = sum(1 for c in state.battlefield if is_elf(c))
            if elves_untapped_proxy >= 10:
                state.finishers_activated.append(card)
                if state.finisher_turn is None:
                    state.finisher_turn = state.turn
                _elrond_ability_activated(state, card, log)

# =========================================================
# COMBATE (Edric + tokens do Lathril via dano de combate)
# Simplificacao: sem doenca de invocacao e sem bloqueadores modelados (mesmo
# nivel de fidelidade que o combat_step do Beorn) - todas as criaturas em
# campo sao tratadas como atacando e conectando.
# =========================================================

def combat_step(state: GameState, log: List[Dict]):
    creatures = [c for c in state.battlefield if is_creature(c)]
    if not creatures:
        return

    if state.edric_in_play:
        # Edric e Elfo - Roaming Throne dobra cada instancia do gatilho dele
        # ("whenever A creature deals combat damage..." dispara 1x por criatura
        # que conecta; cada disparo individual dispara uma vez a mais).
        n = len(creatures)
        if state.roaming_throne_active():
            n *= 2
            state.roaming_throne_doublings += 1
        state.draw(n, source="Edric combat damage")
        state.combat_damage_draws += n
        log.append({"trigger": "edric_combat_draw", "turn": state.turn, "amount": n})
        if state.turn >= state.edric_last_turn_alive:
            if "Edric, Spymaster of Trest" in state.battlefield:
                state.battlefield.remove("Edric, Spymaster of Trest")
            state.edric_death_turn = state.turn
            state.edric_in_play = False
            log.append({"action": "edric_removed", "turn": state.turn})

    if state.has("Lathril, Blade of the Elves"):
        # Poder da Lathril (base 2) + aproximacao dos anthems de Elfo em campo (Elvish Archdruid,
        # Thranduil Sindarin Liege) - nao rastreamos +1/+1 counters individuais neste simulador.
        anthem_bonus = sum(1 for c in state.battlefield if has_tag(c, "anthem"))
        lathril_power = 2 + anthem_bonus
        # Lathril e Elfo - Roaming Throne dispara o gatilho dela uma vez a mais
        # (cria lathril_power tokens de novo, nao so dobra a contagem de uma vez so).
        times = 2 if state.roaming_throne_active() else 1
        if times == 2:
            state.roaming_throne_doublings += 1
        for _ in range(times):
            for _ in range(lathril_power):
                state.battlefield.append("Elf Warrior Token")
            state.lathril_tokens_created += lathril_power
        log.append({"trigger": "lathril_tokens", "turn": state.turn, "amount": lathril_power * times})

    if state.has("Glissa Sunslayer"):
        # Modal: draw+lose 1 life / destroy enchantment / remove counters.
        # So o modo "compre 1, perca 1 vida" tem efeito numerico modelavel
        # num goldfish solo sem permanentes de oponente pra remover/destruir -
        # os outros dois modos ficam sem alvo real nesse contexto.
        times_glissa = 2 if state.roaming_throne_active() else 1
        if times_glissa == 2:
            state.roaming_throne_doublings += 1
        for _ in range(times_glissa):
            state.draw(1, source="Glissa Sunslayer combat damage")
            state.glissa_draws += 1
        log.append({"trigger": "glissa_draw", "turn": state.turn, "times": times_glissa})

    if state.has("Tyvar the Bellicose"):
        # "Whenever one or more Elves you control attack, they gain deathtouch
        # until end of turn." Sem bloqueadores modelados nesse motor de combate
        # simplificado - sem efeito numerico, so contador de quantas vezes
        # disparou.
        times_tyvar = 2 if state.roaming_throne_active() else 1
        state.tyvar_bellicose_triggers += times_tyvar
        if times_tyvar == 2:
            state.roaming_throne_doublings += 1

# =========================================================
# RHYSTIC STUDY (depende de spells de oponentes - ver premissas no topo do arquivo)
# =========================================================

def apply_rhystic_study(state: GameState, log: List[Dict]):
    # Simplificado 2026-08-30 (pedido explicito do usuario): media fixa de
    # 1 compra por turno em que a Rhystic Study esta em campo, em vez do
    # modelo probabilistico anterior (2 oportunidades/turno x 50% de taxa
    # paga - que ja convergia pra essa mesma media no agregado, so com
    # variancia por partida desnecessaria). Mesma premissa "1 unidade de
    # valor por turno" aplicada a Smothering Tithe no Ur-Dragon.
    if not state.has("Rhystic Study"):
        return
    state.rhystic_study_opportunities += 1
    state.draw(1, source="Rhystic Study")
    state.rhystic_study_draws += 1

# =========================================================
# REMOCAO CENTRAL (modo de resiliencia) — 2026-09-21
# =========================================================

def remove_permanent(state: GameState, name: str, source: str = "opponent"):
    """Ponto central de remocao de permanente NOMEADO do campo por acao de
    OPONENTE (wipe/remocao do modo de resiliencia, 2026-09-21 -- porte do
    design ja' validado em Megatron/Ur-Dragon/Hei Bai/Edgar Markov/Ulalek/
    Toph/Prismatic Bridge/Maralen/Rat King Verminister/Vihaan/Nekusar/
    Azula/Beorn, ja' incorporando desde o inicio a correcao de CR 903.9a
    validada nesta sessao). Tambem usada pelo fix real de
    `try_prime_speaker_vannifar` (sacrificio VOLUNTARIO da propria mesa,
    nao remocao de oponente -- mas a mesma logica de comandante->zona de
    comando se aplica igual).

    Comandante: CR 903.9a (cemiterio/exilio, o caso de MORTE) e' ACAO
    BASEADA EM ESTADO (CR 704), NAO substituicao. Thranduil vai pro
    cemiterio DE VERDADE primeiro (CR 700.4, 'dies'), so' DEPOIS e'
    removida de la' pra representar a escolha do dono de move-la pra zona
    de comando -- e CR 903.8 (taxa de comandante, ja' modelada em
    `effective_mv` via `state.commander_cast_count`) cobra +{2} por cast
    anterior a partir da proxima vez que ela for recomprada.

    'Elf Warrior Token' (unico token nomeado deste deck -- gerado por
    Lathril em combate e por Thranduil, Sindarin Liege via landfall): vive
    como entrada de string normal em `state.battlefield`, uma por copia --
    `.remove(name)` ja remove exatamente 1 instancia fisica de cada vez,
    sem necessidade de bucket agregado separado (mesmo padrao do 'Bear
    Token' do Beorn)."""
    if name not in state.battlefield:
        return
    state.battlefield.remove(name)
    state.graveyard.append(name)
    if name == COMMANDER:
        if name in state.graveyard:
            state.graveyard.remove(name)
        state.commander_in_play = False


# =========================================================
# MODO DE RESILIENCIA (interacao de oponente) — 2026-09-21
# =========================================================
# Porte completo do design FINAL ja' validado nos outros decks desta
# sessao (Megatron/Ur-Dragon/Hei Bai/Edgar Markov/Ulalek/Toph/Prismatic
# Bridge/Maralen/Rat King Verminister/Vihaan/Nekusar/Azula/Beorn). 7
# categorias padronizadas (removal/attack/discard/wipe/graveyard-wipe/
# graveyard-snipe/counterspell), 1 rolagem "algum wipe acontece" + escolha
# ponderada de 1 TIPO so', gate de atencao por oponente, supressao de
# ataque pos-wipe simetrico.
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
    board_impact = sum(1 for c in state.battlefield if not is_land(c))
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
# Pesos relativos de cada TIPO de sweeper (criatura/artefato/
# encantamento) -- design final ja' validado nos outros decks: 1 rolagem
# "algum wipe acontece" (soma dos 3 pesos) + SO' DEPOIS escolha ponderada
# de qual TIPO, restrita aos tipos com pelo menos 1 alvo legal em campo.
WIPE_TYPE_WEIGHTS = {
    "creature": BOARD_WIPE_CHANCE_FACTOR,
    "artifact": ARTIFACT_WIPE_CHANCE_FACTOR,
    "enchantment": ENCHANTMENT_WIPE_CHANCE_FACTOR,
}
TOTAL_WIPE_CHANCE_FACTOR = sum(WIPE_TYPE_WEIGHTS.values())

INTERACTION_ENGINE_PRIORITY = [
    "Rhystic Study",
    "Roaming Throne",
    "Priest of Titania",
    "Elvish Archdruid",
    "Imperious Perfect",
    "Marwyn, the Nurturer",
    "Selvala, Heart of the Wilds",
    "Oversold Cemetery",
    "Immaculate Magistrate",
    "Dionus, Elvish Archdruid",
]
# Lista curada por prioridade (a mais critica primeiro) -- so' cartas que
# sao motor RECORRENTE de valor (draw engine/anthem+ramp que escala com
# Elfos/dobra de gatilho repetivel/recursao repetivel de cemiterio), nao
# corpos grandes isolados nem finishers de 1 uso. Bloodline Bidding/
# Kindred Summons/Finale of Devastation ficam DE FORA de proposito -- sao
# "finisher_burst"/tutor de 1 tiro, ja gastam seu valor no momento em que
# resolvem, remocao pontual neles nao rouba NADA recorrente. O proprio
# Thranduil fica DE FORA de proposito -- ja' tem categoria dedicada
# (`try_smart_opponent_counter`, mira o CAST dela especificamente) e
# remocao pontual nao a mata de verdade mesmo (vai pra zona de comando
# via `remove_permanent`, recastavel depois pagando a taxa CR 903.8 de
# novo), entao um oponente esperto prefere gastar a remocao pontual numa
# peca irrecuperavel.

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
    arquivo nao modela bloqueio de um oponente de verdade, so' gatilhos de
    'EU ataquei'). Sempre conecta em `state.life`.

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
    comandante->zona de comando, CR 903.9a). Thranduil e' uma Creature
    (nunca artefato/encantamento), entao so' e' alvo do wipe de criatura --
    exatamente como deveria (ela genuinamente morre nesse caso, so' depois
    volta pra zona de comando, taxada +{2} na proxima vez).

    Design de 2 passos (nao 3 rolagens independentes): 1) rola 1x se ALGUM
    wipe acontece esse turno de oponente, chance = `interaction_chance() *
    TOTAL_WIPE_CHANCE_FACTOR`; 2) SO' se isso disparar, escolhe qual TIPO
    de sweeper via escolha ponderada (`state.interaction_rng.choices`)
    restrita aos tipos que tem pelo menos 1 alvo legal em campo. 'Elf
    Warrior Token' (unico token nomeado) e' capturado normalmente pelo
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
    Oversold Cemetery/Tyvar Jubilant Brawler/Trystan's Command modo 2/
    Awaken the Honored Dead/Takenuma Channel/Agatha's Soul Cauldron e a
    propria habilidade do comandante ('has all activated abilities of all
    Elf cards in your graveyard') todos dependem do cemiterio."""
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
    """Counterspell -- so' mira a conjuracao do proprio Thranduil (mesma
    logica dos outros decks: o motor inteiro do deck depende dela resolver
    -- draw/discard de elfo lendario, habilidades emprestadas do
    cemiterio, escala de Roaming Throne). Chamada de dentro de
    `_resolve_cast()` no exato momento do cast do comandante (unica funcao
    que de fato coloca o comandante em campo, ver seus 2 call sites em
    `main_phase()`) -- nao do loop de `simulate_one_with_interaction`, so'
    faz sentido no exato momento do cast, dentro do MEU turno."""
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


def simulate_one_with_interaction(seed: int, turns: int = 8) -> GameState:
    """Mesmo goldfish de `simulate_one`, mas com `NUM_OPPONENTS` turnos de
    oponente de verdade simulados (`try_smart_opponent_turn`) a cada
    rodada entre os meus turnos. Counterspell (7a categoria) NAO mora
    neste loop -- ver `try_smart_opponent_counter`, chamada de dentro de
    `_resolve_cast()` no exato momento do cast do comandante.

    NUNCA chamado por `run_batch`/`simulate_one` padrao (nem o loop aqui,
    nem o counter dentro de `_resolve_cast` -- ambos ficam inertes sem
    `interaction_rng`). Retorna o `GameState` bruto (nao um dict resumido
    como `simulate_one`), mesma convencao dos outros decks, pra inspecao
    detalhada das metricas de resiliencia."""
    rng = random.Random(seed)
    deck = parse_decklist(DECKLIST_TEXT)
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
    """Batch do modo de resiliencia -- reporta so' as metricas relevantes
    pra 'o motor aguenta perder a peca central?', nao duplica o relatorio
    inteiro do `run_batch` padrao."""
    states = [simulate_one_with_interaction(seed_base + i, turns=turns) for i in range(n)]

    def avg(vals):
        return sum(vals) / len(vals) if vals else 0.0

    print(f"n={n}, seed_base={seed_base}, turns={turns} (MODO RESILIENCIA -- wipe + graveyard hate + "
          f"remocao + ataque + discard aleatorio + counterspell de oponente)")
    print(f"Avg counterspells sofridos (so' mira a conjuracao do Thranduil): "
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


# =========================================================
# TURN STRUCTURE
# =========================================================

INTERACTION_TAGS = {"removal", "removal_artifact", "removal_enchantment", "removal_exile"}

def try_use_own_interaction(state: GameState, log: List[Dict]):
    """Correcao 2026-08-30 (usuario apontou que eu tinha entendido errado
    o pedido anterior): "era para o goldfish usar a carta de interacao na
    NOSSA mao uma vez a cada tres turnos, seja counterspell ou remocao" -
    nao o oponente removendo NOSSAS permanentes (mecanica anterior,
    apply_opponent_interaction, removida). A cada 3 turnos, se a mao tiver
    uma carta de remocao/interacao castavel, ela e conjurada de verdade
    (via cast_spell - gasta mana, sai da mao, conta em removal_cast) -
    representa que um alvo real apareceu nesse ritmo, em vez de ficar
    parada na mao pra sempre (o problema que a Correcao anterior do
    Ur-Dragon ja tinha documentado: cartas de remocao competindo por
    prioridade contra ameacas reais sem alvo real pra justificar, ou
    ficando 100% de fora do cast). Thranduil nao tem counterspell na
    lista (conferido via oraculo completo) - so remocao mesmo."""
    if state.turn % 3 != 0:
        return
    candidates = [c for c in state.hand
                  if (C(c).tags & INTERACTION_TAGS) and can_cast(state, c)]
    if not candidates:
        return
    candidates.sort(key=lambda c: effective_mv(state, c))
    cast_spell(state, candidates[0], log)
    state.own_interaction_used += 1


def try_takenuma_channel(state: GameState, log: List[Dict]):
    """Achado real 2026-09-01 (leitura linha-a-linha, "compile TUDO"): o
    proprio cabecalho do add() de Takenuma (achado 2026-08-30) ja
    documentava a Channel como deferida ("decisao de escopo... fica pra
    uma rodada dedicada") -- exatamente o tipo de adiamento que o pedido
    do usuario agora cobre. Oraculo real: "Channel -- {3}{B}, Discard this
    card: Mill three cards, then return a creature or planeswalker card
    from your graveyard to your hand. This ability costs {1} less to
    activate for each legendary creature you control." So vale descartar
    o terreno em vez de joga-lo (chamada ANTES de play_land) quando sobra
    OUTRO terreno na mao nesse turno, pra nao perder o land drop.
    `is_legendary_elf` cobre exatamente "legendary creature voce controla"
    nesta lista -- conferido via Scryfall: TODAS as 21 criaturas lendarias
    do deck sao Elfos, sem excecao."""
    if not state.hand.count("Takenuma, Abandoned Mire"):
        return
    other_lands_in_hand = [c for c in state.hand if is_land(c) and c != "Takenuma, Abandoned Mire"]
    if not other_lands_in_hand:
        return
    legendary_ct = sum(1 for c in state.battlefield if C(c).is_legendary_elf)
    cost = max(0, 4 - legendary_ct)
    if remaining_mana(state) < cost:
        return
    state.hand.remove("Takenuma, Abandoned Mire")
    state.mana_spent_this_turn += cost
    state.mill(3)
    pool = [c for c in state.graveyard if is_creature(c) or "Planeswalker" in C(c).types]
    if pool:
        pool.sort(key=lambda c: -C(c).mv)
        best = pool[0]
        state.graveyard.remove(best)
        state.hand.append(best)
        state.takenuma_channel_activations += 1
        log.append({"trigger": "takenuma_channel", "returned": best, "cost": cost, "turn": state.turn})

def play_turn(state: GameState, turn: int, game_log: List[List[Dict]]):
    state.turn = turn
    state.land_played = False
    state.lands_played_this_turn = 0
    state.tapped_lands_this_turn = set()  # terreno tapped do turno anterior destrava agora
    state.mana_spent_this_turn = 0
    state.elrond_triggered_this_turn = False
    state.elvish_warmaster_triggered_this_turn = False

    log = [{"turn": turn, "phase": "start", "hand_size": len(state.hand),
            "battlefield_count": len(state.battlefield), "mana_est": total_mana(state)}]

    # Ruthless Winnower: "At the beginning of each player's upkeep, that
    # player sacrifices a non-Elf creature of their choice." No goldfish solo
    # so o SEU upkeep e modelado. Roaming Throne dobrar isso e RUIM pra voce
    # (sacrifica 2 em vez de 1) - flag explicito, nao e um beneficio como os
    # outros gatilhos.
    if state.has("Ruthless Winnower"):
        times_winnower = 2 if state.roaming_throne_active() else 1
        if times_winnower == 2:
            state.roaming_throne_doublings += 1
        for _ in range(times_winnower):
            non_elves = [c for c in state.battlefield if is_creature(c) and not is_elf(c)]
            if non_elves:
                non_elves.sort(key=lambda c: C(c).mv)  # sacrifica o de menor CMC primeiro
                state.battlefield.remove(non_elves[0])
                state.ruthless_winnower_self_sacs += 1
                log.append({"trigger": "ruthless_winnower_self_sac", "sacrificed": non_elves[0], "turn": turn})

    # Oversold Cemetery: "At the beginning of your upkeep, if there are four
    # or more creature cards in your graveyard, you may return a creature
    # card from your graveyard to your hand." Tag "recursion" existia desde a
    # Correcao pos-Beorn mas nunca tinha efeito real - so tutora, nunca
    # devolvia nada (mesma classe de bug do landfall que so logava).
    if state.has("Oversold Cemetery"):
        gy_creatures = [c for c in state.graveyard if is_creature(c)]
        if len(gy_creatures) >= 4:
            gy_creatures.sort(key=lambda c: -C(c).mv)  # devolve a mais cara (maior valor esperado)
            best = gy_creatures[0]
            state.graveyard.remove(best)
            state.hand.append(best)
            state.oversold_cemetery_returns += 1
            log.append({"trigger": "oversold_cemetery_return", "returned": best, "turn": turn})

    # Multiplayer (CR 103.8a): sempre compra, mesmo no T1.
    state.draw(1, source="normal")

    try_takenuma_channel(state, log)
    cast_landfall_payoffs_first(state, log)   # 2026-10-07: payoff de landfall antes do terreno (chave LANDFALL_PAYOFF_FIRST)
    play_land(state, log)
    play_land(state, log)  # 2a chamada: no-op a menos que Thranduil's Company habilite o 2o land drop

    # Color screw de azul: mana total ja daria pro comandante, mas falta fonte de U.
    if not state.commander_in_play and state.turn >= 3 and total_mana(state) >= C(COMMANDER).mv and color_sources(state, "U") < 1:
        state.blue_screw_turns += 1
        if state.first_blue_screw_turn is None:
            state.first_blue_screw_turn = state.turn
        log.append({"trigger": "blue_screw", "turn": state.turn})

    try_use_own_interaction(state, log)
    main_phase(state, log)
    try_horizon_land_sac(state, log)
    combat_step(state, log)
    apply_rhystic_study(state, log)
    state.cleanup_hand_size()

    log.append({"turn": turn, "phase": "end", "hand_size": len(state.hand),
                "battlefield_count": len(state.battlefield),
                "spells_cast": state.spells_cast})
    game_log.append(log)

# =========================================================
# SIMULATION
# =========================================================

def simulate_one(seed: int, turns: int = 8) -> Dict:
    rng = random.Random(seed)
    deck = parse_decklist(DECKLIST_TEXT)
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
    # usuario no Archidekt): 1o mulligan e' GRATIS, so' o 2o+ bota cartas.
    penalty = max(0, mulligans - 1)
    if penalty:
        # London mulligan (CR 103.5): as cartas vao pro FUNDO do grimorio,
        # sem embaralhar depois. CORRIGIDO 2026-09-24: havia um
        # `rng.shuffle(state.library)` aqui que devolvia as cartas do fundo
        # pra posicoes aleatorias (mesmo bug achado no Prismatic Bridge).
        bottoms = choose_bottom(state.hand, penalty)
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
        "ramp_pieces_in_play": state.ramp_pieces_in_play,
        "removal_cast": state.removal_cast,
        "cards_discarded_to_hand_size": state.cards_discarded_to_hand_size,
        "thranduil_legendary_elf_triggers": state.thranduil_legendary_elf_triggers,
        "cards_milled_total": state.cards_milled_total,
        "elves_milled_to_gy": state.elves_milled_to_gy,
        "trystan_transforms_total": state.trystan_transforms_total,
        "trystan_lifegain_events": state.trystan_lifegain_events,
        "trystan_drain_events": state.trystan_drain_events,
        "finishers_activated": len(state.finishers_activated),
        "finisher_turn": state.finisher_turn,
        "battlefield_count": len(state.battlefield),
        "hand_size": len(state.hand),
        "lands_played_total": state.lands_played_total,
        "payoff_first_casts": state.payoff_first_casts,
        "tapped_land_first_plays_total": state.tapped_land_first_plays_total,
        "tapped_land_skipped_for_play_total": state.tapped_land_skipped_for_play_total,
        "creature_engine_draws": state.creature_engine_draws,
        "combat_damage_draws": state.combat_damage_draws,
        "lathril_tokens_created": state.lathril_tokens_created,
        "rhystic_study_in_play": state.has("Rhystic Study"),
        "rhystic_study_draws": state.rhystic_study_draws,
        "rhystic_study_denied": state.rhystic_study_denied,
        "edric_was_cast": state.edric_was_cast,
        "edric_death_turn": state.edric_death_turn,
        "blue_screw_turns": state.blue_screw_turns,
        "first_blue_screw_turn": state.first_blue_screw_turn,
        "roaming_throne_in_play": state.has("Roaming Throne"),
        "roaming_throne_doublings": state.roaming_throne_doublings,
        "marwyn_counters": state.marwyn_counters,
        "landfall_elf_tokens": state.landfall_elf_tokens,
        "thranduils_company_counters": state.thranduils_company_counters,
        "imperious_perfect_tokens": state.imperious_perfect_tokens,
        "selvala_draws": state.selvala_draws,
        "elrond_draws": state.elrond_draws,
        "elvish_warmaster_tokens": state.elvish_warmaster_tokens,
        "glissa_draws": state.glissa_draws,
        "gwenna_counters": state.gwenna_counters,
        "high_perfect_morcant_triggers": state.high_perfect_morcant_triggers,
        "maralen_triggers": state.maralen_triggers,
        "ruthless_winnower_self_sacs": state.ruthless_winnower_self_sacs,
        "tyvar_bellicose_triggers": state.tyvar_bellicose_triggers,
        "oversold_cemetery_returns": state.oversold_cemetery_returns,
        "tyvar_jubilant_reanimations": state.tyvar_jubilant_reanimations,
        "agathas_cauldron_counters": state.agathas_cauldron_counters,
        "thranduil_gy_ability_borrows": state.thranduil_gy_ability_borrows,
        "immaculate_magistrate_counters": state.immaculate_magistrate_counters,
        "trystans_command_copy_tokens": state.trystans_command_copy_tokens,
        "trystans_command_gy_returns": state.trystans_command_gy_returns,
        "awaken_honored_dead_returns": state.awaken_honored_dead_returns,
        "fauna_shaman_tutors": state.fauna_shaman_tutors,
        "vannifar_evolves": state.vannifar_evolves,
        "eladamri_free_creatures": state.eladamri_free_creatures,
        "devoted_druid_bursts": state.devoted_druid_bursts,
        "elrond_flickers": state.elrond_flickers,
        "eladamri_library_top_casts": state.eladamri_library_top_casts,
        "own_interaction_used": state.own_interaction_used,
        "eclipsed_elf_hits": state.eclipsed_elf_hits,
        "harmonized_crescendo_draws": state.harmonized_crescendo_draws,
        "kindred_dominance_cast": state.kindred_dominance_cast,
        "raise_the_palisade_cast": state.raise_the_palisade_cast,
        "takenuma_channel_activations": state.takenuma_channel_activations,
        "lightning_greaves_haste_grants": state.lightning_greaves_haste_grants,
        "wirewood_lodge_untaps": state.wirewood_lodge_untaps,
        "tyvar_bellicose_mana_counters": state.tyvar_bellicose_mana_counters,
        "champions_of_the_perfect_costs_paid": state.champions_of_the_perfect_costs_paid,
        "horizon_land_draws": state.horizon_land_draws,
    }

def run_batch(n=500, turns=8, out_jsonl="thranduil_v1_runs.jsonl", seed_base=71000):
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

    print("=== Thranduil, the Elvenking — Goldfish Summary v1 (simulado por Claude) ===")
    print(f"Games: {n} | Turns: {turns} | Multiplayer (compra sempre no T1, CR 103.8a)")
    print()
    print(f"Avg mulligans: {avg('mulligans'):.2f}")
    if cmd_turns:
        print(f"Avg commander cast turn: {statistics.mean(cmd_turns):.2f}")
        print(f"Commander cast by turn 5: {100*sum(1 for t in cmd_turns if t<=5)/n:.1f}%")
        print(f"Commander cast by turn 6: {100*sum(1 for t in cmd_turns if t<=6)/n:.1f}%")
    else:
        print("Commander nunca conjurado na amostra.")
    print()
    print(f"Avg spells cast: {avg('spells_cast'):.2f}")
    print(f"Avg extra draws (gatilhos): {avg('extra_draws'):.2f}")
    print(f"Avg ramp pieces em campo: {avg('ramp_pieces_in_play'):.2f}")
    print(f"Avg remocao conjurada: {avg('removal_cast'):.2f}")
    print(f"Avg gatilhos 'elfo lendario entrou' (Thranduil draw2/discard1): {avg('thranduil_legendary_elf_triggers'):.2f}")
    print(f"Avg cartas milhadas (mill total): {avg('cards_milled_total'):.2f}")
    print(f"Avg Elfos milhados pro cemiterio (proxy por densidade): {avg('elves_milled_to_gy'):.2f}")
    print(f"Avg transformacoes do Trystan (Callous Cultivator <-> Penitent Culler): {avg('trystan_transforms_total'):.2f}"
          f" | eventos de vida ganha: {avg('trystan_lifegain_events'):.2f} | eventos de dreno: {avg('trystan_drain_events'):.2f}")
    print(f"Avg finishers ativados: {avg('finishers_activated'):.2f}")
    if fin_turns:
        print(f"Avg turno do 1o finisher ativado: {statistics.mean(fin_turns):.2f}")
        print(f"% de jogos com finisher ativado ate T8: {100*len(fin_turns)/n:.1f}%")
    print()
    print(f"Avg compras via Beast Whisperer/Champions of the Perfect (criatura conjurada): {avg('creature_engine_draws'):.2f}")
    print(f"Avg compras via Edric (dano de combate): {avg('combat_damage_draws'):.2f}")
    edric_cast = [r for r in results if r["edric_was_cast"]]
    if edric_cast:
        edric_deaths = [r["edric_death_turn"] for r in edric_cast if r["edric_death_turn"] is not None]
        print(f"  Edric conjurada em {100*len(edric_cast)/n:.1f}% dos jogos")
        if edric_deaths:
            print(f"  Removida por remocao (premissa de ~2 turnos vivos) em {100*len(edric_deaths)/len(edric_cast):.1f}% dos jogos em que foi conjurada, turno medio: {statistics.mean(edric_deaths):.2f}")
    print(f"Avg tokens de Elfo via Lathril (dano de combate): {avg('lathril_tokens_created'):.2f}")
    rs_games = [r for r in results if r["rhystic_study_in_play"]]
    if rs_games:
        print(f"Rhystic Study em campo em {100*len(rs_games)/n:.1f}% dos jogos")
        print(f"  Avg compras via Rhystic Study (premissa fixa: 1 compra/turno em campo, pedido explicito do usuario): {statistics.mean([r['rhystic_study_draws'] for r in rs_games]):.2f}")
    print(f"Avg cartas descartadas por limite de mao: {avg('cards_discarded_to_hand_size'):.2f}")
    print(f"Avg battlefield final: {avg('battlefield_count'):.2f}")
    print(f"Avg mao final: {avg('hand_size'):.2f}")
    print(f"Avg terrenos jogados: {avg('lands_played_total'):.2f}")

    blue_screwed = [r for r in results if r["blue_screw_turns"] > 0]
    print()
    print(f"Avg turnos com 'color screw' de azul (mana total ok, sem fonte de U): {avg('blue_screw_turns'):.2f}")
    print(f"% de partidas com pelo menos 1 turno de blue screw: {100*len(blue_screwed)/n:.1f}%")
    if blue_screwed:
        fbs = [r["first_blue_screw_turn"] for r in blue_screwed]
        print(f"  Turno medio do 1o blue screw: {statistics.mean(fbs):.2f}")

    rt_games = [r for r in results if r["roaming_throne_in_play"]]
    if rt_games:
        print()
        print(f"Roaming Throne em campo em {100*len(rt_games)/n:.1f}% dos jogos (tipo escolhido: Elf)")
        print(f"  Avg gatilhos de criatura Elfo dobrados por partida (total, todas as fontes): {statistics.mean([r['roaming_throne_doublings'] for r in rt_games]):.2f}")

    print()
    print("--- Elfos com gatilho proprio (novo) ---")
    print(f"Avg contadores em Marwyn (outro Elfo entra): {avg('marwyn_counters'):.2f}")
    print(f"Avg tokens de Elfo via landfall (Thranduil, Sindarin Liege - agora despachado): {avg('landfall_elf_tokens'):.2f}")
    print(f"Avg contadores via landfall (Thranduil's Company - agora despachado): {avg('thranduils_company_counters'):.2f}")
    print(f"Avg tokens de Elfo via Imperious Perfect (agora despachado): {avg('imperious_perfect_tokens'):.2f}")
    print(f"Avg compras via Selvala (criatura entra com maior poder): {avg('selvala_draws'):.2f}")
    print(f"Avg compras via Elrond (ativa habilidade de criatura, 1x/turno): {avg('elrond_draws'):.2f}")
    print(f"Avg tokens via Elvish Warmaster (1+ Elfo entra, 1x/turno): {avg('elvish_warmaster_tokens'):.2f}")
    print(f"Avg compras via Glissa Sunslayer (dano de combate, modo compra): {avg('glissa_draws'):.2f}")
    print(f"Avg contadores em Gwenna (conjura criatura poder>=5): {avg('gwenna_counters'):.2f}")
    print(f"Avg gatilhos de High Perfect Morcant (blight no oponente - sem efeito numerico modelado): {avg('high_perfect_morcant_triggers'):.2f}")
    print(f"Avg gatilhos de Maralen (exila biblioteca do oponente - sem efeito numerico modelado): {avg('maralen_triggers'):.2f}")
    print(f"Avg auto-sacrificios via Ruthless Winnower (upkeep, seu proprio nao-Elfo): {avg('ruthless_winnower_self_sacs'):.2f}")
    print(f"Avg gatilhos de Tyvar the Bellicose (deathtouch em combate - sem efeito numerico modelado): {avg('tyvar_bellicose_triggers'):.2f}")
    oc_games = [r for r in results if r["oversold_cemetery_returns"] > 0]
    print(f"Oversold Cemetery devolveu criatura pro cemiterio->mao em {100*len(oc_games)/n:.1f}% dos jogos, avg {avg('oversold_cemetery_returns'):.2f} por partida")
    tyvar_gy_games = [r for r in results if r["tyvar_jubilant_reanimations"] > 0]
    print(f"Tyvar, Jubilant Brawler (-2) reanimou criatura mv<=2 em {100*len(tyvar_gy_games)/n:.1f}% dos jogos, avg {avg('tyvar_jubilant_reanimations'):.2f} por partida")
    agatha_games = [r for r in results if r["agathas_cauldron_counters"] > 0]
    print(f"Agatha's Soul Cauldron exilou criatura da GY (+1/+1 em alvo) em {100*len(agatha_games)/n:.1f}% dos jogos, avg {avg('agathas_cauldron_counters'):.2f} exilios/partida")
    thr_gy_games = [r for r in results if r["thranduil_gy_ability_borrows"] > 0]
    print(f"Thranduil ativou habilidade emprestada de Elfo no cemiterio em {100*len(thr_gy_games)/n:.1f}% dos jogos, avg {avg('thranduil_gy_ability_borrows'):.2f} ativacoes/partida")
    im_games = [r for r in results if r["immaculate_magistrate_counters"] > 0]
    print(f"Immaculate Magistrate distribuiu contadores em {100*len(im_games)/n:.1f}% dos jogos, avg {avg('immaculate_magistrate_counters'):.2f} contadores/partida")
    tc_games = [r for r in results if r["trystans_command_copy_tokens"] > 0 or r["trystans_command_gy_returns"] > 0]
    print(f"Trystan's Command (copiar Elfo + recursao de GY) resolveu em {100*len(tc_games)/n:.1f}% dos jogos, avg {avg('trystans_command_copy_tokens'):.2f} copias / {avg('trystans_command_gy_returns'):.2f} recuperados por partida")
    ahd_games = [r for r in results if r["awaken_honored_dead_returns"] > 0]
    print(f"Awaken the Honored Dead cap. III devolveu carta da GY em {100*len(ahd_games)/n:.1f}% dos jogos, avg {avg('awaken_honored_dead_returns'):.2f} por partida")
    fs_games = [r for r in results if r["fauna_shaman_tutors"] > 0]
    print(f"Fauna Shaman tutorou criatura em {100*len(fs_games)/n:.1f}% dos jogos, avg {avg('fauna_shaman_tutors'):.2f} por partida")
    van_games = [r for r in results if r["vannifar_evolves"] > 0]
    print(f"Prime Speaker Vannifar evoluiu criatura em {100*len(van_games)/n:.1f}% dos jogos, avg {avg('vannifar_evolves'):.2f} por partida")
    elad_games = [r for r in results if r["eladamri_free_creatures"] > 0]
    print(f"Eladamri colocou criatura da mao em campo de graca em {100*len(elad_games)/n:.1f}% dos jogos, avg {avg('eladamri_free_creatures'):.2f} por partida")
    dd_games = [r for r in results if r["devoted_druid_bursts"] > 0]
    print(f"Devoted Druid sacrificou-se por 1 G extra em {100*len(dd_games)/n:.1f}% dos jogos")
    er_games = [r for r in results if r["elrond_flickers"] > 0]
    print(f"Elrond flickou permanente(s) (re-dispara ETB) em {100*len(er_games)/n:.1f}% dos jogos, avg {avg('elrond_flickers'):.2f} ativacoes/partida")
    elt_games = [r for r in results if r["eladamri_library_top_casts"] > 0]
    print(f"Eladamri revelou criatura do topo da biblioteca (estatica) em {100*len(elt_games)/n:.1f}% dos jogos, avg {avg('eladamri_library_top_casts'):.2f} por partida")
    print(f"Avg vezes que usamos nossa propria remocao/interacao (1/3 turnos, premissa corrigida): {avg('own_interaction_used'):.2f}")
    ee_games = [r for r in results if r["eclipsed_elf_hits"] > 0]
    print(f"Eclipsed Elf achou Elfo/Swamp/Forest no topo 4 em {100*len(ee_games)/n:.1f}% dos jogos")
    print(f"Avg compras via Harmonized Crescendo: {avg('harmonized_crescendo_draws'):.2f}")
    print(f"Kindred Dominance conjurado (sem destruir proprio board, Regra 1) em {100*sum(1 for r in results if r['kindred_dominance_cast']>0)/n:.1f}% dos jogos")
    print(f"Raise the Palisade conjurado (sem devolver proprio board, Regra 1) em {100*sum(1 for r in results if r['raise_the_palisade_cast']>0)/n:.1f}% dos jogos")
    tk_games = [r for r in results if r["takenuma_channel_activations"] > 0]
    print(f"Takenuma Channel ativado em {100*len(tk_games)/n:.1f}% dos jogos, avg {avg('takenuma_channel_activations'):.2f} por partida")

    print()
    print("--- Achados 2026-09-14 (nova rodada) ---")
    lg_games = [r for r in results if r["lightning_greaves_haste_grants"] > 0]
    print(f"Lightning Greaves concedeu haste util em {100*len(lg_games)/n:.1f}% dos jogos, avg {avg('lightning_greaves_haste_grants'):.2f} equipes/partida")
    wl_games = [r for r in results if r["wirewood_lodge_untaps"] > 0]
    print(f"Wirewood Lodge reativou uma 2a habilidade de Elfo em {100*len(wl_games)/n:.1f}% dos jogos, avg {avg('wirewood_lodge_untaps'):.2f} por partida")
    tb_games = [r for r in results if r["tyvar_bellicose_mana_counters"] > 0]
    print(f"Tyvar the Bellicose distribuiu contadores via mana produzida em {100*len(tb_games)/n:.1f}% dos jogos, avg {avg('tyvar_bellicose_mana_counters'):.2f} contadores/partida")
    print(f"Avg custo adicional (exilar Elfo) pago por Champions of the Perfect: {avg('champions_of_the_perfect_costs_paid'):.2f}")
    hl_games = [r for r in results if r["horizon_land_draws"] > 0]
    print(f"Nurturing Peatland/Waterlogged Grove sacrificado por compra (land flood) em {100*len(hl_games)/n:.1f}% dos jogos, avg {avg('horizon_land_draws'):.2f} por partida")

    recursion_vals = [r["oversold_cemetery_returns"] + r["tyvar_jubilant_reanimations"]
                       + r["trystans_command_gy_returns"] + r["awaken_honored_dead_returns"]
                       + r["takenuma_channel_activations"] for r in results]
    print()
    print("--- Metricas basicas (checklist obrigatoria) ---")
    print(f"RAMP: avg pecas de rampa em campo: {avg('ramp_pieces_in_play'):.2f}")
    print(f"DRAW: avg compras extras totais (soma de todos os motores): {avg('extra_draws'):.2f}")
    print(f"INTERACTION: avg remocao conjurada: {avg('removal_cast'):.2f}")
    print(f"RECURSION: avg cartas recuperadas do cemiterio (Oversold Cemetery -> mao + Tyvar Jubilant Brawler -> campo + Trystan's Command -> mao + Awaken the Honored Dead -> mao + Takenuma Channel -> mao): {statistics.mean(recursion_vals):.2f}")
    print(f"FINISHER/LETHALITY: avg finishers ativados {avg('finishers_activated'):.2f}, "
          f"{100*len(fin_turns)/n:.1f}% dos jogos com finisher ate T8"
          + (f", turno medio {statistics.mean(fin_turns):.2f}" if fin_turns else "") + ".")

    print()
    print(f"Logs salvos em: {out_jsonl}")

if __name__ == "__main__":
    run_batch(n=500, turns=8, out_jsonl="/tmp/thranduil_v1_runs.jsonl")
