# Checklist cláusula-a-cláusula — Fire Lord Azula (Grixis, U/B/R)

## Terreno virado primeiro em T1/T2 (varredura de 2026-10-05) — 2026-10-05

**Origem:** erros achados nas rodadas do Vihaan e do Megatron (mulligan que devolvia cartas ao fundo por sorteio; ordem upkeep × draw; imposto de comandante; jogada de terreno que entra virado) varridos neste simulador, por leitura do código (`grep` + leitura da função) e por teste dirigido/instrumentação em runtime.

| cláusula / conceito | situação |
|---|---|
| Terreno que entra virado jogado primeiro em T1/T2 quando não custa jogada | 🐛 corrigido: `tapped_first_pick` + ensaio a seco, atrás de `TAPPED_LAND_FIRST_ENABLED` |
| Faces de MDFC como terreno (Blazing Firesinger // Seething Song etc.) | inalterado: decisão à parte (custa a magia) |
| Grixis Panorama / Seething Landscape | ✅ já modelados (Seething Landscape busca; Panorama só quebra se sobra {1}) |


**Regra permanente aplicada:** a correção entra atrás de chave; com ela desligada o simulador é bit-idêntico ao anterior (20.000 × 2 modos). Dados e reprodução: `resultados-ab/2026-10-05-terreno-virado-primeiro/LEIAME.md`.

---

## Porte completo do modo de resiliência (interação de oponente) + CR 903.9a nativa desde o início — 2026-09-21

**Gatilho:** *"Agora o deck da Azula"* — seguindo diretamente o porte
concluído no Vihaan e no Nekusar (mesma sessão, mesmo protocolo). Este
deck nunca tinha nenhuma extensão de resiliência antes (auditado
clausula-a-clausula pela última vez em 2026-09-13, mas sem
`interaction_rng`/`remove_permanent` nenhum) — porte completo do zero,
**3º deck desta sessão a nascer com a correção de CR 903.9a nativa
desde a 1ª linha**, em vez de implementada errado e corrigida depois
via retrofit (os outros 9 decks foram todos retrofit).

**Design incorporado direto do padrão final já validado nos outros 11
decks:** 7 categorias padronizadas (removal/attack/discard/wipe
unificado/graveyard-wipe/graveyard-snipe/counterspell). `remove_
permanent` manda o comandante pro cemitério de verdade primeiro (CR
700.4/704, ver `rules-cache/comprehensive-rules.txt` linhas 6888-6896,
Regra 18 de `references/user-standing-rules.md`), só DEPOIS é removida
de lá pra representar a zona de comando. **Sem NENHUM efeito numérico
aqui** — este é um deck spellslinger/magecraft/storm com **0 cartas
"creature dies"** (grep confirmado) — mais próximo estruturalmente do
Ur-Dragon/Hei Bai/Ulalek/Nekusar. Tem **1 token agregado real**
(`state.treasures`, igual ao Vihaan) — o wipe de artefato zera ele
também.

**Validação:** compilação OK. Bit-identidade em modo padrão (20.000
seeds, seed_base 1000000) contra uma cópia do commit anterior **com o
fix de determinismo do mulligan (ver achado abaixo) já aplicado** —
isolando exatamente o efeito deste porte: **0/20000 mismatches**.
Regressão de 20.000 partidas em modo de resiliência: 0 exceções, 0
comandantes presos no cemitério. 6 testes dirigidos: (1) `remove_
permanent` no comandante — não presa no cemitério; (2) permanente
comum vai pro cemitério normalmente; (3) contra-ataque intercepta o
cast, mana/taxa já gastos, ela nunca entra em campo; (4) `try_smart_
opponent_wipe` inclui o comandante nos alvos; (5) wipe de artefato zera
Treasures agregados; (6) `simulate_one(seed)` é determinístico entre
execuções (confirma o fix do achado abaixo).

**Resultado:** porte limpo, sem impacto numérico (estrutural, como
Ur-Dragon/Hei Bai/Ulalek/Nekusar), mas a validação rigorosa achou 2
bugs REAIS pré-existentes totalmente não relacionados a CR 903.9a — ver
as 2 seções abaixo.

## Achado real ADICIONAL, não relacionado a CR 903.9a: `mulligan()` não era determinística — bug pré-existente sério — 2026-09-21

**Gatilho:** ao preparar a validação de bit-identidade do porte acima
(mesmo protocolo rigoroso usado em todos os outros decks — comparar
`simulate_one(seed)` antes/depois da mudança), notei que `simulate_one`
usava DUAS fontes de aleatoriedade diferentes: um `random.Random(seed)`
local só pro embaralhamento INICIAL da biblioteca, e o módulo GLOBAL
`random` (função solta `random.shuffle`, sem seed própria) pra
reembaralhar a biblioteca sempre que um 2º+ mulligan acontecia dentro
de `mulligan()`. **Confirmado ao vivo, rodando a MESMA seed 2 vezes em
processos com estado global de `random` diferente entre as chamadas:
953/5.000 seeds (19,1%) retornavam resultados DIFERENTES** — ou seja,
quase 1 em cada 5 partidas simuladas deste deck nunca foi de verdade
reproduzível por seed, incluindo qualquer `run_batch`/análise anterior
já reportada em `goldfish-log.md` deste deck.

**Corrigido:** adicionado `rng: Optional[random.Random] = None` ao
`GameState` (mesmo padrão já usado nos outros 11 decks desta sessão) —
`simulate_one` agora guarda `state.rng = random.Random(seed)` e TODA
aleatoriedade do jogo (embaralhamento inicial E reembaralhamentos de
mulligan) passa por essa mesma fonte seedada. Reconfirmado via grep que
`random.` só era usado nesses 2 pontos no arquivo inteiro — nenhum
outro ponto do motor tinha o mesmo problema.

**Validação:** teste dirigido rodando `simulate_one(seed)` 2x com
estado global de `random` randomizado entre as chamadas (`random.
seed(os.urandom(8))`) — 0/N resultados diferentes depois do fix (era
953/5000 antes). Bit-identidade do porte de CR 903.9a/modo de
resiliência comparada contra uma cópia do commit anterior **com o
mesmo fix de determinismo já aplicado** (pra isolar exatamente o efeito
do porte de resiliência, sem contaminação deste achado): **0/20000
mismatches** em modo padrão.

**Resultado:** achado sério e completamente independente do CR 903.9a
— mesma categoria de "bug pré-existente descoberto pela rigor da
validação" já vista no loop infinito do Maralen nesta sessão. Todo
`run_batch`/goldfishing anterior deste deck específico pode ter tido
resultados não totalmente reproduzíveis quando mulligans aconteciam;
daqui pra frente `simulate_one(seed)` é 100% determinístico.

## Achado real ADICIONAL: `state.life` nunca existiu neste arquivo — 2026-09-21

**Gatilho:** ao implementar `try_smart_opponent_attack` (categoria
"ataque de oponente" do modo de resiliência, que desconta de
`state.life`), a 1ª rodada de smoke-test crashou com `AttributeError:
'GameState' object has no attribute 'life'`. Investigado: este arquivo
**nunca rastreou a vida do próprio jogador em NENHUM momento** — nem
fetches nem shock lands descontam vida (diferente de TODOS os outros
11 decks desta sessão, que sempre tiveram `state.life` desde suas
respectivas criações). Simplificação pré-existente real do arquivo, não
um bug introduzido por mim — fora de escopo investigar/corrigir a
ausência de custo de vida de fetch/shock agora (não relacionado a CR
903.9a).

**Corrigido (aditivo, não muda nada pré-existente):** adicionado
`life: int = 40` ao `GameState`, mesma convenção dos outros 11 decks —
usado SÓ pela nova categoria de ataque de oponente. Nenhum outro ponto
do arquivo lê ou escreve este campo, então adicioná-lo não altera
NENHUM comportamento de modo padrão (confirmado pela bit-identidade
0/20000 acima, que já cobre este período).

## Auditoria oráculo-por-oráculo completa — 2026-09-13

Pedido direto do usuário, extensão pra todos os decks do repositório de
uma auditoria já feita no Megatron: reler o oráculo real (Scryfall) de
TODAS as 63 cartas não-terreno + 20 terrenos + comandante, comparar
cláusula-por-cláusula contra o código já existente (que já tinha passado
por uma varredura na própria construção — ver seção acima), e corrigir
qualquer implementação parcial. Diferente da varredura original (que
pegava so' tags/nomes NUNCA referenciados em lugar nenhum), esta passa
pega também tags que SÃO referenciadas mas cuja implementação cobre só
PARTE do oráculo real da carta.

**9 gaps reais encontrados e corrigidos** (nenhum exigiu adicionar/cortar
carta, só corrigir como habilidades já presentes são modeladas):

1. **Arcane Signet / Talisman of Dominance / Tablet of Discovery** —
   as 3 produzem mana colorida real (identidade do comandante / U-B /
   R), mas só entravam em `rocks_mana()` (mana genérica total) — nunca
   em `color_sources()`. Resultado: o motor podia recusar conjurar uma
   mágica colorida (ex.: Counterspell `UU`) mesmo com mana suficiente
   via rocks pra pagar. Corrigido em `color_sources()`.
2. **Grixis Panorama** — oráculo real é `{1}, T, Sacrifice: busca...`
   (custo extra de 1 mana), mas compartilhava a mesma tag
   `sac_fetch_ubr` da Seething Landscape (`T, Sacrifice`, sem custo
   extra) e nunca pagava o `{1}`. Corrigido: crackeia só se sobrar 1
   mana; senão fica em campo batendo por `{C}`.
3. **Big Score / Unexpected Windfall / Thrill of Possibility / Sazacap's
   Brew / Demand Answers** — todas têm "as an additional cost to cast
   this spell, discard a card" (custo obrigatório, não efeito). O motor
   deixava conjurar mesmo com a mágica sendo a ÚNICA carta na mão (custo
   impossível de pagar = mágica não pode ser conjurada). Corrigido com
   guarda em `can_cast()`.
4. **Fists of Flame** — já documentado como limitação conhecida na
   seção "Aproximações documentadas" abaixo (+1/0 fixo em vez de "+1/0
   pra cada carta comprada este turno"). Corrigido de verdade agora:
   novo campo `cards_drawn_this_turn` (resetado por turno, incrementado
   em `draw_cards()`), usado no lugar do fixo `add=1`.
5. **Frantic Search** — os 2 draws faziam `append` direto na mão sem
   passar por `draw_cards()` (undercounta `cards_drawn_extra` e o novo
   `cards_drawn_this_turn`, quebrando a sinergia com o Fists of Flame
   acima). Corrigido pra usar `draw_cards()`.
6. **Frantic Search (descarte)** — o sort do descarte usava `-mv`
   ascendente, que descarta as 2 cartas de MAIOR custo, invertido em
   relação à convenção do resto do arquivo ("pior" = menor mv, ver
   `discard_worst_and_draw`). Corrigido pra descartar as de menor mv.
7. **Firebender Ascension** (token Soldado com Firebending 1) — a tag
   `firebending1` só contava pra quest counters, nunca gerava o {R} que
   o próprio "whenever this attacks, add R" concede de verdade.
   Generalizado o bônus de mana de combate (antes só hardcoded pra
   Firebending 2 da Azula) pra qualquer atacante com firebending1/2.
8. **Sazacap's Brew** (gift) — o gift era recusado por padrão pra evitar
   dar um Fish 1/1 tapped ao oponente. Mas este motor não modela NENHUMA
   desvantagem de tabuleiro de oponente (sem bloqueio, sem interação
   deles em lugar nenhum do arquivo) — dar o Fish é estritamente melhor
   (ganha +2/0 de graça, sem custo real mensurável aqui). Corrigido pra
   sempre prometer o gift.
9. **Lunar Frenzy** (`{X}{R}`, regra 706.10/601.2b) — X era calculado
   como `remaining_mana(state)` pro tamanho do pump, mas NUNCA
   deduzido do mana disponível — o pump saía de graça, deixando o X
   "reaproveitável" pro resto do turno (mana fantasma). Corrigido: X é
   gasto de verdade nos casts pagos (`cast_single_target_spell`,
   `cast_via_flashback`); e X = 0 (regra 601.2b) nos casts de graça
   (`cast_free_instant_sorcery`, ex.: Torrential Gearhulk puxando ele do
   cemitério).

Mais 1 correção de precisão sem efeito prático no pool atual: a redução
de custo do Nightscape Familiar ("blue spells and red spells") incluía
`or not colors` (reduziria magia incolor também) — nenhuma carta desta
lista é incolor, então era inerte, mas incorreta por leitura literal do
oráculo; removida.

**Validação:** smoke test (87 nomes no `CARD_DB`, 99 cartas na
`BASE_LIBRARY`, 0 desconhecidas, 0 duplicatas) + 2.000 partidas + 20.000
partidas de regressão, 0 exceções em ambas. Testes unitários dirigidos
confirmaram cada uma das 9 correções disparando (rocks contam como fonte
colorida, Panorama fica em campo sem mana e crackeia com 1 sobrando,
`can_cast` recusa custo-de-descarte com mão vazia, Lunar Frenzy zera o
mana restante ao pagar X, Fists of Flame escala com `cards_drawn_this_turn`
real). Distribuição de dano ficou mais alta na cauda extrema (média subiu
de 506.7→1875.3 em 2.000 partidas, mediana estável ~40-43) — esperado,
já que os gaps corrigidos (mais mana colorida disponível, X realmente
pago, Fists escalando) alimentam ainda mais o combo real Zada+Veyran+
Storm-Kiln Artist já documentado abaixo, não uma mudança de comportamento
típico.


Pedido direto do usuário (2026-09-01): *"Quais decks faltam para fecharmos?"*
→ *"Pode começar com o Kutzil"* (feito) → continuação natural pros outros 3
decks sem simulador desta pasta. Azula é o segundo (construção do zero,
não auditoria de arquivo existente). Mesma disciplina de "compile TUDO"
desta sessão.

**Fonte de dados:** oráculo real das 84 cartas não-básicas + comandante,
buscado ao vivo via Scryfall (`POST /cards/collection` em 2 lotes +
`/cards/named` pros 2 MDFCs e pra "Seething Song" isolada), não memória
nem só a `auditoria.md` anterior (boa, mas escrita antes desta leitura
linha-a-linha). A `auditoria.md` já tinha documentado a ambiguidade de
nome entre "Seething Song" (clássica, C21) e "Blazing Firesinger //
Seething Song" (MDFC "Prepare", SOS) — confirmado de novo aqui, IDs
diferentes, cartas físicas distintas.

**Arquitetura:** lista de nomes (`state.battlefield` como lista de
strings), igual à maioria dos simuladores desta sessão — não objetos
`Permanent` como Toph/Kutzil, porque este deck **não tem contadores
persistentes em criaturas** (nem +1/+1 counters, nem estado que sobrevive
de um turno pro outro). Como o combate aqui é goldfish (sem bloqueio),
"qual criatura específica recebeu qual bônus" nunca importa pro dano
total — só o poder agregado do ataque importa. Por isso os pumps de
alvo-único usam um dicionário leve `creature_power_mods` (nome →
{"add", "mult"}, resetado a cada turno), em vez de contadores reais.

**Legenda:**
- ✅ **Implementado** — efeito real no código, local citado.
- 📊 **N/A estrutural** — sem oponente real modelado neste goldfish solo,
  mesma convenção de toda a sessão.
- 🐛 **Achado e corrigido durante a própria construção** — gap que passou
  no primeiro rascunho e foi achado numa varredura automatizada, aplicada
  ANTES de considerar o deck pronto (mesmo método usado nos outros 14
  simuladores desta sessão, incluindo o Kutzil).

## 🐛 5 gaps achados e corrigidos durante a construção

Depois do primeiro rascunho completo (regressão de 5.000 partidas já
passando, 0 exceções), rodei a mesma varredura de "tag definida em
`add()` mas nunca lida em nenhum dispatch" — a maioria dos "órfãos"
detectados eram falsos positivos (despachados por checagem direta de
NOME em `state.battlefield`, não por tag, ex.: `magecraft_draw`,
`cost_reduce_ur`, `zada_copy_engine`). **5 eram gaps reais**, e um deles
(#1) era o mais grave possível — zerava o motor inteiro do comandante:

1. **🔴 O comandante nunca entrava em campo.** `BASE_LIBRARY` corretamente
   tem só as 99 cartas de deck (Azula fica na zona de comando, não
   embaralhada — mesmo padrão do Kutzil/Megatron), mas eu tinha
   **esquecido de escrever o passo que conjura a partir da zona de
   comando** — `try_cast_permanents()` só varre `state.hand`, e Azula
   nunca está lá. Resultado: em 500 partidas de teste, Azula entrava em
   campo em **0**. Sem Azula em campo, Firebending e o gatilho de cópia
   dela (o motor central do deck) nunca disparavam — `azula_copy_events_total`
   também era 0 em 2.000 partidas seguidas. Corrigido com
   `try_cast_commander()`, chamada explicitamente no início do turno E de
   novo depois dos rituais/rocks (pode destravar depois de mais mana).
   Depois do fix: Azula em campo até o turno 10 em **474/500** partidas
   (~95%), `azula_copy_events_total` média 1.7-1.8.
2. **Blazing Firesinger // Seething Song** — a ETB da frente ("this
   creature enters prepared") nunca setava `state.firesinger_prepared =
   True`. O motor pra *usar* a preparação (`try_cast_nontarget_value()`,
   pagar {2}{R} e conjurar uma cópia de Seething Song por RRRRR) já
   estava escrito desde o rascunho, mas era código morto — a flag nunca
   virava `True`. Corrigido na ETB.
3. **Archmage of Runes** — *"Whenever you cast an instant or sorcery
   spell, draw a card."* Só o Magecraft do Archmage Emeritus (cast OU
   copy) estava no `on_spell_event()`; o gatilho do Archmage of Runes (só
   CAST, diferente do Magecraft) nunca disparava. Corrigido — inclusive
   dobrado pela Veyran (é um triggered ability de um permanente causado
   por conjurar instant/sorcery, mesma lógica documentada no topo do
   arquivo).
4. **Stormcatch Mentor (Prowess)** — *"Whenever you cast a noncreature
   spell, this creature gets +1/+1 until end of turn."* Tag `prowess`
   existia, nunca lida em lugar nenhum. Corrigido com `trigger_prowess()`,
   chamado em todo caminho de conjuração de spell não-criatura (permanente
   e instant/sorcery) — só dobra via Veyran quando o spell é
   instant/sorcery (Prowess dispara pra QUALQUER não-criatura, mas o
   texto da Veyran é específico pra instant/sorcery).
5. **A carta "Flashback"** ({R}, *"target instant/sorcery card in your
   graveyard gains flashback until end of turn, flashback cost = mana
   cost"*) — 100% código morto, gastava mana sem fazer nada. Corrigido:
   concede + conjura de imediato o instant/sorcery de maior mv castável
   no cemitério (única janela real em que a flashback concedida existe).

**Bônus (não veio da varredura, achado por leitura direta ao implementar
#5):** o flashback IMPRESSO do próprio **Bulk Up** ({4}{R}{R}, distinto
do custo impresso {1}{R} e da carta "Flashback" acima) também estava sem
dispatch — corrigido com `try_bulk_up_flashback()`, chamado 1x por turno
no fim do main phase 2 se sobrar mana de verdade.

**Bug real achado DEPOIS de corrigir os gaps acima** (não veio da
varredura de tags, veio de um outlier estatístico numa regressão): a
regra 706.10 do X ("a copy of a spell has the same value of X as the
spell it's copying") não estava sendo respeitada — `resolve_single_target_effect()`
recalculava `remaining_mana(state)` de novo a cada cópia do Lunar Frenzy
via Zada, e como cada cópia também gera Treasures via Storm-Kiln Artist
(efeito colateral do próprio `on_spell_event`), o X ficava cada vez maior
a cada cópia dentro da MESMA conjuração — bola de neve. Corrigido:
`x_value` calculado 1x no cast original, propagado (mesmo valor) pra
todas as cópias da mesma conjuração — teste unitário dedicado
(`test_azula_gaps.py` caso #5... ver `test_azula_core.py` caso #5).

Validado com 2 baterias de testes unitários (7 + 6 = 13 testes isolados,
todos passando) + regressão repetida a cada rodada de correção (seeds
2.000.000+, 3.000.000+, 5.000.000+, turns=10, **0 exceções** em todas —
inclusive uma sweep final de 20.000 partidas, ~18.5s, 0 exceções).

## Motor central verificado

- **Storm real** (`spells_cast_this_turn`) — Grapeshot: dano = 1 +
  magias conjuradas ANTES dela no turno (contador incrementado só em
  CAST, não em COPY — testado).
- **Magecraft dobrado pela Veyran** — Archmage Emeritus (compra),
  Storm-Kiln Artist (Treasure), o próprio pump da Veyran, **e também os
  gatilhos do Zada e da Azula** (ambos são "triggered ability de um
  permanente que controlo, causada por conjurar/copiar instant ou
  sorcery" — a mesma cláusula da Veyran que reconhecidamente dobra o
  próprio Magecraft dela por ruling oficial). Não dobra Storm (habilidade
  da magia, não de um permanente) nem Prowess quando o spell não é
  instant/sorcery. Testado isoladamente (2 fontes de Magecraft + Zada +
  Archmage of Runes).
- **Zada, Hedron Grinder** — magia de alvo único mirando só Zada copia
  pra cada OUTRA criatura (each copy targets a different one) — testado
  com e sem Veyran (Veyran = 2 gatilhos independentes do Zada, cada um
  com seu próprio "different" — as 2 batches de cópias PODEM repetir alvo
  entre si, já que são resoluções separadas — mult=64 documentado como
  consequência real e correta de empilhar 3 magias "double power"
  através do motor Zada+Veyran, não um bug).
- **Fire Lord Azula (comandante)** — Firebending 2 (RR ao atacar) +
  cópia de magia conjurada durante o ataque, ambos testados; achado #1
  acima documenta o bug que zerava isso inteiro.

## Estrutural (📊, sem oponente real — não julgamento de valor)

- **Counterspell / Wash Away / An Offer You Can't Refuse** — precisam de
  spell de oponente pra contar.
- **Chaos Warp / Snap** — remoção/bounce sem alvo de oponente real.
- **Innocent Blood** — Regra 1 da sessão: *"each player sacrifices a
  creature"* é simétrico sem oponente modelado → só conta como
  `interaction_plays`, sem sacrifício real executado (mesmo atingindo a
  nós mesmos também na regra real).
- **Chandra's Ignition** — mesma Regra 1: *"target creature you control
  deals damage... to each OTHER creature and each opponent"* atingiria
  nossas próprias outras criaturas também (sem oponente pra também
  sofrer) — só conta o dano proxy representando "each opponent", sem
  destruir nossas próprias criaturas.
- **Kediss, Emberclaw Familiar** — *"whenever a commander you control
  deals combat damage to an opponent, it deals that much damage to each
  OTHER opponent"* — este arquivo usa dano proxy FLAT (sem contagem de
  N-oponentes, convenção da maioria dos simuladores desta sessão,
  diferente da premissa específica de mesa-de-4 do Megatron) — a
  cláusula de replicação não tem número pra manifestar no modelo flat; o
  corpo 1/1 dele soma poder de ataque normalmente.
- **Exotic Orchard** — leitura literal do oráculo ("mana de uma cor que
  um terreno de OPONENTE poderia produzir"): 0 terrenos de oponente
  modelados → produz 0 mana de verdade. Não é julgamento de valor, é a
  leitura correta da regra com 0 fontes qualificando.
- **Gingerbrute** — `{2},{T},Sacrifice: gain 3 life` não implementado —
  este arquivo não rastreia vida própria (nenhuma outra carta do deck
  depende de limiar de vida), sacrificar um atacante 1/1 haste por um
  recurso não modelado nunca teria valor real pra medir.
- **Baral, Chief of Compliance** — o draw-then-discard ao CONTRAR uma
  mágica precisa de spell de oponente sendo contrada — 📊, só a redução
  de custo dele é real (essa está implementada).

## Aproximações documentadas (reais, não inventadas)

- **Firebender Ascension** (quest counters via "ataque causa uma
  triggered ability disparar") — aproximado: cada permanente com
  Firebending que ataca conta 1 quest counter; ao acumular 4, "copia" um
  desses gatilhos ≈ +2 de dano proxy. Mesmo padrão de aproximação
  documentada do Ba Sing Se no Kutzil.
- ~~**Fists of Flame** (+1/0 por carta comprada este turno) — aproximado
  como +1/0 fixo~~ — **corrigido** na auditoria oráculo-por-oráculo de
  2026-09-13 (ver seção no topo do arquivo): agora escala de verdade com
  `cards_drawn_this_turn`.
- **Reiterate / Narset's Reversal** — usados só como finalizador do
  Grapeshot (copiam o storm burn já resolvido uma vez cada, no fim do
  turno) — não generalizados como copiadores de qualquer spell nem com
  loop de buyback recursivo indefinido (decisão de escopo documentada).
- **Opal Palace** (bônus de contadores no comandante recastado da zona de
  comando, proporcional a quantas vezes já foi conjurado) — não
  implementado; exigiria o comandante morrer/voltar pra zona de comando,
  cenário raro sem remoção de oponente neste goldfish solo.

---

## Resumo numérico

- **84 cartas não-básicas + comandante**, 99 na biblioteca real de jogo
  (`lista.md`).
- **🐛 5 gaps achados e corrigidos na própria varredura de construção**
  (+ 1 bug real de regra 706.10 achado por análise de outlier estatístico,
  + 1 achado bônus do flashback do Bulk Up).
- **✅ ~65 cartas/cláusulas com efeito real implementado e testado.**
- **📊 ~8 cartas/cláusulas estruturais confirmadas** (opponent-dependent
  genuíno, mesma convenção de toda a sessão).

## 2026-11-11 — Exotic Orchard: conferência do oráculo contra o simulador

Oráculo (scryfall-cache): `{T}: Add one mana of any color that a land an opponent controls could produce.` 🐛 **proxy aplicado por decisão do usuário** (`EXOTIC_ORCHARD_PROXY`: fonte das cores da identidade, U, B, R); antes: o simulador tratava a Exotic Orchard como terreno SEM cor nenhuma (`produces=set()`, leitura literal do oráculo com 0 terrenos de oponente). Números e validação: `goldfish-log.md` (seção de 2026-11-11).

## 2026-12-14 — Política do terreno do T1 (Regra 23, estendida)

Não é carta nova nem texto de oráculo: é política de escolha do terreno do T1 no simulador (Regra #10 do `CLAUDE.md`, motor e não carta). Números, escopo e o que não foi coberto: `resultados-ab/2026-12-14-politica-terreno-t1/LEIAME.md` e `goldfish-log.md` (seção de 2026-12-14).
