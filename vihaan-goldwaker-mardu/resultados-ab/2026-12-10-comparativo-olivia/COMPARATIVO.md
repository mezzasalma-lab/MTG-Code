# Vihaan, Goldwaker: nossa lista × lista da Olívia (Commander at Home) — 2026-12-10

Pedido do usuário (2026-12-10): *"Compare este deck da Olívia Gobert-Hicks do Commander at home com o nosso Vihaan e me diga um comparativo detalhado com pontos fortes e fracos de cada uma das listas"*. Fonte da lista dela: página pública da Mana Pool (100 cartas: Vihaan + 99, sem sideboard), baixada em 2026-12-10 (`dados/pagina.html.xz`). A lista pode ter mudado na Mana Pool depois dessa data.

> **Correção de 2026-12-10 (avaliação de trocas):** a primeira versão deste texto dizia que a Alibou fazia dano pelos Constructs atacando. O ruling de 2021-04-16 da Alibou ('perhaps because they were destroyed or had vigilance') e o texto do Vihaan (vigilância para outlaws) mostram o contrário; corrigido nas seções 4. Fonte: `../2026-12-10-trocas-entre-listas/dados/rulings.json.xz`.

**Veredito:** são dois jogos diferentes com o mesmo comandante. A nossa é um motor de Treasure com sacrifício, dreno e combos (4 combos de 3 cartas no Commander Spellbook, 2 Game Changers). A dela é um deck de criaturas outlaw/Assassin que ganha pelo combate (0 combos, 1 Game Changer). Dentro do que o oráculo e o Spellbook mostram, a nossa é mais forte em motor, interação e plano B. A dela é mais forte em encaixe com o texto do Vihaan (mais outlaws, mais Assassins, mais criaturas) e em aceleração inicial (5 rochas contra 2).

## 1. O que as duas têm em comum

35 terrenos + 64 não-terrenos nas duas. **28 cartas não-básicas coincidem**: Anointed Procession, Arcane Signet, Aya of Alexandria, Black Market Connections, Boros Charm, Captain Lannery Storm, Caretaker's Talent, Clifftop Retreat, Command Tower, Dragonskull Summit, Grim Hireling, Jan Jansen, Kambal, Laughing Jasper Flint, Lotho, Luxury Suite, Mahadi, Mari the Killing Quill, Marionette Master, Monologue Tax, Nadier's Nightblade, Olivia Opulent Outlaw, Orochi Soul-Reaver, Phyrexian Tower, Smothering Tithe, Sol Ring, The Reaver Cleaver, Zulaport Cutthroat. As duas são cheias de Treasure (30 contra 28 cartas que criam Treasure, por regex) e nenhuma tem tutor de carta.

## 2. Números lado a lado (triagem por script; regex e heurísticas declaradas na seção 6)

| | Nossa | Dela |
|---|---|---|
| Criaturas | 29 | 36 |
| Criaturas outlaw (Vihaan é Warlock) | 14 | 22 |
| Assassins | 3 | 7 |
| Lendárias | 18 | 24 |
| Encantamentos / Artefatos / Mágicas / Instantâneas / PW | 13 / 6 / 8 / 8 / 0 | 10 / 8 / 5 / 4 / 1 |
| MV médio dos não-terrenos | 3,42 | 3,34 |
| Curva 1 / 2 / 3 / 4 / 5 / 6+ | 4 / 9 / 25 / 14 / 9 / 3 | 7 / 9 / 18 / 18 / 9 / 3 |
| Rochas de mana | 2 (Sol Ring, Arcane Signet) | 5 (+ Boros, Orzhov, Rakdos Signet) |
| Básicos / não-básicos | 9 / 26 | 16 / 19 |
| Fontes de cor R / W / B (heurística) | 17 / 14 / 21 | 14 / 19 / 16 (17 com Urborg) |
| Cartas que pedem R / W / B (pips) | 25 (30) / 19 (21) / 30 (35) | 25 (27) / 25 (26) / 27 (31) |
| Custos RR / WW / BB | 5 / 2 / 5 | 2 / 1 / 4 |
| Terrenos que só fazem `{C}` (sem sacrificar nada) | 6 (Command Beacon, Demolition Field, High Market, Rogue's Passage, Treasure Vault, Phyrexian Tower) | 2 (Westvale Abbey, Phyrexian Tower) |
| Compra/impulse (regex) | 12 | 13 |
| Remoção direcionada de verdade | Path to Exile, Shoot the Sheriff, Deadly Derision, Council's Judgment, Requisition Raid (artefato/encantamento) | Swords to Plowshares, Anguished Unmaking, Hell to Pay |
| Varredura de mesa | Blasphemous Act, Mythos of Snapdax | Austere Command, Structural Assault |
| Proteção | Teferi's Protection, Boros Charm | Boros Charm, Dihada (+2), Purphoros (indestrutível, ele mesmo) |
| Recursão de cemitério | Back in Town, Lich-Knights' Conquest, Phyrexian Reclamation, Sevinne's Reclamation, Witch of the Moors | Layla Hassan (só carta histórica) |
| Commander Spellbook: combos / "quase" | **4** / 98 | **0** / 26 |
| Game Changers (Spellbook) | Smothering Tithe, Teferi's Protection | Smothering Tithe |

## 3. Nossa lista

**Pontos fortes**
- **Multiplicadores de Treasure.** Academy Manufactor (cada Treasure vira Clue + Food + Treasure), Xorn (+1 Treasure), Goldspan Dragon (Treasure ao atacar; Treasures batem por 2 mana de uma cor), Smaug (Treasure no upkeep; dano = nº de Treasures), mais Kellogg, Magda, Prosper, Pitiless Plunderer, Professional Face-Breaker e Rain of Riches. Ela só tem o Anointed Procession (que também é nosso); faltam Academy, Xorn e Goldspan.
- **Plano de vitória que não depende de atacar.** Revel in Riches (10 Treasures no upkeep = vitória, e morte de criatura do oponente dá Treasure) e os 4 combos do Spellbook: Gleaming Splendor + Smothering Tithe + {Anointed Procession | Goldspan Dragon | Xorn} (compra infinita e Treasure/mana quase infinitos) e Ashnod's Altar + Mahadi + Revel in Riches (vence no próximo upkeep).
- **Sacrifício que vira dano.** Krark-Clan Ironworks, Ashnod's Altar, High Market, Phyrexian Tower, Sephiroth, Mayhem Devil (1 dano por permanente sacrificado), Mirkwood Bats (dreno ao criar ou sacrificar ficha), Dictate of Erebos, Life Insurance, Agent of the Iron Throne. Com Academy/Xorn cada Treasure criado dispara o Bats.
- **Interação e proteção.** 4 remoções de criatura/permanente (Path e Shoot the Sheriff a 1–2 mana, Council's Judgment, Deadly Derision, esta com Treasure de volta), Requisition Raid, 2 varreduras e Teferi's Protection, que tira o tabuleiro do alcance de uma varredura. A Mythos of Snapdax, pagando `{B}{R}`, deixa **nós** escolhermos o que cada jogador mantém.
- **Recursão** de outlaws e de qualquer criatura (Back in Town, Lich-Knights' Conquest, Phyrexian Reclamation, Sevinne's Reclamation com flashback).
- **Cobertura de B melhor** (21 fontes para 35 pips, contra 16–17 para 31 pips na dela) e utilidade nos terrenos: Treasure Vault paga `{X}{X}` e sacrifica o terreno para criar X Treasures (multiplicado por Academy/Xorn), High Market e Phyrexian Tower são saídas de sacrifício, Command Beacon devolve o Vihaan à mão.

**Pontos fracos**
- **Só 2 rochas** (Sol Ring, Arcane Signet). A aceleração depende de achar Treasure cedo; 25 cartas de MV 3 concentram o turno 3.
- **6 terrenos que só produzem `{C}`** em um deck de 3 cores com 5 cartas `{R}{R}` (Goldspan, Smaug, Grenzo, Rain of Riches, Unexpected Windfall), 5 `{B}{B}` e 2 `{W}{W}`. O R é a cor mais apertada: 17 fontes para 30 pips (0,57 fonte por pip; W 0,67, B 0,60). Os Treasures consertam parte disso nas duas listas.
- **Menos corpos que carregam o Vihaan:** 29 criaturas, 14 outlaws, 3 Assassins. O texto "outros outlaws têm vigilância e pressa" toca menos da mesa, e a ofensiva depende mais dos Treasures animados.
- **Motor sensível a remoção de artefato e a efeito que impeça o sacrifício**, porque quase tudo gira em torno de Treasure.
- Os 3 combos de compra infinita exigem Gleaming Splendor **e** Smothering Tithe juntas (duas cartas brancas, sem tutor para achá-las). **Não conferi nesta rodada se o nosso simulador executa esses combos** (Regra #4, adendo, item 3).

## 4. Lista da Olívia

**Pontos fortes**
- **Encaixe com o texto do Vihaan.** 36 criaturas, 22 outlaws e 7 Assassins (Aya, Layla Hassan, Mari, Olivia, Queen Marchesa, Vincent Valentine, Vincent Vengeful Atoner). A Maskwood Nexus faz **todas** as criaturas dela serem todo tipo, ou seja, todas viram outlaw (vigilância + pressa do Vihaan) e Assassin (gatilho da Layla).
- **Sinergias específicas com os Treasures animados do Vihaan** (pelo texto): os Constructs são Assassins (Layla dispara quando causam dano), são criaturas de artefato (a Alibou lhes dá pressa, mas o dano dela conta artefatos **virados** e o Vihaan dá vigilância aos outlaws: os Constructs, que são Assassins, atacam sem virar e **não entram na conta**; ruling de 2021-04-16: com vigilância, nenhum dano. O X fica com as rochas viradas e os Treasures que entram virados) e são fichas de criatura (Teysa dá vigilância e lifelink).
- **Combate extra.** Port Razer (desvira tudo e dá combate adicional) e Great Train Heist (desvira, combate adicional e Treasure por dano) multiplicam o valor das fichas que o Vihaan anima.
- **Aceleração e curva baixa.** 5 rochas, 7 cartas de MV 1 (Sol Ring, Ragavan, Swords, Hell to Pay, Reconnaissance, Paladin Class, Great Train Heist), 16 básicos, mais fetches (Arid Mesa, Marsh Flats), Godless Shrine e Savai Triome.
- **Dano de alcance**: Alchemist's Talent (nível 2 dá a cláusula do Goldspan; nível 3 causa dano igual ao MV de cada magia paga com Treasure), Rose Room Treasurer (a partir do 3º gatilho do turno, paga X para causar X), Alibou (só pelas rochas e Treasures virados, ver acima), Burakos e Spiteful Repossession (condicional: só contra quem tem mais terrenos).
- **Cheat de criatura**: Purphoros põe criatura vermelha ou de artefato da mão no campo por `{2}{R}` (ela é sacrificada no próximo end step).

**Pontos fracos**
- **Zero combos no Spellbook e nenhuma condição de vitória alternativa.** Ganhar depende de o combate funcionar. Os "quase" dela são quase todos de Port Razer com uma peça de fora (Helm of the Host, Kiki-Jiki, Splinter Twin...). A única peça faltante que está na **nossa** lista é a Gleaming Splendor: ela já tem Smothering Tithe e Anointed Procession.
- **Interação magra.** Swords, Anguished Unmaking, Hell to Pay e duas varreduras. Structural Assault e o modo de artefatos da Austere Command **destroem os próprios Treasures** dela, o que custa caro num deck que vive deles.
- **Proteção quase inexistente** (Boros Charm, Dihada +2) com 36 criaturas expostas a varredura.
- **Quase sem multiplicador de Treasure e sem motor de sacrifício/dreno.** Só o Anointed Procession (compartilhado) multiplica fichas; faltam Academy, Xorn, Goldspan, KCI, Altar, Mayhem Devil e Bats. Saídas de sacrifício: só Phyrexian Tower e Westvale Abbey (esta pede 5 criaturas). O Treasure dela é recurso, não motor.
- **Recursão fina:** só a Layla (cartas históricas).
- **Cobertura de cor mais frouxa em R e B**: 14 fontes de R para 27 pips e 16 de B para 31 pips (17 com Urborg, que faz todo terreno virar Swamp). Os 16 básicos pesam aqui.

## 5. Como as duas jogam

- **Nossa:** acumula Treasures, multiplica, sacrifica e drena; o combate do Vihaan é um dos jeitos de ganhar, não o único. É a mais resistente a uma mesa que reage.
- **Dela:** pressão de combate cedo, com muitos corpos hasteados e vigilantes. É a mais rápida em abrir o jogo e a mais exposta a varredura e a remoção.

## 6. O que NÃO foi verificado (Regra #7)

- **Não simulei a lista dela.** Os números do nosso simulador não entram no comparativo, e nada aqui vem de simulador (Regra #5: oráculo e deck primeiro).
- **Não comparei preço.** A página da Mana Pool traz `market_price` por carta, mas misturar com o preço do Scryfall seria comparar fontes diferentes.
- **Tag do Spellbook (`P` nas duas) não é o Bracket oficial.** Para a nossa lista o Bracket 3 vem da nossa `auditoria.md`; **a dela não foi auditada**. Pelos mesmos critérios (Game Changers, combos, tutores, `mass_land_denial`/`extra_turn` vazios no Spellbook) ela fica igual ou abaixo, mas isso é leitura, não auditoria.
- **Contagens por regex** (compra, remoção, recursão, proteção, Treasure, outlaw) são triagem; a leitura à mão cobriu as cartas citadas acima, não todas as 128 cartas.
- **Fontes de cor** são heurística (fetch conta nas duas cores); Exotic Orchard e Path of Ancestry contam pelo oráculo, sem a convenção de proxy dos simuladores.
- **Spellbook:** 152 nomes resolvidos (0 não reconhecidos), controle positivo e de corte passaram nas duas listas. A leitura de "quase" não distingue peça faltante de peça só opcional.
- **O parser da página da Mana Pool não foi arquivado como script** (rodou inline); o resultado (`olivia_cartas.json.xz`, 87 entradas = 100 cartas) e a página crua estão arquivados, então a conferência é por leitura, não por re-execução do parse.
- Não li a habilidade ativada de cada terreno além das citadas.
