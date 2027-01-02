# MTG-Code — regras permanentes deste repositório

## Regra #1 (obrigatória, sem exceção): TODA habilidade de TODA carta tem que estar implementada

A partir de 2026-09-14, por pedido explícito do usuário ("SEMPRE USE TODAS
AS HABILIDADES DE TODAS AS CARTAS DE HOJE EM DIANTE"), esta é a regra
permanente pra qualquer trabalho neste repositório — simulador novo,
correção pontual, ou adição/troca de carta numa lista existente:

**Toda carta (comandante + decklist) tem TODAS as suas habilidades reais
modeladas no simulador correspondente — nunca só a habilidade "principal"
ou a mais óbvia, nunca só metade de uma carta com 2+ cláusulas.** Isso
inclui: estáticos, ETB, morte/leaves-the-battlefield, ativadas (mesmo as
"secundárias" ou de baixo custo), Sagas (todos os capítulos), custos
alternativos reais (Flashback/Escape/Adventure/Evoke/Warp/Plot/Kicker),
gatilhos "whenever" (mesmo os que parecem redundantes com outra carta), e
qualquer cláusula extra além da primeira frase do oráculo.

### Como fazer isso de verdade (método já validado em 17 decks nesta sessão)

1. **Nunca confiar em memória de oráculo.** Buscar o texto real ao vivo via
   Scryfall (`POST /cards/collection` em lote pra maioria; `/cards/named?
   fuzzy=` individual pra MDFC/split/adventure que o batch erra) antes de
   julgar qualquer carta como "correta" ou "já implementada". Cartas levam
   errata (ex.: Skullclamp em 2023) — o texto que você lembra pode estar
   desatualizado.
2. **Ler o arquivo `.py` inteiro, não só a função relacionada à carta.**
   A maioria dos gaps reais encontrados nesta sessão eram implementação
   PARCIAL: a carta tinha código, mas só pra uma das suas 2+ cláusulas —
   invisível se você só grepar o nome da carta e olhar 1 ocorrência.
3. **Comparar clausula-por-cláusula**, cada frase/parágrafo do oráculo
   contra o código, marcando ✅ implementado, 🐛 corrigido nesta rodada, ou
   📊 estrutural (ver critério abaixo).
4. **Rodar uma varredura automatizada de "tags/nomes órfãos"** (definidos
   em `add()`/`CARD_DB`, nunca referenciados em nenhum dispatch fora
   dali) como primeira triagem — pega tags fantasma, mas NÃO pega
   implementação parcial (uma tag pode estar corretamente referenciada e
   ainda cobrir só parte da carta). As duas técnicas são complementares,
   nunca use só uma.

### Bugs recorrentes pra procurar especificamente (taxonomia confirmada nesta sessão)

- Habilidade ativada com `{T}` que nunca é bloqueada por doença de
  invocação, ou que compartilha o mesmo `{T}` de outra habilidade da MESMA
  fonte sem cobrar as duas.
- Custo de ativação (mana ou vida) nunca de fato deduzido — "mana
  fantasma".
- Efeito estático (anthem, CDA tipo "power = terrenos que controlo",
  contador acumulado) lido em UMA função mas não propagado pra TODAS as
  outras que leem poder/custo/mana daquele mesmo permanente.
- Gatilho compartilhado (morte de criatura, sacrifício, "sempre que você
  compra") ligado só em ALGUNS dos pontos reais do arquivo onde esse
  evento acontece, não em TODOS.
- Carta registrada no `CARD_DB`/dispatch sob um nome, checada em outro
  lugar com nome diferente/abreviado (nunca bate).
- Busca/fetch aplicado sem a restrição de tipo real do oráculo (ex.:
  Farseek só busca terreno básico + Plains/Island/Swamp/Mountain type,
  não "qualquer terreno").
- Custo alternativo real (Evoke, Flashback, Warp, Escape, Plot, Adventure)
  simplesmente inexistente no código — carta só é conjurada pelo custo
  cheio.
- Saga com só o capítulo I implementado, capítulos seguintes nunca
  avançam.
- Fórmula dinâmica real (escala com board state) achatada pra um número
  fixo aproximado quando o arquivo já rastreia os dados pra calcular o
  valor exato.

### Único critério válido pra NÃO implementar algo: impossibilidade estrutural, nunca julgamento de valor

- 📊 **N/A estrutural aceitável:** a habilidade depende de estado de
  OPONENTE real que este simulador goldfish-solo não modela (remoção
  visando permanente do oponente, "target opponent", vida real de
  oponente, bloqueio). Mesmo assim, sempre que possível, contar a
  carta/ativação como métrica proxy (ex.: "spells de interação
  conjurados") em vez de simplesmente ignorá-la.
- ❌ **NUNCA aceitável:** decidir não implementar por achar o efeito "de
  baixo valor esperado", "raro demais pra importar", ou qualquer variação
  de julgamento de valor subjetivo. Se a carta tem a habilidade e ela é
  fisicamente modelável neste motor (mesmo que rara), ela entra.
- Sempre documentar cada decisão de 📊 com a cláusula real do oráculo
  citada — nunca com a própria opinião de que "não vale a pena".

### Constrangimentos que continuam valendo

- Nunca adicionar/cortar carta de nenhuma decklist — correção é sempre
  só de implementação.
- Nunca fabricar estado de tabuleiro do oponente pra fazer uma habilidade
  "funcionar" — usar sempre a convenção de métrica proxy já estabelecida
  (contagem de uso, não efeito de board simulado).
- Toda correção precisa de validação real antes de comitar: smoke test
  (contagem de cartas, 0 desconhecidas/duplicadas), 2.000 partidas antes/
  depois (mesma seed) mostrando a métrica nova se mover na direção
  esperada, 20.000 partidas de regressão com 0 exceções, e teste unitário
  dirigido confirmando que cada correção específica dispara de verdade.
- Documentar toda rodada em `checklist-oraculo.md` (achados + correções +
  validação) e `goldfish-log.md` (números antes/depois) do deck
  correspondente.

Esta regra vale pra QUALQUER trabalho futuro neste repositório, incluindo
decks totalmente novos, não só correções em decks existentes.

## Regra #2 (obrigatória): nunca marcar uma carta como ausente/desconhecida sem checar `flavor_name` no Scryfall

Achado real em 2026-09-14 (deck Beorn/Thranduil): vários decks deste
repositório usam cartas impressas em produtos "Universes Beyond" (Secret
Lair Drop de Avatar/Final Fantasy, Marvel Universe, Tales of Middle-earth)
com nome de capa diferente do nome real da carta — ex.: "Huu's Reach" é a
impressão Avatar de **Kodama's Reach**; "Aerith's Curaga Magic" é a
impressão Final Fantasy de **Heroic Intervention**; "Doom Variant" é a
impressão Marvel de **Roaming Throne**; "The Party Tree"/"Fangorn Forest"
são impressões Tales of Middle-earth de **The Great Henge**/**Yavimaya,
Cradle of Growth**. Nomes assim NÃO batem com o `oracle_id` real por texto
literal, e se o usuário mandar uma lista com esses nomes, uma comparação
ingênua de string vai apontar a carta como "removida"/"desconhecida"
quando ela pode estar lá o tempo todo sob o nome real.

**Antes de marcar qualquer carta como ausente, trocada ou desconhecida ao
comparar listas ou validar o `CARD_DB`:** buscar o nome exato no Scryfall
via `/cards/search?q="Nome Exato"` — se vier um resultado com `flavor_name`
igual ao nome buscado, o campo `name` da resposta é a carta real; resolver
pra esse nome antes de qualquer julgamento. Só depois dessa checagem
concluir que uma carta genuinamente saiu da lista.

## Regra #3 (obrigatória): habilidade "implementada" não basta — os CONCEITOS COMPARTILHADOS que ela usa (o que é "Urso", "criatura", "controla X") também têm que estar certos pra TODA carta que os lê

Achado real em 2026-09-14 (deck Beorn, reportado pelo usuário na própria
mesa): a habilidade do comandante ("if you control three or more Bears,
draw two cards") JÁ tinha código, JÁ disparava, JÁ contava Ursos — e ainda
assim estava errada, porque a função central `bears_in_play()` (usada por
essa E por outras cartas) exigia `is_creature(c)` antes de reconhecer um
Urso, excluindo Firdoch Core (artefato com Changeling, raramente animado)
da contagem. A ruling oficial do Firdoch Core no Scryfall confirma:
Changeling concede o tipo de criatura **mesmo fora de criatura** ("Kindred
is a card type that allows noncreature cards to have creature types").

**A lição não é "faltou 1 carta" — é que a auditoria clausula-a-clausula
("essa carta tem código?") não pega esse tipo de bug**, porque a carta
com a habilidade (Beorn) e a carta com o problema real (Firdoch Core) são
DIFERENTES. O bug mora numa função auxiliar compartilhada, não na carta
auditada. Isso só aparece auditando o CONCEITO (tudo que responde "o que
conta como X"), não a carta isoladamente.

**Daqui pra frente, além de clausula-a-clausula por carta:**
1. Pra toda função central que define um conceito compartilhado (`is_bear`,
   `is_creature`, `color_sources`, `ready_creatures`, etc.) — listar TODA
   carta do deck que esse conceito toca, não só a que "dá nome" à função.
2. Pra toda carta com Changeling, Kindred, ou qualquer estático que redefina
   tipo/característica de permanente (ex.: "this is every creature type",
   "treat this as a X") — buscar a **ruling** no Scryfall (`rulings_uri`,
   não só `oracle_text`) ANTES de decidir se ela conta ou não pra outras
   cartas do deck que fazem type-checking ("Bears you control", "creatures
   you control that are X"). Oracle text sozinho geralmente não deixa claro
   se o efeito vale fora de criatura — a ruling geralmente deixa.
3. Ao corrigir uma função central, sempre grepar TODOS os call sites dela
   no arquivo antes de mudar (ver caso do Springleaf Parade nesse mesmo
   commit: quase criei um bug novo removendo o filtro errado, se não
   tivesse checado todos os outros usos primeiro).

### Reincidência (2026-09-29, Sarkhan the Masterless): ler a ruling ANTES de escrever o código, não depois

O item 2 acima já mandava buscar a `rulings_uri` de toda carta que redefine
tipo. Na Sarkhan ("each planeswalker you control becomes a 4/4 red Dragon
creature") eu escrevi o efeito e rodei o A/B primeiro, com uma premissa minha
("o PW animado não ativa mais"), e só li as rulings depois. O ruling de
2019-05-03 diz o contrário: *"you can still activate their loyalty abilities
if you haven't done so yet this turn"*. Refiz o código e descartei um lote de
A/B. Na Vronos foi igual (o Construct ataca no mesmo turno se o artefato já
estava em campo). **Passo obrigatório antes de implementar qualquer carta
candidata: baixar as rulings (`rulings_uri`), listar cada uma no
`checklist-oraculo.md` e conferir o código contra elas.** Vale pra toda carta
com "becomes", "phase out", "gains control", "copy" ou substituição, não só
Changeling/Kindred.

## Regra #4 (obrigatória): avaliar sugestão de carta = comparar com os MOTORES do deck e as OUTRAS cartas, nunca poder isolado

Pedido explícito do usuário em 2026-09-15 (deck Megatron), depois de eu
avaliar Melded Moxite vs Demand Answers só pelo ângulo "quantas cartas
compra" e errar a chamada — o usuário trouxe a comparação certa por conta
própria (Ultron copia, alimenta o flip do Megatron, é alvo de
Engineer/Welder) e eu tive que corrigir minha recomendação depois:
**"É esse tipo de lógica que eu quero que vc utilize ao avaliar cada
sugestão minha, comparar com os motores do deck e as outras cartas do
deck!"**

**Daqui pra frente, toda vez que o usuário propuser incluir, cortar ou
trocar uma carta (em QUALQUER deck deste repositório), a avaliação nunca
pode parar em "essa carta é boa/isolada por si". Tem que, na ordem:**

1. Buscar o oráculo real da carta no Scryfall (Regra #1/#2 — nunca por
   memória).
2. Listar os motores/subsistemas reais do deck em questão (ex. no
   Megatron: weld/recursão de artefato, cheat-to-play, Warstorm Surge
   como dano, sacrifício pro flip do comandante, Pia's Revolution como
   seguro) e checar, cláusula por cláusula do oráculo da carta nova,
   **em quantos desses motores ela entra** — não só o efeito óbvio de
   quando ela resolve.
3. Checar interação com cartas ESPECÍFICAS já na lista que têm
   restrição de tipo/custo relevante (ex.: Goblin Engineer só reanima
   MV ≤3; Goblin Welder/Trash for Treasure exigem "artifact card", uma
   sorcery/instant nunca serve de alvo; Ultron/anthem/doubling só
   disparam em permanente entrando, nunca em spell instantânea) — isso
   frequentemente decide o caso mais do que o efeito isolado da carta.
4. Comparar contra a alternativa real (o que está saindo, se for troca)
   pelo MESMO critério — quantos motores/interações a carta que sai
   também alimentava, não só quantas cartas ela comprava.
5. Só then dar a recomendação, e citar explicitamente qual motor/carta
   da lista cada ponto da lógica referencia (nunca "essa é mais forte"
   sem dizer com o que ela interage de verdade nesse deck específico).

Isso vale tanto pra avaliar sugestão do usuário quanto pra eu propor
sugestão minha (upgrade, corte por EDHREC, etc.) — a mesma lógica
relacional, nunca julgamento de power level isolado.

### Adendo obrigatório (2026-09-28): combos e documentação do deck, ANTES de listar motores

Cobrança real do usuário: *"Bladewing não tem um combo no deck? Vc avaliou
isso na sua consideração?"* e *"Como vc ainda erra por não seguir as
regras que criei?"*. Eu recomendei cortar Bladewing the Risen pra Tiamat
sem ver que ela é peça do infinito **Miirym + Bladewing + Terror of the
Peaks**. O combo estava registrado na `auditoria.md` do próprio deck
desde 2026-08-27, via Commander Spellbook. A Regra #4 existia; eu listei
os "motores" de memória, e combo não entrou na lista. O passo 2 acima não
é executável sem as duas checagens abaixo, que passam a ser parte dele:

1. **Ler a documentação do deck antes de listar motores.** Isso vale pra
   `auditoria.md`, `checklist-oraculo.md` e `goldfish-log.md`, com grep
   de "combo", "infinit", "loop" e do nome de CADA carta envolvida (a que
   entra e toda candidata a sair). Nunca listar motores de memória.
2. **Rodar o Commander Spellbook com a lista ANTES e DEPOIS de cada troca
   avaliada.** Endpoint: `POST
   https://backend.commanderspellbook.com/find-my-combos`, comandante +
   lista. O combo que SOME com a troca é custo da troca. O que APARECE
   (inclusive um tutor que monta combo já existente) é ganho, e também
   pode mudar o Bracket (Regra 7 de `user-standing-rules.md`). A
   diferença entra no relatório, com o nome do combo. **A API ignora, sem
   erro, nome de carta que não reconhece** (achado de 2026-10-05, deck
   Mothman): "nenhum combo novo" com nome não reconhecido é resultado
   vácuo. Resolver cada nome antes via `GET /cards/?q=<nome>` (cartas de
   2 faces entram como `Frente // Verso`), registrar no arquivo de dados
   se foi reconhecido, e rodar sempre um **controle positivo** (combo
   conhecido tem de aparecer) e um **controle de corte** (cortar peça de
   combo da lista tem de fazê-lo sumir). Rodadas antigas deste
   repositório que passaram nomes sem essa checagem não foram reauditadas.
3. **Conferir se o simulador executa o combo.** Se não executa, o valor
   da peça no A/B é piso, e isso vira fix no simulador (Regra #5) antes de
   concluir.
4. **Pra toda carta avaliada (a que entra e cada candidata a sair) com
   gatilho ou estático que depende de uma condição — tipo de criatura,
   "Treasure", "artifact", "Dragon", "nontoken" — enumerar POR SCRIPT
   quais cartas da lista satisfazem essa condição**, lendo `type_line` e
   `oracle_text` ao vivo (Changeling e Kindred contam em toda zona; buscar
   a ruling). Nunca listar de memória. Cobrança real de 2026-09-28: *"Vc
   esqueceu que com ela em campo, toda vez que eu tap o Firdoch Core eu
   gero um tesouro. Fica chato ter que te lembrar isso o tempo todo!"*.
   Ao varrer o conceito "Dwarf" (Magda, Firdoch Core, Morophon) e "Treasure
   que você controla" achei 4 furos no simulador, todos subestimando a
   Magda: o Morophon não contava como Dwarf, a Magda não dava +1/+0 aos
   outros Dwarves, Treasure de outra fonte não contava pro tutor, e
   Treasure não gasto sumia no fim do turno. Cortar a Magda passou de
   "aceitável" a "não vale". Regra #3 vale também pra avaliar cartas, não
   só pra auditar o simulador.

5. **Bracket e Game Changers (2026-12-14):** a lista de Game Changers e os Brackets
   vigentes são os do anúncio oficial da Wizards de 2026-12-14 (59 cartas; Brackets
   Exhibition, Battlecruiser, Clash, High-Power, Unlimited), em
   `game-changers/LISTA-VIGENTE.md`. **Scryfall `is:gamechanger` e a flag do
   Commander Spellbook estavam na lista antiga nesse dia**; a flag `game_changer` do
   `scryfall-cache/oracle-cache.json` segue a Wizards. Antes de dizer quantos Game
   Changers um deck tem, ler a lista vigente (Regra 24 de
   `references/user-standing-rules.md`). Nos Brackets 1–3 a cláusula "antes do turno
   6" acabou: combo de 2 cartas pretendido barra o Bracket independentemente da
   probabilidade. Nunca trocar carta nem mudar o Bracket declarado sem o usuário;
   reconferir nos check-ins de 2027 (8 mar, 21 jun, 4 out, 13 dez).

## Regra #5 (obrigatória): a análise prioriza o DECK real (oráculo + regras + jogo real), o simulador é evidência de apoio, nunca a fonte da verdade

Achado real em 2026-09-17 (deck Megatron): pedi 3 candidatas a corte e
sugeri Ironsoul Enforcer com base numa métrica que instrumentei — quantas
vezes a habilidade "attacks alone" disparava rodando o goldfish. O número
saiu baixo porque a IA do simulador tem uma convenção fixa (`all_
attackers_combat`: ataca com toda criatura pronta, sempre, todo turno) que
**nunca escolhe deliberadamente atacar só com uma criatura** — então a
métrica media uma limitação da IA do goldfish, não o valor real da carta.
O usuário corrigiu direto: Megatron é o próprio comandante, então "attacks
alone" se satisfaz SÓ com ele atacando, de propósito, puxando um combo
real (Ironsoul reanima artefato do cemitério → Megatron sacrifica esse
artefato pro próprio gatilho de ataque → dano + flip → dano de combate →
converte de novo no postcombat, gera mana). Mesmo padrão de erro também
nas outras 2 candidatas da mesma rodada: Clever Concealment marcada como
"sem sinergia" só porque o goldfish solo não modela remoção real de
oponente pra ela proteger contra (mas é literalmente uma Teferi's
Protection não-GC — altíssimo power level real); Heartless Conscription
marcada como "starva a recursão" sem considerar que o próprio "mana of
any type" dela pluga direto no mana incolor que o Megatron já produz.
Depois de eu confirmar os 3 erros, o usuário perguntou diretamente: **"Vc
consegue fazer a análise priorizando o deck ao invés do goldfish?"**

**A partir de agora, pra QUALQUER avaliação de carta (corte, inclusão,
troca) ou pergunta sobre "essa carta funciona bem aqui?", a ORDEM de
prioridade é sempre:**

1. **Oráculo real (Scryfall) + regras reais do Magic** — incluindo linhas
   de jogo deliberadas que um jogador real escolheria (atacar sozinho de
   propósito, guardar mana, sequenciar gatilhos numa ordem específica),
   não só o que "acontece sozinho" numa partida.
2. **Motores e cartas reais do deck** (Regra #4) — sinergias, restrições
   de tipo/custo, interações específicas.
3. **Comportamento atual do simulador** — usado só como evidência de
   APOIO (confirmar magnitude, achar bug de implementação real). NUNCA
   como árbitro de se uma carta/linha é boa: o goldfish tem convenções
   fixas documentadas (ataca com tudo, sem bloqueio real, sem oponente
   real) que são simplificações do MOTOR DE SIMULAÇÃO, não limites da
   carta ou da linha de jogo real.

**Sinal de alerta (parar e reconsiderar antes de concluir que uma carta é
fraca):** se a única razão pra achar "essa carta não faz nada" é uma
convenção conhecida do simulador (ex.: "sem oponente real", "ataca com
tudo sempre", "sem bloqueio modelado") — isso é candidato a virar um
FIX NO SIMULADOR (nova função que modela a linha de jogo real que faltava,
como `try_megatron_alone_with_ironsoul`), não um corte de carta. Corte de
carta só é válido quando o oráculo real + os motores reais do deck (não o
simulador) mostram baixo valor.

## Regra #6 (obrigatória): auditoria carta-a-carta NÃO pega bug de ORQUESTRAÇÃO DE TURNO — timing de fase nomeado exige checar a ORDEM DE CHAMADAS em `play_turn`/`combat_step`/`end_step`, não só a função da carta

Achado real em 2026-09-18 (deck Megatron): o usuário perguntou quanto
mana incolor o 2º flip do Megatron gera de verdade, questionando minha
afirmação de que hardcastar o BlightSteel Colossus era inviável. Ao
instrumentar a resposta, achei que `megatron_postcombat` (o gatilho real
"At the beginning of each of your postcombat main phases, you may
convert Megatron") estava sendo chamado dentro de `end_step`, que roda
DEPOIS da última chamada de `main_phase` daquele turno (`play_turn`:
`main_phase → combat_step → main_phase → end_step`). A mana gerada
nunca era gastável em NENHUM cast daquele turno — só alimentava um
contador. Isso sobreviveu a pelo menos 3 rodadas anteriores de auditoria
deste mesmo arquivo (linha-a-linha das 99 cartas, varredura de
"mecânicas fantasma", + vários fixes pontuais) porque nenhuma delas
pegaria esse bug por construção: **o código da própria carta estava
100% certo** — a função soma a vida perdida, gera `{C}`, incrementa o
contador, tudo conforme o oráculo. O bug nunca esteve DENTRO da função
de nenhuma carta — esteve em ONDE, na ordem de chamadas do turno, essa
função é invocada. Auditoria carta-a-carta pergunta "essa carta tem
código pra essa cláusula?"; isso nunca pergunta "a ORDEM DAS FASES no
`play_turn` bate com a regra real de quando esse timing acontece?".

**A lição é a mesma da Regra #3, um nível mais abstrato**: ali o bug
morava numa função auxiliar COMPARTILHADA por várias cartas
(`bears_in_play`); aqui mora na própria ORQUESTRAÇÃO DE FASES do turno
(`play_turn`), compartilhada por TODAS as cartas com timing nomeado.
Só apareceu porque o usuário fez uma pergunta numérica adversarial
("quanto gera, pra você dizer que é impossível?") que forçou
instrumentar o runtime de verdade — nenhuma leitura de oráculo vs código
por carta chegaria nessa pergunta.

**Daqui pra frente, toda vez que uma carta tiver texto de oráculo com
timing de fase nomeado** ("at the beginning of your upkeep/end step/
precombat ou postcombat main phase/draw step", etc.):
1. Não basta confirmar que existe uma função pra ela — confirmar TAMBÉM
   onde, em `play_turn`/`combat_step`/`end_step`, ela é chamada, e se
   essa posição bate com a ordem real das fases (upkeep vem antes do
   draw step, que vem antes do main phase, etc.) — em particular, se o
   efeito é "you may spend/cast" algo GERADO por esse gatilho, confirmar
   que a chamada acontece ANTES da janela de conjuração daquela mesma
   fase, não depois.
2. Sempre que adicionar ou mover a chamada de uma função de gatilho de
   fase, reler `play_turn` inteiro (a função é curta) pra confirmar a
   sequência resultante ainda bate com as fases reais de um turno de
   Magic — não só que a chamada nova "roda em algum lugar".
3. Um teste unitário isolado da função em si (dar um estado e chamar a
   função direto) NUNCA pega esse tipo de bug — ele só aparece rodando
   `play_turn`/`simulate_one` completo e checando se o recurso gerado
   está disponível pra gastar na mesma fase que o oráculo promete.

**Agravante real descoberto na mesma rodada**: esse bug específico não
dependia só de auditoria de código — o usuário JÁ tinha descrito a
sequência exata num relato de jogo real, dias antes de eu corrigir
("No último round do goldfish, ataqeui com o Titan e o Megatron, assim
pude jogar o Cityscape com o mana incolor do Megatron" — 2026-09-15).
Isso é literalmente "ataca, gera mana no flip, gasta a mana pra conjurar
algo grande no MESMO turno" — a sequência que estava quebrada. Eu usei
esse relato só pra justificar UMA correção (a remoção real do Cityscape
Leveler + Unearth, que realmente faltavam) e nunca testei se a OUTRA
metade da mesma frase (a mana do Megatron sendo gastável no mesmo turno)
de fato funcionava no simulador — só vim descobrir isso 3 dias depois,
por uma pergunta numérica adversarial não relacionada. **Relato de jogo
real do usuário não é só contexto/flavor pra justificar a correção óbvia
que ele está pedindo — cada cláusula operacional dentro do relato
("consegui fazer X usando Y") é uma afirmação testável sobre o
simulador, e tem que ser instrumentada e confirmada como qualquer outra,
mesmo que o pedido explícito do usuário aponte pra uma cláusula
diferente da mesma frase.**

## Regra #7 (obrigatória): nunca declarar uma auditoria "completa" — declarar o ESCOPO que foi de fato verificado

Cobrança real do usuário em 2026-09-25, depois da avaliação da Draconic
Visitor: *"Acho incrível como vc ainda acha muitos erros após me garantir
que já revisou tudo!"* Nessa rodada apareceram 5 bugs reais em 2 arquivos
(Ur-Dragon e Vihaan). Os dois já tinham "auditoria oráculo-por-oráculo
completa" documentada. **Os 5 caem em classes que JÁ estavam na
taxonomia desta CLAUDE.md:**

- **Fichas de Dragão do Ur-Dragon eram só um contador.** Nunca atacavam
  nem disparavam gatilho de entrada. É a Regra #3: conceito compartilhado
  "Dragão que você controla".
- **Roaming Throne não dobrava Terror of the Peaks nem Dragon
  Broodmother.** É "efeito estático lido em UMA função mas não propagado
  pra todas".
- **Kambal: "This ability triggers only once each turn" estava aplicado à
  cláusula errada.** Falha de leitura cláusula-a-cláusula, justamente o
  método que dizia ter sido seguido.
- **The Reaver Cleaver: "that many" estava achatado pra 1 fixo, com a
  justificativa "o arquivo não rastreia P/T".** Isso era julgamento, não
  impossibilidade: o poder impresso sempre esteve no cache do Scryfall.
  É "fórmula dinâmica achatada".
- **Smothering Tithe: o proxy estava posicionado no MEU turno, mas o
  gatilho real acontece no turno do oponente.** É a Regra #6: posição de
  chamada, não código da carta.

**A falha não foi falta de regra. Foi declarar "completo" depois de uma
passada ancorada em "essa carta tem código?", sem varrer cada classe da
taxonomia, deck a deck, com evidência.**

**Daqui pra frente:**
1. **Palavras proibidas.** Nunca escrever "completo", "tudo revisado",
   "garantido" ou "100%" sobre auditoria de simulador. O relatório lista:
   - quais classes da taxonomia (Regra #1) foram varridas;
   - com que método: grep, instrumentação em runtime ou teste dirigido;
   - quais classes NÃO foram varridas naquele arquivo.
2. **Toda justificativa 📊 do tipo "o arquivo não rastreia X" é suspeita
   até prova em contrário.** Se o dado existe no cache do Scryfall (poder,
   custo, tipo, cor), não é estrutural: é trabalho a fazer. Estrutural é
   só estado real de OPONENTE (Regra #1).
3. **Todo conceito de ficha/token precisa passar em 4 checagens**, não só
   em "é criado":
   - ataca (e com que doença de invocação);
   - dispara os gatilhos de "enters" e "dies/leaves";
   - morre no wipe;
   - conta em todo "you control X".
4. **Todo proxy de gatilho que acontece fora do meu turno precisa de
   checagem explícita.** Upkeep ou draw de oponente, "whenever an opponent
   ...": confirmar se a posição do proxy muda o resultado quando o
   produto é criatura, ou quando uma substituição transforma o produto em
   criatura.

## Regra #8 (obrigatória): todo resultado que sustenta uma conclusão é ARQUIVADO no repositório — resumido, acessível e auditável

Pedido explícito do usuário em 2026-09-30, depois de descobrir que os dados
brutos de 3 dias de A/B estavam só na pasta temporária da sessão (perdida ao
fim dela; só as tabelas resumidas estavam no GitHub): **"Guarde tudo para
referência futura, hoje e sempre, de forma resumida mas acessível e
auditável."**

**Toda vez que uma conclusão entregue ao usuário depender de simulação, A/B,
regressão, instrumentação ou consulta a API (Spellbook, Scryfall), no MESMO
commit da conclusão, arquivar em `<deck>/resultados-ab/<AAAA-MM-DD>-<tema>/`:**
1. **Dados brutos comprimidos** (`dados/*.json.xz`, `xz -9`): nunca só as
   tabelas. Custo medido: ~12 MB para 128 arquivos (268 MB crus).
2. **`LEIAME.md`** com: como foram gerados (simulador, sementes, N, pareamento,
   sintaxe das variantes), **mapa arquivo → o que é → commit do código → status
   (usado / superado / INVÁLIDO) → tabela do log que o usa**, e o **comando que
   reproduz cada tabela**. Lote superado ou inválido se guarda e se MARCA, não
   se apaga.
3. **`resumos/`**: a saída de cada script de resumo, o índice de dados
   (`indice_dados.py`), regressões, bit-identidade e respostas de API.
4. **`orquestracao/`**: os scripts que só existiam na pasta temporária
   (lançadores, `bitident.py`, etc.).
5. **`SHA256SUMS`** (e `sha256sum -c` passando) e `descomprimir.sh`.
6. **Verificação de reprodutibilidade feita ANTES de declarar arquivado:**
   refazer pelo menos as tabelas publicadas a partir dos `.json.xz` e comparar
   com `cmp`. Registrar no `LEIAME.md` quais bateram byte a byte e quais não
   foram conferidas.
7. Linkar a pasta no topo do `goldfish-log.md` do deck.

Modelo a copiar: `prismatic-bridge-wurbg/resultados-ab/2026-09-29-candidatas-e-sisay/`.
Isso vale pra QUALQUER deck deste repositório, não só o Prismatic Bridge, e
**nunca substitui** documentar a rodada em `checklist-oraculo.md` e
`goldfish-log.md` (Regra #1). Ao começar uma rodada nova, criar a pasta de
resultados logo no início e ir guardando os lotes nela, em vez de deixar tudo
pro fim: a pasta temporária da sessão some.

## Regra #9 (obrigatória): a skill `mtg-commander` tem backup em `skills-backup/`; alterou a skill, atualize o backup no mesmo commit

Pedido do usuário em 2026-09-30: *"Atualize a skill e faça uma cópia dela no
GitHub para backup."* A skill é a cópia que eu consulto (regras permanentes,
protocolo de avaliação, referências); a pasta sincronizada dela fica fora do
git; **alterações feitas nela não são gravadas na conta do usuário e o próximo
sync pode sobrescrevê-las** (avisar o usuário toda vez). **Depois de qualquer alteração na skill, ou nos
arquivos espelhados (`CLAUDE.md`, `references/user-standing-rules.md`,
`references/goldfish-sim-card-rules.md`, `references/pod-simulator-design.md`),
rodar `bash skills-backup/sincronizar-skill.sh` (modos e restauração em
`skills-backup/README.md`) e commitar o resultado junto.** As cópias não podem
divergir.

## Regra #10 (obrigatória): classes de erro SISTÊMICAS são varridas por script em TODO simulador (novo ou alterado), e o determinismo é checado com `PYTHONHASHSEED` variável

Pedido do usuário em 2026-10-05: *"Com base nos erros encontrados nas ultimas
revisões, reanálise todos os outros decks em busca de erros semelhantes, e os
corrija"*; depois de eu propor esta regra no relatório final: *"Sim, adicione a
Regra #10 e sincronize a skill"*. **Achado real:** a varredura achou erro de
simulador em 14 dos 18 decks, e **nenhum** teria sido pego por auditoria
carta-a-carta (Regra #1), porque o erro não mora na carta: mora no motor
(mulligan que devolvia o fundo por sorteio, terreno que entra virado nunca
jogado primeiro, terreno que entra desvirado contra o oráculo, fetchland que
ficava em campo como dual, gatilho de "a land enters" ligado só em parte dos
pontos de entrada, resultado que mudava com `PYTHONHASHSEED`). Mesma lição das
Regras #3 e #6, um nível acima: o conceito compartilhado é a **mecânica do
motor**, não a função de uma carta.

**Daqui pra frente, antes de declarar pronto qualquer simulador novo ou
alterado (deck novo, carta nova com efeito de terreno/mulligan/fase, mudança
no `play_land`/`play_turn`/mulligan):**
1. **Rodar as varreduras mecânicas** de `varredura-2026-10-05/scripts/`
   (`LEIAME.md` da pasta explica cada uma e lista os falsos positivos já
   verificados): `audit_entrada.py` e `audit_entrada2.py` (terreno entra virado
   quando o oráculo manda; condições "unless you control…" por SUBTIPO),
   `audit_fetch.py` (sacrifício, 1 de vida, busca por subtipo, thinning),
   `audit_terreno_nao_e_magia.py` (jogar terreno não conta como magia/storm),
   `audit_landfall.py` (todo terreno que entra dispara o landfall do deck),
   `audit_landfall_ordem.py` (o terreno do turno é jogado ANTES do payoff de
   landfall, como o Ruin Crab/Icetill do Mothman, achado em 2026-10-06; lê o
   oráculo do cache, o arquivo do simulador e a `lista.md` do deck; só lista
   candidatos, e a ordem do turno de cada simulador é lida à mão; **hoje 0
   candidatos: os 6 simuladores com payoff de landfall têm a política**),
   `colisao_nome.py` (estado por NOME em vez de por instância),
   `audit_compra_t1.py` (a compra do 1º turno, **por execução**: a queda da
   biblioteca entre `turns=0` e `turns=1` tem de ser ≥ 1 em toda partida; veredito
   COMPRA, PULA ou VÁCUO; **hoje 20 de 20 COMPRA**, reexecutado em 2026-10-22
   com o Tam alterado), `audit_tam_terrenos.py` (as varreduras de terreno
   acima para o simulador do Tam, que não tem `play_land`: entrada contra o
   oráculo, fetch, terreno ≠ magia e landfall; **0 falhas**),
   `audit_inicio_de_combate.py` (gatilho "at the beginning of combat" preso a
   `can_attack`/doença de invocação; só triagem: 21 cartas em 10 decks, a leitura
   é à mão), `audit_etb_sem_efeito.py` (**ETB/feitiço sem efeito e gatilho sem
   reação**: conjura cada carta num estado neutro e lista as que o oráculo diz ter
   efeito de entrada mas não mudam nada no simulador, mais as permanentes que não
   reagem a 6 eventos-padrão; controle positivo no Rat King: Gray Merchant,
   Emeritus, Crypt Ghast e Ninja Teen aparecem no snapshot ANTES; só roda em
   simuladores com `GameState{battlefield,hand,library,graveyard}` +
   `resolve_cast`, hoje só o Rat King). Ler à mão cada
   divergência antes de corrigir ou de classificar como falso positivo.
2. **Conferir a lista de classes do motor** (todas já tiveram erro real): o
   mulligan ESCOLHE o fundo (CR 103.5); o imposto do comandante conta no cast,
   inclusive contra-atacado (CR 903.8); upkeep antes do draw; em T1/T2 o terreno
   que entra virado é jogado primeiro quando não custa desenvolvimento (ensaio a
   seco com cópia profunda, modo GHOST provando que o ensaio não tem efeito
   colateral); fetch real, **inclusive a fetch devolvida do cemitério**; todo
   gatilho de "whenever a land enters" (Field of the Dead, landfall) em TODO
   ponto de entrada (`play_land`, fetch, ramp, blink, saga), não só no
   `play_land`; **a ORDEM terreno × payoff de landfall**: com um terreno por
   jogar, conjurar antes o payoff que o mana de agora já paga, **só se um ensaio a seco do resto
   da fase pré-combate mostrar que o turno não perde nenhuma jogada** (comandante, rocha de
   mana, qualquer jogada de prioridade maior; a fórmula "mana de agora + 1" falhou: não conta
   o mana de landfall já em campo nem o 2º land drop, e atrasou o comandante em 38 de 2.000
   partidas do Beorn e, no Mothman, gastava o único Island do comandante), senão o terreno do turno nunca dispara o landfall, e a Company
   do Thranduil/Maralen nunca libera o 2º land drop no turno em que entra;
   **a compra do 1º turno**: Commander com 3+ jogadores NÃO pula a compra (a regra de
   pular é do 1x1, CR 103.8a; pedido do usuário em 2026-10-20: *"Corrija todos os
   simuladores por conta da compra no turno 1"*). O Mothman era o único dos 20
   simuladores que pulava (queda da biblioteca 0 em 71 de 80 partidas), e o do Tam
   tinha herdado a convenção; chave `FIRST_TURN_SKIPS_DRAW` (padrão `False`;
   `True` = comportamento antigo, bit a bit); efeito no Mothman: comandante até T4
   +9,1 pontos e mesa limpa até T8 +9,6 pontos. A varredura por grep de `on_play` NÃO
   serve (Hei Bai passa `on_play=True` e compra); só a execução decide.
   Chave `LANDFALL_PAYOFF_FIRST` (padrão ligada; desligada = ordem antiga, bit
   a bit) em **Mothman, Toph, Beorn, Thranduil, Maralen e Prismatic Bridge**
   (Mothman: +13% de gatilhos do Ruin Crab com o ensaio a seco, +21% com a guarda aritmética, que
   era cega a cor e superestimou o efeito; pedido do usuário em 2026-10-07:
   *"Corrige os simuladores com erro no script para automatizar a ordem de
   jogadas para o landfall"*). **Todo simulador novo, ou carta nova com landfall
   num simulador existente, precisa da política** e o `audit_landfall_ordem.py`
   tem de continuar dando 0 candidatos. **Não coberto (declarar na Regra #7):**
   magia que põe terreno em campo (Cultivate, Farseek, Three Visits...) conjurada
   antes de um payoff que o mana também pagaria depois do terreno; terreno que
   volta ao campo (blink, Lander); ordem de várias fases principais.
   Duas classes novas, achadas no goldfish #5 do Tam (2026-10-22), nenhuma
   delas mora na carta: (a) **contador acumulado lido como flag**: os turnos
   extras da Ichormoon Gauntlet eram um booleano, e dois `−12` no mesmo turno
   rendiam um só turno extra (agora `EXTRA_TURNS_STACK`, um contador); (b)
   **ordem de pagamento do mana**: fonte cujo valor depende do tabuleiro
   DEPOIS da magia (Bloom Tender / Faeburrow Elder: 1 mana por cor entre os
   meus permanentes) era tocada antes de a magia trazer a cor nova, e o
   genérico tocava outra fonte em vez da 2ª unidade de uma fonte já tocada
   (filtro, Sol Ring) (agora `VIVID_LAST` e `SIBLING_FIRST`). **Não coberto
   (declarar na Regra #7):** a ordem de pagamento nos outros simuladores com
   Bloom Tender (`grep` de 2026-10-22: Hei Bai, Maralen, Prismatic Bridge,
   Thranduil, Tom Bombadil); só o Tam foi tratado. Terceira classe, achada no
   Beorn (2026-10-23, ao implementar o Herd Heirloom): (c) **gatilho de fase
   nomeada preso a `can_attack`**: o gatilho da Beorn é "At the beginning of
   combat on your turn" e o código exigia que ela pudesse atacar, com um
   comentário citando "whenever Beorn attacks" e a doença de invocação (CR
   302.6); a doença só impede atacar e usar `{T}`, não um gatilho de fase. Custava
   o 1º gatilho de toda partida (+1,64 carta extra por partida depois da
   correção). O Toph tivera a mesma classe (Avatar Kyoshi). **Não coberto:** o mesmo
   gate em gatilhos de upkeep/end step; The Ozolith em Captain Storm, Bumbleflower
   e Toph não foi lido à mão.
   **Classes novas, achadas no Rat King (2026-10-25, 21 correções; as auditorias
   carta-a-carta de 2026-08-31 e 09-14 do mesmo deck não as acharam e marcavam
   várias dessas cartas como ✅ ou 📊):**
   (d) **tipo/cor conferido só nas CARTAS, esquecendo as FICHAS**: o Thornbite
   Staff foi dado como "N/A: nenhuma criatura Shaman na lista (type_line das 53
   cartas)", mas o Mercenary de Black Market Connections tem changeling e é Shaman;
   a ficha de Rat é preta e não disparava a Ayara (código morto `if False else
   None`); a Treasure nunca era mana. Antes de declarar um conceito "N/A",
   enumerar por script os satisfazedores **incluindo toda ficha que a lista cria**
   (`enumera_condicoes.py`, lendo o oráculo ao vivo); (e) **ETB/gatilho fantasma
   com comentário dizendo "real e rastreado"** (Gray Merchant, Emeritus "enters
   prepared", extort, dreno do Ninja Teen): só um teste que EXECUTA a carta e mede
   a mudança de estado pega (`audit_etb_sem_efeito.py`); (f) **redução de custo
   abaixo da mana colorida** (Jet Medallion/Bontu's só tiram genérico; Rat Colony
   custava 0) e **cost-reducer que nunca vê as magias** (`pips_b=0` em instant/
   sorcery); (g) **gatilho de conjuração disparado 2×** por dois helpers que
   ambos o chamavam (`cast_card` e `resolve_cast`: Bontu's); (h) **fórmula "X"
   que o ruling define com precisão** (Marrow-Gnawer conta sem o sacrificado;
   Rotcaller conta todos os Rats e os Esquilos, não só os prontos e sem o "−1");
   (i) **custo adicional "sacrifice" ignorado** (Deadly Dispute/Culling) e **`{T}`
   da própria fonte também contado como mana** (Soul Stone); (j) **sneak (CR
   702.190)**: só no declare blockers, devolve um atacante, entra virada e
   atacando; o simulador fazia na main phase de graça. **Combos do Commander
   Spellbook que o simulador não executava (Marrow + Staff; Ayara + Plague) são
   erro do simulador, não curiosidade (Regra #4, adendo, item 3).**
   **Classe nova, achada no Rat King (2026-10-28), ao pôr o ensaio a seco do
   Fell Mire:** (k) **ensaio a seco que mede só o que sai da MÃO** (o
   `_tl_dry_run_mv` do "terreno virado primeiro", rodada de 2026-10-05) ignora o
   **comandante, que sai da zona de comando**: com virado e desvirado empatados em
   0 jogava o virado e o Rat King perdia o T2. Comandante em campo até T2 no Rat
   King: **87,2% → 97,9%** (+10,66 ±0,61 pontos, N=10.000; sem a política nenhuma:
   93,9%). Escapou porque o A/B de 2026-10-05 só tinha indicadores de T3 em diante
   (o `abgen` agora gera T2). Chave `TAPPED_FIRST_COUNTS_MANA` (mede
   `mana_spent_this_turn`). **13 simuladores têm a mesma função (mesmo corpo, por
   `grep`) e NÃO foram medidos:** Azula, Bumbleflower, Captain Storm, Edgar, Hei Bai,
   Kutzil, Maralen, Nekusar, Prismatic Bridge, Thranduil, Toph, Ulalek, Ur-Dragon;
   Megatron, Mothman, Tam e Vihaan têm a chave com outra função (não li); Beorn e Tom
   não têm a chave. Antes de declarar "terreno virado primeiro" certo num simulador,
   medir o comandante até T2 (`commander_cast_turn__ate_T2`) com e sem a política.
   **Classes novas, achadas na revisão de código do PR #1 (2026-10-29), todas no Rat King;
   a revisão automática (`code-review`, nível *high*) deu 10 apontamentos, 2 eram defeito:**
   (l) **métrica LÍQUIDA no ensaio a seco**: `mana_spent_this_turn` é líquido do Dark Ritual
   (−3) e do Culling the Weak (−4), então Ritual + magia no T1 mede 0, igual a só jogar o
   terreno virado, e o empate vai para o virado (52 de 3.000 partidas, 1,7%); o revisor
   suspeitou de "sorvedouro de mana" e a hipótese NÃO apareceu na medição; a correção
   óbvia (desempatar por MV da mão + comandante) **piora o comandante no T2 (−0,32 ± 0,11
   pontos, N=10.000)**, então ficou desligada (`TAPPED_FIRST_TIEBREAK_DEV`) e o defeito
   fica registrado **sem correção**; (m) **duas funções da mesma política com definições
   diferentes de "terreno"**: `should_keep` contava a MDFC Fell Mire e `choose_bottom` a
   devolvia como magia (corrigido, `FELL_MIRE_PROTECTED_IN_BOTTOM`); (n) **gatilho
   compartilhado fora de um dos pontos de morte**: o wipe que eu conjuro não desvirava o
   Thornbite Staff (corrigido, `WIPE_UNTAPS_STAFF`; **latente**: o holder nunca está virado
   quando o wipe resolve, 0 em 20.000 partidas, então só o teste dirigido prova). **Lição
   de método:** apontamento de revisor é hipótese; ler o código, medir o defeito e medir a
   correção antes de comitar. **Não coberto:** a revisão olhou só `ratking_goldfish_v1.py`
   (rodadas 4 e 5); os outros 18 simuladores, a rodada 3 e anteriores e os ~1.060 `.py` de
   resultados não foram revistos; a classe (l) só vale onde o ensaio usa o mana líquido
   (hoje só o Rat King).
   **Classes novas, achadas na partida manual #3 do Mothman (2026-11-11), pedido do usuário
   *"Vc vai precisar revisar e corrigir o Plaza e demais terrenos em todos os simuladores"*;
   nenhuma morava na carta, e a revisão carta-a-carta de terrenos de rodadas anteriores não as
   achou:**
   (o) **a ESCOLHA do terreno ignora que outro terreno da mão deixa o COMANDANTE conjurável
   NESTE turno**: a Plaza of Heroes (`{T}: Add one mana of any color. Spend this mana only to cast
   a legendary spell`) era pontuada como terreno incolor (−4) e a escolha do Prismatic Bridge só
   olhava "terreno que cobre cor que falta" pela lista `produces` (a Plaza tem `{C}`); o usuário
   cometeu o mesmo erro no T4 (Mothman `{1}{B}{G}{U}` sem `{B}`) e o simulador jogava a mesma
   linha errada. Mede-se por ensaio a seco (o terreno entra em campo só para a checagem do
   comandante e sai em seguida, `next_uid` restaurado; **só lê**). Medido SEM a correção, partidas
   com ao menos 1 ocasião perdida: **Mothman 6,69% (padrão) / 7,01% (resiliência), N=10.000; Tam
   32,15% / 34,15% e Prismatic Bridge 4,15% / 4,10% (N=2.000)**. Chaves
   `PLAZA_ENABLES_COMMANDER` (Mothman), `COMMANDER_ENABLING_LAND` (Tam, Prismatic Bridge); contador
   global `COMMANDER_LAND_OVERRIDES_ANYWHERE` para a bit-identidade (o ensaio a seco da guarda do
   landfall roda `play_land_phase` em cópias profundas, então o contador do estado real não vê
   todas as trocas). Efeito no Mothman (N=10.000, pareado): comandante até o T4 **+1,01 ±0,20
   pontos** (padrão) / +1,08 ±0,21 (resiliência); a mesa limpa no T8 fica no limite do ruído
   (+0,28 ±0,24 / +0,58 ±0,29). **Tam (validado em 2026-11-11):** comandante até o T3 **81,0% →
   90,2% (+9,16 ±0,57 pontos)**, mesa limpa só no modo padrão (T8 +0,84 ±0,29, T10 +1,09 ±0,37);
   **Prismatic Bridge (validado):** Bridge até o T3 +0,56 ±0,15 pontos (efeito pequeno: ~4% das
   partidas). Cada um: regressão 20.000 × 2 modos × 2 configurações com 0 exceções,
   bit-identidade 20.000 × 2 modos (chave desligada idêntica ao snapshot em 40.000 de 40.000;
   ligada, as partidas sem troca idênticas e 0 divergências), determinismo com 3
   `PYTHONHASHSEED` com 0 sementes divergentes. **A política só olha o COMANDANTE**: terreno que
   libera outra magia (a Plaza para uma lendária que não é o comandante) segue sem política.
   **NÃO medido:** os outros 17 simuladores (API de estado diferente em cada um;
   `varredura-2026-10-05/scripts/audit_terreno_comandante.py` e `..._pb.py` servem a
   Mothman/Tam e Prismatic Bridge). **O Tam tem 2.285 ocasiões perdidas em T2/T3 (1.569 e 624):
   hipótese NÃO medida de que o ensaio do "terreno virado primeiro" (classe (k)) contribui.**
   (p) **mana contada em dobro e `{T}` fora da regra do terreno**: Oakhollow Village no
   Bumbleflower (`{T}: Add {C}` / `{T}: Add {G}. Spend this mana only to cast a creature spell`)
   estava em `LAND_NAMES` (contado em `lands_available`) E somado de novo em `rocks_mana`
   ("aproximado como mana geral disponível"): **2 Forest + Oakhollow = 4 de mana, 3 Forest = 3**
   (teste dirigido, estado mínimo). Além disso `color_sources` tratava o terreno como criatura
   (`entered_turn < turn`: terreno não tem enjoo de invocação, CR 302.6) e como fonte de `{G}`
   para qualquer magia. Chaves `OAKHOLLOW_COUNTS_ONCE`, `OAKHOLLOW_MANA_RULES`. **Como achar:**
   grep dos nomes de terreno restrito em linhas de acúmulo de mana (`total +=`) e teste dirigido
   com estado mínimo (N Forest vs N−1 Forest + o terreno suspeito); só o Bumbleflower deu positivo
   nos 31 nomes varridos, mas **a varredura é por grep, não por execução, e só nos nomes da
   lista**. **Validado em 2026-11-11:** comandante até o T3 **−2,50 ±0,32 pontos** (a mana
   fantasma saiu: só `OAKHOLLOW_COUNTS_ONCE` −2,79 ±0,33; só `OAKHOLLOW_MANA_RULES` +0,46 ±0,14;
   as 3 variantes diferem entre si), bit-identidade 40.000/40.000 e 0 divergências, determinismo
   0, regressão 0 exceções. **Os números anteriores do Bumbleflower foram medidos com a mana em
   dobro (o Oakhollow estava em campo em ~24% das partidas); a linha de base não foi refeita.**
   (q) **mana restrita achatada para 1 genérica "por convenção"**: Ulalek tratava Eldrazi Temple
   (`{T}: Add {C}{C}. Spend this mana only to cast colorless Eldrazi spells or activate abilities
   of colorless Eldrazi`) e Shrine of the Forsaken Gods (`{T}: Add {C}{C}. Spend this mana only to
   cast colorless spells. Activate only if you control seven or more lands`) como 1 mana: o
   modelo é agregado, mas a magia conjurada, o tipo e a cor estão no cache, então não é
   impossibilidade estrutural (Regra #7, item 2). Corrigido como desconto por magia no
   `effective_cost` (chave `RESTRICTED_LAND_BONUS`). **Validado em 2026-11-11:** comandante até o
   T4 **+3,31 ±0,35 pontos**, finisher nunca resolvido −2,20 ±0,30, bit-identidade 40.000/40.000 e
   0 divergências, determinismo 0, regressão 0 exceções. **Fica FORA:** as habilidades ativadas
   de Eldrazi incolor pagas com o `{C}{C}` do Temple; Cascading Cataracts e Corrupted Crossroads
   não foram alterados; a linha de base do Ulalek (medida com 1 mana por Temple/Shrine) não foi
   refeita. **Lição de método (harness):** o invariante genérico "carta acima do baralho" do
   `abgen.regressao` dispara em ~70% (padrão) / ~55% (resiliência) das partidas do Ulalek com a
   chave ligada E desligada (e já disparava assim em 2026-10-05): é falso positivo das cópias de
   feitiço do deck (amostra de 300 partidas: Writhing Chrysalis, Roaming Throne, Sowing
   Mycospawn acima da contagem 1; **causa não confirmada**), então **nesse simulador a regressão
   prova só 0 exceções**.
   **Revisão dos terrenos em todos os simuladores (2026-11-11), escopo declarado
   (`varredura-2026-10-05/resumos/revisao_terrenos_2026-11-11.md`):** inventário estático (189
   terrenos de mana restrita/condicional em 46 decks, 20 com simulador); leitura à mão só dos
   casos citados. **Exotic Orchard (convenção inconsistente entre simuladores): DECIDIDA e CORRIGIDA
   em 2026-11-11.** Pedido do usuário: *"Kutzil, Megatron, Prismatic Bridge e Edgar como proxy, ou
   seja, gera um terreno no minimo não da cor do comandante, idealmente sim, já que ele sempre gera
   mana de alguma cor que meus adversários produzam"* (proxy = qualquer cor da IDENTIDADE do
   comandante; o Edgar não tem a Exotic Orchard, então a lista anterior estava errada). Chave
   `EXOTIC_ORCHARD_PROXY` (`land_prod(name, default)` em todo ponto que lê o que um terreno produz)
   em Azula, Bumbleflower, Tom e Ur-Dragon, validada em cada um (N=10.000, modo padrão, pareado):
   comandante até T4 Azula +2,46 ±0,32 e Bumbleflower +1,77 ±0,26 pontos, até T5 Tom +3,31 ±0,38;
   **Ur-Dragon: o efeito é na COR, não no comandante** (`color_screw_turns` 0,9342 → 0,7857,
   −0,1485 ±0,0179 por partida; partidas sem falta de cor +3,28 ±0,35 pontos; comandante MV 9 até T6
   +0,37 ±0,19). Bit-identidade 40.000/40.000 e 0 divergências nos 4; regressão 0 exceções;
   determinismo 0 sementes divergentes (no Tom só em `_mana_cache`, igual com a chave desligada).
   **Estado final dos 12 simuladores que têm a carta:** proxy = identidade em Kutzil, Megatron,
   Prismatic Bridge, Vihaan (só a Mythos lê o mapa), Azula, Bumbleflower, Tom e Ur-Dragon; **Tam**
   usa as cores dos terrenos dos oponentes simulados (mantido; o usuário pode pedir para unificar);
   Maralen, Nekusar e Ulalek contam 1 mana sem cor (modelo agregado). **Lição de método:** o grupo
   "partidas sem a mudança" da bit-identidade tem de cobrir TODO ponto de leitura dela (a Orchard na
   MÃO entra na pontuação de qual terreno jogar; com o critério só de `color_sources` o Tom deu 331
   divergências falsas), e o texto gerado por script também se confere antes de commitar (o gerador
   escreveu o deck como "Ur" e uma célula `n/d` onde `tabela_pareada` omite campo de diferença
   exatamente 0). **Os números anteriores desses 4 decks foram medidos com a Orchard sem cor; as
   linhas de base não foram refeitas.** **Achados NÃO corrigidos e pendentes de decisão**: Gemstone
   Caverns do Nekusar sem a cláusula da mão inicial, Command Tower do Edgar com 5 cores (identidade
   W/B/R; inofensivo), Maralen/Nekusar/Ulalek com modelo de mana agregado (sem pips: restrição de
   cor de terreno não rastreada por construção).
   **Não lidos:** as habilidades ativadas dos terrenos (Boseiju, Takenuma, Eiganjo, Spawning Bed,
   Urza's Cave, Cabal Coffers, Crypt of Agadeem, Big Apple etc.) além das linhas de acúmulo de
   mana, e a classe (o) nos 17 simuladores acima.
   **Classe nova, achada no Tam (2026-12-11), ao implementar a Regra 23 (pedido do usuário depois do goldfish
   manual #7: *"Quero que o terreno no T1 seja sempre tapped a não ser que não haja deste tipo [...]"*):**
   (r) **política de escolha de terreno que só olha o terreno JOGADO e ignora o que o outro terreno da mão
   ou o terreno BUSCADO faz com o resto da mão**: o fallback `max(land_play_score)` do T1–T2 podia jogar o
   virado (Spara's) com um desvirado na mão que liberava o Bloom Tender, e a 1ª versão da política nova (lote 1)
   tratava a **fetch** como "desvirada, sem mana": **108 das 138 ocasiões perdidas em 2.000 partidas eram uma
   fetch buscando um triome enquanto um terreno desvirado da mão liberava uma magia** (T1 importante 38, T1 não
   importante 5, T2 65). **Escapou dos 18 testes dirigidos, da bit-identidade, da regressão e do A/B pareado do
   lote 1; só a medição DESCRITIVA do replay do manual #7 (contar as ocasiões em que um desvirado liberava
   magia e o simulador jogou um virado) a mostrou**, e a previsão da política passou a ser testada contra o
   terreno que o `crack_fetch` de fato busca (915 de 915 quebras em 3.000 sementes). Chave `FETCH_TARGET_AS_LAND`;
   o lote 1 ficou arquivado e MARCADO como superado (comandante até o T2 +3,82 → **+5,09 ±0,43 pontos**; até o T3
   −0,37 → −0,15 ±0,28, n.s.; ocasiões 309 → 138 → 48). **Lição de método:** teste dirigido e A/B pareado provam
   que a política faz o que EU previ; só uma medição de "quantas vezes o simulador viola a regra do usuário" prova
   que ela cobre os casos que EU não previ. Outra lição, do mesmo A/B: a linha "partidas com resultado idêntico"
   (63,5%) **superestima** a diferença porque `len(m)` e contadores de política mudam sem a jogada mudar; o
   número útil é o de partidas que diferem em campo de JOGO (21,7%, `jogo_difere.py`). Nem toda decisão da
   regra é do usuário: **contar os geradores de mana MV ≤ 1 como "magia importante do T1" foi decisão MINHA**,
   declarada, com variante de sensibilidade (`T1_sem_geradores`: −4,41 ±0,40 pontos de comandante até o T2 contra
   o `antes`, ou seja, a decisão vale +9,50 ±0,57), e o `UNTAPPED_ENABLING_PICK` (conserto associado, não pedido
   literalmente) **custa −0,68 ±0,19 pontos de comandante até o T3** sobre a regra do T1 sozinha, medido à parte.
   **Escopo declarado (Regra #7): só o Tam.** **NÃO medido:** os outros 19 simuladores (a mesma classe de política
   pode estar em todos; o `audit_terreno_comandante*.py` só cobre o comandante); a escolha do ALVO da fetch não
   considera castabilidade; T3 em diante. **Achado fora do escopo, NÃO corrigido:** o conversor guloso do solver de
   mana (`_plan`) alimenta filtros (`pay1`, Mossfire Valley) com a unidade menos flexível e julga o Tam `{1}{G}{U}`
   não conjurável com Breeding Pool + Mossfire Valley + Ignoble Hierarch embora o pagamento seja legal; **frequência
   não medida** (`tam-the-possibility-wubrg/resultados-ab/2026-12-11-politica-terreno-t1/resumos/achado_conversor_guloso.txt`).
   Números, validação (bit-identidade 40.000/40.000, regressão 20.000 × 2 × 2, determinismo 0, 285 testes,
   reprodução 33 conferências ok) e arquivo: `tam-the-possibility-wubrg/resultados-ab/2026-12-11-politica-terreno-t1/LEIAME.md`.
   **Classe nova, achada no Toph (2026-12-16), ao medir o substituto do Mox Opal (pedido do usuário: *"Me ajude a achar um
   substituto pra Mana Drain na Prismatic Bridge, e pra Mox opal no Toph"*; nenhuma carta foi trocada):**
   (s) **a carta que está sendo conjurada sai da mão DEPOIS do pagamento, não antes.** CR 601.2a: *"a player first moves that
   card ... from where it is to the stack"*; CR 601.2h: *"The player pays the total cost"* (as duas lidas em
   `rules-cache/comprehensive-rules.txt`). Logo o gatilho de uma habilidade de mana usada no pagamento (sacrificar um artefato,
   earthbend, landfall) pode alcançar a PRÓPRIA carta que está sendo conjurada: com o Lotus Petal (sacrificado no pagamento, volta
   por earthbend e dispara o landfall do Kodama of the East Tree, que põe da mão em campo a carta que estava sendo conjurada) o
   `state.hand.remove(name)` seguinte quebrava com `ValueError` (semente 3.007.522, padrão). Não mora na carta: escapou das
   auditorias carta-a-carta, da regressão e da bit-identidade da lista atual (onde é **latente**) e só apareceu num lote de
   N=10.000 de uma variante com o Lotus Petal (o harness do A/B não tem `try/except`). Chave `CAST_LEAVES_ZONE_BEFORE_PAY` (padrão
   ligada; contador só de leitura `cast_pay_hand_mutations`): > 0 em 17 de 10.000 partidas (padrão) e 11 de 10.000 (resiliência)
   **só com o Lotus Petal**, 0 na lista atual e nas outras 9 variantes; bit-identidade 0 divergências em 40.000 e 0 de 60.000
   partidas (6 variantes) diferem entre o lote anterior e o posterior à correção. Script
   `varredura-2026-10-05/scripts/audit_cast_remove_depois_do_pay.py` (**triagem estática por regex**; controle positivo: o Toph antes
   da correção é marcado e o corrigido não; saída em `varredura-2026-10-05/resumos/audit_cast_remove_depois_do_pay_2026-12-16.txt`).
   **Escopo declarado (Regra #7): só o Toph foi corrigido.** A triagem marca `REMOVE DEPOIS DO PAY` em **23 funções de 15 arquivos**
   (Azula, Captain Storm, Hei Bai, Kutzil, Maralen, Megatron, Mothman, Nekusar, Ms. Bumbleflower, Tam, Tom Bombadil, Ulalek,
   Ur-Dragon em 2 arquivos, Vihaan) e **não varre 4** (Edgar, Prismatic Bridge, Rat King, Thranduil: o regex não achou a função);
   **nenhum desses foi executado nem corrigido**, e a marca é estrutura, não prova que o defeito dispara (só dispara onde um
   pagamento pode mexer na mão ou pôr a carta em campo). Números e arquivo:
   `toph-naya/resultados-ab/2026-12-16-substitutos-gc/LEIAME.md`.
   **Classe nova, achada no Hei Bai (2026-12-17; rodada de 2026-12-16), ao medir o corte de um Game Changer (pedido do usuário: *"Qual GC eu tiro do Hei Bai e pelo que eu troco?"*; nenhuma carta foi trocada):**
   (t) **ficha tratada como carta numa zona que não é o campo.** `put_into_graveyard` empilhava "Shrine Token"/"Spirit Token"/"Monk Token" no
   cemitério, e quem consulta "encantamento no cemitério" (reanimação, Replenish) as tratava como carta e dava `KeyError: 'Shrine Token'` (semente
   7.004.573, resiliência, variante Teferi's Protection → Jukai Naturalist). Uma ficha que sai do campo deixa de existir (CR 111.7, lida no
   `rules-cache`; a CR 111.8 diz que a ficha que saiu do campo não pode voltar a ele). Chave `TOKEN_CEASES_TO_EXIST`; **efeito na lista atual nulo** (padrão: 0
   fichas ao cemitério; resiliência: em 604 de 2.000 partidas alguma ficha iria ao cemitério e todos os indicadores ficaram dentro do ruído), e só um A/B
   de uma carta que muda o que vai ao cemitério o exercita. Mesma rodada, outras seis chaves, nenhuma numa carta: `TOKEN_BLINK_FIX` (o
   alvo de blink nunca é ficha), `MUSE_UNTAP_WINDOWS` (Seedborn Muse era corpo vanilla: a habilidade estática "Untap all permanents you control during
   each other player's untap step" não existia), `PROTECTION_POLICY` (Heroic Intervention, Teferi's e contramágicas eram cartas mortas no modo de
   resiliência), `CONSTELLATION_ALL_ENTRIES` (classe "gatilho compartilhado ligado só em alguns pontos de entrada": Skybind só disparava na conjuração),
   `ENCH_REDUCTION_GENERIC_ONLY` (classe (f): a redução de `{1}` abatia também o custo colorido) e `SHRINE_TOKEN_NOT_LEGENDARY` (classe (d): a
   Shrine Token contava como encantamento lendário no "for each legendary enchantment you control" do Hei Bai; 893 de 4.190 ativações, ~14
   Spirits a mais por partida). Todas padrão ligada, bit-identidade 0 divergências em 40.000, regressão 0 exceções, determinismo 0 sementes divergentes
   em 9 configurações, 41 testes dirigidos. **O A/B de um corte/troca é uma ferramenta de achar defeito de motor**: obriga o simulador a executar a carta de um
   jeito que a lista atual raramente exercita (a variante com a Jukai no slot da Teferi's quebrou o motor). **Escopo declarado (Regra #7): só o Hei Bai foi
   lido e corrigido; os outros 19 simuladores NÃO foram examinados para (t), constelação em todo ponto de entrada, redução só no genérico nem ficha lendária.**
   Dois resultados do mesmo lote que NÃO são defeito mas limitam a conclusão: (1) o "valor do corte" positivo da Aura Shards (+9/+7 de 19 indicadores)
   é artefato de uma convenção (com a Aura em campo os alvos de blink viram "qualquer criatura" e o simulador gasta mana e ativações cujo único retorno
   modelado é um contador-proxy; Regra #5: o valor real, destruir artefato/encantamento de oponente, é estado de oponente); (2) o valor da Teferi's
   Protection **muda de sinal com a política de mana de proteção, que é escolha minha** (+8 `reserve`, 0 `off`, −14 `leftover`, −16 `free`, resiliência,
   N=10.000): por isso o simulador não decide esse corte. Números, validação e arquivo:
   `hei-bai-wurbg/resultados-ab/2026-12-16-substitutos-gc/LEIAME.md`.
   **Classe nova, achada no Hei Bai (2026-12-17), ao medir o Daydream no lugar da Teferi's Protection (pedido do usuário: *"E O QUE VC ACHA DE TROCAR TEFERI'S PROTECTION POR DAYDREAM?"*; nenhuma carta foi trocada):**
   (u) **gatilho de entrada ligado só em ALGUNS dos pontos reais de entrada: o ETB do COMANDANTE não disparava na reentrada por blink.** O *"When Hei Bai enters, reveal cards from the top of your library until you reveal a Shrine card. You may put that card onto the battlefield"* só rodava em `enter_battlefield` (carta conjurada ou posta em campo), não em `_reenter_from_blink` (Ephemerate, Cloudshift, Displacer Kitten, Deadeye Navigator, Skybind...); a criatura que reentra é um objeto novo (CR 400.7) e o gatilho de entrada dispara de novo (CR 603.6a; as duas lidas em `rules-cache/comprehensive-rules.txt`; o Scryfall tem 0 rulings do Hei Bai). Sem a correção **nenhum blink do comandante buscava Shrine**: o valor de TODOS os blinks do deck estava subestimado, e o Daydream só mostrava efeito com ela. Mesma família da constelação do Skybind (classe "gatilho compartilhado ligado só em alguns pontos", rodada de 2026-12-16), e **não mora numa carta**: escapou das auditorias carta-a-carta do deck. Chave `COMMANDER_ETB_ON_BLINK` (padrão ligada, desligada == snapshot `a44b5d9` bit a bit) e, da mesma rodada, `BLINK_NEW_OBJECT_SICK` (CR 302.6), `BLINK_TARGET_AT_CAST` (CR 601.2c), `BLINK_X_NO_TOKENS` (CR 111.7) e `REBOUND_TRIGGERS_KITTEN` (CR 702.88a), mais as duas políticas MINHAS `BLINK_PREFERS_COMMANDER` e `BLINK_PASS2`. Efeito medido (A/B pareado, N=10.000, padrão): Daydream no slot da Teferi's, Shrines ≥ 4 no T6 **+4,58 ±0,42 pontos com a chave e +0,08 sem ela** (saldo de 19 indicadores +15 e +5): a correção é o que torna o valor do blink visível. **Lição de método:** os rulings do Daydream foram baixados DEPOIS de o código ser escrito (14:11 contra 14:03 UTC; reincidência da Regra #3, conferidos 7 de 7 sem contradição); e o A/B de um troca de carta é de novo uma ferramenta de achar defeito de motor. **Escopo declarado (Regra #7): só o Hei Bai foi lido para (u); os outros 19 simuladores NÃO foram examinados** (ETB de comandante só em `enter_battlefield` pode existir em qualquer um com blink: Thranduil, Prismatic Bridge, Ur-Dragon, Edgar, Mothman...). Números, validação e arquivo: `hei-bai-wurbg/resultados-ab/2026-12-17-daydream-no-lugar-da-teferis/LEIAME.md`.
3. **Determinismo entre processos.** Os `driver.py` das pastas de resultados
   fixam `PYTHONHASHSEED=0` (senão nada reproduz byte a byte), e por isso **não
   enxergam** dependência de ordem de hash. A única checagem que enxerga é
   `det_check.sh`/`det_wide2.sh`: ≥ 3 `PYTHONHASHSEED` × ≥ 1.500 sementes × 2
   modos, campo a campo, no estado final. Rodar sempre que o código mudar
   iteração de `set`/`dict`/`frozenset` de strings; iterar `set` de `str` com a
   ordem importando é bug (usar ordem do cemitério/lista/`sorted`). Medido: o
   Thranduil mudava de resultado em 14/1.500 (padrão) e 36/1.500 (resiliência)
   sementes entre processos.
4. **Verificação que dá vazio ou zero é vácua: conferir que o número é > 0.**
   Achados desta rodada: o smoke contava 0 cartas nos simuladores baseados em
   dict (sem `BASE_LIBRARY`); a tabela do A/B calculada em memória usava só os
   campos da partida 0 e divergia da refeita dos brutos (12/16 no Captain
   Storm); um inteiro astronômico (`10^212`) estourava a média. **A tabela
   publicada tem que ser função só do bruto arquivado** (comparar `driver.py sum`
   com a re-execução), e o resultado de uma bateria longa se confere pelo
   `Traceback` no `log_driver.txt`, nunca pelo `rc` de um `echo` (`$(date)` no
   mesmo `echo` zera o `$?`). **Um script de varredura que não roda também é
   vácuo:** `audit_tam_terrenos.py` ficou commitado com `SyntaxError` (uma edição
   depois da última execução que relatei); só descobri ao arquivar a saída. O `det_check.sh`
   também: rodado da raiz do repositório (ele chama `det_fields.py` por caminho relativo)
   deu `JSONDecodeError` em 0,06 s, "0 divergentes" de mentira; roda de dentro de
   `varredura-2026-10-05/scripts/` (2026-10-29).
   Antes de citar o resultado de uma varredura, rodar o arquivo commitado e
   salvar a saída em `resumos/`. **Variante de A/B que não difere das outras
   também é vácua** (Rat King, 2026-10-25): as variantes `sensibilidade` do
   `config.json` herdam do arquivo as chaves que o dicionário não cita, e o
   padrão do arquivo é LIGADO, então 20 variantes "uma correção por vez" eram
   todas iguais a `depois`. Cada variante lista as chaves TODAS (as outras
   `False`) e se confere que as variantes diferem entre si e do `antes` (fração de
   partidas idênticas) antes de ler a tabela.
5. **Cada correção** segue a Regra #1 (chave, bit-identidade com a chave
   desligada em 20.000 × 2 modos, regressão 20.000 × 2 modos com 0 exceções, A/B
   pareado 2.000 e 10.000, teste dirigido), a Regra #7 (declarar o que foi e o
   que NÃO foi varrido) e a Regra #8 (arquivar). Verificação completa
   (`verificar_reproducao.sh --tudo`) re-simula o arquivo VIVO: **não editar o
   simulador enquanto ela roda**.
6. **Rodada longa em segundo plano:** o contêiner pode reiniciar e derrubar tudo
   (aconteceu em 2026-10-05, 15:14 UTC). Comitar e enviar cada deck assim que a
   verificação dele fecha, não deixar tudo pro fim; scripts de espera usam arquivo
   de sinal ou PID, nunca `pgrep -f`/`pkill -f` por nome de script.

**O que esta regra NÃO cobre (continua sujeito à Regra #7, varrer e declarar):**
caminhos de conjuração fora da mão e "whenever you cast"; sacrifício × destroy;
contadores `_sick` agregados; fórmulas dinâmicas achatadas; combinação de
condições de entrada de terreno; choque que não deduz os 2 de vida (Kutzil e
Edgar confirmados; vida só importa onde algo a lê); estado de oponente real;
perfil de oponente calibrado contra a mesa real do usuário (só o Tam tem o perfil
`playtester`, calibrado nos 5 logs do bot do Archidekt; não verifiquei de onde vem
o modelo de oponente dos outros simuladores com modo de resiliência, e nenhum
deles passou por essa calibração); **Commander Spellbook com a lista atual**:
rodado em 2026-10-28 nos 46 decks com `lista.md` fora o Rat King (que tem a rodada
própria de 2026-10-25), pedido *"Quero todos os Spellbooks sim, e salvos no
repositório"*: 2.510 nomes únicos resolvidos antes, 0 não reconhecidos, controle
positivo e de corte passaram nos 46 (`spellbook-todos-os-decks-2026-10-28/RESUMO.md`;
bruto da API em `<deck>/resultados-ab/2026-10-28-spellbook/dados/`). **NÃO feito:**
conferir, deck a deck, se o simulador EXECUTA os combos achados (Regra #4, adendo,
item 3: o Rat King tinha 2 combos e um simulador que não executava nenhum; Toph tem
29 combos, Prismatic Bridge 12, Maralen 9, Ulalek 5; **a mesma classe de erro pode
estar em todos esses**), nem a probabilidade por turno; **ETB/gatilho fantasma** nos
outros 19 simuladores (o scanner só roda no Rat King).
Esta lista é o piso, não o teto: classe nova achada vira script em
`varredura-2026-10-05/scripts/` e linha nesta regra.
