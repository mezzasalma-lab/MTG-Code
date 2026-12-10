# O que cada lista do Vihaan pode emprestar da outra — 2026-12-10

Pedido do usuário (2026-12-10), depois do comparativo ([`../2026-12-10-comparativo-olivia/COMPARATIVO.md`](../2026-12-10-comparativo-olivia/COMPARATIVO.md)): *"Sim, avalie o que cada lista poderia emprestar da outra"*.
Protocolo: Regras #3 (rulings antes de concluir), #4 e adendo (documentação do deck → Commander Spellbook antes/depois com controles → enumeração por script → corte avaliado pelo mesmo critério), #5 (oráculo, regras e deck primeiro; simulador só como apoio) e `references/user-standing-rules.md` §7 (probabilidade real de cada combo).
**Nenhuma lista foi alterada.** Isto é avaliação; quem decide o corte é você (o próprio `goldfish-log.md` do deck já registra que a escolha do que sai é sua).

> **Atualização posterior (2026-12-10, mesma sessão):** a **Anguished Unmaking** (no lugar da Requisition Raid) foi **simulada** a pedido do usuário: [`../2026-12-10-anguished-unmaking/LEIAME.md`](../2026-12-10-anguished-unmaking/LEIAME.md). Resultado: nenhum custo mensurável nos motores (vitória até T8 −0,02 ±0,19 pp, N=10.000), só −3 de vida por conjuração; o valor da carta (resposta em instante) segue 📊. A mesma rodada achou e corrigiu no simulador o custo da Requisition Raid (Spree: custo mínimo real 2, não 1). O resto desta avaliação (Teysa etc.) segue **sem simulação**; onde o texto abaixo diz "nada foi simulado", vale para o que não é a Unmaking.

## Veredito

**Nossa lista, o que vale pegar da dela (nesta ordem):**
1. **Teysa Karlov**, no lugar de **Phyrexian Reclamation**. É a melhor da rodada: 9 cartas nossas ganham com ela e o motor de "Treasure animado sacrificado = criatura morrendo", que você já mediu no log, passa a disparar duas vezes.
2. **Anguished Unmaking**, no lugar de **Requisition Raid**. Fecha a lacuna que o seu `goldfish-log.md` (2026-10-03) já tinha achado: não temos resposta a artefato, encantamento ou planeswalker em instant.
3. **Savai Triome + Nomad Outpost**, no lugar de **Demolition Field + Rogue's Passage**. Mais fonte de R (a cor mais apertada) sem tocar em nenhum motor.
4. **Alchemist's Talent**: vale medir (é o único payoff de Treasure que repete o Goldspan num encantamento), mas não definiu corte e não está no simulador.

**Lista dela, o que vale pegar da nossa:**
1. **Teferi's Protection**, no lugar de **Structural Assault**. É a única proteção real que falta a 36 criaturas, e com a Austere Command que ela já tem vira varredura de mão única.
2. **Gleaming Splendor**, no lugar de **Reconnaissance**. Pelo motor (Treasure + compra, e combina com a Smuggler's Share e a Smothering Tithe dela), **não pelo combo**: o combo é cauda (0,29% até o T8).
3. **Mirkwood Bats**, no lugar de **Marshland Bloodcaster**: o dreno que falta a um deck com 28 fontes de Treasure.
4. **Xorn**, no lugar de **Bold Plagiarist**: +1 Treasure por evento e, com Splendor + Tithe, o segundo combo dela.

**Achados que valem mais que qualquer troca:**
- **Nenhuma mistura cria combo novo.** Somei cada lista às 41 cartas não-terreno exclusivas da outra (140 cartas cada): o Spellbook devolveu **os mesmos 4 combos** que a nossa lista já tem. Combos só aparecem ao somar cartas, então **nenhuma troca possível entre essas 82 cartas cria um combo que não esteja nesses 4**, e nenhum dos cortes propostos pertence a combo ou a "quase" das bases.
- **Os combos são eventos de cauda**, não plano: 0,18% a 1,56% até o T6–T12 (tabela abaixo). Adicionar Splendor à lista dela por causa do combo seria erro.
- **Correção de uma afirmação minha no comparativo:** a Alibou não faz dano pelos Constructs (ver seção "Não recomendado").

## 1. Motores reais de cada deck (lidos da documentação, não de memória)

**Nossa** (`auditoria.md` §3–§7, `goldfish-log.md`): 30 fontes de Treasure + multiplicadores (Academy Manufactor, Xorn, Anointed Procession); Vihaan anima os Treasures em Constructs 3/3 Assassin (vigilância e pressa, por serem outlaws); sacrifício e dreno (Ashnod's Altar, Krark-Clan Ironworks, Mayhem Devil, Mirkwood Bats, Dictate of Erebos, Zulaport, Sephiroth, Life Insurance); recursão (Back in Town, Lich-Knights' Conquest, Sevinne's, Phyrexian Reclamation, Witch of the Moors); Revel in Riches como vitória alternativa; 4 combos do Spellbook. **Do log:** o farm de Treasure animado com Dictate (`goldfish-log.md`, rodadas de 2026-10-04) trata cada Treasure animado sacrificado como uma criatura morrendo.
**Dela** (`COMPARATIVO.md`): criaturas outlaw/Assassin que ganham pelo combate, 28 fontes de Treasure, 5 rochas, 0 combos, 1 Game Changer.

## 2. Combos: a probabilidade real (`user-standing-rules.md` §7)

Cartas vistas N = 7 + T (Commander com 3+ jogadores compra no 1º turno); baralho de 99; **nenhuma das duas listas tem tutor de carta** (varredura de `search your library for` = 0). Script: `orquestracao/hipergeo.py`; saída: `resumos/hipergeo_saida.txt`.

| combo | T6 | T8 | T10 | T12 |
|---|---|---|---|---|
| Nossa: Splendor + Tithe + {Procession, Goldspan ou Xorn} | 0,49% | 0,77% | 1,12% | 1,56% |
| Nossa: Altar + Mahadi + Revel in Riches | 0,18% | 0,29% | 0,43% | 0,62% |
| Nossa: qualquer um dos dois (Monte Carlo, 400 mil) | 0,67% | 1,04% | 1,56% | 2,17% |
| Dela + Splendor: Splendor + Tithe + Procession | 0,18% | 0,29% | 0,43% | 0,62% |
| Dela + Splendor + Xorn: Splendor + Tithe + {Procession ou Xorn} | 0,35% | 0,54% | 0,80% | 1,13% |

Isto é antes de contar mana, remoção ou o oponente. **Nenhum combo é razão para trocar carta.** O simulador do Vihaan marca Smothering Tithe e Gleaming Splendor como `opponent_dependent` e **não executa** o loop (Regra #4, adendo, item 3); com 1–2% até o T12, o piso que isso impõe é irrelevante para as conclusões, mas fica declarado.

## 3. Nossa lista

### 3.1 Teysa Karlov por Phyrexian Reclamation (recomendo)

**Oráculo** (cache, Scryfall ao vivo): `{2}{W}{B}`, Legendary Creature — Human Advisor. *If a creature dying causes a triggered ability of a permanent you control to trigger, that ability triggers an additional time. Creature tokens you control have vigilance and lifelink.*
**Rulings lidas antes de concluir** (2019-01-25, `dados/rulings.json.xz`): afeta também o "when this creature dies" da própria criatura; **gatilho de "sacrifice" não dobra** ("whenever you sacrifice a creature triggers only once"); "put into a graveyard from the battlefield" e "leaves the battlefield" dobram quando uma criatura-artefato ou ficha morre; criatura que morre ao mesmo tempo que a Teysa também dobra.

**O que ela toca nos motores da nossa lista (enumeração por script, `resumos/motores_saida.txt`, leitura à mão das 10 achadas):**
- **Dobram e rendem:** Dictate of Erebos (2 edicts por criatura nossa que morre), Zulaport Cutthroat, Pitiless Plunderer (2 Treasures), Life Insurance (2 Treasures por criatura não-ficha), Revel in Riches (2 Treasures por criatura de oponente, e o Treasure vira o 10º), Sephiroth (a 4ª resolução transforma: **2 mortes bastam**), Nadier's Nightblade, Agent of the Iron Throne, Marionette Master (artefato-criatura morrendo).
- **Dobra sem render:** Mari (o 2º gatilho não tem carta para exilar, leitura minha).
- **Não dobram:** Mayhem Devil e Mirkwood Bats (gatilhos de sacrifício e de ficha, pelo ruling).
- **O motor que você já mediu:** no farm de Treasure animado (`goldfish-log.md`, 2026-10-04) cada Treasure animado sacrificado é uma criatura morrendo. Com a Teysa, cada um dispara Dictate, Zulaport, Pitiless, Nadier's, Agent e Sephiroth **duas vezes**. O mesmo vale para os nossos wipes (Blasphemous Act e Mythos of Snapdax: sacrifício também é morrer).
- **Lifelink nas fichas:** os Treasures animados são fichas de criatura (ruling do Vihaan: mantêm as habilidades). O lifelink devolve vida que o deck paga: Black Market Connections (1 a 3 por vez), Life Insurance (1 por morte), os 3 painlands. E liga a **Witch of the Moors** (end step, "se você ganhou vida"): hoje ela depende de Olivia, Aya, Sephiroth, Zulaport, Nadier's, Kambal e do extort da Life Insurance (7 fontes, por script); o lifelink nas fichas é uma fonte a mais que só exige que os Constructs causem dano.

**Custo e riscos:** é criatura de 4 MV (14 quatro-drops → 15), `{W}{B}` sem `{R}`, e morre no nosso próprio Blasphemous Act (os gatilhos que ela dobra dobram na morte dela também, pelo ruling).
**Corte avaliado pelo mesmo critério (Regra #4, passo 4):** **Phyrexian Reclamation** (`{B}`, encantamento: `{1}{B}`, 2 de vida: devolve criatura à **mão**). Não alimenta nenhum motor (0 sinais no script), está em **0 combos e 0 "quase"** do Spellbook, é a mais lenta das 5 peças de recursão (Back in Town, Sevinne's, Lich-Knights' Conquest, Witch) e custa 2 de vida por uso num deck que já paga vida. Se preferir outro corte, a Teysa não depende dele.
**Spellbook:** 4 → 4 combos, 0 combo novo, controles positivo e de corte ok; 3 "quase" novos (cada um pede uma carta de fora das duas listas: Goblin Warrens, Nim Devourer, Olivia Voldaren).
**Não medido:** a Teysa **não está no simulador** (0 ocorrências em `vihaan_goldfish_v1.py`); um A/B exige implementar todas as cláusulas antes (Regra #1). Valor contra oponente real: 📊 não modelado.

### 3.2 Anguished Unmaking por Requisition Raid (recomendo)

**Oráculo:** `{1}{W}{B}`, instant. *Exile target nonland permanent. You lose 3 life.* **Ruling** (2024-04-12): alvo ilegal na resolução, nada acontece e você não perde a vida.
**A lacuna:** `goldfish-log.md` (Inevitable Defeat, 2026-10-03) registra que **Council's Judgment e Requisition Raid são as únicas respostas a encantamento, artefato e planeswalker, nenhuma em instant**. A Anguished Unmaking é a resposta em instant a qualquer permanente não-terreno por 3 de mana (a Inevitable Defeat faz o mesmo por 4, com `{R}`, e foi avaliada e não entrou).
**Interações:** comete crime (Magda, "whenever you commit a crime": Treasure tapped, 1×/turno), como Path, Shoot the Sheriff e Deadly Derision já fazem. Os 3 de vida entram na mesma conta da seção 3.1 (a Teysa devolve vida).
**Corte:** Requisition Raid (sorcery; destrói artefato e/ou encantamento por 1 mana cada; o 3º modo, contadores, não tem uso no nosso deck). Não alimenta motor, 0 combos, 0 "quase". Você perde o preço de 1 a 2 mana e o 2-em-1.
**Spellbook:** 4 → 4, 0 novo, 0 "quase" novo, controles ok.
**Apoio do simulador (só apoio):** a Inevitable Defeat no lugar de Requisition Raid deu −0,03 ±0,16 pp de win ≤T8; o goldfish não tem permanente de oponente para o efeito atuar, então isso não mede a carta.

### 3.3 Savai Triome + Nomad Outpost por Demolition Field + Rogue's Passage (recomendo)

**Oráculo:** Savai Triome: Land — Mountain Plains Swamp, entra virado, `{T}: Add {R}, {W}, or {B}`, Cycling `{3}`. Nomad Outpost: entra virado, `{T}: Add {R}, {W}, or {B}`.
**O que ganha:** fontes por contagem heurística: R 17 → 19, W 14 → 16, B 21 → 23. O R é a cor mais apertada (17 fontes para 30 pips, 0,57 por pip; W 0,67, B 0,60), com 5 cartas `{R}{R}`. A Triome tem os tipos básicos, então **Clifftop Retreat, Dragonskull Summit e Isolated Chapel** (que entram virados "unless you control a Plains/Swamp/Mountain") passam a entrar desvirados com ela.
**O que perde:** Demolition Field (destrói terreno não-básico de oponente) e Rogue's Passage (`{4}`: uma criatura inevitável). Nenhum dos dois alimenta motor. **Custo real:** 2 terrenos a mais entrando virados (hoje: Bojuka Bog e Path of Ancestry; Blood Crypt por 2 de vida; vários condicionais). Descontar o Nomad Outpost se achar que 4 virados é demais.
**Spellbook:** terrenos não entram em nenhum combo (a união com os terrenos dos dois lados deu os mesmos 4). **Não medido:** cor no simulador (o simulador do Vihaan não modela cor; o log mediu à parte).

### 3.4 Alchemist's Talent (vale medir; corte não definido)

**Oráculo:** `{3}{R}` Class. Nível 1: 2 Treasures **virados** ao entrar. Nível 2 (`{1}{R}`): *Treasures you control have "{T}, Sacrifice this artifact: Add two mana of any one color."* Nível 3 (`{4}{R}`): *whenever you cast a spell, if mana from a Treasure was spent to cast it, this Class deals damage equal to that spell's mana value to each opponent.* **Rulings** (2024-07-26): cada nível é uma habilidade ativada normal na pilha; não pode pular nível; níveis não se perdem.
**Por que aparece:** o nível 2 repete a cláusula do Goldspan Dragon **num encantamento** (não soma com o Goldspan, cada Treasure só é sacrificado uma vez, mas o ganho de mana sobrevive à remoção do Goldspan e não depende de ele estar na mão). O nível 3 é um payoff de dano para um deck onde a maioria das magias é paga com Treasure. Os 2 Treasures do nível 1 passam por Academy/Xorn/Procession.
**Custo:** 4 + 2 + 5 = **11 de mana** para os 3 níveis, cada degrau é útil sozinho.
**Spellbook:** 4 → 4, 0 novo, 0 "quase" novo. **Por que não defini corte:** os candidatos naturais são as outras cartas de 4 a 5 MV do motor de Treasure (Rain of Riches, Inspired Tinkering) e só um A/B os separa; o A/B exige implementar a carta (Regra #1).

### 3.5 Para medir antes de decidir (não recomendo trocar agora)

| carta (da lista dela) | o que o oráculo e a enumeração mostram | por que não agora |
|---|---|---|
| **Maskwood Nexus** `{4}` | Vira todas as criaturas **todo tipo** (ruling: changeling é CDA e vale em todas as zonas, então criaturas **no cemitério** também contam para Back in Town). Na nossa lista: 14 outlaws viram 29; Mari dá deathtouch e o gatilho de Treasure a Assassins/Mercenaries/Rogues; Olivia, Flint e Shared Animosity leem tipo; o token `{3},{T}` alimenta Mirkwood Bats e Kambal. | Os Constructs **já são** Assassins. O ganho é só nas 15 criaturas não-outlaw, e é um artefato de 4 MV que não cria Treasure. Spellbook: 0 combo, 6 "quase" novos (Ashnod's Altar + Maskwood + peça de fora). |
| **Layla Hassan** `{3}{W}` | Assassins que causam dano devolvem uma carta **histórica** do cemitério (24 históricas não-terreno na lista: lendárias, artefatos, Sagas); os Constructs contam. | Já temos 5 peças de recursão; o gargalo do deck não é recursão. |
| **Great Train Heist** `{R}` Spree | Combate adicional após esta fase (ruling: sem fases principais extras) e o gatilho do Vihaan "no início do combate" dispara de novo. Ruling: o modo `+1/+0 e first strike` só pega criaturas que já existem. | combate adicional + Treasure custam 5 de mana (os 3 modos, 7); só dobra o valor de combate (Olivia, Face-Breaker, Smaug), que é o jeito secundário de ganhar do nosso deck. |
| **Dihada, Binder of Wills** `{1}{R}{W}{B}` | `+2`: lendária ganha vigilância, lifelink e indestrutível (Smaug, Kellogg, Prosper). `−3`: revela 4, lendárias para a mão (18 na lista), o resto vai ao cemitério e rende 1 Treasure por carta. | 4 MV de planeswalker num deck sem proteção de planeswalker; Spellbook: 3 "quase" novos com peças de fora. |
| **Queen Marchesa** `{1}{R}{W}{B}` | Assassin com deathtouch e pressa; vira monarca (compra no end step). | Ruling: o monarca passa para quem causa dano de combate nele, e em mesa de 3+ jogadores isso é provável; as 3 cores. |

### 3.6 Não recomendo

- **Alibou, Ancient Witness:** o dano dela é "número de artefatos **virados**". O Vihaan dá vigilância aos outlaws, e os Constructs são Assassins: atacam sem virar e **não contam** (ruling de 2021-04-16: com vigilância, nenhum dano). Só contaria rochas e Treasures que entram virados. (Correção do comparativo.)
- **Austere Command e Structural Assault:** destroem artefatos, incluindo os nossos Treasures; já temos Blasphemous Act e Mythos of Snapdax.
- **Swords to Plowshares:** é o Path to Exile com outro efeito colateral (vida em vez de terreno), e **exilar não dispara gatilho de morte**; a Shoot the Sheriff (destroy) alimenta Revel in Riches, Life Insurance e Sephiroth. Sem ganho.
- **Port Razer** (`{3}{R}{R}`): precisa de dano de combate ao jogador e é um 5 MV `{R}{R}`.

## 4. Lista da Olívia

### 4.1 Teferi's Protection por Structural Assault (recomendo)

**Oráculo:** `{2}{W}`, instant. *Until your next turn, your life total can't change and you gain protection from everything. All permanents you control phase out. Exile Teferi's Protection.*
**Por que:** ela tem 36 criaturas e a proteção que tem é a Boros Charm (e o `+2` da Dihada). Com a **Austere Command** que ela já joga, Teferi's seguida da Austere resolve a varredura sem tocar nas permanentes dela (phased out = como se não existissem). É **Game Changer**: a contagem dela vai de 1 para 2 (nossa auditoria §11 tem o teto de Bracket 3 em 3; a lista dela **não foi auditada**).
**Corte:** Structural Assault (`{3}{R}{R}`, sorcery): *destroy all artifacts, then damage to each creature equal to the artifacts put into graveyards this turn*. Destrói **as próprias** Treasures, Signets, Sol Ring e Vehicle, e o dano atinge as 36 criaturas dela, num deck com 14 fontes de R.
**Spellbook:** 0 → 0, controles ok; 6 "quase" novos com cartas de fora (Ad Nauseam, Apocalypse, Balancing Act, Obliterate, Spellbinder, Worldfire).

### 4.2 Gleaming Splendor por Reconnaissance (recomendo, pelo motor)

**Oráculo:** `{1}{W}`. *Whenever an opponent draws their second card each turn, you create a Treasure token. `{2}{W}`: Two target players each draw a card.* **Rulings** (2026-06-29): dispara no máximo uma vez por turno por oponente; a ativação exige **dois jogadores diferentes**.
**Interação com a lista dela:** a **Smothering Tithe** (cada compra de oponente gera Treasure, a menos que pague `{2}`) e a **Smuggler's Share** (no end step, ela compra por cada oponente que comprou 2+ cartas no turno): ativar a Splendor depois da compra normal dá a cada oponente a 2ª carta, o que paga Treasure e Share. **Por isso o corte não é a Smuggler's Share** (a primeira versão deste cenário cortava ela; reconsiderei ao ler o oráculo e rodei de novo com a Reconnaissance).
**Corte:** Reconnaissance (`{W}`: `{0}`: tira atacante do combate e desvira). O Vihaan já dá vigilância aos outlaws dela (22), restam os não-outlaws. 0 combos, 0 "quase".
**Combo:** 0 → 1 (Procession + Splendor + Tithe); **0,29% até o T8, 0,62% até o T12** (seção 2). Não é o motivo.
**Cor:** `{W}` entra, `{W}` sai.

### 4.3 Mirkwood Bats por Marshland Bloodcaster (recomendo)

**Oráculo:** `{3}{B}`, voadora. *Whenever you create or sacrifice a token, each opponent loses 1 life.* 0 rulings.
**Por que:** o deck dela tem 38 cartas que criam ou sacrificam ficha (enumeração por script) e **28 fontes de Treasure**, mas nenhum dreno. O Bats é **por evento, não por ficha**: Procession, Xorn e Academy não multiplicam os gatilhos, só a frequência com que você cria e gasta Treasure.
**Corte:** Marshland Bloodcaster (`{4}{B}`, voadora: `{1}{B},{T}`: paga vida igual ao MV da próxima magia). Sem motor, 0 combos, 0 "quase". É um Warlock (outlaw: vigilância e pressa); o Bats não é outlaw. Se você quiser manter um 5 MV com voo, o corte pode ser outro.
**Spellbook:** 0 → 0; 1 "quase" novo (Plague of Vermin, de fora).

### 4.4 Xorn por Bold Plagiarist (recomendo)

**Oráculo:** `{2}{R}`. *If you would create one or more Treasure tokens, instead create those tokens plus an additional Treasure token.* Um evento de criação, +1 Treasure.
**Por que:** 28 fontes de Treasure e payoffs que leem o mana de Treasure gasto (Alchemist's Talent nível 3 e Kalain, que põe contador por mana de Treasure gasto). Com a Splendor, forma o **2º combo** (Splendor + Tithe + Xorn).
**Corte:** Bold Plagiarist (`{3}{B}`, flash: copia contadores que o oponente põe em criatura). Depende de contador de oponente; perde um corpo outlaw (22 → 21). Xorn não é outlaw (Elemental).
**Spellbook:** 0 → 0 sozinho; com a Splendor, 0 → 2 combos (0,54% até o T8).

### 4.5 Outros empréstimos que o oráculo sustenta (menos prioritários)

- **Back in Town** (`{X}{2}{B}`): ela tem 22 outlaws e **só uma peça de recursão** (Layla). Com a Maskwood Nexus que ela já joga, **toda criatura no cemitério é outlaw** (ruling: changeling vale em todas as zonas), então o X devolve qualquer criatura.
- **Interação:** ela tem 3 remoções pontuais (Swords, Anguished Unmaking, Hell to Pay) contra 5 nossas. **Council's Judgment** (não escolhe alvo), **Path to Exile** e **Deadly Derision** (destrói e cria Treasure) entrariam no padrão dela. Não rodei corte nem A/B para elas (a união de 140 cartas cobre o Spellbook).
- **Smaug the Magnificent e Goldspan Dragon:** pagam o plano de dano dela (Smaug: dano = Treasures), mas são `{R}{R}` e ela tem 14 fontes de R e já 2 cartas `{R}{R}`; vira tensão de cor.
- **Ashnod's Altar + Revel in Riches:** as duas juntas criam o combo com a Mahadi que ela já tem (0 → 1 combo), a 0,29% até o T8; Revel sozinha é vitória alternativa, mas exige 10 Treasures no upkeep num deck que os gasta.
- **Não:** Blasphemous Act (mata as 36 criaturas dela).

## 5. Spellbook antes e depois (todas as trocas e controles)

Dados: `dados/` (brutos `.json.xz`). Cada cenário roda `find-my-combos` e `estimate-bracket` e **dois controles**: positivo (lista + Basalt Monolith + Rings of Brighthearth mostra o combo) e de corte (lista + Basalt Monolith + Mind Stone **não** pode mostrá-lo). Os 152 nomes foram **resolvidos antes** (a API ignora nome que não reconhece): **0 não reconhecidos**. `o_ctrl_corte_tithe` e `h_ctrl_corte` são os controles de corte da avaliação: tirar a Smothering Tithe faz os 3 combos sumirem.

| cenário | lista | entra | sai | combos | combo | "quase" | Game Changers | ctrl + | ctrl corte |
|---|---|---|---|---|---|---|---|---|---|
| o_teysa | nossa | Teysa Karlov | Phyrexian Reclamation | 4 → 4 | nenhum | 98 → 101 (+3 / −0) | Smothering Tithe, Teferi's Protection | sim | sim |
| o_unmaking | nossa | Anguished Unmaking | Requisition Raid | 4 → 4 | nenhum | 98 → 98 (+0 / −0) | Smothering Tithe, Teferi's Protection | sim | sim |
| o_talent | nossa | Alchemist's Talent | — | 4 → 4 | nenhum | 98 → 98 (+0 / −0) | Smothering Tithe, Teferi's Protection | sim | sim |
| o_layla | nossa | Layla Hassan | — | 4 → 4 | nenhum | 98 → 98 (+0 / −0) | Smothering Tithe, Teferi's Protection | sim | sim |
| o_maskwood | nossa | Maskwood Nexus | — | 4 → 4 | nenhum | 98 → 104 (+6 / −0) | Smothering Tithe, Teferi's Protection | sim | sim |
| o_heist | nossa | Great Train Heist | — | 4 → 4 | nenhum | 98 → 99 (+1 / −0) | Smothering Tithe, Teferi's Protection | sim | sim |
| o_dihada | nossa | Dihada, Binder of Wills | — | 4 → 4 | nenhum | 98 → 101 (+3 / −0) | Smothering Tithe, Teferi's Protection | sim | sim |
| o_marchesa | nossa | Queen Marchesa | — | 4 → 4 | nenhum | 98 → 98 (+0 / −0) | Smothering Tithe, Teferi's Protection | sim | sim |
| o_swords | nossa | Swords to Plowshares | — | 4 → 4 | nenhum | 98 → 98 (+0 / −0) | Smothering Tithe, Teferi's Protection | sim | sim |
| o_todas9 | nossa | 9 cartas | — | 4 → 4 | nenhum | 98 → 111 (+13 / −0) | Smothering Tithe, Teferi's Protection | sim | sim |
| o_ctrl_corte_tithe | nossa | — | Smothering Tithe | 4 → 1 | PERDEU: Anointed Procession + Gleaming Splendor + Smothering Tithe; Gleaming Splendor + Goldspan Dragon + Smothering Tithe; Gleaming Splendor + Smothering Tithe + Xorn | 98 → 96 (+3 / −5) | Teferi's Protection | sim | sim |
| h_splendor | olivia | Gleaming Splendor | Smuggler's Share | 0 → 1 | NOVO: Anointed Procession + Gleaming Splendor + Smothering Tithe | 26 → 32 (+7 / −1) | Smothering Tithe | sim | sim |
| h_bats | olivia | Mirkwood Bats | Bold Plagiarist | 0 → 0 | nenhum | 26 → 27 (+1 / −0) | Smothering Tithe | sim | sim |
| h_teferi | olivia | Teferi's Protection | Structural Assault | 0 → 0 | nenhum | 26 → 32 (+6 / −0) | Smothering Tithe, Teferi's Protection | sim | sim |
| h_xorn | olivia | Xorn | Reconnaissance | 0 → 0 | nenhum | 26 → 28 (+2 / −0) | Smothering Tithe | sim | sim |
| h_revel_altar | olivia | Revel in Riches, Ashnod's Altar | — | 0 → 1 | NOVO: Ashnod's Altar + Mahadi, Emporium Master + Revel in Riches | 26 → 50 (+24 / −0) | Smothering Tithe | sim | sim |
| h_academy | olivia | Academy Manufactor | — | 0 → 0 | nenhum | 26 → 26 (+0 / −0) | Smothering Tithe | sim | sim |
| h_ctrl_corte | olivia | Gleaming Splendor | Smothering Tithe | 0 → 0 | nenhum | 26 → 26 (+0 / −0) | nenhum | sim | sim |
| h_quatro | olivia | Gleaming Splendor, Mirkwood Bats, Teferi's Protection, Xorn | Smuggler's Share, Bold Plagiarist, Structural Assault, Reconnaissance | 0 → 2 | NOVO: Anointed Procession + Gleaming Splendor + Smothering Tithe; Gleaming Splendor + Smothering Tithe + Xorn | 26 → 39 (+14 / −1) | Smothering Tithe, Teferi's Protection | sim | sim |
| h_splendor2 | olivia | Gleaming Splendor | Reconnaissance | 0 → 1 | NOVO: Anointed Procession + Gleaming Splendor + Smothering Tithe | 26 → 32 (+7 / −1) | Smothering Tithe | sim | sim |
| h_xorn2 | olivia | Xorn | Bold Plagiarist | 0 → 0 | nenhum | 26 → 28 (+2 / −0) | Smothering Tithe | sim | sim |
| h_bats2 | olivia | Mirkwood Bats | Marshland Bloodcaster | 0 → 0 | nenhum | 26 → 27 (+1 / −0) | Smothering Tithe | sim | sim |
| h_splendor_xorn | olivia | Gleaming Splendor, Xorn | Reconnaissance, Bold Plagiarist | 0 → 2 | NOVO: Anointed Procession + Gleaming Splendor + Smothering Tithe; Gleaming Splendor + Smothering Tithe + Xorn | 26 → 32 (+7 / −1) | Smothering Tithe | sim | sim |
| h_quatro2 | olivia | Gleaming Splendor, Mirkwood Bats, Teferi's Protection, Xorn | Reconnaissance, Marshland Bloodcaster, Structural Assault, Bold Plagiarist | 0 → 2 | NOVO: Anointed Procession + Gleaming Splendor + Smothering Tithe; Gleaming Splendor + Smothering Tithe + Xorn | 26 → 39 (+14 / −1) | Smothering Tithe, Teferi's Protection | sim | sim |
| U_nossa+soDela | nossa | 41 cartas | — | 4 → 4 | nenhum | 98 → 131 (+33 / −0) | Smothering Tithe, Teferi's Protection | sim | sim |
| U_olivia+soNossa | olivia | 41 cartas | — | 0 → 4 | NOVO: Anointed Procession + Gleaming Splendor + Smothering Tithe; Ashnod's Altar + Mahadi, Emporium Master + Revel in Riches; Gleaming Splendor + Goldspan Dragon + Smothering Tithe; Gleaming Splendor + Smothering Tithe + Xorn | 26 → 131 (+106 / −1) | Smothering Tithe, Teferi's Protection | sim | sim |

`quase` = combos de 3 cartas a que falta 1 peça; as peças que faltam estão **fora** das duas listas. Os cenários `h_splendor`, `h_xorn`, `h_bats` e `h_quatro` usam a **primeira escolha de corte** (Smuggler's Share, Bold Plagiarist, Structural Assault, Reconnaissance); os `*2`, `h_splendor_xorn` e `h_quatro2` usam os cortes finais recomendados acima. O primeiro lote fica arquivado e marcado como superado nos cortes (as combinações de cartas que entram não mudam); nada foi apagado.

## 6. O que NÃO foi verificado (Regra #7)

- **Nada foi simulado.** Nenhuma das cartas candidatas está no simulador; um A/B de qualquer uma exige implementar todas as cláusulas (Regra #1) e eu não o fiz. Para a lista dela não existe simulador.
- **Valor contra oponente real** (remoção, bloqueio, contramágica) está fora do goldfish: Teysa, Anguished Unmaking, Teferi's Protection, Bats e Splendor dependem dele.
- **Cortes** são minha proposta por oráculo e motores (0 sinais no script, 0 combos, 0 "quase"), **não** uma auditoria de todas as 99 cartas: a matriz de motores é heurística por regex (perde, por exemplo, Mayhem Devil e Sentinel Sarah Lyons) e eu li à mão só as cartas citadas.
- **Cor:** contagem de fontes por heurística; a recomendação 3.3 não foi checada no simulador.
- **Bracket da lista dela não auditado**; a tag do Spellbook não é o Bracket oficial.
- **Preço não comparado.**
- **Probabilidades** assumem 99 cartas, nenhuma carta que busque e a regra de compra no 1º turno; não contam mana nem a necessidade de sobreviver um ciclo de turno.
- Não revi as outras 80+ cartas exclusivas de cada lado uma a uma: só as listadas acima têm leitura de oráculo e de ruling nesta rodada.
