"""
Goldfish simulator - Esika, God of the Tree // The Prismatic Bridge (5 cores - WUBRG)
Escrito e executado por Claude.

Metodologia:
- Tags de cada carta derivadas de oracle_text real (Scryfall,
  /tmp/scryfall_cache/prismatic_bridge_full.json), nao inventadas.
- Este e um simulador FOCADO, nao um goldfish completo de curva geral como
  o do Thranduil/Beorn. Escopo deliberadamente restrito ao que a pergunta
  do usuario pede: turno em que a Bridge resolve, taxa de acerto da Bridge
  em criatura/planeswalker, e sobrevivencia da Bridge/protetores sob
  remocao do oponente - especificamente pra decidir se vale incluir
  Greater Auramancy.
- NAO modelado (limitacao documentada, nao e um bug): a frente do
  comandante (Esika, God of the Tree) e sua habilidade de conceder mana de
  qualquer cor a outras lendarias; efeitos dos 11 criaturas que nao sejam
  ramp/draw/removal/counter-doubler ja tageados. O simulador so joga a
  carta "The Prismatic Bridge" (verso do MDFC) como comandante, direto do
  zone de comando.
- Correcao GRANDE 2026-08-28 (usuario: "Preciso que os counters de
  lealdade e ativacoes de planeswalker sejam sempre contabilizados, a base
  do Prismatic Bridge e essa!" - ver regra permanente categoria 12 em
  references/goldfish-sim-card-rules.md): os 17 planeswalkers da lista
  AGORA tem lealdade real rastreada (state.loyalty) e ativam uma
  habilidade real por turno (CR 606.3) - antes eram so um nome parado em
  campo depois da Bridge acertar, sem nenhum efeito. Doubling
  Season/Vorinclex (dobradores de counter) e Evolution Sage/Deepglow
  Skate/Vraska (proliferate) agora tem efeito real sobre a lealdade
  tambem. Correcao 2026-08-28 (2a rodada, regra nova de Classes/Sagas -
  "níveis"): Innkeeper's Talent agora sobe de nivel de verdade
  (try_level_up_innkeepers_talent, custo real {G}/{3}{G}) - nivel 3 dobra
  TODOS os counters (empilha com Doubling Season/Vorinclex em
  counter_doubler_multiplier), incluindo lealdade de planeswalker ao
  entrar. Ver goldfish-log.md pra detalhe completo e o que ficou
  deliberadamente deferido (estatico da Nicol Bolas, proliferate de outras
  6 fontes que precisam de hooks de cast/end-step que este arquivo ainda
  nao tem).
- NAO modelado (achado 2026-08-28, auditoria de checklist de mecanica -
  decisao consciente de escopo, nao esquecimento silencioso): as 14
  cartas tageadas "draw" que NAO sao planeswalker (Rhystic Study, etc.)
  tem a tag mas nenhum gatilho real disparado. Ficou de fora desta rodada
  por volume (14 motores, escopo comparavel a montar um goldfish completo)
  - fica pra uma rodada dedicada se o usuario quiser.
- PREMISSA NAO VALIDADA (usuario nao tem dado real, deck nunca jogado):
  taxa de tentativa de remocao por oponente por turno mirando a Bridge ou
  seus protetores. Default usado: 12% por oponente por turno, 3 oponentes
  (confirmado pelo usuario). Isso e um CHUTE razoavel pra Bracket 3
  upgraded, NAO um dado real - o resultado do teste Greater Auramancy deve
  ser lido como "dado esse chute, o efeito e X", nao como "X e a resposta
  definitiva". Ajustar REMOVAL_CHANCE_PER_OPPONENT se o usuario validar um
  numero diferente depois de jogar partidas reais.
- MODELO DE COMBATE (2026-09-24, so' no modo de resiliencia): oponentes com
  campo de criaturas (perfis go_wide/voltron/low/mixed) atacando voce e seus
  planeswalkers, bloqueio, pillowfort (A/B via `swap`), nossas remocoes com
  efeito real. Ver secao "MODELO DE COMBATE" e checklist-oraculo.md. Na
  mesma rodada: Sphinx of the Second Sun reimplementado com o oraculo real,
  All Will Be One/Atraxa (end step)/Doubling Season (fichas)/The Chain Veil
  (perda de vida) implementados, `creature_enters` unico.
- RODADA DE GAPS (2026-09-24): auditoria completa das 100 cartas contra o
  oraculo ao vivo. Habilidades de lealdade viraram DADOS (PW_ABILITIES /
  PW_EFFECTS / politica em choose_pw_ability) pra modelar Nicol Bolas,
  Ichormoon Gauntlet e Peregrine Dynamo. Bugs de motor corrigidos: terreno
  "conjurado" como magica de custo 0, PW conjurado sem lealdade, Doubling
  Season dobrando custo, Carth como imposto de mana, Halfling sem cor,
  mulligan embaralhando o fundo, ordem do turno extra. Ver checklist-oraculo.md.
"""

import collections
import copy
import random
from dataclasses import dataclass, field
from typing import Set, List, Dict, Optional

COMMANDER = "The Prismatic Bridge"
N_OPPONENTS = 3
REMOVAL_CHANCE_PER_OPPONENT = 0.12  # premissa assumida, ver docstring

# Politica de conjuracao da Bridge:
# False (default) = "cast ASAP" - conjura normal na main phase assim que
#   fica pagavel, nunca espera pra flashar (comportamento historico).
# True = "hold for flash" - se um habilitador de flash JA esta em campo,
#   segura a Bridge de proposito (nao conjura normal, mesmo pagavel) e
#   espera a janela de flash no end step alheio, especificamente pra
#   pular a rodada de remocao antes do 1o gatilho de upkeep (o plano de
#   jogo real do usuario). So muda comportamento nos jogos em que um
#   habilitador chega a estar em campo (~17% das partidas, ver auditoria).
HOLD_FOR_FLASH_POLICY = False

DECKLIST_TEXT = """
1 Alchemist's Refuge
1 All Will Be One
1 Aminatou, the Fateshifter
1 Anguished Unmaking
1 Arcane Signet
1 Arena Rector
1 Ashiok, Dream Render
1 Atraxa, Praetors' Voice
1 Blasphemous Act
1 Bloom Tender
1 Carth the Lion
1 Chromatic Lantern
1 Counterspell
1 Damn
1 Deepglow Skate
1 Delighted Halfling
1 Doubling Season
1 Dovin's Veto
1 Elspeth, Sun's Champion
1 Evolution Sage
1 Farseek
1 Farewell
1 Flux Channeler
1 Ichormoon Gauntlet
1 Inexorable Tide
1 Innkeeper's Talent
1 Kaya, Intangible Slayer
1 Liliana, Dreadhorde General
1 Mana Drain
1 Mutational Advantage
1 Narset, Parter of Veils
1 Nature's Lore
1 Nesting Grounds
1 Nicol Bolas, Dragon-God
1 Oath of Nissa
1 Oath of Teferi
1 Oko, the Ringleader
1 Paradox Haze
1 Path to Exile
1 Rhystic Study
1 Ripples of Potential
1 Sol Ring
1 Sphinx of the Second Sun
1 Sterling Grove
1 Supreme Verdict
1 Swan Song
1 Swords to Plowshares
1 Tamiyo, Compleated Sage
1 Tamiyo, Field Researcher
1 Teferi, Hero of Dominaria
1 Teferi, Temporal Archmage
1 Teferi, Time Raveler
1 Teferi, Who Slows the Sunset
1 The Chain Veil
1 The Eternal Wanderer
1 The Peregrine Dynamo
1 The World Tree
1 Three Visits
1 Toxic Deluge
1 Ugin, the Spirit Dragon
1 Urza Assembles the Titans
1 Veil of Summer
1 Void Rend
1 Vorinclex, Monstrous Raider
1 Vraska, Betrayal's Sting
1 Badlands
1 Bayou
1 Blood Crypt
1 Breeding Pool
1 Brushland
1 City of Brass
1 Command Tower
1 Emergence Zone
1 Exotic Orchard
1 Fabled Passage
1 Godless Shrine
1 Hallowed Fountain
1 Interplanar Beacon
1 Mana Confluence
1 Overgrown Tomb
1 Plateau
1 Plaza of Heroes
1 Sacred Foundry
1 Savannah
1 Scrubland
1 Snow-Covered Forest
1 Snow-Covered Island
1 Snow-Covered Mountain
1 Snow-Covered Plains
1 Snow-Covered Swamp
1 Steam Vents
1 Stomping Ground
1 Taiga
1 Temple Garden
1 Tropical Island
1 Tundra
1 Underground Sea
1 Volcanic Island
1 Watery Grave
"""

@dataclass
class Card:
    name: str
    mv: int
    type: str
    colors: Set[str] = field(default_factory=set)
    produces: Set[str] = field(default_factory=set)
    tags: Set[str] = field(default_factory=set)

CARD_DB: Dict[str, Card] = {}

def add(name, mv, type_, colors=None, produces=None, tags=None):
    CARD_DB[name] = Card(name=name, mv=mv, type=type_,
                          colors=set(colors or []), produces=set(produces or []),
                          tags=set(tags or []))

# -------- Comandante (so o verso - ver limitacao no docstring) --------
add("The Prismatic Bridge", 5, "Enchantment", colors={"B", "G", "R", "U", "W"}, tags={"bridge_engine"})
add("Greater Auramancy", 2, "Enchantment", colors={"W"}, tags={"protection_shroud"})

# -------- Deck (99 cartas, geradas via Scryfall cards/collection) --------
add("Alchemist's Refuge", 0, "Land", colors={"G", "U"}, produces={"C"}, tags={"flash_enabler"})
add("All Will Be One", 5, "Enchantment", colors={"R"}, produces=set(), tags=set())
add("Aminatou, the Fateshifter", 3, "Planeswalker", colors={"B", "U", "W"}, produces=set(), tags={"draw", "planeswalker"})
add("Anguished Unmaking", 3, "Instant", colors={"B", "W"}, produces=set(), tags={"removal"})
add("Arcane Signet", 2, "Artifact", colors=set(), produces={"B", "G", "R", "U", "W"}, tags={"ramp"})
add("Arena Rector", 4, "Creature", colors={"W"}, produces=set(), tags={"creature"})
add("Ashiok, Dream Render", 3, "Planeswalker", colors={"B", "U"}, produces=set(), tags={"planeswalker"})
add("Atraxa, Praetors' Voice", 4, "Creature", colors={"B", "G", "U", "W"}, produces=set(), tags={"creature", "proliferate"})
add("Blasphemous Act", 9, "Sorcery", colors={"R"}, produces=set(), tags={"wipe"})
add("Bloom Tender", 2, "Creature", colors={"G"}, produces=set(), tags={"creature", "ramp", "bloom_tender"})
# Achado real 2026-08-28 (auditoria de checklist): oraculo real e' "Vivid -
# {T}: For each color among permanents you control, add one mana of that
# color" - escala com cores REAIS em campo, nao 5c fixo. produces=set(),
# tratada com logica propria em color_sources()/total_mana() via tag
# "bloom_tender".
add("Carth the Lion", 4, "Creature", colors={"B", "G"}, produces=set(), tags={"creature"})
add("Chromatic Lantern", 3, "Artifact", colors=set(), produces={"B", "G", "R", "U", "W"}, tags={"ramp", "lands_any_color"})
# Achado real 2026-08-28: alem do proprio {T}: Add any color (produces
# acima, correto), tem uma estatica de campo inteiro nunca implementada:
# "Lands you control have '{T}: Add one mana of any color.'" - afeta TODO
# terreno em campo, nao so ela mesma. Tag "lands_any_color" checada em
# color_sources().
add("Counterspell", 2, "Instant", colors={"U"}, produces=set(), tags={"counterspell"})
add("Damn", 2, "Sorcery", colors={"B"}, produces=set(), tags={"removal"})  # {B}{B} (cor = so' preta; o {W} e' do overload {2}{W}{W}, identidade de cor)
add("Deepglow Skate", 5, "Creature", colors={"U"}, produces=set(), tags={"counter_doubler", "creature"})
add("Delighted Halfling", 1, "Creature", colors={"G"}, produces={"C"}, tags={"creature", "ramp", "legendary_only_color"})
# Achado real 2026-08-28: "{T}: Add {C}." incondicional (produces acima),
# mas a mana colorida real e' "{T}: Add one mana of any color. Spend this
# mana only to cast a legendary spell, and that spell can't be countered" -
# so' incolor era incondicional. Tag "legendary_only_color" checada em
# color_sources() (so conta pra spells lendarios de verdade).
add("Doubling Season", 5, "Enchantment", colors={"G"}, produces=set(), tags={"counter_doubler"})
add("Dovin's Veto", 2, "Instant", colors={"U", "W"}, produces=set(), tags={"counterspell"})  # tag faltava (2026-09-24)
add("Elspeth, Sun's Champion", 6, "Planeswalker", colors={"W"}, produces=set(), tags={"planeswalker", "wipe"})
add("Evolution Sage", 3, "Creature", colors={"G"}, produces=set(), tags={"creature", "proliferate"})
add("Farseek", 2, "Sorcery", colors={"G"}, produces=set(), tags={"ramp"})
add("Farewell", 6, "Sorcery", colors={"W"}, produces=set(), tags={"wipe"})
add("Flux Channeler", 3, "Creature", colors={"U"}, produces=set(), tags={"creature", "proliferate"})
add("Ichormoon Gauntlet", 3, "Artifact", colors={"U"}, produces=set(), tags={"proliferate"})
add("Inexorable Tide", 5, "Enchantment", colors={"U"}, produces=set(), tags={"proliferate"})
add("Innkeeper's Talent", 2, "Enchantment", colors={"G"}, produces=set(), tags={"counter_doubler"})
add("Kaya, Intangible Slayer", 7, "Planeswalker", colors={"B", "W"}, produces=set(), tags={"draw", "planeswalker", "removal"})
add("Liliana, Dreadhorde General", 6, "Planeswalker", colors={"B"}, produces=set(), tags={"draw", "planeswalker", "wipe"})
add("Mana Drain", 2, "Instant", colors={"U"}, produces=set(), tags={"counterspell"})
add("Mutational Advantage", 3, "Instant", colors={"G", "U"}, produces=set(), tags={"proliferate"})
add("Narset, Parter of Veils", 3, "Planeswalker", colors={"U"}, produces=set(), tags={"planeswalker"})
add("Nature's Lore", 2, "Sorcery", colors={"G"}, produces=set(), tags={"ramp"})
add("Nesting Grounds", 0, "Land", colors=set(), produces={"C"}, tags=set())
add("Nicol Bolas, Dragon-God", 5, "Planeswalker", colors={"B", "R", "U"}, produces=set(), tags={"draw", "planeswalker", "removal"})
add("Oath of Nissa", 1, "Enchantment", colors={"G"}, produces=set(), tags=set())
# Achado real (auditoria oraculo-por-oraculo): "You may activate the
# loyalty abilities of planeswalkers you control TWICE each turn rather
# than only once" -- estatico, sempre ligado enquanto em campo, nunca
# implementado (so a metade de ETB-flicker, de baixo valor, ficaria de
# fora mesmo). Com 17 planeswalkers na lista, e' um dos maiores
# multiplicadores de valor do deck. Ver extra_pw_activation_sources().
add("Oath of Teferi", 5, "Enchantment", colors={"U", "W"}, produces=set(), tags={"double_pw_activation"})
add("Oko, the Ringleader", 4, "Planeswalker", colors={"G", "U"}, produces=set(), tags={"draw", "planeswalker"})
add("Paradox Haze", 3, "Enchantment", colors={"U"}, produces=set(), tags={"extra_upkeep"})
add("Path to Exile", 1, "Instant", colors={"W"}, produces=set(), tags={"removal"})
add("Rhystic Study", 3, "Enchantment", colors={"U"}, produces=set(), tags={"draw"})
add("Ripples of Potential", 2, "Instant", colors={"U"}, produces=set(), tags={"proliferate"})
add("Sol Ring", 1, "Artifact", colors=set(), produces={"C"}, tags={"ramp"})
add("Sphinx of the Second Sun", 8, "Creature", colors={"U"}, produces=set(), tags={"creature"})
add("Sterling Grove", 2, "Enchantment", colors={"G", "W"}, produces=set(), tags={"protection_shroud"})
add("Supreme Verdict", 4, "Sorcery", colors={"U", "W"}, produces=set(), tags={"wipe"})
add("Swan Song", 1, "Instant", colors={"U"}, produces=set(), tags={"counterspell"})  # tag faltava (2026-09-24)
add("Swords to Plowshares", 1, "Instant", colors={"W"}, produces=set(), tags={"removal"})
add("Tamiyo, Compleated Sage", 5, "Planeswalker", colors={"G", "U"}, produces=set(), tags={"draw", "planeswalker", "removal"})
add("Tamiyo, Field Researcher", 4, "Planeswalker", colors={"G", "U", "W"}, produces=set(), tags={"draw", "planeswalker"})
add("Teferi, Hero of Dominaria", 5, "Planeswalker", colors={"U", "W"}, produces=set(), tags={"draw", "planeswalker", "removal"})
add("Teferi, Temporal Archmage", 6, "Planeswalker", colors={"U"}, produces=set(), tags={"planeswalker"})
add("Teferi, Time Raveler", 3, "Planeswalker", colors={"U", "W"}, produces=set(), tags={"draw", "planeswalker"})
add("Teferi, Who Slows the Sunset", 4, "Planeswalker", colors={"U", "W"}, produces=set(), tags={"draw", "planeswalker"})
# Achado real (auditoria oraculo-por-oraculo): "{4},{T}: For each
# planeswalker you control, you may activate one of its loyalty
# abilities once this turn as though none of its loyalty abilities have
# been activated this turn" -- habilidade ativada real, paga, nunca
# implementada (so' o downside de vida, sem rastreio de vida neste
# arquivo, ficaria de fora mesmo). Ver try_chain_veil_activation().
add("The Chain Veil", 4, "Artifact", colors=set(), produces=set(), tags={"chain_veil"})
add("The Eternal Wanderer", 6, "Planeswalker", colors={"W"}, produces=set(), tags={"planeswalker", "wipe"})
add("The Peregrine Dynamo", 3, "Creature", colors=set(), produces=set(), tags={"creature", "artifact"})  # "Legendary Artifact Creature" (tag "artifact": wipe de artefato alcanca)
add("The World Tree", 0, "Land", colors={"G"}, produces={"G"}, tags={"world_tree_6lands"})
# Achado real 2026-08-28: "{T}: Add {G}" incondicional (produces acima),
# mas o resto do oraculo real e' "This land enters tapped." + "As long as
# you control six or more lands, lands you control have '{T}: Add one
# mana of any color.'" (afeta TODO terreno em campo, condicionado a 6+
# terrenos - nao 5c incondicional desde o turno 1). Tag "world_tree_6lands"
# checada em color_sources(). NAO modelado (esse arquivo nao rastreia
# terreno tapped-on-ETB pra nenhuma carta - mesma simplificacao geral ja
# em uso aqui): o "enters tapped" proprio dela, atraso de 1 turno.
add("Three Visits", 2, "Sorcery", colors={"G"}, produces=set(), tags={"ramp"})
add("Toxic Deluge", 3, "Sorcery", colors={"B"}, produces=set(), tags={"wipe"})
add("Ugin, the Spirit Dragon", 8, "Planeswalker", colors=set(), produces=set(), tags={"draw", "planeswalker", "removal"})
# Achado real (auditoria oraculo-por-oraculo): Saga real (Read ahead) 100%
# ausente -- I: scry 4 (nao modelado, sem infra de scry neste arquivo,
# mesma convencao de omissao ja usada noutros decks) + revela o topo, se
# for planeswalker vai pra mao; II: pode botar um planeswalker MV<=6 da
# mao em campo de graca; III: ativa lealdade 2x so' neste turno. Ver
# try_urza_saga_tick().
add("Urza Assembles the Titans", 5, "Enchantment", colors={"W"}, produces=set(), tags={"urza_saga"})
add("Veil of Summer", 1, "Instant", colors={"G"}, produces=set(), tags={"draw"})
add("Void Rend", 3, "Instant", colors={"B", "U", "W"}, produces=set(), tags={"removal"})
add("Vorinclex, Monstrous Raider", 6, "Creature", colors={"G"}, produces=set(), tags={"counter_doubler", "creature"})
add("Vraska, Betrayal's Sting", 6, "Planeswalker", colors={"B"}, produces={"B", "G", "R", "U", "W"}, tags={"draw", "planeswalker", "proliferate", "ramp"})
add("Badlands", 0, "Land", colors={"B", "R"}, produces={"B", "R"}, tags=set())
add("Bayou", 0, "Land", colors={"B", "G"}, produces={"B", "G"}, tags=set())
add("Blood Crypt", 0, "Land", colors={"B", "R"}, produces={"B", "R"}, tags=set())
add("Breeding Pool", 0, "Land", colors={"G", "U"}, produces={"G", "U"}, tags=set())
add("Brushland", 0, "Land", colors={"G", "W"}, produces={"C", "G", "W"}, tags=set())
add("City of Brass", 0, "Land", colors=set(), produces={"B", "G", "R", "U", "W"}, tags=set())
add("Command Tower", 0, "Land", colors=set(), produces={"B", "G", "R", "U", "W"}, tags=set())
add("Emergence Zone", 0, "Land", colors=set(), produces={"C"}, tags={"flash_enabler"})
add("Exotic Orchard", 0, "Land", colors=set(), produces={"B", "G", "R", "U", "W"}, tags=set())
# Achado real 2026-08-28 (auditoria de checklist): Fabled Passage NAO TEM
# nenhuma habilidade de mana no oraculo real - so' "{T}, Sacrifice this
# land: Search your library for a basic land card, put it onto the
# battlefield tapped, then shuffle. Then if you control four or more
# lands, untap that land." Estava modelada como fonte incondicional de
# qualquer cor (nem sequer excluida do +1 generico de is_land()). Corrigido:
# produces=set() + tag "fabled_passage" (excluida do +1 generico em
# total_mana(), tem busca real implementada em try_fabled_passage()).
add("Fabled Passage", 0, "Land", colors=set(), produces=set(), tags={"fabled_passage"})
add("Godless Shrine", 0, "Land", colors={"B", "W"}, produces={"B", "W"}, tags=set())
add("Hallowed Fountain", 0, "Land", colors={"U", "W"}, produces={"U", "W"}, tags=set())
add("Interplanar Beacon", 0, "Land", colors=set(), produces={"C"}, tags=set())
# Achado real 2026-08-28: "{T}: Add {C}" incondicional (produces acima) e'
# a UNICA parte generica real - a mana colorida real ("{1},{T}: Add two
# mana of different colors") custa mana adicional e so' vale pra conjurar
# planeswalkers. Modelada como 5c incondicional antes - corrigido pra so'
# incolor. A metade restrita a planeswalkers nao foi modelada (custo extra
# de mana + restricao de tipo, baixo valor pro escopo desse sim).
add("Mana Confluence", 0, "Land", colors=set(), produces={"B", "G", "R", "U", "W"}, tags=set())
add("Overgrown Tomb", 0, "Land", colors={"B", "G"}, produces={"B", "G"}, tags=set())
add("Plateau", 0, "Land", colors={"R", "W"}, produces={"R", "W"}, tags=set())
add("Plaza of Heroes", 0, "Land", colors=set(), produces={"C"}, tags=set())
# Achado real 2026-08-28: "{T}: Add {C}" incondicional (produces acima) e'
# a UNICA parte generica real - as outras 2 habilidades de mana colorida
# ("Spend only to cast a legendary spell" / "any color among legendary
# permanents you control") sao restritas, nao modeladas (baixo valor pro
# escopo desse sim, deck ja tem Delighted Halfling pro caso legendary).
add("Sacred Foundry", 0, "Land", colors={"R", "W"}, produces={"R", "W"}, tags=set())
add("Savannah", 0, "Land", colors={"G", "W"}, produces={"G", "W"}, tags=set())
add("Scrubland", 0, "Land", colors={"B", "W"}, produces={"B", "W"}, tags=set())
add("Snow-Covered Forest", 0, "Land", colors={"G"}, produces={"G"}, tags=set())
add("Snow-Covered Island", 0, "Land", colors={"U"}, produces={"U"}, tags=set())
add("Snow-Covered Mountain", 0, "Land", colors={"R"}, produces={"R"}, tags=set())
add("Snow-Covered Plains", 0, "Land", colors={"W"}, produces={"W"}, tags=set())
add("Snow-Covered Swamp", 0, "Land", colors={"B"}, produces={"B"}, tags=set())
add("Steam Vents", 0, "Land", colors={"R", "U"}, produces={"R", "U"}, tags=set())
add("Stomping Ground", 0, "Land", colors={"G", "R"}, produces={"G", "R"}, tags=set())
add("Taiga", 0, "Land", colors={"G", "R"}, produces={"G", "R"}, tags=set())
add("Temple Garden", 0, "Land", colors={"G", "W"}, produces={"G", "W"}, tags=set())
add("Tropical Island", 0, "Land", colors={"G", "U"}, produces={"G", "U"}, tags=set())
add("Tundra", 0, "Land", colors={"U", "W"}, produces={"U", "W"}, tags=set())
add("Underground Sea", 0, "Land", colors={"B", "U"}, produces={"B", "U"}, tags=set())
add("Volcanic Island", 0, "Land", colors={"R", "U"}, produces={"R", "U"}, tags=set())
add("Watery Grave", 0, "Land", colors={"B", "U"}, produces={"B", "U"}, tags=set())

# -------- Tokens gerados por habilidades de planeswalker --------
add("Soldier Token", 0, "Creature", colors={"W"}, produces=set(), tags=set())
add("Zombie Token", 0, "Creature", colors={"B"}, produces=set(), tags=set())
add("Elk Token", 0, "Creature", colors={"G"}, produces=set(), tags=set())
add("Samurai Token", 0, "Creature", colors={"W"}, produces=set(), tags=set())
add("Spirit Token", 0, "Creature", colors={"W"}, produces=set(), tags=set())
add("Tamiyo's Notebook", 0, "Artifact", colors=set(), produces=set(), tags=set())  # Tamiyo, Compleated Sage -7 (ficha lendaria)  # Kaya, Intangible Slayer -3 (copia 1/1 voadora)

# -------- Candidatas de pillowfort (A/B, 2026-09-24) -- NAO estao na lista --------
# Oraculo conferido ao vivo no Scryfall. Entram so' via `swap` de
# `simulate_one_with_interaction` pra medir o efeito contra ataque real
# aos planeswalkers (modelo de combate, ver secao propria).
add("Silent Arbiter", 4, "Creature", colors=set(), produces=set(), tags={"creature", "artifact", "attack_limit_one"})  # "Artifact Creature"
# "No more than one creature can attack each combat. No more than one creature can block each combat."
add("Dueling Grounds", 3, "Enchantment", colors={"G", "W"}, produces=set(), tags={"attack_limit_one"})
# mesmo texto do Silent Arbiter, em encantamento
add("Sphere of Safety", 5, "Enchantment", colors={"W"}, produces=set(), tags={"sphere_of_safety"})
# "Creatures can't attack you or planeswalkers you control unless their controller pays {X} for each
# of those creatures, where X is the number of enchantments you control."
add("Ghostly Prison", 3, "Enchantment", colors={"W"}, produces=set(), tags={"ghostly_prison"})
# "Creatures can't attack you unless their controller pays {2} for each creature they control that's
# attacking you." Ruling oficial: "a creature that can't attack you can still attack a planeswalker you control."

# -------- Candidatas de Reality Fracture (FRA, lanca 2026-10-02) -- NAO estao na lista --------
# Oraculo conferido ao vivo no Scryfall (2026-09-25, sem rulings publicadas
# ainda) e salvo em scryfall-cache/oracle-cache.json. Entram so' via `swap`
# (simulate_one / simulate_one_with_interaction) pro A/B pedido pelo usuario.
add("Tam, the Possibility", 3, "Creature", colors={"G", "U"}, produces=set(), tags={"creature"})
# {1}{G}{U} Legendary Creature -- Gorgon Wizard 2/4. "Planeswalker spells you cast cost {1} less to cast."
# "{W}{U}{B}{R}{G}, {T}: Proliferate X times, where X is the number of planeswalker types among
# planeswalkers you control." Ver spell_cost() e try_tam_proliferate().
add("Loyal Tutor", 1, "Instant", colors={"W"}, produces=set(), tags=set())
# {W} Instant. "Search your library for a planeswalker card, reveal it, then shuffle and put that card
# on top." Ver try_loyal_tutor().
add("Entrust the Spark", 5, "Sorcery", colors={"G", "U"}, produces=set(), tags=set())
# {3}{G}{U} Sorcery. "You may sacrifice a planeswalker. If you do, search your library for a
# planeswalker card, put it onto the battlefield, then shuffle." Ver _entrust_choice().

# -------- Candidatas pedidas pelo usuario (2026-09-29) -- NAO estao na lista --------
# Oraculo conferido ao vivo no Scryfall (2026-09-29). Entram so' via `swap`.
# Os 4 sao "Legendary Planeswalker" de lealdade inicial 5. Ver o bloco
# "CANDIDATAS 2026-09-29" mais abaixo (efeitos, politica e gatilhos).
add("Dihada, Binder of Wills", 4, "Planeswalker", colors={"R", "W", "B"}, produces=set(), tags={"draw", "planeswalker"})
# {1}{R}{W}{B}. +2: up to one target legendary creature gains vigilance, lifelink, and indestructible
# until your next turn. -3: reveal top four; legendary cards to hand, rest to graveyard, a Treasure per
# card put into the graveyard. -11: gain control of all nonland permanents until EOT, untap, haste.
add("Commodore Guff", 4, "Planeswalker", colors={"U", "R", "W"}, produces=set(), tags={"draw", "planeswalker"})
# {1}{U}{R}{W}. "At the beginning of your end step, put a loyalty counter on another target planeswalker
# you control." +1: 1/1 Wizard token ("{T}: Add {R}. Spend this mana only to cast a planeswalker spell").
# -3: draw X, X damage to each opponent (X = planeswalkers you control).
add("Vronos, Masked Inquisitor", 5, "Planeswalker", colors={"U"}, produces=set(), tags={"planeswalker", "removal"})
# {3}{U}{U}. +1: up to two other target planeswalkers you control phase out at the beginning of the next
# end step. -2: for each opponent, return up to one target nonland permanent to its owner's hand.
# -7: target artifact you control becomes a 9/9 Construct artifact creature, vigilance, indestructible,
# can't be blocked.
add("Sarkhan the Masterless", 5, "Planeswalker", colors={"R"}, produces=set(), tags={"planeswalker"})
# {3}{R}{R}. "Whenever a creature attacks you or a planeswalker you control, each Dragon you control
# deals 1 damage to that creature." +1: until end of turn each planeswalker you control becomes a 4/4 red
# Dragon creature and gains flying. -3: 4/4 red Dragon creature token with flying.
add("Sisay, Weatherlight Captain", 3, "Creature", colors={"W"}, produces=set(), tags={"creature"})
# {2}{W} Legendary Creature -- Human Soldier 2/2 (oraculo ao vivo, 2026-09-29): "Sisay gets +1/+1 for each color among other
# legendary permanents you control." / "{W}{U}{B}{R}{G}: Search your library for a legendary permanent card with mana value
# less than Sisay's power, put that card onto the battlefield, then shuffle." Ver `_sisay_bonus` e `sisay_activate`.
add("Dragon Token", 0, "Creature", colors={"R"}, produces=set(), tags=set())   # Sarkhan -3
add("Wizard Token", 0, "Creature", colors={"R"}, produces=set(), tags=set())   # Commodore Guff +1
CANDIDATE_PWS = ("Dihada, Binder of Wills", "Commodore Guff", "Vronos, Masked Inquisitor", "Sarkhan the Masterless")
DIHADA, GUFF, VRONOS, SARKHAN = CANDIDATE_PWS
SISAY = "Sisay, Weatherlight Captain"
CANDIDATE_CREATURES = (SISAY,)   # candidata criatura (pedido de 2026-09-29): entra so' via swap
NON_ATTACKING_NAMES = {"Tam, the Possibility", SISAY}   # pecas de motor: nunca atacam (o A/B tambem poe o corpo de controle aqui)

# Poder/resistencia/palavras-chave reais (Scryfall, 2026-09-24) das criaturas
# que podem estar do nosso lado -- so' usado pelo modelo de combate.
CREATURE_STATS = {
    "Bloom Tender": (1, 1, set()),
    "Delighted Halfling": (1, 2, set()),
    "Evolution Sage": (3, 2, set()),
    "Arena Rector": (1, 2, set()),
    "Atraxa, Praetors' Voice": (4, 4, {"deathtouch", "flying", "lifelink", "vigilance"}),
    "Carth the Lion": (3, 5, set()),
    "Deepglow Skate": (3, 3, set()),
    "Flux Channeler": (2, 2, set()),
    "The Peregrine Dynamo": (1, 5, {"haste"}),
    "Sphinx of the Second Sun": (6, 6, {"flying"}),
    "Vorinclex, Monstrous Raider": (6, 6, {"haste", "trample"}),
    "Silent Arbiter": (1, 5, set()),
    "Tam, the Possibility": (2, 4, set()),
    SISAY: (2, 2, set()),                 # base; o poder/resistencia reais vem de `_sisay_bonus` (ver `_pt`)
    "Dragon Token": (4, 4, {"flying"}),   # Sarkhan the Masterless -3 (candidata)
    "Wizard Token": (1, 1, set()),        # Commodore Guff +1 (candidata)
    "Soldier Token": (1, 1, set()),
    "Zombie Token": (2, 2, set()),
    "Elk Token": (3, 3, set()),
    "Samurai Token": (2, 2, {"double_strike"}),
    "Spirit Token": (1, 1, {"flying"}),
}
# Criaturas "descartaveis" pra bloqueio de sacrificio (chump): fichas e
# dorks/paredes. Motores (Carth, Atraxa, Vorinclex, Flux Channeler,
# Evolution Sage, Deepglow Skate, Sphinx, Peregrine Dynamo, Arena Rector)
# so' bloqueiam se sobrevivem ou se a troca mata um atacante que mataria
# um planeswalker (ver `_choose_blocker`).
CHUMP_OK = {"Soldier Token", "Zombie Token", "Elk Token", "Samurai Token", "Spirit Token",
            "Bloom Tender", "Delighted Halfling", "Silent Arbiter", "Wizard Token"}

# -------- Candidatas a substituir a Mana Drain (pedido de 2026-12-16) --------
# So' entram via `swap` no A/B (nunca na `lista.md`). Oraculo e custo: `scryfall-cache/oracle-cache.json`.
add("Arcane Denial", 2, "Instant", colors={"U"}, produces=set(), tags={"counterspell"})          # {1}{U}
add("An Offer You Can't Refuse", 1, "Instant", colors={"U"}, produces=set(), tags={"counterspell"})  # {U}
add("Negate", 2, "Instant", colors={"U"}, produces=set(), tags={"counterspell"})                 # {1}{U}
add("Disallow", 3, "Instant", colors={"U"}, produces=set(), tags={"counterspell"})               # {1}{U}{U}
add("Force of Negation", 3, "Instant", colors={"U"}, produces=set(), tags={"counterspell"})      # {1}{U}{U}; alternativo: exilar carta azul (fora do meu turno)
add("Counterflux", 3, "Instant", colors={"U", "R"}, produces=set(), tags={"counterspell"})       # {U}{U}{R}
add("Pact of Negation", 0, "Instant", colors={"U"}, produces=set(), tags={"counterspell"})       # {0}; upkeep seguinte: {3}{U}{U} ou perde o jogo
add("Heroic Intervention", 2, "Instant", colors={"G"}, produces=set(), tags={"protection_instant"})  # {1}{G}
add("Fellwar Stone", 2, "Artifact", colors=set(), produces={"B", "G", "R", "U", "W"}, tags={"ramp"})  # proxy: qualquer cor da identidade
add("Control Dead Card", 99, "Instant", colors={"U"}, produces=set(), tags=set())                 # controle: carta nunca conjuravel (fica morta na mao)

def C(name: str) -> Card:
    return CARD_DB[name]

def parse_decklist(text: str) -> List[str]:
    deck = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line or line.startswith("//") or line.startswith("#"):
            continue
        parts = line.split(" ", 1)
        qty = int(parts[0])
        name = parts[1].strip()
        deck.extend([name] * qty)
    return deck

def is_land(card: str) -> bool:
    return C(card).type == "Land"

def has_tag(card: str, tag: str) -> bool:
    return tag in C(card).tags

# Permanentes lendarios de verdade na decklist (type_line real, Scryfall) -
# usado por Delighted Halfling/Plaza of Heroes ("cast a legendary spell").
LEGENDARY_CARD_NAMES = {
    "Aminatou, the Fateshifter", "Ashiok, Dream Render", "Atraxa, Praetors' Voice",
    "Carth the Lion", "Elspeth, Sun's Champion", "Kaya, Intangible Slayer",
    "Liliana, Dreadhorde General", "Narset, Parter of Veils", "Nicol Bolas, Dragon-God",
    "Oath of Nissa", "Oath of Teferi", "Oko, the Ringleader", "Tamiyo, Compleated Sage",
    "Tamiyo, Field Researcher", "Teferi, Hero of Dominaria", "Teferi, Temporal Archmage",
    "Teferi, Time Raveler", "Teferi, Who Slows the Sunset", "The Chain Veil",
    "The Eternal Wanderer", "The Peregrine Dynamo", "Ugin, the Spirit Dragon",
    "Vorinclex, Monstrous Raider", "Vraska, Betrayal's Sting", "Tamiyo's Notebook",
    "Tam, the Possibility",  # candidata FRA (so' via swap)
    "Dihada, Binder of Wills", "Commodore Guff", "Vronos, Masked Inquisitor", "Sarkhan the Masterless",  # candidatas 2026-09-29
    "Sisay, Weatherlight Captain",
}

# Parte GENERICA real do custo de mana (Scryfall, `mana_cost`; hibrido e
# phyrexiano contam como simbolo colorido). Reducao de custo ("costs {N}
# less") so' abate generico (CR 601.2f / 118.7). CORRIGIDO 2026-09-25: o
# desconto do Tamiyo's Notebook usava `mv - len(colors)` como generico, que
# erra toda carta com 2+ simbolos da mesma cor -- ex.: Nicol Bolas,
# Dragon-God e' {U}{B}{B}{B}{R} (generico 0), a aproximacao dava 2;
# Counterspell/Damn/Mana Drain ({X}{X}) caiam pra 1 de custo.
GENERIC_MANA = {
    "Greater Auramancy": 1, "All Will Be One": 3, "Aminatou, the Fateshifter": 0, "Anguished Unmaking": 1,
    "Arcane Signet": 2, "Arena Rector": 3, "Ashiok, Dream Render": 1, "Atraxa, Praetors' Voice": 0,
    "Bloom Tender": 1, "Carth the Lion": 2, "Chromatic Lantern": 3, "Counterspell": 0, "Damn": 0,
    "Deepglow Skate": 4, "Delighted Halfling": 0, "Doubling Season": 4, "Dovin's Veto": 0,
    "Elspeth, Sun's Champion": 4, "Evolution Sage": 2, "Farseek": 1, "Farewell": 4, "Flux Channeler": 2,
    "Ichormoon Gauntlet": 2, "Inexorable Tide": 3, "Innkeeper's Talent": 1, "Kaya, Intangible Slayer": 3,
    "Liliana, Dreadhorde General": 4, "Mana Drain": 0, "Mutational Advantage": 1, "Narset, Parter of Veils": 1,
    "Nature's Lore": 1, "Nicol Bolas, Dragon-God": 0, "Oath of Nissa": 0, "Oath of Teferi": 3,
    "Oko, the Ringleader": 2, "Paradox Haze": 2, "Path to Exile": 0, "Rhystic Study": 2,
    "Ripples of Potential": 1, "Sol Ring": 1, "Sphinx of the Second Sun": 6, "Sterling Grove": 0,
    "Supreme Verdict": 1, "Swan Song": 0, "Swords to Plowshares": 0, "Tamiyo, Compleated Sage": 2,
    "Tamiyo, Field Researcher": 1, "Teferi, Hero of Dominaria": 3, "Teferi, Temporal Archmage": 4,
    "Teferi, Time Raveler": 1, "Teferi, Who Slows the Sunset": 2, "The Chain Veil": 4,
    "The Eternal Wanderer": 4, "The Peregrine Dynamo": 3, "Three Visits": 1, "Toxic Deluge": 2,
    "Ugin, the Spirit Dragon": 8, "Urza Assembles the Titans": 3, "Veil of Summer": 0, "Void Rend": 0,
    "Vorinclex, Monstrous Raider": 4, "Vraska, Betrayal's Sting": 4, "Silent Arbiter": 4,
    "Dueling Grounds": 1, "Sphere of Safety": 4, "Ghostly Prison": 2,
    "Tam, the Possibility": 1, "Loyal Tutor": 0, "Entrust the Spark": 3,
    "Dihada, Binder of Wills": 1, "Commodore Guff": 1, "Vronos, Masked Inquisitor": 3, "Sarkhan the Masterless": 3,
    "Sisay, Weatherlight Captain": 2,
    "Arcane Denial": 1, "An Offer You Can't Refuse": 0, "Negate": 1, "Disallow": 1, "Force of Negation": 1,
    "Counterflux": 0, "Pact of Negation": 0, "Heroic Intervention": 1, "Fellwar Stone": 2, "Control Dead Card": 99,
}

# Tipo de planeswalker (CR 205.3j) de cada PW da lista, do `type_line` real
# (Scryfall). The Eternal Wanderer e' "Legendary Planeswalker" SEM subtipo.
# Usado pelo X da Tam, the Possibility ("the number of planeswalker types
# among planeswalkers you control").
PW_TYPES = {
    "Aminatou, the Fateshifter": "Aminatou", "Ashiok, Dream Render": "Ashiok",
    "Elspeth, Sun's Champion": "Elspeth", "Kaya, Intangible Slayer": "Kaya",
    "Liliana, Dreadhorde General": "Liliana", "Narset, Parter of Veils": "Narset",
    "Nicol Bolas, Dragon-God": "Bolas", "Oko, the Ringleader": "Oko",
    "Tamiyo, Compleated Sage": "Tamiyo", "Tamiyo, Field Researcher": "Tamiyo",
    "Teferi, Hero of Dominaria": "Teferi", "Teferi, Temporal Archmage": "Teferi",
    "Teferi, Time Raveler": "Teferi", "Teferi, Who Slows the Sunset": "Teferi",
    "The Eternal Wanderer": None, "Ugin, the Spirit Dragon": "Ugin",
    "Vraska, Betrayal's Sting": "Vraska",
    "Dihada, Binder of Wills": "Dihada", "Commodore Guff": "Guff",
    "Vronos, Masked Inquisitor": "Vronos", "Sarkhan the Masterless": "Sarkhan",  # candidatas 2026-09-29
}

# Achado real 2026-08-28 (auditoria de checklist): Farseek/Nature's
# Lore/Three Visits eram conjurados como Sorcery generica e iam direto pro
# cemiterio, sem NENHUMA busca real - puro sink de mana. Pools reais
# (type_line, Scryfall) de terrenos desta decklist que se qualificam:
BASIC_LAND_NAMES = {"Snow-Covered Forest", "Snow-Covered Island", "Snow-Covered Mountain",
                     "Snow-Covered Plains", "Snow-Covered Swamp"}
FARSEEK_POOL = {"Badlands", "Bayou", "Blood Crypt", "Breeding Pool", "Godless Shrine",
                 "Hallowed Fountain", "Overgrown Tomb", "Plateau", "Sacred Foundry", "Savannah",
                 "Scrubland", "Snow-Covered Island", "Snow-Covered Mountain", "Snow-Covered Plains",
                 "Snow-Covered Swamp", "Steam Vents", "Stomping Ground", "Taiga", "Temple Garden",
                 "Tropical Island", "Tundra", "Underground Sea", "Volcanic Island", "Watery Grave"}
FOREST_FETCH_POOL = {"Bayou", "Breeding Pool", "Overgrown Tomb", "Savannah", "Snow-Covered Forest",
                      "Stomping Ground", "Taiga", "Temple Garden", "Tropical Island"}
LAND_FETCH_SPELLS = {"Farseek", "Nature's Lore", "Three Visits"}

# Achado real 2026-08-28 (usuario: "Preciso que os counters de lealdade e
# ativacoes de planeswalker sejam sempre contabilizados, a base do
# Prismatic Bridge e essa!"): lealdade inicial real (Scryfall) dos 17
# planeswalkers da lista - nenhum tinha lealdade rastreada antes, so a tag
# decorativa "planeswalker". Ver regra permanente nova em
# references/goldfish-sim-card-rules.md, categoria 12.
PLANESWALKER_STARTING_LOYALTY = {
    "Aminatou, the Fateshifter": 3, "Ashiok, Dream Render": 5,
    "Elspeth, Sun's Champion": 4, "Kaya, Intangible Slayer": 6,
    "Liliana, Dreadhorde General": 6, "Narset, Parter of Veils": 5,
    "Nicol Bolas, Dragon-God": 4, "Oko, the Ringleader": 3,
    "Tamiyo, Compleated Sage": 5, "Tamiyo, Field Researcher": 4,
    "Teferi, Hero of Dominaria": 4, "Teferi, Temporal Archmage": 5,
    "Teferi, Time Raveler": 4, "Teferi, Who Slows the Sunset": 4,
    "The Eternal Wanderer": 5, "Ugin, the Spirit Dragon": 7,
    "Vraska, Betrayal's Sting": 6,
    "Dihada, Binder of Wills": 5, "Commodore Guff": 5,
    "Vronos, Masked Inquisitor": 5, "Sarkhan the Masterless": 5,  # candidatas 2026-09-29 (Scryfall)
}
# Tamiyo, Compleated Sage / Vraska, Betrayal's Sting tem custo "Compleated"
# (paga 2 vida em vez de mana colorida, entra com 2 lealdade a menos) - so
# se aplica quando a carta e' CONJURADA pagando o custo. A Bridge poe a
# carta direto em campo (nao e' um cast), entao a lealdade inicial e'
# sempre a cheia - nao ha custo alternativo a pagar aqui.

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
    mana_spent_this_turn: int = 0
    tapped_lands_this_turn: Set[str] = field(default_factory=set)  # Farseek/Fabled Passage - terreno entra tapped esse turno, resetado em play_turn()
    tapped_land_first_plays_total: int = 0   # correcao de 2026-10-05: vezes em que T1/T2 jogou o terreno virado primeiro
    tapped_land_skipped_for_play_total: int = 0   # ... e vezes em que o ensaio mostrou que isso custaria uma jogada e jogou o desvirado
    commander_land_overrides_total: int = 0   # correcao de 2026-11-11 (COMMANDER_ENABLING_LAND): vezes em que trocou o terreno por um que deixa a Bridge conjuravel neste turno
    evolution_sage_proliferates: int = 0
    payoff_first_casts: int = 0   # correcao de 2026-10-07 (LANDFALL_PAYOFF_FIRST): vezes em que um payoff de landfall foi conjurado ANTES do terreno do turno
    returned_land_landfall_total: int = 0   # correcao de 2026-10-05: terrenos que voltaram ao campo (blink) e dispararam landfall
    mana_held_back: int = 0  # mana nao gasta no ultimo turno, disponivel pra flash no end step alheio (untap so acontece no MEU untap step - CR 500.1 - entao isso NAO reseta pra total_mana entre meus turnos)
    lands_played_total: int = 0

    bridge_in_play: bool = False
    bridge_cast_turn: Optional[int] = None
    bridge_first_cast_turn: Optional[int] = None
    bridge_cast_count: int = 0
    bridge_removed_count: int = 0
    bridge_flash_cast: bool = False
    bridge_triggers: int = 0
    bridge_hits_creature: int = 0
    bridge_hits_planeswalker: int = 0
    bridge_no_hit_empty_library: int = 0
    first_pw_hit_turn: Optional[int] = None

    protectors_removed_count: int = 0
    removal_attempts_total: int = 0
    removal_attempts_wasted: int = 0

    with_greater_auramancy: bool = False

    # Doenca de invocacao pra mana dorks criatura (Bloom Tender, Delighted
    # Halfling) - achado real 2026-08-28 (auditoria de checklist de
    # mecanica): nao existia NENHUM rastreio de turno de entrada, entao
    # ambas produziam mana no proprio turno em que eram conjuradas.
    creature_cast_turn: Dict[str, int] = field(default_factory=dict)

    # Lealdade real dos planeswalkers em campo (nome -> lealdade atual).
    loyalty: Dict[str, int] = field(default_factory=dict)
    pw_draws_total: int = 0
    pw_tokens_created_total: int = 0
    pw_life_gained_total: int = 0
    pw_life_lost_opponent_total: int = 0
    pw_removal_proxy_total: int = 0
    pw_wipe_proxy_total: int = 0
    pw_recursion_total: int = 0
    pw_ultimates_used_total: int = 0
    pw_deaths_total: int = 0
    pw_activations_total: int = 0
    teferi_sunset_emblem: int = 0  # quantos emblemas (a compra acumula: 1 por emblema em cada draw step de oponente)

    # Achado real 2026-08-28 (usuario: "verifique as cartas com niveis,
    # como classes e sagas... o innkeeper's no Prismatic no nivel 3 DOBRA
    # TODOS OS COUNTERS, inclusive os de lealdade de PWs ao entrarem no
    # jogo!"): nivel comeca em 1 (habilidade base) ao ser conjurada, sobe
    # "as a sorcery" pagando o custo real de cada nivel.
    innkeepers_talent_level: int = 1

    # Achados reais 2026-09-01 (leitura linha-a-linha completa do
    # oraculo, "compile TUDO" - a nota antiga do docstring sobre "11
    # criaturas nao-ramp/draw/removal/counter-doubler" ficou desatualizada;
    # verificado carta a carta contra o oraculo real via Scryfall):
    # Sphinx of the Second Sun ("if you cast it, take an extra turn") e
    # Carth the Lion (ETB: tutor de planeswalker + taxa de {1} extra em
    # TODA ativacao de lealdade, inclusive a nossa) sao reais e
    # implementaveis neste motor - Arena Rector (gatilho de MORTE, nao
    # ETB) e The Peregrine Dynamo (copiar gatilho entre N fontes
    # legendarias, mesma excecao arquitetural do Strionic Resonator)
    # permanecem estruturalmente fora de escopo, ver docstring.
    extra_turns_pending: int = 0  # fila generica de turno extra (hoje nenhuma carta da lista usa)
    # CORRIGIDO 2026-09-24: o Sphinx of the Second Sun estava implementado
    # com um texto que a carta NAO tem ("if you cast it, take an extra turn"
    # + sacrificio no upkeep). Oraculo real (Scryfall ao vivo): "At the
    # beginning of each of your postcombat main phases, there is an
    # additional beginning phase after this phase." Ver
    # `sphinx_additional_beginning_phase`.
    sphinx_extra_beginning_phases_total: int = 0
    carth_tutors_total: int = 0

    # Achado real (auditoria oraculo-por-oraculo): "removal"/"counterspell"/
    # "wipe" nas 11 cartas nao-planeswalker (Anguished Unmaking, Blasphemous
    # Act, Counterspell, Damn, Farewell, Mana Drain, Path to Exile, Supreme
    # Verdict, Swords to Plowshares, Toxic Deluge, Void Rend) nunca eram
    # lidas em lugar nenhum -- as cartas eram conjuradas pelo loop generico
    # (corretamente sem efeito de bordo real, Regra 1: sem oponente real, um
    # wipe/remocao sem alvo nao faz nada), mas nem sequer contavam pra
    # metrica de interacao, ao contrario de TODOS os outros decks desta
    # sessao (que tem esse contador pras 5 metricas basicas).
    interaction_spells_cast_total: int = 0

    # Achado real: 3 fontes reais de "ative habilidades de lealdade mais de
    # 1x por turno" nunca implementadas -- Oath of Teferi (estatico,
    # "twice each turn rather than only once"), The Chain Veil ({4},{T}:
    # mais 1x pra CADA planeswalker) e Urza Assembles the Titans capitulo
    # III (2x so' no turno em que resolve). Com 17 planeswalkers na lista,
    # sao os maiores multiplicadores de valor do deck inteiro fora da
    # propria Bridge -- nenhum estava implementado.
    chain_veil_activated_this_turn: bool = False
    urza_chapter: int = 0
    urza_last_ticked_turn: int = -1
    urza_chapter_iii_this_turn: bool = False
    chain_veil_activations_total: int = 0
    urza_pw_cheated_total: int = 0
    urza_pw_tutored_total: int = 0

    # ---- Modo opcional de resiliencia (interacao de oponente), 2026-09-20 ----
    # Porte do mesmo modo ja implementado e validado no Megatron/Ur-Dragon/
    # Hei Bai/Markov/Ulalek/Toph. Todos os campos abaixo ficam INERTES em
    # modo padrao (`simulate_one`/`run_batch`) -- so' tem efeito quando
    # `interaction_rng` e' setado por `simulate_one_with_interaction`, que
    # tambem passa `skip_legacy_removal=True` pra `play_turn` (desliga o
    # sistema antigo `resolve_removal_round`, ver decisao do usuario no
    # checklist-oraculo.md -- os 2 sistemas nao se empilham). `life` e'
    # NOVO neste arquivo (nunca rastreou vida propria) -- serve so' de
    # alvo pro ataque de oponente do modo de resiliencia, comeca em 40.
    interaction_rng: Optional[random.Random] = None
    life: int = 40
    smart_removals_total: int = 0
    smart_removal_log: list = field(default_factory=list)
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
    graveyard_wipe_used: bool = False
    smart_graveyard_snipes_total: int = 0
    smart_graveyard_snipe_log: list = field(default_factory=list)

    # ---- Modelo de combate: ataque de oponente a planeswalkers, 2026-09-24 ----
    # Pedido do usuario ("Conseguimos implementar no goldfish um simulador de
    # ataque aos PW?", aprovado com 3 perfis de mesa + perfil misto). So'
    # ativo quando `attack_profile` e' setado por `simulate_one_with_
    # interaction`; em modo padrao tudo abaixo fica inerte.
    attack_profile: Optional[str] = None
    opp_archetypes: List[str] = field(default_factory=list)
    opp_boards: List[list] = field(default_factory=list)       # por oponente: lista de dicts de criatura
    opp_cmd_cooldown: List[int] = field(default_factory=list)  # voltron: turnos ate recastar o comandante
    opp_cmd_bonus: List[int] = field(default_factory=list)     # voltron: bonus de equipamento que sobra ao recastar
    our_tapped: List[str] = field(default_factory=list)        # atacaram no meu turno, ficam virados ate o meu untap (CR 500.1)
    new_tokens_this_turn: Dict[str, int] = field(default_factory=dict)
    creature_counters: Dict[str, int] = field(default_factory=dict)       # +1/+1 em criatura nomeada (unica)
    token_counters: Dict[str, List[int]] = field(default_factory=dict)    # +1/+1 por instancia de ficha
    elspeth_emblem: int = 0  # quantos emblemas (+2/+2 acumula por emblema; voar nao)
    opp_attackers_total: int = 0
    opp_attacks_on_pw_total: int = 0
    pw_combat_damage_total: int = 0
    pw_combat_deaths_total: int = 0
    face_combat_damage_total: int = 0
    blocks_total: int = 0
    our_blockers_lost_total: int = 0
    opp_creatures_killed_total: int = 0
    our_wipes_cast_total: int = 0
    our_spot_removal_cast_total: int = 0
    pw_defensive_uses_total: int = 0
    attackers_stopped_by_tax_total: int = 0
    attackers_redirected_to_pw_total: int = 0
    attackers_limited_total: int = 0
    our_combat_damage_proxy_total: int = 0
    pw_turns_alive_total: int = 0
    liliana_static_draws_total: int = 0
    arena_rector_triggers_total: int = 0
    tamiyo_fr_marked: List[tuple] = field(default_factory=list)  # +1 da Tamiyo FR: ate' 2 criaturas nossas, ate' meu proximo turno
    tamiyo_fr_combat_draws_total: int = 0
    teferi_hero_emblem: int = 0  # quantos emblemas (cada um exila 1 por compra)
    teferi_emblem_exiles_total: int = 0
    ugin_minus_x_total: int = 0
    oko_combat_copies_total: int = 0
    our_lifelink_gain_total: int = 0
    pw_enter_turn: Dict[str, int] = field(default_factory=dict)
    all_will_be_one_triggers_total: int = 0
    all_will_be_one_kills_total: int = 0
    all_will_be_one_face_damage_total: int = 0
    loyalty_activated_this_turn: bool = False
    chain_veil_life_lost_total: int = 0
    ichormoon_counters_total: int = 0
    beacon_life_total: int = 0
    board_cap_hits_total: int = 0
    mana_bonus_this_turn: int = 0
    pending_end_step_land_untaps: int = 0
    teferi_ta_emblem: bool = False
    bolas_ult_used: bool = False
    tamiyo_free_cast: bool = False
    bolas_borrowed_total: int = 0
    gauntlet_turn_this_turn: bool = False
    gauntlet_extra_turns_total: int = 0
    opp_poison: List[int] = field(default_factory=lambda: [0] * N_OPPONENTS)
    opp_alive: List[bool] = field(default_factory=lambda: [True] * N_OPPONENTS)
    opp_eliminated_total: int = 0
    activations_this_turn: list = field(default_factory=list)
    dynamo_used_turn: int = -1
    dynamo_copies_total: int = 0
    chain_veil_copies_this_turn: int = 0
    nesting_moves_total: int = 0
    phased_out: Set[str] = field(default_factory=set)          # Ripples of Potential: ate' o meu proximo untap
    mutational_protected: Set[str] = field(default_factory=set) # Mutational Advantage: ate' o fim do turno atual
    bridge_uncounterable: bool = False
    mana_drain_pending: int = 0
    our_counters_cast_total: int = 0
    # Candidatas a substituir a Mana Drain (2026-12-16)
    heroic_protected: Set[str] = field(default_factory=set)     # Heroic Intervention: hexproof + indestrutivel ate' o fim do turno
    denial_draws_pending: int = 0                                # Arcane Denial: eu compro 1 no proximo upkeep
    denial_cards_drawn_total: int = 0
    opp_cards_gifted_total: int = 0                              # Arcane Denial: ate' 2 cartas do oponente (so' contagem: o oponente nao tem biblioteca)
    opp_treasures_gifted_total: int = 0                          # An Offer You Can't Refuse: 2 Treasures do oponente (so' contagem)
    force_pitched_total: int = 0                                 # Force of Negation conjurada pelo custo alternativo
    heroic_saves_total: int = 0
    pact_due: int = 0                                            # Pact of Negation: pagar {3}{U}{U} no proximo upkeep
    pact_paid_total: int = 0
    pact_losses_total: int = 0
    opp_spells_stopped_total: int = 0
    protective_instants_total: int = 0
    plaza_saves_total: int = 0
    ward_stops_total: int = 0
    sterling_grove_tutors_total: int = 0
    notebook_last_turn: int = -1
    notebook_draws_total: int = 0
    instant_pw_windows_total: int = 0
    token_copies: Dict[str, int] = field(default_factory=dict)  # fichas-copia com o MESMO nome da carta (Oko -5, Tamiyo CS -X)
    crime_this_turn: bool = False
    oko_minus5_total: int = 0
    token_copies_created_total: int = 0
    legend_rule_total: int = 0
    discards_total: int = 0
    pw_activated_this_turn: Set[str] = field(default_factory=set)
    pending_end_step_returns: List[str] = field(default_factory=list)
    blinks_total: int = 0
    oath_etbs_total: int = 0
    aminatou_bridge_setups_total: int = 0
    shock_life_paid_total: int = 0
    pain_life_lost_total: int = 0
    died_turn: Optional[int] = None  # 1o turno (meu) em que a vida chegou a <= 0 -- o motor nao encerra a partida; a metrica marca
    pillowfort_first_turn: Optional[int] = None   # A/B: 1o turno com Silent Arbiter/Dueling Grounds/Sphere/Ghostly Prison em campo
    pillowfort_turns_total: int = 0
    # ---- Rodada Reality Fracture (2026-09-25) ----
    late_pw_activations_total: int = 0   # PW que entrou no main phase depois da passada e ativou no mesmo turno (CR 606.3)
    pre_activation_window: bool = False  # do meu untap ate' a passada de ativacoes (capitulo III da Urza ainda vale "this turn")
    urza_extra_lore_total: int = 0       # vezes que proliferate/Deepglow Skate puseram lore na Urza
    tam_used_turn: int = -99
    round_end_tapped: Set[tuple] = field(default_factory=set)
    tam_dynamo_copies_total: int = 0
    tam_activations_total: int = 0
    tam_proliferates_total: int = 0
    tam_mana_saved_total: int = 0
    loyal_tutor_bridge_total: int = 0    # PW tutorado pro topo e posto em campo pela Bridge
    loyal_tutor_draw_total: int = 0      # PW tutorado pro topo e comprado (sem Bridge em campo)
    entrust_casts_total: int = 0
    entrust_upgrade_mv_total: int = 0    # MV do PW buscado - MV do sacrificado (soma)
    # Metricas robustas de velocidade (2026-09-25): a contagem de ultimates
    # explode nas partidas ja' ganhas (loops de Oko/Doubling Season/Gauntlet
    # chegam a 80+ "ultimates"), entao a media dela nao compara variantes.
    first_ult_turn: Optional[int] = None  # 1o turno JOGADO (turnos extras contam) com ultimate
    turns_with_ult: int = 0
    _ults_seen: int = 0
    # ---- Candidatas do usuario (2026-09-29): Dihada, Commodore Guff, Vronos, Sarkhan the Masterless ----
    cand_stats: Dict[str, int] = field(default_factory=dict)     # contadores por carta (ver `_cs`)
    treasure_stock: int = 0                    # Treasures nao gastos (Dihada -3): 1 mana de qualquer cor cada, persistem entre turnos
    wizard_pool: int = 0                       # fichas Wizard (Guff) prontas neste turno: mana {R} so' pra magia de PW
    pending_phase_out: List[str] = field(default_factory=list)   # Vronos +1: sai de fase no proximo end step
    sarkhan_animated: Set[str] = field(default_factory=set)      # PWs que viraram Dragao 4/4 (nao sao PW ate' o fim do turno)
    dihada_shield: Optional[str] = None        # +2 da Dihada: criatura lendaria com vigilancia/lifelink/indestrutivel ate' meu proximo turno
    vronos_constructs: List[str] = field(default_factory=list)   # -7 do Vronos: artefatos que viraram Construct 9/9
    artifact_enter_turn: Dict[str, int] = field(default_factory=dict)  # turno em que cada artefato nao-criatura entrou (ruling do Construct)
    stolen_power_this_turn: int = 0            # Dihada -11: poder das criaturas roubadas (atacam com haste)
    instant_window: bool = False               # dentro de `instant_speed_pw_window` (emblema do Teferi, Temporal Archmage)

    def draw(self, n: int = 1):
        for _ in range(n):
            if self.library:
                self.hand.append(self.library.pop(0))
                for _ in range(self.teferi_hero_emblem if self.attack_profile is not None else 0):
                    # Emblema do Teferi, Hero of Dominaria (-8): "Whenever you
                    # draw a card, exile target permanent an opponent
                    # controls." So' ha' permanente de oponente rastreado no
                    # modelo de combate.
                    _teferi_hero_emblem_trigger(self)

    def has(self, name: str) -> bool:
        return name in self.battlefield

# =========================================================
# MANA MODEL
# =========================================================

def permanent_colors(name: str) -> Set[str]:
    """Cor REAL de um permanente em campo. Terreno e' incolor (CR 105.2c --
    o `CARD_DB` guarda a identidade de cor nos terrenos, que NAO e' cor).
    Achado real 2026-09-24 (Regra #3): a Bloom Tender ("For each color
    among permanents you control") contava as "cores" dos terrenos."""
    return set() if is_land(name) else C(name).colors


def legendary_permanent_colors(state: GameState) -> Set[str]:
    """Cores entre os permanentes LENDARIOS em campo (Plaza of Heroes). A
    propria The Prismatic Bridge e' "Legendary Enchantment" de 5 cores."""
    out: Set[str] = set()
    for c in set(state.battlefield):
        if c in LEGENDARY_CARD_NAMES or c == COMMANDER:
            out |= permanent_colors(c)
    return out


def _dork_ready(state: GameState, card: str) -> bool:
    return state.creature_cast_turn.get(card, -1) < state.turn

def total_mana(state: GameState) -> int:
    total = 0
    colors_in_play = None
    for card in state.battlefield:
        if has_tag(card, "fabled_passage"):
            continue  # sem habilidade de mana propria - so' fetch (try_fabled_passage)
        if is_land(card):
            if card in state.tapped_lands_this_turn:
                continue  # entrou tapped esse turno (Farseek/Fabled Passage), ainda nao produz
            total += 1
        elif card == "Sol Ring":
            total += 2
        elif has_tag(card, "bloom_tender"):
            if _dork_ready(state, card):
                if colors_in_play is None:
                    colors_in_play = {cc for c in set(state.battlefield) for cc in permanent_colors(c)}
                total += len(colors_in_play)
        elif has_tag(card, "ramp") and card != "Delighted Halfling":
            if C(card).type == "Creature" and not _dork_ready(state, card):
                continue  # doenca de invocacao (CR 302.6) - so' pra criatura
            total += 1
        elif card == "Delighted Halfling":
            if _dork_ready(state, card):
                total += 1  # so' o {T}: Add {C} incondicional
    return total + state.treasure_stock  # Treasure (Dihada -3): 1 mana de qualquer cor, gasto no fim do turno (`_settle_treasures`)

def color_sources(state: GameState, color: str, legendary_spell: bool = False, pw_spell: bool = False) -> int:
    # Oath of Nissa: "You may spend mana as though it were mana of any color
    # to cast planeswalker spells." (achado 2026-09-24: estatico nunca
    # implementado) -- qualquer fonte de mana paga qualquer cor pra PW.
    if pw_spell and state.has("Oath of Nissa"):
        return 99
    n = 0
    world_tree_active = "The World Tree" in state.battlefield and sum(1 for c in state.battlefield if is_land(c)) >= 6
    lantern_active = "Chromatic Lantern" in state.battlefield
    colors_in_play = None
    legendary_colors = None
    for card in state.battlefield:
        base_produces = C(card).produces
        # Chromatic Lantern / The World Tree (6+ terrenos): TODO terreno em
        # campo ganha "{T}: Add one mana of any color" via efeito estatico.
        if is_land(card) and (lantern_active or world_tree_active) and card != "Chromatic Lantern":
            n += 1
            continue
        if has_tag(card, "bloom_tender"):
            if colors_in_play is None:
                colors_in_play = {cc for c in set(state.battlefield) for cc in permanent_colors(c)}
            if _dork_ready(state, card) and color in colors_in_play:
                n += 1
            continue
        if card == "Plaza of Heroes":
            # "{T}: Add one mana of any color. Spend this mana only to cast a
            # legendary spell." + "{T}: Add one mana of any color among
            # legendary permanents you control." (achado 2026-09-24: so' o
            # {C} existia)
            if legendary_colors is None:
                legendary_colors = legendary_permanent_colors(state)
            if legendary_spell or color in legendary_colors:
                n += 1
            continue
        if card == "Interplanar Beacon":
            # "{1}, {T}: Add two mana of different colors. Spend this mana
            # only to cast planeswalker spells." -- o {1} sai de outra fonte,
            # entao o total de mana nao muda (2 por 2); o ganho e' a cor.
            if pw_spell:
                n += 1
            continue
        if has_tag(card, "legendary_only_color"):
            # Delighted Halfling: "{T}: Add one mana of any color. Spend this
            # mana only to cast a legendary spell". CORRIGIDO 2026-09-24: o
            # filtro `color not in produces` (produces={"C"}) vinha ANTES
            # deste, entao a mana colorida pra lendaria nunca contava.
            if legendary_spell and _dork_ready(state, card):
                n += 1
            continue
        if color not in base_produces:
            continue
        if C(card).type == "Creature" and not _dork_ready(state, card):
            continue
        n += 1
    return n + state.treasure_stock  # Treasure: "Add one mana of any color"

def remaining_mana(state: GameState) -> int:
    # `mana_bonus_this_turn`: permanentes de mana que um efeito DESVIRA no
    # meio do turno (Teferi Temporal Archmage -1, Teferi Who Slows the
    # Sunset +1) -- o jogador conjura primeiro e desvira depois.
    return total_mana(state) + state.mana_bonus_this_turn - state.mana_spent_this_turn

def bridge_effective_mv(state: GameState) -> int:
    return C(COMMANDER).mv + 2 * state.bridge_cast_count

def _creatures_on_battlefield(state: GameState) -> int:
    ours = sum(1 for c in state.battlefield if C(c).type == "Creature")
    return ours + sum(len(b) for b in state.opp_boards)


def spell_cost(state: GameState, card: str) -> int:
    """Custo REAL de conjurar agora (achado 2026-09-24: o loop generico
    usava sempre o MV impresso).
    - Blasphemous Act: "{8}{R}... costs {1} less for each creature on the
      battlefield" (minimo {R}).
    - Tamiyo's Notebook (Tamiyo, Compleated Sage -7): "Spells you cast cost
      {2} less to cast" (so' a parte generica; vale pra Bridge tambem).
    - Emblema da Tamiyo, Field Researcher: "You may cast spells from your
      hand without paying their mana costs" (a Bridge vem da zona de
      comando, nao da mao -- nao conta)."""
    if card != COMMANDER and state.tamiyo_free_cast and card in state.hand:
        return 0
    if card == COMMANDER:
        base = bridge_effective_mv(state)
        generic = base - 5  # {W}{U}{B}{R}{G} + imposto de comandante (generico)
    elif card == "Blasphemous Act":
        base = max(1, 9 - _creatures_on_battlefield(state))
        generic = base - 1
    else:
        base = C(card).mv
        generic = GENERIC_MANA.get(card, max(0, base - len(C(card).colors)))
    reduction = 0
    if "Tamiyo's Notebook" in state.battlefield:
        reduction += 2
    if C(card).type == "Planeswalker":
        # Tam, the Possibility: "Planeswalker spells you cast cost {1} less to
        # cast." (cada copia em campo reduz de novo)
        reduction += state.battlefield.count("Tam, the Possibility")
        # Fichas Wizard do Commodore Guff: "{T}: Add {R}. Spend this mana only
        # to cast a planeswalker spell." Modelada como abatimento da parte
        # GENERICA (conservador: a {R} tambem pagaria um simbolo {R}).
        reduction += _wizard_avail(state)
    return base - min(generic, reduction)


def _wizard_avail(state: GameState) -> int:
    """Wizards do Guff prontos (sem doenca de invocacao) e ainda em campo."""
    if state.wizard_pool <= 0:
        return 0
    return min(state.wizard_pool, state.battlefield.count("Wizard Token"))


def _wizard_used(state: GameState, card: str) -> int:
    """Quantos Wizards `spell_cost` gasta ao conjurar `card` agora (o pool so'
    baixa no cast, nao em cada consulta de custo)."""
    if C(card).type != "Planeswalker" or _wizard_avail(state) <= 0:
        return 0
    if card != COMMANDER and state.tamiyo_free_cast and card in state.hand:
        return 0
    generic = GENERIC_MANA.get(card, max(0, C(card).mv - len(C(card).colors)))
    other = (2 if "Tamiyo's Notebook" in state.battlefield else 0) + state.battlefield.count("Tam, the Possibility")
    return max(0, min(generic, other + _wizard_avail(state)) - min(generic, other))


def tam_discount(state: GameState, card: str) -> int:
    """Quanto a(s) Tam abateu do custo de `card` agora (so' metrica)."""
    if C(card).type != "Planeswalker" or "Tam, the Possibility" not in state.battlefield:
        return 0
    if state.tamiyo_free_cast and card in state.hand:
        return 0
    generic = GENERIC_MANA.get(card, 0) - (2 if "Tamiyo's Notebook" in state.battlefield else 0)
    return max(0, min(generic, state.battlefield.count("Tam, the Possibility")))


def can_cast(state: GameState, card: str) -> bool:
    if card != COMMANDER and state.tamiyo_free_cast and card in state.hand:
        return True  # sem pagar custo de mana: nem mana nem cor
    mv = spell_cost(state, card)
    if remaining_mana(state) < mv:
        return False
    legendary = card == COMMANDER or card in LEGENDARY_CARD_NAMES
    pw_spell = C(card).type == "Planeswalker"
    for color in C(card).colors:
        if color_sources(state, color, legendary_spell=legendary, pw_spell=pw_spell) < 1:
            return False
    return True

# =========================================================
# MULLIGAN (simplificado - so garante mao jogavel de terrenos)
# =========================================================

# Rocks/dorks reais que aceleram de verdade (validado por analise de
# correlacao, n=8000 maos, 2026-08-21): Sol Ring/Arcane Signet/Bloom
# Tender/Delighted Halfling/Chromatic Lantern reduzem o turno medio da
# 1a conjuracao da Bridge de ~4,1-4,2 pra ~3,2-3,8 quando estao na mao
# inicial. Farseek/Nature's Lore/Three Visits (tutores de terreno) NAO
# entram aqui de proposito - a mesma analise mostrou que eles pioram a
# velocidade (custam carta+2 mana pra fazer o que 1 land drop ja faz de
# graca), entao nao contam como equivalente a um rock pra decisao de
# mulligan.
FAST_RAMP_ROCKS_DORKS = {"Sol Ring", "Arcane Signet", "Chromatic Lantern", "Bloom Tender", "Delighted Halfling",
                         "Fellwar Stone"}   # Fellwar Stone (candidata 2026-12-16): mesma funcao do Arcane Signet no simulador

def should_keep(hand: List[str]) -> bool:
    # Heuristico validado por dados (n=8000, 2026-08-21): 2 terrenos sem
    # rock e uma mao ruim de verdade (turno medio 5,72, 31,8% nunca
    # conjura a Bridge) - pior que 3 terrenos sozinhos (4,50/14,0%), que
    # por sua vez e pior que 2 terrenos + 1 rock (4,32/12,2%). Exige 3+
    # terrenos OU 2 terrenos + pelo menos 1 rock/dork real.
    lands = sum(1 for c in hand if is_land(c))
    if lands > 5:
        return False
    if lands >= 3:
        return True
    if lands == 2:
        return any(c in FAST_RAMP_ROCKS_DORKS for c in hand)
    return False

def choose_bottom(hand: List[str], n: int) -> List[str]:
    nonlands = [c for c in hand if not is_land(c)]
    nonlands.sort(key=lambda c: -C(c).mv)
    return nonlands[:n] if len(nonlands) >= n else (nonlands + [c for c in hand if is_land(c)])[:n]

# =========================================================
# LAND DROP
# =========================================================

SHOCKLANDS = {"Blood Crypt", "Breeding Pool", "Godless Shrine", "Hallowed Fountain", "Overgrown Tomb",
              "Sacred Foundry", "Steam Vents", "Stomping Ground", "Temple Garden", "Watery Grave"}
PAINFUL_ANY_TAP = ("City of Brass", "Mana Confluence")  # 1 de dano/vida TODA vez que gera mana


def _greedy_spend(state: GameState) -> int:
    """Quanto de mana a politica de conjuracao gastaria agora (mais barato
    primeiro, cor checada) -- so' pra decidir se 1 mana a mais muda algo."""
    budget = remaining_mana(state)
    costs = []
    for c in state.hand:
        if is_land(c) or c == COMMANDER:
            continue
        legendary = c in LEGENDARY_CARD_NAMES
        pw_spell = C(c).type == "Planeswalker"
        if all(color_sources(state, col, legendary_spell=legendary, pw_spell=pw_spell) >= 1 for col in C(c).colors):
            costs.append(spell_cost(state, c))
    spent = 0
    if not state.bridge_in_play and can_cast(state, COMMANDER):
        spent = spell_cost(state, COMMANDER)  # main_phase conjura a Bridge ANTES do resto
    for cost in sorted(costs):
        if spent + cost <= budget:
            spent += cost
    return spent


def _extra_mana_unlocks_cast(state: GameState, extra: int) -> bool:
    """`extra` mana a mais neste turno muda o que a politica conjura?"""
    before = _greedy_spend(state)
    state.mana_bonus_this_turn += extra
    after = _greedy_spend(state)
    state.mana_bonus_this_turn -= extra
    return after > before


def _shock_pays_life(state: GameState, land: str) -> bool:
    """Shockland: "As this land enters, you may pay 2 life. If you don't, it
    enters tapped." Politica: paga so' se a mana dela muda o que da' pra
    conjurar neste turno (e, no modelo de combate, com vida > 10)."""
    if attack_model_on(state) and state.life <= 10:
        return False
    untapped = _greedy_spend(state)
    state.tapped_lands_this_turn.add(land)
    tapped = _greedy_spend(state)
    state.tapped_lands_this_turn.discard(land)
    return untapped > tapped


def _apply_pain(state: GameState):
    """City of Brass ("Whenever this land becomes tapped, it deals 1 damage
    to you") e Mana Confluence ("{T}, Pay 1 life") -- achado 2026-09-24:
    nenhuma das 2 custava vida. O modelo de mana e' agregado, entao a
    aproximacao e': essas 2 sao viradas por ultimo, so' quando o gasto do
    turno passa do que as fontes sem dor cobrem. Brushland ("{T}: Add {C}"
    sem dor, cor com 1 de dano) e' tratada como virada pra {C} (sem dor)."""
    n_pain = sum(state.battlefield.count(c) for c in PAINFUL_ANY_TAP)
    if not n_pain:
        return
    painless = total_mana(state) - sum(1 for c in state.battlefield
                                       if c in PAINFUL_ANY_TAP and c not in state.tapped_lands_this_turn)
    dmg = max(0, min(n_pain, state.mana_spent_this_turn - painless))
    state.life -= dmg
    state.pain_life_lost_total += dmg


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
T1_MANA_GENERATORS = frozenset(('Delighted Halfling', 'Sol Ring'))
T1_MANA_GENERATORS_IMPORTANT = True
T1_ALL_ONE_DROPS_IMPORTANT = False
T1_POLICY_DIAG = False              # so' validacao: conta em T1_POLICY_CHANGES_ANYWHERE as escolhas em que a politica nova difere da anterior (inclusive em copias de ensaio a seco); nao muda o jogo
T1_POLICY_CHANGES_ANYWHERE = 0

# ---------------------------------------------------------------------------
# COMMANDER_ENABLING_LAND (2026-11-11; classe (o) da Regra #10 do CLAUDE.md, achada no Mothman na partida manual #3 e medida aqui em `varredura-2026-10-05/resumos/audit_terreno_comandante_pb_*`):
# a ESCOLHA do terreno ignorava que OUTRO terreno da mao deixaria a Prismatic Bridge (lendaria, 5 cores) conjuravel NESTE turno. A Plaza of Heroes ("{T}: Add one mana of any color. Spend this
# mana only to cast a legendary spell") tem `produces={"C"}`, entao a heuristica "terreno que cobre cor que falta" nunca a preferia. Agora, com a Bridge fora de campo e nao conjuravel,
# se algum terreno da mao (nao fetch, nao entra virado; shockland so' se a propria politica pagaria os 2 de vida) a deixaria conjuravel neste turno (ensaio a seco: o terreno entra em campo
# so' para a checagem e sai em seguida), joga o primeiro deles na ordem do deck. False = o comportamento de 1b7dd73, bit a bit.
COMMANDER_ENABLING_LAND = True
COMMANDER_LAND_OVERRIDES_ANYWHERE = 0   # diagnostico: trocas aplicadas EM QUALQUER estado (inclusive copias de ensaio a seco); nao afeta o jogo


def _tl_is_tapped(state, name: str) -> bool:
    return name == "The World Tree"


def _tl_develop(sim, log: list):
    """Fase de conjuracao pre-combate do turno: a mesma sequencia que o turno roda logo depois de `play_land`."""
    main_phase(sim, log)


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


def commander_enabling_land(state: GameState, ordered: list):
    """COMMANDER_ENABLING_LAND: a Bridge esta fora de campo, nao e' conjuravel agora e algum terreno da mao, jogado AGORA, a deixaria conjuravel neste turno (ensaio a seco: o terreno entra em
    campo so' para a checagem e sai em seguida). Devolve o primeiro deles na ordem do deck, ou None."""
    if state.bridge_in_play or can_cast(state, COMMANDER):
        return None
    ok = set()
    for c in dict.fromkeys(ordered):
        if has_tag(c, "fabled_passage") or "fetch" in C(c).tags or _tl_is_tapped(state, c):
            continue
        state.battlefield.append(c)
        try:
            if c in SHOCKLANDS and not _shock_pays_life(state, c):
                continue          # entraria virada: nao libera neste turno
            libera = can_cast(state, COMMANDER)
        finally:
            state.battlefield.remove(c)
        if libera:
            ok.add(c)
    return next((c for c in ordered if c in ok), None)


def play_land(state: GameState, log: List[Dict]):
    if state.land_played:
        return
    lands_in_hand = [c for c in state.hand if is_land(c)]
    if not lands_in_hand:
        return
    # prioriza terreno que cobre cor que falta
    have_colors = set()
    for c in state.battlefield:
        have_colors |= C(c).produces
    missing = {"W", "U", "B", "R", "G"} - have_colors
    best = None
    for c in lands_in_hand:
        if C(c).produces & missing:
            best = c
            break
    ordered = list(lands_in_hand)
    if best:
        ordered.remove(best)
        ordered.insert(0, best)
    choice = tapped_first_pick(state, ordered)
    if COMMANDER_ENABLING_LAND and _TL_FORCED is None:      # no ensaio a seco do terreno virado o terreno e' imposto: a troca nao se aplica
        alt = commander_enabling_land(state, ordered)
        if alt is not None and alt != choice:
            global COMMANDER_LAND_OVERRIDES_ANYWHERE
            COMMANDER_LAND_OVERRIDES_ANYWHERE += 1
            state.commander_land_overrides_total += 1
            choice = alt
    state.hand.remove(choice)
    state.battlefield.append(choice)
    if choice == "The World Tree":
        state.tapped_lands_this_turn.add(choice)  # "This land enters tapped." (achado 2026-09-24)
    elif choice in SHOCKLANDS:
        if _shock_pays_life(state, choice):
            state.life -= 2
            state.shock_life_paid_total += 2
        else:
            state.tapped_lands_this_turn.add(choice)
    state.land_played = True
    state.lands_played_total += 1
    on_land_enters(state, log)

# Correcao de 2026-10-05 (varredura mecanica de landfall, `varredura-2026-10-05/resumos/audit_landfall_ANTES.txt`): o terreno que VOLTA ao campo (blink da Aminatou, the Fateshifter /
# Oath of Teferi no end step) e' um terreno que entra: dispara landfall (Evolution Sage: proliferate) como qualquer outro. `_return_to_battlefield` so' despachava ETB de PW/criatura/nao-criatura.
# Medido: 7 entradas em 300 partidas sem a chamada de landfall (2.375 entradas x 2.368 chamadas). Com a chave em False o comportamento antigo volta bit a bit.
LAND_ENTER_TRIGGERS_ALL_ENABLED = True


def on_land_enters(state: GameState, log: List[Dict]):
    # Evolution Sage: "Landfall - Whenever a land you control enters,
    # proliferate." Achado real 2026-08-28: sem NENHUM despacho de landfall
    # nesse arquivo, mesma classe do bug do Beorn. Achado real 2026-08-28
    # (2a rodada, regra nova de lealdade): agora que a lealdade de
    # planeswalker E' rastreada de verdade, proliferate tem um alvo real -
    # aplicado via proliferate_loyalty() (+1 lealdade em cada planeswalker
    # que controla, dobrado se Doubling Season/Vorinclex em campo).
    if "Evolution Sage" in state.battlefield:
        state.evolution_sage_proliferates += 1
        proliferate_loyalty(state, log, source="evolution_sage")

def do_land_fetch_spell(state: GameState, card: str, log: List[Dict]):
    """Farseek/Nature's Lore/Three Visits - busca real de terreno, corrigindo
    o achado 2026-08-28: eram Sorcery generica sem NENHUM efeito de board,
    puro sink de mana."""
    pool = FARSEEK_POOL if card == "Farseek" else FOREST_FETCH_POOL
    available = [c for c in state.library if c in pool]
    if not available:
        return
    have_colors = set()
    for c in state.battlefield:
        have_colors |= C(c).produces
    missing = {"W", "U", "B", "R", "G"} - have_colors
    best = next((c for c in available if C(c).produces & missing), available[0])
    state.library.remove(best)
    state.battlefield.append(best)
    if card == "Farseek":
        state.tapped_lands_this_turn.add(best)  # "put onto the battlefield tapped"
    log.append({"action": "land_fetch", "card": card, "target": best, "turn": state.turn})
    on_land_enters(state, log)


def _carth_lion_look_at_top7(state: GameState, log: List[Dict], source: str):
    """Carth the Lion (Scryfall, oraculo real): 'Whenever Carth enters
    or a planeswalker you control dies, look at the top seven cards of
    your library. You may reveal a planeswalker card from among them
    and put it into your hand. Put the rest on the bottom of your
    library in a random order.'

    Extraido de `do_carth_etb` (achado real 2026-09-20, ao auditar como
    `remove_permanent` do modo de resiliencia deveria interagir com
    `state.loyalty`): 2 bugs reais encontrados na mesma funcao, os 2
    JA' alcancaveis em modo padrao, sem relacao nenhuma com o modo de
    resiliencia -- so' achados por estar auditando esta area por outro
    motivo.

    1. **"Put the rest on the bottom" estava colocando no TOPO**
       (`state.library = top7 + rest`) -- inverteu duas vezes o
       posicionamento real (nem "topo" nem realmente "random" no
       sentido correto de fundo). Corrigido: `rest + shuffled_top7`.
    2. **A metade "morte de planeswalker" nunca disparava** -- o
       comentario original (2026-09-01) dizia que "nada remove nossos
       planeswalkers uma vez em campo", mas isso ja' era falso mesmo em
       modo padrao: `add_loyalty()` mata um planeswalker de verdade
       quando a lealdade cai a 0 ou menos (ex.: ultimate que zera a
       propria lealdade) -- medido: 1.861 mortes de planeswalker em
       3.000 partidas de modo padrao, nao um evento raro. Ver hook
       adicionado em `add_loyalty()`."""
    top7 = state.library[:7]
    rest = state.library[7:]
    pw_in_top7 = [c for c in top7 if C(c).type == "Planeswalker"]
    if pw_in_top7:
        found = pw_in_top7[0]
        top7.remove(found)
        state.hand.append(found)
        state.carth_tutors_total += 1
        log.append({"trigger": "carth_tutor", "found": found, "source": source, "turn": state.turn})
    state.rng.shuffle(top7)
    state.library = rest + top7


def do_carth_etb(state: GameState, log: List[Dict]):
    _carth_lion_look_at_top7(state, log, source="etb")


def creature_enters(state: GameState, name: str, log: List[Dict], is_copy: bool = False):
    """Ponto UNICO de 'uma criatura nossa entra no campo' (achado real
    2026-09-24, Regra #1 taxonomia "gatilho compartilhado ligado so' em
    ALGUNS dos pontos"): antes, doenca de invocacao e os ETBs de Deepglow
    Skate ("When this creature enters, double the number of each kind of
    counter on any number of target permanents") e Carth the Lion
    ("Whenever Carth enters...") so' existiam no caminho de CONJURAR da mao.
    Criatura posta em campo pela propria Bridge (o caminho mais comum
    deste deck!), pelo ultimate do Ugin ou copiada pela Tamiyo, Compleated
    Sage entrava sem doenca de invocacao (dork gerava mana no mesmo turno)
    e sem ETB nenhum. "Enters" nao distingue como a carta entrou.
    `is_copy`: ficha-copia (Oko -5) -- a doenca dela e' rastreada por
    instancia (new_tokens_this_turn), sem marcar a carta original."""
    if not is_copy:
        state.creature_cast_turn[name] = state.turn
    if name in CANDIDATE_CREATURES:
        _cs(state, "entered_" + name)
        if state.cand_stats.get("first_turn_" + name) is None:
            state.cand_stats["first_turn_" + name] = state.turn
    _legend_rule_extra(state, name)
    if name == "Deepglow Skate":
        # Sempre escolhe dobrar TODOS os planeswalkers em campo (nunca ha'
        # razao real pra nao escolher) e, no modelo de combate, as +1/+1.
        for pw in list(state.loyalty.keys()):
            add_loyalty(state, pw, state.loyalty[pw], log, reason="deepglow_skate_etb")
        _double_creature_counters(state)
        # Lore da Urza tambem e' "counter on a permanent" (achado 2026-09-25).
        try_urza_extra_lore(state, state.urza_chapter * counter_doubler_multiplier(state), log, source="deepglow_skate")
    if name == "Carth the Lion":
        do_carth_etb(state, log)

def is_token(state: GameState, name: str) -> bool:
    return "Token" in name or name in TOKEN_ONLY_NAMES


TOKEN_ONLY_NAMES = {"Tamiyo's Notebook"}


def noncreature_etb(state: GameState, name: str, log: List[Dict]):
    """ETBs de permanente nao-criatura/nao-PW (achado 2026-09-24: as 2
    Oaths tinham o estatico mas o ETB nunca existia)."""
    _legend_rule_extra(state, name)
    if C(name).type == "Artifact":
        state.artifact_enter_turn[name] = state.turn  # Vronos -7: "controlled continuously since the turn began"
    if name == "Oath of Nissa":
        # "When Oath of Nissa enters, look at the top three cards of your
        # library. You may reveal a creature, land, or planeswalker card from
        # among them and put it into your hand. Put the rest on the bottom of
        # your library in any order."
        _look_take_one(state, 3, pred=lambda c: is_land(c) or C(c).type in ("Creature", "Planeswalker"))
        state.oath_etbs_total += 1
    elif name == "Urza Assembles the Titans" and state.battlefield.count(name) == 1:
        # Saga nova entrando (conjurada, ou ficha-copia da Tamiyo CS de uma
        # Urza que ja' foi sacrificada): Read ahead + capitulo do turno em
        # que entra. (2a Urza ao mesmo tempo -- copia do Oko -5 -- nao tem
        # capitulos rastreados: 📝 o estado guarda uma saga so'.)
        state.urza_chapter = 0
        state.urza_last_ticked_turn = -1
        try_urza_saga_tick(state, log)
    elif name == "Oath of Teferi":
        # "When Oath of Teferi enters, exile another target permanent you
        # control. Return it to the battlefield under its owner's control at
        # the beginning of the next end step."
        tgt = _blink_target(state, exclude="Oath of Teferi", for_delayed=True)
        if tgt is not None:
            _blink(state, tgt, log, delayed=True)
        state.oath_etbs_total += 1


def _return_to_battlefield(state: GameState, name: str, log: List[Dict]):
    state.battlefield.append(name)
    t = C(name).type
    if t == "Planeswalker":
        planeswalker_enters(state, name, log)
    elif t == "Creature":
        creature_enters(state, name, log)
    else:
        noncreature_etb(state, name, log)
        if LAND_ENTER_TRIGGERS_ALL_ENABLED and is_land(name):
            state.returned_land_landfall_total += 1
            on_land_enters(state, log)


def _blink(state: GameState, name: str, log: List[Dict], delayed: bool = False):
    """Exila um permanente nosso e devolve (agora -- Aminatou -1 -- ou no
    proximo end step -- Oath of Teferi). Volta como objeto NOVO: marcadores
    somem, PW volta com a lealdade inicial (x dobradores), ETBs disparam de
    novo. Ficha exilada deixa de existir (rulings das 2 cartas)."""
    if name not in state.battlefield or name == COMMANDER:
        return
    if is_token(state, name):
        state.battlefield.remove(name)
        return
    if name in state.loyalty:
        state.battlefield.remove(name)
        del state.loyalty[name]
    elif C(name).type == "Creature":
        _remove_our_instance(state, (name, None))
    else:
        state.battlefield.remove(name)
        if is_land(name) and name not in state.tapped_lands_this_turn and state.mana_spent_this_turn > 0:
            state.mana_spent_this_turn -= 1  # terreno virado volta desvirado
    state.blinks_total += 1
    if delayed:
        state.pending_end_step_returns.append(name)
    else:
        _return_to_battlefield(state, name, log)


def _blink_target(state: GameState, exclude: str, for_delayed: bool = False) -> Optional[str]:
    """Politica de alvo de blink: Deepglow Skate (dobra de novo todos os
    marcadores) > PW com lealdade bem abaixo da inicial x dobradores (volta
    cheio) > Carth (olha 7 de novo) > Oath of Nissa (olha 3 de novo). Na
    Oath of Teferi o alvo e' obrigatorio ("exile another target"), entao
    cai pra um terreno se nao houver nada melhor."""
    others_loy = sum(v for k, v in state.loyalty.items() if k != exclude)
    if "Deepglow Skate" in state.battlefield and others_loy >= 6:
        return "Deepglow Skate"
    mult = counter_doubler_multiplier(state)
    deficits = [(PLANESWALKER_STARTING_LOYALTY[p] * mult - v, p) for p, v in state.loyalty.items() if p != exclude]
    deficits = [d for d in deficits if d[0] >= 3]
    if deficits:
        return max(deficits)[1]
    for c in ("Carth the Lion", "Oath of Nissa"):
        if c in state.battlefield and c != exclude:
            return c
    if for_delayed:
        lands = [c for c in state.battlefield if is_land(c)]
        if lands:
            return lands[0]
        others = [c for c in state.battlefield if c != exclude and c != COMMANDER]
        return others[0] if others else None
    return None


def try_fabled_passage(state: GameState, log: List[Dict]):
    """Fabled Passage: '{T}, Sacrifice this land: Search your library for a
    basic land card, put it onto the battlefield tapped, then shuffle. Then
    if you control four or more lands, untap that land.' Ativa assim que
    entra (nenhum motivo real pra segurar - vira um basico de verdade, que
    o resto do motor ja sabe usar pra mana)."""
    if "Fabled Passage" not in state.battlefield:
        return
    available = [c for c in state.library if c in BASIC_LAND_NAMES]
    if not available:
        return
    have_colors = set()
    for c in state.battlefield:
        have_colors |= C(c).produces
    missing = {"W", "U", "B", "R", "G"} - have_colors
    best = next((c for c in available if C(c).produces & missing), available[0])
    state.library.remove(best)
    state.battlefield.remove("Fabled Passage")
    state.battlefield.append(best)
    lands_now = sum(1 for c in state.battlefield if is_land(c))
    if lands_now < 4:
        state.tapped_lands_this_turn.add(best)  # so' fica tapped se < 4 terrenos
    log.append({"action": "fabled_passage_crack", "target": best, "turn": state.turn})
    on_land_enters(state, log)

# =========================================================
# BRIDGE ENGINE
# =========================================================
# LEALDADE DE PLANESWALKER (regra nova - ver goldfish-sim-card-rules.md #12)
# =========================================================

def counter_doubler_multiplier(state: GameState) -> int:
    # Doubling Season ("counters... twice that many") e Vorinclex, Monstrous
    # Raider (mesmo efeito pros NOSSOS counters) sao replacement effects
    # reais que dobram lealdade - empilham multiplicativamente (regra real,
    # mesmo padrao ja usado pros dobradores de token no Edgar Markov).
    # Achado real 2026-08-28 (usuario: "verifique as cartas com niveis...
    # o innkeeper's no Prismatic no nivel 3 DOBRA TODOS OS COUNTERS"):
    # Innkeeper's Talent nivel 3 ("If you would put one or more counters on
    # a permanent or player, put twice that many...") e' o MESMO efeito -
    # engine de leveling implementada (ver try_level_up_innkeepers_talent),
    # empilha com os outros 2 igual.
    # Achado real 2026-09-24 (Regra #3): conta CADA copia em campo (a
    # Tamiyo, Compleated Sage -X cria ficha copia de Doubling Season/
    # Vorinclex do cemiterio -- 2 Doubling Seasons = x4). Innkeeper's
    # Talent copiada entra no nivel 1 (nivel de Class nao e' copiavel,
    # CR 716.2b), entao so' o original conta pro nivel 3.
    n = sum(state.battlefield.count(c) for c in ("Doubling Season", "Vorinclex, Monstrous Raider"))
    if "Innkeeper's Talent" in state.battlefield and state.innkeepers_talent_level >= 3:
        n += 1
    return 2 ** n

def cost_counter_multiplier(state: GameState) -> int:
    """Multiplicador pra marcadores postos como CUSTO (habilidade de
    lealdade [+N]) e pra marcadores em JOGADOR (veneno). CORRIGIDO
    2026-09-24 -- ruling oficial da Doubling Season: "if you activate an
    ability whose cost has you put loyalty counters on a planeswalker, the
    number you put on isn't doubled. This is because those counters are put
    on as a cost, not as an effect." ("If an EFFECT would put...", e so'
    em "permanent you control"). Vorinclex e Innkeeper's Talent nivel 3
    dizem "If YOU would put one or more counters on a permanent OR PLAYER"
    -- dobram custo e jogador (ruling do Carth the Lion confirma o
    Vorinclex no pagamento do custo)."""
    n = state.battlefield.count("Vorinclex, Monstrous Raider")
    if "Innkeeper's Talent" in state.battlefield and state.innkeepers_talent_level >= 3:
        n += 1
    return 2 ** n


INNKEEPERS_TALENT_LEVEL_COST = {2: 1, 3: 4}  # {G}=1 pro nivel 2, {3}{G}=4 pro nivel 3

def try_level_up_innkeepers_talent(state: GameState, log: List[Dict]):
    if "Innkeeper's Talent" not in state.battlefield or state.innkeepers_talent_level >= 3:
        return
    next_level = state.innkeepers_talent_level + 1
    cost = INNKEEPERS_TALENT_LEVEL_COST[next_level]
    if remaining_mana(state) < cost or color_sources(state, "G") < 1:
        return
    state.mana_spent_this_turn += cost
    state.innkeepers_talent_level = next_level
    log.append({"trigger": "innkeepers_talent_level_up", "level": next_level, "turn": state.turn})

def _crime(state: GameState):
    """Oko, the Ringleader (ruling): "A player commits a crime as they cast
    a spell, activate an ability, or put a triggered ability on the stack
    that targets at least one opponent, at least one permanent, spell, or
    ability an opponent controls..." Marcado em cada ponto nosso que mira
    oponente ou algo dele."""
    state.crime_this_turn = True


def _leave_to_graveyard(state: GameState, name: str) -> bool:
    """Permanente nosso saindo de campo pra "o cemiterio". Ficha (inclusive
    ficha-copia com o nome da carta -- Oko -5 / Tamiyo CS -X) deixa de
    existir (CR 111.7); carta vai pro cemiterio. Retorna True se foi carta."""
    if state.token_copies.get(name, 0) > 0:
        state.token_copies[name] -= 1
        return False
    if is_token(state, name):
        return False
    state.graveyard.append(name)
    return True


def _planeswalker_dies(state: GameState, pw: str, log: List[Dict], defer_triggers: bool = False) -> int:
    """Cascata de 'um planeswalker seu morre' -- extraida de `add_loyalty()`
    (achado real 2026-09-20, ao portar `remove_permanent` do modo de
    resiliencia) pra ser reusada tanto por lealdade chegando a 0 (causa
    original, self-inflicted via ultimate/custo) quanto por remocao/wipe de
    OPONENTE (`remove_permanent`) -- a regra real ("whenever a planeswalker
    you control dies") nao distingue a CAUSA da morte, so' que ela
    aconteceu. Mesmo comportamento de antes pro call site original
    (confirmado por regressao bit-a-bit do modo padrao)."""
    if pw in state.battlefield:
        state.battlefield.remove(pw)
    _leave_to_graveyard(state, pw)
    if pw in state.loyalty:
        del state.loyalty[pw]
    state.pw_deaths_total += 1
    log.append({"trigger": "planeswalker_death", "pw": pw, "turn": state.turn})
    # Carth the Lion, "...or a planeswalker you control dies" -- achado real
    # 2026-09-20, ver `_carth_lion_look_at_top7`. `defer_triggers` (Entrust the
    # Spark): a morte acontece NO MEIO de uma resolucao -- o gatilho so' resolve
    # depois dela; o chamador dispara (retorna quantos ficaram pendentes).
    if "Carth the Lion" in state.battlefield:
        if defer_triggers:
            return 1
        _carth_lion_look_at_top7(state, log, source="pw_death")
    return 0


def _counters_put(state: GameState, n: int, log: List[Dict], source: str = ""):
    """Ponto UNICO de "voce coloca N marcadores num permanente" (ja' com
    dobradores aplicados). All Will Be One (achado real 2026-09-24: carta
    na lista com ZERO codigo -- tags vazias): "Whenever you put one or more
    counters on a permanent or player, this enchantment deals that much
    damage to target opponent, creature an opponent controls, or
    planeswalker an opponent controls." Ruling oficial (2023-02-04):
    dispara tambem quando um permanente nosso ENTRA com marcadores
    (planeswalker entrando com lealdade). 1 gatilho por permanente que
    recebeu marcadores (proliferate em 3 PWs = 3 gatilhos). Chamado de:
    `add_loyalty` (+N), `planeswalker_enters`, `_add_ctr` (+1/+1 no modelo
    de combate) e lore counter da Urza.
    Alvo (politica): com o modelo de combate, mata a MAIOR criatura de
    oponente que o dano mata (defesa dos planeswalkers); senao vai no
    oponente (metrica proxy, sem vida de oponente rastreada)."""
    if n <= 0:
        return
    for _ in range(state.battlefield.count("All Will Be One")):
        state.all_will_be_one_triggers_total += 1
        _crime(state)  # alvo: oponente, criatura ou PW dele
        if attack_model_on(state):
            cands = [(i, c) for i, b in enumerate(state.opp_boards) for c in b if c["t"] <= n]
            if cands:
                i, c = max(cands, key=lambda ic: (ic[1]["p"], ic[1]["cmd"]))
                _opp_remove_creature(state, i, c, how="damage")
                state.all_will_be_one_kills_total += 1
                continue
        state.all_will_be_one_face_damage_total += n


def add_loyalty(state: GameState, pw: str, amount: int, log: List[Dict], reason: str = "",
                mult: Optional[int] = None):
    """Aplica uma mudanca de lealdade (positiva = ganha counters, negativa =
    remove) - so a parte POSITIVA e' dobrada por Doubling Season/Vorinclex
    (sao "puts counters", nao afetam remocao de lealdade pra pagar uma
    habilidade). Mata o planeswalker (remove de campo) se a lealdade
    chegar a 0 ou menos."""
    if pw not in state.loyalty:
        return
    if amount > 0:
        amount *= counter_doubler_multiplier(state) if mult is None else mult
    state.loyalty[pw] += amount
    if amount > 0:
        _counters_put(state, amount, log, source=reason)
    log.append({"trigger": "loyalty_change", "pw": pw, "amount": amount,
                "new_loyalty": state.loyalty[pw], "reason": reason, "turn": state.turn})
    if state.loyalty[pw] <= 0:
        _planeswalker_dies(state, pw, log)

def proliferate_loyalty(state: GameState, log: List[Dict], source: str = ""):
    # "Choose any number of permanents/players... give each another counter
    # of each kind already there." Modelado so pra lealdade de planeswalker
    # (unico sistema de counters rastreado por este simulador) - sempre
    # escolhe proliferar TODOS os planeswalkers que controla (nunca ha
    # razao real pra nao escolher os proprios).
    for pw in list(state.loyalty.keys()):
        add_loyalty(state, pw, 1, log, reason=f"proliferate_{source}")
    # Jogadores com marcador: oponente envenenado ganha +1 veneno (achado
    # 2026-09-24 -- so' existe depois do Vraska -9). Doubling Season nao
    # se aplica a jogador; Vorinclex/Innkeeper nivel 3 sim.
    for i in range(N_OPPONENTS):
        if state.opp_alive[i] and state.opp_poison[i] > 0:
            _give_poison(state, i, 1, log)
    # Proliferate tambem alcanca +1/+1 de criatura (1 gatilho de All Will Be
    # One por criatura) -- em todos os modos (achado 2026-09-24, Regra #3).
    _proliferate_creature_counters(state)
    # ... e o lore da Urza Assembles the Titans, se o capitulo vale agora
    # (achado 2026-09-25, ver `try_urza_extra_lore`).
    try_urza_extra_lore(state, counter_doubler_multiplier(state), log, source=f"proliferate_{source}")

ULT_COST = {  # custo real do "ultimate" de cada PW (usado so' pra escolher alvo de marcador extra)
    "Elspeth, Sun's Champion": 7, "Liliana, Dreadhorde General": 9, "Nicol Bolas, Dragon-God": 8,
    "Oko, the Ringleader": 5, "Tamiyo, Compleated Sage": 7, "Tamiyo, Field Researcher": 7,
    "Teferi, Hero of Dominaria": 8, "Teferi, Temporal Archmage": 10, "Teferi, Who Slows the Sunset": 7,
    "Ugin, the Spirit Dragon": 10, "Vraska, Betrayal's Sting": 9, "The Eternal Wanderer": 4,
    "Dihada, Binder of Wills": 11, "Vronos, Masked Inquisitor": 7,   # candidatas 2026-09-29
}


def _best_pw_for_extra_counter(state: GameState, exclude: Optional[str] = None) -> Optional[str]:
    """Alvo de "+1 marcador de lealdade num PW": o que fica mais perto de
    alcancar o ultimate; empate -> maior lealdade. `exclude`: "another target
    planeswalker" (Commodore Guff) nunca escolhe o proprio."""
    pool = [p for p in state.loyalty if p != exclude and p not in state.phased_out] if exclude else list(state.loyalty)
    if not pool:
        return None
    carth = state.battlefield.count("Carth the Lion")

    def gap(pw):
        g = ULT_COST.get(pw, 99) - (state.loyalty[pw] + carth)
        return g if g > 0 else 99
    return min(pool, key=lambda pw: (gap(pw), -state.loyalty[pw]))


def on_spell_cast(state: GameState, card: str, log: List[Dict]):
    """Ponto UNICO de "voce conjura uma magia" (achado 2026-09-24: os
    gatilhos abaixo so' existiam no loop generico do main phase -- a
    conjuracao da PROPRIA The Prismatic Bridge (normal ou flash), da
    Sterling Grove e das remocoes do modelo de combate nao disparavam
    nada). Cada copia em campo (ficha copia do Oko -5) dispara de novo.
    - Inexorable Tide: "Whenever you cast a spell, proliferate."
    - Flux Channeler: "Whenever you cast a noncreature spell, proliferate."
    - Ichormoon Gauntlet: "Whenever you cast a noncreature spell, choose a
      counter on target permanent. Put an additional counter of that kind
      on that permanent." (antes: zero codigo) -> +1 lealdade no PW mais
      perto do ultimate (e' efeito: Doubling Season dobra).
    - Interplanar Beacon: "Whenever you cast a planeswalker spell, you gain
      1 life." (antes: zero codigo)"""
    noncreature = C(card).type != "Creature"
    for _ in range(state.battlefield.count("Inexorable Tide")):
        proliferate_loyalty(state, log, source="inexorable_tide")
    if noncreature:
        for _ in range(state.battlefield.count("Flux Channeler")):
            proliferate_loyalty(state, log, source="flux_channeler")
        for _ in range(state.battlefield.count("Ichormoon Gauntlet")):
            target = _best_pw_for_extra_counter(state)
            if target is not None:
                add_loyalty(state, target, 1, log, reason="ichormoon_gauntlet_cast")
                state.ichormoon_counters_total += 1
    if C(card).type == "Planeswalker":
        n = state.battlefield.count("Interplanar Beacon")
        state.life += n
        state.beacon_life_total += n


def _legend_rule_extra(state: GameState, name: str):
    """Regra de lenda (CR 704.5j) pra permanente lendario nao-PW que ganhou
    um 2o exemplar em campo (ficha-copia): fica um so'."""
    while (name in LEGENDARY_CARD_NAMES or name == COMMANDER) and state.battlefield.count(name) > 1:
        state.battlefield.remove(name)
        _leave_to_graveyard(state, name)
        state.legend_rule_total += 1


def _give_poison(state: GameState, i: int, n: int, log: List[Dict]):
    """Poe N veneno no oponente i (x Vorinclex/Innkeeper nivel 3 -- "put
    counters on a ... player"), dispara All Will Be One (marcador em
    jogador) e elimina com 10+ (CR 122.1f / 704.5c)."""
    n *= cost_counter_multiplier(state)
    state.opp_poison[i] += n
    _counters_put(state, n, log, source="poison")
    if state.opp_poison[i] >= 10 and state.opp_alive[i]:
        state.opp_alive[i] = False
        state.opp_eliminated_total += 1
        if state.opp_boards:
            state.opp_boards[i] = []  # permanentes de quem sai do jogo saem junto
        log.append({"trigger": "opponent_eliminated_poison", "opp": i, "turn": state.turn})


def planeswalker_enters(state: GameState, name: str, log: List[Dict]):
    base = PLANESWALKER_STARTING_LOYALTY[name]
    mult = counter_doubler_multiplier(state)
    old = state.loyalty.get(name) if state.battlefield.count(name) > 1 else None
    state.loyalty[name] = base * mult
    state.pw_enter_turn[name] = state.turn  # doenca de invocacao do Oko quando vira copia de criatura
    if name in CANDIDATE_PWS:
        _cs(state, "entered_" + name)
        if state.cand_stats.get("first_turn_" + name) is None:
            state.cand_stats["first_turn_" + name] = state.turn
    _counters_put(state, base * mult, log, source=f"enters_{name}")
    if old is not None:
        # 2o exemplar do mesmo PW lendario em campo (ficha-copia da Tamiyo CS
        # de uma carta cuja ficha do Oko ficou em campo): regra de lenda --
        # fica o de maior lealdade.
        state.loyalty[name] = max(old, state.loyalty[name])
        state.battlefield.remove(name)
        _leave_to_graveyard(state, name)
        state.legend_rule_total += 1
    log.append({"trigger": "planeswalker_enters", "pw": name, "loyalty": state.loyalty[name], "turn": state.turn})
    # Deepglow Skate: "When this creature enters, double the number of each
    # kind of counter on any number of target permanents" - ETB de UMA VEZ
    # SO (nao e' estatico), so' relevante se ela mesma entrar DEPOIS de um
    # planeswalker ja estar em campo (ver dispatch no cast normal dela).

def bridge_upkeep_trigger(state: GameState, log: List[Dict]):
    state.bridge_triggers += 1
    revealed_nonhit = []
    hit = None
    while state.library:
        card = state.library.pop(0)
        if C(card).type in ("Creature", "Planeswalker"):
            hit = card
            break
        revealed_nonhit.append(card)
    state.rng.shuffle(revealed_nonhit)
    state.library.extend(revealed_nonhit)
    if hit:
        state.battlefield.append(hit)
        if C(hit).type == "Creature":
            state.bridge_hits_creature += 1
            creature_enters(state, hit, log)
        else:
            state.bridge_hits_planeswalker += 1
            if state.first_pw_hit_turn is None:
                state.first_pw_hit_turn = state.turn
            planeswalker_enters(state, hit, log)
        log.append({"trigger": "bridge_hit", "card": hit, "type": C(hit).type, "turn": state.turn})
    else:
        state.bridge_no_hit_empty_library += 1
        log.append({"trigger": "bridge_no_hit", "reason": "biblioteca vazia", "turn": state.turn})

# Custo pra ativar cada habilitador de flash (generico, simplificacao - o
# Alchemist's Refuge exige G+U especificamente, tratado aqui so como 2
# generico ja que color_sources ja garante que essas cores existem no
# manabase). Emergence Zone se sacrifica ao ser usado (perde a fonte de
# mana permanentemente, nao so tapa).
FLASH_ENABLER_COST = {"Alchemist's Refuge": 2, "Emergence Zone": 1}

def choose_flash_enabler(state: GameState) -> Optional[str]:
    candidates = [c for c in state.battlefield if has_tag(c, "flash_enabler")]
    if not candidates:
        return None
    # prioriza o mais barato
    candidates.sort(key=lambda c: FLASH_ENABLER_COST.get(c, 0))
    return candidates[0]

def can_flash_bridge(state: GameState) -> bool:
    # A Bridge vem da zona de comando, nao precisa estar na mao (mesma
    # convencao do simulador do Thranduil: comandante sempre "disponivel").
    # IMPORTANTE: untap so acontece no MEU untap step (CR 500.1 - untap,
    # upkeep, draw). Terrenos ficam tapados do jeito que ficaram no meu
    # ultimo turno durante os turnos dos oponentes - entao a mana
    # disponivel pra flashar no end step alheio e o que sobrou NAO GASTO
    # do meu ultimo turno (state.mana_held_back), nao o total_mana atual.
    if state.bridge_in_play:
        return False
    enabler = choose_flash_enabler(state)
    if enabler is None:
        return False
    needed = FLASH_ENABLER_COST[enabler] + spell_cost(state, COMMANDER)
    if state.mana_held_back < needed:
        return False
    for color in C(COMMANDER).colors:
        if color_sources(state, color, legendary_spell=True) < 1:  # a Bridge e' Legendary Enchantment
            return False
    return True

def cast_bridge(state: GameState, log: List[Dict], via_flash: bool):
    # Contraataque (`try_smart_opponent_counter`, 7a categoria do modo de
    # resiliencia -- so' faz sentido no exato momento do cast, mesmo
    # padrao dos outros 6 decks): mana/enabler e taxa contam ANTES do
    # counter (CR 903.10a conta "cast", nao "resolved"), entrada em
    # campo so' DEPOIS de passar.
    if COMMANDER in state.hand:
        state.hand.remove(COMMANDER)
    mv = spell_cost(state, COMMANDER)
    if via_flash:
        enabler = choose_flash_enabler(state)
        cost = FLASH_ENABLER_COST[enabler] + mv
        state.mana_held_back -= cost
        if enabler == "Emergence Zone":
            state.battlefield.remove(enabler)  # se sacrifica ao ativar
        log.append({"action": "flash_enabler_used", "card": enabler, "turn": state.turn})
    else:
        state.mana_spent_this_turn += mv
    state.bridge_cast_count += 1
    # Gatilhos de conjuracao resolvem antes da magia (e mesmo se ela for
    # contramagicada -- ruling da Interplanar Beacon).
    on_spell_cast(state, COMMANDER, log)
    if state.interaction_rng is not None and not state.has("Teferi, Time Raveler"):
        if any(c == "Delighted Halfling" and _dork_ready(state, c) for c in state.battlefield):
            # Delighted Halfling: mana "spend only to cast a legendary spell,
            # and that spell can't be countered" -- a Bridge e' lendaria.
            state.bridge_uncounterable = True
        elif "Veil of Summer" in state.hand and color_sources(state, "G") >= 1 and \
                _response_mana(state, not via_flash) >= _adjust_cost(state, "Veil of Summer", 1, {"G": 1}):
            # Veil of Summer antes: "Spells you control can't be countered this turn."
            _cast_response(state, "Veil of Summer", _adjust_cost(state, "Veil of Summer", 1, {"G": 1}),
                           not via_flash, log)
            state.bridge_uncounterable = True
    if try_smart_opponent_counter(state, log, our_turn=not via_flash):
        log.append({"action": "cast_bridge_countered", "via_flash": via_flash, "turn": state.turn})
        return
    state.battlefield.append(COMMANDER)
    state.bridge_in_play = True
    state.bridge_cast_turn = state.turn
    if state.bridge_first_cast_turn is None:
        state.bridge_first_cast_turn = state.turn
    state.bridge_flash_cast = via_flash
    log.append({"action": "cast_bridge", "via_flash": via_flash, "turn": state.turn, "effective_mv": mv})

# =========================================================
# REMOCAO DO OPONENTE (premissa assumida - ver docstring)
# =========================================================

def protectors_in_play(state: GameState) -> List[str]:
    prot = ["Sterling Grove"]
    if state.with_greater_auramancy:
        prot.append("Greater Auramancy")
    return [p for p in prot if state.has(p)]

def resolve_removal_round(state: GameState, log: List[Dict]):
    if not state.bridge_in_play and not protectors_in_play(state):
        return
    for _ in range(N_OPPONENTS):
        if state.rng.random() >= REMOVAL_CHANCE_PER_OPPONENT:
            continue
        state.removal_attempts_total += 1
        prot = protectors_in_play(state)
        if prot:
            target = state.rng.choice(prot)
            state.battlefield.remove(target)
            state.graveyard.append(target)  # simplificacao: remocao = destroy (maioria dos casos reais)
            state.protectors_removed_count += 1
            log.append({"trigger": "removal", "target": target, "turn": state.turn})
        elif state.bridge_in_play:
            state.battlefield.remove(COMMANDER)
            # CORRIGIDO 2026-09-21 (achado real do usuario, CR 903.9a -- ver
            # `rules-cache/comprehensive-rules.txt` linhas 6888-6896, Regra
            # 18 de `references/user-standing-rules.md`): comandante indo
            # pro cemiterio/exilio NAO e' substituicao, e' ACAO BASEADA EM
            # ESTADO (CR 704) -- ela vai pro cemiterio DE VERDADE primeiro
            # (CR 700.4, "dies"), so' DEPOIS o dono PODE escolher move-la
            # pra zona de comando. Sem efeito NUMERICO aqui (0 cartas
            # "creature/planeswalker dies" neste deck reagem a um
            # ENCANTAMENTO morrendo -- Carth the Lion so' reage a criatura/
            # planeswalker, The Prismatic Bridge nunca e' nenhum dos 2),
            # mas corrigido por consistencia estrutural.
            state.graveyard.append(COMMANDER)
            if COMMANDER in state.graveyard:
                state.graveyard.remove(COMMANDER)
            state.bridge_in_play = False
            state.bridge_removed_count += 1
            log.append({"trigger": "removal", "target": COMMANDER, "turn": state.turn})
        else:
            state.removal_attempts_wasted += 1

def remove_permanent(state: GameState, name: str, log: List[Dict], source: str = "opponent"):
    """Ponto central de remocao de permanente do CAMPO pelo modo de
    resiliencia (7 categorias padronizadas, 2026-09-20 -- porte do
    Megatron/Ur-Dragon/Hei Bai/Markov/Ulalek/Toph). Diferente de
    `resolve_removal_round` (sistema ANTIGO, especifico deste deck, so'
    mira Bridge/protetores, sempre ativo desde o turno 1) -- por decisao
    do usuario, o modo de resiliencia NAO empilha os 2 sistemas: dentro
    dele, `resolve_removal_round` fica desligado (ver `play_turn(...,
    skip_legacy_removal=True)`) e SO' este chokepoint novo, com os
    mesmos gates/calibracao ja validados nos outros 6 decks, roda.

    Comandante: CORRIGIDO 2026-09-21 (achado real do usuario, CR
    903.9a -- ver `rules-cache/comprehensive-rules.txt` linhas
    6888-6896, Regra 18 de `references/user-standing-rules.md`, mesma
    correcao aplicada em `resolve_removal_round` acima). Ela vai pro
    cemiterio DE VERDADE primeiro (CR 700.4, "dies"), so' DEPOIS o dono
    PODE escolher move-la pra zona de comando (`bridge_in_play=False`).
    Sem efeito numerico aqui (0 cartas "creature/planeswalker dies"
    neste deck reagem a um ENCANTAMENTO morrendo).

    Planeswalker: delega pra `_planeswalker_dies` (mesma cascata real de
    "um planeswalker seu morre" que a lealdade chegando a 0 usa --
    remove de `state.battlefield` E `state.loyalty`, dispara Carth the
    Lion se em campo).

    Token: deixa de existir sem ir pro cemiterio (mesma convencao dos
    outros decks -- nomes com "Token" no final, ver `make_pw_token`).
    Carta nomeada: vai pro cemiterio de verdade."""
    if name not in state.battlefield:
        return
    if name == COMMANDER:
        state.battlefield.remove(name)
        state.graveyard.append(name)
        if name in state.graveyard:
            state.graveyard.remove(name)
        state.bridge_in_play = False
        return
    if name in state.loyalty:
        _planeswalker_dies(state, name, log)
        return
    if C(name).type == "Creature":
        # Achado real 2026-09-24 (Regra #3, gatilho compartilhado): criatura
        # nossa morrendo por remocao/wipe de oponente precisa disparar
        # Liliana, Dreadhorde General ("Whenever a creature you control
        # dies, draw a card") e o gatilho de morte da Arena Rector -- os 2
        # passam pela mesma cascata que combate e nossos proprios wipes usam.
        _our_creature_leaves(state, name, log, exiled=False, source=source)
        return
    state.battlefield.remove(name)
    _leave_to_graveyard(state, name)

# =========================================================
# ATIVACAO DE PLANESWALKER (regra nova - ver goldfish-sim-card-rules.md #12)
# =========================================================
# Cada planeswalker so ativa UMA habilidade por turno (velocidade de
# feitico, CR 606.3) - garantido aqui por so' chamar o resolver 1x por PW
# por turno (activate_planeswalkers, chamada 1x no main_phase). Heuristica
# geral: prioriza a habilidade de maior valor real e sem downside
# simetrico (nunca usa uma habilidade que prejudica nosso proprio board
# sem necessidade); usa o ultimate assim que alcancavel se ele for
# claramente bom (nao simetrico); helper make_pw_token() reusa o padrao
# de criacao de token ja usado no resto do arquivo.

BOARD_CAP = 400
# Teto do SIMULADOR (nao regra do jogo): Oko -5 com Doubling Season copia a
# propria Doubling Season, entao cada ficha seguinte sai x4, x8... (real,
# explosivo). Acima de 400 permanentes a partida ja' esta' decidida; o motor
# para de criar fichas pra nao travar e conta quantas vezes bateu no teto.


def _board_cap(state: GameState, n: int) -> int:
    room = max(0, BOARD_CAP - len(state.battlefield))
    if n > room:
        state.board_cap_hits_total += 1
        return room
    return n


def make_pw_token(state: GameState, token_name: str, n: int, log: List[Dict]):
    # Doubling Season: "If an effect would create one or more tokens under
    # your control, it creates twice that many of those tokens instead."
    # Achado real 2026-09-24: so' a metade de CONTADOR da carta estava
    # implementada (counter_doubler_multiplier); a de FICHA nunca. Cada
    # copia dobra de novo. (Vorinclex e Innkeeper's Talent so' dobram
    # contador, nao ficha.)
    n *= 2 ** min(state.battlefield.count("Doubling Season"), 9)
    n = _board_cap(state, n)
    for _ in range(n):
        state.battlefield.append(token_name)
    if attack_model_on(state):
        # Doenca de invocacao (fichas criadas neste turno nao atacam) e
        # marcadores +1/+1 por instancia -- so' o modelo de combate le.
        state.new_tokens_this_turn[token_name] = state.new_tokens_this_turn.get(token_name, 0) + n
        state.token_counters.setdefault(token_name, []).extend([0] * n)
    state.pw_tokens_created_total += n
    log.append({"trigger": "pw_token", "token": token_name, "count": n, "turn": state.turn})

# ---------------------------------------------------------------------------
# Habilidades de lealdade como DADOS (rodada de gaps, 2026-09-24). Antes era
# um if/elif gigante por planeswalker com custo e efeito misturados -- nao
# dava pra modelar Nicol Bolas ("has all loyalty abilities of all other
# planeswalkers"), Ichormoon Gauntlet (concede [0] e [-12] a todos), The
# Peregrine Dynamo (copia uma habilidade ativada sem pagar o custo de novo)
# nem o custo extra [+1] do Carth. Agora: custo real (oraculo Scryfall) numa
# tabela, efeito numa funcao por habilidade, e a ESCOLHA (politica) separada.
# ---------------------------------------------------------------------------
PW_ABILITIES: Dict[str, Dict[str, object]] = {
    "Aminatou, the Fateshifter": {"+1": 1, "-1": -1, "-6": -6},
    "Ashiok, Dream Render": {"-1": -1},
    "Elspeth, Sun's Champion": {"+1": 1, "-3": -3, "-7": -7},
    "Kaya, Intangible Slayer": {"+2": 2, "0": 0, "-3": -3},
    "Liliana, Dreadhorde General": {"+1": 1, "-4": -4, "-9": -9},
    "Narset, Parter of Veils": {"-2": -2},
    "Nicol Bolas, Dragon-God": {"+1": 1, "-3": -3, "-8": -8},
    "Oko, the Ringleader": {"+1": 1, "-1": -1, "-5": -5},
    "Tamiyo, Compleated Sage": {"+1": 1, "-X": "X", "-7": -7},
    "Tamiyo, Field Researcher": {"+1": 1, "-2": -2, "-7": -7},
    "Teferi, Hero of Dominaria": {"+1": 1, "-3": -3, "-8": -8},
    "Teferi, Temporal Archmage": {"+1": 1, "-1": -1, "-10": -10},
    "Teferi, Time Raveler": {"+1": 1, "-3": -3},
    "Teferi, Who Slows the Sunset": {"+1": 1, "-2": -2, "-7": -7},
    "The Eternal Wanderer": {"+1": 1, "0": 0, "-4": -4},
    "Ugin, the Spirit Dragon": {"+2": 2, "-X": "X", "-10": -10},
    "Vraska, Betrayal's Sting": {"0": 0, "-2": -2, "-9": -9},
}
PW_ABILITIES["Ichormoon Gauntlet"] = {"0": 0, "-12": -12}  # concedidas a TODO PW nosso
# Candidatas do usuario (2026-09-29): custos reais do oraculo (Scryfall).
PW_ABILITIES[DIHADA] = {"+2": 2, "-3": -3, "-11": -11}
PW_ABILITIES[GUFF] = {"+1": 1, "-3": -3}
PW_ABILITIES[VRONOS] = {"+1": 1, "-2": -2, "-7": -7}
PW_ABILITIES[SARKHAN] = {"+1": 1, "-3": -3}
PW_EFFECTS: Dict[tuple, object] = {}


def _pw_effect(src: str, key: str):
    def deco(fn):
        PW_EFFECTS[(src, key)] = fn
        return fn
    return deco


def _carth_count(state: GameState) -> int:
    return state.battlefield.count("Carth the Lion")


def _pay_loyalty_cost(state: GameState, pw: str, cost: int, log: List[Dict], reason: str):
    # Carth the Lion: "Planeswalkers' loyalty abilities you activate cost an
    # additional [+1] to activate." CORRIGIDO 2026-09-24: e' +1 de LEALDADE
    # (simbolo [+1]), nao {1} de mana -- o codigo antigo cobrava mana e
    # pulava a ativacao sem mana. Rulings oficiais: "[+1] vira [+2], [0] vira
    # [+1], [-6] vira [-5]"; 2 Carths = [+2] a mais; custo total calculado
    # antes de pagar; Vorinclex dobra uma vez so', no pagamento.
    # Marcador posto como custo: Doubling Season NAO dobra (ver
    # cost_counter_multiplier); custo negativo nunca e' dobrado.
    total = cost + _carth_count(state)
    add_loyalty(state, pw, total, log, reason=reason, mult=cost_counter_multiplier(state))


def activate_ability(state: GameState, pw: str, src: str, key: str, x: Optional[int], log: List[Dict],
                     defensive: bool = False):
    """Ativa a habilidade `key` impressa em `src` usando o planeswalker `pw`
    (src == pw, exceto Nicol Bolas usando a habilidade de outro PW): paga o
    custo de lealdade de `pw`, depois resolve o efeito."""
    cost = PW_ABILITIES[src][key]
    if cost == "X":
        cost = -x
    if src != pw:
        state.bolas_borrowed_total += 1
    _pay_loyalty_cost(state, pw, cost, log, reason=f"{src}:{key}")
    state.activations_this_turn.append((pw, src, key, x))
    PW_EFFECTS[(src, key)](state, pw, log, x)
    if defensive:
        state.pw_defensive_uses_total += 1


def _tamiyo_sage_gy_target(state: GameState, x: int) -> Optional[str]:
    for c in state.graveyard:
        if C(c).type in ("Creature", "Artifact", "Enchantment", "Planeswalker") and C(c).mv == x:
            return c
    return None


def _choose_base(state: GameState, pw: str, loy: int):
    """Politica: qual habilidade ativar. Retorna (src, key, x, defensivo) ou
    None (nao ativa nada). `loy` ja' vem somado ao desconto do Carth ([-N]
    custa [-N+1] por Carth), entao todo limiar "loy >= N" abaixo compara com
    o custo real pagavel (CR 606.6: nao da' pra pagar mais lealdade do que
    tem)."""
    loy = loy + _carth_count(state)
    if attack_model_on(state):
        d = _defensive_choice(state, pw, loy)
        if d is not None:
            return d + (True,)
    if pw == "Aminatou, the Fateshifter":
        # -6 (troca TODOS os permanentes nao-terreno com o proximo jogador):
        # 📊 -- os permanentes nao-criatura do oponente nao sao modelados, e
        # entregaria todos os nossos PWs; nunca escolhido.
        tgt = _blink_target(state, exclude=pw) if loy >= 2 else None
        if tgt is not None:
            return (pw, "-1", tgt, False)
        return (pw, "+1", None, False)
    if pw == "Ashiok, Dream Render":
        return (pw, "-1", None, False) if loy >= 1 else None
    if pw == "Elspeth, Sun's Champion":
        return (pw, "-7" if loy >= 7 else "+1", None, False)
    if pw == "Kaya, Intangible Slayer":
        # 0 (compra 2) quando ela ja' esta' segura e a mao esta' curta; senao
        # +2 (cresce + ganha 3 de vida). Antes: sempre +2 (o 0 nunca existia).
        if loy >= 6 and len(state.hand) <= 4:
            return (pw, "0", None, False)
        return (pw, "+2", None, False)
    if pw == "Liliana, Dreadhorde General":
        return (pw, "-9" if loy >= 9 else "+1", None, False)
    if pw == "Narset, Parter of Veils":
        return (pw, "-2", None, False) if loy >= 2 else None
    if pw == "Nicol Bolas, Dragon-God":
        # -8 uma vez so': quem perdeu ja' perdeu (e quem controla lendaria
        # nao e' afetado de novo) -- repetir nao acrescenta nada rastreavel.
        if loy >= 8 and not state.bolas_ult_used:
            return (pw, "-8", None, False)
        return _bolas_borrowed_choice(state, pw, loy)
    if pw == "Oko, the Ringleader":
        v = _oko_copy_value(state, pw)
        if loy >= 5 and v >= 4:
            return (pw, "-5", None, False)
        if v >= 4:
            return (pw, "+1", None, False)  # cresce rumo ao -5 com mesa boa
        return (pw, "-1" if loy >= 2 else "+1", None, False)
    if pw == "Tamiyo, Compleated Sage":
        # -X: maior X pagavel com alvo real no cemiterio (recursao).
        mvs = sorted({C(c).mv for c in state.graveyard
                      if C(c).type in ("Creature", "Artifact", "Enchantment", "Planeswalker") and C(c).mv <= loy})
        if mvs:
            return (pw, "-X", mvs[-1], False)
        if loy >= 7 and "Tamiyo's Notebook" not in state.battlefield:  # 2o Notebook morre na regra de lenda
            return (pw, "-7", None, False)
        return (pw, "+1", None, False)
    if pw == "Tamiyo, Field Researcher":
        return (pw, "-7" if loy >= 7 else "+1", None, False)
    if pw == "Teferi, Hero of Dominaria":
        return (pw, "-8" if loy >= 8 else "+1", None, False)
    if pw == "Teferi, Temporal Archmage":
        if loy >= 10 and not state.teferi_ta_emblem:  # a permissao do emblema nao acumula
            return (pw, "-10", None, False)
        if loy >= 2 and _extra_mana_unlocks_cast(state, min(4, len(_mana_permanents(state)))):
            return (pw, "-1", None, False)
        return (pw, "+1", None, False)
    if pw == "Teferi, Time Raveler":
        return (pw, "-3" if loy >= 3 else "+1", None, False)
    if pw == "Teferi, Who Slows the Sunset":
        return (pw, "-7" if loy >= 7 else ("-2" if loy >= 2 else "+1"), None, False)
    if pw == "The Eternal Wanderer":
        return (pw, "0", None, False)
    if pw == "Ugin, the Spirit Dragon":
        return (pw, "-10" if loy >= 10 else "+2", None, False)
    if pw == "Vraska, Betrayal's Sting":
        if loy >= 9 and any(state.opp_alive[i] and state.opp_poison[i] < 9 for i in range(N_OPPONENTS)):
            return (pw, "-9", None, False)
        return (pw, "0", None, False)
    if pw in CANDIDATE_PWS:
        return _candidate_choice(state, pw, loy)
    return None


# Ultimates "emprestaveis" pelo Nicol Bolas, em ordem de preferencia (so'
# os que ainda acrescentam algo -- emblema que nao acumula fica de fora).
BOLAS_ULT_PREFERENCE = [
    ("Ugin, the Spirit Dragon", "-10"), ("Tamiyo, Field Researcher", "-7"),
    ("Teferi, Hero of Dominaria", "-8"), ("Elspeth, Sun's Champion", "-7"),
    ("Teferi, Who Slows the Sunset", "-7"), ("Liliana, Dreadhorde General", "-9"),
    ("Teferi, Temporal Archmage", "-10"), ("Tamiyo, Compleated Sage", "-7"),
]


def _bolas_borrowed_choice(state: GameState, pw: str, loy: int):
    """Nicol Bolas, Dragon-God: "Nicol Bolas has all loyalty abilities of all
    other planeswalkers on the battlefield." (achado 2026-09-24: antes so'
    usava as proprias). Rulings: continua 1 ativacao por turno; o custo sai
    da lealdade DELE; habilidade que cita o nome do PW passa a citar o
    Bolas. Politica: um ultimate emprestado que ainda acrescenta algo (sem
    matar o Bolas); senao o melhor "+" emprestado; senao o +1 dele."""
    others = [p for p in state.loyalty if p != pw]
    for src, key in BOLAS_ULT_PREFERENCE:
        if src not in others or loy <= -PW_ABILITIES[src][key]:
            continue
        if src == "Teferi, Temporal Archmage" and state.teferi_ta_emblem:
            continue
        if src == "Tamiyo, Field Researcher" and state.tamiyo_free_cast:
            continue
        if src == "Tamiyo, Compleated Sage" and "Tamiyo's Notebook" in state.battlefield:
            continue
        return (src, key, None, False)
    if "Oko, the Ringleader" in others and loy > 5 and _oko_copy_value(state, pw) >= 4:
        return ("Oko, the Ringleader", "-5", None, False)
    if "Elspeth, Sun's Champion" in others:
        return ("Elspeth, Sun's Champion", "+1", None, False)
    if "Kaya, Intangible Slayer" in others and loy >= 6 and len(state.hand) <= 4:
        return ("Kaya, Intangible Slayer", "0", None, False)
    # Candidatas 2026-09-29 (Rule #1: Bolas tem TODAS as habilidades dos outros PWs): os dois -3 de compra.
    if CAND_POLICY["guff_minus3"] and GUFF in others and loy >= 4 and len(state.loyalty) >= 4 and len(state.hand) <= 5:
        return (GUFF, "-3", None, False)
    if CAND_POLICY["dihada_minus3"] and DIHADA in others and loy >= 4 and len(state.library) >= 4:
        return (DIHADA, "-3", None, False)
    return (pw, "+1", None, False)


GAUNTLET_LOW_VALUE = {("Aminatou, the Fateshifter", "+1"), ("Ashiok, Dream Render", "-1"),
                      ("Teferi, Time Raveler", "+1"), ("The Eternal Wanderer", "0"), ("Oko, the Ringleader", "-1")}


def _is_ult(src: str, key: str) -> bool:
    c = PW_ABILITIES[src][key]
    return isinstance(c, int) and c <= -5


def choose_pw_ability(state: GameState, pw: str, loy: int):
    """Camada da Ichormoon Gauntlet por cima da politica de cada PW:
    "Planeswalkers you control have '[0]: Proliferate' and '[-12]: Take an
    extra turn after this one.'" (achado 2026-09-24: zero codigo). Ruling:
    continua 1 ativacao por PW por turno. Politica: ultimate proprio
    primeiro; senao [-12] (1 turno extra por turno); senao [0] no lugar de
    uma habilidade fraca quando ha' 3+ PWs, ou sempre que um oponente
    envenenado pode receber +1 veneno."""
    c = _choose_base(state, pw, loy)
    if "Ichormoon Gauntlet" not in state.battlefield or (c is not None and c[3]) or pw in state.sarkhan_animated:
        # PW animado pela Sarkhan deixou de ser planeswalker: "Planeswalkers you
        # control have '[0]: Proliferate...'" nao o alcanca (mas as habilidades
        # PROPRIAS dele continuam -- ruling 2019-05-03).
        return c
    eff = loy + _carth_count(state)
    if c is not None and _is_ult(c[0], c[1]):
        return c
    if eff >= 12 and not state.gauntlet_turn_this_turn:
        return ("Ichormoon Gauntlet", "-12", None, False)
    poisoned = any(state.opp_alive[i] and state.opp_poison[i] > 0 for i in range(N_OPPONENTS))
    if poisoned or (c is not None and (c[0], c[1]) in GAUNTLET_LOW_VALUE and len(state.loyalty) >= 3):
        return ("Ichormoon Gauntlet", "0", None, False)
    return c


@_pw_effect("Ichormoon Gauntlet", "0")
def _eff_gauntlet_zero(state, pw, log, x):
    proliferate_loyalty(state, log, source="ichormoon_gauntlet_0")


@_pw_effect("Ichormoon Gauntlet", "-12")
def _eff_gauntlet_extra_turn(state, pw, log, x):
    state.extra_turns_pending += 1
    state.gauntlet_turn_this_turn = True
    state.gauntlet_extra_turns_total += 1


def resolve_planeswalker(state: GameState, pw: str, log: List[Dict]):
    loy = state.loyalty[pw]
    state.pw_activations_total += 1
    state.loyalty_activated_this_turn = True  # lido pelo gatilho de end step da The Chain Veil
    state.pw_activated_this_turn.add(pw)
    choice = choose_pw_ability(state, pw, loy)
    if choice is None:
        return
    src, key, x, defensive = choice
    activate_ability(state, pw, src, key, x, log, defensive=defensive)


# ---------------- utilitarios de selecao de carta ----------------

KEY_ENGINE_CARDS = {"Doubling Season", "Paradox Haze", "Oath of Teferi", "All Will Be One", "Inexorable Tide",
                    "Urza Assembles the Titans", "The Chain Veil", "Ichormoon Gauntlet", "Innkeeper's Talent"}


def _want(state: GameState, c: str) -> int:
    """Quanto a politica QUER uma carta na mao agora (maior = melhor).
    Usado por toda escolha de "olhe N, pegue 1" e por descarte."""
    lands_total = sum(1 for x in state.battlefield if is_land(x)) + sum(1 for x in state.hand if is_land(x))
    t = C(c).type
    if is_land(c):
        return 6 if lands_total < 5 else (3 if lands_total < 7 else 1)
    if t == "Planeswalker":
        return 8
    if c in KEY_ENGINE_CARDS:
        return 7
    if has_tag(c, "ramp"):
        return 6 if state.turn <= 4 else 2
    if t == "Creature":
        return 5
    return 4


def _look_take_one(state: GameState, n: int, pred=None) -> Optional[str]:
    """Olha as N do topo, poe na mao a melhor que satisfaz `pred` (se
    houver), o resto vai pro fundo. Retorna a carta pega."""
    top = state.library[:n]
    state.library = state.library[n:]
    cands = [c for c in top if pred is None or pred(c)]
    pick = max(cands, key=lambda c: _want(state, c)) if cands else None
    if pick is not None:
        top.remove(pick)
        state.hand.append(pick)  # "put into your hand" nao e' comprar (emblema do Teferi Hero nao dispara)
    state.library.extend(top)
    return pick


# ---------------- efeitos (texto do oraculo em cada um) ----------------

@_pw_effect("Aminatou, the Fateshifter", "+1")
def _eff_aminatou_plus1(state, pw, log, x):
    # "Draw a card, then put a card from your hand on top of your library."
    # (antes: nada). Sinergia real com a Bridge (Regra #4): com a Bridge em
    # campo, o PW/criatura caro da mao vai pro TOPO e a Bridge o poe em
    # campo de graca no proximo upkeep.
    state.draw(1)
    if not state.hand:
        return
    pick = None
    if state.bridge_in_play:
        cands = [c for c in state.hand if C(c).type in ("Planeswalker", "Creature") and C(c).mv > remaining_mana(state)]
        if cands:
            pick = max(cands, key=lambda c: (C(c).type == "Planeswalker", C(c).mv))
            state.aminatou_bridge_setups_total += 1
    if pick is None:
        lands = [c for c in state.hand if is_land(c)]
        if state.land_played and len(lands) >= 2:
            pick = lands[0]
        else:
            pick = min(state.hand, key=lambda c: _want(state, c))
    state.hand.remove(pick)
    state.library.insert(0, pick)


@_pw_effect("Aminatou, the Fateshifter", "-1")
def _eff_aminatou_minus1(state, pw, log, x):
    # "Exile another target permanent you own, then return it to the
    # battlefield under your control." Objeto novo: um PW que ja' ativou
    # neste turno pode ativar de novo.
    if x not in state.battlefield:
        return
    was_active = x in state.pw_activated_this_turn
    _blink(state, x, log, delayed=False)
    if was_active and x in state.loyalty:
        resolve_planeswalker(state, x, log)


@_pw_effect("Ashiok, Dream Render", "-1")
def _eff_ashiok_minus1(state, pw, log, x):
    # "Target player mills four cards. Then exile each opponent's graveyard."
    # Sem cemiterio de oponente rastreado -- denial real, conta como interacao.
    state.pw_removal_proxy_total += 1
    _crime(state)  # "Target player" = um oponente


@_pw_effect("Elspeth, Sun's Champion", "+1")
def _eff_elspeth_plus1(state, pw, log, x):
    make_pw_token(state, "Soldier Token", 3, log)  # "Create three 1/1 white Soldier creature tokens."


@_pw_effect("Elspeth, Sun's Champion", "-3")
def _eff_elspeth_minus3(state, pw, log, x):
    _mass_creature_removal(state, "destroy", log, min_power=4, source="elspeth_minus3")  # "Destroy all creatures with power 4 or greater."


@_pw_effect("Elspeth, Sun's Champion", "-7")
def _eff_elspeth_ult(state, pw, log, x):
    state.pw_ultimates_used_total += 1
    state.elspeth_emblem += 1  # "Creatures you control get +2/+2 and have flying." (2 emblemas = +4/+4)


@_pw_effect("Kaya, Intangible Slayer", "+2")
def _eff_kaya_plus2(state, pw, log, x):
    # "Each opponent loses 3 life and you gain 3 life."
    state.pw_life_lost_opponent_total += 3
    state.pw_life_gained_total += 3
    state.life += 3


@_pw_effect("Kaya, Intangible Slayer", "0")
def _eff_kaya_zero(state, pw, log, x):
    state.draw(2)  # "You draw two cards. Then each opponent may scry 1."
    state.pw_draws_total += 2


@_pw_effect("Kaya, Intangible Slayer", "-3")
def _eff_kaya_minus3(state, pw, log, x):
    # "Exile target creature or enchantment. If it wasn't an Aura, create a
    # token that's a copy of it, except it's a 1/1 white Spirit creature
    # with flying in addition to its other types."
    i, big = _biggest_threat(state)
    if big is not None:
        _crime(state)
        _opp_remove_creature(state, i, big, how="exile")
        make_pw_token(state, "Spirit Token", 1, log)


@_pw_effect("Liliana, Dreadhorde General", "+1")
def _eff_liliana_plus1(state, pw, log, x):
    make_pw_token(state, "Zombie Token", 1, log)  # "Create a 2/2 black Zombie creature token."


@_pw_effect("Liliana, Dreadhorde General", "-4")
def _eff_liliana_minus4(state, pw, log, x):
    # "Each player sacrifices two creatures of their choice." -- cada um
    # escolhe as 2 mais fracas.
    for j, b in enumerate(state.opp_boards):
        for c in sorted(b, key=lambda c: (c["cmd"], c["p"]))[:2]:
            _opp_remove_creature(state, j, c, how="sacrifice")
    spare = CAND_POLICY["liliana_spares_sisay"]
    ours = sorted(_our_creature_instances(state), key=lambda v: (spare and v[0] == SISAY, _blocker_value(state, v)))[:2]
    for v in sorted(ours, key=lambda v: (v[0], -(v[1] if v[1] is not None else -1))):
        _our_creature_leaves(state, v[0], log, exiled=False, source="liliana_minus4", inst=v)


@_pw_effect("Liliana, Dreadhorde General", "-9")
def _eff_liliana_ult(state, pw, log, x):
    state.pw_ultimates_used_total += 1
    state.pw_wipe_proxy_total += 1  # oponente sacrifica quase tudo
    if attack_model_on(state):
        # "Each opponent chooses a permanent they control of each permanent
        # type and sacrifices the rest." -- cada oponente fica com a MELHOR
        # criatura dele (escolha dele).
        for j, b in enumerate(state.opp_boards):
            if b:
                keep = max(b, key=lambda c: (c["p"], c["cmd"]))
                for c in list(b):
                    if c is not keep:
                        _opp_remove_creature(state, j, c, how="sacrifice")


@_pw_effect("Narset, Parter of Veils", "-2")
def _eff_narset_minus2(state, pw, log, x):
    # "Look at the top four cards of your library. You may reveal a
    # noncreature, nonland card from among them and put it into your hand.
    # Put the rest on the bottom of your library in a random order."
    # CORRIGIDO 2026-09-24: antes comprava a carta do topo, qualquer que fosse.
    top = state.library[:4]
    state.library = state.library[4:]
    cands = [c for c in top if C(c).type != "Creature" and not is_land(c)]
    if cands:
        pick = max(cands, key=lambda c: _want(state, c))
        top.remove(pick)
        state.hand.append(pick)
        state.pw_draws_total += 1
    state.rng.shuffle(top)
    state.library.extend(top)


@_pw_effect("Nicol Bolas, Dragon-God", "+1")
def _eff_bolas_plus1(state, pw, log, x):
    state.draw(1)
    state.pw_draws_total += 1


@_pw_effect("Nicol Bolas, Dragon-God", "-3")
def _eff_bolas_minus3(state, pw, log, x):
    i, big = _biggest_threat(state)  # "Destroy target creature or planeswalker."
    if big is not None:
        _crime(state)
        _opp_remove_creature(state, i, big, how="destroy")


@_pw_effect("Nicol Bolas, Dragon-God", "-8")
def _eff_bolas_ult(state, pw, log, x):
    state.bolas_ult_used = True
    state.pw_ultimates_used_total += 1  # oponente sem lendaria perde o jogo - sinal de finisher


def _discard(state: GameState, n: int):
    for _ in range(min(n, len(state.hand))):
        c = min(state.hand, key=lambda c: _want(state, c))
        state.hand.remove(c)
        state.graveyard.append(c)
        state.discards_total += 1


@_pw_effect("Oko, the Ringleader", "+1")
def _eff_oko_plus1(state, pw, log, x):
    # "Draw two cards. If you've committed a crime this turn, discard a card.
    # Otherwise, discard two cards." (antes: nada)
    state.draw(2)
    state.pw_draws_total += 2
    _discard(state, 1 if state.crime_this_turn else 2)


def _create_token_copy(state: GameState, name: str, log: List[Dict]):
    """Uma ficha que e' copia de `name` (Oko -5). Rulings do Oko: copia so'
    o impresso (sem marcadores); ETBs e "enters with" funcionam. Lendaria ->
    regra de lenda (CR 704.5j): o ETB ja' disparou, depois fica UMA; PW
    fica com a maior lealdade (a ficha entra com a inicial x dobradores)."""
    t = C(name).type
    if _board_cap(state, 1) == 0:
        return
    state.token_copies_created_total += 1
    if name in LEGENDARY_CARD_NAMES or name == COMMANDER:
        state.legend_rule_total += 1
        if t == "Planeswalker":
            old = state.loyalty.get(name)
            planeswalker_enters(state, name, log)  # ficha entra com marcadores (AWBO dispara)
            if old is not None and old >= state.loyalty[name]:
                state.loyalty[name] = old  # fica a original; a ficha vai embora
            elif old is not None:
                state.graveyard.append(name)  # fica a ficha; a carta original vai pro cemiterio
                state.token_copies[name] = state.token_copies.get(name, 0) + 1
        elif t == "Creature":
            if name == "Carth the Lion":
                do_carth_etb(state, log)  # "Whenever Carth enters" -- dispara antes da regra de lenda
        else:
            noncreature_etb(state, name, log)  # Oaths: ETB dispara antes da regra de lenda
        return
    state.battlefield.append(name)
    if "Token" not in name:
        state.token_copies[name] = state.token_copies.get(name, 0) + 1
    if t == "Creature":
        if "Token" not in name and name not in state.token_counters:
            state.token_counters[name] = [state.creature_counters.pop(name, 0)] * (state.battlefield.count(name) - 1)
        state.token_counters.setdefault(name, []).append(0)
        state.new_tokens_this_turn[name] = state.new_tokens_this_turn.get(name, 0) + 1
        creature_enters(state, name, log, is_copy=True)
    else:
        noncreature_etb(state, name, log)


def _oko_copy_value(state: GameState, pw: str) -> int:
    """Quantas copias do Oko -5 valem a pena: permanente nao-terreno nao
    lendario + PW cuja ficha entraria com mais lealdade que a atual."""
    mult = counter_doubler_multiplier(state)
    v = 0
    for n in state.battlefield:
        if n == pw or is_land(n):
            continue
        if n in LEGENDARY_CARD_NAMES or n == COMMANDER:
            if n in state.loyalty and PLANESWALKER_STARTING_LOYALTY[n] * mult > state.loyalty[n]:
                v += 1
            continue
        v += 1
    return v


@_pw_effect("Oko, the Ringleader", "-5")
def _eff_oko_minus5(state, pw, log, x):
    # "For each other nonland permanent you control, create a token that's a
    # copy of that permanent." Doubling Season dobra as fichas. (antes: nada)
    others = [n for n in state.battlefield if n != pw and not is_land(n)]
    k = 2 ** min(state.battlefield.count("Doubling Season"), 9)  # >= 512 ja' passa do teto do simulador
    for name in others:
        for _ in range(k):
            if len(state.battlefield) >= BOARD_CAP:
                state.board_cap_hits_total += 1
                break
            _create_token_copy(state, name, log)
    state.oko_minus5_total += 1


@_pw_effect("Oko, the Ringleader", "-1")
def _eff_oko_minus1(state, pw, log, x):
    make_pw_token(state, "Elk Token", 1, log)  # "Create a 3/3 green Elk creature token."


@_pw_effect("Tamiyo, Compleated Sage", "+1")
def _eff_tamiyo_sage_plus1(state, pw, log, x):
    if attack_model_on(state):
        # "Tap up to one target artifact or creature. It doesn't untap during
        # its controller's next untap step."
        _freeze_biggest_threats(state, 1, log, source="tamiyo_sage_plus1")


@_pw_effect("Tamiyo, Compleated Sage", "-X")
def _eff_tamiyo_sage_minus_x(state, pw, log, x):
    # "Exile target nonland permanent card with mana value X from your
    # graveyard. Create a token that's a copy of that card."
    target = _tamiyo_sage_gy_target(state, x)
    if target is None:
        return
    state.graveyard.remove(target)  # a carta vai pro exilio
    state.battlefield.append(target)  # a FICHA copia, com o mesmo nome
    state.token_copies[target] = state.token_copies.get(target, 0) + 1
    if C(target).type == "Planeswalker":
        planeswalker_enters(state, target, log)
    elif C(target).type == "Creature":
        creature_enters(state, target, log)
    else:
        noncreature_etb(state, target, log)  # ETB da copia (Oaths, Urza) -- achado pelo teste 2026-09-24
    state.pw_recursion_total += 1
    log.append({"trigger": "tamiyo_sage_token_copy", "of": target, "turn": state.turn})


@_pw_effect("Tamiyo, Compleated Sage", "-7")
def _eff_tamiyo_sage_ult(state, pw, log, x):
    # "Create Tamiyo's Notebook, a legendary colorless Book artifact token
    # with 'Spells you cast cost {2} less to cast' and '{T}: Draw a card.'"
    # (antes: so' contava)
    state.pw_ultimates_used_total += 1
    state.battlefield.append("Tamiyo's Notebook")
    _legend_rule_extra(state, "Tamiyo's Notebook")
    _notebook_draw(state)


def _notebook_draw(state: GameState):
    """Tamiyo's Notebook "{T}: Draw a card." -- artefato (sem doenca de
    invocacao), 1x por turno nosso."""
    if "Tamiyo's Notebook" in state.battlefield and state.notebook_last_turn != state.turn:
        state.notebook_last_turn = state.turn
        state.draw(1)
        state.notebook_draws_total += 1


@_pw_effect("Tamiyo, Field Researcher", "+1")
def _eff_tamiyo_fr_plus1(state, pw, log, x):
    if attack_model_on(state):
        # "Choose up to two target creatures. Until your next turn, whenever
        # either of those creatures deals combat damage, you draw a card."
        cands = sorted(_our_creature_instances(state),
                       key=lambda v: (not _is_sick(state, v), _pt(state, v)[0]), reverse=True)
        state.tamiyo_fr_marked = cands[:2]


@_pw_effect("Tamiyo, Field Researcher", "-2")
def _eff_tamiyo_fr_minus2(state, pw, log, x):
    _freeze_biggest_threats(state, 2, log, source="tamiyo_researcher_minus2")


@_pw_effect("Tamiyo, Field Researcher", "-7")
def _eff_tamiyo_fr_ult(state, pw, log, x):
    # "Draw three cards. You get an emblem with 'You may cast spells from your
    # hand without paying their mana costs.'" (antes: so' as 3 compras)
    state.pw_ultimates_used_total += 1
    state.draw(3)
    state.pw_draws_total += 3
    state.tamiyo_free_cast = True


@_pw_effect("Teferi, Hero of Dominaria", "+1")
def _eff_teferi_hero_plus1(state, pw, log, x):
    # "Draw a card. At the beginning of the next end step, untap up to two lands."
    state.draw(1)
    state.pw_draws_total += 1
    state.pending_end_step_land_untaps += 2


@_pw_effect("Teferi, Hero of Dominaria", "-3")
def _eff_teferi_hero_minus3(state, pw, log, x):
    i, big = _biggest_threat(state)  # "Put target nonland permanent into its owner's library third from the top."
    if big is not None:
        _crime(state)
        _opp_remove_creature(state, i, big, how="library")


@_pw_effect("Teferi, Hero of Dominaria", "-8")
def _eff_teferi_hero_ult(state, pw, log, x):
    state.pw_ultimates_used_total += 1
    state.teferi_hero_emblem += 1  # "Whenever you draw a card, exile target permanent an opponent controls."


@_pw_effect("Teferi, Temporal Archmage", "+1")
def _eff_teferi_ta_plus1(state, pw, log, x):
    # "Look at the top two cards of your library. Put one of them into your
    # hand and the other on the bottom of your library." (antes: so' o topo)
    if _look_take_one(state, 2) is not None:
        state.pw_draws_total += 1


def _mana_permanents(state: GameState) -> List[str]:
    return [c for c in state.battlefield if (is_land(c) and not has_tag(c, "fabled_passage"))
            or has_tag(c, "ramp") and C(c).type != "Sorcery"]


@_pw_effect("Teferi, Temporal Archmage", "-1")
def _eff_teferi_ta_minus1(state, pw, log, x):
    # "Untap up to four target permanents." (antes: nunca usado) -- quatro
    # fontes de mana ja' usadas neste turno voltam (o jogador conjura antes).
    state.mana_bonus_this_turn += min(4, len(_mana_permanents(state)))


@_pw_effect("Teferi, Temporal Archmage", "-10")
def _eff_teferi_ta_ult(state, pw, log, x):
    # "You get an emblem with 'You may activate loyalty abilities of
    # planeswalkers you control on any player's turn any time you could cast
    # an instant.'" (antes: so' contava) -- ruling: continua 1 ativacao por
    # PW por turno, mas agora tambem em CADA turno de oponente.
    state.pw_ultimates_used_total += 1
    state.teferi_ta_emblem = True


@_pw_effect("Teferi, Time Raveler", "+1")
def _eff_teferi_tr_plus1(state, pw, log, x):
    pass


@_pw_effect("Teferi, Time Raveler", "-3")
def _eff_teferi_tr_minus3(state, pw, log, x):
    # "Return up to one target artifact, creature, or enchantment to its
    # owner's hand. Draw a card."
    state.draw(1)
    state.pw_draws_total += 1
    if attack_model_on(state):
        _bounce_biggest_threat(state, log, source="teferi_raveler_minus3")


@_pw_effect("Teferi, Who Slows the Sunset", "+1")
def _eff_teferi_sunset_plus1(state, pw, log, x):
    # "Choose up to one target artifact, up to one target creature, and up to
    # one target land. Untap the chosen permanents you control. Tap the
    # chosen permanents you don't control. You gain 2 life." (antes: so' a
    # vida) -- desvira o nosso melhor terreno/artefato/criatura de mana.
    bonus = 1 if any(is_land(c) for c in state.battlefield) else 0
    art = [2 if c == "Sol Ring" else 1 for c in state.battlefield if C(c).type == "Artifact" and has_tag(c, "ramp")]
    bonus += max(art, default=0)
    dorks = []
    for c in state.battlefield:
        if C(c).type == "Creature" and has_tag(c, "ramp") and _dork_ready(state, c):
            dorks.append(len({cc for x in set(state.battlefield) for cc in permanent_colors(x)}) if has_tag(c, "bloom_tender") else 1)
    bonus += max(dorks, default=0)
    state.mana_bonus_this_turn += bonus
    state.pw_life_gained_total += 2
    state.life += 2


@_pw_effect("Teferi, Who Slows the Sunset", "-2")
def _eff_teferi_sunset_minus2(state, pw, log, x):
    # "Look at the top three cards of your library. Put one of them into your
    # hand and the rest on the bottom of your library in any order."
    if _look_take_one(state, 3) is not None:
        state.pw_draws_total += 1


@_pw_effect("Teferi, Who Slows the Sunset", "-7")
def _eff_teferi_sunset_ult(state, pw, log, x):
    state.pw_ultimates_used_total += 1
    state.teferi_sunset_emblem += 1


@_pw_effect("The Eternal Wanderer", "+1")
def _eff_wanderer_plus1(state, pw, log, x):
    # "Exile up to one target artifact or creature. Return that card to the
    # battlefield under its owner's control at the beginning of that
    # player's next end step." Ficha exilada deixa de existir; carta nao
    # ataca no proximo turno do dono (e o comandante volta sem as auras).
    i, big = _biggest_threat(state)
    if big is None:
        return
    _crime(state)
    if big["token"]:
        _opp_remove_creature(state, i, big, how="exile")
    else:
        if big["cmd"]:
            lost = max(0, (big["p"] - VOLTRON_BASE) // 2)
            big["p"] -= lost
            big["t"] -= lost
        big["frozen"] = 1


@_pw_effect("The Eternal Wanderer", "0")
def _eff_wanderer_zero(state, pw, log, x):
    make_pw_token(state, "Samurai Token", 1, log)  # "Create a 2/2 white Samurai creature token with double strike."


@_pw_effect("The Eternal Wanderer", "-4")
def _eff_wanderer_minus4(state, pw, log, x):
    # "For each player, choose a creature that player controls. Each player
    # sacrifices all creatures they control not chosen this way." -- NOS
    # escolhemos: a mais fraca de cada oponente, a nossa melhor.
    for j, b in enumerate(state.opp_boards):
        if b:
            keep = min(b, key=lambda c: c["p"])
            for c in list(b):
                if c is not keep:
                    _opp_remove_creature(state, j, c, how="sacrifice")
    ours = _our_creature_instances(state)
    if ours:
        keep_us = max(ours, key=lambda v: _pt(state, v)[0] + _pt(state, v)[1])
        for v in sorted([v for v in ours if v != keep_us], key=lambda v: (v[0], -(v[1] if v[1] is not None else -1))):
            _our_creature_leaves(state, v[0], log, exiled=False, source="wanderer_minus4", inst=v)


@_pw_effect("Ugin, the Spirit Dragon", "+2")
def _eff_ugin_plus2(state, pw, log, x):
    state.pw_removal_proxy_total += 1  # "Ugin deals 3 damage to any target."
    _crime(state)  # alvo: oponente ou criatura dele
    if attack_model_on(state):
        _ugin_ping(state, log)


@_pw_effect("Ugin, the Spirit Dragon", "-X")
def _eff_ugin_minus_x(state, pw, log, x):
    _ugin_minus_x(state, x, log)  # "Exile each permanent with mana value X or less that's one or more colors."


@_pw_effect("Ugin, the Spirit Dragon", "-10")
def _eff_ugin_ult(state, pw, log, x):
    # "You gain 7 life, draw seven cards, then put up to seven permanent
    # cards from your hand onto the battlefield."
    state.pw_ultimates_used_total += 1
    state.pw_life_gained_total += 7
    state.life += 7
    state.draw(7)
    state.pw_draws_total += 7
    free_permanents = [c for c in state.hand if C(c).type != "Instant" and C(c).type != "Sorcery"][:7]
    # Entram TODAS ao mesmo tempo; os ETBs (Deepglow Skate/Carth, via
    # creature_enters) so' resolvem depois -- o Deepglow ve os planeswalkers
    # que entraram junto com ela.
    for c in free_permanents:
        state.hand.remove(c)
        state.battlefield.append(c)
        if C(c).type == "Planeswalker":
            planeswalker_enters(state, c, log)
        log.append({"trigger": "ugin_ultimate_free_permanent", "card": c, "turn": state.turn})
    for c in free_permanents:
        if C(c).type == "Creature":
            creature_enters(state, c, log)
        elif is_land(c):
            on_land_enters(state, log)  # landfall (Evolution Sage) -- achado 2026-09-24
        elif C(c).type != "Planeswalker":
            noncreature_etb(state, c, log)


@_pw_effect("Vraska, Betrayal's Sting", "0")
def _eff_vraska_zero(state, pw, log, x):
    # "You draw a card and lose 1 life. Proliferate."
    state.draw(1)
    state.pw_draws_total += 1
    state.life -= 1  # achado 2026-09-24: a perda de vida nunca era aplicada
    proliferate_loyalty(state, log, source="vraska")


@_pw_effect("Vraska, Betrayal's Sting", "-9")
def _eff_vraska_ult(state, pw, log, x):
    # "If target player has fewer than nine poison counters, they get a
    # number of poison counters equal to the difference." (antes: nunca
    # usado). Ruling: substituicoes (Vorinclex) mudam quantos ele recebe.
    # Alvo: oponente vivo sem veneno (no modelo de combate, o de maior campo).
    alive = [i for i in range(N_OPPONENTS) if state.opp_alive[i] and state.opp_poison[i] < 9]
    if not alive:
        return
    if attack_model_on(state):
        i = max(alive, key=lambda j: (state.opp_poison[j] == 0, sum(c["p"] for c in state.opp_boards[j])))
    else:
        i = max(alive, key=lambda j: state.opp_poison[j] == 0)
    _crime(state)
    state.pw_ultimates_used_total += 1
    _give_poison(state, i, 9 - state.opp_poison[i], log)


@_pw_effect("Vraska, Betrayal's Sting", "-2")
def _eff_vraska_minus2(state, pw, log, x):
    # "Target creature becomes a Treasure artifact ... and loses all other
    # card types and abilities." (comandante: sai como criatura; o dono
    # sacrifica o Treasure e recasta depois)
    i, big = _biggest_threat(state)
    if big is not None:
        _crime(state)
        _opp_remove_creature(state, i, big, how="treasure", cooldown=2)


# =========================================================
# CANDIDATAS 2026-09-29: Dihada, Commodore Guff, Vronos, Sarkhan the Masterless
# =========================================================
# Pedido do usuario: avaliar a inclusao de cada uma (prós e contras). Oraculo
# conferido ao vivo no Scryfall em 2026-09-29; entram so' via `swap`. Nada
# abaixo roda quando a carta nao esta' na lista (bit-identico, ver testes).
#
# Premissas de modelagem (documentadas, nao dados reais):
# - Esika, God of the Tree (frente do comandante) NAO e' modelada em nenhum
#   ponto deste arquivo: o comandante e' sempre conjurado como The Prismatic
#   Bridge. Logo, o Dragao animado pela Sarkhan NAO ganha vigilancia nem o
#   "{T}: Add one mana of any color" da Esika (so' vale se a Esika estiver
#   em campo, o que exclui a Bridge -- sao duas faces da mesma carta).
# - Sarkhan +1 (rulings oficiais, Scryfall 2019-05-03): "Once Sarkhan's first
#   loyalty ability has resolved, each planeswalker you control (including
#   Sarkhan) is no longer a planeswalker for the rest of the turn. They don't
#   lose any loyalty counters or abilities, and you can still activate their
#   loyalty abilities if you haven't done so yet this turn." Logo: (a) o PW
#   animado AINDA ativa (nao bloqueia ninguem); (b) mas como deixa de ser
#   planeswalker, "Planeswalkers you control have ..." da Ichormoon Gauntlet nao
#   o alcanca -- por isso a Sarkhan ativa por ULTIMO (`_activation_order`);
#   (c) "A planeswalker that becomes a creature ... can't attack unless you've
#   controlled it continuously since your turn began" (doenca de invocacao) e
#   o efeito so' pega os PWs que ja' estavam em campo quando resolveu (CR
#   611.2c): PW que entra depois no mesmo turno continua PW.
# - O oponente so' age no turno dele (o simulador nao modela instantaneos
#   dele no MEU turno) -- isso SUPERESTIMA a segurança de animar PWs.
# - Treasure: 1 mana de qualquer cor, persiste entre turnos, sacrificado ao
#   gastar. Fora de `state.battlefield` (so' um contador) -- nao entra no
#   "board_impact" de `interaction_chance` nem em wipe de artefato.
# - Wizard do Guff: a {R} paga so' magia de PW; abate a parte GENERICA.
# - Vronos -7 (ruling 2023-07-28): o artefato vira 9/9 Construct (sem
#   duracao) e "will be able to attack on your turn if it's been under your
#   control continuously since the turn began. It doesn't matter how long it's
#   been a creature, just how long it's been on the battlefield." Usa
#   `artifact_enter_turn` (rastreado em `noncreature_etb`).
# - Dihada -11: so' as criaturas de oponente sao rastreadas; o resto de
#   "all nonland permanents" (PW/artefato/encantamento do oponente) e' 📊
#   estrutural (oponente real nao modelado).

# Chaves de politica ligadas por padrao. O A/B de sensibilidade desliga UMA por vez pra
# isolar de onde vem o efeito de cada carta (ab_candidatas.py, variante "ENTRA|SAI@flag").
CAND_POLICY = {"dihada_minus3": True, "guff_minus3": True, "vronos_phase": True, "sarkhan_animate": True,
               "sisay_activate": True,
               "sisay_pre_hand_all": True,   # True (padrao): a busca da Sisay passa na frente da mao pra QUALQUER alvo;
                                             # False = politica antiga (mao primeiro, antes dela so' alvo MV >= 6)
               "liliana_spares_sisay": True,  # True (padrao): o -4 da Liliana ("each player sacrifices two creatures of
                                              # their choice") e' MEU escolher: a Sisay fica por ultimo e, se ela seria
                                              # das 2 sacrificadas (<= 2 criaturas minhas), nao uso o -4. False = antigo
               "arena_rector_outlet": False,  # LINHA DELIBERADA (sensibilidade; desligada por padrao pra nao mexer nos A/B
                                              # ja' feitos): destruir a PROPRIA Arena Rector com Damn {B}{B} ou Void Rend
                                              # {W}{U}{B} pra disparar o gatilho de morte (PW direto pro campo)
               "arena_rector_outlet_pre_hand": True,  # True: essa linha vem antes da mao (teto); False: so' com a mana que sobra
               "sisay_round_end": False}  # LINHA DELIBERADA (sensibilidade): a Sisay busca tambem no end step do ultimo oponente
                                          # com a mana que sobrou do meu turno, como Tam e Loyal Tutor ja' fazem por padrao
CAND_POLICY_DEFAULTS = dict(CAND_POLICY)   # o harness de A/B inverte o padrao das chaves pedidas na variante ("@chave")


def _cs(state: GameState, key: str, n: int = 1):
    state.cand_stats[key] = state.cand_stats.get(key, 0) + n


def _ds_mult(state: GameState) -> int:
    """Doubling Season: cada copia dobra as fichas criadas (Treasure inclusive)."""
    return 2 ** min(state.battlefield.count("Doubling Season"), 9)


def _settle_treasures(state: GameState):
    """Treasure e' sacrificado ao pagar. `total_mana` conta os Treasures como
    mana de reserva (ultima fonte); no fim do turno (e antes do untap
    adicional do Sphinx) o que foi gasto alem das outras fontes consome
    Treasures. `mana_spent_this_turn` desce junto pra o saldo nao mudar."""
    if state.treasure_stock <= 0:
        return
    base = total_mana(state) - state.treasure_stock
    over = state.mana_spent_this_turn - (base + state.mana_bonus_this_turn)
    used = max(0, min(state.treasure_stock, over))
    if used:
        state.treasure_stock -= used
        state.mana_spent_this_turn -= used
        _cs(state, "dihada_treasures_spent", used)


# ---------------- Dihada, Binder of Wills ----------------

@_pw_effect(DIHADA, "+2")
def _eff_dihada_plus2(state, pw, log, x):
    # "Up to one target legendary creature gains vigilance, lifelink, and
    # indestructible until your next turn." Alvo: a lendaria que mais ganha
    # (falta vigilancia/lifelink; depois o maior poder).
    legends = [c for c in dict.fromkeys(state.battlefield)
               if C(c).type == "Creature" and c in LEGENDARY_CARD_NAMES and c in CREATURE_STATS]
    if not legends:
        return
    pick = max(legends, key=lambda c: (len({"vigilance", "lifelink"} - set(CREATURE_STATS[c][2])), CREATURE_STATS[c][0]))
    state.dihada_shield = pick
    _cs(state, "dihada_plus2_targets")


@_pw_effect(DIHADA, "-3")
def _eff_dihada_minus3(state, pw, log, x):
    # "Reveal the top four cards of your library. Put any number of legendary
    # cards from among them into your hand and the rest into your graveyard.
    # Create a Treasure token for each card put into your graveyard this way."
    # "Put into your hand" nao e' comprar. Toda carta nao lendaria (terreno,
    # magia, criatura) vai pro cemiterio e paga 1 Treasure (x Doubling Season).
    top = state.library[:4]
    state.library = state.library[4:]
    legends = [c for c in top if c in LEGENDARY_CARD_NAMES]
    milled = [c for c in top if c not in LEGENDARY_CARD_NAMES]
    state.hand.extend(legends)
    state.graveyard.extend(milled)
    n_tokens = len(milled) * _ds_mult(state)
    state.treasure_stock += n_tokens
    _cs(state, "dihada_minus3")
    _cs(state, "dihada_revealed", len(top))
    _cs(state, "dihada_legends_to_hand", len(legends))
    _cs(state, "dihada_pws_to_hand", sum(1 for c in legends if C(c).type == "Planeswalker"))
    _cs(state, "dihada_milled", len(milled))
    _cs(state, "dihada_milled_pw_or_creature", sum(1 for c in milled if C(c).type in ("Creature", "Planeswalker")))
    _cs(state, "dihada_treasures", n_tokens)
    log.append({"trigger": "dihada_minus3", "legends": legends, "milled": len(milled), "turn": state.turn})


@_pw_effect(DIHADA, "-11")
def _eff_dihada_ult(state, pw, log, x):
    # "Gain control of all nonland permanents until end of turn. Untap them.
    # They gain haste until end of turn." Nossas fontes de mana nao-terreno
    # desviram (mana extra), e as criaturas de oponente rastreadas atacam com
    # haste (poder somado -> `our_combat_step`).
    _cs(state, "dihada_ult")
    bonus = 0
    for c in state.battlefield:
        if is_land(c):
            continue
        if c == "Sol Ring":
            bonus += 2
        elif has_tag(c, "ramp") and C(c).type != "Sorcery":
            bonus += 1
    state.mana_bonus_this_turn += bonus
    _cs(state, "dihada_ult_untap_mana", bonus)
    if attack_model_on(state):
        power = sum(c["p"] for b in state.opp_boards for c in b)
        state.stolen_power_this_turn += power
        _cs(state, "dihada_stolen_power", power)


# ---------------- Commodore Guff ----------------

@_pw_effect(GUFF, "+1")
def _eff_guff_plus1(state, pw, log, x):
    # "Create a 1/1 red Wizard creature token with '{T}: Add {R}. Spend this
    # mana only to cast a planeswalker spell.'" (Doubling Season dobra.)
    before = state.battlefield.count("Wizard Token")
    make_pw_token(state, "Wizard Token", 1, log)
    _cs(state, "guff_plus1")
    _cs(state, "guff_wizards", state.battlefield.count("Wizard Token") - before)


@_pw_effect(GUFF, "-3")
def _eff_guff_minus3(state, pw, log, x):
    # "You draw X cards and Commodore Guff deals X damage to each opponent,
    # where X is the number of planeswalkers you control." O custo ja' foi
    # pago (o Guff so' morre se a lealdade zerar, e a politica evita isso).
    n = len(state.loyalty)
    state.draw(n)
    state.pw_draws_total += n
    alive = sum(state.opp_alive)
    state.pw_life_lost_opponent_total += n * alive
    _crime(state)  # "each opponent" -- alvo do dano
    _cs(state, "guff_minus3")
    _cs(state, "guff_minus3_cards", n)
    log.append({"trigger": "guff_minus3", "x": n, "turn": state.turn})


def guff_end_step(state: GameState, log: List[Dict]):
    """"At the beginning of your end step, put a loyalty counter on another
    target planeswalker you control." Marcador de lealdade e' EFEITO de
    colocar marcador: Doubling Season/Vorinclex/Innkeeper nivel 3 dobram, All
    Will Be One dispara (via `add_loyalty`). Alvo: o mais perto do ultimate."""
    if GUFF not in state.loyalty or GUFF in state.phased_out:
        return
    tgt = _best_pw_for_extra_counter(state, exclude=GUFF)
    if tgt is None:
        return
    mult = counter_doubler_multiplier(state)
    add_loyalty(state, tgt, 1, log, reason="guff_end_step")
    _cs(state, "guff_end_triggers")
    _cs(state, "guff_end_counters", mult)


# ---------------- Vronos, Masked Inquisitor ----------------

def _phase_out_targets(state: GameState, src_pw: str) -> List[str]:
    """Ate' 2 OUTROS planeswalkers: os de maior lealdade (mais caros de
    perder). Teferi, Time Raveler fica de fora: fora de fase ele perde o
    estatico que faz a Bridge nao poder ser contramagicada."""
    cands = [p for p in state.loyalty if p != src_pw and p not in state.phased_out
             and p not in state.pending_phase_out and p != "Teferi, Time Raveler"]
    return sorted(cands, key=lambda p: (-state.loyalty[p], p))[:2]


@_pw_effect(VRONOS, "+1")
def _eff_vronos_plus1(state, pw, log, x):
    # "Up to two other target planeswalkers you control phase out at the
    # beginning of the next end step." (Treat them ... as though they don't
    # exist until your next turn.) O gatilho e' atrasado: resolve no MEU end
    # step (`vronos_phase_out_step`), depois de todos os outros gatilhos de
    # end step que miram PW (Guff, proliferate da Atraxa).
    tgts = _phase_out_targets(state, pw) if CAND_POLICY["vronos_phase"] else []
    state.pending_phase_out.extend(tgts)
    _cs(state, "vronos_plus1")
    _cs(state, "vronos_phase_targets", len(tgts))


def vronos_phase_out_step(state: GameState, log: List[Dict]):
    if not state.pending_phase_out:
        return
    for p in state.pending_phase_out:
        if p in state.loyalty:
            state.phased_out.add(p)
            _cs(state, "vronos_phased_out")
    state.pending_phase_out = []


def _bounce_creature(state: GameState, i: int, c: dict, log: List[Dict], source: str = ""):
    _crime(state)
    if c["token"]:
        _opp_remove_creature(state, i, c, how="bounce")        # ficha que sai de campo deixa de existir
    elif c["cmd"]:
        _opp_remove_creature(state, i, c, how="bounce", cooldown=0)  # recasta no proximo turno, com doenca
    else:
        c["frozen"] = 1  # volta pra mao e e' reconjurada com doenca: nao ataca no proximo turno
    log.append({"trigger": "opp_creature_bounced", "power": c["p"], "source": source, "turn": state.turn})


@_pw_effect(VRONOS, "-2")
def _eff_vronos_minus2(state, pw, log, x):
    # "For each opponent, return up to one target nonland permanent that
    # player controls to its owner's hand." Uma criatura por oponente vivo (a
    # maior que ainda ataca); sem modelo de combate so' conta como remocao.
    alive = [i for i in range(N_OPPONENTS) if state.opp_alive[i]]
    if not alive:
        return
    _crime(state)
    state.pw_removal_proxy_total += len(alive)
    _cs(state, "vronos_minus2")
    if attack_model_on(state):
        for i in alive:
            cands = [c for c in state.opp_boards[i] if c["frozen"] == 0]
            if cands:
                _bounce_creature(state, i, max(cands, key=lambda c: (c["p"], c["trample"], c["flying"])), log,
                                 source="vronos_minus2")
                _cs(state, "vronos_bounced")


VRONOS_ARTIFACT_PREF = ("Arcane Signet", "Chromatic Lantern", "Sol Ring", "Ichormoon Gauntlet", "The Chain Veil")


def _vronos_artifact(state: GameState) -> Optional[str]:
    for a in VRONOS_ARTIFACT_PREF:
        if a in state.battlefield and a not in state.vronos_constructs:
            return a
    return None


@_pw_effect(VRONOS, "-7")
def _eff_vronos_ult(state, pw, log, x):
    # "Target artifact you control becomes a 9/9 Construct artifact creature
    # and gains vigilance, indestructible, and 'This creature can't be
    # blocked.'" Sem duracao: permanente. Alvo: o artefato que menos custa
    # perder de funcao (a rocha continua produzindo mana).
    a = _vronos_artifact(state)
    if a is None:
        return
    state.vronos_constructs.append(a)
    _cs(state, "vronos_ult")


# ---------------- Sarkhan the Masterless ----------------

def _sarkhan_ping_count(state: GameState) -> int:
    """Dragoes que estao em campo no turno do OPONENTE: as fichas do -3. (Os
    PWs animados pelo +1 so' sao Dragoes ate' o fim do MEU turno.)"""
    if SARKHAN not in state.loyalty or SARKHAN in state.phased_out:
        return 0
    return state.battlefield.count("Dragon Token")


@_pw_effect(SARKHAN, "+1")
def _eff_sarkhan_plus1(state, pw, log, x):
    # "Until end of turn, each planeswalker you control becomes a 4/4 red
    # Dragon creature and gains flying." Ver premissas acima (CR 205.1a,
    # 611.2c, 302.6).
    if not CAND_POLICY["sarkhan_animate"]:
        _cs(state, "sarkhan_plus1")
        return  # sensibilidade: so' o +1 de lealdade
    animated = set(state.loyalty)
    ready = [p for p in animated if state.pw_enter_turn.get(p, -1) < state.turn]
    state.sarkhan_animated |= animated
    power = (4 + 2 * state.elspeth_emblem) * len(ready)
    _cs(state, "sarkhan_plus1")
    _cs(state, "sarkhan_animated", len(animated))
    _cs(state, "sarkhan_ready_attackers", len(ready))
    _cs(state, "sarkhan_attack_power_potential", power)
    log.append({"trigger": "sarkhan_plus1", "animated": len(animated), "ready": len(ready), "turn": state.turn})


@_pw_effect(SARKHAN, "-3")
def _eff_sarkhan_minus3(state, pw, log, x):
    # "Create a 4/4 red Dragon creature token with flying." (Doubling Season dobra.)
    before = state.battlefield.count("Dragon Token")
    make_pw_token(state, "Dragon Token", 1, log)
    _cs(state, "sarkhan_minus3")
    _cs(state, "sarkhan_dragons", state.battlefield.count("Dragon Token") - before)


# ---------------- politica das 4 ----------------

def _steal_power(state: GameState) -> int:
    if not attack_model_on(state):
        return 0
    return sum(c["p"] for b in state.opp_boards for c in b)


def _candidate_choice(state: GameState, pw: str, loy: int):
    """Politica de cada candidata (o custo real de cada habilidade esta' em
    `PW_ABILITIES`; `loy` ja' inclui o desconto do Carth)."""
    if pw == DIHADA:
        # -11 so' com oponente de verdade pra roubar (modelo de combate) e
        # poder que compensa; senao o -3 (selecao + Treasure) sempre que ela
        # sobrevive; senao o +2.
        if loy >= 11 and _steal_power(state) >= 10:
            return (pw, "-11", None, False)
        if CAND_POLICY["dihada_minus3"] and loy >= 4 and len(state.library) >= 4:
            return (pw, "-3", None, False)
        return (pw, "+2", None, False)
    if pw == GUFF:
        # -3 quando X >= 4 (compra 4+), a mao aguenta e o Guff continua vivo
        # (o gatilho de end step depende dele em campo).
        if CAND_POLICY["guff_minus3"] and loy >= 4 and len(state.loyalty) >= 4 and len(state.hand) <= 5:
            return (pw, "-3", None, False)
        return (pw, "+1", None, False)
    if state.instant_window:
        return None  # +1 do Vronos/Sarkhan agendam efeito de MEU end step/turno: so' no meu main phase
    if pw == VRONOS:
        if (attack_model_on(state) and loy >= 7 and _vronos_artifact(state) is not None
                and len(state.vronos_constructs) < 2 and any(state.opp_alive)):
            return (pw, "-7", None, False)
        return (pw, "+1", None, False)
    if pw == SARKHAN:
        return (pw, "+1", None, False)
    return None


def _activation_order(state: GameState) -> List[str]:
    """Sarkhan ativa por ULTIMO: o +1 tira o tipo planeswalker de todos ate' o
    fim do turno; eles ainda ativam as habilidades proprias (ruling), mas
    perdem as que a Ichormoon Gauntlet concede a "Planeswalkers you control"."""
    order = list(state.loyalty.keys())
    if SARKHAN in order:
        order.remove(SARKHAN)
        order.append(SARKHAN)
    return order


# ---------------- Sisay, Weatherlight Captain ----------------
# Oraculo ao vivo (Scryfall, 2026-09-29): "Sisay gets +1/+1 for each color among other legendary permanents you control."
# / "{W}{U}{B}{R}{G}: Search your library for a legendary permanent card with mana value less than Sisay's power, put
# that card onto the battlefield, then shuffle." Rulings: se a Sisay sai depois de ativada, usa-se a ultima informacao
# dela; carta com {X} na biblioteca conta X = 0 (nenhuma legendaria da lista tem X).
# Premissas do modelo:
# - Sem {T}: ativa no turno em que entra (nao ha doenca de invocacao). Custo = 5 de mana com as 5 cores (mesmo modelo de
#   cor agregado do arquivo: 1 fonte por cor). Usa a mana que sobra no MEU main phase (reserva das respostas respeitada);
#   o mesmo mana no fim do turno do oponente (instantaneo) nao e' modelado: so' perde a ativacao extra do PW buscado
#   no mesmo turno (CR 606.3), entao e' conservador.
# - Busca so' "legendary permanent card": nao existem lendarias instantaneas/feiticos nem terrenos lendarios na lista (script).
# - A Bridge e' "Legendary Enchantment" de 5 cores: com ela em campo a Sisay e' 7/7 e busca MV <= 6 (Kaya 7 e Ugin 8 ficam
#   de fora). Sem a Bridge, o poder depende das cores das OUTRAS lendarias (a propria cor branca dela nao conta).
# - Nao ataca (como a Tam): e' peca de motor, e o simulador nao tem bloqueio do oponente pra ela arriscar.
# - Peregrine Dynamo copia a ativacao (fonte lendaria que nao e' comandante): +1 busca por {1}, uma vez por turno; disputa
#   o {T} da Dynamo com a copia de PW, que vem antes no main phase.

SISAY_COLORS = ("W", "U", "B", "R", "G")
SISAY_ENGINE_PREF = ("The Chain Veil", "Vorinclex, Monstrous Raider", "Atraxa, Praetors' Voice", "Carth the Lion",
                     "The Peregrine Dynamo", "Oath of Nissa")


def _other_legendary_permanents(state: GameState) -> List[str]:
    """Permanentes lendarios em campo MENOS a Sisay (a Bridge conta: "Legendary Enchantment" de 5 cores); fora de fase
    nao existe."""
    return [n for n in state.battlefield
            if n != SISAY and n not in state.phased_out and (n in LEGENDARY_CARD_NAMES or n == COMMANDER)]


def _sisay_bonus(state: GameState) -> int:
    colors: Set[str] = set()
    for n in _other_legendary_permanents(state):
        colors |= permanent_colors(n)
    return len(colors)


def sisay_targets(state: GameState) -> List[str]:
    """Cartas da biblioteca que a busca pode pegar agora: lendaria, permanente, MV < poder da Sisay, e que ainda nao
    controlo (regra de lenda)."""
    power = 2 + _sisay_bonus(state)
    return [c for c in dict.fromkeys(state.library)
            if c in LEGENDARY_CARD_NAMES and C(c).type not in ("Instant", "Sorcery", "Land")
            and C(c).mv < power and c not in state.battlefield and c not in state.loyalty]


def _sisay_pick(state: GameState, targets: List[str]) -> Optional[str]:
    """Politica: sem PW em campo, o melhor PW; com 2+ PWs, a Oath of Teferi (ativa 2x) se der; senao o PW de maior MV
    (depois maior lealdade, o mesmo ranking da Arena Rector/Loyal Tutor); senao a peca de motor por preferencia."""
    pws = [c for c in targets if C(c).type == "Planeswalker"]
    best_pw = max(pws, key=lambda c: (C(c).mv, PLANESWALKER_STARTING_LOYALTY[c])) if pws else None
    if not state.loyalty and best_pw is not None:
        return best_pw
    if "Oath of Teferi" in targets and len(state.loyalty) >= 2:
        return "Oath of Teferi"
    if best_pw is not None:
        return best_pw
    for c in SISAY_ENGINE_PREF:
        if c in targets:
            return c
    return max(targets, key=lambda c: C(c).mv) if targets else None


def _sisay_fetch(state: GameState, name: str, log: List[Dict], via_dynamo: bool = False, round_end: bool = False):
    power = 2 + _sisay_bonus(state)
    state.library.remove(name)
    state.rng.shuffle(state.library)  # "then shuffle" resolve ANTES dos ETBs (gatilho do Carth olha o topo depois)
    _return_to_battlefield(state, name, log)
    if round_end and C(name).type == "Creature":
        state.creature_cast_turn[name] = state.turn - 1  # entrou no end step do oponente: sob meu controle desde antes do meu turno
    _cs(state, "sisay_fetches")
    _cs(state, "sisay_power_sum", power)
    _cs(state, "sisay_fetch_pw" if C(name).type == "Planeswalker" else "sisay_fetch_engine")
    _cs(state, "sisay_fetched " + name)
    if via_dynamo:
        _cs(state, "sisay_dynamo_copies")
    log.append({"trigger": "sisay_fetch", "card": name, "power": power, "turn": state.turn})


def try_arena_rector_outlet(state: GameState, log: List[Dict], reserved: int = 0) -> int:
    """Linha deliberada (Regra #5): Arena Rector ("When this creature dies, you may exile it. If you do, search your
    library for a planeswalker card, put it onto the battlefield, then shuffle.") + Damn ({B}{B}, "Destroy target
    creature") ou Void Rend ({W}{U}{B}, "Destroy target nonland permanent") alvo nela mesma: 2 ou 3 de mana levam o PW de
    maior MV (Ugin/Kaya) direto pro campo. So' com a criatura-CARTA em campo (ficha-copia nao tem o que exilar, ruling
    2018-06-08) e PW na biblioteca. Retorna 1 se disparou. Chave `arena_rector_outlet` (padrao desligada)."""
    if not CAND_POLICY["arena_rector_outlet"] or "Arena Rector" not in state.battlefield:
        return 0
    if state.token_copies.get("Arena Rector", 0) > 0 and state.battlefield.count("Arena Rector") <= state.token_copies["Arena Rector"]:
        return 0
    if not any(C(c).type == "Planeswalker" for c in state.library):
        return 0
    for spell in ("Damn", "Void Rend"):
        cost, colors, _ = SPOT_REMOVAL_SPELLS[spell]
        cost = _adjust_cost(state, spell, cost, colors)
        if spell in state.hand and _castable_now(state, cost, colors, reserved):
            _cast_our_spell(state, spell, cost, log)
            _cs(state, "arena_rector_outlet_" + spell)
            _our_creature_leaves(state, "Arena Rector", log, exiled=False, source=spell + "_on_own_arena_rector")
            return 1
    return 0


def sisay_activate(state: GameState, log: List[Dict], reserved: int = 0, min_mv: int = 0) -> int:
    """"{W}{U}{B}{R}{G}: Search your library for a legendary permanent card ..." quantas vezes a mana que sobra pagar.
    `min_mv`: antes da mao so' vale o alvo grande (MV >= min_mv); depois da mao, qualquer um."""
    n = 0
    if not CAND_POLICY["sisay_activate"]:
        return n
    for _ in range(4):
        if SISAY not in state.battlefield or SISAY in state.phased_out:
            return n
        if remaining_mana(state) - reserved < 5 or any(color_sources(state, c) < 1 for c in SISAY_COLORS):
            return n
        pick = _sisay_pick(state, sisay_targets(state))
        if pick is None or C(pick).mv < min_mv:
            return n
        state.mana_spent_this_turn += 5
        _cs(state, "sisay_activations")
        _sisay_fetch(state, pick, log)
        n += 1
        if _dynamo_ready(state):
            second = _sisay_pick(state, sisay_targets(state))
            if second is not None:
                state.mana_spent_this_turn += 1
                state.dynamo_used_turn = state.turn
                state.dynamo_copies_total += 1
                _sisay_fetch(state, second, log, via_dynamo=True)
    return n


def try_sisay_round_end(state: GameState, log: List[Dict]) -> int:
    """Sisay no end step do ultimo oponente (a habilidade nao tem {T} nem restricao de timing): a mana que sobrou do meu
    turno (`mana_held_back`, CR 500.1 -- seria perdida no meu untap) paga a busca, na mesma janela que Tam e Loyal Tutor ja'
    usam. Criatura buscada entra ANTES do meu turno (sem doenca de invocacao nele); PW buscado ativa no meu main phase.
    Peregrine Dynamo copia ({1}, 1x por rodada). Chave `sisay_round_end` (padrao desligada). Retorna quantas buscas."""
    n = 0
    if not (CAND_POLICY["sisay_activate"] and CAND_POLICY["sisay_round_end"]):
        return n
    for _ in range(4):
        if SISAY not in state.battlefield or SISAY in state.phased_out:
            return n
        if state.mana_held_back < 5 or any(color_sources(state, c) < 1 for c in SISAY_COLORS):
            return n
        pick = _sisay_pick(state, sisay_targets(state))
        if pick is None:
            return n
        state.mana_held_back -= 5
        _cs(state, "sisay_activations")
        _cs(state, "sisay_round_end_activations")
        _sisay_fetch(state, pick, log, round_end=True)
        n += 1
        dyn = "The Peregrine Dynamo"
        if (dyn in state.battlefield and state.mana_held_back >= 1 and state.dynamo_used_turn != state.turn - 1
                and (dyn, None) not in state.round_end_tapped):
            second = _sisay_pick(state, sisay_targets(state))
            if second is not None:
                state.mana_held_back -= 1
                state.dynamo_used_turn = state.turn - 1
                state.dynamo_copies_total += 1
                _sisay_fetch(state, second, log, via_dynamo=True, round_end=True)
    return n


def try_chain_veil_activation(state: GameState, log: List[Dict]):
    """Achado real: '{4}, {T}: For each planeswalker you control, you
    may activate one of its loyalty abilities once this turn as though
    none of its loyalty abilities have been activated this turn.'
    Habilidade ativada real, paga -- nunca era conjurada com efeito
    algum (so' entrava em campo). So' vale pagar se ha' planeswalker
    real em campo pra se beneficiar."""
    if "The Chain Veil" not in state.battlefield or state.chain_veil_activated_this_turn:
        return
    if not state.loyalty:
        return
    if remaining_mana(state) < 4:
        return
    state.mana_spent_this_turn += 4
    state.chain_veil_activated_this_turn = True
    state.chain_veil_activations_total += 1
    # The Peregrine Dynamo copia a habilidade ativada da Chain Veil
    # (lendaria, nao e' comandante) -- mais 1 ativacao por PW, se vale.
    if len(state.loyalty) >= 3 and _dynamo_ready(state):
        state.mana_spent_this_turn += 1
        state.dynamo_used_turn = state.turn
        state.dynamo_copies_total += 1
        state.chain_veil_copies_this_turn += 1
    log.append({"trigger": "chain_veil_activation", "turn": state.turn})

def try_urza_saga_tick(state: GameState, log: List[Dict]):
    """Achado real: Saga real (Read ahead) 100% ausente. Capitulo I:
    scry 4 (nao modelado, sem infra de scry neste arquivo) + revela o
    topo, planeswalker vai pra mao. Capitulo II: planeswalker MV<=6 da
    mao pra campo de graca. Capitulo III: libera ativacao dupla de
    lealdade so' neste turno (via extra_pw_activation_sources()), depois
    sacrifica (regra real de Saga: 'Sacrifice after III')."""
    if "Urza Assembles the Titans" not in state.battlefield:
        return
    if state.urza_last_ticked_turn == state.turn:
        return
    state.urza_last_ticked_turn = state.turn
    # CORRIGIDO 2026-09-24 (Regra #3, conceito compartilhado "marcador"):
    # lore counter e' marcador colocado num permanente nosso -- Doubling
    # Season/Vorinclex/Innkeeper nivel 3 dobram (antes sempre +1). Com
    # Read ahead (CR 702.155a), no turno em que ENTRA so' dispara o
    # capitulo cujo numero e' EXATAMENTE o numero de marcadores (escolha
    # modelada: sempre "1", como antes -> com 1 dobrador entra com 2 e so'
    # o capitulo II dispara). Nos turnos seguintes (CR 714.2b), dispara
    # todo capitulo N com antes < N <= depois.
    entering = state.urza_chapter == 0
    n = counter_doubler_multiplier(state)
    _urza_add_lore(state, n, log, entering=entering)


def _urza_add_lore(state: GameState, n: int, log: List[Dict], entering: bool = False):
    """Poe `n` marcadores de lore (ja' dobrados) na Urza Assembles the Titans e
    dispara cada capitulo cruzado -- CR 714.2b: "{rN}" = "When one or more lore
    counters are put onto this Saga, if the number of lore counters on it was
    less than N and became at least N". Extraido de `try_urza_saga_tick`
    (2026-09-25) pra ser reusado por proliferate e Deepglow Skate, que tambem
    poem lore (antes so' o lore do main phase existia)."""
    old = state.urza_chapter
    new = old + n
    state.urza_chapter = min(new, 3)
    _counters_put(state, n, log, source="urza_lore")
    for ch in range(old + 1, min(new, 3) + 1):
        if entering and ch != new:
            continue
        if ch == 1:
            if state.library and C(state.library[0]).type == "Planeswalker":
                state.hand.append(state.library.pop(0))
                state.urza_pw_tutored_total += 1
        elif ch == 2:
            pw_in_hand = [c for c in state.hand if C(c).type == "Planeswalker" and C(c).mv <= 6]
            if pw_in_hand:
                best = max(pw_in_hand, key=lambda c: C(c).mv)
                state.hand.remove(best)
                state.battlefield.append(best)
                planeswalker_enters(state, best, log)
                state.urza_pw_cheated_total += 1
        elif ch == 3:
            state.urza_chapter_iii_this_turn = True
        log.append({"trigger": "urza_saga_chapter", "chapter": ch, "turn": state.turn})
    if new >= 3 and "Urza Assembles the Titans" in state.battlefield:
        # "Sacrifice after III" (CR 714.4, acao baseada em estado)
        state.battlefield.remove("Urza Assembles the Titans")
        state.graveyard.append("Urza Assembles the Titans")


def try_urza_extra_lore(state: GameState, n: int, log: List[Dict], source: str):
    """Proliferate (CR 701.34a: "choose any number of permanents ... that have
    a counter") e Deepglow Skate ("double the number of each kind of counter
    on any number of target permanents") alcancam a Urza Assembles the Titans
    -- achado 2026-09-25 (Regra #3, conceito "marcador em permanente"): os 9
    pontos de proliferate do arquivo so' tocavam lealdade/+1/+1/veneno. E'
    ESCOLHA do jogador (pode deixar a saga de fora). Politica: so' inclui se
    o capitulo que dispara vale agora -- II com PW de MV<=6 na mao; III so'
    antes da passada de ativacoes do MEU turno (senao o "this turn" se perde
    e a saga e' sacrificada sem uso)."""
    if "Urza Assembles the Titans" not in state.battlefield or not (1 <= state.urza_chapter < 3) or n <= 0:
        return
    old, new = state.urza_chapter, state.urza_chapter + n
    if new >= 3 and not state.pre_activation_window:
        return
    if old < 2 <= new and new < 3 and not any(C(c).type == "Planeswalker" and C(c).mv <= 6 for c in state.hand):
        return
    state.urza_extra_lore_total += 1
    log.append({"trigger": "urza_extra_lore", "source": source, "n": n, "turn": state.turn})
    _urza_add_lore(state, n, log)


def activate_unactivated_planeswalkers(state: GameState, log: List[Dict]):
    """CR 606.3: "A player may activate a loyalty ability of a permanent they
    control any time they have priority and the stack is empty during a main
    phase of their turn, but only if no player has previously activated a
    loyalty ability of that permanent that turn." CORRIGIDO 2026-09-25: a
    unica passada de ativacao (`activate_planeswalkers`) roda ANTES do loop de
    conjuracao -- PW conjurado da mao (ou posto em campo no meio do main
    phase: capitulo II da Urza por proliferate, ficha da Tamiyo CS -X,
    Entrust the Spark) so' ativava no turno SEGUINTE. Nao existe doenca de
    invocacao pra habilidade de lealdade. Ativacoes extras: Oath of
    Teferi/Urza III/Chain Veil valem pra PW que entra depois (ruling da Chain
    Veil: "it affects not only planeswalkers you control when it resolves,
    but also planeswalkers that come under your control later in the turn")."""
    extra = extra_pw_activation_sources(state)
    for pw in _activation_order(state):
        if pw in state.pw_activated_this_turn:
            continue
        state.late_pw_activations_total += 1
        for _ in range(1 + extra):
            if pw not in state.battlefield or pw not in state.loyalty:
                break
            resolve_planeswalker(state, pw, log)


def extra_pw_activation_sources(state: GameState) -> int:
    """Achado real: 3 fontes reais e distintas de ativar lealdade mais de
    1x por turno, todas aditivas (cada uma concede 'mais uma' ativacao,
    nao se sobrepoe): Oath of Teferi (estatico, sempre liga enquanto em
    campo), The Chain Veil (pago neste turno, {4},{T}) e Urza Assembles
    the Titans capitulo III (so' no turno em que resolve)."""
    extra = 0
    # CORRIGIDO 2026-09-24 (ruling oficial da Oath of Teferi: "If you
    # somehow control more than one Oath of Teferi, you won't be able to
    # activate abilities of planeswalkers you control more than twice in
    # one turn"): Oath e Urza capitulo III dizem a MESMA coisa ("twice
    # ... rather than only once") -- nao somam entre si. So' a Chain Veil
    # ("as though none of its loyalty abilities have been activated")
    # soma de verdade (rulings da Chain Veil: cada resolucao = +1).
    if state.has("Oath of Teferi") or state.urza_chapter_iii_this_turn:
        extra += 1
    if state.chain_veil_activated_this_turn:
        extra += 1
    extra += state.chain_veil_copies_this_turn  # copia da Chain Veil pela Peregrine Dynamo (+1 cada, rulings)
    return extra

def try_nesting_grounds(state: GameState, log: List[Dict]):
    """Nesting Grounds: "{1}, {T}: Move a counter from target permanent you
    control onto a second target permanent. Activate only as a sorcery."
    (achado 2026-09-24: so' o {C} existia). CR 122.5: mover = remover de um
    e POR no outro -> Doubling Season dobra o que chega e All Will Be One
    dispara. Politica: antes das ativacoes, move 1 lealdade de um PW
    "doador" pra um PW que assim alcanca o ultimate NESTE turno."""
    if "Nesting Grounds" not in state.battlefield or "Nesting Grounds" in state.tapped_lands_this_turn:
        return
    if remaining_mana(state) < 2:  # {1} de outra fonte + a propria Grounds deixa de gerar mana
        return
    mult = counter_doubler_multiplier(state)
    carth = _carth_count(state)
    targets = [pw for pw in state.loyalty if pw in ULT_COST and 0 < ULT_COST[pw] - (state.loyalty[pw] + carth) <= mult]
    if not targets:
        return
    tgt = min(targets, key=lambda pw: ULT_COST[pw] - state.loyalty[pw])
    donors = [pw for pw in state.loyalty if pw != tgt and state.loyalty[pw] >= 2]
    if not donors:
        return
    donor = max(donors, key=lambda pw: state.loyalty[pw])
    state.mana_spent_this_turn += 1
    state.tapped_lands_this_turn.add("Nesting Grounds")
    state.loyalty[donor] -= 1
    add_loyalty(state, tgt, 1, log, reason="nesting_grounds_move")
    state.nesting_moves_total += 1


STERLING_GROVE_TARGETS = ("Doubling Season", "Paradox Haze", "Oath of Teferi", "All Will Be One",
                          "Inexorable Tide", "Urza Assembles the Titans", "Innkeeper's Talent")


def try_sterling_grove_tutor(state: GameState, log: List[Dict], forced: bool = False) -> bool:
    """Sterling Grove: "{1}, Sacrifice this enchantment: Search your library
    for an enchantment card, reveal it, then shuffle and put that card on
    top." (achado 2026-09-24: so' o shroud existia). Anti-sinergia real com
    a Bridge (Regra #4): com a Bridge em campo, o upkeep revela o topo antes
    da compra e manda o encantamento pro FUNDO -- entao so' tutora sem a
    Bridge em campo. `forced`: em resposta a remocao mirando a propria
    Grove (ela morre de qualquer jeito)."""
    if "Sterling Grove" not in state.battlefield or state.bridge_in_play:
        return False
    if not forced and (state.turn < 3 or remaining_mana(state) < 1):
        return False
    tgt = next((c for c in STERLING_GROVE_TARGETS if c in state.library), None)
    if tgt is None:
        return False
    if not forced:
        state.mana_spent_this_turn += 1
    state.battlefield.remove("Sterling Grove")
    state.graveyard.append("Sterling Grove")
    state.library.remove(tgt)
    state.rng.shuffle(state.library)
    state.library.insert(0, tgt)
    state.sterling_grove_tutors_total += 1
    log.append({"trigger": "sterling_grove_tutor", "found": tgt, "turn": state.turn})
    return True


# ---------------- Candidatas de Reality Fracture (so' via swap, 2026-09-25) ----------------

def _pw_types_in_play(state: GameState) -> int:
    """X da Tam: numero de TIPOS de planeswalker (CR 205.3j) entre os PWs que
    controlo -- 4 Teferis contam 1; The Eternal Wanderer nao tem tipo."""
    return len({PW_TYPES[pw] for pw in state.loyalty if PW_TYPES.get(pw)})


def _tam_reaches_ult(state: GameState, x: int) -> bool:
    """X proliferates (x dobradores) deixam algum ultimate pagavel NESTE turno?"""
    gain = x * counter_doubler_multiplier(state)
    carth = _carth_count(state)
    for pw, loy in state.loyalty.items():
        need = ULT_COST.get(pw)
        if need is not None and loy + carth < need <= loy + carth + gain and pw not in state.pw_activated_this_turn:
            return True
    return False


def try_tam_proliferate(state: GameState, log: List[Dict], window: str):
    """Tam, the Possibility: "{W}{U}{B}{R}{G}, {T}: Proliferate X times, where X
    is the number of planeswalker types among planeswalkers you control."
    Habilidade ativada sem restricao de timing (velocidade de instantaneo),
    com {T} -> doenca de invocacao (CR 302.6). Duas janelas reais:
    - "main": comeco do main phase, ANTES da passada de lealdade -- so' se os
      X proliferates deixam um ultimate pagavel neste turno (senao a mana vai
      pro resto da mao). Fica virada ate' o meu proximo untap (nao bloqueia).
    - "round_end": end step do ultimo oponente, com a mana que sobrou do meu
      turno (`mana_held_back`, CR 500.1 -- ela seria perdida no meu untap).
      Controle "desde o comeco do meu turno mais recente" (302.6): o meu turno
      mais recente e' o anterior (`state.turn - 1` aqui, ja' que a janela roda
      no topo de `play_turn`). Tambem nao pode ter virado no main daquele turno.
    Cada copia (ficha do Oko -5) tem o proprio {T} e paga os 5 de novo (📝
    doenca de invocacao das copias segue a da carta)."""
    tam = "Tam, the Possibility"
    n = state.battlefield.count(tam)
    if not n:
        return
    entered = state.creature_cast_turn.get(tam, -99)
    if window == "main":
        if entered >= state.turn or state.tam_used_turn == state.turn:
            return
    else:
        if entered >= state.turn - 1 or state.tam_used_turn == state.turn - 1:
            return
    for _ in range(n):
        budget = remaining_mana(state) if window == "main" else state.mana_held_back
        if budget < 5 or any(color_sources(state, col) < 1 for col in "WUBRG"):
            return
        x = _pw_types_in_play(state)
        if x < 1:
            return
        if window == "main" and not _tam_reaches_ult(state, x):
            return
        if window == "main":
            state.mana_spent_this_turn += 5
            state.tam_used_turn = state.turn
            if attack_model_on(state) and (tam, None) not in state.our_tapped:
                state.our_tapped.append((tam, None))  # {T}: nao bloqueia ate' o meu untap
        else:
            state.mana_held_back -= 5
            state.tam_used_turn = state.turn - 1
        state.tam_activations_total += 1
        for _ in range(x):
            proliferate_loyalty(state, log, source="tam")
            state.tam_proliferates_total += 1
        log.append({"trigger": "tam_proliferate", "x": x, "window": window, "turn": state.turn})
        # The Peregrine Dynamo: "{1}, {T}: Copy target activated or triggered
        # ability you control from another legendary source that's not a
        # commander." A Tam e' lendaria e nao e' comandante -> a copia
        # prolifera X vezes de novo sem pagar o {W}{U}{B}{R}{G} (Regra #4:
        # interacao com carta especifica da lista). So' na janela de fim de
        # rodada: no main a Dynamo fica guardada pra copiar um ultimate.
        dyn = "The Peregrine Dynamo"
        if (window == "round_end" and dyn in state.battlefield and state.mana_held_back >= 1
                and state.dynamo_used_turn != state.turn - 1 and (dyn, None) not in state.round_end_tapped):
            state.mana_held_back -= 1
            state.dynamo_used_turn = state.turn - 1
            state.dynamo_copies_total += 1
            state.tam_dynamo_copies_total += 1
            x = _pw_types_in_play(state)
            for _ in range(x):
                proliferate_loyalty(state, log, source="dynamo_copy_tam")
                state.tam_proliferates_total += 1


def _best_pw_for_battlefield(state: GameState) -> Optional[str]:
    """PW da biblioteca pra por em campo de graca (Loyal Tutor + Bridge,
    Entrust the Spark): mesmo ranking que o gatilho da Arena Rector ja' usa
    (maior MV, depois maior lealdade inicial). Nome que ja' controlo fica de
    fora (regra de lenda, CR 704.5j, mataria um dos 2)."""
    pws = [c for c in state.library if C(c).type == "Planeswalker" and c not in state.loyalty]
    return max(pws, key=lambda c: (C(c).mv, PLANESWALKER_STARTING_LOYALTY[c])) if pws else None


def _best_pw_for_hand(state: GameState) -> Optional[str]:
    """PW da biblioteca pra comprar e conjurar: o mais caro que cabe na mana
    deste turno (terreno da mao incluso); senao o mais barato."""
    pws = [c for c in state.library if C(c).type == "Planeswalker" and c not in state.loyalty]
    if not pws:
        return None
    est = total_mana(state) + (1 if any(is_land(c) for c in state.hand) and not state.land_played else 0)
    fit = [c for c in pws if spell_cost(state, c) <= est]
    return max(fit, key=lambda c: C(c).mv) if fit else min(pws, key=lambda c: C(c).mv)


# Politica do Loyal Tutor SEM a Bridge em campo (linha "compra"): so' a partir
# deste turno e se a mao nao tem planeswalker -- antes disso, segura pra linha
# forte (Bridge em campo: o PW tutorado entra de graca no proximo upkeep).
# Medido (2026-09-25, n=1500 pareado, troca por Swan Song, turno medio do 1o
# ultimate): so' com a Bridge 9,195 < a partir do T5 9,218 < a partir do T1/T3
# 9,233 (base sem a carta 9,288) -- usar sem a Bridge cedo custa a linha forte.
# Fica como recurso de fim de jogo (Bridge que nunca veio / foi removida).
LOYAL_TUTOR_DRAW_MIN_TURN = 8


def try_loyal_tutor(state: GameState, log: List[Dict], window: str):
    """Loyal Tutor ({W}, instantaneo): "Search your library for a planeswalker
    card, reveal it, then shuffle and put that card on top."
    Linha real com a Bridge (Regra #4/#5): o gatilho da Bridge no upkeep
    ("reveal cards from the top of your library until you reveal a creature
    or planeswalker card. Put that card onto the battlefield") pega o PW do
    topo -> PW escolhido em campo de graca por {W}. Janelas:
    - "round_end": end step do ultimo oponente, com a mana que sobrou do meu
      turno (`mana_held_back`) -- de graca, ela seria perdida no meu untap;
    - "upkeep": no meu upkeep, com o gatilho da Bridge na pilha (mana deste
      turno), se nao deu na janela anterior.
    Sem a Bridge: vira "compre o PW certo" no draw step -- so' pela politica
    LOYAL_TUTOR_DRAW_MIN_TURN."""
    if "Loyal Tutor" not in state.hand:
        return
    budget = state.mana_held_back if window == "round_end" else remaining_mana(state)
    if budget < 1 or color_sources(state, "W") < 1:
        return
    if state.bridge_in_play:
        pick, line = _best_pw_for_battlefield(state), "bridge"
    else:
        if state.turn < LOYAL_TUTOR_DRAW_MIN_TURN or any(C(c).type == "Planeswalker" for c in state.hand):
            return
        pick, line = _best_pw_for_hand(state), "draw"
    if pick is None:
        return
    if window == "round_end":
        state.mana_held_back -= 1
    else:
        state.mana_spent_this_turn += 1
    state.hand.remove("Loyal Tutor")
    on_spell_cast(state, "Loyal Tutor", log)
    state.library.remove(pick)
    state.rng.shuffle(state.library)
    state.library.insert(0, pick)
    state.graveyard.append("Loyal Tutor")
    if line == "bridge":
        state.loyal_tutor_bridge_total += 1
    else:
        state.loyal_tutor_draw_total += 1
    log.append({"action": "loyal_tutor", "found": pick, "line": line, "window": window, "turn": state.turn})


def _entrust_choice(state: GameState):
    """Entrust the Spark: "You may sacrifice a planeswalker. If you do, search
    your library for a planeswalker card, put it onto the battlefield, then
    shuffle." Sem PW pra sacrificar a magia nao faz nada -- fica na mao.
    Politica: sacrifica o PW de MENOR lealdade (quase sempre um que ja' ativou
    neste turno -- a passada de lealdade vem antes das conjuracoes) e busca o
    melhor PW da biblioteca; so' vale se o buscado entra com mais lealdade do
    que o sacrificado tem agora, ou e' mais caro."""
    if not state.loyalty:
        return None
    fetch = _best_pw_for_battlefield(state)
    if fetch is None:
        return None
    sac = min(state.loyalty, key=lambda p: (state.loyalty[p], C(p).mv))
    if PLANESWALKER_STARTING_LOYALTY[fetch] * counter_doubler_multiplier(state) > state.loyalty[sac] or C(fetch).mv > C(sac).mv:
        return sac, fetch
    return None


def resolve_entrust_the_spark(state: GameState, log: List[Dict]):
    """Resolucao: sacrificio (morre -> gatilho do Carth) e busca pro campo na
    MESMA resolucao; o gatilho do Carth ("whenever a planeswalker you control
    dies") so' vai pra pilha DEPOIS -- olha as 7 do topo ja' embaralhadas."""
    choice = _entrust_choice(state)
    if choice is None:
        return
    sac, _ = choice
    mv_sac = C(sac).mv
    pending = _planeswalker_dies(state, sac, log, defer_triggers=True)
    fetch = _best_pw_for_battlefield(state)
    if fetch is not None:
        state.library.remove(fetch)
        state.rng.shuffle(state.library)
        state.battlefield.append(fetch)
        planeswalker_enters(state, fetch, log)
        state.entrust_casts_total += 1
        state.entrust_upgrade_mv_total += C(fetch).mv - mv_sac
        log.append({"action": "entrust_the_spark", "sacrificed": sac, "found": fetch, "turn": state.turn})
    for _ in range(pending):
        _carth_lion_look_at_top7(state, log, source="pw_death")


def _dynamo_ready(state: GameState) -> bool:
    """The Peregrine Dynamo: "{1}, {T}: Copy target activated or triggered
    ability you control from another legendary source that's not a
    commander." Tem haste (sem doenca), 1x por turno ({T}), precisa de {1}."""
    return ("The Peregrine Dynamo" in state.battlefield and state.dynamo_used_turn != state.turn
            and ("The Peregrine Dynamo", None) not in state.our_tapped and remaining_mana(state) >= 1)


def _copy_value(src: str, key: str) -> int:
    if (src, key) == ("Ichormoon Gauntlet", "-12"):
        return 100
    if _is_ult(src, key):
        return 90
    return {("Ugin, the Spirit Dragon", "-X"): 40, ("Tamiyo, Compleated Sage", "-X"): 35,
            ("Kaya, Intangible Slayer", "0"): 30, ("Aminatou, the Fateshifter", "-1"): 30,
            ("Elspeth, Sun's Champion", "+1"): 25, ("Vraska, Betrayal's Sting", "0"): 25,
            ("Ichormoon Gauntlet", "0"): 25, ("Kaya, Intangible Slayer", "-3"): 20,
            ("Nicol Bolas, Dragon-God", "-3"): 20, ("Vraska, Betrayal's Sting", "-2"): 20,
            ("Oko, the Ringleader", "+1"): 15, (GUFF, "-3"): 35, (DIHADA, "-3"): 30}.get((src, key), 10)


def try_dynamo_copy_activation(state: GameState, log: List[Dict]):
    """Depois das ativacoes do main phase: copia a melhor habilidade de
    lealdade ativada neste turno (todo PW nosso e' lendario). Rulings: a
    copia NAO paga o custo de novo; escolhas de resolucao sao refeitas
    (novo alvo). Achado 2026-09-24: antes era 📝 "excecao arquitetural"."""
    if not state.activations_this_turn or not _dynamo_ready(state):
        return
    pw, src, key, x = max(state.activations_this_turn, key=lambda a: _copy_value(a[1], a[2]))
    if state.has("Atraxa, Praetors' Voice") and _copy_value(src, key) < 25:
        return  # melhor guardar pro proliferate de end step da Atraxa
    state.mana_spent_this_turn += 1
    state.dynamo_used_turn = state.turn
    state.dynamo_copies_total += 1
    PW_EFFECTS[(src, key)](state, pw, log, x)
    log.append({"trigger": "peregrine_dynamo_copy", "of": f"{src}:{key}", "turn": state.turn})


def activate_planeswalkers(state: GameState, log: List[Dict]):
    # Carth the Lion: o custo extra e' [+1] de LEALDADE (ver
    # _pay_loyalty_cost), nao mana -- nada a cobrar aqui.
    extra = extra_pw_activation_sources(state)
    for pw in _activation_order(state):
        for _ in range(1 + extra):
            if pw not in state.battlefield or pw not in state.loyalty:
                break  # morreu/saiu por outro efeito nesse meio tempo
            resolve_planeswalker(state, pw, log)

def instant_speed_pw_window(state: GameState, log: List[Dict]):
    """Emblema do Teferi, Temporal Archmage: cada PW ativa 1x (2x com a
    Oath of Teferi, "twice each turn") em CADA turno de oponente. Chamado
    1x por turno de oponente (resiliencia: dentro do turno dele, antes do
    combate; modo padrao: N_OPPONENTS janelas por rodada)."""
    if not state.teferi_ta_emblem or not state.loyalty:
        return
    state.instant_pw_windows_total += 1
    state.pw_activated_this_turn = set()
    extra = 1 if state.has("Oath of Teferi") else 0
    state.instant_window = True
    try:
        for pw in list(state.loyalty.keys()):
            if pw in state.phased_out:
                continue
            for _ in range(1 + extra):
                if pw not in state.battlefield or pw not in state.loyalty:
                    break
                resolve_planeswalker(state, pw, log)
    finally:
        state.instant_window = False


# =========================================================
# TURNO
# =========================================================

def _main_phase_reserved(state: GameState) -> int:
    """Mana que o `main_phase` reserva (linha de flash da Bridge; resposta barata no modo de resiliencia). Extraida em 2026-10-07 sem mudar nada, para o payoff de landfall respeitar a mesma reserva."""
    reserved = 0
    if not state.bridge_in_play:
        enabler = choose_flash_enabler(state)
        if enabler is not None:
            reserved = FLASH_ENABLER_COST[enabler] + spell_cost(state, COMMANDER)

    # Modo de resiliencia: segura mana pra resposta mais barata na mao
    # (contramagica/protecao) quando ha' algo pra proteger.
    if state.interaction_rng is not None and (state.bridge_in_play or state.loyalty):
        costs = [_reserve_cost(state, c) for c in state.hand if c in RESPONSE_COUNTERS]
        costs += [cost for n, cost, _ in PROTECTIVE_INSTANTS if n in state.hand]
        if HEROIC_INTERVENTION[0] in state.hand:
            costs.append(HEROIC_INTERVENTION[2 - 1])
        if costs:
            reserved += min(costs)
    return reserved


def _cast_hand_spell(state: GameState, choice: str, log: List[Dict]):
    """Conjura `choice` da mao (corpo do loop generico de `main_phase`, extraido em 2026-10-07 sem mudar nada, para o payoff de landfall poder usar o MESMO caminho de cast)."""
    cost = spell_cost(state, choice)
    wiz = _wizard_used(state, choice)
    if wiz:
        state.wizard_pool -= wiz
        _cs(state, "guff_wizard_mana", wiz)
    state.tam_mana_saved_total += tam_discount(state, choice)
    state.hand.remove(choice)
    state.mana_spent_this_turn += cost

    # Achados reais 2026-09-01 (leitura linha-a-linha, "compile TUDO" -
    # a nota antiga do docstring listava estas 5 fontes de proliferate
    # como deferidas por volume; implementadas aqui reusando
    # `proliferate_loyalty()`, ja testada pro Evolution Sage/Vraska):
    # Flux Channeler/Inexorable Tide ("whenever you cast a
    # noncreature/any spell, proliferate") + Mutational
    # Advantage/Ripples of Potential (proliferate no proprio efeito ao
    # serem conjuradas). Ichormoon Gauntlet permanece fora de escopo -
    # concede uma habilidade de lealdade NOVA a cada um dos 17
    # planeswalkers (exigiria reestruturar a logica hardcoded por-PW
    # de `resolve_planeswalker()`, escopo desproporcional ao resto
    # desta rodada), ver docstring.
    # Fontes independentes (permanentes DIFERENTES) - proliferam
    # separadamente se ambas estiverem em campo, nao mutuamente exclusivas.
    on_spell_cast(state, choice, log)
    if choice in ("Mutational Advantage", "Ripples of Potential"):
        proliferate_loyalty(state, log, source=choice.lower().replace(" ", "_").replace(",", ""))

    if has_tag(choice, "removal") or has_tag(choice, "counterspell") or has_tag(choice, "wipe"):
        # Achado real: essas 11 cartas nunca contavam pra metrica de
        # interacao (Regra 1 ja corretamente nao aplica o efeito
        # destrutivo/de contramagia sem alvo/spell de oponente real,
        # mas nem o "foi conjurada" era contado, ao contrario de todos
        # os outros decks desta sessao).
        state.interaction_spells_cast_total += 1

    if choice == "Entrust the Spark":
        resolve_entrust_the_spark(state, log)
    if C(choice).type in ("Instant", "Sorcery"):
        state.graveyard.append(choice)
    else:
        state.battlefield.append(choice)
        if C(choice).type == "Creature":
            creature_enters(state, choice, log)
        elif C(choice).type != "Planeswalker":
            noncreature_etb(state, choice, log)
        if C(choice).type == "Planeswalker":
            # CORRIGIDO 2026-09-24 (achado da rodada de gaps): planeswalker
            # CONJURADO da mao entrava no campo sem lealdade nenhuma -- so'
            # os postos pela Bridge/Urza/Ugin/Tamiyo tinham. Medido antes
            # da correcao: 57% dos PWs em campo no fim da partida estavam
            # sem lealdade (nunca ativaram nada).
            planeswalker_enters(state, choice, log)
    if choice in LAND_FETCH_SPELLS:
        do_land_fetch_spell(state, choice, log)
    log.append({"action": "cast", "card": choice, "turn": state.turn})
    # CR 606.3: PW que acabou de entrar (conjurado, Entrust, capitulo II
    # por proliferate...) ativa JA' neste main phase.
    activate_unactivated_planeswalkers(state, log)

# ---------------------------------------------------------------------------
# Payoff de landfall ANTES do terreno -- correcao de 2026-10-07 (classe achada no Mothman em 2026-10-06, ordem terreno x payoff)
# ---------------------------------------------------------------------------
# Antes: `play_turn` jogava o terreno (`play_land`) ANTES de `main_phase`, entao a Evolution Sage ("Landfall - proliferate") so' entrava DEPOIS do terreno do turno e esse terreno
# nunca a disparava (nem o terreno buscado pelo Farseek/Nature's Lore/Three Visits, que e' conjurado depois). O jogador real conjura o payoff primeiro quando o mana de AGORA ja' o paga.
# Agora, com o terreno do turno ainda por jogar, conjura antes a Evolution Sage se o loop generico de `main_phase` a conjuraria com o mana de agora (mesmas travas: reserva de
# flash/resposta, remocao segurada, `can_cast`), pelo MESMO caminho de cast (`_cast_hand_spell`). A Bridge (comandante) tem prioridade: nao a deslocamos. Chave em False = ordem antiga, bit a bit.
LANDFALL_PAYOFF_FIRST = True
LANDFALL_PAYOFFS = frozenset({"Evolution Sage"})   # a unica carta com gatilho de landfall que `on_land_enters` trata


def _hoist_loses_a_play(state: GameState, choice: str) -> bool:
    """Ensaio a seco (copia profunda; `random` global restaurado) do RESTO da fase pre-combate nas duas ordens: na ANTIGA (terreno, depois o resto do turno) e na NOVA (`choice` conjurado ANTES do terreno, depois o
    mesmo resto). O payoff so' passa na frente se nada que a ordem antiga conjuraria/jogaria neste turno (inclusive o comandante) deixar de acontecer na nova: protege o comandante, as rochas de mana e qualquer jogada
    de prioridade maior que a do payoff, contando o mana de landfall que ja' esta em campo e os land drops extras (o que a formula `mana de agora + 1` nao conta)."""
    def resto(s):
        play_land(s, [])
        main_phase(s, [])
    saved = random.getstate()
    try:
        mao0 = collections.Counter(state.hand)
        antiga = copy.deepcopy(state)
        resto(antiga)
        nova = copy.deepcopy(state)
        _cast_hand_spell(nova, choice, [])
        resto(nova)
        perdeu = (mao0 - collections.Counter(antiga.hand)) - (mao0 - collections.Counter(nova.hand))
        return bool(perdeu) or (antiga.bridge_in_play and not nova.bridge_in_play)
    finally:
        random.setstate(saved)


def cast_landfall_payoffs_first(state: GameState, log: List[Dict]):
    if not LANDFALL_PAYOFF_FIRST:
        return
    for _ in range(2):
        if state.land_played or not any(is_land(c) for c in state.hand):
            return
        budget = remaining_mana(state) - _main_phase_reserved(state)
        cands = [c for c in state.hand if c in LANDFALL_PAYOFFS and can_cast(state, c) and spell_cost(state, c) <= budget
                 and not (attack_model_on(state) and _held_for_threat(c)) and not _held_for_response(state, c)]
        if not cands:
            return
        choice = min(cands, key=lambda c: spell_cost(state, c))
        if _hoist_loses_a_play(state, choice):
            return                        # o payoff antes do terreno faria o turno perder uma jogada (Bridge, rocha de mana...): fica na ordem antiga
        _cast_hand_spell(state, choice, log)
        state.payoff_first_casts += 1


def main_phase(state: GameState, log: List[Dict]):
    # Subir de nivel a Innkeeper's Talent primeiro (sorcery speed, pilha
    # vazia) - se alcancar nivel 3 neste turno, o dobro de counter so vale
    # pra gatilhos QUE AINDA VAO ACONTECER neste turno em diante (nao
    # retroage sobre o upkeep da Bridge, que ja resolveu antes do main
    # phase, mesma ordem real do jogo).
    try_level_up_innkeepers_talent(state, log)
    _notebook_draw(state)
    if state.mana_drain_pending:
        # Mana Drain: "At the beginning of your next main phase, add an
        # amount of {C} equal to that spell's mana value."
        state.mana_bonus_this_turn += state.mana_drain_pending
        state.mana_drain_pending = 0

    # Urza (se ja estava em campo de um turno anterior) e Chain Veil (pago)
    # precisam resolver ANTES da ativacao de lealdade, pra que a 2a/3a
    # ativacao por planeswalker (extra_pw_activation_sources) ja valha
    # neste mesmo turno.
    try_urza_saga_tick(state, log)
    try_chain_veil_activation(state, log)
    try_nesting_grounds(state, log)
    # Tam, the Possibility (candidata FRA): proliferar X vezes ANTES da passada
    # de lealdade, so' quando isso deixa um ultimate pagavel neste turno.
    try_tam_proliferate(state, log, window="main")

    # Ativa a habilidade de lealdade de cada planeswalker em campo primeiro
    # (velocidade de feitico, pilha vazia, mesmo momento real que um
    # jogador faria isso) - qualquer compra/mana disso alimenta o resto do
    # turno.
    activate_planeswalkers(state, log)
    try_dynamo_copy_activation(state, log)
    state.pre_activation_window = False

    # protetores primeiro (sao baratos e habilitam a Bridge)
    protection_cards = [c for c in state.hand if has_tag(c, "protection_shroud") and can_cast(state, c)]
    for c in sorted(protection_cards, key=lambda c: C(c).mv):
        state.hand.remove(c)
        state.mana_spent_this_turn += C(c).mv
        on_spell_cast(state, c, log)
        state.battlefield.append(c)
        log.append({"action": "cast", "card": c, "turn": state.turn})

    try_fabled_passage(state, log)

    # Bridge via main phase normal, se nao foi flashada nesse ciclo.
    # Sob HOLD_FOR_FLASH_POLICY, se um habilitador de flash ja esta em
    # campo, o jogador segura a Bridge de proposito (nao conjura normal
    # mesmo pagavel) e espera a janela de flash no end step alheio.
    skip_normal_cast = HOLD_FOR_FLASH_POLICY and choose_flash_enabler(state) is not None
    if not state.bridge_in_play and not skip_normal_cast and can_cast(state, COMMANDER):
        cast_bridge(state, log, via_flash=False)

    # Se ja tem habilitador de flash em campo e a Bridge ainda nao saiu,
    # o jogador segura mana de proposito pra linha de flash no end step
    # alheio (plano de jogo explicito do usuario) - nao gasta tudo no
    # resto da mao.
    reserved = _main_phase_reserved(state)

    # Modelo de combate: remocao/wipe so' sai com alvo real (criatura de
    # oponente ameacando), nunca "de graca" -- e com efeito de verdade dos 2
    # lados da mesa. Sem o modelo, o loop generico abaixo segue igual.
    if attack_model_on(state):
        _cast_defensive_spells(state, log, reserved)

    if CAND_POLICY["arena_rector_outlet_pre_hand"] and try_arena_rector_outlet(state, log, reserved):
        activate_unactivated_planeswalkers(state, log)

    # Sisay (candidata): a busca vem ANTES da mao (medido: -0,086 turno no 1o ultimate contra -0,069 com a mao primeiro,
    # e sem o custo na resiliencia); com a chave `sisay_pre_hand_all` desligada so' o alvo grande (MV >= 6) passa na frente.
    sisay_activate(state, log, reserved, min_mv=0 if CAND_POLICY["sisay_pre_hand_all"] else 6)

    # resto da mao, ordem generica por CMC crescente, respeitando a reserva
    for _ in range(40 if state.tamiyo_free_cast else 8):
        budget = remaining_mana(state) - reserved
        castables = [c for c in state.hand if not is_land(c) and c != COMMANDER and can_cast(state, c)
                     and spell_cost(state, c) <= budget
                     and not (attack_model_on(state) and _held_for_threat(c))
                     and not _held_for_response(state, c)
                     and c != "Loyal Tutor"  # instantaneo: janelas proprias (try_loyal_tutor)
                     and (c != "Entrust the Spark" or _entrust_choice(state) is not None)]
        if not castables:
            break
        castables.sort(key=lambda c: spell_cost(state, c))
        choice = castables[0]
        _cast_hand_spell(state, choice, log)
    activate_unactivated_planeswalkers(state, log)
    # Sisay: a mana que sobrou depois da mao paga a busca (qualquer alvo); o PW buscado ativa no mesmo main phase.
    if sisay_activate(state, log, reserved, min_mv=0):
        activate_unactivated_planeswalkers(state, log)
    if not CAND_POLICY["arena_rector_outlet_pre_hand"] and try_arena_rector_outlet(state, log, reserved):
        activate_unactivated_planeswalkers(state, log)

def sphinx_additional_beginning_phase(state: GameState, log: List[Dict]):
    """Sphinx of the Second Sun (oraculo real, Scryfall 2026-09-24): "At the
    beginning of each of your postcombat main phases, there is an
    additional beginning phase after this phase. (The beginning phase
    includes the untap, upkeep, and draw steps.)" Rulings oficiais: no
    untap voce desvira seus permanentes; tudo que dispara "at the beginning
    of your upkeep" dispara; voce compra no draw step; efeitos "until your
    next turn" NAO expiram (e' o mesmo turno); depois da fase adicional o
    jogo vai pro ending phase (NAO ha' outro main phase -- nada de
    feitico/lealdade depois dela).

    - Untap: terrenos/rochas desviram -> a mana volta a estar disponivel,
      mas so' pra velocidade de instantaneo (sobra como `mana_held_back`,
      ex.: flashar a Bridge no end step de um oponente). Criaturas que
      atacaram desviram e podem bloquear no turno dos oponentes.
    - Upkeep: gatilho da The Prismatic Bridge de novo. Paradox Haze NAO
      dobra este ("enchanted player's FIRST upkeep each turn").
    - Draw: compra 1.
    Planeswalker que a Bridge poe em campo aqui so' ativa no proximo turno
    (sem main phase depois)."""
    state.sphinx_extra_beginning_phases_total += 1
    _apply_pain(state)  # o que foi virado antes deste untap ja' causou dano
    _settle_treasures(state)  # Treasure gasto ate' aqui some antes do untap zerar `mana_spent_this_turn`
    # untap step
    state.mana_spent_this_turn = 0
    state.tapped_lands_this_turn = set()
    if attack_model_on(state):
        state.our_tapped = []
    # upkeep step
    try_loyal_tutor(state, log, window="upkeep")  # em resposta ao gatilho da Bridge (candidata FRA)
    if state.bridge_in_play:
        bridge_upkeep_trigger(state, log)
    # draw step
    state.draw(1)
    log.append({"trigger": "sphinx_additional_beginning_phase", "turn": state.turn})


def play_turn(state: GameState, turn: int, game_log: List[List[Dict]], skip_legacy_removal: bool = False):
    """`skip_legacy_removal`: usado SO' pelo modo de resiliencia
    (`simulate_one_with_interaction`) -- desliga `resolve_removal_round`
    (sistema ANTIGO, especifico deste deck) pra evitar empilhar com o
    novo sistema padronizado de 7 categorias (decisao do usuario,
    2026-09-20: modo de resiliencia SUBSTITUI o antigo, nao soma).
    Default `False` preserva 100% o comportamento de todo call site
    existente (`simulate_one` nunca passa este argumento)."""
    state.turn = turn
    state.land_played = False
    state.mana_spent_this_turn = 0
    state.tapped_lands_this_turn = set()
    state.chain_veil_activated_this_turn = False
    state.urza_chapter_iii_this_turn = False
    state.loyalty_activated_this_turn = False
    state.pw_activated_this_turn = set()
    state.crime_this_turn = False
    state.mana_bonus_this_turn = 0
    state.gauntlet_turn_this_turn = False
    state.activations_this_turn = []
    state.chain_veil_copies_this_turn = 0
    state.phased_out = set()  # phasing in no MEU untap (ruling da Ripples)
    state.mutational_protected = set()
    state.heroic_protected = set()
    state.bridge_uncounterable = False
    # Candidatas 2026-09-29: efeitos "until your next turn" / "until end of turn" acabam aqui.
    state.dihada_shield = None
    state.sarkhan_animated = set()
    state.stolen_power_this_turn = 0
    state.pending_phase_out = []
    state.wizard_pool = state.battlefield.count("Wizard Token")  # Wizards de turnos anteriores ja' podem virar
    log = []
    # O que estava virado no fim da rodada (end step do ultimo oponente) --
    # lido pela janela de instantaneo abaixo, que modela esse momento.
    state.round_end_tapped = set(state.our_tapped)
    if attack_model_on(state):
        # Meu untap step (CR 502.3): so' aqui desviram as criaturas que
        # atacaram no meu turno anterior -- durante os turnos dos oponentes
        # elas continuaram viradas e nao puderam bloquear.
        state.our_tapped = []
        state.new_tokens_this_turn = {}
        state.tamiyo_fr_marked = []  # +1 da Tamiyo FR vale "until your next turn"

    state.pre_activation_window = False
    # Linha de flash no end step do oponente anterior (ver docstring: modelado
    # como acontecendo ANTES da rodada de remocao deste turno, entao a Bridge
    # flashada escapa da rodada de remocao que precede seu primeiro gatilho)
    if can_flash_bridge(state):
        cast_bridge(state, log, via_flash=True)
    # Mesma janela (end step do ultimo oponente), com a mana que sobrou do meu
    # turno anterior e seria perdida no meu untap: candidatas FRA de
    # velocidade de instantaneo.
    try_loyal_tutor(state, log, window="round_end")
    try_tam_proliferate(state, log, window="round_end")
    try_sisay_round_end(state, log)
    # Do meu untap ate' a passada de lealdade: capitulo III da Urza ainda vale.
    state.pre_activation_window = True

    if not skip_legacy_removal:
        resolve_removal_round(state, log)

    _pay_pact_of_negation(state, log)   # Pact of Negation: upkeep seguinte (so' com a carta em jogo; senao nao faz nada)
    try_loyal_tutor(state, log, window="upkeep")  # em resposta ao gatilho da Bridge (candidata FRA)
    if state.bridge_in_play:
        # Paradox Haze: ruling "If two Paradox Hazes enchant the same player,
        # they'll both trigger ... two additional upkeep steps" (copia do
        # Oko -5 / Tamiyo CS -X).
        n_triggers = 1 + state.battlefield.count("Paradox Haze")
        for _ in range(n_triggers):
            bridge_upkeep_trigger(state, log)

    if state.denial_draws_pending:
        # Arcane Denial: "You draw a card at the beginning of the next turn's upkeep." (aproximado: no MEU proximo upkeep)
        n_denial = state.denial_draws_pending
        state.denial_draws_pending = 0
        state.draw(n_denial)
        state.denial_cards_drawn_total += n_denial
    state.draw(1)
    if state.teferi_sunset_emblem:
        # Ultimate de Teferi, Who Slows the Sunset: "You draw a card during
        # each opponent's draw step." Este motor so avanca os PROPRIOS
        # turnos - modelado como N_OPPONENTS compras extras por ciclo do
        # nosso turno, mesma premissa/convencao ja usada em
        # REMOVAL_CHANCE_PER_OPPONENT (ver docstring do arquivo).
        n_draw = sum(state.opp_alive) * state.teferi_sunset_emblem  # so' oponentes ainda no jogo tem draw step
        state.draw(n_draw)
        state.pw_draws_total += n_draw
    cast_landfall_payoffs_first(state, log)   # 2026-10-07: payoff de landfall antes do terreno (chave LANDFALL_PAYOFF_FIRST)
    play_land(state, log)
    main_phase(state, log)
    # Fase de combate (depois do main 1): gatilho "at the beginning of
    # combat on your turn" da Innkeeper's Talent; ataque so' no modelo de combate.
    beginning_of_combat(state, log)
    if attack_model_on(state):
        our_combat_step(state, log)

    # Main pos-combate (Regra #6: ordem real das fases). Nenhuma conjuracao
    # modelada aqui (tudo sai no main 1), mas e' o momento do gatilho do
    # Sphinx of the Second Sun -- e a fase inicial adicional vem DEPOIS
    # deste main e ANTES do end step.
    if "Sphinx of the Second Sun" in state.battlefield:
        sphinx_additional_beginning_phase(state, log)

    # End step. Retornos "at the beginning of the next end step" (Oath of
    # Teferi) resolvem primeiro -- o PW que volta ja' ganha o proliferate da
    # Atraxa (nos escolhemos a ordem dos nossos gatilhos).
    for name in state.pending_end_step_returns:
        _return_to_battlefield(state, name, log)
    state.pending_end_step_returns = []

    # Commodore Guff: "At the beginning of your end step, put a loyalty
    # counter on another target planeswalker you control." (nao ha' gatilho
    # se a Guff nao esta' em campo -- inerte na lista atual.)
    guff_end_step(state, log)

    # End step. Atraxa, Praetors' Voice: "At the beginning of your end step,
    # proliferate." Achado real 2026-09-24: nunca implementado (a carta so'
    # tinha a tag "proliferate", nenhum dispatch lia). Mesmo helper das
    # outras 6 fontes de proliferate (lealdade + +1/+1 no modelo de combate).
    if state.has("Atraxa, Praetors' Voice"):
        proliferate_loyalty(state, log, source="atraxa_end_step")
        if _dynamo_ready(state):
            # Dynamo que nao copiou nada no main phase copia o gatilho de
            # end step da Atraxa (lendaria): proliferate de novo.
            state.mana_spent_this_turn += 1
            state.dynamo_used_turn = state.turn
            state.dynamo_copies_total += 1
            proliferate_loyalty(state, log, source="dynamo_copy_atraxa")
    # Sterling Grove (tutor) no nosso end step, se a Bridge nao esta' em campo.
    try_sterling_grove_tutor(state, log)

    # Vronos +1: os PWs escolhidos saem de fase no "beginning of the next end
    # step" -- por ultimo, depois dos gatilhos de end step que os miram (Guff,
    # proliferate: permanente fora de fase nao existe pra alvo/escolha).
    vronos_phase_out_step(state, log)
    state.sarkhan_animated = set()  # "until end of turn": antes das janelas de instantaneo dos oponentes

    # The Chain Veil: "At the beginning of your end step, if you didn't
    # activate a loyalty ability of a planeswalker this turn, you lose 2
    # life." Achado real 2026-09-24: so' a 2a habilidade dela existia.
    if state.has("The Chain Veil") and not state.loyalty_activated_this_turn:
        state.life -= 2
        state.chain_veil_life_lost_total += 2

    if attack_model_on(state):
        state.pw_turns_alive_total += len(state.loyalty)
        if any(n in PILLOWFORT_CARDS for n in state.battlefield):
            state.pillowfort_turns_total += 1
            if state.pillowfort_first_turn is None:
                state.pillowfort_first_turn = state.turn

    _apply_pain(state)
    _settle_treasures(state)  # Treasure gasto no turno some (sacrificado)

    # Mana nao gasta neste turno fica destapada ate o MEU proximo untap
    # step (CR 500.1) - e a mana real disponivel pra flashar algo no end
    # step de um oponente antes do meu proximo turno.
    held = min(total_mana(state), max(0, remaining_mana(state)))
    if state.pending_end_step_land_untaps:
        # Teferi, Hero of Dominaria +1: "At the beginning of the next end
        # step, untap up to two lands." (achado 2026-09-24: nunca existia)
        lands = sum(1 for c in state.battlefield if is_land(c))
        held = min(total_mana(state), held + min(state.pending_end_step_land_untaps, lands))
        state.pending_end_step_land_untaps = 0
    if state.teferi_sunset_emblem:
        # Emblema do Teferi, Who Slows the Sunset: "Untap all permanents you
        # control during each opponent's untap step" -- no turno dos
        # oponentes toda a mana esta' de pe' (flash da Bridge, respostas).
        held = total_mana(state)
    state.mana_held_back = held

    game_log.append(log)

# =========================================================
# SIMULACAO
# =========================================================

def build_decklist(with_greater_auramancy: bool) -> str:
    if not with_greater_auramancy:
        return DECKLIST_TEXT
    # troca 1 carta de baixo synergy score/pouco impacto pela Greater Auramancy
    # (The Peregrine Dynamo - unica criatura sem nenhuma tag de sinergia)
    return DECKLIST_TEXT.replace("1 The Peregrine Dynamo\n", "1 Greater Auramancy\n")

def track_turn_progress(state: GameState, turns_played: int):
    """Chamado pelo orquestrador depois de cada turno MEU jogado."""
    if state.pw_ultimates_used_total > state._ults_seen:
        state.turns_with_ult += 1
        if state.first_ult_turn is None:
            state.first_ult_turn = turns_played
    state._ults_seen = state.pw_ultimates_used_total


def apply_swaps(decklist: str, swap) -> str:
    """`swap` = (sai, entra) ou lista de pares: troca NA MESMA LINHA da lista
    (preserva a posicao -- pareamento de seed, ver goldfish-sim-card-rules.md
    "Teste comparativo pareado"). A lista real nao muda."""
    if swap is None:
        return decklist
    pairs = [swap] if isinstance(swap[0], str) else list(swap)
    for out_card, in_card in pairs:
        assert f"1 {out_card}\n" in decklist, f"{out_card} nao esta' na lista"
        assert in_card in CARD_DB, f"{in_card} sem entrada no CARD_DB"
        assert f"1 {in_card}\n" not in decklist, f"{in_card} ja' esta' na lista"
        decklist = decklist.replace(f"1 {out_card}\n", f"1 {in_card}\n", 1)
    return decklist


def simulate_one(seed: int, turns: int, with_greater_auramancy: bool, swap=None) -> Dict:
    rng = random.Random(seed)
    decklist = apply_swaps(build_decklist(with_greater_auramancy), swap)
    deck = parse_decklist(decklist)
    assert len(deck) == 99, f"Mainboard deveria ser 99, deu {len(deck)}"
    rng.shuffle(deck)
    state = GameState(rng=rng, library=deck, with_greater_auramancy=with_greater_auramancy)

    mulligans = 0
    while True:
        state.hand = []
        state.draw(7)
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
        # pra posicoes aleatorias (dava pra "recomprar" o que foi pro fundo).
        bottoms = choose_bottom(state.hand, penalty)
        for c in bottoms:
            state.hand.remove(c)
            state.library.append(c)

    game_log = []
    t = 0
    turns_played = 0
    while turns_played < turns:
        t += 1
        play_turn(state, t, game_log)
        turns_played += 1
        track_turn_progress(state, turns_played)
        while state.extra_turns_pending > 0 and turns_played < turns:
            # Turno extra (Ichormoon Gauntlet [-12]): "take an extra turn
            # after this one" -- imediatamente apos o nosso turno, antes das
            # janelas dos oponentes (Regra #6).
            state.extra_turns_pending -= 1
            t += 1
            play_turn(state, t, game_log)
            turns_played += 1
            track_turn_progress(state, turns_played)
        for i in range(N_OPPONENTS):
            if state.opp_alive[i]:
                instant_speed_pw_window(state, game_log[-1])

    return {
        "seed": seed,
        "mulligans": mulligans,
        "bridge_cast_turn": state.bridge_cast_turn,
        "bridge_first_cast_turn": state.bridge_first_cast_turn,
        "bridge_flash_cast": state.bridge_flash_cast,
        "bridge_cast_count": state.bridge_cast_count,
        "bridge_in_play_end": state.bridge_in_play,
        "bridge_removed_count": state.bridge_removed_count,
        "bridge_triggers": state.bridge_triggers,
        "bridge_hits_creature": state.bridge_hits_creature,
        "bridge_hits_planeswalker": state.bridge_hits_planeswalker,
        "first_pw_hit_turn": state.first_pw_hit_turn,
        "bridge_no_hit": state.bridge_no_hit_empty_library,
        "protectors_removed_count": state.protectors_removed_count,
        "removal_attempts_total": state.removal_attempts_total,
        "lands_played_total": state.lands_played_total,
        "tapped_land_first_plays_total": state.tapped_land_first_plays_total,
        "tapped_land_skipped_for_play_total": state.tapped_land_skipped_for_play_total,
        "commander_land_overrides_total": state.commander_land_overrides_total,
        "pw_activations_total": state.pw_activations_total,
        "pw_draws_total": state.pw_draws_total,
        "pw_tokens_created_total": state.pw_tokens_created_total,
        "pw_life_gained_total": state.pw_life_gained_total,
        "pw_life_lost_opponent_total": state.pw_life_lost_opponent_total,
        "pw_removal_proxy_total": state.pw_removal_proxy_total,
        "pw_wipe_proxy_total": state.pw_wipe_proxy_total,
        "pw_recursion_total": state.pw_recursion_total,
        "pw_ultimates_used_total": state.pw_ultimates_used_total,
        "pw_deaths_total": state.pw_deaths_total,
        "planeswalkers_in_play_end": len(state.loyalty),
        "innkeepers_talent_in_play": "Innkeeper's Talent" in state.battlefield,
        "innkeepers_talent_level_end": state.innkeepers_talent_level,
        # Achados reais 2026-09-01 (leitura linha-a-linha completa do oraculo):
        "sphinx_extra_beginning_phases_total": state.sphinx_extra_beginning_phases_total,
        "carth_tutors_total": state.carth_tutors_total,
        # Achados reais da auditoria oraculo-por-oraculo 2026-09-13/14:
        "interaction_spells_cast_total": state.interaction_spells_cast_total,
        "chain_veil_activations_total": state.chain_veil_activations_total,
        "urza_pw_tutored_total": state.urza_pw_tutored_total,
        "urza_pw_cheated_total": state.urza_pw_cheated_total,
        "urza_chapter_end": state.urza_chapter,
        # Achados reais 2026-09-24 (rodada do modelo de combate):
        "all_will_be_one_triggers_total": state.all_will_be_one_triggers_total,
        "all_will_be_one_face_damage_total": state.all_will_be_one_face_damage_total,
        "returned_land_landfall_total": state.returned_land_landfall_total,   # correcao de 2026-10-05
        "evolution_sage_proliferates": state.evolution_sage_proliferates,
        "payoff_first_casts": state.payoff_first_casts,
        "opp_eliminated_total": state.opp_eliminated_total,
        # Rodada Reality Fracture (2026-09-25):
        "late_pw_activations_total": state.late_pw_activations_total,
        "urza_extra_lore_total": state.urza_extra_lore_total,
        "tam_activations_total": state.tam_activations_total,
        "tam_proliferates_total": state.tam_proliferates_total,
        "tam_mana_saved_total": state.tam_mana_saved_total,
        "loyal_tutor_bridge_total": state.loyal_tutor_bridge_total,
        "loyal_tutor_draw_total": state.loyal_tutor_draw_total,
        "entrust_casts_total": state.entrust_casts_total,
        "entrust_upgrade_mv_total": state.entrust_upgrade_mv_total,
        "gauntlet_extra_turns_total": state.gauntlet_extra_turns_total,
        "board_cap_hits_total": state.board_cap_hits_total,
        "first_ult_turn": state.first_ult_turn,
        "turns_with_ult": state.turns_with_ult,
        "tam_dynamo_copies_total": state.tam_dynamo_copies_total,
        # Candidatas 2026-09-29 (vazio na lista atual):
        "cand_stats": dict(state.cand_stats),
    }

def run_batch(n=2000, turns=10, with_greater_auramancy=False, seed_base=3000000, label=""):
    import statistics
    results = [simulate_one(seed_base + i, turns, with_greater_auramancy) for i in range(n)]

    bridge_turns = [r["bridge_cast_turn"] for r in results if r["bridge_cast_turn"] is not None]
    first_cast_turns = [r["bridge_first_cast_turn"] for r in results if r["bridge_first_cast_turn"] is not None]
    never = n - len(bridge_turns)
    flash_casts = sum(1 for r in results if r["bridge_flash_cast"])
    total_triggers = sum(r["bridge_triggers"] for r in results)
    total_hits_creature = sum(r["bridge_hits_creature"] for r in results)
    total_hits_pw = sum(r["bridge_hits_planeswalker"] for r in results)
    end_in_play = sum(1 for r in results if r["bridge_in_play_end"])
    avg_removed = sum(r["bridge_removed_count"] for r in results) / n
    avg_protectors_removed = sum(r["protectors_removed_count"] for r in results) / n
    avg_attempts = sum(r["removal_attempts_total"] for r in results) / n

    print(f"=== Prismatic Bridge Goldfish v1 ({label}) — n={n}, turns={turns} ===")
    print(f"Greater Auramancy no deck: {with_greater_auramancy}")
    print(f"Avg mulligans: {sum(r['mulligans'] for r in results)/n:.2f}")
    print(f"Bridge nunca conjurada em {turns} turnos: {100*never/n:.1f}%")
    if first_cast_turns:
        print(f"Turno medio da PRIMEIRA conjuracao da Bridge: {statistics.mean(first_cast_turns):.2f} | mediana: {statistics.median(first_cast_turns)}")
    if bridge_turns:
        print(f"Turno medio da ULTIMA conjuracao (inclui recasts pos-remocao, taxa de comandante +2 cada vez): {statistics.mean(bridge_turns):.2f} | mediana: {statistics.median(bridge_turns)}")
    print(f"Conjurada via flash (end step anterior): {100*flash_casts/n:.1f}% das partidas")
    print(f"Avg gatilhos de upkeep da Bridge por partida: {total_triggers/n:.2f}")
    print(f"  Acertos em criatura: {total_hits_creature} | em planeswalker: {total_hits_pw} | total: {total_hits_creature+total_hits_pw}")
    print(f"% da Bridge ainda em campo no fim da simulacao: {100*end_in_play/n:.1f}%")
    print(f"Avg vezes que a Bridge foi removida por partida: {avg_removed:.2f}")
    print(f"Avg vezes que um protetor (Sterling Grove/Greater Auramancy) foi removido: {avg_protectors_removed:.2f}")
    print(f"Avg tentativas de remocao do oponente por partida (premissa: {REMOVAL_CHANCE_PER_OPPONENT*100:.0f}%/oponente/turno, {N_OPPONENTS} oponentes): {avg_attempts:.2f}")

    pw_hit_turns = [r["first_pw_hit_turn"] for r in results if r["first_pw_hit_turn"] is not None]
    from collections import Counter
    c = Counter(pw_hit_turns)
    print(f"\n--- Bridge colocou planeswalker em jogo (1o acerto de PW via gatilho de upkeep) ---")
    for t in [6, 7, 8]:
        cum = sum(v for k, v in c.items() if k <= t)
        print(f"  Chance acumulada ate o turno {t}: {100*cum/n:.1f}%")
    never_pw = n - len(pw_hit_turns)
    print(f"  Nunca acertou planeswalker em {turns} turnos: {100*never_pw/n:.1f}%")

    # Achado real 2026-08-28 (usuario: "Preciso que os counters de lealdade
    # e ativacoes de planeswalker sejam sempre contabilizados") - antes
    # NENHUMA habilidade de planeswalker era simulada, so se a Bridge
    # acertava um. Agora os 17 planeswalkers tem lealdade real e ativam
    # uma habilidade real por turno em campo.
    print(f"\n--- Planeswalkers (lealdade + ativacoes reais, regra nova) ---")
    print(f"Avg ativacoes de habilidade de planeswalker por partida: {sum(r['pw_activations_total'] for r in results)/n:.2f}")
    print(f"Avg planeswalkers vivos no fim da simulacao: {sum(r['planeswalkers_in_play_end'] for r in results)/n:.2f}")
    print(f"Avg mortes de planeswalker (lealdade a 0) por partida: {sum(r['pw_deaths_total'] for r in results)/n:.2f}")
    print(f"Avg ultimates usados por partida: {sum(r['pw_ultimates_used_total'] for r in results)/n:.2f}")
    print(f"RECURSION (via Tamiyo, Compleated Sage -X): {sum(r['pw_recursion_total'] for r in results)/n:.2f}")
    print(f"DRAW: avg compras via planeswalker: {sum(r['pw_draws_total'] for r in results)/n:.2f}")
    print(f"Avg tokens criados via planeswalker: {sum(r['pw_tokens_created_total'] for r in results)/n:.2f}")
    print(f"Avg vida ganha via planeswalker: {sum(r['pw_life_gained_total'] for r in results)/n:.2f} | "
          f"vida perdida do oponente (proxy): {sum(r['pw_life_lost_opponent_total'] for r in results)/n:.2f}")
    print(f"INTERACTION: avg remocao proxy (Ashiok/Ugin, sem alvo real de oponente): "
          f"{sum(r['pw_removal_proxy_total'] for r in results)/n:.2f} | wipe proxy (Elspeth/Liliana ultimate): "
          f"{sum(r['pw_wipe_proxy_total'] for r in results)/n:.2f}")
    it_in_play = sum(1 for r in results if r["innkeepers_talent_in_play"])
    if it_in_play:
        it_lvl3 = sum(1 for r in results if r["innkeepers_talent_level_end"] >= 3)
        print(f"Innkeeper's Talent em campo em {100*it_in_play/n:.1f}% dos jogos, alcancou nivel 3 "
              f"(dobra TODOS os counters, inclusive lealdade de planeswalker ao entrar) em "
              f"{100*it_lvl3/n:.1f}%")
    print(f"Avg proliferates via Flux Channeler/Inexorable Tide/Mutational Advantage/Ripples of Potential "
          f"(achado 2026-09-01, implementado nesta rodada): "
          f"{sum(r['pw_activations_total'] for r in results)/n:.2f} ativacoes de PW no total (inclui esses proliferates)")
    print(f"Sphinx of the Second Sun (fase inicial adicional -- untap/upkeep com Bridge/compra -- por turno em campo): "
          f"{sum(r['sphinx_extra_beginning_phases_total'] for r in results)/n:.3f} avg | "
          f"{100*sum(1 for r in results if r['sphinx_extra_beginning_phases_total']>0)/n:.1f}% dos jogos")
    print(f"Carth the Lion (tutor de planeswalker no ETB): {sum(r['carth_tutors_total'] for r in results)/n:.2f} avg | "
          f"{100*sum(1 for r in results if r['carth_tutors_total']>0)/n:.1f}% dos jogos")
    print(f"All Will Be One (gatilhos por marcador colocado; dano no oponente = proxy): "
          f"{sum(r['all_will_be_one_triggers_total'] for r in results)/n:.2f} gatilhos avg | "
          f"{sum(r['all_will_be_one_face_damage_total'] for r in results)/n:.1f} de dano avg | "
          f"{100*sum(1 for r in results if r['all_will_be_one_triggers_total']>0)/n:.1f}% dos jogos")
    print(f"\n--- Auditoria oraculo-por-oraculo 2026-09-13/14 (achados novos) ---")
    print(f"INTERACTION (Counterspell/Mana Drain/Path/Swords/Anguished Unmaking/Damn/Void Rend/Toxic Deluge/"
          f"Blasphemous Act/Supreme Verdict/Farewell, so' contadas - Regra 1, sem efeito de bordo real): "
          f"{sum(r['interaction_spells_cast_total'] for r in results)/n:.2f} avg")
    print(f"Chain Veil ativado (dobra lealdade de TODOS os planeswalkers naquele turno): "
          f"{sum(r['chain_veil_activations_total'] for r in results)/n:.2f} avg | "
          f"{100*sum(1 for r in results if r['chain_veil_activations_total']>0)/n:.1f}% dos jogos")
    urza_cast_games = [r for r in results if r["urza_chapter_end"] >= 1]
    print(f"Urza Assembles the Titans: planeswalker tutorado (cap. I) {sum(r['urza_pw_tutored_total'] for r in results)/n:.2f} avg | "
          f"planeswalker colocado de graca (cap. II) {sum(r['urza_pw_cheated_total'] for r in results)/n:.2f} avg | "
          f"conjurada em {100*len(urza_cast_games)/n:.1f}% dos jogos, alcancou cap. III (dobra lealdade naquele "
          f"turno) em {100*sum(1 for r in urza_cast_games if r['urza_chapter_end']>=3)/len(urza_cast_games):.1f}% "
          f"desses" if urza_cast_games else "Urza Assembles the Titans: nunca conjurada nesta amostra")
    print(f"Deferido nesta rodada (nao implementado, documentado - genuinamente estrutural ou desproporcional): "
          f"estatico da Nicol Bolas ('has all loyalty abilities of all other planeswalkers' - exigiria uma "
          f"segunda camada de escolha por PW); Ichormoon Gauntlet (concede uma habilidade de lealdade NOVA a "
          f"cada um dos 17 planeswalkers - exigiria reestruturar a logica hardcoded por-PW de "
          f"resolve_planeswalker()); Arena Rector (gatilho de MORTE, nada remove nossas criaturas neste sim); "
          f"The Peregrine Dynamo (copiar gatilho entre N fontes legendarias, mesma excecao do Strionic Resonator).")
    print()
    return results

# =========================================================
# MODO OPCIONAL DE RESILIENCIA (interacao de oponente)
# =========================================================
# Porte do modo de resiliencia ja' implementado e validado no Megatron/
# Ur-Dragon/Hei Bai/Markov/Ulalek/Toph (usuario, 2026-09-20: "Repita o
# processo todo com o deck da Prismatic Bridge"). Aditivo e OPCIONAL --
# nunca chamado por `simulate_one`/`run_batch` (modo padrao), gated
# inteiramente por `state.interaction_rng`. Design final direto (mesmas 7
# categorias + as 3 rodadas de correcao de orquestracao de turno ja'
# validadas nos outros 6 decks), sem precisar reproduzir o historico.
#
# DIFERENCA REAL vs. os outros 6 decks: este arquivo JA TINHA um sistema
# de remocao de oponente proprio (`resolve_removal_round`, especifico
# pra decidir se vale Greater Auramancy -- 12%/oponente/turno, sempre
# ativo desde o turno 1, sem gates, mira so' Bridge/protetores). Por
# decisao EXPLICITA do usuario (perguntado antes de implementar, ver
# checklist-oraculo.md): o modo de resiliencia NAO empilha os 2 sistemas.
# `simulate_one_with_interaction` chama `play_turn(..., skip_legacy_
# removal=True)`, desligando o sistema antigo DENTRO do modo de
# resiliencia -- o modo PADRAO continua 100% intocado, `resolve_removal_
# round` roda exatamente como sempre rodou, respondendo a pergunta
# original do Greater Auramancy sem nenhuma mudanca.
#
# Outras diferencas estruturais reais (levadas em conta no design):
# - Planeswalkers sao rastreados em `state.loyalty` (nome -> lealdade),
#   ALEM de `state.battlefield` -- remocao/wipe precisa manter os 2
#   sincronizados. `remove_permanent` delega pra `_planeswalker_dies`
#   (mesma cascata que a lealdade chegando a 0 ja usa -- Carth the Lion
#   dispara igual, nao importa a causa da morte).
# - O comandante (The Prismatic Bridge) e' um ENCHANTMENT, nao criatura
#   -- board wipe ("destroy all creatures") nunca a alcanca por
#   definicao de tipo, so' remocao/counterspell dedicados.
# - Nenhum combate real e' modelado (sem funcao de ataque neste arquivo)
#   -- ataque de oponente aqui tambem conecta sem bloqueio, mesmo padrao
#   dos outros 6 decks.
# - `INTERACTION_ENGINE_PRIORITY` prioriza o planeswalker de MAIOR
#   lealdade em campo (motor dinamico real deste deck -- qualquer um
#   dos 17 pode estar em campo a qualquer momento, entao uma lista fixa
#   de nomes nao capturaria a ameaca real), com fallback pra uma lista
#   fixa curada de nao-planeswalkers recorrentes.
# - 📊 Nao corrigido nesta rodada (decisao documentada, nao esquecimento
#   -- mesma classe do token do Ugin no Ulalek): Arena Rector ("When
#   this creature dies, you may exile it... search for a planeswalker
#   card, put it onto the battlefield") so' importa se ELA especificamente
#   morrer -- ao contrario do bug real do Carth (ja' corrigido acima,
#   JA' alcancavel em modo padrao via lealdade chegando a 0, 1.861/3.000
#   jogos), morte de CRIATURA nomeada nunca foi possivel neste arquivo
#   antes desta rodada -- so' fica relevante especificamente quando MEU
#   novo wipe/remocao alcanca a propria Arena Rector, nao um
#   pre-requisito estrutural do port (diferente dos 2 fixes do Carth).

NUM_OPPONENTS = N_OPPONENTS  # reusa a mesma constante ja' declarada no topo do arquivo (mesa de 4, ja documentada)

INTERACTION_SETUP_TURNS = 2
# Turnos 1-2 sao sempre setup, sem chance de reacao nenhuma -- o
# oponente ainda nao tem motivo/mana pra reagir.

def interaction_chance(state: GameState) -> float:
    """Formula compartilhada de 'chance do oponente reagir esse turno' --
    identica aos outros 6 decks: escala com o impacto do meu proprio
    board (permanentes nao-terreno em campo)."""
    board_impact = sum(1 for n in state.battlefield if not is_land(n))
    return min(0.10 + 0.03 * board_impact, 0.75)

OPPONENT_ATTENTION_CHANCE = 1.0 / NUM_OPPONENTS
# Gate de "esse oponente esta' de olho em mim esse turno" (achado real
# do usuario nos outros decks, 2026-09-20: "se sempre for 3 contra 1,
# ai' nao consigo fazer nada, nunca!") -- por simetria, ha' 3 alvos
# possiveis pra atencao de qualquer oponente (eu e os outros 2 que este
# simulador nao modela), entao a chance BASE de que um turno de
# oponente qualquer seja sobre MIM e' 1/NUM_OPPONENTS, antes de
# qualquer ajuste por ameaca de board (que ja' fica dentro de
# `interaction_chance()`). Rolado 1x no INICIO de `try_smart_opponent_
# turn`, antes de qualquer categoria.

BOARD_WIPE_CHANCE_FACTOR = 0.4
GRAVEYARD_WIPE_CHANCE_FACTOR = 0.4
GRAVEYARD_SNIPE_CHANCE_FACTOR = 0.5
COUNTERSPELL_CHANCE_FACTOR = 0.5
# Mesmos fatores redutores dos outros 6 decks sobre a MESMA
# `interaction_chance()` compartilhada.

NONPLANESWALKER_ENGINE_PRIORITY = [
    "Doubling Season",
    "The Chain Veil",
    "Vorinclex, Monstrous Raider",
    "Innkeeper's Talent",
    "Deepglow Skate",
    "Carth the Lion",
    "Evolution Sage",
    "Flux Channeler",
]
# Fallback de `try_smart_opponent_removal` quando NENHUM planeswalker
# esta' em campo -- lista curada por prioridade (dobradores de
# contador/lealdade primeiro, maior multiplicador de valor do deck;
# depois ativacao extra, tutor de carta, proliferate). A propria Bridge
# fica de fora de proposito -- ja' tem categoria dedicada
# (`try_smart_opponent_counter`) e remocao nao a mata de verdade mesmo.

def try_smart_opponent_removal(state: GameState, log: List[Dict], opp_index: Optional[int] = None) -> Optional[str]:
    """Remocao 'inteligente' -- mira o planeswalker de MAIOR lealdade em
    campo (motor dinamico real deste deck), com fallback pra
    `NONPLANESWALKER_ENGINE_PRIORITY` se nenhum planeswalker estiver em
    campo. Nunca aleatorio.

    Achado real do usuario 2026-09-21: Sterling Grove/Greater Auramancy
    ('Other enchantments you control have shroud' -- confirmado via
    Scryfall, shroud de verdade, nao hexproof) blindam qualquer OUTRO
    encantamento contra remocao ALVO (nao contra wipe -- 'destroy
    all'/'exile all' nunca usa 'target', shroud nao se aplica la', ver
    `try_smart_opponent_wipe`). 2 dos 8 itens de `NONPLANESWALKER_
    ENGINE_PRIORITY` sao encantamentos de verdade (Doubling Season,
    Innkeeper's Talent) -- o sistema LEGADO (`resolve_removal_round`,
    ja' desligado no modo resiliencia) ja' respeitava isso via
    `protectors_in_play()`, redirecionando remocao pro PROTETOR primeiro
    (unico jeito de destravar o alvo real depois). Essa checagem nunca
    foi portada pra esta categoria nova -- corrigido aqui, reaproveitando
    a mesma `protectors_in_play()` de sempre. Planeswalkers nunca sao
    encantamento nesta lista (confirmado, sem hibrido), entao o ramo de
    lealdade nunca precisa de redirecionamento."""
    if state.interaction_rng is None or state.turn <= INTERACTION_SETUP_TURNS:
        return None
    # Alvos legais: Kaya, Intangible Slayer tem HEXPROOF; permanente com
    # phasing (Ripples) nao existe pra fins de alvo (achados 2026-09-24).
    legal_pws = [pw for pw in state.loyalty if pw != "Kaya, Intangible Slayer" and pw not in state.phased_out
                 and pw not in state.mutational_protected and pw not in state.heroic_protected]
    if legal_pws:
        target = max(legal_pws, key=lambda pw: state.loyalty[pw])
    else:
        target = next((n for n in NONPLANESWALKER_ENGINE_PRIORITY if n in state.battlefield
                       and n not in state.mutational_protected and n not in state.heroic_protected), None)
    if target is None:
        return None
    if C(target).type == "Enchantment":
        prot = protectors_in_play(state)
        if prot:
            target = state.interaction_rng.choice(prot)
    if state.interaction_rng.random() >= interaction_chance(state):
        return None
    # A remocao foi conjurada: ward, contramagica, protecao, Plaza, tutor da Grove.
    stopped = _ward_stops(state, target) or _try_counter(state, "removal", log, opp_index=opp_index)
    if not stopped and target in state.loyalty:
        stopped = _try_protective_instant(state, log) is not None
    if not stopped and C(target).type == "Creature":
        stopped = _try_plaza_protect(state, target)
    if not stopped and target == "Sterling Grove":
        try_sterling_grove_tutor(state, log, forced=True)  # em resposta: a Grove morre de qualquer jeito
        if "Sterling Grove" not in state.battlefield:
            stopped = True
    if not stopped and HEROIC_INTERVENTION[0] in state.hand:
        stopped = _try_heroic_intervention(state, log)   # hexproof: a remocao perde o alvo
    if stopped:
        state.opp_spells_stopped_total += 1
        return None
    remove_permanent(state, target, log, source="opponent_removal")
    state.smart_removals_total += 1
    state.smart_removal_log.append((state.turn, target))
    return target

def try_smart_opponent_discard(state: GameState, log: List[Dict]) -> Optional[str]:
    """Discard aleatorio -- mesma logica dos outros 6 decks (alvo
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

ARTIFACT_WIPE_CHANCE_FACTOR = 0.2
ENCHANTMENT_WIPE_CHANCE_FACTOR = 0.15
# Pesos relativos de cada TIPO de sweeper (criatura/artefato/
# encantamento) -- nao sao 3 chances INDEPENDENTES (achado real do
# usuario 2026-09-20, mesma correcao feita primeiro no Megatron: "Vandalblast,
# Farewell, Austere Command, etc" tem que existir, MAS "Obviamente tem
# que ter uma alternancia de remocoes, aleatoria, ate pq wipes de
# criaturas sao muito mais comuns que remocao de artefatos e
# encantamentos"). Um oponente real, num turno so', conjura NO MAXIMO 1
# sweeper -- nunca "destroy all creatures" E "destroy all artifacts" no
# mesmo turno. `try_smart_opponent_wipe` rola 1x se ALGUM wipe acontece
# (chance = soma dos 3 pesos) e SO' DEPOIS escolhe qual tipo, com
# escolha ponderada pelos mesmos 3 fatores. The Chain Veil (ja' na
# `NONPLANESWALKER_ENGINE_PRIORITY`) e' um artefato real -- um wipe de
# artefato pode alcancar o maior multiplicador de ativacao do deck de
# uma vez. IMPORTANTE: a propria The Prismatic Bridge E' Enchantment
# (confirmado via Scryfall) -- este e' o UNICO dos 3 tipos de wipe
# (criatura/artefato/encantamento) que alcanca o comandante de verdade
# neste deck. `remove_permanent` ja' trata isso corretamente (CR 903.9,
# zona de comando em vez de cemiterio) sem precisar de excecao extra
# aqui.
WIPE_TYPE_WEIGHTS = {
    "creature": BOARD_WIPE_CHANCE_FACTOR,
    "artifact": ARTIFACT_WIPE_CHANCE_FACTOR,
    "enchantment": ENCHANTMENT_WIPE_CHANCE_FACTOR,
}
TOTAL_WIPE_CHANCE_FACTOR = sum(WIPE_TYPE_WEIGHTS.values())


def try_smart_opponent_wipe(state: GameState, log: List[Dict], opp_index: Optional[int] = None) -> Optional[list]:
    """Board wipe ('destroy all creatures'/'destroy all artifacts'/
    'destroy all enchantments') -- destroi TODOS os meus permanentes do
    tipo escolhido de uma vez via `remove_permanent`. Um wipe de
    CRIATURA nunca alcanca o comandante (Enchantment) nem planeswalkers
    -- so' `C(n).type == "Creature"` de verdade. Um wipe de ARTEFATO
    tambem nunca alcanca a Bridge (ela nunca e' artefato de verdade). Um
    wipe de ENCANTAMENTO E' O UNICO dos 3 tipos que alcanca o comandante
    de verdade neste deck (CR 903.9, `remove_permanent` ja' trata isso
    corretamente -- zona de comando em vez de cemiterio, sem precisar
    de excecao extra aqui).

    Design de 2 passos (nao 3 rolagens independentes -- ver comentario
    de `WIPE_TYPE_WEIGHTS` acima): 1) rola 1x se ALGUM wipe acontece
    esse turno de oponente, chance = `interaction_chance() *
    TOTAL_WIPE_CHANCE_FACTOR`; 2) SO' se isso disparar, escolhe qual
    TIPO de sweeper via escolha ponderada (`state.interaction_rng.
    choices`) restrita aos tipos que tem pelo menos 1 alvo legal em
    campo. Criatura-artefato (The Peregrine Dynamo, Silent Arbiter) e'
    alvo do wipe de artefato tambem (tag "artifact"), e morre pela
    cascata normal de criatura (`remove_permanent`). Sem nenhum alvo
    legal de tipo nenhum, retorna None sem fazer nada."""
    if state.interaction_rng is None or state.turn <= INTERACTION_SETUP_TURNS:
        return None
    if state.interaction_rng.random() >= interaction_chance(state) * TOTAL_WIPE_CHANCE_FACTOR:
        return None
    candidates = {
        "creature": [n for n in state.battlefield if C(n).type == "Creature"],
        # Achado real 2026-09-24 (Regra #3, conceito compartilhado "o que e'
        # artefato"): The Peregrine Dynamo e' "Legendary Artifact Creature"
        # (Scryfall) mas o `CARD_DB` so' guarda 1 tipo ("Creature") -- um wipe
        # de artefato nunca a alcancava. Tag "artifact" cobre criatura-artefato.
        "artifact": [n for n in state.battlefield if C(n).type == "Artifact" or has_tag(n, "artifact")],
        "enchantment": [n for n in state.battlefield if C(n).type == "Enchantment"],
    }
    available = [t for t in candidates if candidates[t]]
    if not available:
        return None
    wipe_type = state.interaction_rng.choices(available, weights=[WIPE_TYPE_WEIGHTS[t] for t in available])[0]
    targets = candidates[wipe_type]
    # O wipe foi conjurado: contramagica se ele leva algo que importa.
    valuable = [n for n in targets if not is_token(state, n) and not has_tag(n, "ramp")]
    worth = (COMMANDER in targets) or len(set(valuable)) >= 2
    if worth and _try_counter(state, "wipe", log, opp_index=opp_index):
        state.opp_spells_stopped_total += 1
        return None
    # Indestrutivel: Plaza of Heroes (1 criatura lendaria) e Mutational
    # Advantage (tudo com marcador) -- wipe "destroy" nao os leva.
    if wipe_type in ("creature", "artifact"):
        leg = [n for n in targets if n in LEGENDARY_CARD_NAMES and C(n).type == "Creature"]
        if leg:
            best = max(leg, key=lambda n: C(n).mv)
            if _try_plaza_protect(state, best):
                targets = [n for n in targets if n != best]
    if worth and HEROIC_INTERVENTION[0] in state.hand and not state.heroic_protected:
        _try_heroic_intervention(state, log)   # indestrutivel: "destroy all" nao leva nada
    with_counters = [n for n in targets if state.creature_counters.get(n, 0) > 0 or
                     (n == "Urza Assembles the Titans" and state.urza_chapter > 0)]
    if len(with_counters) >= 2 and not state.mutational_protected:
        if "Mutational Advantage" in state.hand and _try_protective_instant(state, log) == "Mutational Advantage":
            pass
    if state.mutational_protected:
        targets = [n for n in targets if n not in state.mutational_protected]
    if state.heroic_protected:
        targets = [n for n in targets if n not in state.heroic_protected]
    if state.dihada_shield is not None or state.vronos_constructs:
        # "Destroy all ..." nao leva indestrutivel: a criatura com o +2 da
        # Dihada (ate' meu proximo turno) e os Construct do Vronos -7.
        targets = [n for n in targets if n != state.dihada_shield and n not in state.vronos_constructs]
    for n in targets:
        remove_permanent(state, n, log, source=f"opponent_{wipe_type}_wipe")
    if wipe_type == "creature" and attack_model_on(state):
        # Wipe de criatura e' SIMETRICO: limpa o campo de TODOS os
        # oponentes tambem (substitui o antigo `wiped_this_round`).
        _clear_all_opp_boards(state, how="destroy")
    if wipe_type == "creature":
        state.smart_wipes_total += 1
        state.smart_wipe_log.append((state.turn, targets))
    elif wipe_type == "artifact":
        state.smart_artifact_wipes_total += 1
        state.smart_artifact_wipe_log.append((state.turn, targets))
    else:
        state.smart_enchantment_wipes_total += 1
        state.smart_enchantment_wipe_log.append((state.turn, targets))
    return targets

def try_smart_opponent_graveyard_wipe(state: GameState, log: List[Dict]) -> Optional[list]:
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

def try_smart_opponent_graveyard_snipe(state: GameState, log: List[Dict]) -> Optional[str]:
    """Graveyard hate, modelo EXILIO DE CARTA UNICA (Scavenging
    Ooze/Cease-style) -- repetivel todo turno. Alvo SMART: maior MV
    entre criatura OU planeswalker no cemiterio -- mesmo criterio real
    que `Tamiyo, Compleated Sage -X` ja' usa pra escolher alvo de
    recursao (`by_mv`/`affordable`, qualquer permanente card, nao so'
    criatura)."""
    if state.interaction_rng is None or state.turn <= INTERACTION_SETUP_TURNS:
        return None
    candidates = [c for c in state.graveyard if C(c).type in ("Creature", "Planeswalker")]
    if not candidates:
        return None
    if state.interaction_rng.random() >= interaction_chance(state) * GRAVEYARD_SNIPE_CHANCE_FACTOR:
        return None
    target = max(candidates, key=lambda n: C(n).mv)
    state.graveyard.remove(target)
    state.smart_graveyard_snipes_total += 1
    state.smart_graveyard_snipe_log.append((state.turn, target))
    return target

def try_smart_opponent_counter(state: GameState, log: Optional[List[Dict]] = None, our_turn: bool = True) -> bool:
    """Counterspell -- so' mira a conjuracao da propria Bridge (mesma
    logica dos outros 6 decks: o motor inteiro do deck depende do
    comandante resolver). Chamada de dentro de `cast_bridge()`, nao do
    loop de `simulate_one_with_interaction` -- so' faz sentido no exato
    momento do cast, dentro do MEU turno (cobre tanto cast normal
    quanto flash)."""
    if state.interaction_rng is None or state.turn <= INTERACTION_SETUP_TURNS:
        return False
    # Teferi, Time Raveler: "Each opponent can cast spells only any time they
    # could cast a sorcery." -- nao da' pra contramagicar no NOSSO turno nem
    # no end step (flash). Delighted Halfling / Veil of Summer: a Bridge
    # "can't be countered" (achados 2026-09-24).
    if state.has("Teferi, Time Raveler") or state.bridge_uncounterable:
        return False
    if state.interaction_rng.random() >= interaction_chance(state) * COUNTERSPELL_CHANCE_FACTOR:
        return False
    # Guerra de contramagica: a nossa contramagica a deles.
    if _try_counter(state, "counter", log if log is not None else [], our_turn=our_turn):
        state.opp_spells_stopped_total += 1
        return False
    state.smart_counters_total += 1
    state.smart_counter_log.append(state.turn)
    return True

# =========================================================
# RESPOSTAS NOSSAS a magias de oponente (modo de resiliencia, 2026-09-24)
# =========================================================
# Antes desta rodada as 4 contramagicas, Mutational Advantage, Ripples of
# Potential e Veil of Summer eram 📊 ("sem magia de oponente pra
# responder") e iam pro cemiterio no nosso main phase so' pra contar. O
# modo de resiliencia TEM magias de oponente (remocao, wipe, contramagica na
# Bridge) -- entao agora elas ficam na mao e respondem. Suposicao
# documentada: o MV da magia contramagicada (so' importa pro Mana Drain) e'
# 2 pra remocao/contramagica e 4 pra wipe.
RESPONSE_COUNTERS = {  # nome -> (custo, simbolos coloridos)
    "Swan Song": (1, {"U": 1}),       # "Counter target enchantment, instant, or sorcery spell. Its controller creates a 2/2 blue Bird ... flying."
    "Mana Drain": (2, {"U": 2}),      # "Counter target spell. At the beginning of your next main phase, add {C} equal to that spell's mana value."
    "Counterspell": (2, {"U": 2}),    # "Counter target spell."
    "Dovin's Veto": (2, {"W": 1, "U": 1}),  # "This spell can't be countered. Counter target noncreature spell."
    # Candidatas a substituir a Mana Drain (2026-12-16); so' entram na mao via `swap`.
    "Arcane Denial": (2, {"U": 1}),                # {1}{U}: "Counter target spell. Its controller may draw up to two cards at the beginning of the next turn's upkeep. You draw a card at the beginning of the next turn's upkeep."
    "An Offer You Can't Refuse": (1, {"U": 1}),    # {U}: "Counter target noncreature spell. Its controller creates two Treasure tokens."
    "Negate": (2, {"U": 1}),                       # {1}{U}: "Counter target noncreature spell."
    "Disallow": (3, {"U": 2}),                     # {1}{U}{U}: "Counter target spell, activated ability, or triggered ability." (so' magias: habilidade de oponente nao e' modelada)
    "Force of Negation": (3, {"U": 2}),            # {1}{U}{U}: "If it's not your turn, you may exile a blue card from your hand rather than pay this spell's mana cost. Counter target noncreature spell."
    "Counterflux": (3, {"U": 2, "R": 1}),          # {U}{U}{R}: "This spell can't be countered. Counter target spell you don't control." (overload nao muda nada contra 1 magia)
    "Pact of Negation": (0, {}),                   # {0}: "Counter target spell. At the beginning of your next upkeep, pay {3}{U}{U}. If you don't, you lose the game."
}
ASSUMED_OPP_SPELL_MV = {"removal": 2, "wipe": 4, "counter": 2}
PROTECTIVE_INSTANTS = (("Ripples of Potential", 2, {"U": 1}), ("Mutational Advantage", 3, {"G": 1, "U": 1}))
HEROIC_INTERVENTION = ("Heroic Intervention", 2, {"G": 1})   # {1}{G}: "Permanents you control gain hexproof and indestructible until end of turn."
HELD_RESPONSES = set(RESPONSE_COUNTERS) | {"Ripples of Potential", "Mutational Advantage", "Veil of Summer", HEROIC_INTERVENTION[0]}
# Ordem de tentativa: as 4 contramagicas da lista atual primeiro (identica ao codigo anterior), depois as candidatas.
COUNTER_ORDER = ("Swan Song", "Mana Drain", "Counterspell", "Dovin's Veto",
                 "An Offer You Can't Refuse", "Negate", "Arcane Denial", "Disallow", "Force of Negation", "Counterflux",
                 "Pact of Negation")
FORCE_OF_NEGATION_PITCH = True   # sensibilidade: False = so' paga mana
PACT_MIN_MANA_SOURCES = 5        # politica minha: so' conjura o Pact com mana pra pagar {3}{U}{U} no upkeep seguinte


def _held_for_response(state: GameState, card: str) -> bool:
    return state.interaction_rng is not None and card in HELD_RESPONSES


def _response_mana(state: GameState, our_turn: bool) -> int:
    return remaining_mana(state) if our_turn else state.mana_held_back


def _pay_response(state: GameState, cost: int, our_turn: bool):
    if our_turn:
        state.mana_spent_this_turn += cost
    else:
        state.mana_held_back -= cost


def _cast_response(state: GameState, name: str, cost: int, our_turn: bool, log: List[Dict]):
    state.hand.remove(name)
    _pay_response(state, cost, our_turn)
    state.interaction_spells_cast_total += 1
    on_spell_cast(state, name, log)
    state.graveyard.append(name)


def _force_pitch_card(state: GameState) -> Optional[str]:
    """Force of Negation: "exile a blue card from your hand". Escolha MINHA (declarada): a carta azul de menor MV
    que nao e' terreno, planeswalker nem resposta segurada (contramagica/protecao ainda util)."""
    cands = [c for c in state.hand if c != "Force of Negation" and "U" in C(c).colors and not is_land(c)
             and C(c).type != "Planeswalker" and c not in HELD_RESPONSES]
    return min(cands, key=lambda c: (C(c).mv, c)) if cands else None


def _reserve_cost(state: GameState, name: str) -> int:
    """Mana que `_main_phase_reserved` segura para a resposta `name`. Force of Negation com carta pra exilar nao precisa de mana."""
    if name == "Force of Negation" and FORCE_OF_NEGATION_PITCH and _force_pitch_card(state) is not None:
        return 0
    return RESPONSE_COUNTERS[name][0]


def _pact_safe(state: GameState) -> bool:
    return total_mana(state) >= PACT_MIN_MANA_SOURCES and color_sources(state, "U") >= 2


def _pay_pact_of_negation(state: GameState, log: List[Dict]):
    """Pact of Negation: "At the beginning of your next upkeep, pay {3}{U}{U}. If you don't, you lose the game." """
    if not state.pact_due:
        return
    state.pact_due -= 1
    if remaining_mana(state) >= 5 and color_sources(state, "U") >= 2:
        state.mana_spent_this_turn += 5
        state.pact_paid_total += 1
        log.append({"trigger": "pact_paid", "turn": state.turn})
    else:
        state.pact_losses_total += 1
        if state.died_turn is None:
            state.died_turn = state.turn
        log.append({"trigger": "pact_lost_the_game", "turn": state.turn})


def _try_counter(state: GameState, kind: str, log: List[Dict], opp_index: Optional[int] = None,
                 our_turn: bool = False) -> bool:
    """Contramagica a magia do oponente com a mais barata disponivel."""
    mana = _response_mana(state, our_turn)
    for name in COUNTER_ORDER:
        if name not in state.hand:
            continue
        cost, colors = RESPONSE_COUNTERS[name]
        cost = _adjust_cost(state, name, cost, colors)
        pitch = None
        if cost > mana or not all(color_sources(state, c) >= k for c, k in colors.items()):
            if name == "Force of Negation" and FORCE_OF_NEGATION_PITCH and not our_turn:
                pitch = _force_pitch_card(state)
                if pitch is None:
                    continue
                cost = 0
            else:
                continue
        if name == "Pact of Negation" and not _pact_safe(state):
            continue
        if pitch is not None:
            state.hand.remove(pitch)          # exilada (nao vai pro cemiterio)
            state.force_pitched_total += 1
        _cast_response(state, name, cost, our_turn, log)
        _crime(state)
        state.our_counters_cast_total += 1
        if name == "Swan Song" and attack_model_on(state) and opp_index is not None:
            state.opp_boards[opp_index].append(_new_opp_creature(2, 2, flying=True, haste=False, token=True))
        if name == "Mana Drain":
            state.mana_drain_pending += ASSUMED_OPP_SPELL_MV[kind]
        if name == "Arcane Denial":
            state.denial_draws_pending += 1
            state.opp_cards_gifted_total += 2
        if name == "An Offer You Can't Refuse":
            state.opp_treasures_gifted_total += 2
        if name == "Pact of Negation":
            state.pact_due += 1
        log.append({"trigger": "we_countered", "with": name, "kind": kind, "turn": state.turn})
        return True
    return False


def _try_heroic_intervention(state: GameState, log: List[Dict], our_turn: bool = False) -> bool:
    """Heroic Intervention ({1}{G}): "Permanents you control gain hexproof and indestructible until end of turn."
    Protege contra remocao com alvo e "destroy all"; NAO impede dano de combate em planeswalker (nao e' prevencao)."""
    name, cost0, colors = HEROIC_INTERVENTION
    if name not in state.hand:
        return False
    cost = _adjust_cost(state, name, cost0, colors)
    if cost > _response_mana(state, our_turn) or not all(color_sources(state, c) >= k for c, k in colors.items()):
        return False
    _cast_response(state, name, cost, our_turn, log)
    state.protective_instants_total += 1
    state.heroic_saves_total += 1
    state.heroic_protected = set(state.loyalty) | set(state.battlefield)
    return True


def _try_protective_instant(state: GameState, log: List[Dict], our_turn: bool = False) -> Optional[str]:
    """Ripples of Potential ("Proliferate, then choose any number of
    permanents you control that had a counter put on them this way. Those
    permanents phase out.") ou Mutational Advantage ("Permanents you control
    with counters on them gain hexproof and indestructible until end of
    turn. Prevent all damage that would be dealt to those permanents this
    turn. Proliferate.") em resposta -- protegem os PWs (todos tem marcador)."""
    mana = _response_mana(state, our_turn)
    for name, cost, colors in PROTECTIVE_INSTANTS:
        if name not in state.hand:
            continue
        cost = _adjust_cost(state, name, cost, colors)
        if cost > mana or not all(color_sources(state, c) >= k for c, k in colors.items()):
            continue
        _cast_response(state, name, cost, our_turn, log)
        state.protective_instants_total += 1
        if name == "Ripples of Potential":
            proliferate_loyalty(state, log, source="ripples_response")
            state.phased_out |= set(state.loyalty)
        else:
            state.mutational_protected = set(state.loyalty) | {
                v[0] for v in _our_creature_instances(state) if _ctr(state, v) > 0}
            if "Urza Assembles the Titans" in state.battlefield:
                state.mutational_protected.add("Urza Assembles the Titans")
            proliferate_loyalty(state, log, source="mutational_response")
        return name
    return None


def _try_plaza_protect(state: GameState, creature: str, our_turn: bool = False) -> bool:
    """Plaza of Heroes: "{3}, {T}, Exile this land: Target legendary creature
    gains hexproof and indestructible until end of turn." A propria Plaza
    vira no custo (a mana dela nao conta pros {3})."""
    if "Plaza of Heroes" not in state.battlefield or creature not in LEGENDARY_CARD_NAMES:
        return False
    if C(creature).type != "Creature" or _response_mana(state, our_turn) < 4:
        return False
    _pay_response(state, 4, our_turn)
    state.battlefield.remove("Plaza of Heroes")
    state.plaza_saves_total += 1
    return True


def _ward_stops(state: GameState, target: str) -> bool:
    """Innkeeper's Talent nivel 2+: "Permanents you control with counters on
    them have ward {1}." Suposicao documentada: o oponente paga o {1} a
    partir do T4 (mana sobrando depois da remocao); antes disso, a remocao e'
    contramagicada pelo ward."""
    if "Innkeeper's Talent" not in state.battlefield or state.innkeepers_talent_level < 2:
        return False
    has_counters = target in state.loyalty or state.creature_counters.get(target, 0) > 0
    if has_counters and state.turn < 4:
        state.ward_stops_total += 1
        return True
    return False


# =========================================================
# MODELO DE COMBATE -- ataque de oponente a planeswalkers (2026-09-24)
# =========================================================
# Pedido do usuario: "Conseguimos implementar no goldfish um simulador de
# ataque aos PW?" (aprovado com 3 perfis de mesa; a mesa real dele e'
# "Misto, um pouco de cada, simulando diferentes decks de forma aleatoria").
#
# Antes disto, o unico ataque do modo de resiliencia era 1 ficha generica
# de 1-3 de poder que SEMPRE acertava a vida, nunca um planeswalker, e
# ninguem bloqueava -- entao nenhuma carta de pillowfort (Silent Arbiter,
# Dueling Grounds, Sphere of Safety, Ghostly Prison) tinha como ser avaliada.
#
# SUPOSICOES (documentadas, nao dados reais -- ler os resultados como
# comparacao RELATIVA entre variantes do deck nas mesmas seeds):
# - Cada um dos 3 oponentes tem um arquetipo: "go_wide" (1-3 criaturas
#   1/1-2/2 por turno a partir do T2, ate 15), "voltron" (comandante 3/3 com
#   atropelar a partir do T3, +1..3/+1..3 por turno ate 20, volta 1 turno
#   depois de removido com metade do bonus de equipamento; ate 2 criaturas
#   2/2 de apoio) ou "low" (30%/turno de uma 3/3 ou 4/4 a partir do T3, ate
#   3). Perfil "mixed" sorteia o arquetipo de cada oponente por partida.
# - O campo do oponente cresce TODO turno dele; ele so' ataca voce/seus PWs
#   no turno em que passa no gate de atencao ja' existente (1/3).
# - Alvo: os atacantes vao, do maior pro menor, pro planeswalker de MAIOR
#   lealdade ate somar poder pra mata-lo; depois o proximo PW; sobra vai na
#   sua vida.
# - Imposto (Sphere of Safety/Ghostly Prison): o oponente usa ate metade da
#   mana dele (turno, max 10) pra pagar; quem nao e' pago nao ataca voce --
#   na Ghostly Prison o atacante de vida nao pago e' redirecionado pro seu
#   planeswalker (ruling oficial: a Prison nao protege planeswalker).
# - Nossas remocoes/wipes, que antes eram so' contadas, agora tem efeito
#   real nos 2 lados da mesa -- e so' saem com alvo (ameaca real).
# - Instantaneas sao usadas na velocidade de feitico, no meu turno
#   (simplificacao: sem janela de resposta no turno do oponente).
ATTACK_PROFILES = ("mixed", "go_wide", "voltron", "low")
PILLOWFORT_CARDS = ("Silent Arbiter", "Dueling Grounds", "Sphere of Safety", "Ghostly Prison")
OPP_ARCHETYPES = ("go_wide", "voltron", "low")
TAX_BUDGET_FRACTION = 0.5
THREAT_POWER = 3
SPOT_REMOVAL_MIN_POWER = 4
WIPE_MIN_OPP_POWER = 8
GO_WIDE_CAP = 15
LOW_CAP = 3
VOLTRON_BASE = 3
VOLTRON_CAP = 20
SPOT_REMOVAL_SPELLS = {  # nome -> (custo, simbolos coloridos {cor: qtd}, como remove) -- custo real, Scryfall
    "Swords to Plowshares": (1, {"W": 1}, "exile"),            # {W}
    "Path to Exile": (1, {"W": 1}, "exile"),                   # {W}
    "Damn": (2, {"B": 2}, "destroy"),                          # {B}{B} (modo normal, alvo unico)
    "Anguished Unmaking": (3, {"W": 1, "B": 1}, "exile"),      # {1}{W}{B}, "You lose 3 life."
    "Void Rend": (3, {"W": 1, "U": 1, "B": 1}, "destroy"),     # {W}{U}{B}
}
WIPE_SPELL_NAMES = ("Toxic Deluge", "Damn", "Supreme Verdict", "Blasphemous Act", "Farewell")


def attack_model_on(state: GameState) -> bool:
    return state.attack_profile is not None


def _attack_limit_one(state: GameState) -> bool:
    return any(has_tag(n, "attack_limit_one") for n in state.battlefield)


def _held_for_threat(card: str) -> bool:
    """Remocao/wipe (so' as magicas -- planeswalkers com tag removal/wipe
    continuam sendo conjurados normalmente) ficam na mao ate existir alvo."""
    return C(card).type in ("Instant", "Sorcery") and (has_tag(card, "removal") or has_tag(card, "wipe"))


# ---------------- criaturas do nosso lado ----------------

def _our_creature_instances(state: GameState) -> List[tuple]:
    """Uma entrada por criatura nossa em campo: (nome, indice) pra ficha
    (varias com o mesmo nome) ou (nome, None) pra carta nomeada."""
    inst = []
    seen = set()
    for name in state.battlefield:
        if C(name).type != "Creature" or name in seen:
            continue
        seen.add(name)
        n = state.battlefield.count(name)
        if _indexed(state, name):
            lst = state.token_counters.setdefault(name, [])
            while len(lst) < n:
                lst.append(0)
            del lst[n:]
            inst.extend((name, i) for i in range(n))
        else:
            inst.append((name, None))
    return inst


def _indexed(state: GameState, name: str) -> bool:
    """Ficha, ou carta nomeada que ganhou ficha-copia de si mesma (Oko -5):
    varias instancias com o mesmo nome -> indice por instancia."""
    return "Token" in name or name in state.token_counters


def _ctr(state: GameState, inst: tuple) -> int:
    name, i = inst
    if i is None:
        return state.creature_counters.get(name, 0)
    lst = state.token_counters.get(name, [])
    return lst[i] if i < len(lst) else 0


def _add_ctr(state: GameState, inst: tuple, n: int):
    name, i = inst
    if i is None:
        state.creature_counters[name] = state.creature_counters.get(name, 0) + n
    else:
        state.token_counters[name][i] += n
    _counters_put(state, n, [], source="plus1_counter")


def _pt(state: GameState, inst: tuple):
    p, t, kw = CREATURE_STATS[inst[0]]
    if inst[0] == SISAY:
        p = t = 2 + _sisay_bonus(state)   # "+1/+1 for each color among other legendary permanents you control"
    c = _ctr(state, inst)
    bonus = 2 * state.elspeth_emblem
    kw = set(kw) | ({"flying"} if state.elspeth_emblem else set())
    if inst[0] == state.dihada_shield:
        kw |= {"vigilance", "lifelink", "indestructible"}  # Dihada +2, ate' meu proximo turno
    return p + c + bonus, t + c + bonus, kw


def _is_sick(state: GameState, inst: tuple) -> bool:
    name, i = inst
    if "haste" in CREATURE_STATS[name][2]:
        return False
    if i is None:
        return state.creature_cast_turn.get(name, -1) >= state.turn
    new = state.new_tokens_this_turn.get(name, 0)
    if i >= len(state.token_counters.get(name, [])) - new:
        return True
    # carta original (indice 0 de uma criatura nomeada copiada) que entrou neste turno
    return "Token" not in name and i == 0 and state.creature_cast_turn.get(name, -1) >= state.turn


def _blocker_value(state: GameState, inst: tuple):
    """Menor = mais descartavel (bloqueia/chumpa primeiro)."""
    p, t, _ = _pt(state, inst)
    return (0 if "Token" in inst[0] else C(inst[0]).mv, p + t)


def _proliferate_creature_counters(state: GameState):
    mult = counter_doubler_multiplier(state)
    for inst in _our_creature_instances(state):
        if _ctr(state, inst) > 0:
            _add_ctr(state, inst, mult)


def _double_creature_counters(state: GameState):
    """Deepglow Skate ETB: 'double the number of each kind of counter on
    any number of target permanents' -- tambem as +1/+1 das criaturas."""
    mult = counter_doubler_multiplier(state)
    for inst in _our_creature_instances(state):
        c = _ctr(state, inst)
        if c > 0:
            _add_ctr(state, inst, c * mult)


def _shift_instances(lst: List[tuple], inst: tuple) -> List[tuple]:
    """Tira `inst` de uma lista de instancias e reindexa as fichas de mesmo
    nome que estavam depois dela (o indice e' a posicao na lista de
    marcadores daquela ficha)."""
    name, i = inst
    out = []
    for (n, j) in lst:
        if n == name:
            if j == i:
                continue
            if i is not None and j is not None and j > i:
                j -= 1
        out.append((n, j))
    return out


def _remove_our_instance(state: GameState, inst: tuple):
    name, i = inst
    state.battlefield.remove(name)
    if i is None:
        state.creature_counters.pop(name, None)
    else:
        lst = state.token_counters.get(name, [])
        if i < len(lst):
            lst.pop(i)
    state.our_tapped = _shift_instances(state.our_tapped, inst)
    state.tamiyo_fr_marked = _shift_instances(state.tamiyo_fr_marked, inst)


def _our_creature_leaves(state: GameState, name: str, log: List[Dict], exiled: bool = False,
                         source: str = "", inst: Optional[tuple] = None):
    """Cascata unica de 'uma criatura nossa sai de campo' (combate, nossos
    wipes, remocao/wipe de oponente). Morrer (nao exilio) dispara:
    - Liliana, Dreadhorde General: 'Whenever a creature you control dies,
      draw a card.' (fichas tambem morrem)
    - Arena Rector: 'When this creature dies, you may exile it. If you do,
      search your library for a planeswalker card, put it onto the
      battlefield, then shuffle.'"""
    if name not in state.battlefield:
        return
    if inst is None:
        if _indexed(state, name):
            lst = state.token_counters.get(name) or [0]
            inst = (name, lst.index(min(lst)))
        else:
            inst = (name, None)
    _remove_our_instance(state, inst)
    was_card = False
    if not exiled:
        was_card = _leave_to_graveyard(state, name)
    elif state.token_copies.get(name, 0) > 0:
        state.token_copies[name] -= 1
    log.append({"trigger": "our_creature_leaves", "card": name, "exiled": exiled, "source": source, "turn": state.turn})
    if exiled:
        return
    if "Liliana, Dreadhorde General" in state.loyalty:
        state.draw(1)
        state.pw_draws_total += 1
        state.liliana_static_draws_total += 1
    if name == "Arena Rector" and was_card:
        # ficha-copia morta deixa de existir -- "you may exile it. If you
        # do" nao tem o que exilar, entao nao busca.
        pws = [c for c in state.library if C(c).type == "Planeswalker"]
        if pws:
            if "Arena Rector" in state.graveyard:
                state.graveyard.remove("Arena Rector")  # "you may exile it"
            best = max(pws, key=lambda c: (C(c).mv, PLANESWALKER_STARTING_LOYALTY[c]))
            state.library.remove(best)
            state.rng.shuffle(state.library)
            state.battlefield.append(best)
            planeswalker_enters(state, best, log)
            state.arena_rector_triggers_total += 1
            log.append({"trigger": "arena_rector_dies", "found": best, "turn": state.turn})


# ---------------- campo dos oponentes ----------------

def _new_opp_creature(p: int, t: int, flying: bool, haste: bool, trample: bool = False,
                      cmd: bool = False, token: bool = False, mv: int = 0) -> dict:
    # `mv` so' e' lido pelo -X do Ugin (ficha = 0; carta = suposicao
    # documentada: comandante voltron 3, apoio 2/2 = 2, 3/3 = 3, 4/4 = 4).
    return {"p": p, "t": t, "flying": flying, "trample": trample, "cmd": cmd, "token": token,
            "sick": not haste, "frozen": 0, "frozen_now": False, "mv": 0 if token else mv}


def _opp_threats(state: GameState) -> List[tuple]:
    """(indice do oponente, criatura) que podem atacar no proximo turno do
    dono (congeladas nao contam)."""
    return [(i, c) for i, b in enumerate(state.opp_boards) for c in b if c["frozen"] == 0]


def _biggest_threat(state: GameState, max_toughness: Optional[int] = None):
    cands = [(i, c) for i, c in _opp_threats(state) if max_toughness is None or c["t"] <= max_toughness]
    if not cands:
        return None, None
    return max(cands, key=lambda ic: (ic[1]["p"], ic[1]["trample"], ic[1]["flying"]))


def _opp_remove_creature(state: GameState, i: int, c: dict, how: str = "destroy", cooldown: int = 1):
    b = state.opp_boards[i]
    for k, x in enumerate(b):
        if x is c:
            del b[k]
            break
    else:
        return
    state.opp_creatures_killed_total += 1
    if c["cmd"]:
        # Comandante volta pra zona de comando (CR 903.9); recasta depois,
        # perdendo as auras (sobra metade do bonus -- equipamento fica).
        state.opp_cmd_cooldown[i] = cooldown
        state.opp_cmd_bonus[i] = max(0, (c["p"] - VOLTRON_BASE) // 2)


def _clear_all_opp_boards(state: GameState, how: str = "destroy", max_toughness: Optional[int] = None,
                          min_power: Optional[int] = None):
    for i, b in enumerate(state.opp_boards):
        for c in list(b):
            if max_toughness is not None and c["t"] > max_toughness:
                continue
            if min_power is not None and c["p"] < min_power:
                continue
            _opp_remove_creature(state, i, c, how=how)


def _freeze_biggest_threats(state: GameState, n: int, log: List[Dict], source: str = ""):
    """'Tap ... It doesn't untap during its controller's next untap step' --
    a criatura nao ataca no proximo turno do dono."""
    for _ in range(n):
        i, c = _biggest_threat(state)
        if c is None:
            return
        _crime(state)
        c["frozen"] = 1
        log.append({"trigger": "opp_creature_frozen", "power": c["p"], "source": source, "turn": state.turn})


def _bounce_biggest_threat(state: GameState, log: List[Dict], source: str = ""):
    i, c = _biggest_threat(state)
    if c is None:
        return
    _bounce_creature(state, i, c, log, source=source)


def _ugin_ping(state: GameState, log: List[Dict]):
    i, c = _biggest_threat(state, max_toughness=3)
    if c is not None:
        _opp_remove_creature(state, i, c, how="destroy")
        log.append({"trigger": "ugin_ping_kill", "power": c["p"], "turn": state.turn})


def _teferi_hero_emblem_trigger(state: GameState):
    """Emblema do Teferi, Hero of Dominaria: 'Whenever you draw a card,
    exile target permanent an opponent controls.' Unico permanente de
    oponente rastreado = criatura; exila a de maior poder (qualquer uma,
    inclusive congelada)."""
    cands = [(i, c) for i, b in enumerate(state.opp_boards) for c in b]
    if not cands:
        return
    i, c = max(cands, key=lambda ic: (ic[1]["p"], ic[1]["cmd"]))
    _crime(state)
    _opp_remove_creature(state, i, c, how="exile")
    state.teferi_emblem_exiles_total += 1


def _ugin_minus_x_choice(state: GameState, loy: int) -> Optional[int]:
    """Ugin '-X: Exile each permanent with mana value X or less that's one
    or more colors.' SIMETRICO: pega nossas fichas (todas coloridas, MV 0)
    e qualquer permanente colorido nosso de MV <= X. Terreno e artefato
    incolor nao sao afetados. Escolhe o X (< lealdade) que exila mais poder
    de oponente SEM exilar nenhum permanente nosso que nao seja ficha, e so'
    se isso compensar (mesmo limiar dos nossos wipes)."""
    ours_nontoken = [n for n in set(state.battlefield)
                     if "Token" not in n and permanent_colors(n)]
    our_token_power = sum(_pt(state, x)[0] for x in _our_creature_instances(state) if "Token" in x[0])
    best, best_power = None, 0
    for x in range(0, loy):
        if any(C(n).mv <= x for n in ours_nontoken):
            break
        opp_power = sum(c["p"] for b in state.opp_boards for c in b if c["mv"] <= x)
        if opp_power > best_power:
            best, best_power = x, opp_power
    if best is None or best_power < WIPE_MIN_OPP_POWER or best_power < 2 * our_token_power:
        return None
    return best


def _ugin_minus_x(state: GameState, x: int, log: List[Dict]):
    for j, b in enumerate(state.opp_boards):
        for c in list(b):
            if c["mv"] <= x:
                _opp_remove_creature(state, j, c, how="exile")
    for inst in sorted([i for i in _our_creature_instances(state) if "Token" in i[0]],
                       key=lambda v: (v[0], -v[1])):
        _our_creature_leaves(state, inst[0], log, exiled=True, source="ugin_minus_x", inst=inst)
    state.ugin_minus_x_total += 1


def _develop_opponent_board(state: GameState, i: int):
    arch = state.opp_archetypes[i]
    rng = state.interaction_rng
    t = state.turn
    b = state.opp_boards[i]
    if arch == "go_wide":
        if t >= 2:
            for _ in range(rng.randint(1, 3)):
                if len(b) >= GO_WIDE_CAP:
                    break
                size = 1 if rng.random() < 0.6 else 2
                b.append(_new_opp_creature(size, size, flying=rng.random() < 0.15,
                                           haste=rng.random() < 0.10, token=True))
    elif arch == "voltron":
        cmd = next((c for c in b if c["cmd"]), None)
        if cmd is not None:
            grow = rng.randint(1, 3)
            cmd["p"] = min(VOLTRON_CAP, cmd["p"] + grow)
            cmd["t"] = min(VOLTRON_CAP, cmd["t"] + grow)
        elif state.opp_cmd_cooldown[i] > 0:
            state.opp_cmd_cooldown[i] -= 1
        elif t >= 3:
            base = VOLTRON_BASE + state.opp_cmd_bonus[i]
            b.append(_new_opp_creature(base, base, flying=rng.random() < 0.35,
                                       haste=rng.random() < 0.15, trample=True, cmd=True, mv=3))
        if t >= 2 and sum(1 for c in b if not c["cmd"]) < 2 and rng.random() < 0.25:
            b.append(_new_opp_creature(2, 2, flying=False, haste=False, mv=2))
    else:  # "low"
        if t >= 3 and len(b) < LOW_CAP and rng.random() < 0.30:
            size = rng.choice((3, 4))
            b.append(_new_opp_creature(size, size, flying=rng.random() < 0.25, haste=rng.random() < 0.05, mv=size))


def _opp_turn_start(state: GameState, i: int):
    """Untap do oponente i (so' as criaturas DELE): perde a doenca de
    invocacao; a congelada ('doesn't untap during its controller's next
    untap step') fica virada e nao ataca neste turno. Depois o campo cresce."""
    for c in state.opp_boards[i]:
        c["sick"] = False
        c["frozen_now"] = c["frozen"] > 0
        if c["frozen"] > 0:
            c["frozen"] -= 1
    _develop_opponent_board(state, i)


# ---------------- combate: oponente ataca ----------------

def _choose_blocker(state: GameState, c: dict, tgt: str, avail: List[tuple]) -> Optional[tuple]:
    cands = [b for b in avail if not c["flying"] or "flying" in _pt(state, b)[2]]
    if not cands:
        return None

    def outcome(b):
        p, t, kw = _pt(state, b)
        dt = "deathtouch" in kw
        first_kill = "double_strike" in kw and (p >= c["t"] or dt)
        kills = first_kill or dt or p * (2 if "double_strike" in kw else 1) >= c["t"]
        survives = first_kill or c["p"] < t or "indestructible" in kw  # indestrutivel: Dihada +2
        return kills, survives

    good = [b for b in cands if all(outcome(b))]
    if good:
        return min(good, key=lambda b: _blocker_value(state, b))
    if tgt == "face":
        chumps = [b for b in cands if b[0] in CHUMP_OK]
        if chumps and state.life - c["p"] <= 10:
            return min(chumps, key=lambda b: _blocker_value(state, b))
        return None
    walls = [b for b in cands if outcome(b)[1]]
    if walls:
        return min(walls, key=lambda b: _blocker_value(state, b))
    lethal = c["p"] >= state.loyalty.get(tgt, 0)
    chumps = [b for b in cands if b[0] in CHUMP_OK]
    if chumps and (lethal or c["p"] >= 2):
        return min(chumps, key=lambda b: _blocker_value(state, b))
    trades = [b for b in cands if outcome(b)[0]]
    if trades and lethal:
        return min(trades, key=lambda b: _blocker_value(state, b))
    return None


def opponent_combat(state: GameState, i: int, log: List[Dict]):
    """Combate do oponente i contra mim (so' depois do gate de atencao)."""
    if state.turn <= INTERACTION_SETUP_TURNS:
        return
    attackers = [c for c in state.opp_boards[i] if not c["sick"] and not c["frozen_now"]]
    if not attackers:
        return
    limit_one = _attack_limit_one(state)
    if limit_one and len(attackers) > 1:
        # "No more than one creature can attack each combat."
        state.attackers_limited_total += len(attackers) - 1
        attackers = [max(attackers, key=lambda c: (c["p"], c["trample"], c["flying"]))]

    pws = sorted([kv for kv in state.loyalty.items() if kv[0] not in state.phased_out], key=lambda kv: -kv[1])
    need = {pw: loy for pw, loy in pws}
    # The Eternal Wanderer: "No more than one creature can attack The
    # Eternal Wanderer each combat."
    wanderer_taken = [False]

    def pick_pw(skip_full: bool):
        for pw, _ in pws:
            if pw == "The Eternal Wanderer" and wanderer_taken[0]:
                continue
            if skip_full and need[pw] <= 0:
                continue
            return pw
        return None

    assign = []
    for c in sorted(attackers, key=lambda c: -c["p"]):
        tgt = pick_pw(skip_full=True)
        if tgt is not None:
            need[tgt] -= c["p"]
            if tgt == "The Eternal Wanderer":
                wanderer_taken[0] = True
            assign.append([c, tgt])
        else:
            assign.append([c, "face"])

    sphere = "Sphere of Safety" in state.battlefield
    ghostly = "Ghostly Prison" in state.battlefield
    if sphere or ghostly:
        budget = int(TAX_BUDGET_FRACTION * min(state.turn, 10))
        x = sum(1 for n in state.battlefield if C(n).type == "Enchantment") if sphere else 0
        paid = []
        for c, tgt in sorted(assign, key=lambda a: -a[0]["p"]):
            cost = x + (2 if ghostly and tgt == "face" else 0)
            if cost <= budget:
                budget -= cost
                paid.append([c, tgt])
            elif ghostly and tgt == "face" and pick_pw(skip_full=False) is not None and x <= budget:
                # Ruling: "a creature that can't attack you can still attack
                # a planeswalker you control" -- vai pro planeswalker.
                budget -= x
                new_tgt = pick_pw(skip_full=False)
                if new_tgt == "The Eternal Wanderer":
                    wanderer_taken[0] = True
                paid.append([c, new_tgt])
                state.attackers_redirected_to_pw_total += 1
            else:
                state.attackers_stopped_by_tax_total += 1
        assign = paid
    if not assign:
        return
    state.opp_attackers_total += len(assign)
    state.opp_attacks_on_pw_total += sum(1 for _, t in assign if t != "face")

    # Sarkhan the Masterless: "Whenever a creature attacks you or a
    # planeswalker you control, each Dragon you control deals 1 damage to that
    # creature." Dragoes no turno do oponente = fichas do -3. Dano marcado ate'
    # o fim do turno (restaurado no fim da funcao); toughness <= N morre ANTES
    # de causar dano.
    restore = []
    n_dragons = _sarkhan_ping_count(state)
    if n_dragons:
        survivors = []
        for c, tgt in assign:
            if c["t"] <= n_dragons:
                _opp_remove_creature(state, i, c, how="damage")
                _cs(state, "sarkhan_ping_kills")
            else:
                c["t"] -= n_dragons
                restore.append((c, n_dragons))
                survivors.append([c, tgt])
        _cs(state, "sarkhan_ping_attackers", len(assign))
        _cs(state, "sarkhan_ping_damage", n_dragons * len(assign))
        assign = survivors
        if not assign:
            return

    avail = [b for b in _our_creature_instances(state) if b not in state.our_tapped]
    max_blocks = 1 if limit_one else len(avail)  # "No more than one creature can block each combat."
    blocks = {}
    for c, tgt in sorted(assign, key=lambda a: (a[1] == "face", -a[0]["p"])):
        if len(blocks) >= max_blocks:
            break
        b = _choose_blocker(state, c, tgt, avail)
        if b is not None:
            blocks[id(c)] = b
            avail.remove(b)

    pw_damage: Dict[str, int] = {}
    face = 0
    lifelink = 0
    dead_attackers = []
    dead_blockers = []
    for c, tgt in assign:
        b = blocks.get(id(c))
        if b is None:
            if tgt == "face":
                face += c["p"]
            else:
                pw_damage[tgt] = pw_damage.get(tgt, 0) + c["p"]
            continue
        state.blocks_total += 1
        bp, bt, bkw = _pt(state, b)
        ds = "double_strike" in bkw
        dt = "deathtouch" in bkw
        attacker_dead = ds and (bp >= c["t"] or dt)
        dealt = bp if attacker_dead else 0
        if not attacker_dead:
            if c["p"] >= bt and "indestructible" not in bkw:  # Dihada +2 (indestrutivel) nao morre em combate
                dead_blockers.append(b)
            if c["trample"]:
                excess = max(0, c["p"] - bt)
                if excess:
                    if tgt == "face":
                        face += excess
                    else:
                        pw_damage[tgt] = pw_damage.get(tgt, 0) + excess
            dealt = bp * (2 if ds else 1)
            if dt or dealt >= c["t"]:
                attacker_dead = True
        if "lifelink" in bkw:
            lifelink += dealt
        if b in state.tamiyo_fr_marked and bp > 0:
            # Tamiyo FR +1: "whenever either of those creatures deals combat
            # damage, you draw a card" -- dupla: 2 passos de dano (so' 1 se
            # o atacante ja' morreu no primeiro).
            n_steps = 2 if ds and not (bp >= c["t"] or dt) else 1
            state.draw(n_steps)
            state.pw_draws_total += n_steps
            state.tamiyo_fr_combat_draws_total += n_steps
        if attacker_dead:
            dead_attackers.append(c)

    # Resposta: um PW ia morrer em combate -> Ripples (phase out) ou
    # Mutational Advantage (previne dano em tudo com marcador).
    if any(d >= state.loyalty.get(pw, 99) for pw, d in pw_damage.items()) and not state.mutational_protected:
        _try_protective_instant(state, log)
    if state.phased_out or state.mutational_protected:
        pw_damage = {pw: d for pw, d in pw_damage.items()
                     if pw not in state.phased_out and pw not in state.mutational_protected}
        dead_blockers = [b for b in dead_blockers if b[0] not in state.mutational_protected]
    state.life += lifelink
    state.life -= face
    state.face_combat_damage_total += face
    if state.life <= 0 and state.died_turn is None:
        state.died_turn = state.turn
    for pw, d in pw_damage.items():
        if pw in state.loyalty:
            state.pw_combat_damage_total += min(d, state.loyalty[pw])
            if d >= state.loyalty[pw]:
                state.pw_combat_deaths_total += 1
            add_loyalty(state, pw, -d, log, reason="combat_damage")
    for c in dead_attackers:
        _opp_remove_creature(state, i, c, how="combat")
    for b in sorted(dead_blockers, key=lambda x: (x[0], -(x[1] if x[1] is not None else -1))):
        if b[0] in state.battlefield:
            _our_creature_leaves(state, b[0], log, exiled=False, source="combat_block", inst=b)
            state.our_blockers_lost_total += 1
    for c, n in restore:
        c["t"] += n  # o dano marcado (Sarkhan) some no fim do turno


# ---------------- nosso turno: combate e respostas ----------------

def _best_counter_target(state: GameState) -> Optional[tuple]:
    inst = _our_creature_instances(state)
    if not inst:
        return None
    named = [x for x in inst if x[1] is None]
    pool = named or inst
    return max(pool, key=lambda x: (_pt(state, x)[1], _pt(state, x)[0]))


def beginning_of_combat(state: GameState, log: List[Dict]):
    """Innkeeper's Talent nivel 1: "At the beginning of combat on your turn,
    put a +1/+1 counter on target creature you control." (marcador ->
    dobradores valem, inclusive o nivel 3 dela mesma; All Will Be One
    dispara). Existe mesmo sem combate modelado (achado 2026-09-24: so'
    rodava no modelo de combate). Cada copia da Innkeeper dispara."""
    for _ in range(state.battlefield.count("Innkeeper's Talent")):
        tgt = _best_counter_target(state)
        if tgt is not None:
            _add_ctr(state, tgt, counter_doubler_multiplier(state))


def _candidate_attackers(state: GameState) -> List[tuple]:
    """Atacantes que as 4 candidatas (2026-09-29) acrescentam ao combate:
    (chave, poder, palavras-chave, rotulo).
    - Sarkhan +1: PW-Dragao 4/4 voador, so' quem estava sob meu controle desde
      o comeco do turno (CR 302.6). Sem vigilancia (a da Esika nao existe aqui).
    - Dihada -11: criaturas roubadas atacam com haste (poder somado).
    - Vronos -7: Construct 9/9 vigilancia/indestrutivel/impossivel de bloquear;
      ataca se o artefato estava em campo desde o comeco do turno (ruling)."""
    out = []
    bonus = 2 * state.elspeth_emblem
    for pw in sorted(state.sarkhan_animated):
        if pw in state.loyalty and state.pw_enter_turn.get(pw, -1) < state.turn:
            out.append(((pw, None), 4 + bonus, {"flying"}, "sarkhan"))
    if state.stolen_power_this_turn > 0:
        out.append((("Dihada stolen", None), state.stolen_power_this_turn, {"haste"}, "dihada"))
    for a in state.vronos_constructs:
        if a in state.battlefield and state.artifact_enter_turn.get(a, -1) < state.turn:
            out.append(((a, None), 9 + bonus, {"vigilance", "indestructible"}, "vronos"))
    return out


def our_combat_step(state: GameState, log: List[Dict]):

    # Oko, the Ringleader: "At the beginning of combat on your turn, Oko
    # becomes a copy of up to one target creature you control until end of
    # turn, except he has hexproof." Copia valores copiaveis (P/T impressos,
    # sem marcadores -- CR 707.2); nunca copia lendaria (regra de lenda,
    # 704.5j, mataria uma das 2). Ataca se estava sob nosso controle desde o
    # inicio do turno (nao entrou pela Bridge neste upkeep). No fim do turno
    # volta a ser planeswalker -- nao bloqueia no turno do oponente.
    oko = None
    if "Oko, the Ringleader" in state.loyalty:
        cands = [x for x in _our_creature_instances(state) if x[0] not in LEGENDARY_CARD_NAMES]
        if cands:
            src = max(cands, key=lambda x: (CREATURE_STATS[x[0]][0], CREATURE_STATS[x[0]][1]))
            state.oko_combat_copies_total += 1
            if state.pw_enter_turn.get("Oko, the Ringleader", -1) < state.turn:
                p, t, kw = CREATURE_STATS[src[0]]
                if state.elspeth_emblem:
                    b = 2 * state.elspeth_emblem
                    p, t, kw = p + b, t + b, set(kw) | {"flying"}
                oko = (("Oko, the Ringleader", None), p, kw)

    # Tam, the Possibility (candidata FRA) nao ataca: 2 de poder nao paga
    # perder o {T} da habilidade (janela de end step do oponente) nem o bloqueio.
    ready = [x for x in _our_creature_instances(state) if not _is_sick(state, x) and x[0] not in NON_ATTACKING_NAMES]
    extras = _candidate_attackers(state)
    if not ready and oko is None and not extras:
        return
    limit_one = _attack_limit_one(state)
    keep = max((len(b) for b in state.opp_boards), default=0)
    if limit_one:
        keep = min(keep, 1)
    vig = [x for x in ready if "vigilance" in _pt(state, x)[2]]
    nonvig = sorted([x for x in ready if x not in vig],
                    key=lambda x: ("deathtouch" in _pt(state, x)[2], _pt(state, x)[1], _pt(state, x)[0]),
                    reverse=True)
    entries = [(x, _pt(state, x)[0], _pt(state, x)[2]) for x in vig + nonvig[keep:]]
    if oko is not None:
        entries.append(oko)
    extra_kind = {}
    for key, p, kw, kind in extras:
        entries.append((key, p, kw))
        extra_kind[key] = kind
    if limit_one and len(entries) > 1:
        entries = [max(entries, key=lambda e: e[1] * (2 if "double_strike" in e[2] else 1))]
    dmg = 0
    for x, p, kw in entries:
        steps = 2 if "double_strike" in kw else 1
        dmg += p * steps
        if x in extra_kind:
            _cs(state, extra_kind[x] + "_attack_damage", p * steps)
        if "lifelink" in kw:
            state.life += p * steps
            state.our_lifelink_gain_total += p * steps
        if x in state.tamiyo_fr_marked and p > 0:
            state.draw(steps)
            state.pw_draws_total += steps
            state.tamiyo_fr_combat_draws_total += steps
        if "vigilance" not in kw and x[0] != "Oko, the Ringleader" and x not in extra_kind:
            state.our_tapped.append(x)
    state.our_combat_damage_proxy_total += dmg


def _cast_our_spell(state: GameState, name: str, cost: int, log: List[Dict]):
    """Conjura uma remocao/wipe nossa com efeito real (modelo de combate).
    Os gatilhos de 'whenever you cast' continuam disparando aqui tambem
    (Regra #3: gatilho compartilhado em TODO ponto de conjuracao)."""
    state.hand.remove(name)
    state.mana_spent_this_turn += cost
    state.interaction_spells_cast_total += 1
    on_spell_cast(state, name, log)
    state.graveyard.append(name)
    log.append({"action": "cast", "card": name, "cost": cost, "turn": state.turn})


def _adjust_cost(state: GameState, card: str, cost: int, colors: Dict[str, int]) -> int:
    """Mesmo desconto de `spell_cost` pros custos alternativos do modelo de
    combate (overload do Damn etc.)."""
    if state.tamiyo_free_cast and card in state.hand:
        return 0
    if "Tamiyo's Notebook" in state.battlefield:
        return max(sum(colors.values()), cost - 2)
    return cost


def _castable_now(state: GameState, cost: int, colors: Dict[str, int], reserved: int) -> bool:
    """`colors` = simbolos coloridos do custo ({B}{B} -> {"B": 2}): exige
    uma fonte distinta por simbolo."""
    if cost == 0 and state.tamiyo_free_cast:
        return True
    if remaining_mana(state) - reserved < cost:
        return False
    return all(color_sources(state, col) >= k for col, k in colors.items())


def _wipe_option(state: GameState, name: str, reserved: int):
    """(custo, cores, max_toughness, como) se castavel agora, senao None."""
    if name not in state.hand:
        return None
    n_creatures = sum(len(b) for b in state.opp_boards) + len(_our_creature_instances(state))
    if name == "Toxic Deluge":
        # {2}{B} + pague X de vida: "All creatures get -X/-X" -- X = maior
        # resistencia de oponente (mata tudo deles), so' se a vida aguenta.
        x = max((c["t"] for b in state.opp_boards for c in b), default=0)
        if state.life - x <= 10:
            return None
        opt = (3, {"B": 1}, x, "destroy")
    elif name == "Damn":
        opt = (4, {"W": 2}, None, "destroy")   # overload {2}{W}{W}
    elif name == "Supreme Verdict":
        opt = (4, {"W": 2, "U": 1}, None, "destroy")  # {1}{W}{W}{U}
    elif name == "Blasphemous Act":
        # {8}{R}, "costs {1} less for each creature on the battlefield"
        # (minimo so' o {R}); "13 damage to each creature" -- resistencia 14+
        # sobrevive (comandante voltron chega a 20).
        opt = (max(1, 9 - n_creatures), {"R": 1}, 13, "destroy")
    elif name == "Farewell":
        opt = (6, {"W": 2}, None, "exile")     # {4}{W}{W}, modo "Exile all creatures" (so' esse)
    else:
        return None
    opt = (_adjust_cost(state, name, opt[0], opt[1]),) + opt[1:]
    return opt if _castable_now(state, opt[0], opt[1], reserved) else None


def _mass_creature_removal(state: GameState, how: str, log: List[Dict], max_toughness: Optional[int] = None,
                           min_power: Optional[int] = None, source: str = ""):
    """Remocao em massa SIMETRICA (nossos wipes, Elspeth -3): pega os 2
    lados da mesa. Toxic Deluge: -X/-X (so' morre resistencia <= X)."""
    _clear_all_opp_boards(state, how=how, max_toughness=max_toughness, min_power=min_power)
    victims = []
    for x in _our_creature_instances(state):
        p, t, _ = _pt(state, x)
        if max_toughness is not None and t > max_toughness:
            continue
        if min_power is not None and p < min_power:
            continue
        if how == "destroy" and x[0] == state.dihada_shield:
            continue  # Dihada +2: indestrutivel ate' meu proximo turno ("destroy" nao leva)
        victims.append(x)
    for x in sorted(victims, key=lambda v: (v[0], -(v[1] if v[1] is not None else -1))):
        if x[0] in state.battlefield:
            _our_creature_leaves(state, x[0], log, exiled=(how == "exile"), source=source, inst=x)


def _cast_defensive_spells(state: GameState, log: List[Dict], reserved: int):
    for _ in range(6):
        threats = _opp_threats(state)
        if not threats:
            return
        opp_power = sum(c["p"] for _, c in threats)
        our_power = sum(_pt(state, x)[0] for x in _our_creature_instances(state))
        if opp_power >= WIPE_MIN_OPP_POWER and opp_power >= 2 * our_power:
            best = None
            for w in WIPE_SPELL_NAMES:
                opt = _wipe_option(state, w, reserved)
                if opt and (best is None or opt[0] < best[1][0]):
                    best = (w, opt)
            if best:
                w, (cost, _, max_t, how) = best
                if w == "Toxic Deluge":
                    state.life -= max_t  # custo adicional: pague X de vida
                _cast_our_spell(state, w, cost, log)
                _mass_creature_removal(state, how, log, max_toughness=max_t, source=w)
                state.our_wipes_cast_total += 1
                continue
        i, big = _biggest_threat(state)
        min_loy = min(state.loyalty.values()) if state.loyalty else 99
        if big["p"] >= SPOT_REMOVAL_MIN_POWER or (big["p"] >= THREAT_POWER and big["p"] >= min_loy):
            opts = [(_adjust_cost(state, s, v[0], v[1]), s) for s, v in SPOT_REMOVAL_SPELLS.items() if s in state.hand]
            opts = [(c, s) for c, s in opts if _castable_now(state, c, SPOT_REMOVAL_SPELLS[s][1], reserved)]
            if opts:
                cost, s = min(opts)
                _crime(state)
                _cast_our_spell(state, s, cost, log)
                if s == "Anguished Unmaking":
                    state.life -= 3
                _opp_remove_creature(state, i, big, how=SPOT_REMOVAL_SPELLS[s][2])
                state.our_spot_removal_cast_total += 1
                continue
        return


def _defensive_choice(state: GameState, pw: str, loy: int):
    """Modo de remocao/controle do planeswalker quando ha' ameaca real
    (modelo de combate). Ultimates que ja' fecham o jogo continuam com
    prioridade: so' entra aqui abaixo do limiar do ultimate. Retorna
    (src, key, x) ou None -- o efeito mora em PW_EFFECTS."""
    threats = _opp_threats(state)
    if not threats:
        return None
    i, big = _biggest_threat(state)
    n = len(threats)
    if pw == "Nicol Bolas, Dragon-God" and 3 <= loy < 8 and big["p"] >= THREAT_POWER:
        return (pw, "-3", None)
    if pw == "Kaya, Intangible Slayer" and loy >= 4 and big["p"] >= THREAT_POWER:
        return (pw, "-3", None)
    if pw == "Vraska, Betrayal's Sting" and loy >= 3 and big["p"] >= SPOT_REMOVAL_MIN_POWER:
        return (pw, "-2", None)
    if pw == "Teferi, Hero of Dominaria" and 4 <= loy < 8 and big["p"] >= 5:
        return (pw, "-3", None)
    if pw == "The Eternal Wanderer" and loy >= 5 and n >= 5:
        return (pw, "-4", None)
    if pw == "The Eternal Wanderer" and big["p"] >= SPOT_REMOVAL_MIN_POWER:
        return (pw, "+1", None)
    if pw == "Elspeth, Sun's Champion" and 4 <= loy < 7:
        opp_big = sum(c["p"] for _, c in threats if c["p"] >= 4)
        our_big = sum(_pt(state, v)[0] for v in _our_creature_instances(state) if _pt(state, v)[0] >= 4)
        if opp_big >= 8 and opp_big > 2 * our_big:
            return (pw, "-3", None)
        return None
    if pw == "Liliana, Dreadhorde General" and 5 <= loy < 9 and n >= 4:
        if (CAND_POLICY["liliana_spares_sisay"] and SISAY in state.battlefield
                and len(_our_creature_instances(state)) <= 2):
            return None  # o -4 me obrigaria a sacrificar a Sisay (2 criaturas ou menos): fica o +1
        return (pw, "-4", None)
    if pw == "Ugin, the Spirit Dragon" and loy < 10:
        x = _ugin_minus_x_choice(state, loy)
        if x is not None:
            return (pw, "-X", x)
    if pw == "Tamiyo, Field Researcher" and 3 <= loy < 7 and big["p"] >= THREAT_POWER:
        return (pw, "-2", None)
    # Candidatas 2026-09-29: Vronos -2 (um bounce por oponente) e Sarkhan -3
    # (Dragao de guarda -- o estatico da Sarkhan da' 1 de dano por Dragao em
    # cada atacante). So' no meu main phase.
    if pw == VRONOS and loy >= 3 and big["p"] >= THREAT_POWER and not state.instant_window:
        return (pw, "-2", None)
    if (pw == SARKHAN and loy >= 4 and big["p"] >= THREAT_POWER and state.battlefield.count("Dragon Token") < 2
            and not state.instant_window):
        return (pw, "-3", None)
    return None


def try_smart_opponent_turn(state: GameState, log: List[Dict], opp_index: int = 0):
    """Simula O TURNO DE UM oponente dentro da rodada entre os meus
    turnos (mesmo design final ja' validado nos outros 6 decks, Regra
    #6 do CLAUDE.md: bug de orquestracao de turno que auditoria
    carta-a-carta nao pega). Chamada `NUM_OPPONENTS` vezes por rodada --
    um wipe de um oponente ANTERIOR na rodada continua afetando
    corretamente o ataque de um oponente POSTERIOR na MESMA rodada
    (chamadas em sequencia, mesmo `state`).

    Gate de atencao: antes de rolar QUALQUER categoria, este turno de
    oponente precisa passar em `OPPONENT_ATTENTION_CHANCE`.

    Modelo de combate (2026-09-24): o untap/desenvolvimento do campo do
    oponente (`_opp_turn_start`) roda TODO turno dele, ANTES do gate (o
    campo dele cresce mesmo quando ele nao esta' olhando pra mim). Ordem
    real do turno dele: main 1 (wipe) -> combate (`opponent_combat`) ->
    main 2 (o resto). O wipe de criatura dele limpa os campos de TODOS
    os oponentes tambem (simetrico) -- substitui o antigo
    `wiped_this_round`."""
    if not state.opp_alive[opp_index]:
        return  # eliminado (veneno) -- nao tem mais turno
    state.mutational_protected = set()  # "until end of turn"
    state.heroic_protected = set()
    if attack_model_on(state):
        _opp_turn_start(state, opp_index)
    if state.teferi_sunset_emblem:
        state.our_tapped = []  # "Untap all permanents you control during each opponent's untap step"
    instant_speed_pw_window(state, log)  # emblema do Teferi, Temporal Archmage (antes do combate dele)
    if state.turn > INTERACTION_SETUP_TURNS and state.interaction_rng.random() >= OPPONENT_ATTENTION_CHANCE:
        return
    try_smart_opponent_wipe(state, log, opp_index=opp_index)
    if attack_model_on(state):
        opponent_combat(state, opp_index, log)
    try_smart_opponent_graveyard_wipe(state, log)
    try_smart_opponent_graveyard_snipe(state, log)
    try_smart_opponent_removal(state, log, opp_index=opp_index)
    try_smart_opponent_discard(state, log)

def simulate_one_with_interaction(seed: int, turns: int, with_greater_auramancy: bool = False,
                                  attack_profile: Optional[str] = "mixed",
                                  swap: Optional[tuple] = None) -> GameState:
    """Mesmo goldfish de `simulate_one`, mas com `NUM_OPPONENTS` turnos
    de oponente de verdade simulados (`try_smart_opponent_turn`) a cada
    rodada entre os meus turnos, e `resolve_removal_round` (sistema
    ANTIGO) desligado via `skip_legacy_removal=True` (ver decisao do
    usuario no topo da secao). Counterspell (7a categoria) NAO mora
    neste loop -- ver `try_smart_opponent_counter`, chamada de dentro de
    `cast_bridge` no exato momento do cast (normal ou flash).

    Mulligan duplicado (nao extraido pra helper compartilhado) de
    proposito -- este arquivo nunca teve uma funcao `mulligan()`
    separada, e extrair uma agora tocaria `simulate_one` (modo padrao)
    sem necessidade real -- mais seguro duplicar aqui.

    NUNCA chamado por `run_batch`/`simulate_one` padrao. Retorna o
    `GameState` bruto (nao um dict resumido como `simulate_one`), mesma
    convencao dos outros 6 decks.

    `attack_profile` (modelo de combate, 2026-09-24): "mixed" (default --
    mesa real do usuario, arquetipo sorteado por oponente), "go_wide",
    "voltron", "low" (os 3 oponentes com o mesmo arquetipo) ou None (sem
    criatura de oponente nenhuma). `swap=(sai, entra)`: troca 1 carta da
    lista so' nesta simulacao (A/B de pillowfort) -- a lista real nao muda."""
    if attack_profile is not None and attack_profile not in ATTACK_PROFILES:
        raise ValueError(f"attack_profile invalido: {attack_profile}")
    rng = random.Random(seed)
    decklist = apply_swaps(build_decklist(with_greater_auramancy), swap)
    deck = parse_decklist(decklist)
    assert len(deck) == 99, f"Mainboard deveria ser 99, deu {len(deck)}"
    rng.shuffle(deck)
    state = GameState(rng=rng, library=deck, with_greater_auramancy=with_greater_auramancy,
                       interaction_rng=random.Random(seed + 999_999))
    if attack_profile is not None:
        state.attack_profile = attack_profile
        if attack_profile == "mixed":
            state.opp_archetypes = [state.interaction_rng.choice(OPP_ARCHETYPES) for _ in range(NUM_OPPONENTS)]
        else:
            state.opp_archetypes = [attack_profile] * NUM_OPPONENTS
        state.opp_boards = [[] for _ in range(NUM_OPPONENTS)]
        state.opp_cmd_cooldown = [0] * NUM_OPPONENTS
        state.opp_cmd_bonus = [0] * NUM_OPPONENTS

    mulligans = 0
    while True:
        state.hand = []
        state.draw(7)
        if should_keep(state.hand) or mulligans >= 2:
            break
        mulligans += 1
        state.library.extend(state.hand)
        state.hand = []
        rng.shuffle(state.library)
    penalty = max(0, mulligans - 1)
    if penalty:
        # London mulligan (CR 103.5): as cartas vao pro FUNDO do grimorio,
        # sem embaralhar depois. CORRIGIDO 2026-09-24: havia um
        # `rng.shuffle(state.library)` aqui que devolvia as cartas do fundo
        # pra posicoes aleatorias (dava pra "recomprar" o que foi pro fundo).
        bottoms = choose_bottom(state.hand, penalty)
        for c in bottoms:
            state.hand.remove(c)
            state.library.append(c)

    game_log = []
    interaction_log: List[Dict] = []
    t = 0
    turns_played = 0
    while turns_played < turns:
        t += 1
        play_turn(state, t, game_log, skip_legacy_removal=True)
        turns_played += 1
        track_turn_progress(state, turns_played)
        # CORRIGIDO 2026-09-24 (Regra #6, ordem de turnos): "take an extra
        # turn after this one" vem IMEDIATAMENTE depois do nosso turno, antes
        # dos oponentes -- e os oponentes nao ganham turno entre os nossos
        # turnos extras. Antes os 3 oponentes jogavam antes do turno extra E
        # de novo depois dele.
        while state.extra_turns_pending > 0 and turns_played < turns:
            state.extra_turns_pending -= 1
            t += 1
            play_turn(state, t, game_log, skip_legacy_removal=True)
            turns_played += 1
            track_turn_progress(state, turns_played)
        for i in range(NUM_OPPONENTS):
            try_smart_opponent_turn(state, interaction_log, opp_index=i)
    return state

def run_batch_with_interaction(n=2000, turns=10, with_greater_auramancy=False, seed_base=6000000,
                               attack_profile="mixed", swap=None):
    """Batch do modo de resiliencia -- reporta so' as metricas
    relevantes pra 'o motor aguenta perder a peca central?', nao
    duplica o relatorio inteiro do `run_batch` padrao."""
    states = [simulate_one_with_interaction(seed_base + i, turns=turns,
                                             with_greater_auramancy=with_greater_auramancy,
                                             attack_profile=attack_profile, swap=swap) for i in range(n)]

    def avg(vals):
        return sum(vals) / len(vals) if vals else 0.0

    print(f"=== Prismatic Bridge Goldfish v1 - MODO DE RESILIENCIA - n={n}, turns={turns}, Greater Auramancy={with_greater_auramancy}, "
          f"mesa={attack_profile}, troca={swap} ===")
    print(f"Avg remocoes inteligentes sofridas: {avg([s.smart_removals_total for s in states]):.2f}")
    print(f"Avg criaturas de oponente atacando (total): {avg([s.opp_attackers_total for s in states]):.2f} "
          f"(em planeswalker: {avg([s.opp_attacks_on_pw_total for s in states]):.2f})")
    print(f"Avg dano de combate em planeswalker: {avg([s.pw_combat_damage_total for s in states]):.2f} | "
          f"PWs mortos em combate: {avg([s.pw_combat_deaths_total for s in states]):.2f} | "
          f"dano de combate na vida: {avg([s.face_combat_damage_total for s in states]):.2f}")
    print(f"Avg PW-turnos vivos: {avg([s.pw_turns_alive_total for s in states]):.2f} | ativacoes: "
          f"{avg([s.pw_activations_total for s in states]):.2f} | ultimates: {avg([s.pw_ultimates_used_total for s in states]):.2f} | "
          f"usos defensivos: {avg([s.pw_defensive_uses_total for s in states]):.2f}")
    print(f"Avg bloqueios: {avg([s.blocks_total for s in states]):.2f} | bloqueadores perdidos: "
          f"{avg([s.our_blockers_lost_total for s in states]):.2f} | criaturas de oponente mortas: "
          f"{avg([s.opp_creatures_killed_total for s in states]):.2f}")
    print(f"Avg nossos wipes: {avg([s.our_wipes_cast_total for s in states]):.2f} | nossas remocoes pontuais: "
          f"{avg([s.our_spot_removal_cast_total for s in states]):.2f}")
    print(f"Avg atacantes barrados por imposto: {avg([s.attackers_stopped_by_tax_total for s in states]):.2f} | "
          f"redirecionados pro PW (Ghostly Prison): {avg([s.attackers_redirected_to_pw_total for s in states]):.2f} | "
          f"cortados por 'so' 1 ataca': {avg([s.attackers_limited_total for s in states]):.2f}")
    print(f"Avg dano de combate nosso (proxy): {avg([s.our_combat_damage_proxy_total for s in states]):.2f}")
    print(f"Avg descartes forcados sofridos: {avg([s.smart_discards_total for s in states]):.2f}")
    print(f"Avg board wipes sofridos: {avg([s.smart_wipes_total for s in states]):.2f}")
    print(f"Avg artifact wipes sofridos: {avg([s.smart_artifact_wipes_total for s in states]):.2f}")
    print(f"Avg enchantment wipes sofridos: {avg([s.smart_enchantment_wipes_total for s in states]):.2f}")
    print(f"Board wipe sofrido em {100*sum(1 for s in states if s.smart_wipes_total > 0)/n:.1f}% das partidas")
    print(f"Avg graveyard wipes (mass exile) sofridos: {avg([s.smart_graveyard_wipes_total for s in states]):.2f}")
    print(f"Avg graveyard snipes (exilio unico) sofridos: {avg([s.smart_graveyard_snipes_total for s in states]):.2f}")
    print(f"Avg counterspells sofridos (cast da Bridge): {avg([s.smart_counters_total for s in states]):.2f}")
    print(f"Avg vida final: {avg([s.life for s in states]):.2f}")
    never_cast = sum(1 for s in states if s.bridge_cast_count == 0)
    print(f"Bridge nunca conjurada em {turns} turnos: {100*never_cast/n:.1f}%")
    recast = sum(1 for s in states if s.bridge_cast_count >= 2)
    print(f"Bridge recastada ao menos 1x (removida e voltou): {100*recast/n:.1f}%")
    return states


if __name__ == "__main__":
    run_batch(n=2000, turns=10, with_greater_auramancy=False, label="SEM Greater Auramancy (lista atual)")
    run_batch(n=2000, turns=10, with_greater_auramancy=True, label="COM Greater Auramancy (troca The Peregrine Dynamo)")
