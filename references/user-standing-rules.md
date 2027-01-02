# Regras permanentes do usuário (mezzasalma)

> Espelho versionado deste repositório do arquivo canônico em
> `references/user-standing-rules.md` dentro do skill `mtg-commander`
> (`/root/.claude/skills/synced/mtg-commander/`, fora do controle de versão
> deste repo). O skill é a cópia que eu realmente consulto antes de agir —
> esta aqui existe pra ficar versionada e visível no seu histórico do
> GitHub. Se as duas divergirem, atualize as duas juntas.


Instruções dadas explicitamente pelo usuário ao longo de sessões de trabalho
com decks de Commander, que valem **sempre**, não só na conversa em que foram
ditas. Checar este arquivo no início de qualquer trabalho novo com decks
desse usuário.

---

## 1. Nunca inventar dado, sempre citar fonte oficial

Citação literal do usuário: *"Pare de me elogiar e sempre me diga as fontes
oficiais das suas informações, não quero que vc crie ou invente nada, mesmo
que eu não peça explicitamente, ok?"*

- Toda afirmação sobre uma carta (custo, texto, legalidade, preço) precisa
  vir de uma consulta real à API do Scryfall (ou cache local dela),
  citada explicitamente — nunca de memória.
- Toda afirmação sobre popularidade/inclusão de carta num arquétipo precisa
  vir de uma consulta real ao EDHREC — nunca de memória ou "impressão".
- Nenhum elogio gratuito ("ótima pergunta", "excelente ideia") — só
  informação e análise direta.
- Qualquer número que dependa de uma premissa não-verificável (ex: quantos
  spells um oponente conjura por turno num goldfish solo) precisa ser
  marcado explicitamente como premissa assumida, não como dado real — e
  a premissa deve ser validada pelo usuário antes de virar "confirmada".

## 2. Toda vez que um deck for adicionado, rodar a auditoria completa

Citação literal do usuário: *"sempre que eu adicionar um deck aqui RODE A
AUDITORIA COMPLETA"*.

- Não esperar o usuário pedir a auditoria separadamente — ela é automática
  assim que uma lista de deck nova é salva.
- Auditoria completa = checklist de `references/commander-rules.md#analise`
  (identidade de cor, terrenos, curva, ramp, draw, remoção, win conditions,
  sinergia, bracket) com tudo sourced via Scryfall/EDHREC.

## 3. Qualquer efeito de carta com regra estrutural precisa de implementação real em simulador, não só tag

Ver `references/goldfish-sim-card-rules.md` — lista de cartas específicas
(Roaming Throne é a primeira) cujo efeito precisa estar em código de
verdade em **qualquer** simulador de goldfish que as inclua, não só uma tag
decorativa. Checar essa lista antes de considerar um simulador completo.

## 4. Toda regra permanente criada numa sessão tem que ser espelhada no GitHub também

Citação literal do usuário (2026-08-21): *"TODA E QUALQUER REGRA QUE EU
CRIAR AQUI TEM QUE SER COPIADA NO GITHUB TB!"*

- O skill (`/root/.claude/skills/synced/mtg-commander/`) é onde a regra é
  realmente consultada durante o trabalho — mas não é versionada no
  controle de versão do usuário.
- Toda regra permanente registrada aqui precisa ter uma cópia espelhada
  em `references/` na raiz do repositório `MTG-Code` do usuário, commitada
  e enviada pro GitHub. Este arquivo (`user-standing-rules.md`) e o
  `goldfish-sim-card-rules.md` são os dois primeiros exemplos.
- Se as duas cópias divergirem (uma foi atualizada e a outra não),
  atualizar as duas juntas antes de continuar qualquer trabalho.

## 5. Cartas protegidas contra corte, por deck (nunca sugerir cortar, mesmo com baixa sinergia)

Cartas que o usuário vetou explicitamente, independente do que qualquer
métrica (EDHREC, matriz de sinergia, goldfish) mostrar sobre elas.

**Thranduil, the Elvenking (thranduil-sultai):**
- **Roaming Throne** e **Maralen, Fae Ascendant** — *"Nem pensar em tirar o
  trono ou a Maralen"* (stop hook feedback, sessão 2026-08-20/21).
- **Thranduil's Company** — *"Não vamos tirar o Thranduil's Company em
  hipótese alguma."* (2026-08-21), mesmo sendo o único card do deck sem
  nenhuma proteção em nenhuma dimensão da matriz de sinergia
  (`thranduil_synergy_matrix.py`) — vetada por decisão direta do usuário,
  não por análise.

## 6. Auditoria de manabase: sempre contar Command Tower, fetches, Arcane Signet e outros fixers flexíveis como fontes reais

Citação literal do usuário (2026-08-24): *"Sempre que vc for avaliar a
manabase, lembre de contar Command Tower, os fixers (fetch lands, arcane
signet e outros corretores como Dryad) daqui para frente, ok?"*

Contexto: numa auditoria de pips do Hei Bai, um cálculo inicial contou
fetch lands como fontes de só as 2 cores "nomeadas" no texto delas (ex:
Arid Mesa = R ou W), subestimando o alcance real. Fetches buscam por
**tipo** de terreno, não só básica — então também pegam qualquer
dual/triome que carregue aquele tipo. Testado no Hei Bai: as 8 fetches da
lista, cada uma, alcançavam as 5 cores, porque a manabase tinha duais/
triomes multicoloridos suficientes conectando todo tipo básico a todo o
resto.

- **Command Tower, Arcane Signet** (e qualquer fonte "any color in your
  commander's color identity") contam como fonte de TODAS as cores da
  identidade do comandante, não de uma cor só.
- **Fetch lands**: não contar só as 2 cores nomeadas no texto. Cruzar
  contra `type_line` de TODO terreno da lista (duais, triomes, básicas)
  pra achar quais compartilham um dos 2 tipos buscados, e somar a união
  de cores de todos esses alvos — não só o par nomeado.
- **Fixers estáticos que mudam terrenos** (ex: Dryad of the Ilysian
  Grove — "Lands you control are every basic land type"; Yavimaya,
  Cradle of Growth — "Each land is a Forest in addition to its other
  land types") contam como fonte real de cada cor que passam a habilitar,
  uma vez em campo — mas são condicionais (precisam resolver primeiro),
  então registrar separado da contagem "sempre disponível desde o turno 1"
  (terrenos básicos, duais, fetches, rocks), não misturado nela.
- Toda contagem de fonte-por-cor precisa citar de qual das categorias
  acima veio (fixa incondicional vs. condicional-uma-vez-resolvida), não
  só o número final — pra não repetir o erro de subestimar (ou
  superestimar) o alcance real da manabase.

**Adendo (2026-08-27), Ur-Dragon:** citação literal do usuário — *"Vc por
acaso colocou Cavern of Souls, Haven of the Spirit Dragon e Secluded
Courtyard como condicionais, mas elas geram mana de qualquer cor para o
tipo de criatura escolhida (Dragão). Mais um erro importante conceitual e
prático de sua parte!"* Eu tinha essas 3 terras tratadas como puramente
incolores no simulador, com a justificativa de que a restrição "só pra
criatura do tipo escolhido" era real demais pra modelar sem inflar
fixação pro resto do deck — mas isso ignorou que, num deck com identidade
tribal clara (comandante do tipo X + várias criaturas do tipo X), o tipo
escolhido é óbvio e fixo, e essas fontes viram fixação real de qualquer
cor pra exatamente a fatia de maior demanda de pips do deck. No Ur-Dragon:
21 criaturas Dragão carregam 49% de todos os pips coloridos (70,7% da
demanda de vermelho especificamente) — Cavern/Courtyard/Haven cobrem
integralmente essa fatia.

- **Terrenos "any color" restritos a um tipo de criatura escolhido** (ex:
  Cavern of Souls, Secluded Courtyard) **ou fixos num tipo** (ex: Haven of
  the Spirit Dragon): não tratar como incolor só porque a restrição
  existe. Contar como fonte real de qualquer cor, mas só pro subconjunto
  de spells daquele tipo — nunca despejar no `produces` geral do resto do
  deck (isso infla artificialmente a fixação pra spells que não se
  beneficiam, ex: removal, ramp genérico, artifacts).
  - Calcular e citar explicitamente que fração da demanda de pips (por
    cor) vem desse subconjunto de criaturas — se for uma fração grande
    (tribal focado), o "incolor" está subestimando a manabase real; se for
    pequena, o tratamento incolor pode seguir sendo a aproximação certa.
  - Documentar a contagem separada (fontes gerais vs. fontes só-pro-tipo),
    igual à distinção já feita acima pra fixers condicionais.

## 7. Combo achado no Commander Spellbook: sempre calcular turno/probabilidade real antes de tratar como achado de Bracket

Citação literal do usuário (2026-08-27), depois de eu alarmar sobre 2
combos infinitos "já montados" no Ur-Dragon sem checar viabilidade: *"Não
viaja, quando eu consigo executar esses combos? Algum antes do turno
8?"* — e depois: *"Adicione nas regras a questão do turno dos combos e
de final do jogo dos brackets na sua análise."*

Contexto: Commander Spellbook (`backend.commanderspellbook.com`) confirma
se uma combinação de cartas FUNCIONA nas regras, dado que todas estão na
lista — não diz nada sobre quão rápido ou provável é montá-la numa
partida real. Achar um combo "included" lá não é, por si só, motivo pra
reclassificar Bracket. No caso do Ur-Dragon, calculei a probabilidade
hipergeométrica real de ter as peças específicas na mão (sem tutor
dedicado buscando as duas juntas) — deu **1,9% até o turno 8** pro combo
de 2 cartas mais provável, **0,23%** pro de 3 cartas — antes ainda de
contar mana, haste, e sobreviver a remoção numa mesa real de 4
jogadores. Não é um "combo turno 3-4", é um evento de cauda.

**Daqui pra frente, sempre que um combo for encontrado via Commander
Spellbook (ou qualquer fonte que só verifique legalidade/funcionamento,
não velocidade):**
- Calcular a probabilidade hipergeométrica real de ter TODAS as peças na
  mão até um turno de referência (6, 8, 10, 12), considerando o tamanho
  real do deck e se existe algum tutor que busque especificamente essas
  peças (o que muda a conta radicalmente).
- Checar custo de mana de cada peça e se alguma tem haste/enabler de
  haste já na lista — combos que exigem sobreviver um ciclo de turno
  sem summoning sickness são mais lentos ainda do que a probabilidade de
  draw sozinha sugere.
- Só tratar um combo como relevante pro critério oficial de Bracket
  ("combo infinito de 2 cartas cedo no jogo") se a análise acima mostrar
  que ele é rápido E provável — não só "existe" — citando o número
  calculado, não uma impressão.
- Registrar esse cálculo explicitamente na auditoria/log, não só a
  conclusão — pra não repetir o erro de alarmar sobre reclassificação de
  Bracket antes de checar viabilidade real.
- **O Commander Spellbook ignora, sem erro, nome de carta que não
  reconhece** (achado de 2026-10-05, deck Mothman). Antes de dizer "essa
  carta não cria combo", resolver o nome via `GET /cards/?q=<nome>` (carta
  de 2 faces: `Frente // Verso`), gravar nos dados se foi reconhecida e
  rodar um controle positivo (combo conhecido aparece) e um controle de
  corte (tirar peça de combo da lista o faz sumir). Rodadas anteriores
  que usaram nomes sem essa checagem não foram reauditadas.

**Atualização 2026-12-14 (Regra 24):** nos Brackets 1–3 do texto oficial de hoje a cláusula "antes do turno 6" acabou: um combo de 2 cartas que o deck foi montado para fazer barra o Bracket independentemente de a probabilidade até um turno de referência ser baixa. O cálculo acima segue obrigatório (mede viabilidade e vai no registro), mas não decide mais o Bracket 1–3 sozinho.

## 8. Necessidade real de mana é turno-a-turno, não soma agregada de pips

Citação literal do usuário (2026-08-27), Ur-Dragon: *"Não, quero a
análise real da necessidade de mana, pq quando vc soma todos os pips,
não considera que dificilmente eu irei cast 3 dragões que precisam de
pips vermelho no mesmo turno! Ou eles entram por habilidade do
Ur-Dragon, ou por outras habilidades!"*

Contexto: a auditoria de pips usada nas Correções #5-#10 (somar todos os
pips coloridos do deck inteiro e comparar contra fontes de mana
agregadas) é útil pra saber SE a manabase tem cor suficiente no
agregado, mas superestima a pressão real — ignora que (a) só uma fração
do deck é jogada numa partida, (b) parte relevante das ameaças pode
entrar em campo sem pagar pip nenhum (tokens, reanimação, tutor,
habilidades como a da própria Ur-Dragon), e (c) mesmo o que é conjurado
de verdade está espalhado ao longo de vários turnos, não simultâneo.
Verificado no Ur-Dragon: de ~7,85 Dragões em campo no fim de uma
partida de 8 turnos, só 44,6% (3,50) foram realmente conjurados pagando
mana — 48,2% eram tokens, 7,2% entraram de graça por reanimação/tutor.

- **Nunca apresentar a soma agregada de pips vs. fontes agregadas como
  "a" medida de necessidade de mana.** Ela serve só como triagem inicial
  (existe desequilíbrio grosseiro de cor no deck?), não como conclusão
  final sobre pressão de jogo real.
- **A métrica correta é turno-a-turno**, calculada rodando o goldfish de
  verdade: `color_screw_turns` / `first_color_screw_turn` (turnos onde a
  mana total bastava mas a cor certa não estava disponível) — isso já
  reflete curva real, mão real, e qualquer via de entrada gratuita
  corretamente implementada no simulador.
- **Antes de reportar "demanda de X% na cor Y", separar o que é
  conjurado pagando mana do que entra por outra via** (token, reanimação,
  tutor pra campo, habilidade de ataque/ETB de outra carta) — a soma de
  pips do deck inteiro conta ameaças que nunca vão exigir aquele pip na
  prática.
- Isso não invalida a auditoria de pips como ferramenta (ainda é o jeito
  mais rápido de notar "essa cor está claramente sub-representada"), só
  não deve ser tratada como o número final sem cruzar com dado
  turno-a-turno do simulador.

## 9. Checklist obrigatória de categorias de mecânica em TODO simulador (não só a carta sendo trabalhada no momento)

Citação literal do usuário (2026-08-28), depois de eu entregar o Beorn sem
nenhum despacho de landfall apesar de 6 cartas do deck dependerem dele: *"Como
diabos vc criou um simulador que não leva em conta a porra do Landfall???
[...] acrescente uma maldita regra de conferir TODAS AS MALDITAS INTERAÇÕES,
ATIVAÇÕES e COMBOS do deck na porra do simulador. Revise gatilhos, tokens,
motores de draw e ramp, e os mana dorks, mana rocks e lands que geram mana
fixing em TODOS OS DECKS E SIMULADORES!!!!"*

Checklist completa (landfall, mana dorks/rocks/fixing, draw engines, ramp
engines, ativadas repetíveis, combos entre peças já na lista) em
`references/goldfish-sim-card-rules.md#checklist-obrigatória-de-categorias-de-mecânica-não-só-cartas-individuais`.
Obrigatória antes de declarar **qualquer** simulador (novo ou em revisão)
completo — inclusive os já existentes, não só o que está sendo escrito no
momento.

**Reforço/ampliação (2026-08-28), depois da rodada final do Beorn:** citação
literal do usuário — *"Lembre da regra que criamos: TODA SIMULAÇÃO E DECK TEM
QUE TER TODAS AS Ativações, gatilhos, habilidades estáticas, combos e
métricas básicas (ramp, draw, interaction, finisher/lethality) contabilizados
e auditados SEMPRE!"*

- Duas categorias novas na checklist (itens 9 e 10 no `goldfish-sim-card-rules.md`):
  **habilidades estáticas** (anthems, custo reduzido, "criaturas são do tipo
  X", mudança de tipo de terreno, restrição/expansão de cor — precisam estar
  aplicadas em TODO cálculo que afetam, não só onde foram implementadas
  primeiro) e **métricas básicas obrigatórias no relatório de todo simulador**
  (ramp, draw, interaction, finisher/lethality — reportadas de forma
  auditável e separada, mesmo quando o deck já tem métricas específicas por
  carta).
- **"SEMPRE" é literal:** essa checklist (10 categorias completas) vale pra
  **todo deck e todo simulador do repositório, em toda sessão**, não só o
  deck sendo trabalhado no momento em que a regra foi criada ou reforçada —
  inclusive decks já auditados anteriormente, que devem ser revisados de novo
  se alguma categoria não tiver sido explicitamente checada e documentada.

**2º reforço (2026-08-28), depois da checklist ampliada aplicada em Edgar
Markov/Hei Bai:** citação literal do usuário — *"Vc precisa acrescentar a
variável recursão e interação à lista de variáveis para avaliar, medir e
registrar em todos os decks tb!"*

- **Recursão** vira a **5ª categoria obrigatória de métrica básica** (antes
  eram 4: ramp/draw/interaction/finisher-lethality) — ver
  `references/goldfish-sim-card-rules.md#checklist-obrigatória-de-categorias-de-mecânica-não-só-cartas-individuais`,
  item 10. Cobre qualquer efeito de recuperar carta do cemitério (pra mão,
  campo, ou topo da biblioteca): reanimação, "return target card from your
  graveyard", tutor-de-volta, etc.
- **Interação** já estava na lista de 4, mas o reforço deixa explícito:
  precisa de uma métrica agregada de verdade reportada no `run_batch` de
  TODO deck com pelo menos 1 carta de remoção/proteção/interação — mesmo
  quando o valor é 0 por decisão de arquitetura (goldfish solo sem oponente
  real pra mirar), documentar isso como uma linha própria do relatório, não
  como uma nota de rodapé sem número.
- Aplica-se retroativamente aos decks já concluídos nesta sessão (Beorn,
  Edgar Markov, Hei Bai) e a todo deck futuro, desde a auditoria inicial —
  não é um adendo só pros próximos decks.

**3º reforço (2026-08-28) — cartas de face múltipla:** depois de eu
reportar RECURSION quase zerada no Edgar Markov, o usuário perguntou direto
— citação literal: *"Como Edgar Markov não tem recursão? Vc auditou tudo
mesmo? E Agadeem's Awakening e Bloodline Bidding? Rise of the Dark
Realms?"* — e, depois de eu confirmar que Agadeem's Awakening estava
land-primary por engano (achado real: MDFC verdadeiro nunca conjurado como
spell) e que Rise of the Dark Realms não está na lista real: *"Então já
tinha tirado o Rise, verifique mais uma vez todas as cartas modais/
aventuras/preparadas/dupla face dos dois decks e acrescente essa regra de
verificar e compilar TODOS OS EFEITOS DAS CARTAS: Rooms, battles, mdfcs,
adventures, prepared, etc, para TODOS OS DECKS."*

- Nova categoria 11 na checklist (`goldfish-sim-card-rules.md`): antes de
  registrar QUALQUER carta com "//" no nome (ou layout multi-face), checar
  o campo `layout` real da API do Scryfall — não adivinhar. `modal_dfc`
  (2 faces independentes) é diferente de `transform` (só a frente é
  castável da mão, o verso só chega via gatilho real) é diferente de
  `split`/Room (destranca a 2ª porta depois) é diferente de `prepare`
  (Emeritus of Woe/Stensian Sanguinist) é diferente de Adventure é
  diferente de `battle`.
- **Achado real que motivou a regra:** Ojer Taq, Deepest Foundation //
  Temple of Civilization e Legion's Landing // Adanto, the First Fort
  (Edgar Markov) tinham layout `transform` mas eram registradas DIRETO como
  Land — isso não era só "perder valor", era simular uma ação ilegal do
  jogo (jogar um verso que nunca poderia ter sido alcançado sem conjurar a
  frente primeiro). Corrigido, ver `edgar-markov-mardu/goldfish-log.md`,
  Correção #13.
- Vale pra **todo deck do repositório**, não só o Edgar Markov — qualquer
  carta com "//" no nome em qualquer decklist precisa passar por essa
  verificação antes de ser considerada auditada.

**4º reforço (2026-08-28) — planeswalkers:** depois de eu confirmar que o
Prismatic Bridge (17 planeswalkers na lista) só rastreava SE a Bridge
acertava um planeswalker, nunca o que ele fazia depois de entrar em campo
(nenhuma lealdade, nenhuma ativação, nenhum efeito) — citação literal do
usuário: *"Preciso que os counters de lealdade e ativações de planeswalker
sejam sempre contabilizados, a base do Prismatic Bridge é essa! Adicione
essa regra para tudo, sempre também!"*

- Nova categoria 12 na checklist (`goldfish-sim-card-rules.md`): todo
  planeswalker em qualquer deck do repositório precisa de lealdade
  rastreada de verdade, uma decisão real de qual habilidade ativar a cada
  turno, e o efeito de cada habilidade implementado — não só a tag
  decorativa `"planeswalker"`.
- Vale retroativamente pra qualquer deck já auditado que tenha
  planeswalker e ainda não modele isso (Edgar Markov tem Sorin/Elspeth
  deferidos por essa mesma razão — precisa ser revisitado) e pra todo deck
  futuro desde a auditoria inicial.

**5º reforço (2026-08-28) — Classes e Sagas ("níveis"):** citação literal
do usuário — *"Não esqueça de verificar as cartas com 'níveis', como
classes e sagas. Vc tb precisa criar a regra de verificar e contabilizar
isso, pq o caretaker's talent se elevado ao nível 3 aumenta todos as token
creatures e o innkeeper's no Prismatic no nível 3 DOBRA TODOS OS COUNTERS,
inclusive os de lealdade de PWs ao entrarem no jogo!"*

- Nova categoria 13 na checklist (`goldfish-sim-card-rules.md`): antes de
  decidir que só a habilidade BASE de uma Class é modelável, ler o texto
  de TODOS os níveis contra o oráculo real — um nível alto pode ser um
  efeito de campo inteiro (anthem, dobrador de counter) que muda o valor
  real da carta por completo. Sagas também entram (capítulos automáticos,
  não pagos, mas podem conceder habilidade ativada que compete pelo `{T}`
  da própria mana da carta).
- **Achado real que motivou a regra:** Innkeeper's Talent (Prismatic
  Bridge) nível 3 dobra TODOS os counters — incluindo a lealdade inicial
  de planeswalker ao entrar em campo, uma interação direta com o sistema
  de lealdade construído na correção anterior, que eu tinha deixado de
  fora citando "precisa de engine de leveling" sem tentar construir essa
  engine. Caretaker's Talent (Hei Bai) nível 3 dá +2/+2 a criaturas-token,
  um anthem de campo inteiro, também deixado de fora.
- Vale pra **todo deck do repositório** com Class/Saga na lista.

## 10. Antes de sugerir qualquer alteração de deck (corte, adição, troca), levantar TODA a análise relevante primeiro — não só depois de ser questionado

Citação literal do usuário (2026-08-28), durante a avaliação de adicionar
Morophon, the Boundless ao Ur-Dragon — depois de eu sugerir cortar Sarkhan,
Soul Aflame sem checar o impacto na curva, e só ter puxado a curva de mana
completa quando o usuário perguntou *"Mesmo com uma diferença de cmc tão
grande?"*: *"Pq vc não analisa tudo isso antes de me sugerir?"* — seguido
de: *"Tem que levantar tudo, combos, estratégias, custo, curva, etc\nVc faz
isso com mais precisão do que eu"*.

Contexto: sugeri cortar Sarkhan, Soul Aflame (CMC3) pro Morophon (CMC7)
citando só "faz o mesmo trabalho, é redundante" — sem checar a curva de
mana do deck inteiro primeiro. Só depois de ser questionado sobre a
diferença de CMC é que rodei a distribuição real (CMC1:6, CMC2:14, CMC3:15,
CMC4:3, CMC5:6, CMC6:11, CMC7:6, CMC8:1, CMC9:1), que mostrou que o corte
proposto tirava carta do slot mais cheio do deck (CMC3) pra empilhar ainda
mais um slot já carregado (CMC7) — e que existia um corte estruturalmente
melhor (Ramos, Dragon Engine, CMC6, também tipo Dragão de verdade, então a
troca mantém a contagem de Dragões em campo neutra E desloca a curva só
+1 em vez de +4). Essa análise deveria ter vindo ANTES da primeira
sugestão, não depois de ser cobrada.

- **Toda sugestão de alteração de deck** (cortar carta, adicionar carta,
  trocar carta por outra, redesenhar um pacote/subtema) precisa vir
  acompanhada da análise completa relevante, levantada ANTES de eu
  formular a recomendação — não corrigida reativamente depois que o
  usuário questiona.
- Análise completa = no mínimo, conforme o que for relevante pro caso:
  - **Curva de mana** (distribuição CMC de todo o deck, não só da carta
    envolvida) — pra saber se a troca está esvaziando um slot já cheio,
    empilhando um slot já carregado, ou preenchendo um buraco real.
  - **Combos e sinergias reais** entre a carta proposta/cortada e o resto
    da lista (não só "combo infinito" — inclui anthems, redutores de
    custo, contadores de tipo/tribo, motores que dependem de contagem de
    permanentes de um tipo).
  - **Contagem estrutural relevante** (ex: quantas criaturas de um tipo
    tribal ficam em campo antes/depois da troca, se isso afeta gatilhos
    que escalam com essa contagem).
  - **Custo de mana e cor** (CMC, pips coloridos, quando isso já não
    estiver coberto pela curva agregada).
  - **Estratégia/win condition do deck** — se a troca reforça ou destoa do
    plano de jogo real (ex: deck de rampa pra bombas vs. deck agressivo de
    curva baixa).
- Tudo isso sourced do mesmo jeito que qualquer outro dado (Scryfall real,
  cálculo real sobre a decklist real) — nunca "impressão" ou generalização
  de memória, mesma exigência da Regra 1.
- Vale pra **toda sugestão de alteração em qualquer deck**, não só
  avaliação de card individual isolado — inclui recomendações de corte,
  adição, e resposta a "vale a pena incluir X?".

**Reforço (2026-08-28)**, logo depois de eu ter aplicado a regra pela
primeira vez (rodei o goldfish real do Ur-Dragon, testei 6 candidatos de
corte pro Morophon, entreguei número em vez de opinião) — citação literal
do usuário: *"A ideia de montarmos esse database com trabalho de corno é
para usarmos nessas situações, para não vir com 'eu tiro do meu cu que
essa é a melhor opção!'!"*

- **Se o deck em questão tem um simulador de goldfish no repositório,
  RODAR ele é obrigatório antes de qualquer recomendação de corte/adição/
  troca** — não uma opção entre "teorizar sobre curva/sinergia" ou "medir
  de verdade": as duas coisas, sempre, e a medição empírica (goldfish
  real, seeds pareadas, robustez) é o critério que desempata quando a
  análise teórica (curva, texto de carta) não é conclusiva sozinha.
  Analisar sem rodar o simulador que já existe pra aquele deck é
  exatamente o "tirar do cu" que essa regra existe pra evitar.
- Testar **mais de um candidato de corte** (não só o primeiro que parecer
  óbvio pela leitura de texto) e, quando fizer sentido, incluir pelo menos
  1 candidato "controle" esperado ser ruim — serve pra confirmar que a
  metodologia distingue sinal real de ruído de seed antes de confiar no
  ranking (feito no teste do Morophon: Firdoch Core como controle, saiu
  pior que os 3 finalistas em quase toda métrica).

## 11. Registrar a regra no arquivo não basta — precisa CONSULTAR o arquivo antes de agir, não só depois de errar

Citação literal do usuário (2026-08-28): *"Parece que vc não registra o que
te peço para fazer depois…"*

Contexto: esse comentário veio logo depois da Regra 10 ser criada — e é o
mesmo padrão que já tinha se repetido a tarde toda (Edgar Markov sem
recursão, Ur-Dragon sem loyalty tracking, corte do Morophon sem curva). Em
todos os casos a regra relevante já existia neste arquivo, mas só foi
aplicada de verdade depois que o usuário questionou — não antes, por conta
própria. Escrever a regra no arquivo é necessário mas não suficiente; falta
o passo de reler o arquivo ANTES de agir, não confiar em lembrar do que já
foi registrado em sessões (ou até turnos) anteriores.

- **Antes de qualquer trabalho novo num deck deste usuário** — simulador de
  goldfish, sugestão de corte/adição/troca, auditoria, ou qualquer resposta
  que envolva avaliar cartas — **ler de verdade**
  `references/user-standing-rules.md` e (se for trabalho de simulador)
  `references/goldfish-sim-card-rules.md` primeiro, como um passo explícito
  da tarefa, não como conhecimento de fundo presumido.
- Isso vale mesmo dentro da mesma sessão/conversa — uma regra criada há
  poucos turnos atrás precisa ser reconsultada na próxima tarefa, não só
  "lembrada" de memória de curto prazo.
- Se uma regra já registrada aqui não foi aplicada numa resposta minha, isso
  é falha de execução (não segui meu próprio processo), não falta de regra
  — a correção certa é reforçar o hábito de consulta, não necessariamente
  criar mais uma regra nova pro mesmo problema.

## 12. Todo tipo de terreno precisa ter o mecanismo real de entrada verificado e implementado, não presumido

Citação literal do usuário (2026-08-29), Ur-Dragon, depois de perguntar se
Sundown Pass poderia substituir Battlefield Forge na manabase: *"Sempre
implemente a verificação de todos os tipos de terrenos: fetch, checked,
shock, triomas e etc!"*

Contexto: Sundown Pass é um "check land" real (Innistrad: Crimson Vow —
"This land enters tapped unless you control two or more other lands. {T}:
Add {R} or {W}.") — um mecanismo de entrada condicional que o simulador do
Ur-Dragon nunca tinha implementado (só tinha fetch, shock-sempre-destravado
por premissa documentada, e triome/Path of Ancestry sempre tapped via
`ETB_TAPPED_LANDS`). Sem esse mecanismo, eu teria simplesmente cadastrado
Sundown Pass como "sempre destravada" (mesma simplificação incorreta que já
tinha sido corrigida uma vez pros Triomes, achado real de 2026-08-27/28) só
por conveniência, não por conferência real do oráculo.

- **Antes de cadastrar QUALQUER terreno num simulador**, identificar o
  ARQUÉTIPO real dele (via Scryfall, nunca de memória) entre pelo menos:
  fetch land ("Sacrifice ~: Search your library for a [tipo] card"),
  shock land ("you may pay 2 life. If you don't, ~ enters tapped"), check
  land ("~ enters tapped unless you control a [tipo] or [tipo]" ou "two or
  more other lands"), triome/terreno sempre tapped ("This land enters
  tapped", sem condição nem opção de vida), pain land ("{T}: Add [cor].
  This land deals 1 damage to you", nunca tapped), slow land ("~ enters
  tapped unless you control two or more other lands" — cuidado, MESMO
  texto de check land em alguns casos recentes, conferir a carta exata),
  canopy/horizon land (sacrifício + draw), terreno-utilidade de cor
  condicional (Cavern of Souls/Command Tower/Exotic Orchard — já cobertos
  pela Regra 6), terreno sem-cor de mana dupla (Ancient Tomb), dual
  original (sem restrição nenhuma).
- **Cada arquétipo precisa do mecanismo de entrada REAL modelado**, não só
  a cor que produz — check lands e slow lands em especial exigem uma
  condição real (contagem de terrenos/tipos em campo no momento da entrada)
  que o simulador ainda não tinha antes desta regra; implementar de forma
  genérica (reutilizável por qualquer terreno do mesmo arquétipo), não
  hardcoded pra uma carta só.
- Vale **retroativamente pra toda manabase de todo deck do repositório**,
  não só pro terreno sendo adicionado no momento — auditar a manabase
  inteira contra essa lista de arquétipos antes de considerar um simulador
  completo (mesmo princípio já usado nas Regras 9/10 do
  `goldfish-sim-card-rules.md` pra mecânicas de carta em geral).
- Documentar explicitamente, por terreno, qual arquétipo foi identificado e
  a fonte real (Scryfall) — nunca assumir "provavelmente destravada" ou
  "provavelmente igual a outro terreno parecido" sem conferir o texto
  exato da carta.

## 13. Texto de carta SEMPRE via consulta estruturada real (API Scryfall), nunca resumo de busca nem memória — nem "metade certa"

Citação literal do usuário (2026-08-29), depois do achado de Rhythm of
the Wild (só riot foi implementado, "creature spells can't be countered"
nunca sequer registrado) — *"QUERO QUE VC USE O TEXTO COMPLETO DAS
CARTAS, CARALHO! QUANTAS VEZES JÁ PEDI E REFORCEI ISSO? O QUE PRECISO
FAZER PRA VC INCORPORAR E USAR ESSA MALDITA REGRA???"*

Contexto: a Regra 1 já dizia "consulta real à API do Scryfall... nunca de
memória", mas na prática eu vinha usando o `WebSearch`, que devolve um
RESUMO gerado por outro modelo em cima dos resultados — não o texto
estruturado real. Isso já tinha causado pelo menos 2 erros reais nesta
sessão sozinha: (1) Rhythm of the Wild — só a metade do oráculo
("riot") foi capturada, "creature spells can't be countered" ficou de
fora inteiro; (2) auditando em lote logo depois desta cobrança,
descobri que **Kindred Discovery estava cadastrada com mv=3 e pip VERDE
(G:1)** — o custo real é `{3}{U}{U}`, mv=5, cor AZUL, sem nenhum pip
verde — e **An Offer You Can't Refuse** com mv=2 em vez do real mv=1
({U}). Nenhum desses 2 era um texto ambíguo ou obscuro — eram dados
estruturados simples (mana_cost/cmc) que uma consulta real teria dado
certo de primeira.

**A partir de agora, o método OBRIGATÓRIO pra qualquer dado de carta
(custo, cor, oráculo completo, tipo) é a API estruturada real da
Scryfall via `curl`, não `WebSearch`/`WebFetch`:**
- Carta única: `curl -s "https://api.scryfall.com/cards/named?exact=<nome
  com %20 no lugar de espaço>"` — devolve JSON com `mana_cost`, `cmc`,
  `colors`, `type_line`, `oracle_text` completo e literal, sem resumo.
- Lote (até 75 por chamada): `POST
  https://api.scryfall.com/cards/collection` com `{"identifiers":
  [{"name": "..."}, ...]}` no corpo — usar `curl -X POST ... --data
  @arquivo.json` (viável neste ambiente: `urllib`/`requests` do Python
  falharam com 400 aqui, mas `curl` funciona direto, aparentemente por
  causa do proxy configurado no ambiente — testar `curl` primeiro sempre
  que uma chamada de API estruturada for necessária).
- `WebSearch`/`WebFetch` só valem pra informação que a API da Scryfall
  não tem (ex: artigos de estratégia, decklists de terceiros, preço
  histórico fora do campo `prices` do próprio Scryfall) — NUNCA pra
  custo, cor, tipo ou oráculo de uma carta específica quando a API
  consegue responder direto.
- **Ler o campo `oracle_text` INTEIRO antes de cadastrar `add()` ou
  implementar qualquer mecânica** — nunca parar na primeira frase que
  parece familiar/relevante. Se o texto tem 2+ frases/parágrafos, TODAS
  precisam estar contempladas (implementadas OU documentadas como fora
  de escopo, nunca silenciosamente ausentes — mesmo princípio já da
  checklist de 13 categorias do `goldfish-sim-card-rules.md`, agora
  extoldo ao próprio texto bruto da carta, não só às categorias de
  mecânica).
- Conferir `mana_cost`/`cmc`/`colors` da resposta ANTES de escrever
  `mv=`/`pips=` no `add()` — nunca preencher esses valores de memória
  "porque a carta é familiar", mesmo pra cartas muito conhecidas (achado
  real: Kindred Discovery é uma carta relativamente famosa em decks
  tribais, e mesmo assim a cor cadastrada estava errada).
- Vale retroativamente: **qualquer carta já cadastrada em qualquer
  simulador do repositório merece ser reauditada** contra a API real se
  houver qualquer dúvida — não é preciso esperar o usuário apontar erro
  carta por carta.

## 14. `scryfall-cache/oracle-cache.json` é OBRIGATÓRIO consultar primeiro — e manter 100% completo, sem `oracle_text: null`

Citação literal do usuário (2026-08-30), depois de eu ter implementado o
Thranduil sem a habilidade estática que dá nome ao comandante: *"Quantas
vezes vou precisar pedir para vc registrar a porra do oráculo completo de
todas as cartas dos meus decks para consultar sempre que precisar nesta
merda? Me irrita vc ignorar a habilidade MAIS IMPORTANTE."*

**Achado real que motivou a regra:** o cache (`scryfall-cache/oracle-cache.json`,
na raiz do repo) **já existia com 1061 cartas**, incluindo o Thranduil, e
**já tinha o texto correto** ("Thranduil has all activated abilities of
all Elf cards in your graveyard...") — eu simplesmente não consultei essa
fonte antes de implementar. Auditoria completa do cache revelou um
segundo problema estrutural: **34 cartas de face múltipla em todo o
repositório tinham `oracle_text: null`** (Scryfall retorna `oracle_text`
vazio no nível superior pra cartas com `card_faces` — quem populou o
cache original não tratou esse caso), incluindo `Thranduil, Sindarin
Liege // Silvan Rally`, `Beorn, Reluctant Host // Till and Tend`, `Bala
Ged Recovery // Bala Ged Sanctuary` e outras 31 cartas de outros decks do
repositório (Edgar Markov, Hei Bai, etc.) — um "buraco" real e sistêmico,
não um problema isolado do Thranduil. Corrigido: as 34 entradas agora têm
`oracle_text` reconstruído (join dos `card_faces`) + um campo `card_faces`
novo preservando nome/custo/texto de cada face separadamente. 3 cartas do
Ur-Dragon que faltavam inteiramente no cache (`Dragon's Hoard`, `Sarkhan
Unbroken`, `Sundown Pass` — adicionadas à lista depois do cache original
ser montado) também foram adicionadas.

**A partir de agora, ordem OBRIGATÓRIA de consulta pra qualquer dado de
carta (substitui a Regra 13 como primeiro passo, não a invalida):**

1. **Primeiro**, checar `scryfall-cache/oracle-cache.json` (chave = nome
   exato da carta, incluindo `"Front // Back"` pra cartas de face
   múltipla). Se a entrada existe e `oracle_text` não é `null`/vazio, usar
   esse texto — não fazer uma chamada de API repetida pra uma carta já
   cacheada.
2. **Se a carta não estiver no cache, OU estiver com `oracle_text: null`
   OU vazio**: buscar via API real da Scryfall (Regra 13 — `curl`,
   `/cards/named` ou `/cards/collection`) e **imediatamente adicionar/
   corrigir a entrada no cache** antes de continuar o trabalho — nunca
   deixar o cache desatualizado depois de descobrir uma lacuna. Cartas de
   face múltipla exigem reconstruir `oracle_text` a partir de
   `card_faces` (nunca aceitar `null` como "sem texto").
3. **Nunca implementar uma carta a partir de memória ou impressão "essa
   eu conheço"** mesmo que ela pareça familiar — sempre passar pelo cache
   ou pela API, mesmo pra comandantes/cartas centrais do próprio deck
   sendo trabalhado (esse foi exatamente o erro: Thranduil é a carta MAIS
   óbvia de checar, e foi a que ficou sem checagem).
4. Antes de declarar qualquer simulador/auditoria "completo", rodar uma
   varredura programática comparando a decklist inteira contra o cache
   (nomes faltando + `oracle_text` nulo) — não confiar em revisão manual
   carta por carta pra pegar esse tipo de buraco.
5. Vale retroativamente pra **todo deck do repositório**, não só os 3
   trabalhados nesta sessão (Thranduil/Beorn/Ur-Dragon) — qualquer deck
   com carta de face múltipla merece essa mesma varredura antes de
   confiar no cache pra ele.

**Reincidência registrada (2026-09-24):** o usuário perguntou "pq ainda
temos cartas sem o oráculo salvo no nosso repositório como mandei". A
varredura do item 4 achou **1.527 cartas sem oráculo no cache**: o arquivo
não recebia nenhuma entrada desde 2026-09-14. Ficaram de fora os 27 precons
(listas adicionadas em 21/09 só com os nomes), o Tom Bombadil (22/09), as
trocas do Megatron e da Ms. Bumbleflower, e as cartas citadas na conversa de
24/09 (comparação com o EDHREC do Prismatic Bridge, pillowfort, logs das
partidas manuais) — o oráculo dessas foi buscado na API e guardado só em
arquivo temporário do scratchpad, nunca no cache. Corrigido: 1.512 entradas
novas + 1 `oracle_text` vazio (Stensian Sanguinist // Exsanguinate).
**Regra operacional:** todo oráculo buscado na API vai pro
`scryfall-cache/oracle-cache.json` NO MESMO passo em que é buscado (nunca só
pro scratchpad), e toda lista nova (inclusive precon sem simulador) só é
commitada junto com as entradas do cache de todas as cartas dela.

## 15. Salvar o oráculo de TODA carta que o usuário mencionar, não só as que entram num deck/simulador

Citação literal do usuário (2026-08-31): *"Sempre salve o oráculo de TODAS
AS CARTAS EU MENCIONAR."*

- Toda vez que uma carta for mencionada na conversa — pelo usuário, ou por
  mim ao responder — checar `scryfall-cache/oracle-cache.json` (Regra 14) e,
  se a entrada não existir ou tiver `oracle_text` nulo/incompleto, buscar via
  API real (Regra 13) e salvar a entrada completa no cache imediatamente.
  Não esperar a carta "entrar" formalmente numa decklist ou simulador pra
  justificar salvar — a menção sozinha já é o gatilho.
- Vale pra cartas citadas de passagem, em pergunta hipotética ("e se eu
  trocasse X por Y"), em comparação, ou mencionadas só de exemplo — qualquer
  nome de carta na conversa dispara a checagem/gravação no cache.
- **Reforço explícito do usuário (2026-09-24):** *"Mesmo as cartas que
  perguntar ou sugerir, quero que elas sejam compiladas no cache."* Isso
  cobre as 3 origens, sem exceção:
  1. carta que o usuário **pergunta** ("essa carta funciona aqui?",
     "o que faz X?");
  2. carta que **eu sugiro** (upgrade, troca, corte por EDHREC,
     alternativa budget, carta citada como comparação), **mesmo que o
     usuário nunca adote**;
  3. carta de **coleção nova ou spoiler** que o usuário pedir pra
     acompanhar.
  A gravação acontece **no mesmo passo** em que o oráculo é buscado na API
  (mesma regra operacional da Regra 14), e entra no **mesmo commit** da
  resposta/análise que citou a carta. Nunca deixar oráculo buscado só no
  scratchpad nem só na resposta do chat.
- **Coleção inteira** (pedido de 2026-09-24 pra FRA, Reality Fracture):
  baixar via `/cards/search?q=e:<set>&unique=cards` (paginando `next_page`),
  gravar todas as cartas no `oracle-cache.json` e manter uma lista legível
  em `scryfall-cache/sets/<set>-<nome>.md` + `.json`. Se a coleção ainda não
  lançou (spoiler em andamento), rodar de novo
  `scryfall-cache/sets/fetch_set.py <set>` antes de qualquer análise com
  cartas dela: a lista pode ter crescido e o texto pode ter mudado.

## 16. Conferir carta por carta, sempre — nunca inventar, inferir ou presumir

Citação literal do usuário (2026-08-31): *"Sempre confira carta por carta,
sem inventar, inferir ou criar."*

- Reforço explícito das Regras 1 e 13: qualquer afirmação sobre o que uma
  carta faz vem SEMPRE de consulta real (cache ou API), carta por carta —
  nunca de memória, de "família de efeito parecido", ou generalizada a
  partir de outra carta similar.
- "Inferir" inclui presumir que duas cartas com nome ou tema parecido têm o
  mesmo oráculo (achados reais já documentados nesta sessão: reskins como
  "The Banyan Tree"/"Dragon of Mount Gulg" no Ur-Dragon, layouts de face
  múltipla que pareciam óbvios mas exigiram checagem do campo `layout` real
  — Regra 9, categoria 11) — cada carta precisa da sua própria consulta,
  mesmo quando parece familiar ou já foi vista antes nesta mesma sessão.

## 17. Preferência/processo de trabalho aprendido vira memória permanente sem esperar ser pedido de novo

Citação literal do usuário (2026-08-31): *"Se vc já aprendeu como eu quero
que vc faça o serviço, salve isso na sua memória pq eu odeio me repetir o
tempo todo."*

- Assim que um padrão de preferência ou processo ficar claro numa sessão —
  não só quando o usuário diz explicitamente "regra permanente", mas
  qualquer correção repetida, forma de reportar preferida, ordem de
  prioridade, convenção de nomenclatura, etc. — registrar aqui como regra
  nova (e espelhar no GitHub, Regra 4) por conta própria, sem esperar o
  usuário pedir "salva isso como regra" explicitamente toda vez.
- Generaliza o padrão já em uso desde a Regra 4 (toda regra permanente é
  espelhada no GitHub) e a Regra 11 (regra registrada precisa ser
  CONSULTADA, não só escrita): a exigência de proatividade agora é ela
  mesma uma regra — capturar preferência de forma proativa, não só reativa
  quando cobrado.
- Se surgir dúvida sobre se algo "vale a pena" virar regra permanente
  (correção pontual de uma sessão vs. preferência de processo que se repete
  entre sessões), errar pro lado de registrar — o custo de uma entrada a
  mais neste arquivo é baixo comparado ao custo de repetir a mesma correção
  numa sessão futura.

## 18. `rules-cache/comprehensive-rules.txt` é OBRIGATÓRIO consultar primeiro pra qualquer regra do jogo — nunca citar Comprehensive Rules de memória

Citação literal do usuário (2026-09-21), depois de eu ter implementado em
TODOS os 9 decks com modo de resiliência que "o comandante nunca dispara
gatilho de morte, vai direto pra zona de comando, nunca morre de
verdade": *"O comandante não morre e ao invés de ir pro cemitério, pode
ser movido de volta a zona de comando? Pq até onde sei, comandantes podem
ser mortos sim! Confere essa regra com muita calma e atenção!"* e, depois
da confirmação do erro: *"Já pedi para vc parar de fazer as coisas de
memória, a não ser que compile uma copia das regras oficiais para
consulta imediata."*

**Achado real que motivou a regra:** eu tinha implementado `remove_
permanent()` em TODOS os 9 decks (Megatron/Ur-Dragon/Hei Bai/Edgar
Markov/Ulalek/Toph/Prismatic Bridge/Maralen/Rat King) tratando "CR 903.9"
como um efeito de substituição único que sempre desvia o comandante pro
comando, NUNCA disparando gatilho de morte de outras cartas (Zulaport
Cutthroat, Pitiless Plunderer, Syr Konrad, Ayara, etc.) — de memória,
sem checar o texto real. A regra real (confirmada via texto oficial,
`rules-cache/comprehensive-rules.txt` linhas 6888-6896) tem DUAS
cláusulas diferentes:
- **903.9b** (mão/biblioteca): efeito de SUBSTITUIÇÃO de verdade — o
  comandante nunca chega lá.
- **903.9a** (cemitério/exílio — o caso de "morrer"): **AÇÃO BASEADA EM
  ESTADO** (CR 704), não substituição — o comandante vai pro cemitério
  DE VERDADE primeiro (zona muda de verdade, CR 700.4 "dies" = ir pro
  cemitério a partir do campo, gatilhos de morte de OUTRAS cartas
  disparam normalmente), e só DEPOIS, como ação separada, o dono PODE
  (não é obrigado) escolher mover pra zona de comando. Comandante PODE
  ficar morto de verdade se o dono não exercer essa opção.

Confirmado de forma independente: o motor open-source "Mage" (usado em
simuladores tipo MTGO) tinha exatamente esse mesmo bug documentado e
corrigido (`magefree/mage` issue #6866) — sintoma idêntico (comandante
nunca entra de verdade no cemitério, gatilhos de morte nunca disparam).

**A partir de agora, ordem OBRIGATÓRIA de consulta pra qualquer regra do
jogo (Comprehensive Rules) — mesmo padrão já estabelecido pra oráculo de
carta na Regra 14, agora pra REGRA do jogo em si:**

1. **Primeiro**, `grep`/buscar em `rules-cache/comprehensive-rules.txt`
   (arquivo TXT oficial completo da Wizards, baixado de
   `https://media.wizards.com/[ano]/downloads/MagicCompRules
   [YYYYMMDD].txt` — link real em `Magic.Wizards.com/Rules`). Citar o
   número exato da regra/subregra (ex.: "903.9a") e o texto literal
   encontrado, nunca parafrasear de memória.
2. **Nunca implementar ou afirmar uma regra do jogo a partir de memória
   ou "essa eu sei"** — mesmo regras que parecem óbvias/batidas (CR
   903.9 é citada o tempo todo nesta sessão, e ainda assim eu errei a
   nuance real). Mesma lição da Regra 14 pro oráculo de carta, agora
   pra regra do jogo.
3. **Manter o arquivo atualizado**: a Wizards publica uma nova versão a
   cada lançamento de set (efetiva numa data futura anunciada com
   antecedência — verificado em 2026-09-21 que já havia uma versão
   datada 2026-09-25 publicada no CDN deles antes de entrar em vigor).
   Reconferir `Magic.Wizards.com/Rules` periodicamente e re-baixar
   quando uma versão mais nova entrar em vigor — nunca usar uma versão
   claramente desatualizada (checar a data "effective as of" na linha 3
   do arquivo) nem uma versão ainda não-efetiva.
   **Atualizado em 2026-09-25** para a versão "effective as of September
   25, 2026" (`MagicCompRules 20260925.txt`, link tirado da própria página
   `magic.wizards.com/en/rules`). Traz as regras de Reality Fracture:
   701.71 Empower Jace e 722 Preparation Cards. Também inclui "Dellian" na
   lista de tipos de planeswalker da 205.3j. A 606.3 e a 701.34a não mudaram.
4. Se uma regra específica já foi citada/confirmada nesta sessão a
   partir do arquivo, não precisa re-baixar/re-buscar de novo — mas
   qualquer citação NOVA de número de regra sempre passa pelo arquivo
   primeiro, nunca por memória, mesmo que pareça repetir uma regra já
   vista antes.
5. Vale retroativamente pra qualquer implementação anterior no
   repositório que tenha citado uma Comprehensive Rule de memória —
   acompanha a mesma auditoria retroativa já exigida na Regra 14 (item
   5) pro oráculo de carta.

## 19. Todo resultado que sustenta uma conclusão é arquivado no repositório (dados brutos comprimidos + índice auditável)

Citação literal do usuário (2026-09-30): *"Guarde tudo para referência futura,
hoje e sempre, de forma resumida mas acessível e auditável."*

- Não basta commitar as tabelas: os dados brutos (JSON por partida), os
  comandos, as sementes e o commit do código têm que estar no repositório, senão
  se perdem com a pasta temporária da sessão.
- Formato completo (pasta `<deck>/resultados-ab/<data>-<tema>/`, `LEIAME.md`,
  `SHA256SUMS`, verificação de reprodutibilidade): Regra #8 do `CLAUDE.md`.
  Modelo: `prismatic-bridge-wurbg/resultados-ab/2026-09-29-candidatas-e-sisay/`.
- Vale para todo deck do repositório e para toda rodada futura.

## 20. A skill `mtg-commander` tem backup versionado no GitHub e é a cópia que eu consulto; toda atualização dela vai pros dois lugares

Pedido do usuário (2026-09-30): *"Atualize a skill e faça uma cópia dela no GitHub para backup."*

- Cópia viva: `/root/.claude/skills/synced/<id>/mtg-commander/` (pasta sincronizada
  com a conta, fora do controle de versão). **Alterações feitas nela NÃO são gravadas na
  conta do usuário; o próximo sync pode sobrescrevê-las.** Dizer isso ao usuário toda vez que
  a skill for atualizada, e lembrar que o backup do GitHub é a cópia durável.
- **Backup no GitHub: `skills-backup/mtg-commander/`** (este repositório). Toda vez que a
  skill for alterada, rodar `bash skills-backup/sincronizar-skill.sh --para-backup` e commitar
  no MESMO commit da alteração. `skills-backup/README.md` explica como restaurar.
- Três arquivos de `references/` do repositório (`user-standing-rules.md`,
  `goldfish-sim-card-rules.md`, `pod-simulator-design.md`) e o `CLAUDE.md` são espelhos
  da skill (o `CLAUDE.md` entra na skill como `references/CLAUDE-repositorio.md`). Alterou um,
  rode `sincronizar-skill.sh --para-skill` e depois `--para-backup`: **as cópias não podem divergir**.

---

## 21. Classes de erro SISTÊMICAS do motor do simulador são varridas por script em todo simulador novo/alterado; determinismo checado com `PYTHONHASHSEED` variável

Pedido do usuário (2026-10-05): *"Sim, adicione a Regra #10 e sincronize a skill"* (depois de *"Com base nos erros encontrados nas ultimas revisões, reanálise todos os outros decks em busca de erros semelhantes, e os corrija"*).

- A varredura de 2026-10-05 achou erro em 14 dos 18 decks e nenhum seria pego por auditoria carta-a-carta: o erro mora no motor (mulligan que sorteava o fundo, terreno virado nunca jogado primeiro,
  terreno que entra desvirado contra o oráculo, fetchland que ficava em campo como dual, gatilho de "a land enters" só em parte dos pontos de entrada, resultado que dependia de `PYTHONHASHSEED`).
- Antes de declarar pronto um simulador novo ou alterado: rodar os scripts de `varredura-2026-10-05/scripts/` (`audit_entrada`, `audit_entrada2`, `audit_fetch`, `audit_terreno_nao_e_magia`,
  `audit_landfall`, `audit_landfall_ordem`, `colisao_nome`, `audit_compra_t1`), conferir a lista de classes do motor e checar determinismo com 3 `PYTHONHASHSEED` × 1.500 sementes × 2 modos (`det_check.sh`/`det_wide2.sh`): os `driver.py` fixam
  o hash em 0 e por isso não enxergam esse bug. Texto integral e o que a regra NÃO cobre: Regra #10 do `CLAUDE.md`.
- **Ordem terreno × payoff de landfall (achada em 2026-10-06 no Mothman, estendida em 2026-10-07):** com um terreno ainda por jogar, o simulador conjura antes o payoff de landfall que o mana de agora já paga
  **só se um ensaio a seco do resto da fase pré-combate mostrar que o turno não perde nenhuma jogada** (comandante, rocha de mana; a fórmula "mana de agora + 1" falhou: atrasou o comandante do Beorn em 38 de 2.000 partidas e, no Mothman, ignorava a cor e superestimou o efeito, Ruin Crab +21% → +13%), senão o terreno do turno nunca dispara o landfall e a Company (Thranduil/Maralen) nunca libera o 2º land drop no turno em que entra. Chave `LANDFALL_PAYOFF_FIRST` nos 6 simuladores com
  payoff de landfall (Mothman, Toph, Beorn, Thranduil, Maralen, Prismatic Bridge); `audit_landfall_ordem.py` tem de dar 0 candidatos. Pedido do usuário (2026-10-07): *"Corrige os simuladores com erro no script para
  automatizar a ordem de jogadas para o landfall"*. Não coberto: magia que põe terreno em campo antes do payoff, terreno que volta ao campo, várias fases principais.
- **Compra do 1º turno (achada em 2026-10-19/20):** Commander com 3+ jogadores não pula a compra (a regra de pular é do 1x1, CR 103.8a). O Mothman era o único dos 20 simuladores que pulava e o do Tam herdou a convenção; chave `FIRST_TURN_SKIPS_DRAW` (padrão `False`). Medir por EXECUÇÃO com `audit_compra_t1.py` (queda da biblioteca entre `turns=0` e `turns=1` ≥ 1 em toda partida; 20 de 20 COMPRA); grep de `on_play` não serve. Pedido do usuário (2026-10-20): *"Corrija todos os simuladores por conta da compra no turno 1"*.
- **Tam (2026-10-22), pedido *"Termine tudo que falta!"*:** `audit_tam_terrenos.py` (as varreduras de terreno para o simulador do Tam, que não tem `play_land`; 0 falhas; `audit_compra_t1` reexecutado: 20 de 20 COMPRA; `audit_landfall_ordem`: 0 candidatos). Duas classes novas do goldfish #5, ambas no motor e não na carta: **contador acumulado lido como flag** (turnos extras da Ichormoon Gauntlet: dois `−12` no mesmo turno rendiam um turno extra; `EXTRA_TURNS_STACK`) e **ordem de pagamento do mana** (Bloom Tender / Faeburrow Elder tocados antes de a magia trazer a cor nova; genérico que não usa a 2ª unidade de uma fonte já tocada; `VIVID_LAST`, `SIBLING_FIRST`). Não coberto: a ordem de pagamento nos outros simuladores com Bloom Tender (Hei Bai, Maralen, Prismatic Bridge, Thranduil, Tom Bombadil). Perfil `playtester` (oponente calibrado nas taxas dos 5 logs do usuário) só existe no Tam. Um script de varredura que não roda também é vácuo (`audit_tam_terrenos.py` foi commitado com `SyntaxError`): rodar o arquivo commitado e salvar a saída antes de citar o resultado.
- **Beorn (2026-10-23), ao implementar o Herd Heirloom que o usuário pôs no lugar do Ram Through:** terceira classe de motor, **gatilho de fase nomeada preso a `can_attack`/doença de invocação** (o gatilho da Beorn é "At the beginning of combat on your turn", não "whenever it attacks"; perdia o 1º gatilho de toda partida; o Toph tivera o mesmo com o Avatar Kyoshi). `varredura-2026-10-05/scripts/audit_inicio_de_combate.py` lista as 21 cartas candidatas em 10 decks (triagem; leitura à mão; The Ozolith em 3 decks não foi lido). Troca pedida pelo usuário também passa pela Regra #4: oráculo e rulings ao vivo, Spellbook antes/depois com controles (0 combos), condições enumeradas por script, A/B com a troca separada do conserto.
- **Rat King (2026-10-25), pedido *"Quero sim"* ao relatório "O quê falta para terminar o deck do Verminister?":** o Commander Spellbook rodado pela primeira vez no deck achou 2 combos que a lista já tinha (Marrow-Gnawer + Thornbite Staff, infinito de 2 cartas; Ayara + Plague of Vermin) e o simulador não executava nenhum; os rulings e a enumeração de conceitos por script abriram 21 divergências de simulador (Treasure nunca mana; Gray Merchant, Emeritus "enters prepared" e extort sem efeito; Bontu's 2×; sneak do Ninja Teen fora do declare blockers e sem devolver atacante; Rat Colony de graça com Jet + Bontu's; Ayara × ficha de Rat; Rotcaller/Marrow/Big Apple; Priest, Zulaport, Soul Stone, Rat King, Deadly Dispute). Classes novas na Regra #10 do `CLAUDE.md` (d)–(j) e o script `audit_etb_sem_efeito.py`. **Tipo/cor de um conceito se enumera incluindo as FICHAS que a lista cria**, não só as cartas impressas. **`grep -rli spellbook` acha menção em só 9 dos 47 decks:** os outros 38 não têm registro de Spellbook com a lista atual (não varridos). Três decisões do usuário ficam pendentes, sem eu alterar nada: wipes sem efeito no próprio campo (Kindred Dominance, Swarmyard Massacre, Damnation), a face de terreno de Fell the Profane // Fell Mire, e o Bracket declarado do deck.
- **Rat King (2026-10-28), respostas do usuário ao relatório da rodada 3** (*"Bracket 2"*; *"Modela sim ambas as faces"*; *"Quero todos os Spellbooks sim, e salvos no repositório"*; *"Acho que o modo mais importante do Black Market Connections é o 1o, com custo 1 de vida. Os demais só entram em cena se eu tiver algum mecanismo de lifegain rodando: Ayara, ou outro qq"*): (a) **Bracket 2 fica por decisão dele**, com os combos de cauda (Marrow + Staff 0,13% até T6 no simulador) e sem eu ter lido o texto oficial atual do critério; (b) **Fell the Profane // Fell Mire com as duas faces** (a decisão antiga "remoção é o gap real" era julgamento de valor) e **Black Market Connections com o modo 1 sempre e os modos 2/3 só com lifegain em campo**, tudo atrás de chave; as constantes numéricas que o usuário não definiu (limite de 6 terrenos, piso de vida 10, não ir a 0 de vida) ficam declaradas como **política minha** e com variante de sensibilidade; (c) **classe nova de motor (k): ensaio a seco que mede só o que sai da MÃO ignora o comandante** (zona de comando): Rat King, comandante até T2 87,2% → 97,9%; 13 simuladores têm a mesma função e não foram medidos; o `abgen` agora gera o indicador de T2; (d) **Commander Spellbook rodado nos 46 decks restantes** (`spellbook-todos-os-decks-2026-10-28/RESUMO.md`, bruto da API em `<deck>/resultados-ab/2026-10-28-spellbook/dados/`): 2.510 nomes resolvidos, 0 não reconhecidos, controles passaram nos 46; **NÃO feito:** conferir se cada simulador executa os combos achados (Toph 29, Prismatic Bridge 12, Maralen 9, Ulalek 5...). Os 3 wipes seguem pendentes (o usuário perguntou qual é a convenção atual).
- **Rat King rodada 5 e Tam #6 (2026-10-28):** (a) o usuário decidiu os 3 wipes do Rat King com *"Opção B nos wipes, e meça no A/B"* (efeito aplicado no MEU campo, conjurado só quando compensa); o limite de perda própria é **política minha** (não há número certo sem tabuleiro de oponente) e o A/B mostra o preço de cada limite; a 1ª versão do limite comparava só as mortes e fazia o Swarmyard perder os 2 Esquilos grátis (−0,114 por partida), por isso passou a perda LÍQUIDA dos corpos criados; **uma política de "só conjura se compensa" precisa contar o que a própria carta cria**; (b) uma verificação por `cmp` com um arquivo que nunca foi gravado dá DIFERE: gravar a saída de cada teste ANTES de rodar `verificar_reproducao --tudo`; (c) goldfish manual do usuário: **perguntar, esperar a resposta e só então compilar**; resposta "não me lembro" fica registrada como pergunta aberta e sustentada só por regra/aritmética, nunca como confirmada; quando a resposta do usuário não cabe no log (Q4 do Tam #6: o Gauntlet só entra no T10), dizer isso em vez de forçar; o relato do usuário pode divergir da regra (a Tam do T9 proliferaria 4 vezes e o log tem 1) sem que o simulador esteja errado; (d) **revisão de código do PR #1 (2026-10-29)**: li *"só não usei o botão de passar turno"* como *"o turno extra do Oko não foi jogado"* e dei a dúvida 6 (Dack Fayden) como "sem fonte no log"; o bruto tinha um **2º início de turno** (7 permanentes desvirados + compra) dentro do bloco T11, só aquele bloco entre os 11. **Toda resposta que afirma o que o usuário NÃO fez se confere contra o bruto antes de virar texto** (assinatura de turno no playtester: desvirar tudo + `library → hand`; `testes/t_manual6.py`, teste da dúvida 6, com controle de corte). O usuário confirmou em 2026-11-04 (*"No TAM #6 sim, foi jogado na mão sem mudar o turno"*): a leitura pelo bruto estava certa e a minha leitura da frase, errada. Corrigido também: a contagem sozinha ("239 passaram") não pega a troca de um teste que falha por um que passa; `verificar_reproducao.sh` passou a comparar uma linha por teste.
- **Rat King rodada 6 (2026-10-29), revisão de código do PR #1 ("Revise tudo e salve no GitHub e aqui tb"; escolhas dele: revisão do diff do PR, corrigir o que achar e relatar, commit/push na branch do PR, arquivo na pasta do projeto):** (a) o `code-review` do skill leu o alvo `1` como `HEAD~1..HEAD` (só o último commit); para cobrir mais passei o intervalo `7639380..HEAD -- <arquivo>`: **conferir sempre qual intervalo a revisão leu** e declará-lo; (b) **apontamento de revisor é hipótese**: dos 10 do `ratking_goldfish_v1.py`, 2 eram defeito, 1 virou medição (a hipótese não apareceu, mas achou outro defeito: o mana gasto é líquido do Dark Ritual e esconde o desenvolvimento do T1 em 1,7% das partidas), 1 virou guarda e 6 não eram defeito; (c) a correção que eu mesmo propus para esse defeito (desempate por MV da mão + comandante) **piorou o comandante no T2 (−0,32 ± 0,11 pontos, N=10.000)** e ficou desligada: **medir a correção, não só o defeito**; (d) correção **latente** (0 disparos em 20.000 partidas) só se prova por teste dirigido, e o A/B não a mostra: dizer isso em vez de inflar o efeito; (e) `det_check.sh` roda de dentro de `varredura-2026-10-05/scripts/`; da raiz ele dá erro e parece um resultado.
- **Tom Bombadil, goldfish manual #12 (2026-11-05), pedido *"ME PERGUNTE AS DUVIDAS"*; o usuário respondeu em seguida (inclusive *"Confira a regra oficial por favor!"*):** (a) **ficha que some não aparece no log do Archidekt** (o LEIAME da #11 já avisava): eu ia afirmar que os 3 Wraith e o Soldier "sobreviveram" à Austere Command por não haver evento de saída; o usuário disse que o 2º modo matou criaturas de MV pequeno, e o log não prova nem refuta. **Nunca concluir "a ficha sobreviveu" pela ausência de evento**; o dump por id também mostra 2 Krakens onde o usuário diz 1, e o `opponentsCards` **sub-registra as fichas do oponente** (2 Plant Warrior, 1 registro; a morte de um Wraith e dos Plant Warrior não aparece); (b) **consultar o `rules-cache/comprehensive-rules.txt` ANTES de baixar a CR** (§18): baixei de media.wizards.com a CR de 2026-09-25 e só depois vi que o repositório já tinha a mesma, idêntica byte a byte (sha256 `8d860e45...70ca`); a cópia duplicada foi apagada e os trechos citados saem do `rules-cache` por script; (c) **o engano "o marcador de saber é gatilho de upkeep e eu ordeno" voltou** (#11, item 2 → #12, dúvida 3a): marcador natural é ação de turno da fase principal 1 (CR 714.3c), gatilhos que disparam juntos têm ordem livre (603.3b), o suspend não pode ser adiado (702.62a); (d) **tirar o marcador de uma Saga ao chegar no capítulo final** (714.4): só vale com efeito INSTANTÂNEO enquanto o capítulo está na pilha (O'aka, por exemplo); Nesting Grounds é só como feitiço, então não há janela; (e) **o `commandTax` do log é o contador manual do usuário**: 0 no recast não prova que o imposto não foi pago (ele pagou 7); a conta por terreno fechou por 1 mana, e isso ficou **aberto**, não afirmado como erro; (f) **o lembrete do gerador de interação pode cobrir a carta** (a Fertile Ground foi movida um turno depois) e a carta mostrada num turno pode valer na magia do seguinte (Fold into Aether do T5 anulou a Jugan do T6; **uma só ocorrência**, não regra); (g) **minha 1ª leitura "Jugan foi ao cemitério de propósito" estava errada** (foi anulada): palpite sobre intenção do usuário se pergunta, não se escreve. Arquivo: `tom-bombadil-wubrg/resultados-ab/2026-11-05-partida-manual-12/` (19 testes com controle de corte, `verificar_reproducao.sh`).
- **Wise Mothman, goldfish manual #3 (2026-11-11), e o pedido *"Vc vai precisar revisar e corrigir o Plaza e demais terrenos em todos os simuladores"*:** (a) o log só tinha erros do usuário (Mothman sem `{B}` no T4 por descartar a Plaza of Heroes; Dark Deal; rad esquecido no T6; instants devolvidos pela Evolution Witness; método de contar 3 gatilhos por permanente com o Altar, contra a ruling de 2024-03-08 que diz 1), mas o T4 mostrou que **o simulador jogava a mesma linha errada**: a ESCOLHA do terreno ignorava que outro terreno da mão liberava o comandante (classe (o) da Regra #10; medido 6,69% / 7,01% das partidas no Mothman, 32,15% / 34,15% no Tam, 4,15% / 4,10% no Prismatic Bridge; correção validada nos três: comandante até T4 no Mothman +1,01 ±0,20 pontos, até T3 no Tam +9,16 ±0,57 e no Prismatic Bridge +0,56 ±0,15); (b) a revisão dos demais terrenos de mana restrita achou mana contada em dobro no Bumbleflower (Oakhollow Village: 2 Forest + Oakhollow = 4 de mana; corrigido e validado, comandante até T3 −2,50 ±0,32 pontos) e mana restrita achatada para 1 no Ulalek (Eldrazi Temple/Shrine; corrigido e validado, comandante até T4 +3,31 ±0,35 pontos; **o invariante genérico "carta acima do baralho" é falso positivo no Ulalek: dispara igual com a chave desligada**); **Exotic Orchard tinha convenção inconsistente entre simuladores e o usuário decidiu o proxy (2026-11-11: *"Kutzil, Megatron, Prismatic Bridge e Edgar como proxy, ou seja, gera um terreno no minimo não da cor do comandante, idealmente sim, já que ele sempre gera mana de alguma cor que meus adversários produzam"*; o Edgar não tem a carta; proxy = qualquer cor da identidade do comandante)**, aplicado e validado em Azula (comandante até T4 +2,46 ±0,32), Bumbleflower (T4 +1,77 ±0,26), Tom (T5 +3,31 ±0,38) e Ur-Dragon (efeito na COR: `color_screw_turns` −0,1485 ±0,0179 por partida; comandante MV 9 até T6 +0,37 ±0,19); **estado final dos 12 simuladores com a carta:** proxy = identidade em Kutzil, Megatron, Prismatic Bridge, Vihaan, Azula, Bumbleflower, Tom e Ur-Dragon, Tam com as cores dos terrenos dos oponentes simulados, Maralen, Nekusar e Ulalek com 1 mana sem cor (modelo agregado); **lição:** o grupo "sem a mudança" da bit-identidade tem de cobrir TODO ponto de leitura (a Orchard na MÃO entra na pontuação do terreno; o critério só de `color_sources` deu 331 divergências falsas no Tom) e o texto gerado por script também se confere (nome "Ur", célula `n/d`); (c) o log do playtester **não registra ficha que some nem mill de oponente**; (d) a CR está em `rules-cache/comprehensive-rules.txt` (regra permanente §18): consultar antes de baixar. **Nunca declarar "revisei todos os terrenos"**: o escopo (inventário estático de 189 terrenos, leitura à mão só dos casos citados, classe (o) medida em 3 dos 20 simuladores) está em `varredura-2026-10-05/resumos/revisao_terrenos_2026-11-11.md`.
- **Tom Bombadil, goldfish manual #13 (2026-11-11), 7 turnos, interação On, Mulligan (0), com foto da mão inicial; o usuário respondeu em seguida:** (a) **0 violações provadas pelo log; 2 esquecimentos de ficha confirmados** (T5: faltou o 2º Human Soldier, porque a There and Back Again entrou com a Historian's Boon em campo, *"Esqueci"*; T7: faltou o Angel da Boon); (b) **a Boon dispara quando o capítulo final DISPARA (o marcador chega a 3), não quando a Saga é sacrificada**: o motivo que o usuário deu (*"não sacrifiquei a saga"*) estava errado, o fato (esqueceu) ficou confirmado; (c) **a pergunta *"É isso mesmo?"* sobre tirar 1 marcador com a Goldberry para a Saga ficar em campo: legal só com o capítulo III ainda na pilha (CR 714.4); se for depois, as ações baseadas em estado já sacrificaram a Saga antes de o gatilho do Tom entrar na pilha (CR 117.5, 704.3)**: o log mostra a Goldberry antes da ficha do Smaug (sugere "na pilha"), mas a ordem dos registros pode refletir a ordem dos cliques, e **a resposta do usuário não esclareceu**; tirar marcador não impede o capítulo de disparar de novo no próximo marcador (rulings da Binding the Old Gods e da Summon: Yojimbo); (d) T6: o clique do saber foi pulado, mas o efeito do capítulo II foi aplicado (a Ketria Triome foi buscada); (e) a Song of the Dryads do oponente foi exilada pelo capítulo I da Summon: Yojimbo (sob ela, o Tom perde as outras habilidades, ruling de 2014-11-07); (f) compras 16 = 16 e mana fecha de T2 a T6; (g) **li as rulings (23 cartas, 86 rulings) ANTES de concluir** (reincidência da Regra #3) e **a CR veio do `rules-cache`: escrevi por engano um cabeçalho dizendo que baixei a CR em 2026-11-11 e corrigi; nada foi baixado**; (h) **o log não registra ficha que some**; interações usadas: **sem resposta**; simulador não alterado. Pasta: `tom-bombadil-wubrg/resultados-ab/2026-11-11-partida-manual-13/`.
- **Toph, substitutos do Mox Opal (2026-12-16), pedido *"Me ajude a achar um substituto pra Mana Drain na Prismatic Bridge, e pra Mox opal no Toph"* (e, na mesma rodada, o do Ancient Tomb no Ur-Dragon):** classe nova de motor **(s): a carta que está sendo conjurada sai da mão DEPOIS do pagamento** (CR 601.2a diz que ela vai para a pilha ANTES; 601.2h, que o custo é pago depois; as duas lidas no `rules-cache`). Um gatilho de habilidade de mana (sacrificar artefato, earthbend, landfall) pode então alcançar a própria carta: Lotus Petal + earthbend + landfall do Kodama of the East Tree punha a carta conjurada em campo e o `hand.remove` seguinte dava `ValueError` (semente 3.007.522). **Latente na lista atual** (bit-identidade 0/40.000), só disparou no lote N=10.000 de uma variante (17/10.000 padrão, 11/10.000 resiliência, só com o Lotus Petal). Chave `CAST_LEAVES_ZONE_BEFORE_PAY`; script de triagem `varredura-2026-10-05/scripts/audit_cast_remove_depois_do_pay.py` (**estático, com controle positivo**). **Escopo (Regra #7): só o Toph corrigido; a triagem marca 23 funções em 15 arquivos de outros simuladores e não varre 4 (Edgar, Prismatic Bridge, Rat King, Thranduil); nenhum executado nem corrigido.** Nenhuma carta foi trocada e nenhum Bracket mudou (decisão do usuário); os resultados (A/B pareado, Spellbook com controles, mercado EDHREC/Archidekt, Game Changers das candidatas) estão em `<deck>/resultados-ab/2026-12-16-substitutos-gc/` de Ur-Dragon, Prismatic Bridge e Toph. **O proxy da Fellwar Stone ("qualquer cor da identidade do comandante") é extensão MINHA por analogia com a decisão do usuário só para a Exotic Orchard (2026-11-11)**; os rulings das candidatas do Prismatic Bridge e do Toph foram baixados depois de implementá-las (reincidência da Regra #3; conferidos depois, sem contradição).
- **Hei Bai, qual Game Changer cortar (2026-12-16/17), pedido *"Qual GC eu tiro do Hei Bai e pelo que eu troco?"*:** o Displacer Kitten entrou na lista de Game Changers em 2026-12-14 e o deck (Bracket 3 declarado, até 3) ficou com 4. Nenhuma carta foi trocada e o Bracket não mudou (decisão dele). O A/B pareado de cada corte e de 14 candidatas (N=10.000, dois modos, Spellbook antes/depois com controles: 0 combos completos em todas as 56 trocas) obrigou o simulador a executar cartas que a lista atual raramente exercita e achou **7 defeitos de MOTOR** (chaves padrão ligada, desligadas == snapshot bit a bit): Seedborn Muse era corpo vanilla, Heroic Intervention/Teferi's/contramágicas eram cartas mortas no modo de resiliência, blink de ficha, constelação só na conjuração, redução de `{1}` que abatia o custo colorido, Shrine Token contada como lendária (classe (d)) e **classe nova (t): ficha tratada como carta no cemitério** (`KeyError: 'Shrine Token'`; CR 111.7/111.8; `CLAUDE.md`, Regra #10). **Escopo (Regra #7): só o Hei Bai foi lido e corrigido; os outros 19 simuladores não foram examinados para essas classes.** Resultado que o usuário recebeu, com o limite dito: **o simulador não decide o corte da Teferi's Protection** (valor +8 `reserve`, 0 `off`, −14 `leftover`, −16 `free` na resiliência; escolha de política de mana é MINHA) e o valor positivo do corte da Aura Shards (+9/+7) é artefato de convenção do blink, não prova de que a carta é fraca (Regra #5). Recomendação com confiança MODERADA: cortar a Teferi's (a proteção mais cara; 5 peças mais baratas respondem a wipe), segunda opção Aura Shards, manter Kitten e Muse; troca em ordem Jukai Naturalist, Fellwar Stone, Rampant Growth, Eidolon of Blossoms. Proxy de cor da Fellwar Stone é extensão MINHA (como na rodada do Toph). Arquivo: `hei-bai-wurbg/resultados-ab/2026-12-16-substitutos-gc/LEIAME.md` (reprodução só dos brutos: 37 conferências ok, 0 falhas).
- **Hei Bai, Daydream no lugar da Teferi's Protection (2026-12-17), pedido *"E O QUE VC ACHA DE TROCAR TEFERI'S PROTECTION POR DAYDREAM?"* e *"sim, continua a avaliação do Daydream"* (e, no mesmo dia, o Tam com a Theorist's Sanctum: *"E a adição de Theorist's Sanctum ao deck da Tam?"*):** nenhuma carta foi trocada e nenhum Bracket mudou (decisão dele). Classe nova de motor **(u): gatilho de entrada ligado só em alguns pontos de entrada** (o ETB do Hei Bai, que busca Shrine, não disparava na reentrada por blink; CR 603.6a e 400.7; chave `COMMANDER_ETB_ON_BLINK`, mais 5 chaves de regra e 2 políticas minhas); o valor do Daydream é o blink do comandante (Shrines ≥ 4 no T6 +4,58 ±0,42 pontos com a chave, +0,08 sem; saldo +15 nos dois modos) e a troca deixa 3 Game Changers (cabe no Bracket 3). O valor da Teferi's **muda de sinal com a política de mana de proteção, que é minha** (+14 `reserve`, 0 `off`, −9 `leftover`, −15 `free`), então o simulador não decide esse corte. **Rulings do Daydream lidos DEPOIS do código (reincidência da Regra #3).** **Escopo (Regra #7): só o Hei Bai foi lido para (u); os outros 19 simuladores não.** **Estado:** a rodada do Hei Bai está fechada (2026-12-17; verificação final, `SHA256SUMS`, 43 conferências ok). Tam / Theorist's Sanctum (**FECHADA em 2026-12-18**, N = 10.000 pareado em padrão e resiliência, N = 2.000 também no `playtester`): **não melhora a lista em nenhum dos 8 slots medidos** (escolha minha, ele não nomeou carta para sair). Comandante até o T2 (base 17,85%): Starting Town −1,25, Command Tower (controle de corte) −1,00, Great Hall −0,65, Plaza −0,63, Flooded Grove −0,34, Exotic Orchard −0,28, Leyline Immersion como 37º terreno −0,22, Baxter Building −0,19 pontos. **A leitura provisória de N = 2.000 ("neutra no Baxter e na Exotic Orchard") foi corrigida: com N = 10.000 os dois têm custo pequeno mas significativo.** O 37º terreno é o slot mais barato, mas **não há controle de um terreno comum no 37º slot** (mistura a carta com "+1 terreno −1 aura"); o texto da carta (`behold`/`Empower Jace 2`) vale ≈ 0 em 12 turnos; o Spellbook não reconhece variantes com cartas de FRA, então "0 combos" é não informativo; **a Karn's Bastion (EDHREC 44,7% contra 20,8% da Sanctum) não foi modelada**. **Ler por magnitude, não por contagem de asteriscos** (a contagem cresce com N e não separa 0,2 ponto de 1,2 ponto). Nenhuma carta trocada, nenhum Bracket mudou. Tam/Sanctum não é Game Changer. Validação: bit-identidade BIT-IDÊNTICO em 4 casos, regressão 12 linhas 0 exceções, determinismo 0 sementes divergentes, 302 testes, 148 conferências de reprodução ok; 3 reinícios do contêiner refeitos e declarados. Arquivos: `hei-bai-wurbg/resultados-ab/2026-12-17-daydream-no-lugar-da-teferis/LEIAME.md` e `tam-the-possibility-wubrg/resultados-ab/2026-12-17-theorists-sanctum/LEIAME.md`.
- **Tam, mais uma fonte de Empower Jace (2026-12-18 a 2026-12-21), pedido *"Acho que mais uma forma de Empower Jace Vale a pena no deck, não?"* (sem carta e sem slot; nenhuma carta trocada, nenhum Bracket mudou, decisão dele):** veredito **"o simulador não mostra ganho mensurável de uma 11ª fonte"**, **não** "a carta não vale a pena" (confiança moderada a baixa). 24 candidatas (todas no cache de oráculo, nenhuma Game Changer), 14 implementadas por chave fora da biblioteca da lista atual e **10 NÃO implementadas nem medidas**; as 5 finalistas (Tam's Resistance, Rewrite Regrets, Avatar of Burgeoning Echoes, Jace Reality Sculptor, Way of the Mentor), os 3 slots de corte (Teferi's Talent, Kiora of Salt and Sand, The Eternal Wanderer), o controle de corte (Birds of Paradise) e a métrica `soma` (4 indicadores de TEMPO, agregação minha) são **escolha MINHA**. A/B pareado N = 10.000 (padrão e resiliência), candidata − corpo inerte no mesmo slot, média dos 3 slots, pontos ±IC95%: padrão Tam's Resistance +0,49 ±0,47, Rewrite +0,19 ±0,20, Avatar −0,92 ±0,34, Mentor −1,14 ±0,30, Jace Reality Sculptor −1,47 ±0,30; resiliência +0,05 ±0,27, +0,03 ±0,13, −0,79 ±0,23, −0,72 ±0,19, −0,01 ±0,18. **Calibração antes de ler o número (a regra nova de `goldfish-sim-card-rules.md`):** as 10 fontes que ele JÁ joga, medidas do mesmo jeito (N = 2.000), dão soma negativa em 8 de 10 (de −3,60 ±1,28 a −0,60 ±0,50), então a soma mede o mana e o turno que a carta gasta, não o valor do motor de Jace. A ficha de Jace até o T4 sobe +5,47 (Tam's Resistance) e +4,39 pontos (Avatar) e isso não chega aos desfechos; o X da Tam (métrica escolhida DEPOIS de ver a soma) não sobe de forma material (maior efeito +3,3 ativações extras da Tam a cada 100 partidas). Controle de corte −4,07 a −6,22: o método detecta troca ruim. **Spellbook:** 0 combos somem, 0 aparecem e 0 "quase" novos em 45 trocas e 15 cartas como 100ª (controles positivo e de corte passaram, 0 nomes não reconhecidos), mas **não informativo** para as cartas de FRA (14 de 15 sem variante); **o Avatar of Burgeoning Echoes tem 12 variantes** (Way of the Paradox, já na lista, + Heart of Kiran + um bounce land; infinitos de landfall, lifegain e surveil), com Heart of Kiran e o bounce land fora da lista; o simulador não o executa e não medi. Defeitos meus corrigidos no meio do caminho (todos de TEXTO, nenhum de motor): um rascunho dizia que a Tam's Resistance era o "único candidato com soma ≥ 0 nos dois modos" e que seu Empower era "o único acima do ruído" (a Rewrite Regrets também fica ≥ 0, +0,19 / +0,03, mas por ser quase inerte em 12 turnos; o Way of the Mentor também tem Empower acima do ruído, +0,45 / +0,26), e as rulings do Avatar e da Cryomancer foram reconferidas DEPOIS do código da parte 3 (reincidência da Regra #3; o `mtime` prova que existiam antes, não que li antes). Validação do simulador vivo (`ca62de8d2e83977d…`): smoke 99 cartas, 0 desconhecidas/duplicadas, 57 linhas sem exceção; bit-identidade 20.000 × 2 modos, chaves ligadas e desligadas × snapshot ANTES, 0 partidas diferentes nos 4 casos; regressão 20.000 × 2 modos × 2 configurações (lista atual) e 5.000 × 27 configurações × 3 modos (candidatas), 0 exceções; determinismo 3 `PYTHONHASHSEED` × 1.500 sementes × 2 modos em 3 configurações, 0 sementes divergentes (**sem controle positivo nesta rodada**); 40 testes dirigidos dentro de 342, 0 falhas; reprodução das 25 tabelas dos brutos, `xz -t` e `SHA256SUMS`: 982 conferências ok, 0 falhas na 2ª execução (a 1ª teve 1 falha, o `SHA256SUMS` provisório contra uma edição minha durante a execução; as duas arquivadas; o script não re-executa simulações nem testes). **Escopo declarado (Regra #7):** os `audit_*` de `varredura-2026-10-05` não foram reexecutados; determinismo só nos 2 modos e em 8 das 14 candidatas; 9 das 14 só em N = 2.000; Theorist's Proxy sem Flash e com `proxy_activations` = 0 no padrão (causa não investigada); sem estado de oponente real nem valor de longo prazo da ficha; IC95% sem correção para comparações múltiplas; os outros 19 simuladores não foram tocados. Arquivo: `tam-the-possibility-wubrg/resultados-ab/2026-12-18-mais-uma-fonte-de-empower-jace/LEIAME.md`.
- **Tam, Avatar of Burgeoning Echoes (2026-12-27), pedido *"Avalie a adição de um avatar of burgeoning echoes no deck da tam."* (sem slot; nenhuma carta trocada, nenhum Bracket mudou, decisão dele):** veredito **"o simulador não mostra ganho nem perda material"**, não "a carta não vale a pena" (confiança moderada a baixa). Os 8 slots de corte (3 da rodada de 2026-12-18 reaproveitados com os brutos dela, 5 novos por menor inclusão no EDHREC fora peça de combo), a métrica `soma` e o controle de corte (Birds) são **escolha MINHA**; A/B pareado N = 10.000 nos dois modos, soma da troca real de −0,79 ±0,58 a +1,71 ±0,57 (padrão, média +0,48) e de −0,62 ±0,34 a +0,45 ±0,36 (resiliência, média −0,12), ordenada por MAGNITUDE; o texto do Avatar contra um corpo inerte é negativo em todos os slots e modos (comandante até o T3: mulligan ≈ −0,12 ponto + sequência de terreno virado, política minha; **"Tam primeiro" não medido**); o `[−10]` resolve em 1,1 a 1,8% das partidas; Spellbook 0 combos somem ou aparecem (104 nomes, 0 não reconhecidos, controles ok); EDHREC 18,1%. **O simulador não foi alterado** (342 testes ok; bateria da Regra #10 não reexecutada, declarado). **Limite achado ao ler o código do landfall:** o landfall dispara em todo ponto de entrada de terreno, mas o simulador **nunca pisca terreno de propósito** para disparar o Avatar (Oath of Teferi, Aminatou −1: `blink_value` de terreno = 0); linha real deliberada não modelada, frequência não medida. Reprodução dos brutos: 110 conferências ok, 0 falhas. Arquivo: `tam-the-possibility-wubrg/resultados-ab/2026-12-27-avatar-of-burgeoning-echoes/LEIAME.md`.
- Verificação que dá vazio/zero é vácua (conferir que o número é > 0); a tabela publicada tem que ser função só do bruto arquivado; resultado de bateria longa se confere por `Traceback` no log, não pelo `rc`. **Variante de A/B que não difere das outras também é vácua:** cada variante `sensibilidade` lista as chaves todas (o padrão do arquivo é ligado).
- Comitar e enviar cada deck assim que a verificação fecha (o contêiner pode reiniciar no meio da rodada); não editar o simulador enquanto a verificação completa re-simula o arquivo vivo.

## 22. A consulta a estas regras é IMPOSTA por hook do Claude Code (`.claude/hooks/`), não só pedida; quando o hook negar, ler e repetir, nunca contornar

Cobranças literais do usuário (2026-12-11), ao analisar o goldfish manual #7 da Tam (eu analisei o log antes de ler as regras e dei o Undergrowth Stadium como terreno que entra virado, o que é errado numa partida típica de Commander com 3 oponentes): *"Não é para vc analisar o que eu mando sem ler as regras e segui-las!"* e *"Do que adianta nós criarmos regras se vc não as segue?"*. Ao ser oferecido o hook: *"Quero o hook que obrigue a consultar as regras sempre sim!"*. A Regra 11 já mandava ler antes de agir; escrever a regra não bastou, então a consulta passa a ser imposta pela harness.

- **O que existe:** `.claude/settings.json` registra três hooks que chamam `.claude/hooks/rules_gate.py`: `UserPromptSubmit` (injeta lembrete e índice das regras, extraído dos arquivos na hora), `PreToolUse` (**nega** qualquer ferramenta até `references/user-standing-rules.md` ter sido lido **inteiro** com `Read` na janela atual; se o turno mexe em simulador, também `references/goldfish-sim-card-rules.md`) e `Stop` (**bloqueia** o fim do turno sem a leitura). Janela padrão: desde o último prompt real do usuário ou a última compactação de contexto (compactar apaga as regras do contexto, então a leitura anterior deixa de valer). Texto completo, modos, custo e limites: `.claude/hooks/LEIAME.md`; saída dos testes: `.claude/hooks/TESTES-SAIDA.txt`.
- **Quando o hook negar:** ler a(s) lista(s) INTEIRA(s) com `Read` (em partes com `offset`/`limit` se não couber; trecho, `grep` e `cat` por Bash não contam) e repetir a ferramenta. **Não contornar** (nem lendo por `cat`, nem desligando o modo, nem editando o hook para liberar) sem pedido explícito do usuário: contornar seria o mesmo erro que o hook existe para evitar.
- **O hook garante CONSULTA, não APLICAÇÃO** (Regra #7): depois de ler, conferir quais regras valem para o pedido (oráculo/cache e rulings ao vivo, documentação do deck, arquivar resultados, perguntar dúvidas antes de compilar goldfish manual, nunca escrever "completo"). Turno só de texto só é pego pelo `Stop`, depois da resposta escrita; subagentes não são checados; depois de 12 negativas (PreToolUse) ou 2 bloqueios (Stop) por turno o hook libera, de propósito, com aviso visível; as outras consultas obrigatórias (cache de oráculo, `rules-cache`, Spellbook, arquivo de resultados) não são impostas por ele.
- **Custo (estimativa por bytes):** ≈ 20 mil tokens por leitura de `user-standing-rules.md` e ≈ 13 mil de `goldfish-sim-card-rules.md`, pagos a cada prompt em `per_turn` e de novo depois de cada compactação. O usuário pode trocar para `per_context` ou desligar (`.claude/hooks/rules-gate.mode`, variável `MTG_RULES_HOOK_MODE` ou `/hooks`); isso é decisão dele.
- **Alterou o hook** (`rules_gate.py`, `settings.json`)? Rodar `python3 -I .claude/hooks/test_rules_gate.py` e `python3 -I .claude/hooks/teste_mutacao.py` (todas as mutações têm de ser pegas), arquivar a saída em `TESTES-SAIDA.txt` e sincronizar a skill (Regra 20). O `.gitignore` versiona `.claude/settings.json` e `.claude/hooks/` e ignora o estado (`.claude/hooks/.state/`) e o resto de `.claude/`.

## 23. Terreno do T1 no simulador do Tam: o que entra virado vem primeiro; o desvirado só passa na frente por uma magia importante do T1

Citação literal do usuário (2026-12-11), resposta à pergunta 2 do relatório do goldfish manual #7 da Tam ("corrigir a política de terreno T1–T2?"): *"Quero que o terreno no T1 seja sempre tapped a não ser que não haja deste tipo (triomas, etc), no simulador. Se houver um terreno que entra desvirado e uma magia importante para o T1 (ex: Esper Sentinel, Authority of the consuls, etc), isso tb é prioridade. Caso contrario, sempre jogue um terreno virado no T1 para permitir jogar cartas melhores no T2 (especialmente geradores de mana, sejam criartuas, artefatos ou o que for!)."*

- **A regra (valendo para o simulador do Tam; chaves em `tam_goldfish_v1.py`, padrão ligadas):** no T1, jogar o terreno que entra virado (triome, The World Tree) quando há um na mão; se não há, o que vier da pontuação de sempre. **Exceção (prioridade):** um terreno desvirado da mão que torna castável uma **magia importante** do T1. Chaves `T1_TAPPED_LAND_FIRST`, `T1_IMPORTANT_SPELLS` (os dois nomes que ele deu), `T1_MANA_GENERATORS_IMPORTANT`, `T1_ALL_ONE_DROPS_IMPORTANT` (sensibilidade), `UNTAPPED_ENABLING_PICK` e `FETCH_TARGET_AS_LAND`. **A fetch conta como o terreno que ela de fato busca** (`FETCH_TARGET_AS_LAND`): uma fetch cujo alvo é um triome entra "virada" para a regra, e uma fetch cujo alvo entra desvirado não passa na frente de um terreno virado. Sem isso (lote 1, superado) 108 de 138 ocasiões perdidas em 2.000 partidas eram uma fetch buscando triome enquanto um terreno desvirado da mão liberava uma magia; só a medição descritiva do replay do manual #7 mostrou, os testes e o A/B do lote 1 não.
- **O que é "importante" foi decisão MINHA, declarada, não dele:** além dos dois nomes dele (que **não estão na lista do Tam**), contam como importantes os geradores de mana de MV ≤ 1 (Birds of Paradise, Noble e Ignoble Hierarch, Sol Ring), porque o objetivo declarado é o T2 forte com geradores de mana e um gerador conjurado no T1 é isso. A variante `T1_sem_geradores` mede a leitura contrária; o número está no `LEIAME` da pasta de resultados. **Se ele disser que não, é só desligar a chave.**
- **Conserto associado (`UNTAPPED_ENABLING_PICK`):** o fallback antigo por `land_play_score` podia escolher o virado quando um desvirado da mão liberava magia (manual #7 T2: Spara's virado em vez do Undergrowth Stadium, e o Bloom Tender não saía). Sem isso a regra do T1 não entrega o T2 que ele descreve; é por chave e mede-se à parte (`so_T1` × `so_T2`).
- **Escopo declarado (Regra #7): só o Tam.** Os outros 19 simuladores NÃO foram alterados nem medidos; ele só falou "no simulador" no contexto do Tam. Se ele pedir para estender, é a Regra #10 de novo por simulador (chave, bit-identidade 20.000 × 2, regressão, A/B pareado, teste dirigido, determinismo).
- **Números, validação e o que NÃO foi coberto:** `tam-the-possibility-wubrg/resultados-ab/2026-12-11-politica-terreno-t1/LEIAME.md` e Regra #10 do `CLAUDE.md`, classe (r). Resumo (A/B pareado, N = 10.000, os dois modos, IC95%): comandante até o T2 **12,76% → 17,85% (+5,09 ±0,43 pontos)**, sem partida perdida até o T2; até o T3 −0,15 ±0,28 (não significativo; a escolha-que-libera sozinha custa −1,32 ±0,26 e a regra do T1 sozinha dá +0,53 ±0,21); planeswalkers até o T3 +0,045 e até o T4 +0,067 por partida (modo padrão); 21,7% das partidas mudam de jogo. Contar os geradores de mana como "importante" (minha decisão) vale +9,5 ±0,6 pontos de comandante até o T2 sobre a leitura contrária. **Validado só no Tam:** os outros 19 simuladores NÃO foram alterados nem medidos (pergunta em aberto para ele: estender?).

## 24. Game Changers e Brackets: a lista VIGENTE é a oficial da Wizards de 2026-12-14 (59 cartas); Scryfall e Spellbook atrasam, e a flag do cache segue a Wizards

Pedido literal do usuário (2026-12-14): *"Houve uma mudança oficial na lista de Game Changers na data de hoje em relação ao Commander. Procura essa lista atualizada no site da Wizards e atualiza na sua skill aí e nos bancos de dados todos, e precisa que se revise todos os decks para garantir que eles continuam nas mesmas categorias."*

- **Fonte e conteúdo:** Wizards of the Coast, *Commander Brackets Beta Update – December 14, 2026* (Gavin Verhey, Commander Format Panel) e *Commander Banned and Restricted Announcement – December 14, 2026*. Texto, HTML e PDF arquivados em `game-changers/2026-12-14-atualizacao-oficial/dados/`; lista, categorias, Brackets e banlist vigentes em **`game-changers/LISTA-VIGENTE.md`** (cópia na skill: `references/game-changers-brackets.md`), gerados por `orquestracao/gera_lista_vigente.py`. Game Changers **53 → 59**: entram Griselbrand, Sylvan Primordial (as duas desbanidas no mesmo dia), Entomb, Demonic Consultation, Tainted Pact, Displacer Kitten, Mana Drain, Mox Opal, Mox Amber e Gemstone Caverns; saem Biorhythm, Coalition Victory, Consecrated Sphinx e Panoptic Mirror. Há categorias oficiais (Disruption 17, Tutors 15, Resource Advantage 11, **Permanent Fast Mana 12**, Combo Pieces 4); Sol Ring fica de fora da Permanent Fast Mana de propósito.
- **Brackets novos (a escala antiga 1 Exhibition, 2 Core, 3 Upgraded, 4 Optimized, 5 cEDH não vale mais; os antigos 4 e 5 viraram o novo 5):** 1 Exhibition, 2 Battlecruiser (nenhum Game Changer), 3 **Clash** (até 3 Game Changers, **nenhum de Permanent Fast Mana**), 4 **High-Power** (até 6, **até 3 de Permanent Fast Mana**, combos e turnos extras liberados), 5 **Unlimited**. Nos Brackets 1–3: sem combo de 2 cartas pretendido (**a cláusula "antes do turno 6" acabou**), sem mass land denial, sem intenção de mais de um turno extra (heurística: no máximo uma carta de turno extra por deck). Bracket é descrição de expectativas, não lista de regras.
- **Scryfall (`is:gamechanger`) e a flag do Commander Spellbook estavam na lista ANTIGA de 53 cartas em 2026-12-14** (conferido: `resumos/scryfall_vs_oficial.txt`; 47 de 47 decks com a flag do Spellbook igual à lista antiga) e Griselbrand/Sylvan Primordial ainda `banned` no Scryfall. **O anúncio é a fonte.** No `scryfall-cache/oracle-cache.json` a flag `game_changer` (True nas 59, False nas demais) e os campos `game_changer_categoria` e `game_changer_fonte` seguem a Wizards (`orquestracao/aplica_no_cache.py`), e as duas cartas desbanidas têm `legalities.commander = legal` com `legalities_nota`. **Reconferir** nos check-ins oficiais anunciados (**8 mar, 21 jun, 4 out e 13 dez de 2027**) e sempre que o usuário disser que houve mudança: baixar o anúncio, comparar com o Scryfall e só então atualizar o cache (rodar `parse_lista.py` e `aplica_no_cache.py`, e arquivar a rodada nova).
- **Como aplicar a um deck:** critérios duros por script contra a lista vigente (nº de Game Changers, Permanent Fast Mana, mass land denial lido à mão, turno extra PRÓPRIO) e critérios de intenção como SINAL (combo de 2 cartas pelo Spellbook com a lista atual, nomes resolvidos antes, controle positivo e de corte; 2+ turnos extras). Quem decide Bracket é o usuário: **nunca trocar carta nem mudar o Bracket declarado por conta própria**.
- **Efeito na Regra 7 (combo × turno):** o cálculo de probabilidade/turno continua sendo feito e registrado, mas **deixou de decidir o Bracket 1–3**: um combo de 2 cartas que o deck foi montado para fazer barra esses Brackets mesmo que a chance de montá-lo até o T6 seja pequena. Os Brackets declarados em `auditoria.md`/`lista.md`/`goldfish-log.md` de 19 decks foram escritos na escala antiga, vários com base na cláusula do turno 6 (Edgar, Prismatic Bridge, Tam, Mothman, Ur-Dragon); a revisão de 2026-12-14 não mudou nenhum.
- **Revisão dos 47 decks (2026-12-14):** `game-changers/2026-12-14-atualizacao-oficial/resumos/revisao_decks.md` e `<deck>/resultados-ab/2026-12-14-bracket/LEIAME.md`. Resultado pelo critério duro: **5 mantêm o Bracket declarado** (Beorn, Captain Storm, Kutzil, Maralen, Vihaan), **7 mudam** (Hei Bai, Prismatic Bridge, Tom Bombadil, Toph, Ulalek, Ur-Dragon do 3 para o 4 e Nekusar do 4 para o 5) e **7 dependem de intenção** (combo de 2 cartas num deck declarado 1–3: Azula, Edgar, Megatron, Rat King, Tam, Thranduil, Mothman); os outros 28 não têm Bracket declarado. **Escopo NÃO verificado (Regra #7):** intenção (combo e turno extra), a experiência que cada deck cria, combos de 2 cartas só como o Spellbook os lista, simuladores não reexecutados (nenhuma carta mudou), regex de turno extra e de mass land denial é triagem com leitura à mão só dos acertos, e a página do formato da Wizards (`magic.wizards.com/en/formats/commander`) ainda usava os nomes antigos de Bracket em 2026-12-14 (conferido no HTML arquivado; essa página não lista as cartas, então não conferi a lista de Game Changers nela).
- **A banlist digitada à mão que estava em `commander-rules.md` estava errada** (13 nomes não banidos, 47 banidos ausentes); passou a ser gerada de `game-changers/lista-vigente.json` (Scryfall `banned:commander` menos as desbanidas). Comparação: `resumos/banlist_antiga_vs_vigente.txt`.

---

<!-- Adicionar novas regras permanentes abaixo conforme o usuário as
     estabelecer explicitamente. Cada entrada deve citar a frase literal
     do usuário quando possível, pra não perder o contexto original. -->
