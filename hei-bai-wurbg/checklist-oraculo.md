# Checklist cláusula-a-cláusula — Hei Bai, Forest Guardian

## Fetchlands reais (varredura de 2026-10-05) — 2026-10-05

**Origem:** erros achados nas rodadas do Vihaan e do Megatron (mulligan que devolvia cartas ao fundo por sorteio; ordem upkeep × draw; imposto de comandante; jogada de terreno que entra virado) varridos neste simulador, por leitura do código (`grep` + leitura da função) e por teste dirigido/instrumentação em runtime.

| cláusula / conceito | situação |
|---|---|
| Fetchland: sacrifício + 1 de vida + busca por subtipo + thinning | 🐛 corrigido: `crack_fetch`, atrás de `FETCH_LANDS_ENABLED` |
| "then shuffle" da fetch | 📊 não modelado (a biblioteca já é uma permutação aleatória e nada põe carta no topo antes do terreno) |
| Terreno buscado entra virado quando o oráculo manda (Indatha/Ketria Triome) | ✅ contado em `tapped_lands_this_turn` |


**Regra permanente aplicada:** a correção entra atrás de chave; com ela desligada o simulador é bit-idêntico ao anterior (20.000 × 2 modos). Dados e reprodução: `resultados-ab/2026-10-05-fetchlands-reais/LEIAME.md`.

---

## Terreno virado primeiro em T1/T2 (varredura de 2026-10-05) — 2026-10-05

**Origem:** erros achados nas rodadas do Vihaan e do Megatron (mulligan que devolvia cartas ao fundo por sorteio; ordem upkeep × draw; imposto de comandante; jogada de terreno que entra virado) varridos neste simulador, por leitura do código (`grep` + leitura da função) e por teste dirigido/instrumentação em runtime.

| cláusula / conceito | situação |
|---|---|
| Terreno que entra virado jogado primeiro em T1/T2 quando não custa jogada | 🐛 corrigido: `tapped_first_pick` + ensaio a seco, atrás de `TAPPED_LAND_FIRST_ENABLED` |
| Fetchlands (8 no deck) | 🐛 corrigido na onda 4 (mesma data, seção "Fetchlands reais" acima): sacrifício, 1 de vida, busca por subtipo, thinning |


**Regra permanente aplicada:** a correção entra atrás de chave; com ela desligada o simulador é bit-idêntico ao anterior (20.000 × 2 modos). Dados e reprodução: `resultados-ab/2026-10-05-terreno-virado-primeiro/LEIAME.md`.

---

## Mulligan com escolha do fundo + imposto de comandante + ordem de set determinística (varredura de 2026-10-05) — 2026-10-05

**Origem:** erros achados nas rodadas do Vihaan e do Megatron (mulligan que devolvia cartas ao fundo por sorteio; ordem upkeep × draw; imposto de comandante; jogada de terreno que entra virado) varridos neste simulador, por leitura do código (`grep` + leitura da função) e por teste dirigido/instrumentação em runtime.

| cláusula / conceito | situação |
|---|---|
| London Mulligan, CR 103.5 (escolher as cartas do fundo) | 🐛 corrigido: `choose_bottom`, atrás de `MULLIGAN_SMART_BOTTOM_ENABLED` |
| 1º mulligan grátis em multiplayer, CR 103.5c | ✅ já estava (`penalty = max(0, mulls - 1)`) |
| Imposto de comandante, CR 903.8 | 🐛 corrigido: `commander_cast_count` + `effective_cost`, atrás de `COMMANDER_TAX_ENABLED` (conta cast anulado) |
| Determinismo entre processos (`set` de str iterado em ordem de hash) | 🐛 corrigido: `DETERMINISTIC_SET_ORDER_ENABLED` (laço de reações de Shrine) |
| Upkeep antes do draw (CR 503/504) | ✅ já estava: `play_turn` chama `upkeep_step` antes de comprar |
| Ordem de terrenos / entrada virada (T1/T2); fetchlands (8 no deck) | não tratado nesta seção |

**Regra permanente aplicada:** a correção entra atrás de chave; com ela desligada o simulador é bit-idêntico ao anterior (20.000 × 2 modos). Dados e reprodução: `resultados-ab/2026-10-05-mulligan-e-ordem-das-fases/LEIAME.md`.

---

## CR 903.9a: comandante passa pelo cemitério de verdade antes da zona de comando — 2026-09-21

**Gatilho:** mesmo achado do usuário aplicado a todos os 9 decks desta
sessão, depois de eu documentar em TODOS eles que "o comandante nunca
dispara gatilho de morte": *"O comandante não morre e ao invés de ir
pro cemitério, pode ser movido de volta a zona de comando? Pq até onde
sei, comandantes podem ser mortos sim! Confere essa regra com muita
calma e atenção!"* Raciocínio completo da regra em
`megatron-tyrant-mardu/checklist-oraculo.md` (CR 903.9a é ação baseada
em estado — CR 704 — não substituição; texto oficial cacheado em
`rules-cache/comprehensive-rules.txt`, Regra 18 de
`references/user-standing-rules.md`).

**Achado específico deste deck:** `remove_permanent()` desviava o
comandante direto pra zona de comando, pulando o cemitério
inteiramente. Este deck tem **0 cartas com gatilho "whenever ~
dies"/"creature put into graveyard" compartilhado** (grep confirmado) —
a única carta com "when ~ dies" é o próprio Enduring Vitality, e ela
reage a SI MESMA morrendo (excecão dinâmica real do oráculo, "return it
to the battlefield... as an enchantment"), nunca ao comandante. Cuidado
extra na correção: a ordem dos `if` em `remove_permanent()` importa —
o check do comandante teve que ficar ANTES do check do Enduring
Vitality (já estava assim, preservado), senão um nome igual por
coincidência quebraria a lógica; confirmado com teste dirigido que a
exceção do Enduring Vitality continua 100% intacta depois do fix.

**Corrigido mesmo assim** por consistência estrutural (Regra #1 do
`CLAUDE.md`): o comandante agora entra no cemitério de verdade via
`put_into_graveyard()`, e só DEPOIS é removido de lá pra representar a
escolha do dono de movê-lo pra zona de comando.

**Validação:** compilação OK. Bit-identidade em modo padrão
(`simulate_one`, 3000 seeds, seed_base 9100000) contra o commit
anterior: **0/3000 mismatches** (ambos os call sites de
`remove_permanent` — `try_smart_opponent_wipe`/`try_smart_opponent_
removal` — só disparam com `interaction_rng` ativo). Regressão de
20.000 partidas em modo de resiliência (seed_base 9500000): 0
exceções, 0/20000 partidas com o comandante preso no cemitério. 3
testes dirigidos: (1) comandante removido → `commander_in_play=False`,
fora do campo, não preso no cemitério; (2) permanente comum vai pro
cemitério e fica lá; (3) Enduring Vitality ainda volta corretamente
pro campo como enchantment puro na 1ª morte (excecão intacta, não
afetada pelo fix do comandante).

**Resultado:** correção estrutural sem impacto numérico observável
nesta lista atual (0 cartas reagem à morte do comandante), mas fecha o
gap de consistência com CR 903.9a.

## Modo de resiliência ganha wipe de artefato e wipe de encantamento — 2026-09-20

**Gatilho:** "Temos que incluir remoções de artefatos e encantamentos
tb: Vandalblast, Farewell, Austere Command, etc…" Raciocínio completo
em `megatron-tyrant-mardu/checklist-oraculo.md`.

**Achado real específico deste deck:** o Enduring Vitality tem uma
exceção dinâmica real (`state.enduring_vitality_enchantment_only`) que
já fazia `try_smart_opponent_wipe` tratá-lo como NÃO-criatura quando
voltou só como encantamento. Extraído `is_creature_now(state, name)`
(mesma exceção, reusável) pra que `wiped_this_round` continue correto
quando um wipe de encantamento o destrói nesse estado — ele é
encantamento de verdade (`is_enchantment_card` já inclui
"enchantment_creature"), mas não conta como perda de poder de ataque
se já não era criatura no momento.

**Implementado (1ª versão, SUPERSEDIDA no mesmo dia):** inicialmente 2
funções novas com rolagens INDEPENDENTES (`ARTIFACT_WIPE_CHANCE_FACTOR
= 0.2`, `ENCHANTMENT_WIPE_CHANCE_FACTOR = 0.15`) somadas ao wipe de
criatura já existente.

### Correção de design: unificado num único roll + escolha ponderada — 2026-09-20

**Gatilho:** mesma correção do usuário aplicada primeiro no Megatron —
*"Obviamente tem que ter uma alternância de remoções, aleatória, até pq
wipes de criaturas são muito mais comuns que remoção de artefatos e
encantamentos"*. Raciocínio completo em
`megatron-tyrant-mardu/checklist-oraculo.md`.

**Implementado (final):** `try_smart_opponent_wipe()` único — 1 rolagem
"algum wipe acontece" (`chance = interaction_chance() *
TOTAL_WIPE_CHANCE_FACTOR`, soma dos 3 pesos = 0.75) seguida de escolha
ponderada de 1 TIPO só (`WIPE_TYPE_WEIGHTS = {"creature": 0.4,
"artifact": 0.2, "enchantment": 0.15}`), restrita aos tipos com alvo
legal em campo. Este deck roda vários encantamentos reais, incluindo
enchantment creatures, então a categoria de encantamento é
particularmente relevante aqui. Hei Bai nunca é artefato nem
encantamento (Legendary Creature — Bear Spirit, confirmado via
Scryfall).

`is_creature_now(state, name)` (exceção dinâmica real do Enduring
Vitality — `state.enduring_vitality_enchantment_only`) preservada
dentro da função unificada, tanto pros candidatos de criatura quanto
pro cálculo de `wiped_this_round` quando um wipe de outro tipo também
derruba uma enchantment creature de verdade (`is_enchantment_card` já
inclui "enchantment_creature").

**Validação:** modo padrão 100% bit-idêntico ao commit `8b84daf` (2.000
seeds) + regressão de 20.000 partidas em modo resiliência, 0 exceções +
testes dirigidos (no máximo 1 tipo por chamada; distribuição ponderada
correta; `is_creature_now` continua respeitando a exceção do Enduring
Vitality dentro da função unificada).

**Resultado (A/B 2000 jogos mesma seed_base, design unificado final):**
% de jogos com pelo menos 1 wipe de qualquer tipo sobe de 53,8% pra
75,2% (antes = commit `8b84daf`, só wipe de criatura). Avg wipes totais
por jogo: 0,687 → 1,238. 13,1% dos jogos "depois" sofrem pelo menos 1
artifact wipe, 29,5% pelo menos 1 enchantment wipe (a categoria mais
relevante deste deck em particular, como esperado).

## Bug de design: modelo assumia 100% da mesa mirando em mim, todo turno, de todo oponente — 2026-09-20

**Gatilho:** mesmo achado do usuário aplicado ao Megatron primeiro —
*"se sempre for 3 contra 1, aí não consigo fazer nada, nunca!"* —
medição real mostrou 88,4% das rodadas com pelo menos 1 evento de
interação contra mim, o pior dos 3 decks. Raciocínio completo e opções
levantadas em `megatron-tyrant-mardu/checklist-oraculo.md`.

**Corrigido:** mesmo padrão do Megatron/Ur-Dragon —
`OPPONENT_ATTENTION_CHANCE = 1/NUM_OPPONENTS`, gate rolado no início de
`try_smart_opponent_turn()` antes de qualquer categoria.

**Validação:** modo padrão 100% bit-idêntico ao HEAD anterior (5.000
seeds) + regressão de 20.000 partidas no modo resiliência, 0 exceções.

**Resultado (A/B mesma seed, 2000 jogos):**

| Métrica | Antes do gate | Depois do gate |
|---|---|---|
| Rodadas com zero interação | 11,6% | 50,1% |
| Avg ataques de oponente sofridos | 4,01 | 1,47 |
| Avg vida final | 33,69 | 37,67 |

## Bug real de orquestração de turno (2ª rodada): wipe é simétrico pra mesa inteira — 2026-09-20

**Gatilho:** mesmo achado do usuário aplicado ao Megatron primeiro —
*"se jogador A faz wipe, jogador C não tem como atacar até voltar ao
turno do jogador A, a não ser no caso de haste!"* — a correção anterior
só tornava wipe/ataque mutuamente exclusivos no MESMO turno do wiper.
Raciocínio e validação completos em
`megatron-tyrant-mardu/checklist-oraculo.md`.

**Corrigido:** mesmo padrão do Megatron/Ur-Dragon —
`state.wiped_this_round` (setado por `try_smart_opponent_wipe`,
resetado 1x por rodada), `try_smart_opponent_attack()` reduz a própria
chance pra `POST_WIPE_ATTACK_HASTE_FACTOR = 0.15` quando o flag está
ligado. Gate manual antigo removido de `try_smart_opponent_turn()`.

**Validação:** modo padrão confirmado 100% bit-idêntico ao HEAD anterior
(5.000 seeds) + regressão de 20.000 partidas no modo resiliência, 0
exceções.

**Resultado (A/B mesma seed, 2000 jogos):**

| Métrica | Antes (wipe só bloqueia o próprio turno) | Depois (wipe suprime a rodada inteira) |
|---|---|---|
| Avg board wipes sofridos | 1,579 | 1,573 |
| Avg ataques de oponente sofridos | 4,009 | 3,753 |
| Avg vida final | 33,69 | 34,11 |

## Bug real de orquestração de turno: wipe e ataque no mesmo turno de oponente — 2026-09-20

**Gatilho:** mesmo achado do usuário aplicado ao Megatron primeiro —
board wipe é sorcery (main phase de UM oponente), ataque vem de
criatura em campo DAQUELE MESMO oponente. Se o wipe for simétrico, ele
não ataca no mesmo turno. Regra #6 do CLAUDE.md. Raciocínio e
validação completos em `megatron-tyrant-mardu/checklist-oraculo.md`.

**Corrigido:** `try_smart_opponent_turn()` simula o turno de 1 oponente
por vez (`NUM_OPPONENTS = 3` por rodada, nova constante, mesma
convenção do Megatron/Ur-Dragon), wipe e ataque mutuamente exclusivos
dentro do MESMO turno de oponente.

**Validação:** teste dirigido (2000 seeds, exclusão mútua 100%) +
regressão de 20.000 partidas, 0 exceções + modo padrão intocado.

**Resultado (batch 2000 jogos mesma seed):**

| Métrica | Modelo antigo (1 rolagem/rodada) | Modelo novo (3 turnos/rodada) |
|---|---|---|
| Avg board wipes sofridos | 0,74 | 1,59 |
| Graveyard wipe sofrido (partidas) | 48,8% | 79,6% |
| Avg remoções inteligentes sofridas | 0,99 | 1,46 |
| Avg dano proxy total | 37,72 | 3,14 |

Queda AINDA mais acentuada que o Ur-Dragon (37,72→3,14, ~8% do valor
anterior) — Elesh Norn/Sanctum of All multiplicam praticamente todo o
board, e com board wipe agora disparando em quase 80% das partidas (em
vez de ~49%), o motor "que se realimenta" raramente sobrevive intacto
até o fim.

## Modo de resiliência portado do Megatron/Ur-Dragon (6 categorias + counterspell) — 2026-09-20

**Gatilho:** usuário pediu pra implementar mesmo assim, depois de eu
usar este deck como piloto pra avaliar esforço (achado que ele tem 2
lacunas estruturais sérias: sem `sacrifice()`/remoção central, sem
combate/P-T modelado nenhum). Pedido: mesmo comparativo antes/depois
que o Ur-Dragon.

**Achado real MAIS IMPORTANTE desta rodada:** o próprio docstring do
arquivo (linhas ~187-193) já documentava **Enduring Vitality** ("When
~ dies, if it was a creature, return it to the battlefield... It's an
enchantment") como fora de escopo — mas especificamente PORQUE "este
simulador não mata criaturas nomeadas... essa cláusula nunca teria
janela real pra disparar". Ao implementar wipe/remoção pela 1ª vez
neste arquivo, essa janela passa a existir de verdade — se eu não
tratasse isso, teria reintroduzido exatamente o gap que a nota dizia
ser estruturalmente impossível. Confirmei o oráculo real via Scryfall
antes de implementar (Regra #1): *"When Enduring Vitality dies, if it
was a creature, return it to the battlefield under its owner's
control. It's an enchantment. (It's not a creature.)"*

`remove_permanent()` trata isso: na primeira morte como criatura, ela
NUNCA vai pro cemitério — volta direto pro campo como enchantment puro
(`state.enduring_vitality_enchantment_only`). E `try_smart_opponent_
wipe()` precisa saber que, uma vez flagada, ela **não é mais alvo
legal de "destroy all creatures"**, mesmo `is_creature_card()` (lookup
estático no `CARD_DB`) dizendo que sim — mesmo padrão do Megatron-
Vehicle/Living-Metal (Regra #3 do CLAUDE.md: conceito compartilhado
errado pra um subconjunto de quem o lê, porque é um efeito contínuo
que muda o tipo, não o tipo impresso na carta).

**Outras diferenças estruturais reais vs. Megatron/Ur-Dragon:**
- Sem `power`/`toughness` rastreado em NENHUMA criatura (`Card` só tem
  `mv`/`ctype`/`tags`) — ataque de oponente aqui NUNCA é bloqueado,
  mesma limitação do Ur-Dragon, mais extrema (nem o combate do PRÓPRIO
  jogador existe neste arquivo).
- Sem taxa de comandante nenhuma (diferente do Megatron/Ur-Dragon) —
  counterspell mais simples de portar, sem bookkeeping de taxa.
- Alvo do graveyard snipe usa o MESMO critério que `do_life_origin_
  reanimate()`/`do_hall_of_heliods_generosity()` já usam (maior MV
  entre ENCANTAMENTO no cemitério) — recursão real deste deck é de
  encantamento, não de artefato/Dragão.
- `INTERACTION_ENGINE_PRIORITY` curada a partir do `auditoria.md` real
  (seção 2, "motor que se realimenta"): Sanctum of All (dobra Shrine
  com 6+ em campo + tutor, multiplicador central), Elesh Norn (dobra
  ETB incondicional), Sythis/Sanctum Weaver (draw/mana), shrines de
  draw/drain recorrentes, Go-Shintai of Life's Origin, Displacer
  Kitten.

**Validação:** 6 testes unitários dirigidos (gating; **Enduring
Vitality retorna como enchantment ao morrer, nunca vai pro cemitério**;
**2º wipe confirma que ela fica IMUNE uma vez flagada não-criatura**;
removal mira prioridade correta; graveyard snipe mira maior MV
encantamento; counterspell sem taxa) + 5.000 seeds de equivalência
bit-a-bit do modo padrão (0 diferenças) + smoke test + regressão de
20.000 partidas em CADA modo, 0 exceções nos dois.

**Resultado (A/B 2000 jogos mesma seed):**

| Métrica | Padrão | Resiliência |
|---|---|---|
| Turno médio de conjuração (resolveu) | 3,60 | 3,68 |
| Nunca resolveu em 8 turnos | 0,9% | 0,9% |
| Avg dano proxy total | 231,65 | 37,72 (16% do original) |
| Avg drain proxy total | 33,61 | 6,89 |
| Avg dobras via Elesh Norn | 80,93 | 11,05 |
| Avg tokens criados | 53,84 | 14,20 |
| Avg board wipes sofridos | — | 0,74 (11,43 criaturas perdidas quando dispara) |
| Graveyard wipe sofrido (partidas) | — | 48,8% |
| Avg remoções inteligentes sofridas | — | 0,99 |
| Avg counterspells sofridos | — | 0,12 |

Queda proporcional MAIOR que o Ur-Dragon (16% vs. 31% do dano
original) — coerente com a estrutura do deck: Elesh Norn e Sanctum of
All são multiplicadores praticamente sobre TUDO (qualquer ETB de
Shrine), então perdê-los (ou perder Shrines em massa pro board wipe —
11,43 em média por wipe, contra um board médio de ~10 Shrines) corta o
motor de forma muito mais desproporcional do que no Ur-Dragon.

## Auditoria oráculo-por-oráculo completa — 2026-09-13

Extensão pra este deck da mesma auditoria já feita no Megatron/Azula/
Beorn/Captain Storm: oráculo real via Scryfall pras 90 cartas
não-terreno-básico + comandante (`POST /cards/collection`, 2 lotes, 0
`not_found` — sem MDFC/split neste deck), comparado cláusula-por-cláusula
contra o `heibai_goldfish_v1.py` atual.

**Contexto importante:** este deck já tinha passado por 3 rodadas de
auditoria anteriores (2026-08-27, 2026-08-28, e uma releitura linha-a-
linha completa em 2026-09-01 que não achou NENHUM bug de comportamento
novo — ver seção abaixo). Era, de longe, o simulador mais maduro desta
sessão até agora. Mesmo assim, esta rodada achou **5 gaps reais**, todos
sutis o bastante pra terem escapado das 3 rodadas anteriores — a maioria
em cantos que as rodadas passadas não cobriram diretamente (contabilidade
de custo de habilidade ativada que compartilha `{T}` com a própria
habilidade de mana da fonte, e cartas "interaction"-tagged cujo próprio
gatilho nunca era despachado por serem do `ctype` errado pro dispatch
genérico existente).

**5 gaps reais encontrados e corrigidos** (nenhum exigiu adicionar/cortar
carta, só corrigir como habilidades já presentes são modeladas):

1. **The Mind Stone — custo do harness nunca pagava a mana fantasma
   perdida.** Oráculo real: `"{5}{W}, {T}: Harness The Mind Stone."` — o
   próprio `{T}` do harness é O MESMO `{T}` da habilidade de mana dela
   (`{T}: Add {W}`), então ativar o harness custa, na prática, os 6 mana
   do custo impresso MAIS a mana que ela deixaria de produzir usando o
   `{T}` no harness em vez do tap normal (exatamente o mesmo padrão já
   documentado e corrigido pra Hall of Heliod's Generosity neste mesmo
   arquivo, herdado do Phyrexian Tower no Edgar Markov). O código
   cobrava só os 6 mana impressos (`remaining_mana(state) >= 6`), dando
   mana fantasma toda vez que harnessava. Corrigido: custo efetivo agora
   é 7 (`>= 7`, `spend_mana(state, 7)`). Este é o achado com maior efeito
   cascata na simulação — atrasa quando (e quantos turnos) o motor `∞`
   de blink repetível fica ativo, reduzindo bastante gatilhos de ETB
   repetidos (Elesh Norn doubles, Aura Shards, Purphoros) ao longo da
   partida — queda esperada, não um efeito colateral acidental (ver
   métricas abaixo).
2. **Waterbender's Restoration — X sempre tratado como 1.** Oráculo
   real: `"waterbend {X}... Exile X target creatures you control."` — X é
   pago TAPANDO artefatos/criaturas (não mana), e como este simulador não
   modela ataque/bloqueio, tapar criaturas pra pagar não tem custo real
   nenhum algum aqui. O código anterior sempre exilava exatamente 1
   criatura (a de maior valor), mesmo quando X poderia escalar pra
   exilar TODAS as criaturas em campo de uma vez — o que importa de
   verdade quando Purphoros ou Aura Shards estão em campo, porque CADA
   criatura reentrando dispara o gatilho delas separadamente (multiplica
   valor real, não só X cosmético). Corrigido: se Purphoros ou Aura
   Shards estiver em campo, X = todas as criaturas controladas; senão, X
   continua 1 (só a de maior valor de ETB próprio, mesmo comportamento de
   antes — sem esses 2 multiplicadores, exilar mais de uma criatura não
   agrega valor real neste modelo).
3. **Touch the Spirit Realm — nunca era conjurada, e mesmo se fosse, seu
   próprio ETB nunca era contado.** Duplo problema: (a) a carta é um
   `Enchantment` (não instant/sorcery), mas estava marcada com a tag
   genérica `"interaction"`, que só é lida dentro de
   `resolve_instant_sorcery()` — nunca despachada pra cartas de
   `ctype == "enchantment"`, então mesmo que fosse conjurada, seu próprio
   "When this enchantment enters, exile up to one target artifact or
   creature" nunca disparava/contava nada; (b) o loop guloso do
   `main_phase()` exclui TODA carta "interaction"-tagged do pool de
   `castables` (decisão deliberada de uma rodada anterior — "um piloto
   real segura essas cartas até ter alvo", correta pras reativas puras
   tipo Path to Exile/contramagia), mas Touch the Spirit Realm tem
   "up to one" (alvo OPCIONAL) — ao contrário das reativas puras, vale a
   pena conjurar só pelo CORPO (dispara o pacote Enchantress/Sythis/
   Herald/Hallowed Haunting, conta pra `enchantment_count()` da Sanctum
   Weaver), mesma classe de exceção já reconhecida pra Annie Joins Up
   (que também é "interaction"-tagged mas tem um efeito estático real
   modelado). Corrigido: adicionada à mesma exceção da Annie Joins Up no
   filtro de `castables` (mas em grupo de prioridade MAIS BAIXO que o
   motor real de Shrines/encantamentos — um piloto racional não compete
   por mana com Shrines só pra jogar uma remoção sem alvo, só gasta mana
   sobrando nela), e seu próprio ETB agora conta em
   `interaction_spells_cast_total` via `enter_battlefield()`.
4. **Annie Joins Up — o próprio ETB de 5 dano nunca disparava.** Oráculo
   real: `"When Annie Joins Up enters, it deals 5 damage to target
   creature or planeswalker an opponent controls."` Só o dobrador
   estático dela (`legendary_creature_doubler`) estava implementado; a
   ETB em si — mesmo como proxy de interação sem efeito de tabuleiro
   (regra 1 da sessão, sem oponente real) — nunca era sequer CONTADA em
   lugar nenhum, porque Annie é um `Enchantment` (não Shrine, não
   criatura) e `enter_battlefield()` não tinha nenhum dispatch específico
   pra ela. Corrigido: novo hook em `enter_battlefield()`, incrementa
   `interaction_spells_cast_total` passando por `resolve_times()` (Elesh
   Norn pode dobrar — "permanente entrando causa gatilho" é genérico o
   bastante pra cobrir; a própria Annie NÃO dobra a si mesma, porque seu
   dobrador exige que a FONTE do gatilho seja uma criatura lendária, e
   Annie é enchantment puro, não criatura).
5. **Go-Shintai of Lost Wisdom — mill de oponente nunca contava como
   interação usada.** As outras 2 habilidades pagas de end step dos
   Go-Shintai que também dependem de alvo de oponente (Hidden Cruelty,
   "destroy target creature"; e a ativada de Sanctum of Shattered
   Heights, dano a criatura/planeswalker) já incrementavam
   `interaction_spells_cast_total` como proxy — só o mill de Lost Wisdom
   (`"target player mills X cards"`) fazia `pass`, sem contar nada,
   apesar de pagar o MESMO custo `{1}` real todo turno junto com as
   outras 3. Inconsistência de contabilidade, não intencional (o
   comentário só documentava "sem efeito no nosso lado", não justificava
   a omissão da métrica). Corrigido pra contar, mesma convenção das
   outras 3.

**Validação:** smoke test (98 nomes no `CARD_DB`, 99 cartas na
`BASE_LIBRARY`, 0 desconhecidas) + 2.000 partidas antes/depois (mesma
seed) + 20.000 partidas de regressão (seed 5.000.000+, turns=10), 0
exceções. Testes unitários dirigidos (1 script combinando as 5 correções)
confirmaram cada uma disparando: Mind Stone harness recusa com 6 mana
disponível e só harnessa com 7; Waterbender's Restoration exila as 4
criaturas em campo quando Purphoros está presente (vs. 1 sem ele);
Touch the Spirit Realm aparece em `castables` e conta interação ao ser
conjurada; Annie Joins Up conta interação ao entrar (e dobra via Elesh
Norn: 1→2); Go-Shintai of Lost Wisdom conta interação ao ativar.

**Leitura das métricas antes/depois (ver `goldfish-log.md`):** a maioria
caiu, não subiu — driver dominante é o fix #1 (Mind Stone harness), que
remove mana fantasma que estava acelerando o motor de blink repetível
mais do que deveria; o fix #2 (Waterbender's X) puxa pro lado contrário
(mais blinks) mas é um evento único por partida (1 cópia na lista),
insuficiente pra compensar o efeito cascata do #1 ao longo de 8 turnos.
Padrão consistente com o já documentado nesta sessão (Azula, Captain
Storm): corrigir mana fantasma/custo não-pago tende a REDUZIR médias,
diferente de corrigir uma habilidade 100% ausente (que tende a subir).

---

## Reconfirmado sem gaps novos (3ª+4ª rodada de releitura, além da de 2026-09-01)

Todo o resto do oráculo das 90 cartas + comandante foi conferido
cláusula-a-cláusula de novo contra o código atual — nenhum outro desvio
encontrado além dos 5 acima. Alguns pontos verificados especificamente
por serem os mais fáceis de esconder um bug sutil:
- Todos os 90 custos de mana (`mv` no `CARD_DB`) batem exatamente com o
  `mana_cost` real do Scryfall — conferido carta a carta, não amostrado.
- `FETCH_NAMES` (tag `"fetch"`) segue genuinamente sem uso fora do
  cadastro — não é bug: no modelo de mana TOTAL (não pip-a-pip) deste
  deck, um fetch land parado em campo já conta como 1 mana genérico
  igual a qualquer terreno buscado por ele, então "buscar de verdade"
  não muda o total (já documentado como correto no checklist anterior,
  reconfirmado aqui).
- O anthem estático da Weaver of Harmony ("Other enchantment creatures
  you control get +1/+1") **não tem nenhum código associado** — o
  checklist anterior (2026-08-24) marcava isso como "✅ implementado",
  o que é impreciso: como este simulador não modela P/T por permanente
  individual nem combate real (mesma razão estrutural de Southern Air
  Temple/Purphoros pump/Destiny Spinner), um anthem de +1/+1 não tem
  efeito numérico capturável aqui — é 📊 estrutural, não ✅. Correção de
  documentação, sem mudança de código (o comportamento sempre foi
  "sem efeito", só a legenda no checklist antigo estava errada).
- `Waterbender's Restoration`/`Skybind`/`The Mind Stone` (∞): timing
  adiado (`pending_end_step_returns`) continua correto nos 3, sem
  regressão do fix do item 2 acima (só mudou QUANTAS criaturas entram na
  fila, não QUANDO elas voltam).

---

Pedido direto do usuário (2026-09-01): *"AGORA FAZ O QUE SEMPRE Te MANDei
FAZER: COmpila a porra de TODAS AS CARTAS DOS DECKS UMA A UMA... cada
carta tem que ser lida linha a linha"* — mesmo tratamento já aplicado ao
Toph, Beorn the Fierce e Edgar Markov.

89 cartas não-terreno-básico do decklist (comandante + deck, excluindo
Forest/Island/Mountain/Plains/Swamp básicas), oráculo real buscado ao
vivo via Scryfall (`POST /cards/collection`, 2 lotes) contra o
`heibai_goldfish_v1.py` atual.

**Contexto importante:** este deck (5 cores, WUBRG, tribal Shrine) já era
o mais estruturalmente sofisticado da sessão — construído do zero em
2026-08-24 com um dispatch central pra Shrines (`shrine_enters()`), um
motor de blink completo com timing atômico vs. adiado corretamente
diferenciado, e 3 dobradores de gatilho distintos (Elesh Norn/Sanctum of
All/Annie Joins Up) implementados sem se confundirem. Passou por rodadas
de correção em 2026-08-27 (timing de blink adiado, tag `untap_all` morta)
e 2026-08-28 (auditoria de habilidades estáticas). A releitura linha-a-
linha desta rodada **não achou nenhum bug de comportamento novo** — só 2
comentários que usavam linguagem de "julgamento de valor" (Weaver of
Harmony, Destiny Spinner) para justificar exceções que na verdade já são
genuinamente estruturais. Reclassificados/reescritos, sem mudança de
comportamento (ver docstring do arquivo).

**Legenda:**
- ✅ **Implementado** — efeito real no código, local citado.
- 📊 **N/A estrutural** — sem combate real, sem oponente modelado, sem
  P/T por permanente individual fora do agregado, ou sem janela de
  "untap step do oponente"/"ataque do oponente" que este sim nunca avança.
- 📝 **Documentado, fora de escopo genuíno** — exceção arquitetural real
  (ex: "escolher qual gatilho copiar" — mesma classe do Strionic Resonator).

## Terrenos (35, incluindo básicas contadas genericamente)
Todos os terrenos (duais, fetches, triomes, Command Tower/Arcane Signet
equivalentes) contam como fonte de mana genérica — modelo TOTAL, não
pip-a-pip (decisão documentada no topo do arquivo, consistente pra TODOS
os terrenos, não uma simplificação seletiva). Fetches (`FETCH_NAMES`)
não "buscam" de verdade porque não há cor/tipo pra fixar num modelo sem
pips — ✅ correto dado o modelo de mana escolhido.
- **Abandoned Air Temple**: enters tapped condicional — ✅; `{3}{W},{T}`:
  +1/+1 em cada criatura — ✅ `do_shrine_mainphase_triggers()`/ativada dedicada.
- **Hall of Heliod's Generosity**: `{1}{W},{T}`: encantamento do
  cemitério pro topo — ✅ `do_hall_of_heliods_generosity()`.
- **Yavimaya, Cradle of Growth**: todo terreno é Forest — ✅ (fixação, sem efeito numérico no modelo total, consistente).
- Demais terrenos: mana genérica — ✅.

## Sanctums / Hondens / Temples (as 17 Shrines)
Dispatch central `shrine_enters()` cobre TODAS: gatilho "esta entra" (X=Shrines,
inclusive ela mesma) + "outra Shrine entra" (efeito fixo). Cada uma
verificada individualmente:
- **Crescent Island Temple**: Monk tokens (própria + outras) — ✅.
- **Go-Shintai of Ancient Wars**: first strike 📊 combate; end step dano
  pago — ✅ `do_go_shintai_endstep()`.
- **Go-Shintai of Hidden Cruelty**: deathtouch 📊 combate; end step
  destrói criatura — 📝 opponent_dependent (proxy de interação).
- **Go-Shintai of Life's Origin**: `{WUBRG},{T}` reanima encantamento —
  ✅ `do_life_origin_reanimate()`; ETB token (self OU outra Shrine
  nontoken) — ✅ `shrine_enters()`.
- **Go-Shintai of Lost Wisdom**: flying 📊; end step mill — 📊 opponent_dependent (proxy).
- **Go-Shintai of Shared Purpose**: vigilance 📊; end step Spirit tokens = Shrines — ✅.
- **Honden of Life's Web**: upkeep Spirit tokens = Shrines — ✅ `do_shrine_upkeep_triggers()`.
- **Honden of Seeing Winds**: upkeep draw = Shrines — ✅ idem.
- **Kyoshi Island Plaza**: ETB busca X básicas; outra Shrine entra: busca 1 — ✅ `shrine_enters()`.
- **Northern Air Temple**: ETB drain X; outra Shrine entra: drain 1 — ✅ idem (`proxy_drain`).
- **Sanctum of All**: upkeep busca Shrine; dobrador (6+ Shrines) — ✅ `resolve_times()`.
- **Sanctum of Calm Waters**: main phase draw X, descarta 1 — ✅ `do_shrine_mainphase_triggers()`.
- **Sanctum of Fruitful Harvest**: main phase mana X — ✅ idem.
- **Sanctum of Shattered Heights**: descarta terreno/Shrine: dano X — ✅ `do_sanctum_shattered_heights()` (opponent_dependent no alvo, mas o CUSTO/ativação é real).
- **Sanctum of Stone Fangs**: main phase drain X — ✅ `do_shrine_mainphase_triggers()`.
- **Southern Air Temple**: ETB counters X; outra Shrine entra: +1/+1 — ✅.
- **The Spirit Oasis**: ETB draw X; outra Shrine entra: draw 1 — ✅.

## Criaturas / Payoffs
- **Argothian Enchantress**: shroud 📊; cast encantamento: draw — ✅ `on_cast_enchantment()`.
- **Birds of Paradise / Bloom Tender / Sanctum Weaver**: mana dorks, doença de invocação real — ✅ `dork_mana()`.
- **Deadeye Navigator**: soulbond + blink repetível — ✅ `do_deadeye_navigator()`.
- **Displacer Kitten**: cast não-criatura: blink — ✅ (dispatch de conjuração).
- **Dryad of the Ilysian Grove**: land drop extra — ✅; fixação — 📊 (modelo total).
- **Elesh Norn**: vigilance 📊; dobrador de ETB — ✅ `resolve_times()`; nega gatilhos de oponente — 📊 opponent_dependent (sem gatilho de oponente modelado, já N/A por padrão).
- **Enduring Vitality**: vigilance 📊; mana em massa — ✅ (via tag em `dork_mana`/`total_mana`, criaturas ganham `{T}: any color`); morre→volta como encantamento — 📝 nunca alcançável (sem morte de criatura nomeada, mesma razão documentada no topo do arquivo).
- **Go-Shintai of Ancient Wars/etc.**: ver seção Shrines acima.
- **Herald of the Pantheon**: custo -{1} encantamento — ✅ `effective_cost()`; cast encantamento: +1 vida — ✅.
- **Purphoros**: indestructible 📊; dano por criatura entrando — ✅ (dispatch central de ETB); bombeio `{2}{R}` — 📝 buff temporário de combate (mesma família de Craterhoof/Destiny Spinner).
- **Seedborn Muse**: untap em turno de OPONENTE — 📊 genuinamente fora de escopo (sim nunca avança turno de oponente), corpo vanilla 2/4. **[REABERTO em 2026-12-16: o simulador tem turnos de oponente (`NUM_OPPONENTS`), então isto não era estrutural; ver a seção "2026-12-16 — Hei Bai: qual Game Changer cortar" no fim do arquivo, chave `MUSE_UNTAP_WINDOWS`.]**
- **Sythis**: cast encantamento: +1 vida + draw — ✅.
- **Thassa**: indestructible 📊; blink de end step — ✅ `do_endstep_blinks()`; tap ativado `{3}{U}` — 📊 combate (tapar bloqueador, sem combate real modelado).
- **Weaver of Harmony**: anthem +1/+1 enchantment creatures — ✅; copiar ativada/disparada — 📝 exceção estrutural genuína (escolher QUAL gatilho copiar entre 17 Shrines com efeitos diferentes, mesma classe do Strionic Resonator — reclassificado 2026-09-01, não é mais "baixo valor").

## Encantamentos
- **Annie Joins Up**: ETB 5 dano — 📝 opponent_dependent (proxy interação); dobrador de gatilho de criatura lendária — ✅ `resolve_times()`.
- **Destiny Spinner**: can't be countered — 📊; `{3}{G}` land vira X/X — 📝 buff temporário de combate (reclassificado 2026-09-01, não é mais "baixo valor").
- **Enchantress's Presence**: cast encantamento: draw — ✅.
- **Greater Auramancy**: shroud pra encantamentos — 📊 sem targeting de oponente modelado (mesma razão de Sterling Grove).
- **Hallowed Haunting**: 7+ encantamentos: voo/vigilance — 📊 combate; cast encantamento: Spirit token X/X — ✅.
- **In Search of Greatness**: upkeep cast grátis ou scry — ✅ `do_in_search_of_greatness()`.
- **Skybind**: Constellation blink — ✅ `on_any_enchantment_enters()`, `best_nonenchantment_permanent_to_reblink()`.
- **Sphere of Safety**: defesa pura de ataque de oponente — 📊 (sem ataque de oponente modelado).
- **Sterling Grove**: shroud — 📊; sac: tutor encantamento pro topo — ✅ `do_sterling_grove_tutor()`.
- **Teleportation Circle**: end step blink — ✅ `do_endstep_blinks()`.

## Interação / Proteção
Todas (An Offer You Can't Refuse, Arcane Denial, Aura Shards, Dovin's
Veto, Heroic Intervention, Path to Exile, Swan Song, Swords to
Plowshares, Teferi's Protection, Touch the Spirit Realm) — 📝/📊
opponent_dependent, contadas como interação usada sem efeito colateral
no próprio campo (convenção consistente da biblioteca inteira). **Aura
Shards** e **Ephemerate** são exceções parciais reais: Aura Shards
("criatura entra: destrói artefato/encantamento alvo") é opponent-target
mas o GATILHO em si (criatura entra) é real — ✅ contado; Ephemerate
(blink com rebound) é 100% self-target — ✅ `do_ephemerate()`.

## Ramp / Tutores
- **Aang's Journey**: kicker busca básica+Shrine — ✅ `search_land()`/dispatch dedicado, vida ✅ `gain_life()`.
- **Cultivate / Nature's Lore / Three Visits / Farseek**: busca terreno — ✅ `search_land()`.
- **Idyllic Tutor**: busca encantamento pra mão — ✅.
- **Replenish**: retorna todos os encantamentos do cemitério — ✅.
- **Waterbender's Restoration**: waterbend X, blink X criaturas (retorno adiado) — ✅ `resolve_instant_sorcery()`, `state.pending_end_step_returns`.

## Rocks
- **Arcane Signet / Sol Ring / The Mind Stone**: mana — ✅ `rocks_mana()`.
  The Mind Stone: indestructible 📊; harness + ∞ blink end step — ✅ `do_endstep_blinks()`.

---

## Resumo numérico

- **89 cartas.**
- **~110 linhas de cláusula.**
- **✅ Implementado:** ~75 linhas.
- **📊 N/A estrutural:** ~25 linhas (combate, oponente, "untap step do
  oponente" genuinamente fora do loop de simulação).
- **📝 Documentado, fora de escopo genuíno:** ~10 linhas (proxies de
  interação/remoção sem alvo real de oponente; Weaver of Harmony —
  escolha entre 17 tipos de gatilho, mesma classe do Strionic Resonator).
- **🐛 Corrigido nesta rodada:** nenhum bug de comportamento novo — 2
  comentários reclassificados de "baixo valor esperado" pra justificativa
  estrutural real (Weaver of Harmony, Destiny Spinner), sem mudança de
  código funcional.

Este foi o único dos decks auditados até agora (Toph, Beorn, Edgar
Markov, Hei Bai) em que a releitura linha-a-linha não achou nenhum gap
funcional novo — consistente com o nível de detalhe já presente no
docstring do arquivo antes desta rodada.

## 2026-12-14 — Política do terreno do T1 (Regra 23, estendida)

Não é carta nova nem texto de oráculo: é política de escolha do terreno do T1 no simulador (Regra #10 do `CLAUDE.md`, motor e não carta). Números, escopo e o que não foi coberto: `resultados-ab/2026-12-14-politica-terreno-t1/LEIAME.md` e `goldfish-log.md` (seção de 2026-12-14).

## 2026-12-16 — Hei Bai: qual Game Changer cortar e pelo que trocar (cláusulas reabertas, candidatas e achados de motor)

Pedido do usuário: *"Qual GC eu tiro do Hei Bai e pelo que eu troco?"*. **Nenhuma carta foi trocada e nenhum Bracket foi alterado** (decisão dele). Números, método, lotes (superados marcados) e reprodução: `resultados-ab/2026-12-16-substitutos-gc/LEIAME.md`. Oráculo e rulings das 4 cartas e das 14 candidatas: `scryfall-cache/oracle-cache.json` + `resultados-ab/2026-12-16-substitutos-gc/resumos/rulings_{candidatas,protecao,substitutas}.md` (a ordem entre ler os rulings e escrever o código de cada correção **não foi registrada**; Regra #3).

### Cláusulas dos 4 Game Changers (cada frase do oráculo contra o código)
- **Seedborn Muse** — *"Untap all permanents you control during each other player's untap step."* — **REABERTA** (acima, linha "Seedborn Muse: untap em turno de OPONENTE — 📊 genuinamente fora de escopo" valia até hoje): o simulador sempre teve os turnos de oponente da rodada (`NUM_OPPONENTS`), então o 📊 era erro de leitura, não limite estrutural (Regra #7, item 2; "categoria nova no modo de resiliência reabre todo 📊"). Agora ✅ `MUSE_UNTAP_WINDOWS` + `MUSE_WINDOW_TIMING` ("end" padrão): em cada turno de oponente o pool de mana do meu turno é zerado (tudo desvira, inclusive terreno que entrou virado) e rodam de novo as habilidades **ativadas sem restrição de velocidade de feitiço** (Deadeye Navigator, Hei Bai, Go-Shintai of Life's Origin, Hall of Heliod's Generosity). Rulings 2007-07-15 (*todos* os permanentes desvirem, sem escolha) e 2004-10-04 (efeitos que impedem desvirar). 📊/📝 **fora da janela, por decisão minha declarada:** conjuração de carta (feitiço) e gatilhos "no seu turno" (upkeep, fase principal, fim de turno) e a Sanctum of Shattered Heights (descartaria carta da mão).
- **Displacer Kitten** — *"Avoidance — Whenever you cast a noncreature spell, exile up to one target nonland permanent you control, then return that card to the battlefield under its owner's control."* — ✅ já existia; **bug de motor achado hoje:** o alvo do blink podia ser FICHA, e ficha exilada deixa de existir (ruling 2022-06-10: *"If a token is exiled this way, it will cease to exist and won't return to the battlefield"*; CR 111.7). Corrigido em `TOKEN_BLINK_FIX` para todos os blinkers (Deadeye Navigator, Ephemerate, Thassa, Teleportation Circle, The Mind Stone, Skybind).
- **Aura Shards** — *"Whenever a creature you control enters, you may destroy target artifact or enchantment."* — 0 rulings. ✅ o gatilho (criatura entra) é real e contado (`aura_shards_destroys_total`); 📊 o ALVO é permanente do oponente (sem estado de oponente modelado: nada é destruído de fato). **Convenção do simulador que distorce o A/B (declarada, não alterada):** com Aura Shards (ou Purphoros) em campo, `best_creature_to_reblink`/`best_nonenchantment_permanent_to_reblink` e o blink do waterbend X passam a alvejar QUALQUER criatura para gerar mais "criatura entra"; isso queima mana e ativações (Deadeye Navigator, Thassa, Teleportation Circle) cujo retorno modelado é só um contador proxy que nenhuma política lê. Diagnóstico por instrumentação: sem esse alargamento do alvo, 299 de 300 partidas pareadas ficam idênticas ao controle em branco. **O valor positivo de corte da Aura Shards no A/B é artefato dessa convenção e não mede a carta.**
- **Teferi's Protection** — *"Until your next turn, your life total can't change and you gain protection from everything. All permanents you control phase out. … Exile Teferi's Protection."* — antes 📝 `opponent_dependent` (contada como interação, sem efeito) e **carta morta na mão no modo de resiliência**, que já tinha wipe/remoção/ataque de oponente desde 2026-09-20 (mesma classe do achado do Ur-Dragon de 2026-09-28). Agora ✅ `PROTECTION_POLICY` no modo de resiliência (27 rulings lidos): todos os meus permanentes saem de fase até o meu próximo turno, o wipe/remoção/ataque da rodada ficam sem efeito, a carta é exilada (não vai ao cemitério). 📊 *"life total can't change"*: sem dano de oponente rastreado (vida só importa onde algo a lê). **Não anula:** descarte (a mão não sai de fase) e hate de cemitério. **A política de mana é decisão MINHA, declarada, e o veredito de corte depende dela** (limites, não a realidade): `leftover` (só o mana que sobrou), `reserve` (padrão: segura o custo da peça mais barata a partir do T3, com o comandante em campo; o custo em tempo é modelado), `free` (sem custo), `off`.

### Cartas de proteção/contramagica da lista que passaram a responder no modo de resiliência (antes cartas mortas na mão)
An Offer You Can't Refuse, Swan Song, Arcane Denial, Dovin's Veto (contramagica contra o wipe/remoção do oponente), Heroic Intervention (indestrutível + hexproof até o fim do turno), Teferi's Protection (phase out). Tudo que o oponente simulado faz é tratado como "destroy" (premissa que favorece a Heroic Intervention; Farewell/exílio não seriam impedidos pela Heroic). **Ephemerate NÃO foi ligada como resposta** (blink de uma criatura em resposta a remoção/wipe): é modelável, então isto é pendência minha declarada e não impossibilidade estrutural (Regra #1).

### Achados de MOTOR desta rodada (Regra #10: classes de erro, nenhuma mora na carta)
1. **Blink de ficha** (acima) — `TOKEN_BLINK_FIX`.
2. **Muse sem janelas de oponente** (acima) — `MUSE_UNTAP_WINDOWS`.
3. **Protecao morta no modo de resiliência** (acima) — `PROTECTION_POLICY`.
4. **Constellation ligada só em parte dos pontos de entrada** (classe "gatilho compartilhado ligado só em ALGUNS pontos"): o Skybind só disparava em `enter_battlefield` (carta conjurada), não na Shrine Token criada pelo Go-Shintai of Life's Origin nem no encantamento que reentra por blink. Ruling das candidatas (Eidolon of Blossoms e Setessan Champion, 2014-04-26 e 2020-01-24): *"A constellation ability triggers whenever an enchantment enters the battlefield under your control for any reason. Enchantments with other card types, such as enchantment creatures, will also cause constellation abilities to trigger."* — `CONSTELLATION_ALL_ENTRIES`.
5. **Redução "{1} less" abatia custo colorido** (classe (f) da Regra #10): Herald of the Pantheon e Jukai Naturalist (*"Enchantment spells you cast cost {1} less to cast"*) só abatem o GENÉRICO (CR 601.2f); 5 encantamentos da lista têm genérico 0 (In Search of Greatness, Northern Air Temple, Sanctum of All, Sterling Grove, Sythis) — `ENCH_REDUCTION_GENERIC_ONLY`, tabela `GENERIC_COST_ENCHANTMENTS` conferida contra o `mana_cost` do cache por teste dirigido.
6. **Ficha Shrine contada como lendária** (classe (d): conceito conferido só nas CARTAS, não nas FICHAS): *"For each legendary enchantment you control, create a 1/1 Spirit"* contava a Shrine Token do Go-Shintai of Life's Origin (*"create a 1/1 colorless Shrine enchantment creature token"*, não lendária) — `SHRINE_TOKEN_NOT_LEGENDARY`. Achado ao enumerar por script (`condicoes_hei_bai.txt`, incluindo as fichas que a lista cria). 893 de 4.190 ativações (21%) tinham uma Shrine Token em campo; efeito da correção na base: `resumos/efeito_do_bug_shrine_token.txt`.
7. **Ficha que sai do campo ia ao cemitério como se fosse carta** (CR 111.7: *"A token that's in a zone other than the battlefield ceases to exist"*; 111.8): achado quando o lote de finais travou com `KeyError: 'Shrine Token'` (semente 7.004.573, modo de resiliência, Teferi's Protection → Jukai Naturalist). Caminho real, por instrumentação: wipe do oponente → `remove_permanent` → `put_into_graveyard` empilhava a Shrine Token no cemitério → `Hall of Heliod's Generosity`/`Go-Shintai of Life's Origin`/`Replenish`/exílio de cemitério do oponente tratavam a ficha como "encantamento no cemitério" (a ficha voltava ao campo e criava outra ficha; ou ia ao topo da biblioteca e era COMPRADA como carta). Chave `TOKEN_CEASES_TO_EXIST`. Na lista atual o defeito é só latente em quase tudo: por instrumentação (N=500, base) 0 fichas chegaram à mão ou à biblioteca e a Shrine Token voltou ao campo vindo do cemitério em 1 de 500 partidas (resiliência); só apareceu como exceção numa variante (Jukai Naturalist no lugar da Teferi's Protection, resiliência, semente 7.004.573), em que a ficha foi parar na mão e quebrou o custo no descarte de fim de turno. No modo de resiliência alguma ficha ia ao cemitério em 30,2% das partidas (604 de 2.000) e **o efeito medido nos indicadores é nulo** (`resumos/efeito_do_bug_token_cemiterio.txt`).

### As 14 candidatas (clausula-a-clausula; oráculo do cache; implementação no simulador)
- **Honden of Infinite Rage** (`{2}{R}`, Legendary Enchantment — Shrine): *"At the beginning of your upkeep, … deals damage to any target equal to the number of Shrines you control."* — ✅ gatilho de upkeep (tag `shrine`); 📊 o alvo é do oponente (dano proxy); conta como Shrine para os Hondens/Sanctums/Go-Shintai e como encantamento LENDÁRIO do Hei Bai (+1 Spirit por ativação).
- **Honden of Cleansing Fire** (`{3}{W}`): *"…you gain 2 life for each Shrine you control."* — ✅ vida; mesma contagem de Shrine/lendário.
- **Honden of Night's Reach** (`{3}{B}`): *"…target opponent discards a card for each Shrine you control."* — ✅ gatilho; 📊 a mão do oponente não é modelada (contador `opp_discard_total`).
- **Go-Shintai of Boundless Vigor** (`{1}{G}`, enchantment creature lendária): *"Trample"* 📊 combate; *"At the beginning of your end step, you may pay {1}. When you do, put a +1/+1 counter on target Shrine for each Shrine you control."* — ✅ custo e gatilho (contador proxy `shrine_counters_total`); P/T não é rastreado (sem combate real), então o valor dos contadores é invisível no simulador.
- **Sanctum of Tranquil Light** (`{W}`): *"{5}{W}: Tap target creature. This ability costs {1} less to activate for each Shrine you control."* — ✅ custo real com o desconto por Shrine (`tranquil_taps_total`); 📊 alvo de oponente.
- **Cloudshift** (`{W}`, instant) e **Flicker of Fate** (`{1}{W}`, instant): blink de criatura (Cloudshift) ou de criatura/encantamento (Flicker) — ✅ conjuradas só com um alvo valioso (**decisão minha, declarada**); ficha nunca é alvo útil (`TOKEN_BLINK_FIX`).
- **Soulherder** (`{1}{W}{U}`): *"Whenever a creature is exiled from the battlefield, put a +1/+1 counter on this creature."* (P/T não rastreado, 📊) e *"At the beginning of your end step, you may exile another target creature you control, then return that card…"* — ✅ blink de fim de turno.
- **Eidolon of Blossoms** (`{2}{G}{G}`) e **Setessan Champion** (`{2}{G}`): constellation (*draw*; o Setessan também põe +1/+1 counter, P/T não rastreado) — ✅ em TODOS os pontos de entrada de encantamento (`CONSTELLATION_ALL_ENTRIES`; rulings 2014-04-26 e 2020-01-24 acima).
- **Jukai Naturalist** (`{G}{W}`, enchantment creature — Human Monk, não lendária): *"Lifelink"* — 📝 vida por lifelink não modelada (sem combate); *"Enchantment spells you cast cost {1} less to cast."* — ✅ só abate genérico (`ENCH_REDUCTION_GENERIC_ONLY`). 0 rulings.
- **Chromatic Lantern** (`{3}`): *"Lands you control have '{T}: Add one mana of any color.'"* e *"{T}: Add one mana of any color."* — ✅ +1 mana; 📝 **a fixação de cor para os terrenos NÃO é modelada** (o simulador de Hei Bai usa mana agregado, sem pips): o valor de fixação da Lantern é invisível no A/B.
- **Fellwar Stone** (`{2}`): *"{T}: Add one mana of any color that a land an opponent controls could produce."* — ✅ +1 mana (tag `rock1`); 📝 a restrição de cor (rulings 2009-10-01: cor que um terreno de oponente PODE produzir; nunca incolor) não é modelada (mana agregado, sem oponente real).
- **Rampant Growth** (`{1}{G}`): *"Search your library for a basic land card, put that card onto the battlefield tapped, then shuffle."* — ✅ `land_tutor1` (terreno básico, entra virado); ruling 2004-10-04: pode não encontrar.

### Não coberto nesta rodada (Regra #7)
- Cartas fora das 14 candidatas (a lista de mercado tem outras; foram omitidas de propósito); nenhuma combinação de 2 candidatas na mesma troca.
- Os outros 19 simuladores não foram examinados para as classes acima (token blink, janela do Muse, ficha no cemitério).
- Baselines anteriores do Hei Bai (antes de 2026-12-16) não foram refeitas: as sete chaves mudam a base.
- Suspeita NÃO examinada: `LEGENDARY_CREATURES` do simulador pode listar Purphoros e Thassa sem checar a devoção (Annie Joins Up dobraria gatilhos demais).

## 2026-12-17 — Hei Bai: trocar Teferi's Protection por Daydream (cláusulas, rulings, motores e o que o simulador NÃO decide)

Pedido do usuário: *"E O QUE VC ACHA DE TROCAR TEFERI'S PROTECTION POR DAYDREAM?"* (e, depois: *"sim, continua a avaliação do Daydream"*). **Nenhuma carta foi trocada em `lista.md` e nenhum Bracket mudou** (decisão dele). Números, método, lotes (superados marcados) e reprodução: `resultados-ab/2026-12-17-daydream-no-lugar-da-teferis/LEIAME.md`.

### Daydream — cada cláusula do oráculo contra o código (oráculo do `scryfall-cache/oracle-cache.json`, idêntico ao Scryfall ao vivo de 2026-12-17)
`{W}` Sorcery, MV 1 (SOS #9, uncommon, 2026-04-24, conforme `resumos/rulings_daydream.md`): *"Exile target creature you control, then return that card to the battlefield under its owner's control with a +1/+1 counter on it. Flashback {2}{W}"*. **Não é Game Changer** (`game-changers/LISTA-VIGENTE.md`).
- *"Exile target creature you control, then return that card…"* — ✅ blink de uma criatura minha (só criatura; permanente não criatura nunca é alvo). A reentrada é um **objeto novo** (CR 400.7; ruling 7 abaixo): perde contadores e Auras, ganha doença de invocação (CR 302.6) e dispara de novo todo "When … enters". No Hei Bai isso é o ETB do próprio comandante: *"When Hei Bai enters, reveal cards from the top of your library until you reveal a Shrine card. You may put that card onto the battlefield."* (CR 603.6a, lida em `rules-cache/comprehensive-rules.txt`; o Scryfall tem 0 rulings do Hei Bai). Antes desta rodada o motor **não** disparava o ETB do comandante na reentrada por blink (`_reenter_from_blink`): é a classe (u) abaixo.
- *"…with a +1/+1 counter on it."* — ✅ o contador é CONTADO (`daydream_counters_total`); 📊→❌ **P/T não é modelado neste simulador** (sem combate real), então o +1/+1 não tem efeito observável. Isso subestima o Daydream e não é impossibilidade estrutural: é limite do modelo, declarado.
- *"Flashback {2}{W}"* — ✅ custo alternativo real de `{2}{W}` do cemitério, só na fase principal em velocidade de feitiço (ruling 4), a carta é **exilada** ao sair da pilha, resolva ou não (rulings 1 e 3); MV continua 1 (ruling 5); pode ser conjurada no turno em que foi ao cemitério (ruling 6). O caso "foi ao cemitério sem ser conjurada" (ruling 2, descarte) **não é modelado** como linha própria: o simulador só usa o flashback de um Daydream que já foi conjurado.

**Rulings (7, todas de 2026-03-20, Scryfall ao vivo em 2026-12-17; `resumos/rulings_daydream.md` lista cada uma contra o código e o teste).** **Reincidência da Regra #3, declarada:** o arquivo de rulings (`dados/scryfall/rulings.json`) foi gravado às 14:11 UTC e o simulador foi editado por último às 14:03 UTC do mesmo dia, ou seja, **li as rulings depois de implementar**; conferi depois (7 de 7 sem contradição, com 43 testes dirigidos e controle de corte), mas a ordem exigida não foi seguida.

### Concepts compartilhados (Regra #3 e Regra #4, adendo, item 4), enumerados por script (`resumos/enumera_alvos_daydream.txt`, `enumera_pt_contadores.txt`)
- **Alvos do Daydream** = criaturas minhas: a lista tem **22**: o Hei Bai, 8 criaturas comuns (Argothian Enchantress, Birds of Paradise, Bloom Tender, Deadeye Navigator, Displacer Kitten, Elesh Norn, Herald of the Pantheon, Seedborn Muse) e **13 encantamentos-criatura**, 5 deles Shrines (os 5 Go-Shintai). Só 3 têm gatilho de entrada pelo regex (Hei Bai; Go-Shintai of Life's Origin, "or another nontoken Shrine enters"; Purphoros, "whenever another creature you control enters"); **o regex é triagem**: um encantamento-criatura que reentra dispara também **constelação (Skybind)**, e uma Shrine que reentra dispara os Temples e o Go-Shintai of Life's Origin; a leitura do efeito completo de cada uma é do código, não do regex.
- **Quem premia a reentrada por blink** (não criaturas): Crescent Island Temple, Northern Air Temple, Southern Air Temple, The Spirit Oasis e Kyoshi Island Plaza (todos "When … enters … for each Shrine you control") quando a reentrada é de uma Shrine; Aura Shards ("whenever a creature you control enters") e Skybind (constelação). Daydream só mira criatura, então só as Shrines-criatura entram por ele.
- **Displacer Kitten** (*"Whenever you cast a noncreature spell, exile up to one target nonland permanent you control, then return it"*): Daydream é feitiço **não criatura**, então cada conjuração (e cada flashback) **dispara também o Kitten**: dois blinks por conjuração. É sinergia de motor real e não aparece se só se lê "Daydream = blink".
- **Teferi's Protection** (`{2}{W}` Instant, **Game Changer** da categoria Disruption): *"Until your next turn, your life total can't change and you gain protection from everything. All permanents you control phase out. Exile Teferi's Protection."* — ✅ modelada no modo de resiliência por `PROTECTION_POLICY`; 📊 "life total can't change" e protection from everything contra alvo de oponente é estado de oponente. Também dispara o Kitten (é feitiço não criatura), mas não tem blink próprio.

### Achados de MOTOR desta rodada (Regra #10: classes de erro, nenhuma mora na carta)
7 chaves novas, todas **padrão LIGADA**, desligadas == snapshot `a44b5d9` bit a bit (0 divergências em 40.000 antes da otimização de velocidade `SHRINE_NAMES`; **reexecutado no arquivo final**: ver LEIAME):
1. `COMMANDER_ETB_ON_BLINK` — **classe (u): gatilho compartilhado ligado só em ALGUNS pontos de entrada.** O "When Hei Bai enters" só disparava em `enter_battlefield` (carta conjurada ou posta em campo), não em `_reenter_from_blink` (Ephemerate, Cloudshift, Displacer Kitten, Deadeye Navigator, Thassa, Skybind...). É a regra (CR 603.6a). Sem ela, **nenhum blink do comandante buscava Shrine**: o valor de TODOS os blinks do deck estava subestimado, e é por isso que o Daydream só mostra efeito com ela ligada (tabela de sensibilidade).
2. `BLINK_NEW_OBJECT_SICK` — regra: a criatura que reentra é outro objeto e a CR 302.6 vale de novo (comandante e dorks blinkados não ativam `{T}` no mesmo turno; antes `_reenter_from_blink` não atualizava `creature_cast_turn`, e o Hei Bai usava só o turno do PRIMEIRO cast). Agora `commander_entered_turn` é o turno da entrada atual.
3. `BLINK_PREFERS_COMMANDER` (`safe` no padrão do arquivo; **política MINHA**, 3 valores medidos): `off` = os pickers só escolhem o Hei Bai quando Purphoros/Aura Shards o tornam alvo genérico (antigo); `safe` = o Hei Bai vem primeiro (o ETB põe uma Shrine em campo) menos quando exilá-lo custaria a ativação `{W}{U}{B}{R}{G},{T}` do turno; `always` = sempre que há Shrine na biblioteca (teto).
4. `BLINK_PASS2` (**política MINHA**): com `safe`, depois de ativar o Hei Bai o `main_phase` repete a passada dos blinks (Deadeye Navigator, magias de blink na mão e o flashback do Daydream), para o piloto ativar primeiro e exilar depois; o mesmo na janela do Seedborn Muse.
5. `BLINK_TARGET_AT_CAST` — regra (CR 601.2c): o alvo da magia de blink é escolhido ao conjurar; o gatilho do Displacer Kitten resolve ANTES da magia e, se exilasse o mesmo permanente, o alvo viraria objeto novo e a magia falharia. Com a chave a magia escolhe primeiro e o Kitten mira outra coisa.
6. `BLINK_X_NO_TOKENS` — regra (CR 111.7): Waterbender's Restoration com Purphoros/Aura Shards em campo exilava TODAS as criaturas, fichas incluídas, e as devolvia no end step; a ficha exilada deixa de existir.
7. `REBOUND_TRIGGERS_KITTEN` — regra (CR 702.88a): o rebound da Ephemerate ("you may cast this card from exile without paying its mana cost") é conjurar e dispara o Displacer Kitten.
Teste dirigido de cada chave com **controle de corte** (43 testes, `testes/t_daydream.py`). **Escopo (Regra #7): só o Hei Bai foi lido para a classe (u); os outros 19 simuladores NÃO foram examinados** (ETB de comandante só em `enter_battlefield` pode existir em qualquer um deles, sobretudo nos que têm blink: Hei Bai, Thranduil, Prismatic Bridge, Ur-Dragon, Edgar, Mothman...).

### O que o A/B diz (N=10.000 pareado, sementes +7.100.000; saldo de 19 indicadores limitados; 13 configurações × 2 modos)
- Daydream no lugar da Teferi's Protection (Daydream − base): **saldo +15 (15+/0−) no padrão e +15 (15+/0−) na resiliência** na configuração atual. Nas 13 configurações de chaves o saldo é ≥ +10 em 12 de 13 no padrão (a exceção é `sem_cmd_etb`, **+5**) e em 13 de 13 na resiliência (mínimo +10). **Mas a MAGNITUDE cai a ≤ +0,5 ponto em Shrines ≥ 4 no T6 quando o ETB do comandante na reentrada não existe** (`sem_cmd_etb` +0,08, motor antigo +0,10) **ou quando a política nunca blinka** (`blink_off` +0,42): o valor do Daydream é o blink do Hei Bai. Magnitudes na configuração atual (padrão; nível da base entre parênteses): Shrines ≥ 4 no T6 **+4,58 ±0,42** (46,21%), fichas ≥ 10 no T7 +3,50 ±0,43 (40,86%), compra ≥ 9 no T7 +2,87 ±0,38 (41,16%), dano ≥ 40 no T8 +3,03 ±0,42 (56,58%), dano ≥ 120 no T8 +2,79 ±0,44 (34,22%); Hei Bai até T3 −0,01 ±0,02 (51,68%: nenhum efeito no comandante). Resiliência: +3,98 ±0,41 (25,48%), +2,68 ±0,37 (20,56%), +2,67 ±0,35 (22,32%), +2,83 ±0,41 (27,70%), +1,55 ±0,35 (12,45%).
- **Valor do TEXTO (Daydream − feitiço genérico `{W}` no mesmo slot):** saldo +15 (15+/0−) nos dois modos: o ganho **não é só "carta jogável no lugar de uma morta"**.
- **Efeito do corte da Teferi's sozinho (Teferi's → corpo genérico instantâneo − base): no padrão 0, não muda nenhuma partida (sem oponente a carta é morta); na resiliência o sinal depende da política de mana de proteção, que é escolha MINHA: `reserve` +14 (14+/0−; cortar AJUDA, porque segurar `{2}{W}` custa desenvolvimento), `off` 0, `leftover` −9 (0+/9−), `free` −15 (0+/15−).** Por isso o simulador **não** decide o valor da Teferi's (o mesmo achado de 2026-12-16, que dava +8/0/−14/−16 com o motor antigo). Mas o ganho do Daydream sobre a base é +15 (`reserve`), +15 (`off`), +15 (`leftover`) e +16 (`free`) nas 4 políticas, ou seja, **não depende** dela.
- **Uso medido:** Daydream conjurado em 41,4% das partidas no padrão (0,69 por partida; flashback em 32,8%) e 24,8% na resiliência (0,39; flashback 16,5%); blink do comandante em 73,3% das partidas (3,25 por partida) contra 66,3% (2,94) sem o Daydream; Shrines buscadas por ETB de reentrada: 3,18 contra 2,88 por partida. Teferi's na resiliência: 0,076 casts por partida (`protection_cards_cast_total` 0,5715 → 0,4952).
- **Comparação com as outras candidatas do mesmo slot (padrão; saldo / Shrines ≥ 4 no T6):** Fellwar Stone +19 / +0,78 (e Hei Bai até T3 +3,12 ±0,34), Cloudshift +15 / +3,08, **Daydream +15 / +4,58**, Flicker of Fate +15 / +1,88, Jukai Naturalist +14 / +1,22, Rampant Growth +13 / +0,43. O Daydream tem o maior ganho absoluto em Shrines, fichas, compra e dano; Fellwar e Rampant são aceleração do comandante (outro motor: chegar mais cedo, não render mais depois).
- **Mercado (EDHREC, coleta de 2026-12-16, `resumos/mercado_daydream.txt`):** Daydream 20,7% (897 de 4.337 listas do Hei Bai elegíveis a ela; synergy +0,201), Bracket 3 21,3%; Teferi's Protection 14,6% (1.227/8.391; synergy +0,010), Bracket 3 11,9%; Cloudshift 50,8%, Ephemerate 58,8%. Archidekt: 4 de 40 listas têm Daydream, 5 de 40 têm Teferi's. Sinal de mercado, **não** prova de que a carta é melhor nesta lista (Regra #5).
- **Spellbook (`resumos/spellbook_daydream.txt`):** 109 nomes resolvidos antes, 0 não reconhecidos; **0 combos completos novos ou perdidos nas 11 trocas** (controles positivo, de corte e genérico passaram). "Quase" novo com Daydream (também com Cloudshift e Flicker of Fate): **Dualcaster Mage** e **Naru Meha, Master Wizard** (infinito de 2 cartas); nenhuma está na lista, então nada muda hoje; **adicionar qualquer das duas criaria combo infinito de 2 cartas e mexeria no Bracket 3** (Brackets 1–3: sem combo de 2 cartas pretendido).
- **Game Changers (Regra 24, lista de 2026-12-14):** o deck tem 4 (Aura Shards, Displacer Kitten, Seedborn Muse, Teferi's Protection) e o Bracket declarado é o 3 (até 3). Trocar a Teferi's pelo Daydream (não GC) deixa **3** e 0 de Permanent Fast Mana: **cabe no Bracket 3.** Quem decide é o usuário.

### Não coberto (Regra #7)
- **Estado de oponente real:** o valor real da Teferi's (proteção contra wipe e exílio de oponente) é 📊; wipes e remoções são tratados como "destroy"; o simulador não decide o corte.
- **P/T e combate:** o +1/+1 do Daydream, dano de combate real e lifelink não são modelados.
- **O valor do Daydream vem de UM mecanismo** (reentrada do comandante dispara o ETB que busca Shrine) **e de uma chave que corrige uma regra** (CR 603.6a); `blink_off`, `sem_cmd_etb` e o motor antigo reduzem o ganho a ≤ +0,5 ponto. O blink precisa do Hei Bai em campo: na base ele está em campo até o T3 em 51,68% das partidas (padrão) e 48,74% (resiliência), até o T5 em 96,11% e 92,24%.
- Os 19 outros simuladores não foram examinados para a classe (u) nem para as outras seis chaves.
- O A/B usa 8 turnos e 19 indicadores correlacionados; o saldo é leitura, não teste. Não medi o Daydream em outro slot (só no da Teferi's); não medi a troca Teferi's → Cloudshift + Daydream juntos nem a Ephemerate como resposta de proteção (não está ligada).
- Ruling 2 do Daydream (flashback sem ter sido conjurado) não modelado; rulings lidos depois do código (declarado acima).
