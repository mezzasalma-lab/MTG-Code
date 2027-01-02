# Game Changers e Brackets de Commander — vigentes desde 2026-12-14

> **Fonte oficial:** Wizards of the Coast, *Commander Brackets Beta Update – December 14, 2026* (Gavin Verhey, Commander Format Panel),
> https://magic.wizards.com/en/news/announcements/commander-brackets-beta-update-december-14-2026 ; infográfico:
> https://media.wizards.com/2026/images/daily/Commander%20Brackets_12.14.2026_Hsdj38dhhD.pdf ; desbanimentos:
> https://magic.wizards.com/en/news/announcements/commander-banned-and-restricted-december-14-2026.
> Texto integral, HTML e PDF arquivados em `game-changers/2026-12-14-atualizacao-oficial/dados/`. **Em 2026-12-14 o Scryfall (`is:gamechanger`, `legalities.commander`) AINDA mostrava a lista e a banlist antigas, e a página do formato (`magic.wizards.com/en/formats/commander`) ainda usava os nomes antigos de Bracket (Core, Upgraded, Optimized) e nenhum dos novos**; o anúncio é a fonte.
> Arquivo gerado por `game-changers/2026-12-14-atualizacao-oficial/orquestracao/gera_lista_vigente.py`. Próximos check-ins oficiais anunciados: **8 mar 2027, 21 jun 2027, 4 out 2027, 13 dez 2027** (Jeweled Lotus, Iona, Sundering Titan e Rhystic Study foram discutidos e não mudaram; Jeweled Lotus só volta à pauta em 4 out 2027).

**Regra de uso (Regra 24 de `references/user-standing-rules.md`):** antes de dizer quantos Game Changers um deck tem, ou em que Bracket ele cabe, ler ESTE arquivo (ou o anúncio) e conferir carta a carta; nunca usar `is:gamechanger` do Scryfall nem a flag `game_changer` do Commander Spellbook sem conferir a data (ambos estavam na lista antiga de 53 cartas em 2026-12-14). No `scryfall-cache/oracle-cache.json` a flag `game_changer` já segue a lista oficial (campos `game_changer`, `game_changer_categoria`, `game_changer_fonte`).

## Os 5 Brackets (nomes e limites novos)

A escala **antiga** era 1 Exhibition, 2 Core, 3 Upgraded, 4 Optimized, 5 cEDH. Os antigos 4 e 5 foram **fundidos** no novo 5 e o novo 4 (High-Power) foi **recortado da parte alta do antigo 3**: não há correspondência 1 para 1 (um deck do antigo 4 com ≤ 6 Game Changers e ≤ 3 de fast mana cabe no novo 4).

| Bracket | Nome | Tempo de preparação esperado | Game Changers | Turnos extras | Combos de 2 cartas | Mass land denial |
|---|---|---|---|---|---|---|
| 1 | **Exhibition** (antes igual) | ~9 turnos | nenhum | sem intenção de mais de um turno extra | nenhum | nenhum |
| 2 | **Battlecruiser** (antes *Core*) | ~8 turnos | nenhum | sem intenção de mais de um turno extra | nenhum | nenhum |
| 3 | **Clash** (antes *Upgraded*) | ~7 turnos | até 3, **nenhum de Permanent Fast Mana** | sem intenção de mais de um turno extra | **nenhum** (acabou a cláusula "antes do turno 6") | nenhum |
| 4 | **High-Power** (novo; antes *Optimized*, redefinido) | ~5 turnos | até 6, **até 3 deles Permanent Fast Mana** | liberados | liberados | nenhum |
| 5 | **Unlimited** (antigos 4 + 5; inclui cEDH, não se limita a ele) | rápido | sem restrições | sem restrições | sem restrições | sem restrições |

### Como o anúncio manda ler (citações do texto oficial arquivado)

- Os Brackets **não são uma lista de regras**: *"descrições de expectativas para o jogador médio de cada bracket"*; a decisão final é de julgamento e de conversa com a mesa. O texto de cada bracket vale *"unless players agree otherwise"*.
- **Turnos extras:** a pergunta oficial é *"Do you intend to take more than one additional turn?"*. Heurística: **no máximo uma carta de turno extra por deck** nos Brackets 1–3 (um Time Warp pode; dois, ou um Time Warp com muito reaproveitamento de instants/sorceries, não). Turno extra que sai de interação que você não planejou é aceito.
- **Combos de 2 cartas:** nos brackets que os barram, *"the implication there is that you intended for those combos to happen"*; combo possível só com cartas do oponente, efeito não intencional ou combo que você não percebeu **não é barrado**; a recomendação é trocar a carta ao descobrir e, se descobrir no jogo, não ganhar com ele nos Brackets 1–3. *"Gone is the 'before turn six' phrasing."* Quem quer combo de 2 cartas sobe para o Bracket 4.
- **Sol Ring** fica de fora da categoria Permanent Fast Mana de propósito: *"Every Commander deck gets a Sol Ring."*
- Griselbrand e Sylvan Primordial entram na lista ao serem desbanidos (*"It is normal for a card to move to the Game Changers list after it is unbanned"*).

## Mudanças de 2026-12-14 na lista de Game Changers (53 → 59)

**Entraram (10):** Griselbrand, Sylvan Primordial, Entomb, Demonic Consultation, Tainted Pact, Displacer Kitten, Mana Drain, Mox Opal, Mox Amber, Gemstone Caverns.

**Saíram (4):** Biorhythm, Coalition Victory, Consecrated Sphinx, Panoptic Mirror.

**Desbanidas no formato:** Griselbrand e Sylvan Primordial (também entram na lista de Game Changers).

## A lista de 59 Game Changers por cor

- **White (7):** Drannith Magistrate; Enlightened Tutor; Farewell; Humility; Serra's Sanctum; Smothering Tithe; Teferi's Protection
- **Blue (11):** Cyclonic Rift; Displacer Kitten ✚; Fierce Guardianship; Force of Will; Gifts Ungiven; Intuition; Mana Drain ✚; Mystical Tutor; Narset, Parter of Veils; Rhystic Study; Thassa's Oracle
- **Black (14):** Ad Nauseam; Bolas's Citadel; Braids, Cabal Minion; Demonic Consultation ✚; Demonic Tutor; Entomb ✚; Griselbrand ✚; Imperial Seal; Necropotence; Opposition Agent; Orcish Bowmasters; Tainted Pact ✚; Tergrid, God of Fright; Vampiric Tutor
- **Red (3):** Gamble; Jeska's Will; Underworld Breach
- **Green (7):** Crop Rotation; Gaea's Cradle; Natural Order; Seedborn Muse; Survival of the Fittest; Sylvan Primordial ✚; Worldly Tutor
- **Multicolor (3):** Aura Shards; Grand Arbiter Augustin IV; Notion Thief
- **Colorless (14):** Ancient Tomb; Chrome Mox; Field of the Dead; Gemstone Caverns ✚; Glacial Chasm; Grim Monolith; Lion's Eye Diamond; Mana Vault; Mishra's Workshop; Mox Amber ✚; Mox Diamond; Mox Opal ✚; The One Ring; The Tabernacle at Pendrell Vale

(✚ = entrou em 2026-12-14.)

## A lista por categoria (nova categorização oficial)

- **Disruption (17)** — tornam difícil interagir com você ou difícil para os outros jogarem o jogo deles: Aura Shards; Braids, Cabal Minion; Cyclonic Rift; Drannith Magistrate; Farewell; Fierce Guardianship; Force of Will; Glacial Chasm; Grand Arbiter Augustin IV; Humility; Narset, Parter of Veils; Notion Thief; Opposition Agent; Orcish Bowmasters; Teferi's Protection; Tergrid, God of Fright; The Tabernacle at Pendrell Vale
- **Tutors (15)** — buscam uma ou mais cartas da biblioteca e aumentam a consistência: Crop Rotation; Demonic Consultation ✚; Demonic Tutor; Enlightened Tutor; Entomb ✚; Gamble; Gifts Ungiven; Imperial Seal; Intuition; Mystical Tutor; Natural Order; Survival of the Fittest; Tainted Pact ✚; Vampiric Tutor; Worldly Tutor
- **Resource Advantage (11)** — dão vantagem enorme de recursos, na hora ou acumulando com o tempo: Bolas's Citadel; Field of the Dead; Griselbrand ✚; Jeska's Will; Mana Drain ✚; Necropotence; Rhystic Study; Seedborn Muse; Smothering Tithe; Sylvan Primordial ✚; The One Ring
- **Permanent Fast Mana (12)** — permanentes que aceleram quanto mana você tem: Ancient Tomb; Chrome Mox; Gaea's Cradle; Gemstone Caverns ✚; Grim Monolith; Lion's Eye Diamond; Mana Vault; Mishra's Workshop; Mox Amber ✚; Mox Diamond; Mox Opal ✚; Serra's Sanctum
- **Combo Pieces (4)** — cartas cuja função principal é ser parte de um combo, geralmente levando a vantagem extrema ou ao fim do jogo: Ad Nauseam; Displacer Kitten ✚; Thassa's Oracle; Underworld Breach

A Wizards diz que a divisão não é perfeita (Tainted Pact é tutor e peça de combo; Teferi's Protection é só em parte disrupção). **A categoria que muda Bracket é a Permanent Fast Mana** (proibida no 3, até 3 no 4).

## Como aplicar a um deck (ordem)

1. **Critérios duros (contáveis, por script contra esta lista):** nº de Game Changers, nº de Permanent Fast Mana, mass land denial (ler à mão as candidatas), cartas de turno extra **em que o turno extra é MEU**.
   - 0 GC → cabe no 1 ou 2; 1–3 GC sem fast mana → cabe no 3; 4–6 GC ou qualquer Permanent Fast Mana → mínimo 4 (e no 4 no máximo 3 de fast mana); mais de 6 GC ou mais de 3 fast mana → 5.
2. **Sinais de intenção (não decidem sozinhos):** combo de 2 cartas (Commander Spellbook com a lista atual, nomes resolvidos antes, controle positivo e de corte), 2+ cartas de turno extra, a experiência que o deck cria. No Bracket 1–3 a presença do combo de 2 cartas **não pode mais ser justificada por probabilidade/turno** (Regra 7 do usuário continua valendo para medir a probabilidade, mas ela deixou de decidir o Bracket).
3. **Declarar o Bracket só depois de ler o anúncio** e dizer o que o script não decide. Nunca mudar a lista de um deck por conta própria: Bracket que subiu é decisão do usuário (subir o declarado ou trocar a carta).

## Banlist de Commander em 2026-12-14 (81 cartas)

Fonte: Scryfall `banned:commander` (83 cartas em 2026-12-14) **menos** Griselbrand e Sylvan Primordial (desbanidas hoje; o Scryfall ainda as mostrava `banned`). Lista completa em `game-changers/2026-12-14-atualizacao-oficial/resumos/banlist_commander_2026-12-14.txt`. A banlist antiga digitada à mão em `commander-rules.md` estava errada: 13 dos 47 nomes dela não são banidos (Biorhythm, Braids, Coalition Victory, Gaea's Cradle, Gifts Ungiven, Panoptic Mirror, Serra's Sanctum, Sylvan Primordial, entre outros) e 47 cartas banidas não estavam nela (Mana Crypt, Dockside Extortionist, Jeweled Lotus, Nadu, Shahrazad etc.); comparação completa em `game-changers/2026-12-14-atualizacao-oficial/resumos/banlist_antiga_vs_vigente.txt`. Para qualquer carta, conferir `legalities.commander` no cache/Scryfall e aplicar este overlay (Griselbrand e Sylvan Primordial: legais a partir de 2026-12-14).

Adriana's Valor, Advantageous Proclamation, Amulet of Quoz, Ancestral Recall, Assemble the Rank and Vile, Backup Plan, Balance, Black Lotus, Brago's Favor, Bronze Tablet, Channel, Chaos Orb, Cleanse, Contract from Below, Crusade, Darkpact, Demonic Attorney, Dockside Extortionist, Double Stroke, Echoing Boon, Emissary's Ploy, Emrakul, the Aeons Torn, Erayo, Soratami Ascendant // Erayo's Essence, Falling Star, Fastbond, Flash, Golos, Tireless Pilgrim, Hired Heist, Hold the Perimeter, Hullbreacher, Hymn of the Wilds, Immediate Action, Imprison, Incendiary Dissent, Invoke Prejudice, Iona, Shield of Emeria, Iterative Analysis, Jeweled Bird, Jeweled Lotus, Jihad, Karakas, Leovold, Emissary of Trest, Library of Alexandria, Limited Resources, Mana Crypt, Mox Emerald, Mox Jet, Mox Pearl, Mox Ruby, Mox Sapphire, Muzzio's Preparations, Nadu, Winged Wisdom, Natural Unity, Paradox Engine, Power Play, Pradesh Gypsies, Primeval Titan, Prophet of Kruphix, Rebirth, Recurring Nightmare, Rofellos, Llanowar Emissary, Secret Summoning, Secrets of Paradise, Sentinel Dispatch, Shahrazad, Sovereign's Realm, Stone-Throwing Devils, Summoner's Bond, Sundering Titan, Tempest Efreet, Time Vault, Time Walk, Timmerian Fiends, Tinker, Tolarian Academy, Trade Secrets, Unexpected Potential, Upheaval, Weight Advantage, Worldknit, Yawgmoth's Bargain.
