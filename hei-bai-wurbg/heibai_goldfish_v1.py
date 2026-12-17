"""
Goldfish simulator — Hei Bai, Forest Guardian (5 cores, WUBRG, Shrine tribal)

Construido do zero em 2026-08-24. Passo 0 (regra de
`references/goldfish-sim-card-rules.md`): a `auditoria.md` deste deck ja
tinha uma categorizacao boa das 17 Shrines, mas nao um catalogo
carta-a-carta de todo gatilho real — a varredura mecanica completa no
oraculo das 94 cartas unicas foi feita aqui (ver /tmp/heibai_full.txt).

======================================================================
MOTOR CENTRAL — Shrines escalando com contagem de Shrines
======================================================================
17 Shrines (12 `Legendary Enchantment — Shrine` + 5 `Legendary Enchantment
Creature — Shrine`, os Go-Shintai). A maioria tem DOIS gatilhos distintos:
um "when THIS Shrine enters" (X = Shrines que voce controla NAQUELE
momento, inclusive a que acabou de entrar) e um "whenever ANOTHER Shrine
you control enters" (efeito fixo, 1 unidade, disparado por toda outra
Shrine ja em campo). Implementado via `shrine_enters()`, um dispatch
central chamado toda vez que QUALQUER Shrine entra (nomeada, token, ou
reentrada via blink), que dispara os dois grupos corretamente.

Go-Shintai of Life's Origin e um caso a parte: seu gatilho e "Whenever
Go-Shintai of Life's Origin OR ANOTHER NONTOKEN Shrine you control enters,
create a token" — uma unica habilidade cobrindo os dois casos (ela mesma
OU outra Shrine nontoken), com o qualificador "nontoken" que impede o
proprio token criado de re-disparar a criacao de mais tokens (mesma
convencao de "nontoken" ja usada pra evitar loop infinito no Ur-Dragon
com Miirym/Lathliss — regra real da carta, nao um teto artificial).

======================================================================
Dois dobradores DISTINTOS de gatilho — nao confundir
======================================================================
- **Elesh Norn, Mother of Machines**: "If a permanent entering causes a
  triggered ability of a permanent you control to trigger, that ability
  triggers an additional time." Incondicional, amplo — dobra QUALQUER
  gatilho causado por ALGO entrando (nao so Shrine): o proprio ETB de uma
  Shrine, o gatilho reativo de outra Shrine, E o gatilho de Purphoros
  (dispara quando OUTRA criatura entra — tambem e "causado por permanente
  entrando"). NAO dobra gatilhos de conjuracao (cast triggers), so os de
  entrada.
- **Sanctum of All**: "If a triggered ability of another Shrine you
  control triggers while you control six or more Shrines, that ability
  triggers an additional time." Condicional (6+ Shrines) E escopado
  (só Shrine, não Purphoros) — mas cobre tanto gatilhos de ETB quanto os
  gatilhos pagos de end step dos Go-Shintai (que tambem sao "triggered
  ability of another Shrine").
- **Annie Joins Up**: "If a triggered ability of a legendary creature you
  control triggers, that ability triggers an additional time." Nao e
  sobre ETB nem sobre Shrine — e sobre a FONTE ser uma criatura lendaria.
  Cobre: o proprio ETB da Hei Bai, os 5 Go-Shintai (ETB de Life's Origin +
  as 5 habilidades pagas de end step), e o gatilho de conjuracao da
  Sythis (Legendary Enchantment CREATURE, ao contrario de Argothian
  Enchantress/Enchantress's Presence, que NAO sao lendarias e por isso
  NUNCA sao dobradas por nada neste deck).

As tres dobras empilham de forma independente quando aplicaveis
simultaneamente (times = 1 + cada dobra que se aplica), implementado via
`resolve_times()`.

======================================================================
Motor de blink — a segunda maior fonte de valor real
======================================================================
Re-piscar (exile + return) uma Shrine ja em campo dispara o gatilho
"when THIS enters" dela de novo (e' uma nova entrada real, nao e' o
"another Shrine enters" — ela mesma reentrando). Com Deadeye Navigator
pareado numa Shrine (soulbond), isso vira `{1}{U}: repisca a Shrine`,
repetivel enquanto houver mana — nao e' infinito (custa mana), mas e' um
motor real de escalada. Implementado: `blink_permanent()` remove e
re-adiciona a permanente na hora (atomico), re-chamando `shrine_enters()`
se for Shrine (sempre como "self", nunca como token). Fontes de blink
ATOMICO (oraculo diz so "exile, then return", sem timing adiado): Deadeye
Navigator (soulbond, ativa quando ha mana sobrando), Ephemerate (com
rebound = 2 usos reais, cada um atomico), Teleportation Circle, The Mind
Stone (harnessed), Thassa Deep-Dwelling — todas tentam escolher a Shrine
com maior "self ETB" de valor disponivel em campo (greedy).

Duas fontes tem timing DIFERENTE — oraculo real diz "return that card...
at the beginning of the NEXT END STEP" (retorno adiado, nao atomico):
Waterbender's Restoration e Skybind. Ambas exilam na hora mas so
re-adicionam ao battlefield via `state.pending_end_step_returns`,
resolvido em `end_step()` (achado real 2026-08-27, corrigido nas 2, na
mesma sessao — a 2a so foi pega numa revisao pedida explicitamente
depois da 1a).

======================================================================
Motor de conjuracao de encantamento (Enchantress package)
======================================================================
Argothian Enchantress, Enchantress's Presence (compra 1, NAO lendarias,
nunca dobradas), Sythis (compra 1 + ganha 1 vida, lendaria — dobrada pela
Annie), Herald of the Pantheon (ganha 1 vida + reduz custo de encantamento
em {1}), Hallowed Haunting (cria Spirit token X/X=Spirits controlados) —
disparam pra QUALQUER encantamento conjurado, Shrines inclusas (Shrines
sao encantamentos).

Skybind e DIFERENTE — seu gatilho e "Constellation: whenever this
enchantment or ANOTHER enchantment you control ENTERS" (nao "cast"),
entao dispara junto do dispatch de ETB, nao do dispatch de conjuracao.
Implementado com efeito modesto e documentado (ver Simplificacoes).

======================================================================
Purphoros — dano por criatura entrando
======================================================================
"Whenever another creature you control enters, Purphoros deals 2 damage
to each opponent." Sem condicao de devocao pra ativar (a clausula de
devocao so afeta se a PROPRIA Purphoros e uma criatura, irrelevante pro
gatilho de dano em si — por isso devocao NAO precisa ser rastreada aqui).
Com os varios geradores de token de Shrine (Honden of Life's Web, Southern
Air Temple, Go-Shintai of Shared Purpose, Crescent Island Temple, a
propria Hei Bai) isso pode disparar muitas vezes por turno. Dobrado por
Elesh Norn (e' causado por permanente entrando), NAO por Sanctum of All
(Purphoros nao e Shrine), conservadoramente NAO por Annie (nao rastreio
devocao pra saber se Purphoros e "criatura" no momento do gatilho —
simplificacao documentada, ver abaixo).

======================================================================
Simplificacoes documentadas (nao inventadas — omissoes explicitas)
======================================================================
- Modelo de mana GENERICO/TOTAL (mesma convencao dos outros simuladores
  desta biblioteca) — nao rastreia pip a pip. Devocao a vermelho/azul
  (Purphoros/Thassa) nao e rastreada porque nenhuma das duas depende de
  devocao pra sua habilidade DISPARADA/ATIVADA funcionar (so pra saber se
  a propria carta e uma criatura, irrelevante aqui sem combate real).
- Removal/contramagica proxy (Path to Exile, Swords to Plowshares, An
  Offer You Can't Refuse, Arcane Denial, Dovin's Veto, Swan Song, Touch
  the Spirit Realm, Farewell, Go-Shintai of Hidden Cruelty/Lost Wisdom's
  efeitos contra oponente) — sem alvo real, contadas como interacao usada,
  sem efeito colateral no nosso campo.
- Skybind: alvo real e' "target nonenchantment permanent" — ve
  `best_nonenchantment_permanent_to_reblink()`, que so acha valor se
  houver criatura PURA (ctype=="creature", nunca Shrine — todas sao
  encantamento) em campo E Purphoros ou Aura Shards tambem em campo (sem
  isso, nenhuma criatura nao-Shrine deste deck tem ETB proprio de peso).
  Dispara em CADA encantamento entrando (Shrines inclusas — e' frequente),
  retorno adiado pro proximo end step (ver secao "Motor de blink" acima).
- Weaver of Harmony: so o buff estatico (+1/+1 pra outras enchantment
  creatures) e considerado. Reclassificado 2026-09-01 (leitura linha-a-
  linha completa do oraculo, pedida pelo usuario): a ativada `{G},{T}:
  copy target activated or triggered ability... from an enchantment
  source` NAO e' "baixo valor" (julgamento que o usuario proibiu
  explicitamente) - e' uma excecao estrutural genuina, mesma categoria do
  Strionic Resonator no deck do Toph: "escolher QUAL dentre N tipos de
  gatilho/ativada copiar (cada Shrine tem um efeito DIFERENTE, do ETB de
  contador ao end-step de dano/mill/token)" e' qualitativamente diferente
  de "ativar ou nao" - exigiria uma decisao de valor nova sobre QUAL alvo
  copiar a cada ativacao, nao uma funcao isolada de sim/nao.
- Destiny Spinner: so o "can't be countered" (sem efeito, nao modelamos
  contra-magica contra nos); a ativada `{3}{G}: target land becomes an
  X/X... until end of turn` cria um atacante/bloqueador TEMPORARIO
  (buff so ate o fim do turno) - reclassificado 2026-09-01: mesma familia
  estrutural de Craterhoof/Unnatural Growth/Goreclaw noutros decks da
  sessao (combate real nao modelado, sem P/T por permanente individual
  fora do agregado), nao "baixo valor" - genuinamente sem consequencia
  numerica capturavel neste modelo.
- Devocao a preto pros Go-Shintai (nenhuma tem essa clausula, N/A).
- Dryad of the Ilysian Grove / Yavimaya Cradle of Growth: fixacao de mana
  tratada via modelo generico total (nao pip a pip), sem efeito numerico
  direto alem de permitir 1 terreno extra por turno (Dryad) — implementado.
- Farewell: modal, mas sem oponente real todos os 4 modos (exile
  artifacts/creatures/enchantments/graveyards) sao proxy — mesmo que
  "exile enchantments" tecnicamente afetaria nossas proprias Shrines, a
  convencao desta biblioteca e nunca simular decisao simetrica/assimetrica
  sem oponente real, entao e tratada como interacao pura.
- Seedborn Muse: "Untap all permanents you control during EACH OTHER
  PLAYER'S untap step". ATUALIZADO em 2026-12-16 (a nota antiga dizia
  "genuinamente fora de escopo" porque o simulador so' avancava os SEUS
  turnos; isso era uma convencao do motor, nao um limite da carta, Regra #5):
  agora modelado atras de `MUSE_UNTAP_WINDOWS` (3 janelas por rodada, uma por
  oponente; ver o bloco de chaves de 2026-12-16 mais abaixo). Com a chave
  desligada o Muse volta a ser corpo vanilla, bit a bit como antes.
- Greater Auramancy / Sterling Grove (metade do shroud): "other
  enchantments you control have shroud" — protecao pura contra
  targeting de oponente; como este simulador nao modela NENHUMA acao do
  oponente contra nosso board (sem remocao/contramagia real vindo do
  outro lado), shroud nao tem efeito numerico possivel de capturar aqui,
  fora de escopo no modo goldfish; no modo de resiliencia (acoes de oponente
  modeladas) a lacuna continua: o shroud NAO e' modelado.
- Sphere of Safety (auditoria de checklist 2026-08-28, habilidades
  estaticas): oraculo real e' puramente defensivo — "Creatures can't
  attack you or planeswalkers you control unless their controller pays
  {X}..." — sem NENHUM efeito no proprio board/mana/draw. Como este
  simulador nao modela ataques de oponente contra nos, e' fora de
  escopo (o simulador nao modela ataques de oponente contra nos), tag
  "defense" e' so documentacional, corretamente sem dispatch.
- Enduring Vitality / Enduring Tenacity-style (auditoria de checklist
  2026-08-28): "When ~ dies, if it was a creature, return it to the
  battlefield... It's an enchantment" — clausula de resiliencia pos-
  morte. Este simulador nao mata criaturas nomeadas (sem sacrificio/
  remocao de permanentes proprios em lugar nenhum), entao essa clausula
  nunca teria janela real pra disparar — fora de escopo de verdade, nao
  so uma aproximacao.
"""

import collections
import copy
import json
import random
import re
import signal
import statistics
from collections import Counter
from dataclasses import dataclass, field
from typing import Optional


# ---------------------------------------------------------------------------
# Card database
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Card:
    name: str
    mv: int
    ctype: str
    tags: frozenset = field(default_factory=frozenset)


CARD_DB: dict[str, Card] = {}


def add(name, mv, ctype, tags=()):
    CARD_DB[name] = Card(name=name, mv=mv, ctype=ctype, tags=frozenset(tags))


COMMANDER = "Hei Bai, Forest Guardian"
add(COMMANDER, 4, "creature", {"commander", "legendary_creature"})

LEGENDARY_CREATURES = {
    COMMANDER, "Elesh Norn, Mother of Machines", "Sythis, Harvest's Hand",
    "Go-Shintai of Ancient Wars", "Go-Shintai of Hidden Cruelty",
    "Go-Shintai of Life's Origin", "Go-Shintai of Lost Wisdom",
    "Go-Shintai of Shared Purpose",
    # Achado real 2026-08-27 (usuario conferindo Thassa/Purphoros
    # especificamente): ambas sao "Legendary Enchantment Creature — God"
    # de verdade (Scryfall), mas estavam faltando aqui — o dobrador da
    # Annie Joins Up ("triggered ability of a legendary creature you
    # control") nunca se aplicava ao ping de dano da Purphoros nem ao
    # blink de end step da Thassa.
    "Purphoros, God of the Forge", "Thassa, Deep-Dwelling",
    "Go-Shintai of Boundless Vigor",   # candidata de 2026-12-16 (so' entra via `swap`): "Legendary Enchantment Creature — Shrine"
}

# --- Terrenos (35) ----------------------------------------------------------
FETCH_NAMES = {"Arid Mesa", "Bloodstained Mire", "Flooded Strand", "Marsh Flats",
               "Misty Rainforest", "Scalding Tarn", "Verdant Catacombs", "Windswept Heath"}
for n in FETCH_NAMES:
    add(n, 0, "land", {"fetch"})
for n in ["Abandoned Air Temple", "Badlands", "Bayou", "City of Brass", "Command Tower",
          "Hall of Heliod's Generosity", "Indatha Triome", "Ketria Triome", "Plateau",
          "Savannah", "Scrubland", "Taiga", "Tropical Island", "Tundra", "Underground Sea",
          "Yavimaya, Cradle of Growth", "Forest", "Island", "Mountain", "Plains", "Swamp"]:
    add(n, 0, "land", set())

# Achado real 2026-08-27 (revisao completa pedida pelo usuario, mesma
# classe de bugs do Ur-Dragon): terreno nunca entrava tapped neste
# simulador. Indatha Triome e Ketria Triome tem "This land enters
# tapped." incondicional no oraculo real (conferido via Scryfall) — os
# outros (originais ABUR, fetches, utilitarios) nao.
ETB_TAPPED_LANDS = {"Indatha Triome", "Ketria Triome"}

# Tipos basicos reais de cada terreno nao-fetch com subtipo (usado por
# Farseek/Nature's Lore/Three Visits — real restricao de tipo, achado
# real: o codigo anterior pegava QUALQUER terreno da biblioteca sem
# checar tipo nenhum).
LAND_BASIC_TYPES = {
    "Badlands": {"Swamp", "Mountain"}, "Bayou": {"Swamp", "Forest"},
    "Plateau": {"Mountain", "Plains"}, "Savannah": {"Forest", "Plains"},
    "Scrubland": {"Plains", "Swamp"}, "Taiga": {"Mountain", "Forest"},
    "Tropical Island": {"Forest", "Island"}, "Tundra": {"Plains", "Island"},
    "Underground Sea": {"Island", "Swamp"}, "Indatha Triome": {"Plains", "Swamp", "Forest"},
    "Ketria Triome": {"Forest", "Island", "Mountain"},
    "Forest": {"Forest"}, "Island": {"Island"}, "Mountain": {"Mountain"},
    "Plains": {"Plains"}, "Swamp": {"Swamp"},
}

# Terrenos BASICOS de verdade (usado por Cultivate/Aang's Journey —
# "search for a basic land CARD", nao alcanca duais/triomes com o tipo).
BASIC_LAND_NAMES = {"Forest", "Island", "Mountain", "Plains", "Swamp"}

# Fetchlands reais -- correcao de 2026-10-05 (varredura mecanica de fetches, `varredura-2026-10-05/resumos/audit_fetch_ANTES.txt`; mesma classe do Megatron: Evolving Wilds/Terramorphic/Rocky Tar Pit).
# Antes: a fetch era um terreno que ficava em campo como dual estatica (ou, no Nekusar, pagava a vida mas ficava em campo): sem sacrificio, sem busca, sem thinning da biblioteca.
# Oraculo: "{T}, Pay 1 life, Sacrifice this land: Search your library for a X or Y card, put it onto the battlefield, then shuffle." Agora: ao jogar a fetch ela e' sacrificada (vai pro cemiterio), paga 1 de vida,
# a biblioteca perde um terreno do tipo certo (basico OU dual tipada, por SUBTIPO) que entra em campo pelas regras de entrada do deck. Politica de escolha: terreno que entra desvirado (e sem pagar vida),
# nao-basico antes de basico (preserva os basicos pro Cultivate/Aang's Journey/Kodama's Reach, que so' buscam basico) e, por ultimo, o que entra virado (Triomes). Sem alvo na biblioteca a fetch fica em campo (comportamento antigo; contado em `fetch_no_target_total`, esperado ~0).
# O "shuffle" do oraculo NAO e' modelado: o estado deste simulador nao tem RNG (so' `interaction_rng` no modo de resiliencia) e a biblioteca ja' e' uma permutacao aleatoria; embaralhar de novo so' mudaria algo se um tutor/scry tivesse posto uma carta no topo entre a compra e a jogada de terreno, o que a ordem do turno impede.
# Com a chave em False o comportamento antigo volta bit a bit.
FETCH_LANDS_ENABLED = True
FETCH_TYPES = {'Arid Mesa': {'Mountain', 'Plains'}, 'Bloodstained Mire': {'Mountain', 'Swamp'}, 'Flooded Strand': {'Island', 'Plains'}, 'Marsh Flats': {'Plains', 'Swamp'}, 'Misty Rainforest': {'Forest', 'Island'}, 'Scalding Tarn': {'Island', 'Mountain'}, 'Verdant Catacombs': {'Forest', 'Swamp'}, 'Windswept Heath': {'Forest', 'Plains'}}


def crack_fetch(state: "GameState", fetch: str):   # GameState e' definido mais abaixo no arquivo
    """Quebra a fetch recem-jogada: ver o cabecalho FETCH_LANDS_ENABLED."""
    searched = set(FETCH_TYPES[fetch])
    pool = [n for n in state.library if n in LAND_BASIC_TYPES and (LAND_BASIC_TYPES[n] & searched)]
    if not pool:
        state.fetch_no_target_total += 1
        return
    pick = min(pool, key=lambda n: (n in ETB_TAPPED_LANDS, n in BASIC_LAND_NAMES))
    state.life -= 1
    state.library.remove(pick)
    state.battlefield.remove(fetch)
    state.graveyard.append(fetch)
    state.battlefield.append(pick)
    if pick in ETB_TAPPED_LANDS:
        state.tapped_lands_this_turn += 1
    state.fetches_cracked_total += 1

# --- As 17 Shrines -----------------------------------------------------------
SHRINE_NAMES = {
    "Crescent Island Temple", "Honden of Life's Web", "Honden of Seeing Winds",
    "Kyoshi Island Plaza", "Northern Air Temple", "Sanctum of All",
    "Sanctum of Calm Waters", "Sanctum of Fruitful Harvest", "Sanctum of Shattered Heights",
    "Sanctum of Stone Fangs", "Southern Air Temple", "The Spirit Oasis",
    "Go-Shintai of Ancient Wars", "Go-Shintai of Hidden Cruelty", "Go-Shintai of Life's Origin",
    "Go-Shintai of Lost Wisdom", "Go-Shintai of Shared Purpose",
}
add("Crescent Island Temple", 4, "enchantment", {"shrine"})
add("Honden of Life's Web", 5, "enchantment", {"shrine"})
add("Honden of Seeing Winds", 5, "enchantment", {"shrine"})
add("Kyoshi Island Plaza", 4, "enchantment", {"shrine"})
add("Northern Air Temple", 1, "enchantment", {"shrine"})
add("Sanctum of All", 5, "enchantment", {"shrine"})
add("Sanctum of Calm Waters", 4, "enchantment", {"shrine"})
add("Sanctum of Fruitful Harvest", 3, "enchantment", {"shrine"})
add("Sanctum of Shattered Heights", 3, "enchantment", {"shrine"})
add("Sanctum of Stone Fangs", 2, "enchantment", {"shrine"})
add("Southern Air Temple", 4, "enchantment", {"shrine"})
add("The Spirit Oasis", 3, "enchantment", {"shrine"})
add("Go-Shintai of Ancient Wars", 3, "enchantment_creature", {"shrine", "legendary_creature"})
add("Go-Shintai of Hidden Cruelty", 4, "enchantment_creature", {"shrine", "legendary_creature"})
add("Go-Shintai of Life's Origin", 4, "enchantment_creature", {"shrine", "legendary_creature"})
add("Go-Shintai of Lost Wisdom", 2, "enchantment_creature", {"shrine", "legendary_creature"})
add("Go-Shintai of Shared Purpose", 4, "enchantment_creature", {"shrine", "legendary_creature"})

# --- Criaturas / payoffs ------------------------------------------------------
add("Argothian Enchantress", 2, "creature", {"enchant_cast_draw1"})
add("Birds of Paradise", 1, "creature", {"dork_flat1"})
add("Bloom Tender", 2, "creature", {"dork_vivid"})
add("Deadeye Navigator", 6, "creature", {"blink_soulbond"})
add("Displacer Kitten", 4, "creature", {"blink_on_noncreature_cast"})
add("Dryad of the Ilysian Grove", 3, "enchantment_creature", {"extra_land"})
add("Elesh Norn, Mother of Machines", 5, "creature", {"legendary_creature", "etb_doubler"})
add("Enduring Vitality", 3, "enchantment_creature", {"creatures_tap_any_color"})
add("Herald of the Pantheon", 2, "creature", {"enchant_cast_life1", "enchant_cost_reduce1"})
add("Purphoros, God of the Forge", 4, "enchantment_creature", {"creature_etb_damage"})
add("Sanctum Weaver", 2, "enchantment_creature", {"dork_scale_enchantments"})
add("Seedborn Muse", 5, "creature", {"untap_all"})
add("Sythis, Harvest's Hand", 2, "enchantment_creature", {"enchant_cast_draw1", "enchant_cast_life1", "legendary_creature"})
add("Thassa, Deep-Dwelling", 4, "enchantment_creature", {"blink_endstep"})
add("Weaver of Harmony", 2, "enchantment_creature", set())

# --- Encantamentos -------------------------------------------------------------
add("Annie Joins Up", 4, "enchantment", {"legendary_creature_doubler", "interaction"})
add("Destiny Spinner", 2, "enchantment_creature", set())
add("Enchantress's Presence", 3, "enchantment", {"enchant_cast_draw1"})
add("Greater Auramancy", 2, "enchantment", {"shroud_enchantments"})
add("Hallowed Haunting", 4, "enchantment", {"enchant_cast_spirit_token"})
add("In Search of Greatness", 2, "enchantment", {"upkeep_free_cast"})
add("Skybind", 5, "enchantment", {"skybind"})
add("Sphere of Safety", 5, "enchantment", {"defense"})
add("Sterling Grove", 2, "enchantment", {"shroud_enchantments", "enchant_tutor_sac"})
add("Teleportation Circle", 4, "enchantment", {"blink_endstep"})

# --- Interacao / protecao (proxy) ----------------------------------------------
add("An Offer You Can't Refuse", 1, "instant", {"interaction"})
add("Arcane Denial", 2, "instant", {"interaction"})
add("Dovin's Veto", 2, "instant", {"interaction"})
add("Ephemerate", 1, "instant", {"blink_rebound"})
add("Heroic Intervention", 2, "instant", {"interaction"})
add("Path to Exile", 1, "instant", {"interaction"})
add("Swan Song", 1, "instant", {"interaction"})
add("Swords to Plowshares", 1, "instant", {"interaction"})
add("Teferi's Protection", 3, "instant", {"interaction"})
add("Touch the Spirit Realm", 3, "enchantment", {"interaction"})
add("Waterbender's Restoration", 2, "instant", {"blink_x"})

# --- Ramp / tutores --------------------------------------------------------------
add("Aang's Journey", 2, "sorcery", {"land_tutor_kicker_shrine"})
add("Cultivate", 3, "sorcery", {"land_tutor2"})
add("Farewell", 6, "sorcery", {"interaction"})
# Aura Shards: ESTA na lista.md desde 2026-08-24 (entrou no lugar do Farewell, pedido do usuario);
# o teste comparativo `heibai_aurashards_test.py` foi o motivo do cadastro original. {1}{G}{W}, Enchantment.
# Game Changer (lista oficial da Wizards de 2026-12-14; `game-changers/LISTA-VIGENTE.md`). Oraculo real:
# "Whenever a creature you control enters, you may destroy target
# artifact or enchantment." SEM 'another' (dispara ate na propria
# criatura entrando, diferente do Purphoros) — efeito real implementado
# em creature_enters_hook().
add("Aura Shards", 3, "enchantment", set())
add("Farseek", 2, "sorcery", {"land_tutor1"})
add("Idyllic Tutor", 3, "sorcery", {"enchant_tutor_hand"})
add("Nature's Lore", 2, "sorcery", {"land_tutor1"})
add("Replenish", 4, "sorcery", {"replenish"})
add("Three Visits", 2, "sorcery", {"land_tutor1"})

# --- Rocks -----------------------------------------------------------------------
add("Arcane Signet", 2, "artifact", {"rock1"})
add("Sol Ring", 1, "artifact", {"rock2"})
add("The Mind Stone", 2, "artifact", {"rock1", "blink_endstep_harnessed"})

# --- Candidatas a substituta de Game Changer (rodada de 2026-12-16, pedido "Qual GC eu tiro do Hei Bai e pelo que eu troco?") ---------------------------------------------------------
# NENHUMA esta' na `lista.md`: so' entram em jogo via `swap=(sai, entra)` (A/B pareado, `library_with_swap`). Oraculo e rulings lidos ao vivo ANTES de implementar (Regra #3):
# `resultados-ab/2026-12-16-substitutos-gc/resumos/rulings_substitutas.md`. Cada carta tem TODAS as clausulas do oraculo modeladas ou documentadas (Regra #1); P/T e combate do JOGADOR nao
# sao modelados neste arquivo para NENHUMA carta (docstring do topo), o que e' dito em cada carta abaixo.
add("Honden of Infinite Rage", 3, "enchantment", {"shrine"})        # upkeep: dano a "any target" = numero de Shrines (proxy de dano, igual ao Go-Shintai of Ancient Wars)
add("Honden of Cleansing Fire", 4, "enchantment", {"shrine"})       # upkeep: ganha 2 de vida por Shrine
add("Honden of Night's Reach", 4, "enchantment", {"shrine"})        # upkeep: o oponente descarta 1 carta por Shrine (estado de oponente: so' contador)
add("Go-Shintai of Boundless Vigor", 2, "enchantment_creature", {"shrine", "legendary_creature"})   # Trample; fim de turno: paga {1} -> 1 contador +1/+1 na Shrine por Shrine
add("Sanctum of Tranquil Light", 1, "enchantment", {"shrine"})      # {5}{W}: tap target creature; custa {1} a menos por Shrine (so' o generico)
add("Cloudshift", 1, "instant", {"blink_creature_instant"})         # exila criatura sua e devolve (so' criatura; ficha nao volta)
add("Flicker of Fate", 2, "instant", {"blink_any_instant"})         # exila criatura OU encantamento seu e devolve (alcanca as Shrines)
add("Soulherder", 3, "creature", {"blink_endstep_soulherder"})      # fim de turno: exila OUTRA criatura sua e devolve; contador +1/+1 por criatura exilada
add("Eidolon of Blossoms", 4, "enchantment_creature", {"constellation_draw"})   # constellation: compra 1 quando ela OU outro encantamento seu entra
add("Setessan Champion", 3, "creature", {"constellation_draw"})     # constellation: +1/+1 e compra 1 quando um encantamento seu entra
add("Jukai Naturalist", 2, "enchantment_creature", {"enchant_cost_reduce1"})   # Lifelink; magia de encantamento custa {1} a menos
add("Chromatic Lantern", 3, "artifact", {"rock1"})                  # {T}: 1 mana de qualquer cor; terrenos ganham "{T}: any color" (cor nao modelada: modelo agregado)
add("Fellwar Stone", 2, "artifact", {"rock1"})                      # {T}: 1 mana de qualquer cor que um terreno de oponente produza (cor nao modelada)
add("Rampant Growth", 2, "sorcery", {"land_tutor1"})                # busca 1 basico, entra virado
add("Control Blank Artifact", 2, "artifact", set())                 # controle: artefato de MV2 sem habilidade (esperado ruim)
add("Control Blank Enchantment", 3, "enchantment", set())           # controle: encantamento de MV3 sem habilidade (esperado ruim; ainda dispara Enchantress/Kitten/Skybind)
# Controles "corpo generico no mesmo slot" dos 4 Game Changers cortaveis (decomposicao do valor do TEXTO: carta - corpo de mesmo tipo e custo). So' alcancaveis por `swap`.
add("Control Blank Creature 4", 4, "creature", set())               # controle do Displacer Kitten (MV4): criatura sem habilidade; ainda dispara Purphoros/Aura Shards ao entrar
add("Control Blank Creature 5", 5, "creature", set())               # controle do Seedborn Muse (MV5): idem
add("Control Blank Instant", 3, "instant", {"interaction"})         # controle da Teferi's Protection (MV3): instantanea sem texto, segurada na mao como ela (tag `interaction`: nunca conjurada pelo loop guloso)
# --- Rodada de 2026-12-17 (Daydream no lugar da Teferi's Protection). Oraculo e 7 rulings lidos ao vivo (Scryfall, igual ao cache): `resultados-ab/2026-12-17-daydream-no-lugar-da-teferis/resumos/rulings_daydream.md`.
# Daydream `{W}` Sorcery (SOS #9): "Exile target creature you control, then return that card to the battlefield under its owner's control with a +1/+1 counter on it. Flashback {2}{W}".
# Modelado: (1) alvo = criatura nao-ficha do meu campo (ficha exilada deixa de existir; `best_creature_to_reblink`), escolhido ao conjurar (BLINK_TARGET_AT_CAST) e devolvida NA HORA (nao e' blink adiado);
# (2) so' na fase principal (feitiço; o simulador so' conjura la'); (3) Flashback: do cemiterio por {2}{W} (3 de mana agregado), exilada depois de resolver (CR 702.34a), tambem dispara o Displacer Kitten ("whenever you cast
# a noncreature spell") em cada conjuracao; (4) o contador +1/+1 e' contado (`daydream_counters_total`) mas P/T nao e' modelado em NENHUMA carta deste arquivo (sem combate): nenhuma carta da lista le P/T de forma que o
# simulador rastreie (enumerado por script: `resumos/enumera_pt_contadores.txt`). Control Blank Sorcery: MV 1 sem texto, segurada na mao (tag `interaction`: nunca conjurada) = controle do Daydream.
add("Daydream", 1, "sorcery", {"blink_creature_sorcery_flashback"})
add("Control Blank Sorcery", 1, "sorcery", {"interaction"})         # controle do Daydream (MV1, `{W}`): feitico sem texto, segurado na mao como a carta que ele substitui
FLASHBACK_COSTS = {"Daydream": 3}   # Flashback {2}{W}: custo de mana agregado (o simulador nao rastreia pips)
CANDIDATAS = ("Honden of Infinite Rage", "Honden of Cleansing Fire", "Honden of Night's Reach", "Go-Shintai of Boundless Vigor", "Sanctum of Tranquil Light", "Cloudshift",
              "Flicker of Fate", "Soulherder", "Eidolon of Blossoms", "Setessan Champion", "Jukai Naturalist", "Chromatic Lantern", "Fellwar Stone", "Rampant Growth",
              "Control Blank Artifact", "Control Blank Enchantment", "Control Blank Creature 4", "Control Blank Creature 5", "Control Blank Instant",
              "Daydream", "Control Blank Sorcery")

# --- Token sintetico -------------------------------------------------------------
add("Shrine Token", 0, "enchantment_creature", {"shrine", "token"})
add("Monk Token", 0, "creature", {"token"})
add("Spirit Token", 0, "creature", {"token"})


LAND_NAMES = {n for n, c in CARD_DB.items() if c.ctype == "land"}
TOKEN_NAMES = {"Shrine Token", "Monk Token", "Spirit Token"}
# Otimizacao pura de velocidade (2026-12-17; nao muda nenhum resultado, bit-identidade conferida contra a versao anterior): `shrine_count` e' chamada dezenas de milhares de vezes por lote e com o blink da Hei Bai o campo
# chega a ~260 nomes (fichas); a pertinencia em conjunto pre-calculado e' ~6x mais rapida que `is_shrine` por elemento. CARD_DB nao muda depois do import.
SHRINE_NAMES = frozenset(n for n, c in CARD_DB.items() if "shrine" in c.tags)
CREATURE_ISH = {"creature", "enchantment_creature"}
# Achado real 2026-08-28 (auditoria de checklist - metricas basicas
# obrigatorias: ramp/draw/interaction/finisher). Nao havia nenhuma metrica
# agregada de RAMP ate agora (rocks/dorks so entravam no calculo turno-a-
# turno de mana, sem contador cumulativo de quantas pecas foram conjuradas).
RAMP_TAGS = {"rock1", "rock2", "dork_flat1", "dork_vivid", "dork_scale_enchantments"}

# Cores reais (Scryfall `colors`) de todo permanente nao-terreno do
# deck — usado por Bloom Tender ("For each color among permanents you
# control, add one mana of that color"). Achado real 2026-08-27: Bloom
# Tender estava fixa em 1 mana flat, documentada como aproximacao —
# um deck 5-cor com Enchantress/Shrines em campo facilmente tem 3-5
# cores distintas entre os permanentes por volta do turno 5-6,
# subestimando bastante o valor real da carta.
CARD_COLORS = {
    COMMANDER: frozenset({"G"}),
    "Crescent Island Temple": frozenset({"R"}), "Honden of Life's Web": frozenset({"G"}),
    "Honden of Seeing Winds": frozenset({"U"}), "Kyoshi Island Plaza": frozenset({"G"}),
    "Northern Air Temple": frozenset({"B"}), "Sanctum of All": frozenset({"B", "G", "R", "U", "W"}),
    "Sanctum of Calm Waters": frozenset({"U"}), "Sanctum of Fruitful Harvest": frozenset({"G"}),
    "Sanctum of Shattered Heights": frozenset({"R"}), "Sanctum of Stone Fangs": frozenset({"B"}),
    "Southern Air Temple": frozenset({"W"}), "The Spirit Oasis": frozenset({"U"}),
    "Argothian Enchantress": frozenset({"G"}), "Birds of Paradise": frozenset({"G"}),
    "Bloom Tender": frozenset({"G"}), "Deadeye Navigator": frozenset({"U"}),
    "Displacer Kitten": frozenset({"U"}), "Dryad of the Ilysian Grove": frozenset({"G"}),
    "Elesh Norn, Mother of Machines": frozenset({"W"}), "Enduring Vitality": frozenset({"G"}),
    "Go-Shintai of Ancient Wars": frozenset({"R"}), "Go-Shintai of Hidden Cruelty": frozenset({"B"}),
    "Go-Shintai of Life's Origin": frozenset({"G"}), "Go-Shintai of Lost Wisdom": frozenset({"U"}),
    "Go-Shintai of Shared Purpose": frozenset({"W"}), "Herald of the Pantheon": frozenset({"G"}),
    "Purphoros, God of the Forge": frozenset({"R"}), "Sanctum Weaver": frozenset({"G"}),
    "Seedborn Muse": frozenset({"G"}), "Sythis, Harvest's Hand": frozenset({"G", "W"}),
    "Thassa, Deep-Dwelling": frozenset({"U"}), "Weaver of Harmony": frozenset({"G"}),
    "Annie Joins Up": frozenset({"G", "R", "W"}), "Destiny Spinner": frozenset({"G"}),
    "Enchantress's Presence": frozenset({"G"}), "Greater Auramancy": frozenset({"W"}),
    "Hallowed Haunting": frozenset({"W"}), "In Search of Greatness": frozenset({"G"}),
    "Skybind": frozenset({"W"}), "Sphere of Safety": frozenset({"W"}),
    "Sterling Grove": frozenset({"G", "W"}), "Teleportation Circle": frozenset({"W"}),
    "Aura Shards": frozenset({"G", "W"}), "The Mind Stone": frozenset({"W"}),
    "Touch the Spirit Realm": frozenset({"W"}),
    "Monk Token": frozenset({"R"}), "Spirit Token": frozenset(), "Shrine Token": frozenset(),
    "Arcane Signet": frozenset(), "Sol Ring": frozenset(),
    # candidatas de 2026-12-16 (so' contam se entrarem via `swap`; Scryfall `colors`, conferido no cache)
    "Honden of Infinite Rage": frozenset({"R"}), "Honden of Cleansing Fire": frozenset({"W"}), "Honden of Night's Reach": frozenset({"B"}),
    "Go-Shintai of Boundless Vigor": frozenset({"G"}), "Sanctum of Tranquil Light": frozenset({"W"}), "Soulherder": frozenset({"W", "U"}),
    "Eidolon of Blossoms": frozenset({"G"}), "Setessan Champion": frozenset({"G"}), "Jukai Naturalist": frozenset({"G", "W"}),
    "Chromatic Lantern": frozenset(), "Fellwar Stone": frozenset(), "Control Blank Artifact": frozenset(), "Control Blank Enchantment": frozenset(),
    "Control Blank Creature 4": frozenset(), "Control Blank Creature 5": frozenset(), "Control Blank Instant": frozenset(),
    "Daydream": frozenset(), "Control Blank Sorcery": frozenset(),   # feiticos: nunca em campo (Bloom Tender nao as ve); entradas so' para o conjunto ficar completo
}


def is_creature_card(name: str) -> bool:
    return CARD_DB[name].ctype in CREATURE_ISH


def is_enchantment_card(name: str) -> bool:
    return CARD_DB[name].ctype in ("enchantment", "enchantment_creature")


def is_artifact_card(name: str) -> bool:
    return CARD_DB[name].ctype == "artifact"


def is_shrine(name: str) -> bool:
    return "shrine" in CARD_DB[name].tags


def is_legendary_creature(name: str) -> bool:
    return name in LEGENDARY_CREATURES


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

    lands_played_this_turn: int = 0
    lands_played_cap: int = 1
    mana_spent_this_turn: int = 0
    bonus_mana_pool: int = 0
    tapped_lands_this_turn: int = 0

    commander_in_play: bool = False
    commander_cast_turn: Optional[int] = None
    commander_cast_count: int = 0   # CR 903.8: casts da zona de comando (imposto de {2} por cast anterior); correcao de 2026-10-05
    fetches_cracked_total: int = 0   # correcao de 2026-10-05: fetchlands de fato quebradas (busca real)
    fetch_no_target_total: int = 0   # ... e fetches sem alvo na biblioteca (ficam em campo)
    tapped_land_first_plays_total: int = 0   # correcao de 2026-10-05: vezes em que T1/T2 jogou o terreno virado primeiro
    tapped_land_skipped_for_play_total: int = 0   # ... e vezes em que o ensaio mostrou que isso custaria uma jogada e jogou o desvirado

    ephemerate_rebound_pending: bool = False
    mind_stone_harnessed: bool = False
    creature_cast_turn: dict = field(default_factory=dict)
    pending_end_step_returns: list = field(default_factory=list)
    # --- Rodada de 2026-12-17 (pedido "E O QUE VC ACHA DE TROCAR TEFERI'S PROTECTION POR DAYDREAM?"): comandante que reentra (blink) e' OUTRO objeto (CR 400.7) e tem de repetir o ETB.
    commander_entered_turn: Optional[int] = None   # turno em que o objeto Hei Bai ATUAL entrou (cast, reanimacao ou blink); so' lido com BLINK_NEW_OBJECT_SICK
    commander_tapped: bool = False                 # Hei Bai ja' gastou o `{T}` da habilidade ativada desde o ultimo untap (meu untap ou janela do Seedborn Muse)
    commander_blinks_total: int = 0                # contadores so' de leitura (nao entram em decisao nenhuma)
    commander_etb_shrines_total: int = 0           # Shrines postas em campo pelo ETB do Hei Bai (cast OU blink)
    commander_blink_etb_shrines_total: int = 0     # ... so' as que vieram de um blink (zero no motor antigo)
    daydream_casts_total: int = 0
    daydream_flashbacks_total: int = 0
    daydream_counters_total: int = 0               # contadores +1/+1 postos pelo Daydream (P/T nao e' modelado: so' contador)

    # metrics -------------------------------------------------------------
    cards_drawn_extra: int = 0
    proxy_drain_total: int = 0
    proxy_damage_total: int = 0
    tokens_created_total: int = 0
    doubles_elesh_norn_total: int = 0
    doubles_sanctum_of_all_total: int = 0
    doubles_annie_total: int = 0
    blinks_total: int = 0
    shrine_reblinks_total: int = 0
    tutors_used_total: int = 0
    interaction_spells_cast_total: int = 0
    aura_shards_destroys_total: int = 0
    proxy_life_gained_total: int = 0
    # --- Candidatas de 2026-12-16: contadores NOVOS, zero sem as candidatas (so' leitura; nao entram na decisao de nada)
    shrine_counters_total: int = 0      # Go-Shintai of Boundless Vigor: contadores +1/+1 postos (P/T nao e' modelado)
    opp_discard_total: int = 0          # Honden of Night's Reach: cartas que os oponentes descartariam (estado de oponente: so' contador)
    tranquil_taps_total: int = 0        # Sanctum of Tranquil Light: ativacoes ("tap target creature", proxy)
    constellation_draws_total: int = 0  # Eidolon of Blossoms / Setessan Champion: compras por constellation
    tokens_ceased_total: int = 0        # TOKEN_CEASES_TO_EXIST: fichas que iriam ao cemiterio e deixam de existir (CR 111.7); so' contador (leitura)
    library_emptied: bool = False
    ramp_pieces_cast: int = 0
    # Go-Shintai of Life's Origin / Hall of Heliod's Generosity - ativadas
    # com {T}, uma vez por turno (ver comentario no dispatch abaixo).
    life_origin_reanimates_total: int = 0
    heliods_generosity_returns_total: int = 0
    # Achado real 2026-08-28 (usuario: "acrescente a variavel recursao...
    # em todos os decks"): Replenish nunca tinha contador nenhum (so o
    # efeito, sem metrica); Sanctum of All misturava recursao (ramo do
    # cemiterio) com tutor (ramo da biblioteca) no MESMO contador
    # tutors_used_total - categorias diferentes por definicao, separadas
    # aqui.
    replenish_returns_total: int = 0
    sanctum_of_all_graveyard_returns: int = 0

    # --- Modo opcional de resiliencia (portado do Megatron/Ur-Dragon, 2026-09-20)
    # `life` nunca e' lido/escrito pelo goldfish padrao (este arquivo nunca
    # rastreou vida nenhuma, "combate real nao modelado" documentado no
    # topo) -- existe aqui SO' pro modo de resiliencia.
    interaction_rng: Optional[random.Random] = None
    life: int = 40
    smart_wipes_total: int = 0
    smart_wipe_log: list = field(default_factory=list)
    smart_artifact_wipes_total: int = 0
    smart_artifact_wipe_log: list = field(default_factory=list)
    smart_enchantment_wipes_total: int = 0
    smart_enchantment_wipe_log: list = field(default_factory=list)
    smart_removals_total: int = 0
    smart_removal_log: list = field(default_factory=list)
    smart_attacks_taken_total: int = 0
    smart_attack_log: list = field(default_factory=list)
    smart_discards_total: int = 0
    smart_discard_log: list = field(default_factory=list)
    smart_counters_total: int = 0
    smart_counter_log: list = field(default_factory=list)
    smart_graveyard_wipes_total: int = 0
    smart_graveyard_wipe_log: list = field(default_factory=list)
    graveyard_wipe_used: bool = False
    smart_graveyard_snipes_total: int = 0
    smart_graveyard_snipe_log: list = field(default_factory=list)
    enduring_vitality_enchantment_only: bool = False
    wiped_this_round: bool = False  # achado real do usuario 2026-09-20 (2a rodada): board wipe e' simetrico -- vale pra toda a rodada, nao so' o turno do oponente que fez o wipe. Reset em simulate_one_with_interaction() no inicio de cada rodada. Mesmo padrao do Megatron/Ur-Dragon.
    # --- Rodada de 2026-12-16 (Seedborn Muse / respostas de protecao / troca de carta): campos NOVOS, neutros com as chaves desligadas
    muse_windows_total: int = 0                 # janelas de untap do Seedborn Muse que de fato rodaram (uma por oponente por rodada)
    muse_window_mana_spent_total: int = 0       # mana gasto DENTRO das janelas (nao entra em `mana_spent_this_turn`: o turno proprio nao e' alterado)
    hold_reserve: int = 0                       # mana segurado no MEU turno para uma resposta de protecao (politica `reserve`); sempre 0 fora do meu turno
    phased_out_this_round: bool = False         # Teferi's Protection ja' resolveu nesta rodada: os meus permanentes estao fora de fase ate' o meu proximo turno
    protection_cards_cast_total: int = 0        # cartas de protecao/contramagica realmente usadas como resposta
    protection_events_nullified_total: int = 0  # eventos do oponente (wipe/remocao/contramagica do comandante) anulados por uma resposta
    phase_nullified_events_total: int = 0       # eventos anulados porque a Teferi's Protection da mesma rodada ja' estava em efeito
    protection_log: list = field(default_factory=list)


def draw_cards(state: GameState, n: int):
    for _ in range(n):
        if state.library:
            state.hand.append(state.library.pop(0))
            state.cards_drawn_extra += 1
        else:
            state.library_emptied = True


def shrine_count(state: GameState) -> int:
    return sum(map(SHRINE_NAMES.__contains__, state.battlefield))


def gain_life(state: GameState, n: int):
    state.proxy_life_gained_total += n


def proxy_drain(state: GameState, n: int):
    state.proxy_drain_total += n


def proxy_damage(state: GameState, n: int):
    state.proxy_damage_total += n


def create_tokens(state: GameState, token_name: str, n: int):
    for _ in range(n):
        state.battlefield.append(token_name)
        state.tokens_created_total += 1
        if is_shrine(token_name):
            shrine_enters(state, token_name, is_token=True)
        if is_creature_card(token_name):
            creature_enters_hook(state, token_name, is_token=True)
        if is_enchantment_card(token_name):
            enchantment_entered_extra(state, token_name)   # constellation (Eidolon/Setessan) e, com a chave, Skybind: o Shrine Token tambem e' encantamento entrando


# Rodada de 2026-12-16: gatilho "whenever an enchantment you control enters" (constellation, Skybind) ligado em TODOS os pontos de entrada (carta, ficha, reentrada por blink).
# Antes o Skybind so' disparava em `enter_battlefield` (carta): a Shrine Token (Go-Shintai of Life's Origin, Hei Bai nao) e o encantamento que reentra por blink nunca o disparavam (Regra #10 do CLAUDE.md,
# classe "gatilho compartilhado ligado so' em alguns dos pontos"). Ruling das candidatas (Eidolon of Blossoms 2014-04-26, Setessan Champion 2020-01-24): "A constellation ability triggers whenever an enchantment
# enters the battlefield under your control for any reason. Enchantments with other card types, such as enchantment creatures, will also cause constellation abilities to trigger."
# CONSTELLATION_ALL_ENTRIES: chave so' do Skybind (carta da lista); as candidatas constellation sempre usam todos os pontos. False = comportamento antigo do Skybind, bit a bit.
CONSTELLATION_ALL_ENTRIES = True
ENCH_REDUCTION_GENERIC_ONLY = True   # a reducao "{1} less" (Herald of the Pantheon, Jukai Naturalist) so' abate GENERICO (CR 601.2f); False = o antigo `max(0, mv - 1)`, que reduzia tambem o custo colorido
# --- Rodada de 2026-12-17 (pedido "E O QUE VC ACHA DE TROCAR TEFERI'S PROTECTION POR DAYDREAM?"): o motor de blink nunca repetia o ETB do Hei Bai (classe (u) da Regra #10 do CLAUDE.md). Sete chaves, TODAS
# padrao ligadas; com as sete desligadas (False / "off") o arquivo se comporta bit a bit como o snapshot `resultados-ab/2026-12-17-daydream-no-lugar-da-teferis/codigo/heibai_goldfish_v1_antes.py`
# (= `resultados-ab/2026-12-16-substitutos-gc/` apos o commit a44b5d9). Regras/oraculos lidos ao vivo: `resultados-ab/2026-12-17-daydream-no-lugar-da-teferis/resumos/` (Daydream, Hei Bai, Kitten, Ephemerate...).
#
# COMMANDER_ETB_ON_BLINK  (REGRA DO JOGO): "When Hei Bai enters, reveal cards from the top of your library until you reveal a Shrine card. You may put that card onto the battlefield. Then shuffle."
#   Reentrar por blink e' ENTRAR (objeto novo, CR 400.7), entao o gatilho dispara de novo (Elesh Norn e Annie Joins Up dobram como no cast). Antes o ETB so' existia dentro de `enter_battlefield`
#   e a reentrada por `_reenter_from_blink` nao o chamava: teste dirigido `blink_permanent(state, COMMANDER)` deixava biblioteca e campo inalterados.
# BLINK_NEW_OBJECT_SICK   (REGRA DO JOGO): a criatura que reentra e' outro objeto: CR 302.6 ("can't be activated unless the creature has been under its controller's control continuously since their
#   most recent turn began") vale de novo. Antes `_reenter_from_blink` nao atualizava `creature_cast_turn` (dorks blinkados seguiam produzindo mana) e a Hei Bai usava so' o turno do PRIMEIRO cast
#   (`commander_cast_turn`): uma Hei Bai recastada (morreu no modo de resiliencia) ou blinkada ativava a habilidade `{T}` no mesmo turno. Agora `commander_entered_turn` e' o turno da entrada ATUAL.
# BLINK_PREFERS_COMMANDER (POLITICA MINHA, declarada; tres valores medidos): "off" = os pickers de blink so' escolhem a Hei Bai quando Purphoros/Aura Shards a tornam alvo generico (antigo); "safe" = a Hei Bai
#   vem primeiro (o ETB dela poe uma Shrine em campo) menos quando exila-la custaria a ativacao `{W}{U}{B}{R}{G}, {T}` do turno (ver `commander_can_activate_now`); "always" = sempre que ha' Shrine na biblioteca (teto).
# BLINK_PASS2             (POLITICA MINHA): com "safe", depois de `do_hei_bai_activated` o `main_phase` repete a passagem dos blinks (Deadeye Navigator, magias de blink na mao e Daydream com flashback) para que o
#   piloto ative primeiro e so' depois exile; o mesmo na janela do Seedborn Muse. Sem isso "safe" deixa magias de blink na mao sem alvo.
# BLINK_TARGET_AT_CAST    (REGRA DO JOGO): o alvo de uma magia de blink e' escolhido ao conjura-la (CR 601.2c); o gatilho do Displacer Kitten ("whenever you cast a noncreature spell") resolve ANTES da magia e, se
#   exilasse o mesmo permanente, o alvo da magia viraria objeto novo e a magia falharia (ilegal). Com a chave a magia escolhe primeiro e o Kitten mira outra coisa. Antes o alvo era escolhido na resolucao, depois do Kitten.
# BLINK_X_NO_TOKENS       (REGRA DO JOGO): Waterbender's Restoration com Purphoros/Aura Shards em campo exilava TODAS as criaturas, fichas incluidas, e as devolvia no end step; a ficha exilada deixa de existir (CR 111.7;
#   `TOKEN_BLINK_FIX` nao cobria esse ramo).
# REBOUND_TRIGGERS_KITTEN (REGRA DO JOGO): "you may cast this card from exile without paying its mana cost" (rebound da Ephemerate, CR 702.88) e' CONJURAR: dispara o Displacer Kitten ("whenever you cast a noncreature spell").
COMMANDER_ETB_ON_BLINK = True
BLINK_NEW_OBJECT_SICK = True
BLINK_PREFERS_COMMANDER = "safe"   # "off" | "safe" | "always"
BLINK_PASS2 = True
BLINK_TARGET_AT_CAST = True
BLINK_X_NO_TOKENS = True
REBOUND_TRIGGERS_KITTEN = True
SHRINE_TOKEN_NOT_LEGENDARY = True   # a Shrine Token (1/1 incolor, Go-Shintai of Life's Origin) NAO e' lendaria: nao conta para "for each legendary enchantment you control" do Hei Bai; False = o antigo (contava)
TOKEN_CEASES_TO_EXIST = True   # CR 111.7/111.8: uma ficha que vai a outra zona que nao o campo deixa de existir e NAO e' carta no cemiterio. Antes `put_into_graveyard` empilhava 'Shrine Token'/'Spirit Token'/'Monk Token' no cemiterio e os consumidores de 'encantamento no cemiterio' (Go-Shintai of Life's Origin, Hall of Heliod's Generosity, Replenish, o exilio de cemiterio do oponente) tratavam a Shrine Token como carta: ela voltava ao campo, ia ao topo da biblioteca e era COMPRADA/descartada como carta (KeyError em `effective_cost` na semente 7.004.573 do lote de finais); False = comportamento antigo, bit a bit


def constellation_draw(state: GameState):
    """Eidolon of Blossoms / Setessan Champion: compra 1 por gatilho; Elesh Norn, Mother of Machines dobra (o gatilho e' causado por um permanente entrando). Nenhuma das duas e' lendaria (Annie nao dobra).
    O contador +1/+1 do Setessan Champion nao e' modelado (P/T de criatura nao e' rastreado neste arquivo)."""
    for src in ("Eidolon of Blossoms", "Setessan Champion"):
        if src in state.battlefield:
            for _ in range(resolve_times(state, src, True, False, False)):
                draw_cards(state, 1)
                state.constellation_draws_total += 1


def enchantment_entered_extra(state: GameState, name: str):
    """Pontos de entrada que NAO passam por `enter_battlefield` (ficha, blink): constellation sempre; Skybind so' com `CONSTELLATION_ALL_ENTRIES`."""
    if CONSTELLATION_ALL_ENTRIES:
        on_any_enchantment_enters(state, name)
    constellation_draw(state)


# ---------------------------------------------------------------------------
# Dobras de gatilho — tres fontes distintas, nao confundir
# ---------------------------------------------------------------------------

def resolve_times(state: GameState, source_name: str, is_etb_caused: bool,
                   is_shrine_triggered: bool, is_legendary_creature_triggered: bool) -> int:
    times = 1
    if is_etb_caused and "Elesh Norn, Mother of Machines" in state.battlefield:
        times += 1
        state.doubles_elesh_norn_total += 1
    if (is_shrine_triggered and source_name != "Sanctum of All"
            and "Sanctum of All" in state.battlefield and shrine_count(state) >= 6):
        times += 1
        state.doubles_sanctum_of_all_total += 1
    if is_legendary_creature_triggered and "Annie Joins Up" in state.battlefield:
        times += 1
        state.doubles_annie_total += 1
    return times


# ---------------------------------------------------------------------------
# Motor central de Shrine — dispatch de ETB
# ---------------------------------------------------------------------------

def _monk_tokens(state, n):
    create_tokens(state, "Monk Token", n)


def _spirit_tokens(state, n):
    create_tokens(state, "Spirit Token", n)


def _tutor_basics_tapped(state, n):
    for _ in range(n):
        candidates = [c for c in state.library if c in BASIC_LAND_NAMES]
        if candidates:
            pick = candidates[0]
            state.library.remove(pick)
            state.battlefield.append(pick)
            state.tapped_lands_this_turn += 1  # Kyoshi Island Plaza: "put onto the battlefield tapped"


SHRINE_SELF_ETB = {
    "Crescent Island Temple": lambda state, sc: _monk_tokens(state, sc),
    "Honden of Life's Web": None,  # gatilho de upkeep, nao de ETB (ver upkeep_step)
    "Honden of Seeing Winds": None,  # idem
    "Kyoshi Island Plaza": lambda state, sc: _tutor_basics_tapped(state, sc),
    "Northern Air Temple": lambda state, sc: (proxy_drain(state, sc), gain_life(state, sc)),
    "Sanctum of All": None,  # so tem gatilho de upkeep (tutor) + o dobrador estatico
    "Sanctum of Calm Waters": None,  # gatilho de main phase
    "Sanctum of Fruitful Harvest": None,  # gatilho de main phase
    "Sanctum of Shattered Heights": None,  # habilidade ativada, nao ETB
    "Sanctum of Stone Fangs": None,  # gatilho de main phase
    "Southern Air Temple": lambda state, sc: None,  # +1/+1 counters, sem efeito numerico relevante pro goldfish (sem combate real)
    "The Spirit Oasis": lambda state, sc: draw_cards(state, sc),
    "Go-Shintai of Ancient Wars": None,  # habilidade paga de end step
    "Go-Shintai of Hidden Cruelty": None,  # idem
    "Go-Shintai of Lost Wisdom": None,  # idem
    "Go-Shintai of Shared Purpose": None,  # idem
}

SHRINE_OTHER_REACT = {
    "Crescent Island Temple": lambda state: _monk_tokens(state, 1),
    "Kyoshi Island Plaza": lambda state: _tutor_basics_tapped(state, 1),
    "Northern Air Temple": lambda state: (proxy_drain(state, 1), gain_life(state, 1)),
    "Southern Air Temple": lambda state: None,
    "The Spirit Oasis": lambda state: draw_cards(state, 1),
}


def shrine_enters(state: GameState, name: str, is_token: bool = False):
    """Chamado toda vez que UMA Shrine entra em campo (nomeada, token, ou
    reentrada via blink). `name` ja foi adicionado a state.battlefield
    antes desta chamada. sc (shrine_count) ja inclui a que entrou agora."""
    sc = shrine_count(state)

    fn = SHRINE_SELF_ETB.get(name)
    if fn is not None:
        times = resolve_times(state, name, True, True, is_legendary_creature(name))
        for _ in range(times):
            fn(state, sc)

    # Nota (revisao carta-a-carta 2026-08-27): iterar sobre `set(...)`
    # aqui e' seguro porque SHRINE_OTHER_REACT so tem chaves de Shrines
    # NOMEADAS (singleton neste formato — nunca duplicam), nunca "Shrine
    # Token"/"Spirit Token"/"Monk Token". Deduplicar nao muda o resultado.
    for reactor in (dict.fromkeys(state.battlefield) if DETERMINISTIC_SET_ORDER_ENABLED else set(state.battlefield)):   # dedup na ordem do campo, nao do hash
        if reactor == name:
            continue
        fn2 = SHRINE_OTHER_REACT.get(reactor)
        if fn2 is not None:
            times = resolve_times(state, reactor, True, True, is_legendary_creature(reactor))
            for _ in range(times):
                fn2(state)

    # Go-Shintai of Life's Origin: "Whenever ~ or another NONTOKEN Shrine
    # you control enters, create a token" — condicao propria (self OU
    # outra shrine nontoken), diferente do padrao generico acima.
    if "Go-Shintai of Life's Origin" in state.battlefield:
        self_trigger = (name == "Go-Shintai of Life's Origin")
        other_nontoken_trigger = (name != "Go-Shintai of Life's Origin" and not is_token and is_shrine(name))
        if self_trigger or other_nontoken_trigger:
            times = resolve_times(state, "Go-Shintai of Life's Origin", True, True, True)
            for _ in range(times):
                create_tokens(state, "Shrine Token", 1)

    if is_creature_card(name):
        creature_enters_hook(state, name, is_token)


def creature_enters_hook(state: GameState, name: str, is_token: bool):
    """Purphoros: 'Whenever another creature you control enters, deals 2
    damage to each opponent.' Sem condicao de devocao pro gatilho em si
    (so afeta se a propria Purphoros e criatura, irrelevante aqui).
    Achado real 2026-08-27 (usuario conferindo especificamente): Purphoros
    E' 'Legendary Enchantment Creature — God' — o 4o argumento de
    resolve_times() estava hardcoded False, entao o dobrador da Annie
    Joins Up nunca se aplicava a esse gatilho, quando deveria (a FONTE do
    gatilho, Purphoros, e' lendaria — e' exatamente o que Annie checa)."""
    if "Purphoros, God of the Forge" in state.battlefield and name != "Purphoros, God of the Forge":
        times = resolve_times(state, "Purphoros, God of the Forge", True, False, True)
        for _ in range(times):
            proxy_damage(state, 2)
    if "Aura Shards" in state.battlefield:
        # "Whenever a creature you control enters, you may destroy target
        # artifact or enchantment." SEM 'another' — dispara ate na propria
        # criatura entrando (nao e' o caso de Purphoros). Sem oponente
        # real, tratado como proxy: sempre escolhe usar (e opcional e sem
        # custo, nenhuma razao pra recusar num goldfish).
        times = resolve_times(state, "Aura Shards", True, False, False)
        for _ in range(times):
            state.aura_shards_destroys_total += 1
            state.interaction_spells_cast_total += 1


# ---------------------------------------------------------------------------
# Motor de conjuracao de encantamento
# ---------------------------------------------------------------------------

def on_cast_enchantment(state: GameState, name: str):
    for source in ("Argothian Enchantress", "Enchantress's Presence"):
        if source in state.battlefield:
            draw_cards(state, 1)  # nunca lendaria, nunca dobrada neste deck
    if "Sythis, Harvest's Hand" in state.battlefield:
        times = resolve_times(state, "Sythis, Harvest's Hand", False, False, True)
        for _ in range(times):
            gain_life(state, 1)
            draw_cards(state, 1)
    if "Herald of the Pantheon" in state.battlefield:
        gain_life(state, 1)
    if "Hallowed Haunting" in state.battlefield:
        spirits = sum(1 for n in state.battlefield if n == "Spirit Token")
        create_tokens(state, "Spirit Token", 1)
        # o token criado ja conta a si mesmo (X/X = spirits controlados no
        # momento em que RESOLVE, simplificado como "quantos ja tinha + 1")


def on_any_enchantment_enters(state: GameState, name: str):
    """Skybind — 'Constellation: whenever this or another enchantment you
    control enters, exile target NONENCHANTMENT permanent. Return that
    card to the battlefield... at the beginning of the NEXT END STEP.'
    Achado real 2026-08-27 (revisao completa): o filtro anterior (`n not
    in ("token",)`) comparava o NOME da carta com a string literal
    'token' — nunca batia com nada de verdade (nenhuma carta se chama
    assim), entao nao excluia token nenhum, E ainda incluia
    Shrines-criatura (Go-Shintai, que sao encantamento — alvo ILEGAL pro
    'nonenchantment' do oraculo real). Corrigido com o pool de alvo legal
    de verdade (ver best_nonenchantment_permanent_to_reblink). Dispara em
    CADA Shrine conjurada (Shrines sao encantamento), entao e' frequente
    neste deck.
    Achado real 2026-08-27 (2a revisao, mesmo dia — usuario pediu foco
    nas cartas ainda nao conferidas ponto a ponto): apesar do proprio
    docstring acima ja dizer "return at next end step", o codigo fazia
    blink atomico na hora (`blink_permanent()`) — exatamente a MESMA
    classe de bug ja corrigida no Waterbender's Restoration nesta mesma
    sessao, so que aqui passou despercebida porque a correcao do
    Waterbender's nao tinha ido conferir os outros efeitos de blink
    adiado do deck. Corrigido com o mesmo mecanismo:
    state.pending_end_step_returns, resolvido em end_step()."""
    if "Skybind" not in state.battlefield:
        return
    target = best_nonenchantment_permanent_to_reblink(state)
    if target and target in state.battlefield:
        state.battlefield.remove(target)
        state.pending_end_step_returns.append(target)


# ---------------------------------------------------------------------------
# Motor de blink
# ---------------------------------------------------------------------------

def best_shrine_to_reblink(state: GameState) -> Optional[str]:
    """Escolhe greedy a Shrine em campo com maior valor esperado de
    'self ETB' pra repiscar (prioriza as que escalam com shrine_count).
    TODAS as Shrines sao encantamentos — so alvo legal pra efeitos 'any
    nonland permanent' (The Mind Stone harnessed). NAO usar pra efeitos
    restritos a 'target creature' (ver best_creature_to_reblink) nem
    'target nonenchantment permanent' (ver
    best_nonenchantment_permanent_to_reblink) — achado real 2026-08-27,
    revisao completa: essa funcao era usada indiscriminadamente por TODOS
    os motores de blink, inclusive os restritos a criatura, fazendo o
    simulador repiscar alvos ilegais (Shrines puras nao sao criaturas)."""
    candidates = [n for n in state.battlefield if is_shrine(n) and SHRINE_SELF_ETB.get(n) is not None]
    if not candidates:
        # candidatas constellation (2026-12-16): com Eidolon of Blossoms/Setessan Champion em campo, QUALQUER Shrine nao-ficha que reentra compra 1 carta
        if "Eidolon of Blossoms" in state.battlefield or "Setessan Champion" in state.battlefield:
            others = [n for n in state.battlefield if is_shrine(n) and n not in TOKEN_NAMES]
            return others[0] if others else None
        return None
    priority = ["The Spirit Oasis", "Kyoshi Island Plaza", "Northern Air Temple", "Crescent Island Temple"]
    for p in priority:
        if p in candidates:
            return p
    return candidates[0]


def commander_can_activate_now(state: GameState) -> bool:
    """Hei Bai pode usar AGORA a habilidade `{W}{U}{B}{R}{G}, {T}` (esta' em campo, desvirada, sob meu controle desde o comeco do turno, ha' encantamento lendario e o mana restante paga
    os 5). Usado so' pela politica `BLINK_PREFERS_COMMANDER == "safe"`: nao exilar o comandante enquanto isso custaria a ativacao do turno."""
    if COMMANDER not in state.battlefield or state.commander_tapped:
        return False
    if state.commander_entered_turn is None or state.commander_entered_turn >= state.turn:
        return False
    return remaining_mana(state) >= 5 and legendary_enchantment_count(state) > 0


def commander_blink_target_ok(state: GameState, allow_forfeit: bool = False) -> bool:
    """Politica (MINHA, declarada) de alvo de blink: o ETB da Hei Bai poe uma Shrine da biblioteca em campo (CR 400.7: reentrar e' entrar), entao e' o alvo de maior valor quando ainda ha' Shrine
    na biblioteca. `BLINK_PREFERS_COMMANDER`: "off" = comportamento antigo (nunca escolhe a Hei Bai, salvo Purphoros/Aura Shards); "safe" = escolhe, MENOS quando isso custaria a ativacao
    `{W}{U}{B}{R}{G}, {T}` deste turno (um piloto ativa primeiro e so' depois exila; `main_phase` repete a passagem do blink depois da ativacao); "always" = sempre (teto da politica)."""
    if BLINK_PREFERS_COMMANDER == "off" or not COMMANDER_ETB_ON_BLINK or COMMANDER not in state.battlefield:
        return False
    if not any(is_shrine(n) for n in state.library):
        return False
    if BLINK_PREFERS_COMMANDER == "always" or allow_forfeit:
        return True   # `allow_forfeit`: o rebound da Ephemerate (conjurar de graca no upkeep ou perder a carta): melhor perder a ativacao que perder a carta
    return not commander_can_activate_now(state)


def _exs(exclude) -> tuple:
    """`exclude` aceita um nome, uma tupla de nomes ou None (BLINK_TARGET_AT_CAST: o gatilho do Displacer Kitten nao pode mirar o alvo ja' escolhido da magia)."""
    if exclude is None:
        return ()
    return (exclude,) if isinstance(exclude, str) else tuple(x for x in exclude if x)


def best_creature_to_reblink(state: GameState, exclude=None, allow_forfeit: bool = False) -> Optional[str]:
    """Alvos legais pra efeitos 'target creature you control' (Ephemerate,
    Waterbender's Restoration, Thassa Deep-Dwelling, soulbond do Deadeye
    Navigator). Das 17 Shrines, so os 5 Go-Shintai sao criaturas — e so
    Go-Shintai of Life's Origin tem ETB self de valor real (os outros 4
    so tem habilidade PAGA de end step, sem gatilho de entrada). Se
    Purphoros ou Aura Shards estiverem em campo, QUALQUER criatura
    entrando os dispara de novo — vale repiscar qualquer uma disponivel
    nesse caso, mesmo sem ETB proprio.

    2026-12-17: a propria Hei Bai (criatura) e' alvo legal e o ETB dela poe uma Shrine em campo; com `BLINK_PREFERS_COMMANDER` ela vem primeiro (ver `commander_blink_target_ok`)."""
    exs = _exs(exclude)
    creatures = [n for n in state.battlefield if is_creature_card(n) and n not in exs
                 and not (TOKEN_BLINK_FIX and n in TOKEN_NAMES)]   # TOKEN_BLINK_FIX: ficha exilada deixa de existir (ruling do Displacer Kitten/Ephemerate, 2022-06-10/2019-06-14)
    if not creatures:
        return None
    if COMMANDER in creatures and commander_blink_target_ok(state, allow_forfeit):
        return COMMANDER
    if "Go-Shintai of Life's Origin" in creatures:
        return "Go-Shintai of Life's Origin"
    if "Eidolon of Blossoms" in creatures:
        return "Eidolon of Blossoms"   # candidata de 2026-12-16: a propria Eidolon e' encantamento criatura; ao reentrar dispara a constellation dela (1 compra)
    if "Purphoros, God of the Forge" in state.battlefield or "Aura Shards" in state.battlefield:
        return creatures[0]
    return None


def best_nonland_permanent_to_reblink(state: GameState, exclude=None) -> Optional[str]:
    """The Mind Stone (harnessed): 'one OTHER target nonland permanent' —
    o unico motor de blink deste deck que alcanca as 12 Shrines puramente
    encantamento (as outras 5, Go-Shintai, tambem contam como criatura)."""
    exs = _exs(exclude)
    shrine = best_shrine_to_reblink(state)
    if COMMANDER not in exs and shrine != "The Spirit Oasis" and commander_blink_target_ok(state):
        return COMMANDER   # 2026-12-17: o ETB da Hei Bai poe uma Shrine em campo; so' a The Spirit Oasis (compra uma carta por Shrine) fica na frente
    if shrine and shrine not in exs:
        return shrine
    return best_creature_to_reblink(state, exclude=exclude)


def best_nonenchantment_permanent_to_reblink(state: GameState) -> Optional[str]:
    """Skybind: 'target NONENCHANTMENT permanent' — exclui as 17 Shrines
    inteiras (todas sao Legendary Enchantment[ Creature]) e qualquer
    outra enchantment creature (Shrine Token incluido). So terrenos,
    artefatos (Sol Ring/Signet/Mind Stone, sem ETB de valor) e criaturas
    PURAS (ctype == 'creature', nao 'enchantment_creature') sao alvo
    legal. Achado real 2026-08-27: a versao anterior filtrava por
    `n not in (\"token\",)` — comparando o NOME da carta com a string
    literal 'token', que nunca bate com nada (nenhuma carta se chama
    'token') — o filtro nunca excluia nada de verdade, e ainda incluia
    Shrines (incluindo Go-Shintai, que sao encantamento) como alvo, o
    que e' ilegal pelo oraculo real."""
    pure_creatures = [n for n in state.battlefield if CARD_DB[n].ctype == "creature"
                      and not (TOKEN_BLINK_FIX and n in TOKEN_NAMES)]
    if COMMANDER in pure_creatures and commander_blink_target_ok(state):
        return COMMANDER   # 2026-12-17: Skybind exila a Hei Bai e ela volta no proximo end step (ETB repetido); so' se isso nao custar a ativacao do turno
    if pure_creatures and ("Purphoros, God of the Forge" in state.battlefield
                            or "Aura Shards" in state.battlefield):
        return pure_creatures[0]
    return None  # terrenos/rocks nao tem ETB de valor nenhum pra justificar o alvo


def _reenter_from_blink(state: GameState, name: str):
    state.battlefield.append(name)
    if BLINK_NEW_OBJECT_SICK and is_creature_card(name):
        # CR 400.7 (objeto novo) + CR 302.6 (`{T}` so' se estiver sob o controle desde o comeco do turno): a criatura que reentra no meu turno nao produz mana de `{T}` nem ativa `{T}` ate' o proximo turno.
        state.creature_cast_turn[name] = state.turn
    if name == COMMANDER:
        state.commander_entered_turn = state.turn
        state.commander_tapped = False
        state.commander_blinks_total += 1
        if COMMANDER_ETB_ON_BLINK:
            commander_etb(state, from_blink=True)   # "When Hei Bai enters": reentrada por blink e' entrada (CR 400.7)
    if is_shrine(name):
        state.shrine_reblinks_total += 1
        shrine_enters(state, name, is_token=False)
    elif is_creature_card(name):
        creature_enters_hook(state, name, is_token=False)
    if is_enchantment_card(name):
        enchantment_entered_extra(state, name)   # constellation (e, com a chave, Skybind): encantamento que reentra e' encantamento entrando


def blink_permanent(state: GameState, name: str, source: str = ""):
    if name not in state.battlefield:
        return
    state.battlefield.remove(name)
    state.blinks_total += 1
    _reenter_from_blink(state, name)


# ---------------------------------------------------------------------------
# Mana
# ---------------------------------------------------------------------------

def enchantment_count(state: GameState) -> int:
    return sum(1 for n in state.battlefield if is_enchantment_card(n))


def rocks_mana(state: GameState) -> int:
    total = 0
    if "Sol Ring" in state.battlefield:
        total += 2
    if "Arcane Signet" in state.battlefield:
        total += 1
    if "The Mind Stone" in state.battlefield:
        total += 1
    # candidatas de 2026-12-16: cada uma e' {T}: Add one mana (cor nao modelada: modelo agregado; ver comentario da carta)
    if "Chromatic Lantern" in state.battlefield:
        total += 1
    if "Fellwar Stone" in state.battlefield:
        total += 1
    return total


def bloom_tender_colors(state: GameState) -> int:
    colors = set()
    for n in state.battlefield:
        colors |= CARD_COLORS.get(n, frozenset())
    return len(colors)


def dork_mana(state: GameState) -> int:
    """Achado real 2026-08-27 (usuario: "carta por carta, interacao por
    interacao"): NENHUM dork deste deck respeitava doenca de invocacao —
    Birds/Bloom Tender/Sanctum Weaver produziam mana no MESMO turno em
    que eram conjurados, sem haste real. Corrigido via
    `state.creature_cast_turn` (so pras 3 nomeadas, singleton — tokens
    ficam de fora dessa checagem especifica porque o battlefield e' uma
    lista de NOMES, nao de instancias unicas, entao nao da pra rastrear
    doenca de invocacao por token individual sem uma reforma maior;
    tratar token como sempre pronta e' um erro bem menor e limitado a 1
    turno por token, nao o jogo inteiro como era o bug das 3 nomeadas)."""
    total = 0
    already_tapped_sources = set()
    ready = lambda n: state.creature_cast_turn.get(n, -1) < state.turn
    if "Birds of Paradise" in state.battlefield and ready("Birds of Paradise"):
        total += 1
        already_tapped_sources.add("Birds of Paradise")
    if "Bloom Tender" in state.battlefield and ready("Bloom Tender"):
        # Achado real 2026-08-27: estava fixa em 1 mana flat, documentada
        # como aproximacao — oraculo real: "For each color among
        # permanents you control, add one mana of that color" (nao
        # aproximado, contagem real de cores distintas em campo).
        total += max(1, bloom_tender_colors(state))
        already_tapped_sources.add("Bloom Tender")
    if "Sanctum Weaver" in state.battlefield and ready("Sanctum Weaver"):
        # Achado real 2026-08-27: formula errada — "Add X mana... where X
        # is the number of enchantments you control", sem divisao por 2.
        # A versao anterior (`// 2`) subestimava pela metade, documentada
        # como "aproximacao conservadora" quando na verdade era so um
        # erro de formula.
        total += enchantment_count(state)
        already_tapped_sources.add("Sanctum Weaver")
    if "Enduring Vitality" in state.battlefield:
        # Achado real 2026-08-27: tag 'creatures_tap_any_color' nunca
        # implementada — "Creatures you control have '{T}: Add one mana
        # of any color.'" Cada criatura que ainda nao tem habilidade de
        # mana propria (Birds/Bloom Tender/Sanctum Weaver ja contadas
        # acima, sem dobrar) ganha +1 mana — nomeadas (singleton) checam
        # doenca de invocacao real; tokens (nome compartilhado entre
        # instancias) ficam sempre "prontas", aproximacao conservadora
        # documentada acima.
        creatures = [n for n in state.battlefield
                     if is_creature_card(n) and n not in already_tapped_sources
                     and (n in TOKEN_NAMES or ready(n))]
        total += len(creatures)
    return total


def total_mana(state: GameState) -> int:
    lands = sum(1 for n in state.battlefield if n in LAND_NAMES)
    lands -= state.tapped_lands_this_turn  # Triomes/tutores "tapped" jogados este turno
    return lands + rocks_mana(state) + dork_mana(state) + state.bonus_mana_pool


def remaining_mana(state: GameState) -> int:
    return max(0, total_mana(state) - state.mana_spent_this_turn - state.hold_reserve)


COMMANDER_TAX_ENABLED = True   # CR 903.8: o comandante recastado paga {2} a mais por cast anterior (antes: "sem taxa neste deck"; so' aparece no modo de resiliencia, onde ele morre)


# Mana GENERICO real (Scryfall `mana_cost`, cache `scryfall-cache/oracle-cache.json`; conferido por script em `testes/testes_dirigidos.py`) das magias de encantamento: "costs {1} less" so' abate generico (CR 601.2f;
# `references/goldfish-sim-card-rules.md`, "Reducao de custo so' abate mana GENERICO"). Rodada de 2026-12-16: o Herald of the Pantheon abatia 1 tambem de In Search of Greatness {G}{G}, Northern Air Temple {B},
# Sanctum of All {W}{U}{B}{R}{G}, Sterling Grove {G}{W} e Sythis {G}{W} (generico 0). Os 2 "Control Blank" sao sinteticos (custo todo generico).
GENERIC_COST_ENCHANTMENTS = {
    'Annie Joins Up': 1, 'Aura Shards': 1, 'Control Blank Enchantment': 3, 'Crescent Island Temple': 3, 'Destiny Spinner': 1, 'Dryad of the Ilysian Grove': 2, 'Eidolon of Blossoms': 2,
    "Enchantress's Presence": 2, 'Enduring Vitality': 1, 'Go-Shintai of Ancient Wars': 2, 'Go-Shintai of Boundless Vigor': 1, 'Go-Shintai of Hidden Cruelty': 3, "Go-Shintai of Life's Origin": 3,
    'Go-Shintai of Lost Wisdom': 1, 'Go-Shintai of Shared Purpose': 3, 'Greater Auramancy': 1, 'Hallowed Haunting': 2, 'Honden of Cleansing Fire': 3, 'Honden of Infinite Rage': 2,
    "Honden of Life's Web": 4, "Honden of Night's Reach": 3, 'Honden of Seeing Winds': 4, 'In Search of Greatness': 0, 'Jukai Naturalist': 0, 'Kyoshi Island Plaza': 3, 'Northern Air Temple': 0,
    'Purphoros, God of the Forge': 3, 'Sanctum Weaver': 1, 'Sanctum of All': 0, 'Sanctum of Calm Waters': 3, 'Sanctum of Fruitful Harvest': 2, 'Sanctum of Shattered Heights': 2,
    'Sanctum of Stone Fangs': 1, 'Sanctum of Tranquil Light': 0, 'Skybind': 3, 'Southern Air Temple': 3, 'Sphere of Safety': 4, 'Sterling Grove': 0, "Sythis, Harvest's Hand": 0,
    'Teleportation Circle': 3, 'Thassa, Deep-Dwelling': 3, 'The Spirit Oasis': 2, 'Touch the Spirit Realm': 2, 'Weaver of Harmony': 1,
}


def effective_cost(state: GameState, name: str) -> int:
    mv = CARD_DB[name].mv
    if is_enchantment_card(name):
        reducers = int("Herald of the Pantheon" in state.battlefield) + int("Jukai Naturalist" in state.battlefield)   # os dois: "Enchantment spells you cast cost {1} less"
        if reducers:
            if ENCH_REDUCTION_GENERIC_ONLY:
                mv -= min(reducers, GENERIC_COST_ENCHANTMENTS[name])
            else:
                mv = max(0, mv - reducers)
    if COMMANDER_TAX_ENABLED and name == COMMANDER:
        mv += 2 * state.commander_cast_count
    return mv


def can_cast(state: GameState, name: str) -> bool:
    return remaining_mana(state) >= effective_cost(state, name)


def spend_mana(state: GameState, n: int):
    state.mana_spent_this_turn += n


# ---------------------------------------------------------------------------
# Resolucao de ETB / cast
# ---------------------------------------------------------------------------

def search_land(state: GameState, eligible_types: set = None, basics_only: bool = False,
                 force_tapped: bool = False, to_battlefield: bool = True):
    """Busca real de terreno (achado 2026-08-27, revisao completa: o
    codigo anterior pegava QUALQUER terreno da biblioteca sem checar tipo
    — Farseek/Nature's Lore/Three Visits tem restricoes REAIS e
    diferentes entre si). Como o modelo de mana deste deck e' generico
    (nao pip a pip), a escolha de QUAL terreno nao muda a mana total —
    mas o status tapped muda, entao isso ainda importa de verdade."""
    if basics_only:
        candidates = [n for n in state.library if n in BASIC_LAND_NAMES]
    else:
        candidates = [n for n in state.library if n in LAND_BASIC_TYPES and (LAND_BASIC_TYPES[n] & eligible_types)]
    if not candidates:
        return None
    pick = candidates[0]
    state.library.remove(pick)
    if to_battlefield:
        state.battlefield.append(pick)
        if force_tapped or pick in ETB_TAPPED_LANDS:
            state.tapped_lands_this_turn += 1
    else:
        state.hand.append(pick)
    return pick


def resolve_instant_sorcery(state: GameState, name: str, spell_target: Optional[str] = None):
    """`spell_target`: alvo ja' escolhido ao conjurar (BLINK_TARGET_AT_CAST, CR 601.2c); None = escolhe aqui, na resolucao (antigo)."""
    tags = CARD_DB[name].tags
    if name == "Farseek":
        # "Search for a Plains, Island, Swamp, or Mountain card, put onto
        # the battlefield TAPPED." Alcanca duais/triomes com um desses 4
        # tipos, nunca Forest pura.
        search_land(state, eligible_types={"Plains", "Island", "Swamp", "Mountain"}, force_tapped=True)
    elif name in ("Nature's Lore", "Three Visits"):
        # "Search for a Forest card, put onto the battlefield." Sem
        # 'tapped' no oraculo — mas se o alvo elegivel for um Triome
        # (Indatha/Ketria, ambos Forest-tipados), ele entra tapped pelo
        # PROPRIO texto dele, nao pelo da tutora — search_land ja cobre
        # isso via ETB_TAPPED_LANDS.
        search_land(state, eligible_types={"Forest"})
    elif name == "Cultivate":
        # "Search for up to two BASIC land cards... one battlefield
        # tapped, other to hand." So basicas de verdade.
        search_land(state, basics_only=True, force_tapped=True, to_battlefield=True)
        search_land(state, basics_only=True, to_battlefield=False)
    elif name == "Rampant Growth":
        # candidata de 2026-12-16: "Search your library for a basic land card, put that card onto the battlefield tapped, then shuffle." So' basico de verdade; nao conta no land drop (ruling 2004-10-04).
        search_land(state, basics_only=True, force_tapped=True)
    elif "blink_creature_instant" in tags:
        # Cloudshift: "Exile target creature you control, then return that card to the battlefield under your control." Alvo so' criatura; ficha exilada nao volta (ruling 2018-03-16: `best_creature_to_reblink`
        # ja' exclui ficha com `TOKEN_BLINK_FIX`). Sem alvo de valor a carta nem e' conjurada (`main_phase`).
        target = spell_target if spell_target is not None else best_creature_to_reblink(state)
        if target:
            blink_permanent(state, target, source=name)
    elif "blink_creature_sorcery_flashback" in tags:
        # Daydream (2026-12-17): "Exile target creature you control, then return that card to the battlefield under its owner's control with a +1/+1 counter on it." Devolve NA HORA (nao e' blink
        # adiado); o contador +1/+1 entra no `daydream_counters_total` (P/T nao e' modelado). Alvo = criatura nao-ficha (ficha exilada deixa de existir, ruling 2026-03-20). Flashback/exilio: `cast_card`.
        target = spell_target if spell_target is not None else best_creature_to_reblink(state)
        if target and target in state.battlefield:
            blink_permanent(state, target, source=name)
            state.daydream_counters_total += 1
    elif "blink_any_instant" in tags:
        # Flicker of Fate: "Exile target creature or enchantment, then return it to the battlefield under its owner's control." Alcanca as Shrines (todas sao encantamento) e as criaturas; ficha nao volta (ruling 2020-01-24).
        target = spell_target if spell_target is not None else best_nonland_permanent_to_reblink(state)
        if target:
            blink_permanent(state, target, source=name)
    elif "land_tutor_kicker_shrine" in tags:
        # Aang's Journey: "Search for a basic land card... put into
        # HAND" (nao campo — sem status tapped relevante aqui). So
        # basicas de verdade (achado real: pegava qualquer terreno).
        search_land(state, basics_only=True, to_battlefield=False)
        if remaining_mana(state) >= 2:  # kicker {2}
            # Achado real 2026-08-27 (usuario conferindo especificamente):
            # o kicker nunca era PAGO de verdade — so checava se sobrava
            # mana, dava o bonus (tutor de Shrine) de graca, sem
            # `spend_mana`. Corrigido.
            spend_mana(state, 2)
            shrines_in_lib = [n for n in state.library if is_shrine(n)]
            if shrines_in_lib:
                pick = shrines_in_lib[0]
                state.library.remove(pick)
                state.hand.append(pick)
                state.tutors_used_total += 1
        gain_life(state, 2)
    elif "enchant_tutor_hand" in tags:
        pool = [n for n in state.library if is_enchantment_card(n)]
        if pool:
            best = max(pool, key=lambda n: CARD_DB[n].mv)
            state.library.remove(best)
            state.hand.append(best)
            state.tutors_used_total += 1
    elif "replenish" in tags:
        ench_in_gy = [n for n in state.graveyard if is_enchantment_card(n)]
        for n in ench_in_gy:
            state.graveyard.remove(n)
            enter_battlefield(state, n, from_hand=False)
            state.replenish_returns_total += 1
    elif "interaction" in tags:
        state.interaction_spells_cast_total += 1
    elif "blink_x" in tags:
        # Waterbender's Restoration: "Exile X target creatures you
        # control. Return those cards to the battlefield under their
        # owner's control at the beginning of the NEXT END STEP." Achado
        # real 2026-08-27 (usuario conferindo especificamente): retorno
        # e' ADIADO, nao um blink atomico — a versao anterior chamava
        # blink_permanent() na hora, dando o ETB (e a permanencia em
        # campo) imediatamente, antes do tempo real. Corrigido: exila
        # agora, enfileira o retorno pra end_step() resolver depois.
        # Achado real 2026-09-13 (auditoria oraculo-por-oraculo): X e'
        # pago tapando artefatos/criaturas ("waterbend X"), nao mana - sem
        # ataque/bloqueio modelado aqui, tapar criaturas nao tem custo real
        # nenhum, entao X escala com quantas criaturas valem a pena
        # exilar. Antes X ficava hardcoded em 1 (so a de maior valor),
        # perdendo o caso em que Purphoros/Aura Shards estao em campo - ai
        # CADA criatura reentrando dispara o gatilho delas de novo, entao
        # exilar todas de uma vez multiplica valor real (nao so 1).
        if "Purphoros, God of the Forge" in state.battlefield or "Aura Shards" in state.battlefield:
            targets = [n for n in state.battlefield if is_creature_card(n)
                       and not (BLINK_X_NO_TOKENS and n in TOKEN_NAMES)   # a ficha exilada deixa de existir (CR 111.7)
                       and not (n == COMMANDER and BLINK_PREFERS_COMMANDER == "safe" and COMMANDER_ETB_ON_BLINK and commander_can_activate_now(state))]   # "safe": nao exilar a Hei Bai se isso custa a ativacao do turno
        else:
            single = best_creature_to_reblink(state)
            targets = [single] if single else []
        for target in targets:
            if target in state.battlefield:
                state.battlefield.remove(target)
                state.pending_end_step_returns.append(target)
    elif "blink_rebound" in tags:
        # Achado real 2026-08-27: Ephemerate estava 100% morta — a tag
        # 'blink_rebound' nunca era checada em lugar nenhum (nem o blink
        # imediato do cast, nem o rebound eram implementados, apesar do
        # docstring do arquivo afirmar o contrario). "Exile target
        # creature you control, then return it." + Rebound (conjura de
        # graca no upkeep seguinte).
        target = spell_target if spell_target is not None else best_creature_to_reblink(state)
        if target:
            blink_permanent(state, target, source="Ephemerate")
        state.ephemerate_rebound_pending = True


def commander_etb(state: GameState, from_blink: bool = False):
    """Hei Bai, Forest Guardian: "When Hei Bai enters, reveal cards from the top of your library until you reveal a Shrine card. You may put that card onto the battlefield. Then shuffle."
    As cartas reveladas que NAO eram Shrine voltam pra biblioteca (nao vao pro cemiterio; mesma convencao ja usada nesta biblioteca pra "search... then shuffle": sem RNG real, so'
    devolvidas deterministicamente).

    Achado real 2026-08-27 (usuario: "reconfira carta por carta e interacao por interacao"): esse gatilho e' da PROPRIA Hei Bai (causado por ela mesma entrando) — nunca passava por
    resolve_times(). Elesh Norn ("se um permanente entrando causa um gatilho... dispara mais uma vez") e Annie Joins Up (Hei Bai e' criatura lendaria) podem dobrar isso se ja estiverem em
    campo quando a Hei Bai resolve — cada dobra revela e busca MAIS uma Shrine do topo da biblioteca.

    Extraido de `enter_battlefield` em 2026-12-17 (classe (u) da Regra #10 do CLAUDE.md: "gatilho compartilhado ligado so' em ALGUNS dos pontos de entrada"): o corpo e' o mesmo, mas agora
    a reentrada por blink (`_reenter_from_blink`) tambem o chama com `COMMANDER_ETB_ON_BLINK`. Antes dessa extracao o ETB so' existia em `enter_battlefield`, entao Ephemerate, Displacer Kitten,
    Deadeye Navigator, Thassa, Teleportation Circle, The Mind Stone, Waterbender's Restoration e Skybind NUNCA repetiam o ETB do Hei Bai (verificado por teste dirigido: biblioteca e campo
    inalterados depois de `blink_permanent(state, COMMANDER)`)."""
    times = resolve_times(state, COMMANDER, True, False, True)
    for _ in range(times):
        revealed = []
        found_shrine = None
        while state.library:
            top = state.library.pop(0)
            if is_shrine(top):
                found_shrine = top
                break
            revealed.append(top)
        state.library.extend(revealed)
        if found_shrine:
            state.commander_etb_shrines_total += 1
            if from_blink:
                state.commander_blink_etb_shrines_total += 1
            enter_battlefield(state, found_shrine, from_hand=False)


def enter_battlefield(state: GameState, name: str, from_hand: bool = True):
    if from_hand and name in state.hand:
        state.hand.remove(name)
    state.battlefield.append(name)
    if is_creature_card(name):
        # Achado real 2026-08-27 (usuario: "carta por carta, interacao
        # por interacao") — nenhum dork deste deck (Birds of
        # Paradise/Bloom Tender/Sanctum Weaver, e agora Enduring
        # Vitality) respeitava doenca de invocacao: todos produziam mana
        # no MESMO turno em que eram conjurados, sem haste real pra
        # justificar isso. Rastreado aqui, checado em dork_mana().
        state.creature_cast_turn[name] = state.turn
    if name == COMMANDER:
        state.commander_in_play = True
        state.commander_entered_turn = state.turn   # objeto novo a cada entrada (so' lido com BLINK_NEW_OBJECT_SICK)
        state.commander_tapped = False
        if state.commander_cast_turn is None:
            state.commander_cast_turn = state.turn
        commander_etb(state, from_blink=False)
    if is_enchantment_card(name):
        on_any_enchantment_enters(state, name)
        constellation_draw(state)
    if name == "Touch the Spirit Realm":
        # Achado real 2026-09-13 (auditoria oraculo-por-oraculo): "When
        # this enchantment enters, exile up to ONE target artifact or
        # creature until this leaves the battlefield" - "up to one" =
        # alvo opcional, diferente das outras cartas 'interaction' deste
        # deck (contramagia/remocao pura, que exigem alvo real pra
        # produzir qualquer valor e por isso ficam seguras na mao, nunca
        # conjuradas - ver excecao ja existente da Annie Joins Up no loop
        # de castables). Touch the Spirit Realm e' um ENCANTAMENTO
        # permanente que vale a pena conjurar mesmo SEM alvo (dispara o
        # pacote Enchantress/Sythis/Herald/Hallowed Haunting, conta pra
        # enchantment_count() da Sanctum Weaver) - so a clausula de exilar
        # e' proxy sem efeito de tabuleiro. Contado aqui como interacao
        # usada, mesma convencao das outras Go-Shintai/Aura Shards.
        state.interaction_spells_cast_total += 1
    if name == "Annie Joins Up":
        # Achado real 2026-09-13 (auditoria oraculo-por-oraculo): "When
        # Annie Joins Up enters, it deals 5 damage to target creature or
        # planeswalker an opponent controls" nunca disparava em lugar
        # nenhum - so o dobrador estatico dela (legendary_creature_doubler)
        # estava implementado. Proxy sem alvo real (regra 1 da sessao),
        # mas precisa ao menos contar como interacao usada - Elesh Norn
        # pode dobrar (causado por permanente entrando), Annie NAO dobra
        # a si mesma (fonte e' Annie, um Enchantment, nao uma criatura
        # lendaria - so aplicaria se a FONTE do gatilho fosse criatura).
        times = resolve_times(state, "Annie Joins Up", True, False, False)
        for _ in range(times):
            state.interaction_spells_cast_total += 1
    if is_shrine(name):
        shrine_enters(state, name, is_token=False)
    elif is_creature_card(name):
        creature_enters_hook(state, name, is_token=False)


BLINK_SPELL_TAGS = frozenset({"blink_creature_instant", "blink_creature_sorcery_flashback", "blink_rebound", "blink_any_instant"})


def _pick_blink_spell_target(state: GameState, tags) -> Optional[str]:
    """BLINK_TARGET_AT_CAST: o alvo da magia de blink e' escolhido ao conjura-la (CR 601.2c), pelo mesmo picker que a resolucao usava."""
    if tags & {"blink_creature_instant", "blink_creature_sorcery_flashback", "blink_rebound"}:
        return best_creature_to_reblink(state)
    if "blink_any_instant" in tags:
        return best_nonland_permanent_to_reblink(state)
    return None


def kitten_cast_trigger(state: GameState, avoid: Optional[str] = None):
    """Displacer Kitten (achado real 2026-08-27 — 100% nao implementada antes): "Whenever you cast a noncreature spell, exile up to one target NONLAND permanent you control, then return it."
    Dispara em QUASE TUDO neste deck (Shrines sao encantamentos = noncreature spell). Alvo tao amplo quanto The Mind Stone (qualquer permanente nao-terreno, inclui Shrines puramente
    encantamento). `avoid`: alvo da propria magia (BLINK_TARGET_AT_CAST): o gatilho resolve antes dela e nao pode mirar o mesmo permanente."""
    if "Displacer Kitten" not in state.battlefield:
        return
    target = best_nonland_permanent_to_reblink(state, exclude=("Displacer Kitten", avoid) if avoid else "Displacer Kitten")
    if target:
        blink_permanent(state, target, source="Displacer Kitten")


def cast_card(state: GameState, name: str, pay_cost: bool = True, from_graveyard: bool = False):
    """`from_graveyard`: conjuracao por Flashback (Daydream, `FLASHBACK_COSTS`): a carta vai a pilha ANTES de pagar (CR 601.2a), paga o custo de flashback e, ao sair da pilha, e' EXILADA e nao vai ao cemiterio (CR 702.34a)."""
    card = CARD_DB[name]
    cost = FLASHBACK_COSTS[name] if from_graveyard else effective_cost(state, name)
    if from_graveyard:
        state.graveyard.remove(name)
    if card.tags & RAMP_TAGS:
        state.ramp_pieces_cast += 1
    if pay_cost:
        spend_mana(state, cost)
    if COMMANDER_TAX_ENABLED and name == COMMANDER:
        # CR 903.8: a taxa conta o CAST da zona de comando, resolvendo ou nao (anulado tambem aumenta). Correcao de 2026-10-05: o comentario antigo dizia
        # "sem taxa de comandante neste deck", mas a Hei Bai e' criatura, morre no modo de resiliencia, volta a zona de comando e e' recastada.
        state.commander_cast_count += 1
    # Modo opcional de resiliencia (counterspell, 2026-09-20): mana ja'
    # foi gasta (cast real aconteceu) -- checa AQUI, antes de qualquer
    # resolucao (hand.remove/enter_battlefield/etc). Sem `interaction_rng`
    # (goldfish padrao), retorna False sempre, 0 impacto.
    if name == COMMANDER and try_smart_opponent_counter(state):
        return
    if name != COMMANDER and name in state.hand:
        state.hand.remove(name)

    if is_enchantment_card(name):
        on_cast_enchantment(state, name)

    if "enchant_tutor_sac" in card.tags:
        pass  # Sterling Grove: sacrificio e a ativada, nao o cast — tratado a parte

    if name in LAND_NAMES:
        state.battlefield.append(name)
        return

    # Displacer Kitten (achado real 2026-08-27 — 100% nao implementada
    # antes): "Whenever you cast a noncreature spell, exile up to one
    # target NONLAND permanent you control, then return it." Dispara em
    # QUASE TUDO neste deck (Shrines sao encantamentos = noncreature
    # spell). Alvo tao amplo quanto The Mind Stone (qualquer permanente
    # nao-terreno, inclui Shrines puramente encantamento).
    spell_target = None
    if BLINK_TARGET_AT_CAST and card.ctype in ("instant", "sorcery") and card.tags & BLINK_SPELL_TAGS:
        spell_target = _pick_blink_spell_target(state, card.tags)
    if card.ctype not in CREATURE_ISH:
        kitten_cast_trigger(state, avoid=spell_target)

    if card.ctype in ("instant", "sorcery"):
        if name == "Daydream":
            state.daydream_casts_total += 1
            if from_graveyard:
                state.daydream_flashbacks_total += 1
        resolve_instant_sorcery(state, name, spell_target=spell_target)
        if not from_graveyard:
            state.graveyard.append(name)   # flashback: exilada (CR 702.34a), nunca volta ao cemiterio
        return

    enter_battlefield(state, name, from_hand=False)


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
T1_MANA_GENERATORS = frozenset(('Birds of Paradise', 'Sol Ring'))
T1_MANA_GENERATORS_IMPORTANT = True
T1_ALL_ONE_DROPS_IMPORTANT = False
T1_POLICY_DIAG = False              # so' validacao: conta em T1_POLICY_CHANGES_ANYWHERE as escolhas em que a politica nova difere da anterior (inclusive em copias de ensaio a seco); nao muda o jogo
T1_POLICY_CHANGES_ANYWHERE = 0


def _tl_is_tapped(state, name: str) -> bool:
    return name in ETB_TAPPED_LANDS or (name == "Abandoned Air Temple" and not any(n in BASIC_LAND_NAMES for n in state.battlefield))


def _tl_develop(sim, log: list):
    """Fase de conjuracao pre-combate do turno: a mesma sequencia que o turno roda logo depois de `play_land`."""
    main_phase(sim)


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
        play_land(sim)
        mana_depois = total_mana(sim)   # T1_TAPPED_LAND_FIRST: o mana que o terreno recem-jogado da' neste turno (0 = virado)
        _tl_develop(sim, None)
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
    if len(cand) < 2 or not any(_tl_is_tapped(state, n) or (n in FETCH_TYPES) for n in cand):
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


def play_land(state: GameState):
    cap = 2 if "Dryad of the Ilysian Grove" in state.battlefield else 1
    if state.lands_played_this_turn >= cap:
        return
    lands_in_hand = [n for n in state.hand if n in LAND_NAMES]
    while lands_in_hand and state.lands_played_this_turn < cap:
        choice = tapped_first_pick(state, lands_in_hand)
        lands_in_hand.remove(choice)
        # Achado real 2026-08-28 (varredura exaustiva de oracle_text das 94
        # cartas): Abandoned Air Temple ("This land enters tapped unless you
        # control a basic land") nunca era checada - so Indatha/Ketria
        # Triome (tapped incondicional) estavam em ETB_TAPPED_LANDS. Checa
        # o battlefield ANTES desta land entrar (ela mesma nao e' basica).
        controls_basic = any(n in BASIC_LAND_NAMES for n in state.battlefield)
        state.hand.remove(choice)
        state.battlefield.append(choice)
        state.lands_played_this_turn += 1
        if choice in ETB_TAPPED_LANDS or (choice == "Abandoned Air Temple" and not controls_basic):
            state.tapped_lands_this_turn += 1
        if FETCH_LANDS_ENABLED and choice in FETCH_TYPES:
            crack_fetch(state, choice)


def do_sterling_grove_tutor(state: GameState):
    if "Sterling Grove" not in state.battlefield or remaining_mana(state) < 1:
        return
    pool = [n for n in state.library if is_enchantment_card(n)]
    if not pool:
        return
    best = max(pool, key=lambda n: CARD_DB[n].mv)
    state.library.remove(best)
    state.library.insert(0, best)
    spend_mana(state, 1)
    state.battlefield.remove("Sterling Grove")
    state.tutors_used_total += 1


OTHER_LEGENDARY_ENCHANTMENTS = {"Sythis, Harvest's Hand", "Purphoros, God of the Forge",
                                 "Thassa, Deep-Dwelling", "Annie Joins Up"}


def legendary_enchantment_count(state: GameState) -> int:
    """Hei Bai: "For each legendary enchantment you control". Toda Shrine IMPRESSA e' encantamento LENDARIO (type_line "Legendary Enchantment — Shrine"), mas a Shrine Token que o Go-Shintai of
    Life's Origin cria e' "a 1/1 colorless Shrine enchantment creature token": Shrine e encantamento, NAO lendaria (ela conta para "for each Shrine you control", nao para esta contagem).
    Achado de 2026-12-16 (Regra #10, classe (d): tipo conferido so' nas CARTAS, esquecendo as FICHAS que a lista cria): com a chave desligada a ficha contava (893 de 4.190 ativacoes em 2.000 partidas)."""
    if SHRINE_TOKEN_NOT_LEGENDARY:
        shrines = sum(1 for n in state.battlefield if is_shrine(n) and n not in TOKEN_NAMES)
    else:
        shrines = shrine_count(state)
    return shrines + sum(1 for n in OTHER_LEGENDARY_ENCHANTMENTS if n in state.battlefield)


def do_hei_bai_activated(state: GameState):
    """Achado real 2026-08-27 (revisao completa pedida pelo usuario) — a
    propria Hei Bai tem uma segunda habilidade nunca implementada:
    '{W}{U}{B}{R}{G}, {T}: For each legendary enchantment you control,
    create a 1/1 colorless Spirit creature token...' Custo = 5 mana
    (modelo generico) + tap — so 1x por turno (so tem 1 {T} pra gastar).
    Precisa nao ter doenca de invocacao (conjurada num turno anterior —
    esse simulador nao rastreia doenca de invocacao em geral, ja que
    nada mais usava {T}; aproximado aqui via commander_cast_turn)."""
    if (not state.commander_in_play or state.commander_cast_turn is None
            or state.commander_cast_turn >= state.turn):
        return
    if BLINK_NEW_OBJECT_SICK:
        # CR 302.6 + CR 400.7: vale o turno de entrada do objeto ATUAL (cast, reanimacao ou blink), nao so' o do primeiro cast; e' preciso estar em campo (Skybind/Waterbender's a exilam ate' o end step)
        if COMMANDER not in state.battlefield or state.commander_tapped:
            return
        if state.commander_entered_turn is None or state.commander_entered_turn >= state.turn:
            return
    if remaining_mana(state) < 5:
        return
    n = legendary_enchantment_count(state)
    if n <= 0:
        return
    spend_mana(state, 5)
    state.commander_tapped = True
    create_tokens(state, "Spirit Token", n)


def do_life_origin_reanimate(state: GameState):
    """Go-Shintai of Life's Origin: '{W}{U}{B}{R}{G}, {T}: Return target
    enchantment card from your graveyard to the battlefield.' Achado real
    2026-08-28 (varredura exaustiva de oracle_text das 94 cartas, pedido do
    usuario apos confirmar que a Correcao #7 nao tinha sido exaustiva): 100%
    ausente - so a ETB (criacao de token) estava implementada, essa segunda
    habilidade (recursao de encantamento) nunca. Precisa nao ter doenca de
    invocacao (e' uma criatura de verdade, CR 302.6) - reusa
    state.creature_cast_turn, ja rastreado genericamente em
    enter_battlefield() pra QUALQUER criatura. Reanima via enter_battlefield
    (nao cast_card) - nao e' um cast de spell, entao NAO dispara o pacote
    Enchantress (que reage a CONJURAR, nao a entrar), so os gatilhos de ETB
    reais (Skybind, o proprio dispatch de Shrine se o alvo for uma)."""
    name = "Go-Shintai of Life's Origin"
    if name not in state.battlefield:
        return
    if state.creature_cast_turn.get(name, -1) >= state.turn:
        return  # doenca de invocacao
    if remaining_mana(state) < 5:
        return
    pool = [n for n in state.graveyard if is_enchantment_card(n)]
    if not pool:
        return
    best = max(pool, key=lambda n: CARD_DB[n].mv)
    state.graveyard.remove(best)
    spend_mana(state, 5)
    enter_battlefield(state, best, from_hand=False)
    state.life_origin_reanimates_total += 1


def do_hall_of_heliods_generosity(state: GameState):
    """Hall of Heliod's Generosity: '{1}{W}, {T}: Put target enchantment
    card from your graveyard on top of your library.' Achado real
    2026-08-28 (varredura exaustiva): 100% ausente - so contava como
    terreno generico fixo (+1 mana incondicional em total_mana()). Usa o
    MESMO {T} da habilidade de mana propria dela ('{T}: Add C') - pra nao
    contar a mana da land 2x no mesmo turno (ela nao pode tap duas vezes),
    o custo efetivo cobrado aqui e' {1}{W} + 1 (a mana que ela deixaria de
    produzir usando o {T} nesta ability em vez do tap normal), mesmo
    padrao ja usado pro Phyrexian Tower no simulador do Edgar Markov."""
    if "Hall of Heliod's Generosity" not in state.battlefield:
        return
    if remaining_mana(state) < 3:
        return
    pool = [n for n in state.graveyard if is_enchantment_card(n)]
    if not pool:
        return
    best = max(pool, key=lambda n: CARD_DB[n].mv)
    state.graveyard.remove(best)
    state.library.insert(0, best)
    spend_mana(state, 3)
    state.heliods_generosity_returns_total += 1


def do_deadeye_navigator(state: GameState):
    """Soulbond: Deadeye precisa estar pareada com OUTRA criatura pra
    ativar a habilidade em qualquer uma das duas — alvo restrito a
    criatura (achado real 2026-08-27: usava best_shrine_to_reblink,
    repiscando Shrines puramente encantamento, alvo ilegal pro soulbond).
    Custo real: "{1}{U}: Exile this creature, then return it to the
    battlefield under its owner's control." Sem {T} - repetivel quantas
    vezes a mana permitir, nao uma vez so por turno (achado 2026-08-28,
    auditoria de checklist de mecanica)."""
    if "Deadeye Navigator" not in state.battlefield:
        return
    # Cap duro: repiscar Go-Shintai of Life's Origin pode criar Shrine Token(s),
    # que aumentam enchantment_count() e portanto a mana da Sanctum Weaver -
    # esse motor nao rastreia "ja usei essa fonte de mana este turno" por
    # permanente (so total_mana() recalculado toda vez), entao um loop sem
    # teto pode nunca esvaziar remaining_mana em board com essa combinacao.
    # 20 ativacoes/turno ja e' um valor generoso pra um goldfish heuristico.
    for _ in range(20):
        if remaining_mana(state) < 2:
            break
        target = best_creature_to_reblink(state, exclude="Deadeye Navigator")
        if not target:
            break
        spend_mana(state, 2)
        blink_permanent(state, target, source="Deadeye Navigator")


def do_endstep_blinks(state: GameState):
    # Thassa: "one OTHER target creature you control" — criatura, exclui
    # a si mesma. Teleportation Circle: "one target artifact or creature"
    # — artefatos deste deck (Sol Ring/Signet/Mind Stone) nao tem ETB de
    # valor, entao na pratica e' o mesmo pool de criatura. The Mind Stone
    # harnessed: "one OTHER target NONLAND permanent" — unico que alcanca
    # Shrines puramente encantamento. Achado real 2026-08-27: as 3
    # usavam best_shrine_to_reblink indiscriminadamente.
    if "Thassa, Deep-Dwelling" in state.battlefield:
        # Achado real 2026-08-27 (usuario conferindo especificamente):
        # Thassa E' "Legendary Enchantment Creature — God" — o proprio
        # gatilho dela (nao causado por ETB, e' "beginning of your end
        # step") nunca passava por resolve_times(), entao o dobrador da
        # Annie Joins Up nunca se aplicava aqui (source lendaria = exatamente
        # o que Annie checa).
        times = resolve_times(state, "Thassa, Deep-Dwelling", False, False, True)
        for _ in range(times):
            target = best_creature_to_reblink(state, exclude="Thassa, Deep-Dwelling")
            if target:
                blink_permanent(state, target, source="Thassa, Deep-Dwelling")
    if "Soulherder" in state.battlefield:
        # candidata de 2026-12-16: "At the beginning of your end step, you may exile another target creature you control, then return that card to the battlefield under its owner's control."
        # Gatilho de fase (nao causado por ETB, criatura nao lendaria): nem Elesh Norn nem Annie dobram. O contador +1/+1 por criatura exilada nao e' modelado (P/T).
        target = best_creature_to_reblink(state, exclude="Soulherder")
        if target:
            blink_permanent(state, target, source="Soulherder")
    if "Teleportation Circle" in state.battlefield:
        target = best_creature_to_reblink(state)
        if target:
            blink_permanent(state, target, source="Teleportation Circle")
    if "The Mind Stone" in state.battlefield and state.mind_stone_harnessed:
        target = best_nonland_permanent_to_reblink(state, exclude="The Mind Stone")
        if target:
            blink_permanent(state, target, source="The Mind Stone")


def do_ephemerate(state: GameState):
    """Rebound: 'At the beginning of your NEXT upkeep, you may cast this
    card from exile without paying its mana cost.' Chamada de
    upkeep_step() (achado real 2026-08-27: estava em end_step(), turno
    errado dentro do proprio ciclo). Alvo restrito a criatura."""
    if state.ephemerate_rebound_pending:
        if REBOUND_TRIGGERS_KITTEN:
            # CR 702.88a: o rebound e' CONJURAR a carta do exilio: dispara o Displacer Kitten (resolve antes) e o alvo da Ephemerate e' escolhido ao conjurar (BLINK_TARGET_AT_CAST).
            # Rebound e' de graca e se perde se nao for conjurado neste upkeep: com a Hei Bai como unico alvo util vale perder a ativacao do turno (`allow_forfeit`).
            target = best_creature_to_reblink(state)
            if target is None:
                target = best_creature_to_reblink(state, allow_forfeit=True)
            kitten_cast_trigger(state, avoid=target if BLINK_TARGET_AT_CAST else None)
            if target and target in state.battlefield:
                blink_permanent(state, target, source="Ephemerate (rebound)")
        else:
            target = best_creature_to_reblink(state)
            if target:
                blink_permanent(state, target, source="Ephemerate (rebound)")
        state.ephemerate_rebound_pending = False


def do_shrine_upkeep_triggers(state: GameState):
    sc = shrine_count(state)
    if "Honden of Life's Web" in state.battlefield:
        times = resolve_times(state, "Honden of Life's Web", False, True, False)
        for _ in range(times):
            create_tokens(state, "Spirit Token", sc)
    if "Honden of Seeing Winds" in state.battlefield:
        times = resolve_times(state, "Honden of Seeing Winds", False, True, False)
        for _ in range(times):
            draw_cards(state, sc)
    # candidatas de 2026-12-16 (so' em campo via `swap`): os tres Honden de upkeep. Cada um e' gatilho de Shrine nao lendaria-criatura: Sanctum of All dobra, Annie nao.
    if "Honden of Infinite Rage" in state.battlefield:
        for _ in range(resolve_times(state, "Honden of Infinite Rage", False, True, False)):
            proxy_damage(state, sc)    # "deals damage to any target equal to the number of Shrines you control": mesma convencao do Go-Shintai of Ancient Wars (alvo = jogador/oponente, dano proxy)
    if "Honden of Cleansing Fire" in state.battlefield:
        for _ in range(resolve_times(state, "Honden of Cleansing Fire", False, True, False)):
            gain_life(state, 2 * sc)   # "you gain 2 life for each Shrine you control"
    if "Honden of Night's Reach" in state.battlefield:
        for _ in range(resolve_times(state, "Honden of Night's Reach", False, True, False)):
            state.opp_discard_total += sc   # "target opponent discards a card for each Shrine you control": estado (mao) de oponente nao e' modelado; so' conta
    if "Sanctum of All" in state.battlefield:
        pool = [n for n in state.library if is_shrine(n)]
        pool_gy = [n for n in state.graveyard if is_shrine(n)]
        times = resolve_times(state, "Sanctum of All", False, True, False)
        for _ in range(times):
            if pool:
                pick = pool[0]
                state.library.remove(pick)
                enter_battlefield(state, pick, from_hand=False)
                state.tutors_used_total += 1
            elif pool_gy:
                pick = pool_gy[0]
                state.graveyard.remove(pick)
                enter_battlefield(state, pick, from_hand=False)
                state.sanctum_of_all_graveyard_returns += 1


def do_shrine_mainphase_triggers(state: GameState):
    sc = shrine_count(state)
    if "Sanctum of Calm Waters" in state.battlefield:
        times = resolve_times(state, "Sanctum of Calm Waters", False, True, False)
        for _ in range(times):
            draw_cards(state, sc)
            if state.hand:
                worst = min(state.hand, key=lambda n: effective_cost(state, n) if n not in LAND_NAMES else 0)
                state.hand.remove(worst)
                state.graveyard.append(worst)
    if "Sanctum of Fruitful Harvest" in state.battlefield:
        times = resolve_times(state, "Sanctum of Fruitful Harvest", False, True, False)
        for _ in range(times):
            state.bonus_mana_pool += sc
    if "Sanctum of Stone Fangs" in state.battlefield:
        times = resolve_times(state, "Sanctum of Stone Fangs", False, True, False)
        for _ in range(times):
            proxy_drain(state, sc)
            gain_life(state, sc)  # achado real 2026-08-27: faltava a metade "you gain X life" do oraculo


def do_go_shintai_endstep(state: GameState):
    sc = shrine_count(state)
    for name in ("Go-Shintai of Ancient Wars", "Go-Shintai of Hidden Cruelty",
                 "Go-Shintai of Lost Wisdom", "Go-Shintai of Shared Purpose"):
        if name not in state.battlefield or remaining_mana(state) < 1:
            continue
        spend_mana(state, 1)
        times = resolve_times(state, name, False, True, True)
        for _ in range(times):
            if name == "Go-Shintai of Ancient Wars":
                proxy_damage(state, sc)
            elif name == "Go-Shintai of Hidden Cruelty":
                state.interaction_spells_cast_total += 1
            elif name == "Go-Shintai of Lost Wisdom":
                # Achado real 2026-09-13 (auditoria oraculo-por-oraculo):
                # mill de oponente, sem efeito no nosso lado - mas as
                # outras 2 ativadas de Go-Shintai que tambem exigem alvo
                # de oponente (Hidden Cruelty, "destroy target creature";
                # Shattered Heights, dano) contam pra
                # interaction_spells_cast_total (mesma convencao "Regra 1"
                # documentada na sessao inteira); esta ficava de fora por
                # inconsistencia, nao por decisao deliberada. Corrigido.
                state.interaction_spells_cast_total += 1
            elif name == "Go-Shintai of Shared Purpose":
                create_tokens(state, "Spirit Token", sc)
    # candidatas de 2026-12-16
    if "Go-Shintai of Boundless Vigor" in state.battlefield:
        # "At the beginning of your end step, you may pay {1}. When you do, put a +1/+1 counter on target Shrine for each Shrine you control." Cada disparo (Annie e Sanctum of All dobram) paga o SEU {1}.
        # Os contadores nao tem efeito modelavel: P/T e combate do jogador nao sao rastreados neste arquivo (declarado no topo; vale para TODAS as criaturas). Conta so' o uso.
        for _ in range(resolve_times(state, "Go-Shintai of Boundless Vigor", False, True, True)):
            if remaining_mana(state) < 1:
                break
            spend_mana(state, 1)
            state.shrine_counters_total += shrine_count(state)
    if "Sanctum of Tranquil Light" in state.battlefield:
        # "{5}{W}: Tap target creature. This ability costs {1} less to activate for each Shrine you control." Reducao so' do generico (ruling 2020-06-23): custo minimo {W}. Habilidade ATIVADA (nao dobra).
        # Sem criatura de oponente modelada, usa so' o mana que sobrou do meu turno e conta como uso de interacao (proxy).
        for _ in range(10):
            cost = max(1, 6 - shrine_count(state))
            if remaining_mana(state) < cost:
                break
            spend_mana(state, cost)
            state.tranquil_taps_total += 1
            state.interaction_spells_cast_total += 1


def do_sanctum_shattered_heights(state: GameState):
    """Custo real: "{1}, Discard a land or Shrine card:" - sem {T},
    repetivel enquanto sobrar mana E carta descartavel na mao (achado
    2026-08-28, auditoria de checklist de mecanica - antes ativava so
    uma vez por turno)."""
    if "Sanctum of Shattered Heights" not in state.battlefield:
        return
    # Bound natural: descartaveis na mao (finito, ~7-10 cartas) - mesmo assim
    # um teto duro explicito, mesma cautela do Deadeye Navigator acima.
    for _ in range(20):
        if remaining_mana(state) < 1:
            break
        discardable = [n for n in state.hand if n in LAND_NAMES or is_shrine(n)]
        if not discardable:
            break
        spend_mana(state, 1)
        state.hand.remove(discardable[0])
        state.graveyard.append(discardable[0])
        times = resolve_times(state, "Sanctum of Shattered Heights", False, True, False)
        for _ in range(times):
            state.interaction_spells_cast_total += 1


def do_in_search_of_greatness(state: GameState):
    """Achado real 2026-08-27 (usuario conferindo especificamente): 2 bugs.
    (1) "greatest mana value among OTHER permanents you control" excluia
    a PROPRIA In Search of Greatness real — o codigo anterior incluia
    ela mesma no calculo de highest_mv, superestimando target_mv num
    board vazio (so ISOG em campo dava target_mv=3 em vez de 1).
    (2) "you may CAST a permanent spell... without paying its mana cost"
    — isso E' um cast de verdade (so sem pagar), precisa disparar os
    gatilhos de conjuracao (Enchantress package se for encantamento,
    Displacer Kitten se for nao-criatura) — o codigo anterior ia direto
    pra enter_battlefield(), pulando cast_card() inteiro e perdendo
    esses gatilhos. Corrigido chamando cast_card(..., pay_cost=False)."""
    if "In Search of Greatness" not in state.battlefield:
        return
    permanents_on_bf = [n for n in state.battlefield
                         if n not in LAND_NAMES and n != "In Search of Greatness"]
    highest_mv = max((CARD_DB[n].mv for n in permanents_on_bf), default=0)
    target_mv = highest_mv + 1
    pool = [n for n in state.hand
            if n not in LAND_NAMES and CARD_DB[n].ctype not in ("instant", "sorcery")
            and CARD_DB[n].mv == target_mv]
    if pool:
        pick = pool[0]
        cast_card(state, pick, pay_cost=False)


def _blink_instant_has_target(state: GameState, name: str) -> bool:
    """Candidatas Cloudshift/Flicker of Fate (2026-12-16): so' sao conjuradas com alvo legal de valor (criatura / criatura-ou-encantamento que o motor de blink escolheria). As cartas ja' da lista
    (Ephemerate, Waterbender's Restoration) continuam como sempre (conjuradas sem checar alvo): nao toquei no comportamento delas."""
    tags = CARD_DB[name].tags
    if not (tags & {"blink_creature_instant", "blink_creature_sorcery_flashback", "blink_any_instant"}):
        return True
    # o picker "safe" olha o mana que SOBRA depois de pagar a magia: avalia com o custo ja' somado (so' leitura; restaurado)
    cost = FLASHBACK_COSTS[name] if (name in FLASHBACK_COSTS and name in state.graveyard) else effective_cost(state, name)
    state.mana_spent_this_turn += cost
    try:
        if "blink_creature_instant" in tags or "blink_creature_sorcery_flashback" in tags:
            return best_creature_to_reblink(state) is not None
        return best_nonland_permanent_to_reblink(state) is not None
    finally:
        state.mana_spent_this_turn -= cost


def _ephemerate_waits(state: GameState, name: str) -> bool:
    """Politica "safe" (BLINK_PASS2): a Ephemerate e' instantanea, entao um piloto a segura ate' DEPOIS da ativacao da Hei Bai quando ela ainda pode ativar neste turno (senao o blink so' acharia alvo se
    gastasse a ativacao). Sem isso a carta seria conjurada sem alvo de valor e o rebound do upkeep seguinte repetiria o problema."""
    return (BLINK_PASS2 and BLINK_PREFERS_COMMANDER == "safe" and COMMANDER_ETB_ON_BLINK
            and "blink_rebound" in CARD_DB[name].tags and commander_can_activate_now(state))


def _cast_loop(state: GameState, only_blink: bool = False):
    """Laco guloso de conjuracao da fase principal (era o corpo de `main_phase`). `only_blink` = segunda passagem (BLINK_PASS2): so' magias de blink (incluindo o Flashback do Daydream)."""
    while True:
        # Achado real 2026-08-27 (mesma classe de bug ja corrigida no
        # Ur-Dragon): cartas 'interaction' (remocao/contramagia/protecao
        # — sem alvo real neste goldfish solo) eram conjuradas as cegas
        # pela IA gulosa, gastando carta+mana de graca e competindo por
        # prioridade cedo contra Enchantress/Shrines de verdade. Um
        # piloto real segura essas cartas ate ter alvo. EXCECAO: Annie
        # Joins Up tambem tem 'interaction' (ETB de 5 dano, proxy sem
        # efeito aqui) mas seu dobrador estatico de gatilho de criatura
        # lendaria E' real e modelado (resolve_times) — excluir ela
        # jogaria fora valor real que a carta realmente entrega.
        # Achado real 2026-09-13 (auditoria oraculo-por-oraculo): mesma
        # excecao se aplica a Touch the Spirit Realm - e' um Enchantment
        # PERMANENTE com "up to one" (alvo opcional) na propria remocao,
        # entao vale a pena conjurar so pelo corpo (Enchantress package +
        # enchantment_count), diferente das reativas puras (Path to
        # Exile, contramagia, etc) que so tem valor COM alvo real.
        castables = [n for n in state.hand if n not in LAND_NAMES and can_cast(state, n)
                     and ("interaction" not in CARD_DB[n].tags
                          or n in ("Annie Joins Up", "Touch the Spirit Realm"))
                     and (not only_blink or CARD_DB[n].tags & BLINK_SPELL_TAGS)
                     and not _ephemerate_waits(state, n)
                     and _blink_instant_has_target(state, n)]
        flashbacks = []
        if any(n in FLASHBACK_COSTS for n in state.graveyard):
            # Flashback (Daydream {2}{W}): so' depois de esgotadas as magias da mao (custa 3 para repetir o blink; um piloto desenvolve primeiro) e so' com alvo de valor
            flashbacks = [n for n in state.graveyard if n in FLASHBACK_COSTS and remaining_mana(state) >= FLASHBACK_COSTS[n]
                          and _blink_instant_has_target(state, n)]
        if not castables and not flashbacks:
            break
        if not castables:
            cast_card(state, flashbacks[0], from_graveyard=True)
            continue
        def prio(n):
            tags = CARD_DB[n].tags
            if tags & {"rock1", "rock2", "land_tutor1", "land_tutor2", "dork_flat1"}:
                group = 0
            elif n == "Touch the Spirit Realm":
                # Achado real 2026-09-13: agora castable (ver excecao acima),
                # mas so vale MENOS que o motor real de Shrines/encantamentos
                # (sem alvo real pra remocao, so o corpo + gatilho de
                # conjuracao) - um piloto real prioriza Shrine/engine e so
                # gasta mana sobrando nela, nao compete por custo igual.
                group = 2
            else:
                group = 1
            return (group, effective_cost(state, n))
        castables.sort(key=prio)
        cast_card(state, castables[0])


def main_phase(state: GameState):
    if not state.commander_in_play and can_cast(state, COMMANDER):
        cast_card(state, COMMANDER)

    do_sanctum_shattered_heights(state)
    do_deadeye_navigator(state)

    _cast_loop(state)

    do_sterling_grove_tutor(state)
    do_shrine_mainphase_triggers(state)
    do_hei_bai_activated(state)
    if BLINK_PASS2 and BLINK_PREFERS_COMMANDER == "safe" and COMMANDER_ETB_ON_BLINK:
        # segunda passagem do blink (politica "safe"): a ativacao da Hei Bai ja' foi tentada, entao exila-la nao custa mais a ativacao do turno
        do_deadeye_navigator(state)
        _cast_loop(state, only_blink=True)
    do_life_origin_reanimate(state)
    do_hall_of_heliods_generosity(state)


def end_step(state: GameState):
    do_go_shintai_endstep(state)
    do_endstep_blinks(state)
    if state.pending_end_step_returns:
        for name in state.pending_end_step_returns:
            state.blinks_total += 1
            _reenter_from_blink(state, name)
        state.pending_end_step_returns = []
    while len(state.hand) > 7:
        worst = min(state.hand, key=lambda n: effective_cost(state, n) if n not in LAND_NAMES else 0)
        state.hand.remove(worst)
        state.graveyard.append(worst)


def upkeep_step(state: GameState):
    do_shrine_upkeep_triggers(state)
    do_in_search_of_greatness(state)
    do_ephemerate(state)
    # Achado real 2026-09-13 (auditoria oraculo-por-oraculo): custo real
    # e' "{5}{W}, {T}: Harness" = 6 mana generico + o proprio {T}. Como
    # rocks_mana() sempre credita +1 de mana pra The Mind Stone (seu "{T}:
    # Add {W}"), gastar o MESMO {T} pra ativar o harness sem cobrar esse
    # +1 extra dava mana fantasma no turno da ativacao (ela nao pode tap
    # duas vezes) - mesma classe de bug ja corrigida aqui pra Hall of
    # Heliod's Generosity (custo efetivo = custo real + 1, mesmo padrao
    # documentado la, herdado do Phyrexian Tower no Edgar Markov).
    if "The Mind Stone" in state.battlefield and not state.mind_stone_harnessed and remaining_mana(state) >= 7:
        spend_mana(state, 7)
        state.mind_stone_harnessed = True


# ---------------------------------------------------------------------------
# Modo opcional de resiliencia -- portado do Megatron/Ur-Dragon a pedido do
# usuario 2026-09-20. Modo SEPARADO e OPCIONAL -- `simulate_one`/`run_batch`
# continuam exatamente como sempre foram (goldfish puro, sem oponente real).
# Nenhuma funcao abaixo e' chamada pelo goldfish padrao.
#
# Diferencas reais vs. Megatron/Ur-Dragon (nao e' copy-paste):
# 1. Sem `sacrifice()`/`remove_permanent()` preexistente -- motor e' blink/
#    ETB, nunca tinha NENHUM jeito de um permanente proprio morrer antes
#    desta rodada (confirmado no proprio docstring do arquivo: "Este
#    simulador nao mata criaturas nomeadas... fora de escopo de verdade").
# 2. Achado real MAIS IMPORTANTE desta rodada: essa mesma nota do docstring
#    (linhas ~187-193) documentava Enduring Vitality ("When ~ dies, if it
#    was a creature, return it to the battlefield... It's an enchantment")
#    como fora de escopo especificamente PORQUE nenhum permanente proprio
#    jamais morria aqui. Ao implementar wipe/remocao pela 1a vez, essa
#    janela passa a existir de verdade -- se eu nao tratasse isso,
#    reintroduziria exatamente o gap que a nota dizia ser impossivel.
#    Confirmado oraculo real via Scryfall 2026-09-20 (Kaldheim): "When
#    Enduring Vitality dies, if it was a creature, return it to the
#    battlefield under its owner's control. It's an enchantment. (It's not
#    a creature.)" -- `remove_permanent()` abaixo trata isso: na primeira
#    morte como criatura, ela NUNCA vai pro cemiterio, volta direto pro
#    campo como enchantment puro (`state.enduring_vitality_enchantment_
#    only`), e um board wipe subsequente (que filtra por `is_creature_
#    card`) tem que saber que ela nao e' mais criatura de verdade -- mesmo
#    padrao do Megatron-Vehicle/Living-Metal (Regra #3 do CLAUDE.md:
#    conceito compartilhado, `is_creature_card()` sozinho nao pega isso
#    porque e' um lookup estatico no CARD_DB, a mudanca de tipo e' um
#    efeito continuo rastreado a parte).
# 3. Sem `power`/`toughness` rastreado em NENHUMA criatura (Card so' tem
#    mv/ctype/tags) -- ataque de oponente aqui NUNCA e' bloqueado, mesma
#    limitacao estrutural do Ur-Dragon (sem P/T, sem decisao de bloqueio
#    possivel), mas mais extrema aqui: nem sequer combate do PROPRIO
#    jogador existe neste arquivo.
# 4. Alvo do graveyard snipe usa o MESMO criterio que `do_life_origin_
#    reanimate()`/`do_hall_of_heliods_generosity()` ja usam (maior MV
#    entre ENCANTAMENTO no cemiterio) -- a recursao real deste deck e'
#    de encantamento, nao de artefato (Megatron) nem de Dragao (Ur-Dragon).

INTERACTION_SETUP_TURNS = 2

NUM_OPPONENTS = 3
# Achado real do usuario 2026-09-20 (Regra #6 do CLAUDE.md -- bug de
# orquestracao de turno): board wipe e' sorcery, main phase de UM
# oponente; ataque vem de criatura em campo DAQUELE MESMO oponente --
# se o wipe for simetrico, ele nao ataca no mesmo turno ("nao ha
# ataques normalmente nos turnos em que ha wipes"). Mesma convencao
# `NUM_OPPONENTS=3` ja' estabelecida no Megatron/Ur-Dragon (mesa de 4)
# -- ver `try_smart_opponent_turn`.

INTERACTION_ENGINE_PRIORITY = [
    "Sanctum of All",
    "Elesh Norn, Mother of Machines",
    "Sythis, Harvest's Hand",
    "Sanctum Weaver",
    "Northern Air Temple",
    "Honden of Seeing Winds",
    "The Spirit Oasis",
    "Sanctum of Stone Fangs",
    "Go-Shintai of Life's Origin",
    "Displacer Kitten",
    # candidatas de 2026-12-16 (so' contam se estiverem em campo via `swap`): os motores de compra/blink delas entram no FIM da fila de remocao do oponente (prioridade menor que os 10 motores da lista)
    "Eidolon of Blossoms",
    "Setessan Champion",
    "Soulherder",
]
# Curada a partir do `auditoria.md` real deste deck (secao 2, "motor que
# se realimenta"): Sanctum of All primeiro -- dobra gatilho de QUALQUER
# outra Shrine com 6+ Shrines em campo, e tutora Shrine todo turno, o
# multiplicador central. Elesh Norn dobra qualquer ETB incondicional.
# Resto: draw/drain shrines recorrentes + Sythis (enchantress) + Sanctum
# Weaver (mana escalavel) + Displacer Kitten (rebota valor de ETB a cada
# spell nao-criatura).


def put_into_graveyard(state: GameState, name: str):
    """Ponto central pra 'vai pro cemiterio' -- rede de seguranca, sem
    caso especial conhecido (nenhuma carta tipo Blightsteel Colossus
    achada nesta rodada, auditoria nao exaustiva das 99 cartas).

    TOKEN_CEASES_TO_EXIST (CR 111.7: "A token that's in a zone other than
    the battlefield ceases to exist"; CR 111.8: nao pode voltar): ficha nao
    entra no cemiterio como carta. Os gatilhos "dies" de outras cartas ja'
    disparam em `remove_permanent` antes desta chamada (a nota da 111.7 manda
    os gatilhos aplicaveis dispararem antes de a ficha deixar de existir)."""
    if TOKEN_CEASES_TO_EXIST and name in TOKEN_NAMES:
        state.tokens_ceased_total += 1
        return
    state.graveyard.append(name)


def remove_permanent(state: GameState, name: str):
    """Ponto central de remocao de permanente do CAMPO -- 1a vez que
    algo morre de verdade neste arquivo (ver nota da secao acima).
    Enduring Vitality tem tratamento especial: primeira morte COMO
    CRIATURA nunca vai pro cemiterio, volta direto pro campo como
    enchantment puro (oraculo real, confirmado Scryfall). Resto vai pro
    cemiterio via `put_into_graveyard()`.

    CORRIGIDO 2026-09-21 (achado real do usuario, CR 903.9a -- ver
    `rules-cache/comprehensive-rules.txt` linhas 6888-6896, Regra 18 de
    `references/user-standing-rules.md`): comandante indo pro
    cemiterio/exilio NAO e' substituicao, e' ACAO BASEADA EM ESTADO (CR
    704) que roda DEPOIS do evento real -- ele vai pro cemiterio DE
    VERDADE primeiro (CR 700.4, "dies"), so' DEPOIS o dono PODE
    escolher move-lo pra zona de comando. A versao anterior pulava o
    cemiterio inteiramente. Sem efeito NUMERICO observavel aqui (0
    cartas 'creature dies' neste deck pra reagir -- so' Enduring
    Vitality reage a SI MESMA morrendo, nao ao comandante), mas
    corrigido pra ficar estruturalmente certo -- uma futura troca de
    carta com gatilho de morte compartilhado nao herdaria esse bug em
    silencio."""
    if name not in state.battlefield:
        return
    state.battlefield.remove(name)
    if name == COMMANDER:
        put_into_graveyard(state, name)
        if name in state.graveyard:
            state.graveyard.remove(name)
        state.commander_in_play = False
        return
    if name == "Enduring Vitality" and not state.enduring_vitality_enchantment_only:
        state.battlefield.append(name)
        state.enduring_vitality_enchantment_only = True
        return
    put_into_graveyard(state, name)


def interaction_chance(state: GameState) -> float:
    board_impact = sum(1 for n in state.battlefield if n not in LAND_NAMES)
    return min(0.10 + 0.03 * board_impact, 0.75)


def is_creature_now(state: GameState, name: str) -> bool:
    """`is_creature_card` estatico, respeitando a excecao dinamica real
    do Enduring Vitality: uma vez ja' retornada como enchantment puro,
    fica FORA do pool de criatura (nao e' mais criatura de verdade,
    mesmo `is_creature_card()` estatico dizendo que sim). Usado por
    `try_smart_opponent_wipe` abaixo pra decidir corretamente candidatos
    de criatura e se um wipe de outro tipo tambem derrubou uma criatura
    de verdade (`wiped_this_round`)."""
    return is_creature_card(name) and not (name == "Enduring Vitality" and state.enduring_vitality_enchantment_only)


BOARD_WIPE_CHANCE_FACTOR = 0.4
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
# escolha ponderada pelos mesmos 3 fatores. Wipe de encantamento e'
# mais relevante neste deck do que na maioria (Hei Bai roda varios
# encantamentos reais, incluindo enchantment creatures).
WIPE_TYPE_WEIGHTS = {
    "creature": BOARD_WIPE_CHANCE_FACTOR,
    "artifact": ARTIFACT_WIPE_CHANCE_FACTOR,
    "enchantment": ENCHANTMENT_WIPE_CHANCE_FACTOR,
}
TOTAL_WIPE_CHANCE_FACTOR = sum(WIPE_TYPE_WEIGHTS.values())


def try_smart_opponent_wipe(state: GameState) -> Optional[list]:
    """Board wipe ("destroy all creatures"/"destroy all artifacts"/
    "destroy all enchantments"). Hei Bai nunca e' artefato/encantamento
    (Legendary Creature -- Bear Spirit, confirmado via Scryfall), entao
    nunca e' alvo dos 2 tipos novos.

    Design de 2 passos (nao 3 rolagens independentes -- ver comentario
    de `WIPE_TYPE_WEIGHTS` acima): 1) rola 1x se ALGUM wipe acontece
    esse turno de oponente, chance = `interaction_chance() *
    TOTAL_WIPE_CHANCE_FACTOR`; 2) SO' se isso disparar, escolhe qual
    TIPO de sweeper via escolha ponderada (`state.interaction_rng.
    choices`) restrita aos tipos que tem pelo menos 1 alvo legal em
    campo. `is_creature_now` (excecao do Enduring Vitality) e' usado
    tanto pros candidatos de criatura quanto pro calculo de `wiped_
    this_round` quando um wipe de artefato/encantamento tambem derruba
    uma enchantment creature de verdade (`is_enchantment_card` ja'
    inclui "enchantment_creature", incluindo Enduring Vitality mesmo
    quando ela ja' voltou so' como enchantment -- isso nao afeta seu
    tipo de encantamento, so' o de criatura)."""
    if state.interaction_rng is None or state.turn <= INTERACTION_SETUP_TURNS:
        return None
    if state.interaction_rng.random() >= interaction_chance(state) * TOTAL_WIPE_CHANCE_FACTOR:
        return None
    candidates = {
        "creature": [n for n in state.battlefield if is_creature_now(state, n)],
        "artifact": [n for n in state.battlefield if is_artifact_card(n)],
        "enchantment": [n for n in state.battlefield if is_enchantment_card(n)],
    }
    available = [t for t in candidates if candidates[t]]
    if not available:
        return None
    wipe_type = state.interaction_rng.choices(available, weights=[WIPE_TYPE_WEIGHTS[t] for t in available])[0]
    targets = candidates[wipe_type]
    hit_creature = any(is_creature_now(state, n) for n in targets)
    if PROTECTION_POLICY != "off":
        # Rodada de 2026-12-16: resposta de protecao (ver o bloco de chaves `PROTECTION_POLICY`). Nao sorteia nada: o fluxo de numeros aleatorios e' o mesmo com e sem resposta.
        if state.phased_out_this_round:
            state.phase_nullified_events_total += 1
            if hit_creature:
                state.wiped_this_round = True    # o wipe resolve: as criaturas dos oponentes morrem; as minhas estao fora de fase
            return None
        resp = try_protection_response(state, "wipe")
        if resp is not None:
            state.protection_events_nullified_total += 1
            if resp != "counter" and hit_creature:
                state.wiped_this_round = True    # contramagica: o wipe nem resolve (as criaturas dos oponentes ficam); Heroic/Teferi's: resolve e so' as minhas sobrevivem
            return None
    for n in targets:
        remove_permanent(state, n)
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


def try_smart_opponent_removal(state: GameState) -> Optional[str]:
    if state.interaction_rng is None or state.turn <= INTERACTION_SETUP_TURNS:
        return None
    present = [n for n in INTERACTION_ENGINE_PRIORITY if n in state.battlefield]
    if not present:
        return None
    if state.interaction_rng.random() >= interaction_chance(state):
        return None
    target = present[0]
    if PROTECTION_POLICY != "off":
        if state.phased_out_this_round:
            state.phase_nullified_events_total += 1
            return None
        if try_protection_response(state, "removal") is not None:
            state.protection_events_nullified_total += 1
            return None
    remove_permanent(state, target)
    state.smart_removals_total += 1
    state.smart_removal_log.append((state.turn, target))
    return target


OPPONENT_ATTACKER_PROFILES = [
    ("Knight Token", 2), ("Saproling Token", 1), ("Vampire Token", 1),
    ("Zombie Token", 2), ("Soldier Token", 1), ("Goblin Token", 1),
    ("Elemental Token", 3),
]
# Mesmos perfis do Megatron/Ur-Dragon, sem toughness -- este arquivo
# nunca rastreou P/T de NENHUMA criatura (nem a minha, nem a de
# ninguem, "combate real nao modelado" documentado no topo do
# arquivo). Sem dado nenhum pra decidir bloqueio -- todo ataque conecta.


POST_WIPE_ATTACK_HASTE_FACTOR = 0.15
# Achado real do usuario 2026-09-20 (2a rodada da mesma correcao de
# orquestracao de turno, mesmo padrao do Megatron/Ur-Dragon): board
# wipe e' SIMETRICO de verdade -- acerta TODA criatura em campo, nao
# so' a minha. Se um wipe ja' aconteceu NESTA RODADA (por qualquer um
# dos oponentes simulados), TODOS os outros oponentes tambem perderam
# as criaturas deles no mesmo golpe -- "se jogador A faz wipe, jogador
# C nao tem como atacar ate' voltar ao turno do jogador A, a nao ser
# no caso de haste" (citacao direta). Nao suprime o ataque por
# completo (Regra #1 do CLAUDE.md: so' impossibilidade estrutural e'
# motivo valido pra nao implementar) -- reduz a chance pra so' esse
# cenario residual.


def try_smart_opponent_attack(state: GameState) -> Optional[str]:
    """Se `state.wiped_this_round` (algum wipe ja' disparou nesta
    rodada, de qualquer oponente, incluindo este mesmo turno) a chance
    cai pra `POST_WIPE_ATTACK_HASTE_FACTOR` -- representa so' um
    atacante com haste conjurado DEPOIS do wipe."""
    if state.interaction_rng is None or state.turn <= INTERACTION_SETUP_TURNS:
        return None
    chance = interaction_chance(state) * (POST_WIPE_ATTACK_HASTE_FACTOR if state.wiped_this_round else 1.0)
    if state.interaction_rng.random() >= chance:
        return None
    name, power = state.interaction_rng.choice(OPPONENT_ATTACKER_PROFILES)
    if PROTECTION_POLICY != "off" and state.phased_out_this_round:
        state.phase_nullified_events_total += 1   # protecao contra tudo: o dano ao jogador e' prevenido
        return None
    state.life -= power
    state.smart_attacks_taken_total += 1
    state.smart_attack_log.append((state.turn, name))
    return name


def try_smart_opponent_discard(state: GameState) -> Optional[str]:
    if state.interaction_rng is None or state.turn <= INTERACTION_SETUP_TURNS:
        return None
    if not state.hand:
        return None
    if state.interaction_rng.random() >= interaction_chance(state):
        return None
    target = state.interaction_rng.choice(state.hand)
    state.hand.remove(target)
    put_into_graveyard(state, target)
    state.smart_discards_total += 1
    state.smart_discard_log.append((state.turn, target))
    return target


def try_smart_opponent_counter(state: GameState) -> bool:
    """Chamada de dentro de `cast_card()` (so' mira o comandante), nao
    do loop de `simulate_one_with_interaction`."""
    if state.interaction_rng is None or state.turn <= INTERACTION_SETUP_TURNS:
        return False
    if state.interaction_rng.random() >= interaction_chance(state) * 0.5:
        return False
    if PROTECTION_POLICY != "off" and try_protection_response(state, "commander_counter", kinds=("counter",)) is not None:
        state.protection_events_nullified_total += 1   # a contramagica do oponente e' contramagicada: o comandante resolve
        return False
    state.smart_counters_total += 1
    state.smart_counter_log.append(state.turn)
    return True


GRAVEYARD_WIPE_CHANCE_FACTOR = 0.4
GRAVEYARD_SNIPE_CHANCE_FACTOR = 0.5


def try_smart_opponent_graveyard_wipe(state: GameState) -> Optional[list]:
    """Mass exile (Bojuka Bog-style) -- no maximo 1x por partida
    inteira (`state.graveyard_wipe_used`)."""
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
    """Exilio de carta unica (Scavenging Ooze/Cease-style), repetivel.
    Alvo SMART: maior MV entre ENCANTAMENTO no cemiterio -- mesmo
    criterio que `do_life_origin_reanimate`/`do_hall_of_heliods_
    generosity` ja usam pra escolher alvo de recursao real."""
    if state.interaction_rng is None or state.turn <= INTERACTION_SETUP_TURNS:
        return None
    candidates = [c for c in state.graveyard if is_enchantment_card(c)]
    if not candidates:
        return None
    if state.interaction_rng.random() >= interaction_chance(state) * GRAVEYARD_SNIPE_CHANCE_FACTOR:
        return None
    target = max(candidates, key=lambda n: CARD_DB[n].mv)
    state.graveyard.remove(target)
    state.smart_graveyard_snipes_total += 1
    state.smart_graveyard_snipe_log.append((state.turn, target))
    return target


OPPONENT_ATTENTION_CHANCE = 1.0 / NUM_OPPONENTS
# Achado real do usuario 2026-09-20 (3a rodada da mesma correcao de
# orquestracao, depois de eu medir que 79-88% das rodadas nos 3 decks
# tinham PELO MENOS 1 evento de interacao contra mim -- "se sempre for
# 3 contra 1, ai' nao consigo fazer nada, nunca", citacao direta).
# Antes disso, CADA um dos `NUM_OPPONENTS` turnos de oponente simulados
# por rodada tentava as 6 categorias sem excecao -- o modelo assumia
# que 100% da mesa mira em mim, todo turno de todo oponente, sempre.
# Gate NOVO e SEPARADO das 6 categorias, rolado 1x no INICIO de `try_
# smart_opponent_turn`: representa a chance de que ESTE oponente
# especifico esteja de olho em mim neste turno. Ver mesma constante/
# raciocinio no Megatron/Ur-Dragon.


def try_smart_opponent_turn(state: GameState):
    """Simula O TURNO DE UM oponente dentro da rodada entre os meus
    turnos -- achado real do usuario 2026-09-20 (Regra #6 do CLAUDE.md):
    board wipe e' sorcery, main phase de UM oponente especifico; ataque
    vem de criatura em campo DAQUELE MESMO oponente. Se o wipe for
    simetrico, as criaturas dele tambem morrem, entao ele nao ataca
    NESSE MESMO turno. Wipe de um oponente ANTERIOR na rodada continua
    afetando corretamente o ataque de um oponente POSTERIOR na MESMA
    rodada. Mesmo padrao do Megatron/Ur-Dragon.

    2a rodada da mesma correcao (achado real do usuario 2026-09-20,
    "se jogador A faz wipe, jogador C nao tem como atacar ate' voltar
    ao turno do jogador A, a nao ser no caso de haste"): um board wipe
    e' SIMETRICO -- TODOS os turnos de oponente restantes NESTA MESMA
    RODADA tambem ficam sem criaturas de verdade pra atacar. Por isso
    o gate manual daqui foi removido: `try_smart_opponent_attack` agora
    le' `state.wiped_this_round` (setado por `try_smart_opponent_wipe`
    e resetado 1x por rodada em `simulate_one_with_interaction`) e
    SOZINHO reduz a propria chance via `POST_WIPE_ATTACK_HASTE_
    FACTOR`.

    3a rodada da mesma correcao (achado real do usuario 2026-09-20):
    antes de rolar QUALQUER categoria, este turno de oponente precisa
    passar no gate de `OPPONENT_ATTENTION_CHANCE` -- ver comentario da
    constante acima."""
    if state.turn > INTERACTION_SETUP_TURNS and state.interaction_rng.random() >= OPPONENT_ATTENTION_CHANCE:
        return
    try_smart_opponent_wipe(state)
    try_smart_opponent_attack(state)
    try_smart_opponent_graveyard_wipe(state)
    try_smart_opponent_graveyard_snipe(state)
    try_smart_opponent_removal(state)
    try_smart_opponent_discard(state)


def simulate_one_with_interaction(seed: int, turns: int = 8, swap=None):
    """Mesmo goldfish de `simulate_one`, mas com `NUM_OPPONENTS` turnos
    de oponente de verdade simulados (`try_smart_opponent_turn`) a cada
    rodada entre os meus turnos. Counterspell (7a categoria) chamada de
    dentro de `cast_card`. NUNCA chamado por `run_batch`/`simulate_one`
    padrao.

    `state.wiped_this_round` e' resetado pra False aqui, no INICIO de
    cada rodada (antes do loop de `NUM_OPPONENTS`) -- mesmo padrao do
    Megatron/Ur-Dragon: um wipe so' suprime ataque ate' a rodada em que
    aconteceu, nunca vaza pra rodada seguinte."""
    rng = random.Random(seed)
    hand, lib, mulls = mulligan(rng, library=library_with_swap(swap))
    state = GameState(hand=hand, library=lib, mulligans=mulls,
                       interaction_rng=random.Random(seed + 999_999))
    for t in range(turns):
        play_turn(state, is_first_turn=(t == 0), on_play=True)
        state.wiped_this_round = False
        state.phased_out_this_round = False
        for _ in range(NUM_OPPONENTS):
            stash = muse_untap(state)                       # Seedborn Muse: o pool do meu turno volta inteiro durante o turno de cada oponente
            if MUSE_WINDOW_TIMING == "start":
                muse_window_abilities(state, stash)
            try_smart_opponent_turn(state)
            if MUSE_WINDOW_TIMING != "start":
                muse_window_abilities(state, stash)
            muse_restore(state, stash)
    return state


def run_batch_with_interaction(n: int, seed_base: int, turns: int = 8):
    states = [simulate_one_with_interaction(seed_base + i, turns=turns) for i in range(n)]

    def avg(vals):
        return sum(vals) / len(vals) if vals else 0.0

    print(f"n={n}, seed_base={seed_base}, turns={turns} (MODO RESILIENCIA -- wipe + graveyard hate + "
          f"remocao + ataque + discard aleatorio + counterspell de oponente)")
    print(f"Avg counterspells sofridos (so' mira a conjuracao da Hei Bai): "
          f"{avg([s.smart_counters_total for s in states]):.2f}")
    cmd_cast = [s.commander_cast_turn for s in states if s.commander_cast_turn is not None]
    print(f"  -- Turno medio de conjuracao QUE RESOLVEU: {avg(cmd_cast):.2f} | "
          f"nunca resolveu em {turns} turnos: {100*(n-len(cmd_cast))/n:.1f}%")
    print(f"Avg board wipes sofridos: {avg([s.smart_wipes_total for s in states]):.2f}")
    print(f"Avg artifact wipes sofridos: {avg([s.smart_artifact_wipes_total for s in states]):.2f}")
    print(f"Avg enchantment wipes sofridos: {avg([s.smart_enchantment_wipes_total for s in states]):.2f}")
    if sum(len(k) for s in states for _, k in s.smart_wipe_log):
        print(f"  -- Avg criaturas perdidas por wipe (quando dispara): "
              f"{avg([len(k) for s in states for _, k in s.smart_wipe_log]):.2f}")
    gy_wiped = sum(1 for s in states if s.smart_graveyard_wipes_total > 0)
    print(f"Partidas com graveyard wipe sofrido (no maximo 1x/partida): {100*gy_wiped/n:.1f}%")
    print(f"Avg graveyard snipes sofridos (sempre a maior MV encantamento): "
          f"{avg([s.smart_graveyard_snipes_total for s in states]):.2f}")
    print(f"Avg remocoes inteligentes sofridas: {avg([s.smart_removals_total for s in states]):.2f}")
    hit_counts = Counter()
    for s in states:
        for _, target in s.smart_removal_log:
            hit_counts[target] += 1
    for name in INTERACTION_ENGINE_PRIORITY:
        pct = 100 * hit_counts[name] / n
        if pct > 0:
            print(f"  -- {name} removido em {pct:.1f}% dos jogos")
    print(f"Avg ataques de oponente sofridos (sem bloqueio, ver nota estrutural): "
          f"{avg([s.smart_attacks_taken_total for s in states]):.2f}")
    print(f"Avg descartes forcados sofridos (alvo aleatorio na mao): "
          f"{avg([s.smart_discards_total for s in states]):.2f}")
    print(f"Avg cartas compradas extra: {avg([s.cards_drawn_extra for s in states]):.2f}")
    print(f"Avg vida final (so' rastreada neste modo): {avg([s.life for s in states]):.2f}")
    return states


def should_keep(hand: list) -> bool:
    lands = sum(1 for n in hand if n in LAND_NAMES)
    good_early = {"Sol Ring", "Arcane Signet", "Birds of Paradise", "Farseek",
                  "Nature's Lore", "Three Visits", COMMANDER}
    if lands >= 3:
        return True
    if lands == 2 and any(n in good_early for n in hand):
        return True
    return False


def build_library():
    lib = []
    text = open("lista.md").read()
    for l in text.splitlines():
        l = l.strip()
        if not l or l.startswith("#"):
            continue
        m = re.match(r"^(\d+)\s+(.+)$", l)
        if not m:
            continue
        qty, name = int(m.group(1)), m.group(2).strip()
        if name == COMMANDER:
            continue
        assert name in CARD_DB, f"faltando no CARD_DB: {name}"
        for _ in range(qty):
            lib.append(name)
    assert len(lib) == 99, len(lib)
    return lib


BASE_LIBRARY = build_library()


def library_with_swap(swap) -> list:
    """`swap` = (sai, entra) ou lista de pares: troca NA MESMA POSICAO da lista (Regra de teste pareado de `references/goldfish-sim-card-rules.md`). So' o A/B usa; `lista.md` nunca muda."""
    if swap is None:
        return BASE_LIBRARY
    pairs = [swap] if isinstance(swap[0], str) else list(swap)
    lib = BASE_LIBRARY[:]
    for out_card, in_card in pairs:
        assert out_card in lib and in_card in CARD_DB and in_card not in lib, (out_card, in_card)
        lib[lib.index(out_card)] = in_card
    return lib


# ---------------------------------------------------------------------------
# Rodada de 2026-12-16 (pedido do usuario: "Qual GC eu tiro do Hei Bai e pelo que eu troco?"). Seis chaves novas, todas MOTOR do simulador e nao da carta (Regras #5 e #10 do CLAUDE.md):
# o simulador nao via o Seedborn Muse (corpo vanilla) nem a Teferi's Protection (carta morta no modo de resiliencia), o motor de blink exilava FICHAS como se elas voltassem, a constellation
# (Skybind e as candidatas) so' disparava em `enter_battlefield` (nao em Shrine Token nem em reentrada por blink) e a reducao "{1} less" abatia tambem o custo colorido.
# Com as seis chaves desligadas (False/"off": TOKEN_BLINK_FIX, MUSE_UNTAP_WINDOWS, PROTECTION_POLICY, CONSTELLATION_ALL_ENTRIES, ENCH_REDUCTION_GENERIC_ONLY, SHRINE_TOKEN_NOT_LEGENDARY) o arquivo se comporta bit a bit como o snapshot `resultados-ab/2026-12-16-substitutos-gc/codigo/heibai_goldfish_v1_antes.py`.
#
# TOKEN_BLINK_FIX: o alvo de blink (Deadeye Navigator, Ephemerate, Thassa, Teleportation Circle, The Mind Stone, Displacer Kitten, Skybind) nunca e' ficha: a ficha exilada deixa de existir e nao volta
#   (ruling do Displacer Kitten 2022-06-10; ruling da Ephemerate 2019-06-14; CR 111.7). Antes o motor repiscava "Spirit Token"/"Monk Token"/"Shrine Token" para disparar Purphoros/Aura Shards.
# MUSE_UNTAP_WINDOWS: "Untap all permanents you control during each other player's untap step" (Seedborn Muse). Com o Muse em campo, em CADA um dos NUM_OPPONENTS turnos de oponente da rodada (nos dois modos)
#   o pool de mana do meu turno e' zerado (tudo desvira, inclusive o terreno que entrou virado) e as habilidades ATIVADAS sem restricao de velocidade de feitico rodam de novo, na ordem do `main_phase`:
#   Deadeye Navigator ({1}{U}, repetivel), Hei Bai ({W}{U}{B}{R}{G},{T}), Go-Shintai of Life's Origin ({W}{U}{B}{R}{G},{T}), Hall of Heliod's Generosity. NAO rodam nas janelas: conjuracao de carta
#   (feitico) nem gatilhos "no seu turno" (upkeep, fase principal, fim de turno) nem a Sanctum of Shattered Heights (descartaria carta da mao: nao amplio uma politica que ja' queima terreno).
#   Doenca de invocacao continua valendo (a criatura que entrou no meu turno so' pode usar `{T}` depois que o MEU proximo turno comeca: CR 302.6). MUSE_WINDOW_TIMING: "end" (padrao, no fim do turno do
#   oponente, DEPOIS das acoes dele: ficha criada depois do wipe sobrevive) ou "start" (logo apos o untap dele). O estado do MEU turno (mana gasto etc.) e' salvo e restaurado: o turno proprio nao muda.
# PROTECTION_POLICY (so' no modo de resiliencia, onde ha' acoes de oponente): as 6 cartas de protecao/contramagica da lista (An Offer You Can't Refuse, Swan Song, Arcane Denial, Dovin's Veto, Heroic
#   Intervention, Teferi's Protection) deixam de ser cartas mortas na mao e respondem a um wipe, a uma remocao de motor ou a uma contramagica contra o comandante. Politica de MANA (decisao MINHA, declarada;
#   as tres sao limites, nao a realidade): "leftover" = so' o mana que sobrou do meu turno (piso); "reserve" = segura o custo da peca mais barata na mao a partir do T3, depois que o comandante esta em
#   campo, e esse mana sai do que o meu turno poderia gastar (o custo do tempo e' modelado); "free" = sem custo de mana (teto). "off" = comportamento antigo. Efeito de cada peca (oraculo e rulings lidos
#   ao vivo em `resultados-ab/2026-12-16-substitutos-gc/resumos/rulings_protecao.md`): contramagica anula a magia do oponente (o wipe nao acontece e as criaturas dele tambem ficam); Heroic Intervention:
#   permanentes indestrutiveis e com hexproof ate' o fim do turno (o wipe resolve e mata so' as criaturas dos oponentes); Teferi's Protection: todos os meus permanentes saem de fase ate' o meu proximo
#   turno e eu ganho protecao contra tudo (o wipe, a remocao e o ataque da rodada inteira ficam sem efeito; descarte e hate de cemiterio NAO; a carta e' exilada). TODO wipe/remocao do modelo e' tratado como
#   "destroy" (Heroic Intervention funciona contra todos: premissa que favorece a Heroic, ja' que Farewell/exilio nao seriam impedidos).
# CONSTELLATION_ALL_ENTRIES: todo encantamento que ENTRA dispara a constellation (Skybind da lista; Eidolon of Blossoms e Setessan Champion candidatas): carta conjurada, Shrine Token criada e encantamento que
#   reentra por blink (ruling: o gatilho dispara com qualquer encantamento entrando, inclusive encantamento-criatura e a propria Eidolon). A chave controla Skybind (a lista atual); as candidatas sempre disparam.
# ENCH_REDUCTION_GENERIC_ONLY: Herald of the Pantheon e Jukai Naturalist ("Enchantment spells you cast cost {1} less") abatem so' o GENERICO do custo (CR 601.2f), pela tabela `GENERIC_COST_ENCHANTMENTS`
#   (gerada do `mana_cost` do cache de oraculo e conferida contra ele por teste dirigido). Cinco encantamentos da lista tem generico 0 e nao recebem desconto nenhum (In Search of Greatness, Northern Air Temple,
#   Sanctum of All, Sterling Grove, Sythis).
# SHRINE_TOKEN_NOT_LEGENDARY: a habilidade ativada do Hei Bai ("For each legendary enchantment you control, create a 1/1 Spirit") so' conta as Shrines IMPRESSAS (todas "Legendary Enchantment — Shrine") e os
#   outros encantamentos lendarios da lista (Sythis, Purphoros, Thassa, Annie Joins Up), nao a Shrine Token do Go-Shintai of Life's Origin (oraculo: "create a 1/1 colorless Shrine enchantment creature token";
#   nao e' lendaria; ela segue contando como Shrine para os Hondens/Sanctums/Go-Shintai e como encantamento para a constelacao). Medido na triagem v1 (SUPERADA, chave ausente): 893 de 4.190 ativacoes
#   (21%) tinham uma Shrine Token em campo e criavam 28.031 Spirits a mais em 2.000 partidas (cerca de 14 por partida).
TOKEN_BLINK_FIX = True
MUSE_UNTAP_WINDOWS = True
MUSE_WINDOW_TIMING = "end"
PROTECTION_POLICY = "reserve"   # "off" | "leftover" | "reserve" | "free"

PROTECTION_PIECES = (   # (carta, custo de mana, tipo), da mais barata para a mais cara
    ("An Offer You Can't Refuse", 1, "counter"),
    ("Swan Song", 1, "counter"),
    ("Arcane Denial", 2, "counter"),
    ("Dovin's Veto", 2, "counter"),
    ("Heroic Intervention", 2, "indestructible"),
    ("Teferi's Protection", 3, "phase"),
)


def protection_reserve(state: GameState) -> int:
    """Politica `reserve`: mana a segurar no MEU turno para a peca de protecao mais barata da mao (so' com oponentes simulados, a partir do T3 e com o comandante ja' em campo)."""
    if PROTECTION_POLICY != "reserve" or state.interaction_rng is None or not state.commander_in_play or state.turn <= INTERACTION_SETUP_TURNS:
        return 0
    costs = [c for n, c, k in PROTECTION_PIECES if n in state.hand]
    return min(costs) if costs else 0


def try_protection_response(state: GameState, event: str, kinds=("counter", "indestructible", "phase")) -> Optional[str]:
    """Responde a um evento do oponente (`wipe`, `removal`, `commander_counter`) com a peca de protecao mais barata que o mana da politica paga. Devolve o tipo usado ou None."""
    if PROTECTION_POLICY == "off":
        return None
    for name, cost, kind in PROTECTION_PIECES:
        if kind not in kinds or name not in state.hand:
            continue
        if PROTECTION_POLICY != "free" and total_mana(state) - state.mana_spent_this_turn - state.hold_reserve < cost:
            continue
        state.hand.remove(name)
        if PROTECTION_POLICY != "free":
            spend_mana(state, cost)
        if kind != "phase":
            state.graveyard.append(name)      # a Teferi's Protection se exila a si mesma
        else:
            state.phased_out_this_round = True
        state.protection_cards_cast_total += 1
        state.interaction_spells_cast_total += 1
        state.protection_log.append((state.turn, event, name))
        return kind
    return None


def muse_untap(state: GameState):
    """Seedborn Muse: devolve o `stash` do estado de mana do meu turno e zera o pool (tudo desvira) ou None se nao ha' janela."""
    if not MUSE_UNTAP_WINDOWS or "Seedborn Muse" not in state.battlefield or state.phased_out_this_round:
        return None
    stash = (state.mana_spent_this_turn, state.bonus_mana_pool, state.tapped_lands_this_turn, state.hold_reserve)
    state.commander_tapped = False   # "Untap all permanents you control during each other player's untap step"
    state.mana_spent_this_turn = 0
    state.bonus_mana_pool = 0
    state.tapped_lands_this_turn = 0
    state.hold_reserve = 0
    state.muse_windows_total += 1
    return stash


def muse_window_abilities(state: GameState, stash):
    if stash is None or state.phased_out_this_round:
        return
    gasto0 = state.mana_spent_this_turn
    do_deadeye_navigator(state)
    do_hei_bai_activated(state)
    if BLINK_PASS2 and BLINK_PREFERS_COMMANDER == "safe" and COMMANDER_ETB_ON_BLINK:
        do_deadeye_navigator(state)   # depois da ativacao da Hei Bai (BLINK_PASS2), igual ao `main_phase`
    do_life_origin_reanimate(state)
    do_hall_of_heliods_generosity(state)
    state.muse_window_mana_spent_total += state.mana_spent_this_turn - gasto0


def muse_restore(state: GameState, stash):
    if stash is not None:
        state.mana_spent_this_turn, state.bonus_mana_pool, state.tapped_lands_this_turn, state.hold_reserve = stash


# Correcao de 2026-10-05 (varredura das classes de erro das rodadas do Vihaan/Megatron nos outros decks): o London Mulligan deste arquivo SORTEAVA as cartas do fundo
# (`rng.shuffle(hand)`), devolvendo com a mesma chance uma carta-chave e um terreno sobrando. Com a chave em False o arquivo se comporta bit-a-bit como antes.
# Correcao de 2026-10-05 (varredura de determinismo entre processos): iterar um `set`/`frozenset` de str segue a ordem do hash, que muda com PYTHONHASHSEED; a mesma semente dava
# resultados diferentes em processos diferentes. Com a chave em False o laco antigo (ordem do hash) volta.
DETERMINISTIC_SET_ORDER_ENABLED = True
MULLIGAN_SMART_BOTTOM_ENABLED = True   # o jogador ESCOLHE as cartas do fundo (mesma regra do Vihaan/Megatron)
MULLIGAN_PROTECTED = frozenset({"Sol Ring", "Arcane Signet", "Birds of Paradise", "Farseek", "Nature's Lore", "Three Visits", COMMANDER})   # as cartas que `should_keep` ja' trata como "boa abertura": nao sao devolvidas se houver outra


def choose_bottom(hand: list, n: int) -> list:
    """London Mulligan: o jogador ESCOLHE as `n` cartas do fundo. So' desfaz de terreno quando sobram MAIS de 4 (e entao o que entra tapped primeiro, se o CARD_DB marcar);
    fora isso devolve a carta nao-terreno de MAIOR custo, protegendo `MULLIGAN_PROTECTED`."""
    hand = list(hand)
    bottom = []
    for _ in range(n):
        lands = [c for c in hand if c in LAND_NAMES]
        nonlands = [c for c in hand if c not in LAND_NAMES]
        if len(lands) > 4 or not nonlands:
            pick = min(lands, key=lambda c: (0 if "etb_tapped" in CARD_DB[c].tags else 1))
        else:
            pool = [c for c in nonlands if c not in MULLIGAN_PROTECTED] or nonlands
            pick = max(pool, key=lambda c: CARD_DB[c].mv)
        hand.remove(pick)
        bottom.append(pick)
    return bottom


def mulligan(rng: random.Random, max_mulls: int = 3, library=None):
    # Achado real 2026-09-18 (mesma convencao dos goldfishes manuais do
    # usuario no Archidekt): 1o mulligan e' GRATIS -- so' a partir do 2o
    # entra a punicao real do London Mulligan.
    mulls = 0
    hand, lib = [], []
    while mulls < max_mulls:
        lib = (BASE_LIBRARY if library is None else library)[:]
        rng.shuffle(lib)
        hand = lib[:7]
        lib = lib[7:]
        if should_keep(hand) or mulls == max_mulls - 1:
            penalty = max(0, mulls - 1)
            if penalty > 0:
                if MULLIGAN_SMART_BOTTOM_ENABLED:
                    bottom = choose_bottom(hand, penalty)
                    for c in bottom:
                        hand.remove(c)
                else:
                    rng.shuffle(hand)
                    bottom = hand[:penalty]
                    hand = hand[penalty:]
                lib = lib + bottom
            return hand, lib, mulls
        mulls += 1
    return hand, lib, mulls


def play_turn(state: GameState, is_first_turn: bool, on_play: bool):
    state.turn += 1
    state.lands_played_this_turn = 0
    state.mana_spent_this_turn = 0
    state.bonus_mana_pool = 0
    state.tapped_lands_this_turn = 0
    state.commander_tapped = False   # meu untap step

    upkeep_step(state)
    # Achado real 2026-09-18: "skip the draw step" no 1o turno de quem
    # comeca so' existe na regra 1x1 (CR 103.8a). Commander e' sempre
    # multiplayer -- ninguem pula a compra do 1o turno.
    if state.library:
        state.hand.append(state.library.pop(0))
    else:
        state.library_emptied = True

    play_land(state)
    state.hold_reserve = protection_reserve(state)
    main_phase(state)
    end_step(state)
    state.hold_reserve = 0


def simulate_one(seed: int, turns: int = 8, swap=None):
    rng = random.Random(seed)
    hand, lib, mulls = mulligan(rng, library=library_with_swap(swap))
    state = GameState(hand=hand, library=lib, mulligans=mulls)
    for t in range(turns):
        play_turn(state, is_first_turn=(t == 0), on_play=True)
        if MUSE_UNTAP_WINDOWS:
            for _ in range(NUM_OPPONENTS):   # a mesa tem 3 oponentes: 3 untap steps de oponente por rodada, mesmo sem acao deles neste modo
                stash = muse_untap(state)
                muse_window_abilities(state, stash)
                muse_restore(state, stash)
    return state


def run_batch(n: int, seed_base: int, turns: int = 8):
    states = [simulate_one(seed_base + i, turns=turns) for i in range(n)]

    def avg(vals):
        return sum(vals) / len(vals) if vals else 0.0

    print(f"n={n}, seed_base={seed_base}, turns={turns}")
    print(f"Avg mulligans: {avg([s.mulligans for s in states]):.2f}")
    cmd_turn = [s.commander_cast_turn for s in states if s.commander_cast_turn is not None]
    print(f"Turno medio de conjuracao da Hei Bai: {avg(cmd_turn):.2f} | mediana: {statistics.median(cmd_turn) if cmd_turn else float('nan'):.1f}")
    print(f"Nunca conjurada em {turns} turnos: {100*sum(1 for s in states if s.commander_cast_turn is None)/n:.1f}%")
    print(f"Avg contagem de Shrines em campo (fim de jogo): {avg([shrine_count(s) for s in states]):.2f}")
    print(f"Avg cartas compradas extra: {avg([s.cards_drawn_extra for s in states]):.2f}")
    print(f"Avg drain proxy total: {avg([s.proxy_drain_total for s in states]):.2f}")
    print(f"Avg dano proxy total (Purphoros/Go-Shintai Ancient Wars): {avg([s.proxy_damage_total for s in states]):.2f}")
    print(f"Avg tokens criados: {avg([s.tokens_created_total for s in states]):.2f}")
    print(f"Avg dobras via Elesh Norn: {avg([s.doubles_elesh_norn_total for s in states]):.2f}")
    print(f"Avg dobras via Sanctum of All (6+ Shrines): {avg([s.doubles_sanctum_of_all_total for s in states]):.2f}")
    print(f"Avg dobras via Annie Joins Up: {avg([s.doubles_annie_total for s in states]):.2f}")
    print(f"Avg blinks totais: {avg([s.blinks_total for s in states]):.2f} | dos quais em Shrine: {avg([s.shrine_reblinks_total for s in states]):.2f}")
    print(f"Avg tutores usados: {avg([s.tutors_used_total for s in states]):.2f}")
    print(f"Avg vida ganha proxy: {avg([s.proxy_life_gained_total for s in states]):.2f}")
    print(f"Avg spells de interacao conjurados (proxy): {avg([s.interaction_spells_cast_total for s in states]):.2f}")
    print(f"Avg destruicoes via Aura Shards (se presente): {avg([s.aura_shards_destroys_total for s in states]):.2f}")
    print(f"Avg reanimacoes via Go-Shintai of Life's Origin (ativada): {avg([s.life_origin_reanimates_total for s in states]):.2f}")
    print(f"Avg retornos via Hall of Heliod's Generosity (ativada): {avg([s.heliods_generosity_returns_total for s in states]):.2f}")
    print(f"Avg mao final: {avg([len(s.hand) for s in states]):.2f}")
    print()

    # Achado real 2026-08-28 (auditoria de checklist - metricas basicas
    # obrigatorias em TODO simulador: ramp, draw, interaction, recursion,
    # finisher/lethality - "recursion" adicionada por reforco explicito do
    # usuario: "acrescente a variavel recursao e interacao a lista de
    # variaveis pra avaliar/medir/registrar em todos os decks"). Ja
    # existiam metricas equivalentes espalhadas (cards_drawn_extra,
    # interaction_spells_cast_total, proxy_damage/drain), mas nunca
    # resumidas nas categorias-base explicitamente.
    print("--- Metricas basicas (checklist obrigatoria) ---")
    print(f"RAMP: avg pecas de rampa conjuradas (Sol Ring/Arcane Signet/The Mind Stone/Birds/Bloom Tender/"
          f"Sanctum Weaver): {avg([s.ramp_pieces_cast for s in states]):.2f}")
    print(f"DRAW: avg compras extras totais (soma de todos os motores - Shrines, Enchantress package, "
          f"Sanctum of Calm Waters, etc): {avg([s.cards_drawn_extra for s in states]):.2f}")
    print(f"INTERACTION: avg spells de interacao conjurados (proxy - Path to Exile, Swords, contramagia, "
          f"Aura Shards, Go-Shintai of Hidden Cruelty, Sanctum of Shattered Heights): "
          f"{avg([s.interaction_spells_cast_total for s in states]):.2f}. Sem alvo real neste goldfish solo "
          f"(mesma convencao de sempre desta biblioteca) - conta uso de carta/mana, sem efeito no board proprio.")
    total_recursion = avg([s.replenish_returns_total + s.sanctum_of_all_graveyard_returns
                            + s.life_origin_reanimates_total + s.heliods_generosity_returns_total
                            for s in states])
    print(f"RECURSION: avg cartas recuperadas do cemiterio (Replenish -> campo, Sanctum of All -> campo, "
          f"Go-Shintai of Life's Origin -> campo, Hall of Heliod's Generosity -> topo da biblioteca): "
          f"{total_recursion:.2f}. Tutores de biblioteca (Idyllic Tutor/Sterling Grove/Aang's Journey "
          f"kicker/Sanctum of All ramo de biblioteca) NAO contam aqui - categoria diferente por definicao.")
    total_lethality = avg([s.proxy_damage_total + s.proxy_drain_total for s in states])
    print(f"FINISHER/LETHALITY: este deck NAO tem pacote de combo infinito (diferente do Edgar Markov) - "
          f"e' um motor de valor incremental (Shrines escalando + blink). Proxy de 'dano equivalente' "
          f"agregado (Purphoros + Go-Shintai of Ancient Wars + Northern Air Temple/Sanctum of Stone Fangs "
          f"drain): {total_lethality:.2f} por partida de {turns} turnos.")
    return states


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    states = run_batch(n=3000, seed_base=9100000, turns=8)

    with open("heibai_v1_runs.jsonl", "w") as f:
        for s in states:
            f.write(json.dumps({
                "mulligans": s.mulligans,
                "commander_cast_turn": s.commander_cast_turn,
                "shrine_count_final": shrine_count(s),
                "cards_drawn_extra": s.cards_drawn_extra,
                "proxy_drain_total": s.proxy_drain_total,
                "proxy_damage_total": s.proxy_damage_total,
                "tokens_created_total": s.tokens_created_total,
                "doubles_elesh_norn_total": s.doubles_elesh_norn_total,
                "doubles_sanctum_of_all_total": s.doubles_sanctum_of_all_total,
                "doubles_annie_total": s.doubles_annie_total,
                "blinks_total": s.blinks_total,
                "shrine_reblinks_total": s.shrine_reblinks_total,
            }) + "\n")
