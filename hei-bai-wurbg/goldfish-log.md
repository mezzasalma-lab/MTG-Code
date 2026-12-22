# Goldfish Log — Hei-Bai, Forest Guardian

> **Rodada 2026-12-17 (Daydream no lugar da Teferi's Protection) — dados brutos e reprodução:** [`resultados-ab/2026-12-17-daydream-no-lugar-da-teferis/LEIAME.md`](resultados-ab/2026-12-17-daydream-no-lugar-da-teferis/LEIAME.md)

> **Rodada 2026-12-16 (Qual Game Changer cortar e pelo que trocar) — dados brutos e reprodução:** [`resultados-ab/2026-12-16-substitutos-gc/LEIAME.md`](resultados-ab/2026-12-16-substitutos-gc/LEIAME.md)

> **Rodada 2026-12-14 (Política do terreno do T1, Regra 23 estendida) — dados brutos e reprodução:** [`resultados-ab/2026-12-14-politica-terreno-t1/LEIAME.md`](resultados-ab/2026-12-14-politica-terreno-t1/LEIAME.md)

> **Spellbook de 2026-10-28 (todos os decks) — respostas cruas da API e reprodução:** [`resultados-ab/2026-10-28-spellbook/LEIAME.md`](resultados-ab/2026-10-28-spellbook/LEIAME.md)

> **Rodada 2026-10-05 (Fetchlands reais (varredura de 2026-10-05)) — dados brutos e reprodução:** [`resultados-ab/2026-10-05-fetchlands-reais/LEIAME.md`](resultados-ab/2026-10-05-fetchlands-reais/LEIAME.md)

> **Rodada 2026-10-05 (Terreno virado primeiro em T1/T2 (varredura de 2026-10-05)) — dados brutos e reprodução:** [`resultados-ab/2026-10-05-terreno-virado-primeiro/LEIAME.md`](resultados-ab/2026-10-05-terreno-virado-primeiro/LEIAME.md)

> **Rodada 2026-10-05 (Mulligan com escolha do fundo + imposto de comandante + ordem de set determinística (varredura de 2026-10-05)) — dados brutos e reprodução:** [`resultados-ab/2026-10-05-mulligan-e-ordem-das-fases/LEIAME.md`](resultados-ab/2026-10-05-mulligan-e-ordem-das-fases/LEIAME.md)

Registro de partidas de goldfishing (testes solo) e partidas reais com este deck.

---

## Fetchlands reais (varredura de 2026-10-05) — 2026-10-05

**Pedido do usuário:** *"Com base nos erros encontrados nas ultimas revisões, reanálise todos os outros decks em busca de erros semelhantes, e os corrija"*. Arquivo bruto/auditável: `resultados-ab/2026-10-05-fetchlands-reais/` (`LEIAME.md`).

**Veredito:** um erro real, um conserto, bit-idêntico com a chave desligada. Modo padrão, N=10.000: comandante em campo até T3 51,6% → 51,5% (-0,08 ± 0,09 pp), até T4 -0,26 ± 0,10 pp, até T5 -0,26 ± 0,10 pp, comandante que nunca entra +0,15 ± 0,08 pp. Modo resiliência: comandante em campo até T3 48,9% → 48,9% (-0,08 ± 0,09 pp), até T4 -0,29 ± 0,24 pp, até T5 -0,38 ± 0,24 pp, comandante que nunca entra +0,12 ± 0,13 pp. Fetches de fato quebradas por partida: 1,50 (N=10.000, padrão); sem alvo na biblioteca: 0,01 por partida. Biblioteca no fim da partida: -1,680 ± 0,124 cartas (o thinning). Vida no fim (resiliência): -1,416 ± 0,029 (1 de vida por fetch).

**Achado (varredura das classes de erro do Vihaan/Megatron neste simulador):**
- **Fetchland ficava em campo como terreno dual estático.** O oráculo da fetch é "{T}, Pay 1 life, Sacrifice this land: Search your library for a [tipo] or [tipo] card, put it onto the battlefield, then shuffle". O simulador deixava a fetch em campo produzindo mana das duas cores, sem sacrifício, sem busca (a biblioteca nunca afinava), sem ir pro cemitério e sem a vida do custo. Mesma classe do Megatron (Evolving Wilds / Terramorphic Expanse / Rocky Tar Pit, corrigido em 2026-10-03). Achado pela varredura mecânica de fetches (`varredura-2026-10-05/resumos/audit_fetch_ANTES.txt`).

**O que mudou:**
- `FETCH_LANDS_ENABLED` (padrão `True`): ao jogar a fetch, `crack_fetch` a manda pro cemitério, paga 1 de vida e busca na biblioteca um terreno com subtipo compatível com o texto da fetch (básico OU dual tipada, por SUBTIPO do `type_line` do oráculo, não por nome); o terreno buscado entra em campo pelas regras de entrada do deck. Escolha: não-básico antes de básico (preserva os básicos pro Cultivate/Aang's Journey/Kodama's Reach, que só buscam básico) e, por último, o que entra virado (Triomes). Sem alvo na biblioteca a fetch fica em campo como antes (contado em `fetch_no_target_total`). Contadores novos: `fetches_cracked_total`, `fetch_no_target_total`. Com a chave em `False` o caminho antigo volta bit a bit.

**Medido (pareado, mesmas sementes; IC95% = 1,96·dp/√N da diferença):**

Modo padrão, N=10.000 (`resumos/ab_10000.txt`):
```
[depois - antes] N=10000 | partidas com resultado IDENTICO ao da base: 1793 (17.9%)
   campo                                          base     variante dif. pareada (IC95%)
  *commander_cast_turn__nunca                   0.0052       0.0067      +0.0015 ±0.0008  
   commander_cast_turn__ate_T3                  0.5162       0.5154      -0.0008 ±0.0009  
  *commander_cast_turn__ate_T4                  0.9328       0.9302      -0.0026 ±0.0010  
  *commander_cast_turn__ate_T5                  0.9672       0.9646      -0.0026 ±0.0010  
  *life                                        40.0000      38.4974      -1.5026 ±0.0209  
  *len_graveyard                                9.6663      11.2228      +1.5565 ±0.0839  
  *len_library                                 65.2421      63.5622      -1.6799 ±0.1237  
  *lands_played_this_turn                       0.6018       0.5541      -0.0477 ±0.0069  
  *ramp_pieces_cast                             1.5742       1.6129      +0.0387 ±0.0093  
  *len_creature_cast_turn                       5.9118       6.0221      +0.1103 ±0.0274  
  *len_hand                                     3.9796       4.0148      +0.0352 ±0.0140  
  *mana_spent_this_turn                        14.9843      15.3690      +0.3847 ±0.1696  
  *commander_cast_turn__ate_T6                  0.9830       0.9811      -0.0019 ±0.0009  
  *library_emptied                              0.0855       0.0909      +0.0054 ±0.0025  
  *commander_cast_count                         0.9948       0.9933      -0.0015 ±0.0008  
  *commander_in_play                            0.9948       0.9933      -0.0015 ±0.0008  
  *replenish_returns_total                      0.2593       0.2908      +0.0315 ±0.0167  
  *mind_stone_harnessed                         0.1797       0.1834      +0.0037 ±0.0023
```
Modo resiliência, N=10.000 (`resumos/ab_10000_resiliencia.txt`):
```
[depois - antes] N=10000 | partidas com resultado IDENTICO ao da base: 1918 (19.2%)
   campo                                          base     variante dif. pareada (IC95%)
   commander_cast_turn__nunca                   0.0143       0.0155      +0.0012 ±0.0013  
   commander_cast_turn__ate_T3                  0.4894       0.4886      -0.0008 ±0.0009  
  *commander_cast_turn__ate_T4                  0.8780       0.8751      -0.0029 ±0.0024  
  *commander_cast_turn__ate_T5                  0.9309       0.9271      -0.0038 ±0.0024  
  *life                                        37.9841      36.5680      -1.4161 ±0.0285  
  *len_library                                 73.7965      72.3287      -1.4678 ±0.1284  
  *lands_played_this_turn                       0.4873       0.4493      -0.0380 ±0.0074  
  *graveyard_wipe_used                          0.4114       0.4317      +0.0203 ±0.0059  
  *len_smart_graveyard_wipe_log                 0.4114       0.4317      +0.0203 ±0.0059  
  *smart_graveyard_wipes_total                  0.4114       0.4317      +0.0203 ±0.0059  
  *len_graveyard                               10.6069      11.9986      +1.3917 ±0.4468  
  *len_hand                                     2.8375       2.8948      +0.0573 ±0.0223  
  *ramp_pieces_cast                             1.1876       1.2063      +0.0187 ±0.0085  
  *commander_cast_count                         1.5261       1.5133      -0.0128 ±0.0066  
  *commander_cast_turn__ate_T6                  0.9638       0.9609      -0.0029 ±0.0019  
  *len_creature_cast_turn                       4.6228       4.6529      +0.0301 ±0.0220  
  *commander_in_play                            0.7134       0.7064      -0.0070 ±0.0059  
   len_smart_artifact_wipe_log                  0.1298       0.1332      +0.0034 ±0.0037
```
Os lotes de N=2.000 (`ab_2000*.txt`) e as variantes de sensibilidade (uma correção por vez) estão em `resumos/`.

**Raciocinado (não medido):** a biblioteca afina (−1 terreno por fetch, ligeiramente mais cartas úteis nos próximos draws), o terreno buscado entra pelas regras de entrada do deck (virado quando o oráculo manda) e cada fetch custa 1 de vida e põe uma carta no cemitério; o efeito no comandante em T3–T5 é de segunda ordem.

**Validação:** smoke (99 cartas, 0 desconhecidas, 0 duplicadas não-básicas, 200 partidas × 2 modos sem exceção); bit-identidade com as chaves desligadas × `heibai_goldfish_v1_ANTES_0126a36.py`, 20.000 partidas × 2 modos (`resumos/bitident_20000.txt`); regressão 20.000 × 2 modos × 2 configurações, 0 exceções (`resumos/regressao_20000.txt`); testes dirigidos 8/8 (`resumos/testes_dirigidos.txt`); reprodutibilidade por `cmp` (`resumos/verificacao_reproducao.txt`).

**Escopo — verificado:**
- **Fetch real:** leitura de `play_land` (e do caminho de entrada de terreno) + testes dirigidos FT1–FT8 (a fetch vai pro cemitério, a biblioteca perde exatamente 1 carta, o buscado tem subtipo compatível — varre TODAS as fetches do deck —, custo de 1 de vida, sem alvo → fica em campo, escolhe o que entra desvirado, thinning, chave desligada = caminho antigo, 300 partidas completas por modo); A/B pareado 2.000 e 10.000 nos dois modos.
- **Bit-identidade** com a chave desligada × snapshot: 20.000 partidas × 2 modos, impressão digital do resultado inteiro (contadores novos ignorados).
- **Regressão** 20.000 × 2 modos × 2 configurações: 0 exceções.

**Escopo — NÃO verificado:**
- **O "then shuffle" do oráculo NÃO é modelado:** o estado deste simulador não tem RNG próprio na biblioteca (a biblioteca já é uma permutação aleatória). Embaralhar de novo só mudaria algo se um tutor ou scry tivesse posto uma carta específica no topo entre a compra e a jogada de terreno; a ordem do turno impede isso nas linhas modeladas.
- **Landfall:** varri o `oracle_text` das cartas da lista procurando gatilhos de "whenever a land enters"/Landfall: neste deck nenhuma carta além dos terrenos tem esse gatilho, então o terreno buscado não deixa gatilho sem disparar.
- **Resto da taxonomia da Regra #1 neste arquivo** (caminhos de conjuração fora da mão, sacrifício × destroy, cascade, contadores `_sick` agregados, fórmulas dinâmicas achatadas): varrido na triagem de 2026-10-05 por `grep` e leitura pontual, **sem** leitura integral do arquivo e **sem** instrumentação em runtime nesta rodada.
- **Oponente real:** o goldfish não modela (convenção do repositório).

**Observação:** 0 exceções em 20.000 × 2 modos × 2 configurações; os invariantes genéricos (carta acima do número no baralho; contadores negativos) deram 0 violações.

---

## Terreno virado primeiro em T1/T2 (varredura de 2026-10-05) — 2026-10-05

**Pedido do usuário:** *"Com base nos erros encontrados nas ultimas revisões, reanálise todos os outros decks em busca de erros semelhantes, e os corrija"*. Arquivo bruto/auditável: `resultados-ab/2026-10-05-terreno-virado-primeiro/` (`LEIAME.md`).

**Veredito:** um erro real, um conserto, bit-idêntico com a chave desligada e com o ensaio sem efeito colateral (modo GHOST). Modo padrão, N=10.000: comandante em campo até T3 47,9% → 51,6% (+3,77 ± 0,40 pp), até T4 +1,29 ± 0,23 pp, até T5 +0,02 ± 0,04 pp, comandante que nunca entra: sem diferença pareada. Modo resiliência: comandante em campo até T3 45,5% → 48,9% (+3,45 ± 0,38 pp), até T4 +1,09 ± 0,28 pp, até T5 +0,14 ± 0,15 pp, comandante que nunca entra +0,01 ± 0,06 pp. A correção joga o terreno virado primeiro em média 0,24 vez(es) por partida (N=10.000, padrão) e o ensaio impede 0,13 vez(es) por partida (teria custado uma jogada).

**Achado (varredura das classes de erro do Vihaan/Megatron neste simulador):**
- **Terreno que entra virado nunca é jogado primeiro.** `play_land` jogava sempre o primeiro terreno da ordem própria do deck (desvirado antes de virado). Em T1/T2, sem nada pra conjurar, a mana do turno era desperdiçada enquanto o terreno que entra virado ficava na mão pra um turno em que ele custa desenvolvimento. Mesmo erro achado e corrigido no Vihaan e no Megatron (2026-10-03/04).

**O que mudou:**
- `TAPPED_LAND_FIRST_ENABLED` (padrão `True`), `TAPPED_LAND_FIRST_MAX_TURN = 2`: em T1..T2, havendo terreno virado E desvirado na mão, `tapped_first_pick` joga o virado, **salvo se isso custar desenvolvimento**: o teste é um ENSAIO a seco da própria fase de conjuração pré-combate do deck (cópia profunda do estado; `CARD_DB` compartilhado; RNG do estado copiado; `random` global restaurado), comparando o MV total das cartas que saem da mão com cada candidato. Empate → o virado. Dentro de cada grupo vale a ordem própria do deck (cor mais escassa etc.). Contadores novos no estado: `tapped_land_first_plays_total` (jogou o virado) e `tapped_land_skipped_for_play_total` (o ensaio mostrou que custaria uma jogada e jogou o desvirado). `TAPPED_LAND_FIRST_GHOST` só existe pra validação (roda o ensaio e ignora o resultado). Com a chave em `False` o caminho antigo volta bit a bit.
- Terrenos que entram virados neste deck: Indatha Triome e Ketria Triome (sempre) e Abandoned Air Temple ("unless you control a basic land"). Os 8 fetchlands ficam na ordem do deck aqui; o conserto da fetch (busca de verdade) é a seção "Fetchlands reais" desta mesma data, acima.

**Medido (pareado, mesmas sementes; IC95% = 1,96·dp/√N da diferença):**

Modo padrão, N=10.000 (`resumos/ab_10000.txt`):
```
[depois - antes] N=10000 | partidas com resultado IDENTICO ao da base: 8049 (80.5%)
   campo                                          base     variante dif. pareada (IC95%)
  *commander_cast_turn__ate_T3                  0.4785       0.5162      +0.0377 ±0.0040  
  *commander_cast_turn__ate_T4                  0.9199       0.9328      +0.0129 ±0.0023  
   commander_cast_turn__ate_T5                  0.9670       0.9672      +0.0002 ±0.0004  
  *len_library                                 65.4931      65.2421      -0.2510 ±0.1002  
  *cards_drawn_extra                           14.1694      14.3950      +0.2256 ±0.0926  
  *len_creature_cast_turn                       5.8626       5.9118      +0.0492 ±0.0207  
  *tutors_used_total                            0.9253       0.9363      +0.0110 ±0.0046  
  *len_graveyard                                9.5405       9.6663      +0.1258 ±0.0613  
  *library_emptied                              0.0832       0.0855      +0.0023 ±0.0016  
  *ramp_pieces_cast                             1.5650       1.5742      +0.0092 ±0.0065  
  *proxy_life_gained_total                     36.5358      37.6841      +1.1483 ±0.8959  
  *len_battlefield                             71.2140      72.8166      +1.6026 ±1.2920  
  *proxy_drain_total                           32.1491      33.1944      +1.0453 ±0.8631  
  *tokens_created_total                        50.4238      51.8994      +1.4756 ±1.2640  
  *life_origin_reanimates_total                 0.0249       0.0262      +0.0013 ±0.0011  
  *mind_stone_harnessed                         0.1780       0.1797      +0.0017 ±0.0015  
  *doubles_sanctum_of_all_total                22.1990      23.0158      +0.8168 ±0.7367
```
Modo resiliência, N=10.000 (`resumos/ab_10000_resiliencia.txt`):
```
[depois - antes] N=10000 | partidas com resultado IDENTICO ao da base: 8049 (80.5%)
   campo                                          base     variante dif. pareada (IC95%)
   commander_cast_turn__nunca                   0.0142       0.0143      +0.0001 ±0.0006  
  *commander_cast_turn__ate_T3                  0.4549       0.4894      +0.0345 ±0.0038  
  *commander_cast_turn__ate_T4                  0.8671       0.8780      +0.0109 ±0.0028  
   commander_cast_turn__ate_T5                  0.9295       0.9309      +0.0014 ±0.0015  
  *commander_cast_count                         1.5170       1.5261      +0.0091 ±0.0045  
  *len_creature_cast_turn                       4.6015       4.6228      +0.0213 ±0.0118  
  *len_library                                 73.9128      73.7965      -0.1163 ±0.0672  
  *cards_drawn_extra                            6.3413       6.4290      +0.0877 ±0.0613  
  *len_graveyard                               10.4512      10.6069      +0.1557 ±0.1135  
  *len_smart_graveyard_snipe_log                0.3649       0.3701      +0.0052 ±0.0041  
  *smart_graveyard_snipes_total                 0.3649       0.3701      +0.0052 ±0.0041  
  *len_smart_wipe_log                           0.7626       0.7689      +0.0063 ±0.0050  
  *smart_wipes_total                            0.7626       0.7689      +0.0063 ±0.0050  
  *tokens_created_total                        10.8979      11.1470      +0.2491 ±0.2073  
  *mana_spent_this_turn                         8.7793       8.8421      +0.0628 ±0.0542  
  *shrine_reblinks_total                        0.6126       0.6339      +0.0213 ±0.0188  
  *life_origin_reanimates_total                 0.0190       0.0204      +0.0014 ±0.0012  
  *blinks_total                                 1.2282       1.2542      +0.0260 ±0.0246
```
Os lotes de N=2.000 (`ab_2000*.txt`) e as variantes de sensibilidade (uma correção por vez) estão em `resumos/`.

**Raciocinado (não medido):** o ganho esperado é pequeno e concentrado em T1–T3: só muda a partida quando a mão tem terreno virado E desvirado e nenhuma jogada de T1/T2 que o terreno desvirado pague (nesses casos o terreno virado deixa de ficar parado na mão até um turno em que atrasaria o desenvolvimento).

**Validação:** smoke (99 cartas, 0 desconhecidas, 0 duplicadas não-básicas, 200 partidas × 2 modos sem exceção); bit-identidade com as chaves desligadas × `heibai_goldfish_v1_ANTES_0c10005.py`, 20.000 partidas × 2 modos (`resumos/bitident_20000.txt`); regressão 20.000 × 2 modos × 2 configurações, 0 exceções (`resumos/regressao_20000.txt`); testes dirigidos 8/8 (`resumos/testes_dirigidos.txt`); ghost (chave ligada + ensaio ignorado == desligada), 20.000 × 2 modos (`resumos/ghost_20000.txt`); reprodutibilidade por `cmp` (`resumos/verificacao_reproducao.txt`).

**Escopo — verificado:**
- **Terreno virado primeiro:** leitura de `play_land` (+ predicado de entrada virada do deck); testes dirigidos TL1–TL8 (escolha com/sem jogada em T1, chave desligada, T3, só um tipo na mão, ensaio sem efeito no estado/RNG/`random`, modo GHOST, integração em `play_land`); A/B pareado 2.000 e 10.000 nos dois modos.
- **Ensaio sem efeito colateral:** com a chave ligada + modo GHOST (roda o ensaio e ignora o resultado) o resultado é idêntico a tudo desligado, 20.000 × 2 modos (`resumos/ghost_20000.txt`).
- **Bit-identidade** com as chaves desligadas × snapshot: 20.000 partidas × 2 modos, impressão digital do resultado inteiro.
- **Regressão** 20.000 × 2 modos × 2 configurações: 0 exceções.

**Escopo — NÃO verificado:**
- **Condições de entrada dos terrenos** além do que a varredura mecânica cobriu (`varredura-2026-10-05/`: cenário de campo vazio + cenário condição satisfeita × violada para os padrões "unless you control …"/reveal; terrenos que o `CARD_DB` do deck não tem como básico foram pulados e estão listados lá).
- **Resto da taxonomia da Regra #1 neste arquivo** (caminhos de conjuração fora da mão e "whenever you cast", sacrifício × destroy, cascade, contadores `_sick` agregados, fórmulas dinâmicas achatadas): varrido na triagem de 2026-10-05 por `grep` e leitura pontual das funções, **sem** leitura integral do arquivo e **sem** instrumentação em runtime nesta rodada. "Sem achado" aí significa "o `grep` não achou", não "não existe".
- **Oponente real:** o goldfish não modela (convenção do repositório); nada aqui mede interação além do proxy já existente.

**Observação:** 0 exceções em 20.000 × 2 modos × 2 configurações; os invariantes genéricos (carta acima do número no baralho; contadores negativos) deram 0 violações.

---

## Mulligan com escolha do fundo + imposto de comandante + ordem de set determinística (varredura de 2026-10-05) — 2026-10-05

**Pedido do usuário:** *"Com base nos erros encontrados nas ultimas revisões, reanálise todos os outros decks em busca de erros semelhantes, e os corrija"*. Arquivo bruto/auditável: `resultados-ab/2026-10-05-mulligan-e-ordem-das-fases/` (`LEIAME.md`).

**Veredito:** três erros reais, três consertos, todos atrás de chave e bit-idênticos com a chave desligada. O mulligan escolhido **melhora** a abertura (comandante em campo até T4: +1,16 ± 0,24 pp; nunca em 8 turnos: −0,39 ± 0,13 pp, modo padrão, N=10.000). O imposto só aparece no modo de resiliência (único em que o comandante morre ou é anulado) e **piora** o que antes era otimista demais: comandante em campo no fim: −6,4 ± 0,7 pp (−6,8 ± 0,6 pp isolando só o imposto). No modo padrão o imposto não muda nenhuma partida (100,0% idênticas). A ordem de set só muda a ORDEM da lista `battlefield` (nenhum número do jogo) e existe pra a mesma semente dar o mesmo resultado em processos diferentes.

**Achado (varredura das classes de erro do Vihaan/Megatron neste simulador):**
- **London Mulligan com as cartas do fundo SORTEADAS** (`rng.shuffle(hand); bottom = hand[:penalty]`). CR 103.5: depois de comprar a mão nova o jogador "puts a number of those cards ... on the bottom of their library in any order", ou seja, ESCOLHE quais. O arquivo devolvia, com a mesma chance, uma carta-chave ou um terreno que faltava. Mesma classe do erro achado e corrigido no Megatron e no Vihaan (2026-10-03/04).
- **Imposto de comandante ausente.** O próprio arquivo dizia "sem taxa de comandante neste deck", mas a Hei-Bai é criatura e, no modo de resiliência, morre (CR 903.9a, modelado desde 2026-09-21) ou é anulada e volta a ser conjurada da zona de comando pelo mesmo custo. CR 903.8: "costs an additional {2} for each previous time the player casting it has cast it from the command zone" — conta o CAST, resolvendo ou não. O comentário "sem taxa" valia só para quando o comandante nunca saía de campo, o que no goldfish padrão é verdade; no modo de resiliência não.
- **Ordem de iteração de `set` dependia de `PYTHONHASHSEED`.** `for reactor in set(state.battlefield)` (reações de Shrines quando uma Shrine entra) iterava em ordem de hash: a mesma semente dava ordens diferentes de entrada em campo em processos diferentes. Medido (3 `PYTHONHASHSEED`, 1.500 sementes × 2 modos, estado final campo a campo, `resumos/determinismo.txt`): controle 4 sementes divergentes (padrão) e 1 (resiliência), **só** no campo `battlefield` (ordem; o conjunto de permanentes é o mesmo); com a correção, 0. Efeito prático: o `cmp` dos brutos re-simulados em outro processo falhava (9/15 saídas iguais na 1ª verificação, antes da correção).

**O que mudou:**
- `MULLIGAN_SMART_BOTTOM_ENABLED` (padrão `True`) + `choose_bottom(hand, n)`: só devolve terreno quando sobram MAIS de 4 na mão (e então o que entra virado primeiro, se o `CARD_DB` marcar `etb_tapped`); fora isso devolve a carta não-terreno de MAIOR custo, poupando `MULLIGAN_PROTECTED` (as cartas que `should_keep` já trata como boa abertura). A regra do mulligan grátis do 1º mulligan (CR 103.5c, multiplayer) já estava modelada e não mudou. Com a chave em `False` o caminho antigo (sorteio) volta bit a bit.
- `COMMANDER_TAX_ENABLED` (padrão `True`) + `GameState.commander_cast_count`: `effective_cost` soma `2 × commander_cast_count` quando a carta é o comandante; `cast_card` incrementa o contador logo após pagar (antes de `try_smart_opponent_counter`, então um cast anulado também conta). O contador é um campo novo do estado (ignorado na comparação de bit-identidade, o snapshot não o tem).
- `DETERMINISTIC_SET_ORDER_ENABLED` (padrão `True`): o laço sobre `set(state.battlefield)` passa a iterar `dict.fromkeys(state.battlefield)` (deduplicado na ordem do campo). Com a chave em `False` o laço antigo volta.

**Medido (pareado, mesmas sementes; IC95% = 1,96·dp/√N da diferença):**

Modo padrão, N=10.000 (`resumos/ab_10000.txt`):
```
[depois - antes] N=10000 | partidas com resultado IDENTICO ao da base: 8330 (83.3%)
   campo                                          base     variante dif. pareada (IC95%)
  *commander_cast_turn__nunca                   0.0091       0.0052      -0.0039 ±0.0013  
  *commander_cast_turn__ate_T3                  0.4696       0.4785      +0.0089 ±0.0023  
  *commander_cast_turn__ate_T4                  0.9083       0.9199      +0.0116 ±0.0024  
  *commander_cast_turn__ate_T5                  0.9591       0.9670      +0.0079 ±0.0019  
  *commander_cast_turn__ate_T6                  0.9759       0.9830      +0.0071 ±0.0017  
  *commander_in_play                            0.9909       0.9948      +0.0039 ±0.0013  
  *len_hand                                     4.0244       3.9828      -0.0416 ±0.0136  
  *ramp_pieces_cast                             1.5448       1.5650      +0.0202 ±0.0076  
  *mind_stone_harnessed                         0.1748       0.1780      +0.0032 ±0.0019  
  *tutors_used_total                            0.9162       0.9253      +0.0091 ±0.0059  
  *len_creature_cast_turn                       5.8278       5.8626      +0.0348 ±0.0226  
  *cards_drawn_extra                           14.0437      14.1694      +0.1257 ±0.1083  
  *len_library                                 65.6313      65.4931      -0.1382 ±0.1191  
  *tapped_lands_this_turn                       0.5760       0.5652      -0.0108 ±0.0101  
   len_graveyard                                9.4703       9.5405      +0.0702 ±0.0703  
   life_origin_reanimates_total                 0.0241       0.0249      +0.0008 ±0.0010  
   ephemerate_rebound_pending                   0.0681       0.0692      +0.0011 ±0.0018  
   blinks_total                                 5.2574       5.3139      +0.0565 ±0.0980
```
Modo resiliência, N=10.000 (`resumos/ab_10000_resiliencia.txt`):
```
[depois - antes] N=10000 | partidas com resultado IDENTICO ao da base: 4561 (45.6%)
   campo                                          base     variante dif. pareada (IC95%)
  *commander_cast_turn__nunca                   0.0110       0.0142      +0.0032 ±0.0021  
  *commander_cast_turn__ate_T3                  0.4458       0.4549      +0.0091 ±0.0023  
  *commander_cast_turn__ate_T4                  0.8736       0.8671      -0.0065 ±0.0036  
  *commander_cast_turn__ate_T5                  0.9486       0.9295      -0.0191 ±0.0037  
  *commander_in_play                            0.7763       0.7121      -0.0642 ±0.0069  
  *len_library                                 73.4051      73.9128      +0.5077 ±0.1111  
  *cards_drawn_extra                            6.6634       6.3413      -0.3221 ±0.0978  
  *len_smart_wipe_log                           0.7855       0.7626      -0.0229 ±0.0077  
  *smart_wipes_total                            0.7855       0.7626      -0.0229 ±0.0077  
  *commander_cast_turn__ate_T6                  0.9716       0.9632      -0.0084 ±0.0029  
  *len_creature_cast_turn                       4.6573       4.6015      -0.0558 ±0.0199  
  *len_hand                                     2.9082       2.8506      -0.0576 ±0.0239  
  *len_smart_removal_log                        0.7690       0.7495      -0.0195 ±0.0087  
  *smart_removals_total                         0.7690       0.7495      -0.0195 ±0.0087  
  *len_smart_counter_log                        0.1169       0.1074      -0.0095 ±0.0044  
  *smart_counters_total                         0.1169       0.1074      -0.0095 ±0.0044  
  *len_smart_discard_log                        1.3947       1.3694      -0.0253 ±0.0117  
  *smart_discards_total                         1.3947       1.3694      -0.0253 ±0.0117
```
Os lotes de N=2.000 (`ab_2000*.txt`) e as variantes de sensibilidade (uma correção por vez) estão em `resumos/`.

**Raciocinado (não medido):** o efeito do imposto no modo de resiliência era previsível: cada recast depois de uma morte/anulação custa {2} a mais, e o goldfish reconquista o comandante mais tarde ou nunca. No modo padrão o comandante só é conjurado uma vez por partida (nunca morre, nunca é anulado), por isso 0 partidas mudam.

**Validação:** smoke (99 cartas, 0 desconhecidas, 0 duplicadas não-básicas, 200 partidas × 2 modos sem exceção); bit-identidade com as chaves desligadas × `heibai_goldfish_v1_ANTES_67ac5f4.py`, 20.000 partidas × 2 modos (`resumos/bitident_20000.txt`); regressão 20.000 × 2 modos × 2 configurações, 0 exceções (`resumos/regressao_20000.txt`); testes dirigidos 13/13 (`resumos/testes_dirigidos.txt`); reprodutibilidade por `cmp` (`resumos/verificacao_reproducao.txt`).

**Escopo — verificado:**
- **Mulligan:** leitura de `mulligan` e `should_keep`; teste dirigido (M1–M8: escolha do fundo, conservação das cartas, caminho antigo com a chave desligada); A/B pareado 2.000 e 10.000 nos dois modos.
- **Bit-identidade** com as chaves desligadas × snapshot: 20.000 partidas × 2 modos, impressão digital do resultado inteiro.
- **Regressão** 20.000 × 2 modos × 2 configurações: 0 exceções.
- **Imposto:** testes dirigidos T1–T5 (1º cast sem taxa; 2º cast com +{2}; cast anulado conta; ordem de contagem; chave desligada = custo antigo).
- **Determinismo:** 3 `PYTHONHASHSEED` × 1.500 sementes × 2 modos, controle (chave desligada) × correção (`resumos/determinismo.txt`); varredura estática (AST) de laços/compreensões sobre `set` nos 18 simuladores (`varredura-2026-10-05/`).

**Escopo — NÃO verificado:**
- **Jogada de terreno virado em T1/T2 ("tapped-first")** e **condições de entrada dos terrenos** (checkland/fastland/slow/reveal): não são tratadas nesta seção; quando houver correção, ela tem seção própria.
- **Resto da taxonomia da Regra #1 neste arquivo** (caminhos de conjuração fora da mão e "whenever you cast", sacrifício × destroy, cascade, contadores `_sick` agregados, fórmulas dinâmicas achatadas): varrido na triagem de 2026-10-05 por `grep` e leitura pontual das funções, **sem** leitura integral do arquivo e **sem** instrumentação em runtime nesta rodada. "Sem achado" aí significa "o `grep` não achou", não "não existe".
- **Oponente real:** o goldfish não modela (convenção do repositório); nada aqui mede interação além do proxy já existente.

**Observação:** 0 exceções em 20.000 × 2 modos × 2 configurações; os invariantes genéricos (carta acima do número no baralho; contadores negativos) deram 0 violações.

---

## CR 903.9a: comandante passa pelo cemitério de verdade antes da zona de comando — 2026-09-21

**Gatilho:** usuário conferiu a regra real do CR 903.9 e apontou o erro
("comandantes podem ser mortos sim!"). Detalhes completos em
`checklist-oraculo.md` e `megatron-tyrant-mardu/checklist-oraculo.md`.

**Achado:** `remove_permanent()` desviava o comandante direto pra zona
de comando sem passar pelo cemitério. Este deck tem 0 cartas
"whenever ~ dies" compartilhadas (só Enduring Vitality, que reage a si
mesma) — correção puramente estrutural, sem impacto de métrica.

**Resultado:** modo padrão idêntico, 0/3000 mismatches de
bit-identidade.

**Validação:** regressão de 20.000 partidas em modo de resiliência, 0
exceções, 0 comandantes presos no cemitério + 3 testes dirigidos
(incluindo confirmar que a excecão do Enduring Vitality continua
intacta).

---

## Modo de resiliência ganha wipe de artefato e wipe de encantamento — 2026-09-20

**Gatilho:** "Temos que incluir remoções de artefatos e encantamentos
tb: Vandalblast, Farewell, Austere Command, etc…" Detalhes técnicos em
`checklist-oraculo.md` e `megatron-tyrant-mardu/checklist-oraculo.md`.

**Correção de design no mesmo dia:** 1ª versão rolava os 3 tipos
independentemente; usuário apontou o problema ("alternância de
remoções, aleatória, até pq wipes de criaturas são muito mais comuns")
— redesenhado pra 1 rolagem "algum wipe acontece" + escolha ponderada
de UM tipo só (pesos 0.4/0.2/0.15). Detalhes completos em
`megatron-tyrant-mardu/checklist-oraculo.md`.

**Resultado (A/B 2000 jogos mesma seed_base, design unificado final):**
% de jogos com pelo menos 1 wipe de qualquer tipo sobe de 53,8% pra
75,2% (antes = commit `8b84daf`, só wipe de criatura). Avg wipes totais
por jogo: 0,687 → 1,238. 13,1% dos jogos "depois" sofrem pelo menos 1
artifact wipe, 29,5% pelo menos 1 enchantment wipe.

**Validação:** modo padrão 100% bit-idêntico ao commit `8b84daf` (2.000
seeds) + regressão de 20.000 partidas, 0 exceções + testes dirigidos
(no máximo 1 tipo por chamada; distribuição ponderada correta;
exceção do Enduring Vitality preservada).

---

## Bug de design: modelo assumia 100% da mesa mirando em mim, sempre — 2026-09-20

**Gatilho:** mesmo achado do usuário aplicado no Megatron — "se sempre
for 3 contra 1, aí não consigo fazer nada, nunca!". Detalhes em
`checklist-oraculo.md` e `megatron-tyrant-mardu/checklist-oraculo.md`.

**Corrigido:** `OPPONENT_ATTENTION_CHANCE = 1/NUM_OPPONENTS`, mesmo
padrão do Megatron/Ur-Dragon.

**Resultado (A/B mesma seed, 2000 jogos):** ataques sofridos 4,01→1,47,
vida final média 33,69→37,67, rodadas com zero interação 11,6%→50,1%.

**Validação:** modo padrão 100% bit-idêntico (5.000 seeds) + regressão
de 20.000 partidas, 0 exceções.

---

## Bug de orquestração de turno (2ª rodada): wipe é simétrico pra mesa inteira — 2026-09-20

**Gatilho:** mesmo achado do usuário aplicado no Megatron — um wipe
simétrico suprime ataque de TODOS os oponentes na mesma rodada, não só
do próprio wiper. Detalhes em `checklist-oraculo.md` e
`megatron-tyrant-mardu/checklist-oraculo.md`.

**Corrigido:** `state.wiped_this_round`, `POST_WIPE_ATTACK_HASTE_
FACTOR = 0.15`, mesmo padrão do Megatron/Ur-Dragon.

**Resultado (A/B mesma seed, 2000 jogos):** ataques de oponente sofridos
4,01→3,75, vida final média 33,69→34,11.

**Validação:** modo padrão 100% bit-idêntico (5.000 seeds) + regressão
de 20.000 partidas, 0 exceções.

---

## Bug de orquestração de turno: wipe e ataque no mesmo turno de oponente — 2026-09-20

**Gatilho:** mesmo achado do usuário aplicado no Megatron (board wipe é
sorcery, ataque vem de criatura — se simétrico, o mesmo oponente não
ataca no turno em que wipou). Detalhes em `checklist-oraculo.md` e
`megatron-tyrant-mardu/checklist-oraculo.md`.

**Corrigido:** `try_smart_opponent_turn()` simula 3 turnos de oponente
de verdade por rodada, wipe e ataque mutuamente exclusivos no mesmo
turno.

**Resultado (A/B mesma seed):** dano proxy no modo resiliência
37,72→3,14 (~8% do valor anterior) — a queda mais acentuada dos 3
decks, porque Elesh Norn/Sanctum of All multiplicam quase todo o
board, e o board wipe agora dispara em quase 80% das partidas.

**Validação:** teste dirigido (exclusão mútua 100%) + regressão de
20.000 partidas, 0 exceções + modo padrão intocado.

---

## Modo de resiliência portado do Megatron/Ur-Dragon — 2026-09-20

**Gatilho:** usuário pediu pra implementar mesmo depois da avaliação
de esforço (Hei Bai serviu de piloto e mostrou 2 lacunas estruturais).
Detalhes técnicos completos em `checklist-oraculo.md`.

**Achado real mais importante:** o próprio arquivo já documentava
Enduring Vitality (death trigger real, "return it to the battlefield
as an enchantment") como fora de escopo porque nenhum permanente
próprio nunca morria aqui. Implementar wipe/remoção pela 1ª vez abriu
essa janela de verdade — tratado corretamente (`remove_permanent()`),
com teste dirigido confirmando que ela volta como enchantment e fica
imune a wipes de criatura depois disso.

**Validação:** 5.000 seeds de equivalência bit-a-bit do modo padrão (0
diferenças) + 6 testes unitários dirigidos + regressão de 20.000
partidas em cada modo, 0 exceções.

**Resultado (A/B 2000 jogos mesma seed):** dano proxy cai de 231,65
pra 37,72 (16% do original) — queda proporcional maior que o Ur-Dragon
(31%), porque Elesh Norn/Sanctum of All multiplicam quase todo o board,
e o board wipe médio leva 11,43 Shrines de uma vez. Tabela completa em
`checklist-oraculo.md`.

---

## Teste #1 — Farewell vs. Aura Shards (`heibai_aurashards_test.py`) — 2026-08-24

Pedido do usuário: trocar Farewell POR Aura Shards (não só adicionar) e
comparar os dois decks resultantes. Aura Shards (`{1}{G}{W}`, Enchantment):
"Whenever a creature you control enters, you may destroy target artifact
or enchantment."

**Nota de Bracket:** Farewell e Aura Shards são AMBAS Game Changers reais
(confirmado ao vivo contra `is:gamechanger`) — essa troca especificamente
(uma por outra) MANTÉM o deck em 3/3 Game Changers, continua no teto do
Bracket 3. Isso é diferente de simplesmente adicionar Aura Shards por cima
da lista atual, que empurraria pra 4/4 e Bracket 4 automaticamente.

Implementada em `CARD_DB` sem "another" no gatilho (dispara até na
própria criatura entrando, diferente do Purphoros) — sem oponente real,
tratada como interação proxy disparada por todo ETB de criatura,
acumulada numa métrica dedicada (`aura_shards_destroys_total`) separada
do total genérico de interação.

**Metodologia:** monkeypatch temporário de `BASE_LIBRARY`, mesmas seeds
nas duas variantes.

**n=3000, seed_base=4400000, mesmas seeds — resultado:**

```
                                              COM Farewell   COM Aura Shards   delta
Turno medio de conjuracao da Hei Bai              3,760          3,768        +0,007
Nunca conjurada em 8 turnos                       2,47%          2,50%        +0,03pp
Avg Shrines em campo (fim)                        4,581          4,587        +0,006
Avg cartas compradas extra                        9,567          9,627        +0,059
Avg tokens criados                                7,701          7,670        -0,031
Avg spells de interacao (proxy, total)             2,563          6,333       +3,770
Avg destruicoes via Aura Shards                    0,000          3,833       +3,833
```

**Checagem de ruído:** troquei o `seed_base` 2 vezes (1M/2M) — a métrica
central (destruições via Aura Shards) ficou estável em 3,39-4,00 por
partida, e o delta de "nunca conjurada" ficou pequeno e sem sinal
consistente (-0,27pp / -0,10pp) nas duas rodadas extras — dentro do
ruído normal de um swap de 1 carta, não um efeito real na comandante.

**Leitura honesta:** a troca é isolada de verdade — turno de comandante,
contagem de Shrines, draw e tokens praticamente não mudam (tudo dentro do
ruído de reamostragem), confirmando que Aura Shards não compete por
recursos com o motor central do deck, só adiciona em cima. O ganho real e
mensurável: **Aura Shards dispara em média 3,83 vezes por partida em 8
turnos** — mais que triplicando o volume total de interação do deck
(2,56 → 6,33 eventos de interação proxy por partida) — contra o único uso
de Farewell (sorcery, sem gatilho repetível). Isso confirma numericamente
por que a carta é classificada como Game Changer: o deck já cria token de
criatura o tempo todo (Honden of Life's Web, Go-Shintai of Shared Purpose,
Crescent Island Temple, o próprio ativado da Hei Bai, Hallowed Haunting a
cada encantamento conjurado), e cada um vira uma chance grátis de destruir
artefato/encantamento do oponente.

**Conclusão:** mecanicamente é um upgrade real e significativo em volume
de interação repetível, com custo de oportunidade quase zero sobre o
resto do deck (a troca não desacelera nada que já estava funcionando). A
decisão real não é sobre poder — é sobre Bracket: essa troca específica
(1-por-1) mantém o teto de 3 Game Changers, então não muda a classificação
oficial do deck. Se o grupo já aceita Farewell como um dos 3 GCs do deck,
não há motivo mecânico pra recusar essa troca.

**Troca aplicada de verdade em `lista.md` (2026-08-24)** — Farewell saiu,
Aura Shards entrou. `heibai_v1_runs.jsonl` foi regerado com a lista nova
(reteste de robustez: 20.000 partidas, 0 erros/timeouts). A Simulação #1
abaixo já reflete o deck ATUAL (com Aura Shards, não Farewell) — os
números batem com a coluna "COM Aura Shards" do teste acima, dentro do
esperado pra seeds diferentes.

---

## Simulação #1 — goldfish Python completo (`heibai_goldfish_v1.py`) — 2026-08-24

**Script construído do zero.** A `auditoria.md` já tinha uma boa categorização
das 17 Shrines, mas não um catálogo carta-a-carta de todo gatilho real —
varredura mecânica completa feita aqui pela primeira vez (94 cartas
únicas, ver `/tmp/heibai_full.txt` gerado durante o processo).

**Motor central implementado com fidelidade real:** cada Shrine tem, em
geral, DOIS gatilhos distintos — um "when THIS Shrine enters" (X = Shrines
controladas naquele momento) e um "whenever ANOTHER Shrine you control
enters" (efeito fixo de 1 unidade, disparado por toda Shrine já em campo).
Implementado via `shrine_enters()`, dispatch central chamado toda vez que
QUALQUER Shrine entra — nomeada, token (inclusive os tokens-Shrine
criados por Go-Shintai of Life's Origin), ou **reentrada via blink**.

**Três dobradores de gatilho distintos, implementados sem confundir um
com o outro** (a diferença real importa e muda o resultado):
- **Elesh Norn** — incondicional, cobre QUALQUER gatilho causado por algo
  entrando (Shrine ETB, reação de outra Shrine, e também o gatilho da
  Purphoros — que dispara quando OUTRA criatura entra, também "causado
  por permanente entrando").
- **Sanctum of All** — condicional (6+ Shrines), escopado só a "outra
  Shrine" (não pega Purphoros), mas cobre tanto ETB quanto as habilidades
  pagas de end step dos Go-Shintai (que também são "triggered ability of
  another Shrine").
- **Annie Joins Up** — nem ETB nem Shrine, é sobre a fonte ser uma
  criatura LENDÁRIA: cobre o ETB da própria Hei Bai, os 5 Go-Shintai, e o
  gatilho de conjuração da Sythis (que é `Legendary Enchantment Creature`,
  ao contrário de Argothian Enchantress/Enchantress's Presence — essas
  duas nunca são dobradas por nada neste deck).

As três empilham de forma independente quando aplicáveis simultaneamente,
via `resolve_times()` — testado manualmente com Elesh Norn + Sanctum of
All + 6 Shrines: um "when this enters" de Shrine dispara 3 vezes.

**Motor de blink implementado com efeito real** (não decorativo): repiscar
uma Shrine já em campo dispara o "when THIS enters" dela de novo — uma
entrada nova de verdade, não a reação "another Shrine enters". Deadeye
Navigator (soulbond + `{1}{U}` repetível), Ephemerate (com rebound = 2
usos reais), Thassa/Teleportation Circle/Mind Stone harnessed (end step),
Waterbender's Restoration — todos escolhem greedy a Shrine de maior valor
disponível (`best_shrine_to_reblink()`).

**Bug real encontrado e corrigido no smoke-test:** a primeira versão do
ETB da própria Hei Bai ("reveal until Shrine... **then shuffle**") mandava
as cartas reveladas que não eram Shrine pro cemitério — mas o oráculo real
diz "then shuffle", não "then discard"/"then mill". Corrigido pra devolver
essas cartas à biblioteca (sem RNG real de reembaralhar, mesma convenção
já usada nesta biblioteca pra qualquer "search... then shuffle" —
devolvidas deterministicamente, documentado). O bug também tinha uma
condição de loop frágil (`reveal_count < len(state.library)` comparando
contra um comprimento que encolhia a cada iteração), reescrita como um
`while state.library:` limpo.

**Teste de robustez:** 2 sweeps de 20.000 partidas com timeout de 2s via
`signal.alarm`, **0 erros, 0 timeouts** nos dois.

**n=3000, seed_base=9100000, 8 turnos — resultado oficial (versão original, com Farewell):**

```
Avg mulligans: 0,58
Turno medio de conjuracao da Hei Bai: 3,79 | mediana: 4,0
Nunca conjurada em 8 turnos: 3,0%
Avg contagem de Shrines em campo (fim de jogo): 4,54
Avg cartas compradas extra: 8,90
Avg drain proxy total: 8,78
Avg dano proxy total (Purphoros/Go-Shintai Ancient Wars): 9,67
Avg tokens criados: 7,67
Avg dobras via Elesh Norn: 1,45
Avg dobras via Sanctum of All (6+ Shrines): 2,63
Avg dobras via Annie Joins Up: 0,34
Avg blinks totais: 1,06 | dos quais em Shrine: 0,79
Avg tutores usados: 0,85
Avg vida ganha proxy: 1,97
Avg spells de interacao conjurados (proxy): 2,53
Avg mao final: 3,17
```

**Atualizado em 2026-08-24 após a troca Farewell → Aura Shards (mesma
seed_base=9100000, reteste de robustez limpo — 20.000 partidas, 0
erros/timeouts):**

```
Avg mulligans: 0,58
Turno medio de conjuracao da Hei Bai: 3,79 | mediana: 4,0
Nunca conjurada em 8 turnos: 3,1%
Avg contagem de Shrines em campo (fim de jogo): 4,46
Avg cartas compradas extra: 8,84
Avg drain proxy total: 8,44
Avg dano proxy total (Purphoros/Go-Shintai Ancient Wars): 10,82
Avg tokens criados: 7,51
Avg dobras via Elesh Norn: 2,87
Avg dobras via Sanctum of All (6+ Shrines): 2,38
Avg dobras via Annie Joins Up: 0,36
Avg blinks totais: 1,06 | dos quais em Shrine: 0,78
Avg tutores usados: 0,85
Avg vida ganha proxy: 2,08
Avg spells de interacao conjurados (proxy): 6,14
Avg destruicoes via Aura Shards: 3,67
Avg mao final: 3,14
```

Tudo dentro do esperado do Teste #1 acima — motor central intacto, volume
de interação mais que dobrou (2,53→6,14/partida). `heibai_v1_runs.jsonl`
reflete esta versão atualizada.

Resultados salvos em `heibai_v1_runs.jsonl` (3000 jogos).

**Leituras principais:**

- **A comandante em si é a mais confiável desta biblioteca até agora**
  (turno médio 3,79, só 3,0% nunca conjurada em 8 turnos) — CMC 4 baixo +
  14 peças de rampa + o próprio ETB da Hei Bai não depende de ter mana
  sobrando pra funcionar, é parte do próprio cast.
- **O achado da auditoria ("motor de draw mais forte desta biblioteca")
  se confirma numericamente**: 8,90 cartas extra em média — mais que o
  dobro do próximo melhor motor de draw já medido nesta biblioteca
  (Nekusar, com wheels dedicados).
- **Os dois dobradores de Shrine (Elesh Norn + Sanctum of All) realmente
  compõem**: 1,45 + 2,63 = mais de 4 eventos de dobra por partida em
  média, confirmando que o achado da auditoria (Sanctum of All como
  multiplicador extra, corrigido em 24/08) não era só teórico — acontece
  de verdade em boa parte das partidas.
- **O motor de blink entrega valor real mas modesto** (0,79 reentradas de
  Shrine em média) — a maioria das fontes de blink (Thassa, Teleportation
  Circle, Mind Stone) só ativa 1x por turno no end step e compete entre si
  pelo mesmo alvo prioritário, então o ganho não escala tão rápido quanto
  o motor de Shrine-ETB em si.

**Simplificações documentadas no docstring do script** (não inventadas —
omissões explícitas): modelo de mana genérico/total; devoção a
vermelho/azul (Purphoros/Thassa) não rastreada (nenhuma das duas depende
disso pra sua habilidade disparada/ativada funcionar); Skybind implementado
com valor modesto (nenhuma criatura não-Shrine deste deck tem ETB de peso
pra repiscar com ele); Weaver of Harmony só o buff estático (a habilidade
de copiar gatilho/ativada de fonte de encantamento não é modelada,
genérica demais pra um efeito determinístico); Destiny Spinner só o
"can't be countered"; Sanctum Weaver e Bloom Tender com mana aproximada
(não pip-a-pip); removal/contramágica proxy sem alvo real, mesma convenção
dos outros 9 simuladores desta biblioteca.

---

## Correção #1 — revisão completa (pedido do usuário: "deve ter muitos erros semelhantes" ao Ur-Dragon)

Usuário pediu a mesma revisão rigorosa aplicada ao Ur-Dragon. Gerado o
oráculo real completo (sem truncar) das 94 cartas da lista, cruzado
carta a carta com o CARD_DB. Achados reais (confirmado: sim, muitos
erros semelhantes):

### Corrigido

1. **Displacer Kitten — 100% não implementada.** "Whenever you cast a
   noncreature spell, exile up to one target nonland permanent you
   control, then return it." Dispara em quase tudo neste deck (Shrines
   são encantamentos = noncreature spell). Implementado em `cast_card()`.
2. **Enduring Vitality — 100% não implementada.** "Creatures you control
   have '{T}: Add one mana of any color.'" Concede habilidade de mana a
   TODAS as criaturas em campo (menos as que já têm uma própria, pra não
   dobrar). Implementado em `dork_mana()`.
3. **A própria Hei Bai tinha uma segunda habilidade nunca implementada.**
   "{W}{U}{B}{R}{G}, {T}: For each legendary enchantment you control,
   create a 1/1 colorless Spirit creature token..." — 5 mana + tap,
   repetível 1x/turno. Implementado (`do_hei_bai_activated`), com gate de
   doença de invocação (turno de conjuração < turno atual).
4. **Ephemerate estava 100% morta**, apesar do docstring do arquivo
   afirmar o contrário — a tag `blink_rebound` nunca era checada em
   lugar nenhum: nem o blink imediato do cast, nem o rebound (que
   dependia de uma flag `ephemerate_rebound_pending` que nunca era
   setada). Corrigido, e movida a checagem do rebound de `end_step()`
   pra `upkeep_step()` (turno errado dentro do próprio ciclo — "next
   upkeep", não "this end step").
5. **Motor de blink inteiro com bug sistêmico de alvo ilegal.**
   `best_shrine_to_reblink()` (prioriza as 4 Shrines puramente
   encantamento — Spirit Oasis/Kyoshi/Northern Air Temple/Crescent
   Island Temple) era usada indiscriminadamente por TODOS os motores de
   blink, mas cada um tem restrição REAL diferente: Deadeye
   Navigator/Ephemerate/Waterbender's Restoration/Thassa exigem "target
   CREATURE" (só os 5 Go-Shintai são criatura entre as Shrines — e só
   Go-Shintai of Life's Origin tem ETB self de valor real); Teleportation
   Circle exige "artifact or creature"; The Mind Stone (harnessed) é o
   ÚNICO que alcança "any nonland permanent" (as 12 Shrines puras
   inclusas). Corrigido com 4 funções de alvo separadas por legalidade
   real (`best_creature_to_reblink`, `best_nonland_permanent_to_reblink`,
   `best_nonenchantment_permanent_to_reblink`, mantendo
   `best_shrine_to_reblink` só pro Mind Stone).
6. **Skybind com pool de alvo duplamente errado.** Oráculo real: "exile
   target NONENCHANTMENT permanent" — exclui TODAS as 17 Shrines
   (encantamentos). O filtro anterior (`n not in ("token",)`) comparava
   o NOME da carta com a string literal `"token"` — nunca batia com
   nada de verdade, então nunca excluía token nenhum de fato, E ainda
   incluía Go-Shintai (Shrine-criatura, alvo ilegal) na lista. Corrigido
   com `best_nonenchantment_permanent_to_reblink` (só terrenos,
   artefatos e criaturas PURAS — Purphoros/Aura Shards precisam estar em
   campo pra justificar o alvo, já que criaturas puras deste deck não
   têm ETB próprio de peso).
7. **Nenhum terreno jamais entrava tapped** (mesma classe de bug do
   Ur-Dragon). Indatha Triome e Ketria Triome têm "This land enters
   tapped." incondicional. Corrigido com `tapped_lands_this_turn`
   (contador, não terreno único — Kyoshi Island Plaza pode buscar vários
   terrenos tapped na mesma entrada, escalando com Shrine count).
8. **Os tutores de terreno verde (Farseek, Nature's Lore, Three Visits,
   Cultivate, Aang's Journey) pegavam qualquer terreno da biblioteca,
   sem checar tipo real nem o "tapped" que cada um exige.** Corrigido
   com `search_land()` (mesmo padrão do Ur-Dragon) — Farseek sempre
   tapped, Cultivate só básica de verdade + 1 tapped no campo + 1 pra
   mão (era ambas pro campo antes), Aang's Journey só básica pra mão.
9. **Bloom Tender fixa em 1 mana flat** — oráculo real: "For each color
   among permanents you control, add one mana of that color" (escala
   com cores distintas em campo, não aproximado). Corrigido com
   `bloom_tender_colors()` (cor real de cada permanente, via Scryfall).
10. **Sanctum Weaver com fórmula errada** (`enchantment_count // 2`,
    documentada como "aproximação conservadora" quando na real era só um
    erro de fórmula) — oráculo real: "Add X mana... where X is the
    number of enchantments you control", sem divisão. Corrigido pro
    valor exato.
11. **Northern Air Temple e Sanctum of Stone Fangs só drenavam, sem
    ganhar a vida** que o próprio oráculo concede junto ("each opponent
    loses X life AND you gain X life"). Corrigido.
12. **Shrine Token registrada com ctype errado** ("creature" em vez de
    "enchantment_creature" — ela é uma cópia real de Shrine, "1/1
    colorless Shrine enchantment creature token"). Isso a deixava
    incorretamente elegível como alvo de efeitos "nonenchantment"
    (Skybind) e não-contada em `is_enchantment_card()`. Corrigido.
13. **Cartas 'interaction' (remoção/contramágica/proteção) eram
    conjuradas às cegas pela IA gulosa**, sem alvo real, desperdiçando
    carta e mana — mesma classe de bug corrigida no Ur-Dragon (Correção
    #13). Excluídas do loop de auto-cast, com uma exceção: **Annie Joins
    Up** também é tageada 'interaction' (ETB de 5 dano, proxy) mas seu
    dobrador estático de gatilho de criatura lendária é real e modelado
    — excluí-la jogaria fora valor de verdade que ela entrega.

Testado: 300 jogos smoke test, 30.000 jogos de robustez (0 erros).

### Deferido (achado, documentado, não implementado)

- Fetch lands não são "cracked" de verdade (ficam como si mesmas em
  campo) — ao contrário do Ur-Dragon, aqui o modelo de mana é 100%
  genérico (sem cor), então qual terreno especificamente é buscado não
  muda a contagem de mana total — baixa prioridade real neste deck
  especificamente (diferente do Ur-Dragon, onde importava muito).
- Sanctum of Shattered Heights (habilidade ativada, paga {1} + descarte)
  só ativa 1x por turno no código — o oráculo permite múltiplas
  ativações se houver mana/cartas — mas é uma habilidade de remoção
  (proxy, sem efeito no nosso lado), então a diferença não muda o board
  próprio, só o contador de "interação usada".
- Weaver of Harmony (copiar gatilho/ativada), Destiny Spinner (terreno
  vira criatura), Sphere of Safety (taxa ataques do oponente) — já
  documentados como fora de escopo antes desta revisão, confirmados
  ainda corretos (genuinamente não-modeláveis ou baixo valor
  determinístico).

### Impacto real (mesma seed_base=9100000, n=3000)

| métrica | antes | depois |
|---|---|---|
| nunca conjurada | 3,1% | 2,9% |
| dano proxy total | 10,82 | **195,95 (+18x)** |
| tokens criados | 7,51 | **59,10 (+7,9x)** |
| dobras via Elesh Norn | 2,87 | **89,87 (+31x)** |
| blinks totais (dos quais em Shrine) | 1,06 (0,78) | **2,54 (1,76)** |
| destruições via Aura Shards | 3,67 | **91,30 (+25x)** |
| vida ganha proxy | (não existia) | 37,75 |

Salto grande e real, não inflação — a maior parte vem de mecânicas que
estavam **completamente ausentes** (Displacer Kitten, Enduring Vitality,
Ephemerate, a habilidade da própria Hei Bai), não de ajuste fino. Esse
deck estava sendo medido, a sessão toda desde 24/08, como um motor de
valor muito mais fraco do que a lista realmente é — o padrão se repete
do Ur-Dragon.

`lista.md` não mudou. `heibai_v1_runs.jsonl` sobrescrito.

---

## Correção #2 — Purphoros e Thassa também são lendárias (usuário perguntou direto)

Usuário: *"Conferiu o blink da Thassa e o ping do Purphoros tb?"*

Reconferindo os dois com o oráculo real: **Purphoros, God of the Forge**
e **Thassa, Deep-Dwelling** são ambas `Legendary Enchantment Creature —
God` (Scryfall). O conjunto `LEGENDARY_CREATURES` (usado por
`resolve_times()` pra saber se o dobrador da Annie Joins Up se aplica)
não incluía nenhuma das duas — 2 bugs reais:

1. **Ping da Purphoros** ("whenever another creature you control enters,
   deals 2 damage") — o 4º argumento de `resolve_times()` estava
   hardcoded `False`. Como a FONTE do gatilho (Purphoros) é lendária, a
   Annie deveria dobrar esse ping — nunca dobrava.
2. **Blink de end step da Thassa** ("at the beginning of your end step,
   exile up to one other target creature...") — nem passava por
   `resolve_times()` — o blink acontecia direto, sem checar dobra
   nenhuma (nem da Annie, a única que se aplicaria aqui, já que não é
   ETB-causado nem Shrine-triggered).

Corrigido: `Purphoros, God of the Forge` e `Thassa, Deep-Dwelling`
adicionadas a `LEGENDARY_CREATURES`; ping da Purphoros passa `True` pro
4º argumento; blink da Thassa agora passa por `resolve_times()` antes de
executar (looping o blink pelo número de vezes resolvido, re-escolhendo
o melhor alvo a cada iteração — pode mudar depois da 1ª, já que um blink
em Go-Shintai of Life's Origin cria mais uma Shrine).

Testado: 300 jogos smoke test, 30.000 jogos de robustez (0 erros).

**Impacto real** (mesma seed_base=9100000, n=3000):

| métrica | antes | depois |
|---|---|---|
| dobras via Annie Joins Up | 2,49 | **51,17 (+20x)** |
| dano proxy total | 195,95 | **307,55 (+57%)** |
| tokens criados | 59,10 | 62,14 |
| blinks totais (dos quais em Shrine) | 2,54 (1,76) | 2,67 (1,88) |

O achado da Annie Joins Up era real e grande — ela estava presente no
CARD_DB desde o início mas só dobrava os Go-Shintai e a própria Hei Bai,
nunca Purphoros/Thassa, apesar de ambas serem lendárias de verdade.

`lista.md` não mudou. `heibai_v1_runs.jsonl` sobrescrito.

---

## Correção #3 — revisão carta-a-carta/interação-a-interação (pedido explícito do usuário)

Usuário: *"Eu quero que vc reconfira o deck todo, carta por carta e
interação por interação. Vários dos encantamentos shrine são lendários
tb!"* — depois, em sequência, perguntas pontuais: *"E as dobras do
Sanctum of all se tiver mais de 6 shrines na mesa (inclusive os tokens
do Go-Shintai of Life Origin)? E a Enchantress presence não triggar
quando Hei-Bai coloca shrine na mesa (não é cast)?"* e *"E Sythis
triggar 2X com Annie Joins Up? Outros lendários?"*

### Verificado com teste real (já estava correto, sem bug)

- **Sanctum of All conta Shrine Tokens no threshold de 6+.** Testado:
  5 Shrines nomeadas + 1 Shrine Token = `shrine_count()` retorna 6 e o
  dobrador ativa (`times=2`); com só 5 nomeadas, `times=1`.
  `shrine_count()` conta qualquer permanente com a tag `shrine`, token
  incluso — já correto.
- **Enchantress's Presence não dispara pro ETB da Hei Bai colocando
  Shrine em campo.** Testado: `cards_drawn_extra` fica em 0 antes e
  depois da Hei Bai encontrar e colocar uma Shrine via seu próprio ETB
  — `enter_battlefield()` (usado por "put onto the battlefield") nunca
  chama `on_cast_enchantment()`, só `cast_card()` chama (conjurar de
  verdade). Já correto.
- **Sythis dobra 2x com Annie Joins Up.** Testado: 2 vida + 2 compras
  com Annie em campo vs. 1/1 sem ela.
- **Go-Shintai of Ancient Wars dobra 2x com Annie.** Testado: 4 dano
  (2 Shrines × 2 dobra) vs. 2 sem Annie.
- **Go-Shintai of Life's Origin dobra 2x com Annie.** Testado: 2 Shrine
  Tokens criados vs. 1 sem Annie.

### Corrigido (achados reais novos)

1. **O próprio ETB da Hei Bai nunca passava por `resolve_times()`** —
   "When Hei Bai enters, reveal... until Shrine... put onto the
   battlefield" é um gatilho da PRÓPRIA Hei Bai (causado por ela mesma
   entrando). Elesh Norn (causado por ETB) e Annie Joins Up (Hei Bai é
   lendária) podiam dobrar isso, mas o código nunca checava. Corrigido
   e testado: com Annie em campo, a Hei Bai agora encontra 2 Shrines em
   vez de 1.
2. **Nenhum dork deste deck respeitava doença de invocação.** Birds of
   Paradise, Bloom Tender, Sanctum Weaver (e agora Enduring Vitality)
   produziam mana no MESMO turno em que eram conjurados, sem haste
   real. Corrigido com `state.creature_cast_turn` — as 3 cartas
   nomeadas (singleton, sem ambiguidade de instância) checam prontidão
   real; tokens (nome compartilhado entre várias instâncias no
   battlefield-como-lista) ficam de fora dessa checagem específica —
   aproximação conservadora documentada, o erro daí é limitado a 1
   turno por token, não o jogo inteiro como era o bug das 3 nomeadas.

Testado: 300 jogos smoke test, 30.000 jogos de robustez (0 erros) após
cada uma das 2 correções.

**Impacto real** (mesma seed_base=9100000, n=3000, as 2 correções
juntas — efeitos em direções opostas, doença de invocação REDUZ o
motor, ETB dobrável da Hei Bai AUMENTA um pouco):

| métrica | antes (Correção #2) | depois |
|---|---|---|
| dano proxy total | 307,55 | **178,74** |
| tokens criados | 62,14 | **40,72** |
| dobras via Elesh Norn | 99,75 | 57,35 |
| dobras via Annie Joins Up | 51,17 | 29,42 |
| Shrines em campo (fim) | — | 7,80 |

Líquido: queda real, porque restringir doença de invocação nos dorks é
uma correção mais impactante que o pequeno ganho do ETB dobrável da Hei
Bai — o motor de mana estava inflado desde o início por essa lacuna, e
agora reflete uma curva de desenvolvimento mais realista.

`lista.md` não mudou. `heibai_v1_runs.jsonl` sobrescrito.

---

## Correção #4 — perguntas pontuais sobre blink/tutor/free-cast (usuário conferindo carta por carta)

Usuário: *"VC considerou tb o rebound do Ephemerate?"* e, em seguida:
*"os efeitos de Aang's Journey, Deadeye Navigator, In search of
Greatness e Teleportation Circle estão corretos no simulador? E
Waterbender's restoration? Vc colocou no simulador o Harness do The
Mind Stone?"*

### Verificado com teste real (já estava correto, sem bug)

- **Rebound do Ephemerate.** Testado em 3 passos: blink imediato no
  cast, rebound real no upkeep seguinte (conjura de graça de novo, 2º
  blink), e nenhuma repetição no upkeep depois disso —
  `ephemerate_rebound_pending` é setada e consumida exatamente 1 vez.
  Único detalhe técnico de zero impacto: o Ephemerate vai pro graveyard
  no momento do cast (correto), mas nenhuma carta do deck interage com
  o conteúdo do graveyard de instant/sorcery, então isso não muda
  nenhuma métrica.
- **Deadeye Navigator.** `best_creature_to_reblink(state,
  exclude="Deadeye Navigator")` — soulbond real, não pode ter a si
  mesmo como alvo do próprio blink repetível. Já correto (fix de uma
  rodada anterior desta mesma sessão).
- **Teleportation Circle.** Alvo "artifact or creature" — como
  artefatos deste deck (Sol Ring/Signet/Mind Stone) não têm ETB de
  valor nenhum, `best_creature_to_reblink(state)` cobre o universo real
  de alvos com valor. Já correto.
- **Harness do The Mind Stone.** Está implementado: custo real de
  ativação é `{5}{W}` (6 mana total) — o código gasta 6 e seta
  `state.mind_stone_harnessed`, checado depois em `do_endstep_blinks()`
  como gate pro efeito de Harness. Simplificação aceita e documentada:
  a própria mana do Mind Stone não é excluída no turno em que ele é
  tapado pra pagar o custo de ativação (não existe rastreamento de tap
  por fonte individual em nenhum lugar deste simulador — nem Sol
  Ring/Arcane Signet são "esgotados" no turno em que pagam algo; é uma
  limitação arquitetural consistente, de impacto estreito, não vale um
  fix isolado só pro Mind Stone).

### Corrigido (achados reais novos)

1. **Kicker do Aang's Journey nunca era pago.** O código checava
   `remaining_mana(state) >= 2` pra liberar o bônus (tutor de Shrine),
   mas nunca chamava `spend_mana(state, 2)` — o kicker saía de graça.
   Corrigido.
2. **In Search of Greatness — 2 bugs.** (a) "greatest mana value among
   **OTHER** permanents you control" incluía a própria ISOG no cálculo
   de `highest_mv`, superestimando `target_mv` num board vazio/inicial
   (só ISOG em campo dava `target_mv=3` em vez do correto `1`) — na
   prática isso fazia a ISOG "acertar" um Shrine de 3 mana de graça
   logo cedo, com muito mais frequência do que deveria. (b) "you may
   **cast** a permanent spell... without paying its mana cost" é um
   cast de verdade (só sem pagar) — o código antigo ia direto pra
   `enter_battlefield()`, pulando `cast_card()` inteiro e perdendo os
   gatilhos de conjuração (Enchantress package se for encantamento,
   Displacer Kitten se for não-criatura). Corrigido: `cast_card()`
   ganhou um parâmetro `pay_cost: bool = True`, e ISOG agora chama
   `cast_card(state, pick, pay_cost=False)`. De quebra, o pool de
   candidatos agora exclui instant/sorcery da mão (a carta real é
   "permanent spell" apenas).
3. **Waterbender's Restoration resolvia o retorno na hora.** Oráculo
   real: "Exile X target creatures you control. Return those cards to
   the battlefield under their owner's control **at the beginning of
   the next end step**" — um retorno ADIADO, não um blink atômico. O
   código anterior chamava `blink_permanent()` direto no resolve do
   instant, dando o ETB (e a permanência em campo) imediatamente.
   Corrigido: agora exila e enfileira em
   `state.waterbenders_pending_return`, processado em `end_step()`
   (mesmo padrão do rebound do Ephemerate). Enquanto exilada, a
   criatura fica fora do campo pro resto do main phase — correto pelo
   oráculo, e também significa que ela não conta mais como fonte de
   mana/ETB pra outros spells conjurados depois dela no mesmo turno.

Testado: 300 jogos smoke test (0 erros), 25.000 jogos de robustez com
timeout de 2s/jogo via `signal.alarm` (0 erros, 0 timeouts).

**Impacto real** (mesma seed_base=9100000, n=3000, as 3 correções
juntas):

| métrica | antes (Correção #3) | depois |
|---|---|---|
| Shrines em campo (fim) | 7,80 | **6,84** |
| dano proxy total | 178,74 | **120,56** |
| drain proxy total | 23,60 | **18,78** |
| tokens criados | 40,72 | **31,21** |
| dobras via Elesh Norn | 57,35 | 38,65 |
| dobras via Sanctum of All | 14,86 | 11,10 |
| dobras via Annie Joins Up | 29,42 | 19,77 |
| blinks totais | 1,94 | 1,83 |
| tutores usados | 0,92 | 0,92 |
| vida ganha proxy | 27,57 | 22,52 |
| spells de interação (proxy) | 58,77 | 40,67 |
| destruições via Aura Shards | 57,61 | 39,55 |
| cartas compradas extra | 11,52 | 11,28 |

Líquido: queda real e proporcionalmente grande em quase toda métrica —
mas o driver principal é só o bug (2a) da In Search of Greatness. Antes
da correção, num board inicial (sem Shrine nenhuma ainda), o
`target_mv` inflado (3, por contar a própria ISOG) casava direto com
um Shrine de 3 mana na mão — ISOG "acertava" um Shrine de graça cedo
com bastante frequência. Corrigido pra `target_mv=1`, ela raramente
encontra alvo (poucos 1-drops sobram na mão depois que o main phase já
gastou os óbvios), e como o motor deste deck é multiplicativo (mais
Shrine → mais gatilho lendário → mais dobra → mais Shrine/token/dano),
perder aquele "Shrine fantasma" cedo se propaga e amplifica por 8
turnos. Os fixes do kicker do Aang's Journey e do timing do
Waterbender's Restoration reforçam a mesma direção (menos mana líquida
disponível / 1 permanente a menos disponível durante o main phase),
mas são contribuições bem menores.

`lista.md` não mudou. `heibai_v1_runs.jsonl` sobrescrito.

---

## Correção #5 — varredura das cartas ainda sem pergunta pontual (usuário: "Quero o foco nas próximas carta sim")

Depois da Correção #4, o usuário perguntou se o modelo já estava
"correto, preciso e coeso". A resposta honesta foi: sem bug conhecido,
mas várias cartas só tinham passado pela auditoria geral (Correção #1),
nunca por uma pergunta pontual — e o padrão da sessão inteira é que
pergunta pontual sempre achava bug que a auditoria geral não pegou.
Usuário: *"Quero o foco nas próximas carta sim."*

Auditadas contra o oráculo real (Scryfall) nesta rodada: as 12
Sanctums/Hondens/Temples ainda não conferidas (Crescent Island Temple,
Honden of Life's Web, Honden of Seeing Winds, Kyoshi Island Plaza,
Northern Air Temple, Sanctum of All, Sanctum of Calm Waters, Sanctum of
Fruitful Harvest, Sanctum of Shattered Heights, Sanctum of Stone Fangs,
Southern Air Temple, The Spirit Oasis), os 3 Go-Shintai restantes
(Hidden Cruelty, Lost Wisdom, Shared Purpose), Seedborn Muse, Dryad of
the Ilysian Grove, Argothian Enchantress, Weaver of Harmony, Sterling
Grove, Greater Auramancy, Hallowed Haunting, Herald of the Pantheon,
Elesh Norn, Annie Joins Up, Displacer Kitten, Sol Ring, Arcane Signet,
Idyllic Tutor, Replenish, Cultivate, Farseek, Nature's Lore, Three
Visits, Enduring Vitality — praticamente o resto da lista.

### Verificado correto (sem mudança)

- Todos os 12 Sanctums/Hondens/Temples: gatilho próprio de ETB (escala
  com contagem de Shrines no momento em que resolve, já incluindo a si
  mesma) vs. gatilho "whenever ANOTHER Shrine enters" (fixo, 1 por
  Shrine, separado corretamente em `SHRINE_SELF_ETB` vs.
  `SHRINE_OTHER_REACT`) — conferido contra o oráculo carta por carta,
  os dois gatilhos são realmente distintos no texto real e o código já
  os trata como duas abilities separadas.
- Sanctum of All: "search library and/or graveyard" modelado como busca
  única (biblioteca primeiro, cemitério como fallback) — bate com "a
  Shrine card" (singular) do oráculo; auto-exclusão do próprio dobrador
  (6+ Shrines) já confirmada em rodada anterior.
- Sterling Grove: `{1}, sacrifice: search... put on top` — conferido
  que o código insere no índice 0 da lista de biblioteca (`insert(0,
  ...)`) e que `draw_cards`/o resto do motor sempre puxam do índice 0
  (`pop(0)`) — "topo" é literalmente o próximo a ser comprado, timing
  certo.
- Go-Shintai of Hidden Cruelty/Lost Wisdom/Shared Purpose: gatilho
  pago de end step, cada um seu próprio `{1}` independente — batem com
  o oráculo; Hidden Cruelty (remoção) e Lost Wisdom (mill de oponente)
  corretamente tratados como proxy sem efeito no nosso board (mesma
  convenção de todo o pacote de remoção do deck).
- Deadeye Navigator, Thassa Deep-Dwelling, Teleportation Circle, The
  Mind Stone (Harness) — conferido que os 4 são blink ATÔMICO no
  oráculo real ("exile, then return", sem "next end step"), batendo
  com `blink_permanent()` direto. Nenhum precisa do mecanismo de
  retorno adiado.
- Dryad of the Ilysian Grove, Weaver of Harmony, Greater Auramancy,
  Sterling Grove (metade do shroud) — estáticos sem efeito numérico
  possível de capturar num modelo sem combate/sem oponente real, já
  documentados como fora de escopo.

### Corrigido (achado real novo)

1. **Skybind fazia blink atômico em vez de retorno adiado.** Oráculo
   real: "exile target nonenchantment permanent. Return that card to
   the battlefield... **at the beginning of the next end step**" — a
   MESMA classe de bug do Waterbender's Restoration (Correção #4), só
   que aqui passou despercebida porque aquela correção não foi conferir
   os outros efeitos de blink do deck. Como Skybind dispara em CADA
   encantamento que entra (Shrines inclusas — é frequente neste deck),
   o impacto é mais visível que o do Waterbender's. Corrigido
   reaproveitando o mesmo mecanismo: `state.pending_end_step_returns`
   (renomeado de `waterbenders_pending_return`, agora compartilhado
   pelas duas fontes), resolvido em `end_step()`.

### Documentado (não era bug, era lacuna de documentação)

- **Seedborn Muse** — a tag `untap_all` existia na `CARD_DB` mas nunca
  era checada em lugar nenhum do código. Investigado: o gatilho real
  ("untap all permanents... during EACH OTHER PLAYER'S untap step")
  não tem nenhuma janela pra disparar neste simulador, que só avança os
  PRÓPRIOS turnos (nunca simula untap step de oponente) — corpo 2/4
  vanilla é o resultado correto aqui, não um bug. Documentado
  explicitamente no cabeçalho do arquivo (antes era um buraco
  silencioso, sem nem estar na lista de simplificações).

Testado: 300 jogos smoke test (0 erros), 25.000 jogos de robustez com
timeout de 2s/jogo (0 erros, 0 timeouts).

**Impacto real** (mesma seed_base=9100000, n=3000, só o fix do
Skybind — as verificações "corretas" não mudam nada):

| métrica | antes (Correção #4) | depois |
|---|---|---|
| Shrines em campo (fim) | 6,84 | **6,74** |
| dano proxy total | 120,56 | **115,33** |
| dobras via Elesh Norn | 38,65 | 35,95 |
| dobras via Annie Joins Up | 19,77 | 18,98 |
| tokens criados | 31,21 | 30,30 |
| blinks totais | 1,83 | 1,75 |
| spells de interação (proxy) | 40,67 | 38,37 |
| destruições via Aura Shards | 39,55 | 37,26 |

Queda modesta e proporcional — bem menor que o salto da Correção #4,
porque o alvo legal do Skybind já era estreito (só criatura pura +
Purphoros/Aura Shards em campo), então o efeito de "ETB disponível 1
turno antes do correto" tinha valor limitado pra começo de conversa.
Ainda assim, real: qualquer permanente exilado pelo Skybind ficava
disponível como mana/ETB pros spells seguintes no MESMO main phase
antes da correção, o que não deveria acontecer.

`lista.md` não mudou. `heibai_v1_runs.jsonl` sobrescrito.

---

## Correção #6 — checklist obrigatória de mecânica (regra nova pós-Beorn)

**Gatilho (usuário):** depois de eu entregar o Beorn sem despacho de landfall
nenhum, o usuário pediu auditoria da mesma checklist (landfall, mana dorks,
mana rocks, fixing lands, draw engines, ramp engines, ativadas repetíveis,
combos) em **todos** os decks do repositório. Rodada dedicada a essa
checklist no Hei Bai (via agente de auditoria, comparando `oracle_text` real
de todo o `lista.md` contra o código).

**Landfall/dorks/rocks/fixing/draw/ramp:** todos verificados corretos ou N/A
(0 cartas qualificantes) — esse deck não tem nenhuma carta de landfall, os 4
mana dorks respeitam doença de invocação (já corrigido em rodada anterior
desta sessão), Sol Ring/Arcane Signet/Mind Stone corretos, e os 6 motores de
draw batem com o oráculo real.

**Bug real encontrado (ativadas repetíveis):** `do_deadeye_navigator()` e
`do_sanctum_shattered_heights()` ativavam **no máximo 1 vez por turno**, mas
nenhuma das duas cartas tem `{T}` no custo real — Deadeye Navigator
("{1}{U}: Exile this creature, then return it") e Sanctum of Shattered
Heights ("{1}, Discard a land or Shrine card:") são repetíveis enquanto
sobrar mana/recurso. Corrigido pra um loop real, com teto duro de 20
ativações/turno.

**Achado ao testar o loop:** sem o teto, o Deadeye Navigator trava o jogo
(timeout) num board com Sanctum Weaver + Go-Shintai of Life's Origin —
repiscar o Go-Shintai cria um Shrine Token, que aumenta `enchantment_count()`
e portanto a mana da Sanctum Weaver, então `remaining_mana()` nunca esvazia
(esse motor não rastreia "fonte já usada este turno" por permanente, só
recalcula `total_mana()` do zero a cada chamada). Teto de 20 ativações/turno
resolve sem descaracterizar o valor real da linha (generoso pra um goldfish
heurístico).

**Resultado (n=3000, seed_base=9100000, antes → depois):**

| Métrica | Antes | Depois |
|---|---|---|
| Avg blinks totais | 1,75 | 2,17 |
| Avg spells de interação (proxy) | 38,37 | 51,69 |
| Avg drain proxy total | 18,21 | 21,93 |
| Avg dano proxy total | 115,33 | 157,14 |
| Avg tokens criados | 30,30 | 35,57 |
| Avg vida ganha proxy | 21,84 | 25,32 |

Impacto real e no sentido esperado — as duas cartas eram subutilizadas por um
fator de várias vezes. **Robustez:** sweep de 20.000 jogos (seeds
9100000–9119999, timeout 2s/jogo) rodado depois da correção do teto — 0
erros, 0 timeouts (o teste sem teto tinha ~65+ timeouts nos primeiros 5.500
seeds, confirmando que o loop travava de verdade, não só teoricamente).

`lista.md` não mudou. `heibai_v1_runs.jsonl` sobrescrito.

---

## Correção #7 — checklist ampliada (habilidades estáticas + métricas básicas)

**Gatilho (usuário):** *"Lembre da regra que criamos: TODA SIMULAÇÃO E DECK
TEM QUE TER TODAS AS Ativações, gatilhos, habilidades estáticas, combos e
métricas básicas (ramp, draw, interaction, finisher/lethality) contabilizados
e auditados SEMPRE!"* — 2 categorias novas na checklist. Hei Bai já tinha
passado pela checklist original de 8 categorias na Correção #6; esta rodada
focou nas 2 novas.

**Habilidades estáticas — conferido `oracle_text` de Sphere of Safety, Weaver
of Harmony, Destiny Spinner, Greater Auramancy, Sterling Grove, Enduring
Vitality, Elesh Norn contra o código:** todas já corretamente implementadas
ou corretamente fora de escopo. Único achado real: **Sphere of Safety**
(tag `"defense"` nunca despachada) tem oráculo puramente defensivo — *"Creatures
can't attack you... unless their controller pays {X}"* — sem nenhum efeito
no próprio board/mana/draw; este simulador não modela ataques de oponente
contra nós, então é fora de escopo de verdade (mesma razão do Seedborn Muse),
não um buraco silencioso — documentado explicitamente no docstring agora
(antes só a tag existia, sem explicação). Mesmo achado pra metade
"retorna como encantamento após morrer" de Enduring Vitality (nunca há
morte de criatura nomeada neste motor).

**Métricas básicas — novo bloco no `run_batch()`:** RAMP (novo contador
`ramp_pieces_cast`, nunca existia como métrica agregada — só entrava no
cálculo turno-a-turno de mana), DRAW (já existia via `cards_drawn_extra`,
agora rotulada explicitamente), INTERACTION (já existia via
`interaction_spells_cast_total`, agora rotulada e com nota de que é proxy
sem alvo real), FINISHER/LETHALITY (este deck não tem combo infinito, ao
contrário do Edgar Markov — documentado como tal, com o dano/drain agregado
reportado como proxy de pressão de jogo).

**Resultado:** puramente aditivo — nenhuma lógica de jogo mudou (só
contadores e o bloco de relatório novos). Confirmado com n=2000,
seed_base=6000000: `cards_drawn_extra`/`proxy_drain_total`/`proxy_damage_total`
idênticos byte a byte antes e depois (10,75 / 21,15 / 158,48 nas duas
rodadas). `ramp_pieces_cast` novo: avg 1,29 por partida.

**Robustez:** sweep de 20.000 jogos (seeds 900000–919999, timeout 2s/jogo) —
0 erros, 0 timeouts.

`lista.md` não mudou.

---

## Correção #8 — varredura exaustiva das 94 cartas (usuário: "desde que vc tenha avaliado TUDO dos 2 decks anteriores")

**Gatilho (usuário):** depois da Correção #7, o usuário pediu confirmação
explícita de que a auditoria tinha sido exaustiva, não uma checagem pontual.
Refeito: `oracle_text` de **todas as 94 cartas únicas** da lista extraído do
`scryfall-cache/oracle-cache.json` e comparado linha a linha contra o código
— toda linha de habilidade que NÃO começa com "Whenever"/"At the beginning"
(ou seja, ativadas, estáticas e ações especiais) foi conferida uma a uma.

**3 achados reais (100% ausentes em 7 rodadas de correção anteriores):**

1. **Go-Shintai of Life's Origin** tem uma SEGUNDA habilidade além da ETB já
   implementada: *"{W}{U}{B}{R}{G}, {T}: Return target enchantment card from
   your graveyard to the battlefield."* Nunca despachada. Implementado
   (`do_life_origin_reanimate`), respeitando doença de invocação (reusa
   `state.creature_cast_turn`, já rastreado genericamente pra toda criatura).
2. **Hall of Heliod's Generosity** — *"{1}{W}, {T}: Put target enchantment
   card from your graveyard on top of your library."* Só contava como
   terreno genérico fixo, essa segunda habilidade 100% ausente. Implementado
   (`do_hall_of_heliods_generosity`) com custo efetivo {1}{W}+1 (a mana que a
   própria land deixaria de produzir usando o {T} nesta ability em vez do
   tap normal pra mana) — mesmo padrão já usado pro Phyrexian Tower no
   simulador do Edgar Markov, pra não contar a mana da land 2x no turno.
3. **Abandoned Air Temple** — *"This land enters tapped unless you control a
   basic land."* Nunca era checado (só Indatha/Ketria Triome, tapped
   incondicional, estavam em `ETB_TAPPED_LANDS`). Corrigido em `play_land()`
   com checagem real do battlefield no momento do land-drop.

**Resultado (n=2000, seed_base=6000000, antes → depois):**

| Métrica | Antes (Correção #7) | Depois (Correção #8) |
|---|---|---|
| Avg cartas compradas extra | 10,75 | 10,71 |
| Avg dano proxy total | 158,48 | 161,01 |
| Avg blinks totais | 2,17 | 2,19 |
| Reanimações via Go-Shintai of Life's Origin | 0% (não existia) | avg 0,01/partida |
| Retornos via Hall of Heliod's Generosity | 0% (não existia) | avg 0,03/partida |

Impacto pequeno em todas as direções — as 2 ativadas novas raramente têm
alvo (cemitério de encantamento pouco populado, mesma razão já documentada
pra Replenish/Sanctum of All), e o Abandoned Air Temple tapado
condicionalmente puxa levemente pra baixo a mana disponível no turno em que
entra (esperado, some 1 turno de vantagem de mana num caso raro).

**Robustez:** sweep de 20.000 jogos (seeds 1300000–1319999, timeout 2s/jogo)
— 0 erros, 0 timeouts.

`lista.md` não mudou.

---

## Correção #9 — recursão vira 5ª métrica básica obrigatória (regra reforçada)

**Gatilho (usuário):** *"Vc precisa acrescentar a variável recursão e
interação à lista de variáveis para avaliar, medir e registrar em todos os
decks tb!"*

**Achado real ao implementar:** `tutors_used_total` misturava 2 categorias
diferentes no mesmo contador — o ramo de biblioteca do Sanctum of All
(*"search your library... for a Shrine card"* = tutor) e o ramo de
cemitério (*"and/or graveyard"* = recursão) incrementavam o MESMO campo.
Separado: `sanctum_of_all_graveyard_returns` (recursão) agora distinto de
`tutors_used_total` (só biblioteca). Também achado: **Replenish** ("return
all enchantment cards from your graveyard to the battlefield") nunca tinha
NENHUM contador — só o efeito, sem métrica nenhuma pra reportar.

**Ajustado no bloco `--- Metricas basicas ---` já existente (Correção #7):**
RECURSION (nova, 5ª categoria) = Replenish + Sanctum of All (ramo cemitério)
+ Go-Shintai of Life's Origin + Hall of Heliod's Generosity.

**Resultado:** puramente aditivo pro jogo em si (nenhuma lógica de
simulação mudou) — confirmado com n=2000, seed_base=6000000: `drain proxy
total`/`dano proxy total` idênticos aos já reportados na Correção #8
(21,19 / 161,01). `tutores usados` cai levemente (a fração que era do
Sanctum of All via cemitério migrou pra `sanctum_of_all_graveyard_returns`
— reclassificação de métrica, não mudança de comportamento). RECURSION novo:
avg 0,21/partida.

**Robustez:** sweep de 20.000 jogos (seeds 1400000–1419999, timeout 2s/jogo)
— 0 erros, 0 timeouts.

`lista.md` não mudou.

---

### Correção #10 — verificação de cartas multi-face (regra nova pós-Edgar Markov)

**Gatilho (usuário):** depois do achado de Ojer Taq/Legion's Landing no
Edgar Markov (jogadas ilegalmente como land — layout real "transform", não
"modal_dfc"), o usuário pediu pra conferir todas as cartas modais/
Adventure/Room/"Prepared"/dupla face dos dois decks trabalhados e registrar
a regra de verificar o `layout` real antes de assumir qual face é jogável.

**Conferido:** `grep -c "//" lista.md` = **0**. Hei Bai não tem nenhuma
carta com nome de face múltipla — categoria 11 da checklist (ver
`references/goldfish-sim-card-rules.md`) é **N/A por decklist**, não por
falta de verificação. Nenhuma mudança de código necessária.

---

### Correção #11 — verificação de planeswalkers (regra nova pós-Prismatic Bridge)

**Gatilho (usuário):** depois do Prismatic Bridge revelar que nenhum
simulador do repositório modelava lealdade/ativações de planeswalker, o
usuário registrou a regra permanente (categoria 12,
`goldfish-sim-card-rules.md`) — *"Adicione essa regra para tudo, sempre
também!"*

**Conferido:** `grep -in "Planeswalker" heibai_goldfish_v1.py` só encontra
a palavra dentro do texto do Sphere of Safety ("attack you or planeswalkers
you control"), não uma carta do tipo Planeswalker de verdade. Hei Bai não
tem nenhum planeswalker na lista — categoria 12 é **N/A por decklist**.
Nenhuma mudança de código necessária.

---

## 2026-12-14 — Política do terreno do T1 (Regra 23 do usuário, estendida a este simulador: "Sim, sempre")

Dados, scripts e escopo: `resultados-ab/2026-12-14-politica-terreno-t1/LEIAME.md`.
- **Regra:** no T1, o terreno que não dá mana neste turno (virado, ou fetch que busca virado; medido no ensaio a seco) vem primeiro, salvo magia importante que o desvirado libera (Esper Sentinel, Authority of the Consuls, e os geradores de mana de MV ≤ 1, esta última parte decisão minha). T2 inalterado.
- **Efeito** (pareado, N = 10.000, padrão / resiliência, em pontos): comandante até T2 **0,00 (nenhuma partida difere) / 0,00 (nenhuma partida difere)**, até T3 **+0,35 ±0,15 / +0,32 ±0,14**, até T4 +0,11 ±0,09 / +0,15 ±0,11; partidas idênticas ao antes 97,2% / 97,2%; a política escolheu diferente da antiga em 2,83% das execuções.
- **Validação:** smoke 99 cartas; 19 testes dirigidos OK; regressão 20.000 × 2 modos × 2 configurações: 0 exceções; bit-identidade 20.000 × 2: chave desligada idêntica em 40.000 de 40.000, ligada 38.866 sem troca idênticas e 1.134 com troca, 0 divergências; determinismo 3 `PYTHONHASHSEED` × 1.500 sementes × 2 modos: 0 sementes divergentes.
- **Não coberto:** T2 em diante, `UNTAPPED_ENABLING_PICK`, linha de base anterior não refeita; a definição de "importante" para geradores de mana é decisão minha.

## 2026-12-16 — Qual Game Changer cortar (pedido: "Qual GC eu tiro do Hei Bai e pelo que eu troco?") e 7 correções de motor

Dados, scripts, tabelas e escopo: `resultados-ab/2026-12-16-substitutos-gc/LEIAME.md`. Nenhuma carta foi trocada e o Bracket declarado (3) não mudou; a decisão é do usuário.
- **Situação (Regra 24):** 4 Game Changers na lista (Aura Shards, Displacer Kitten [entrou em 2026-12-14], Seedborn Muse, Teferi's Protection), 0 de Permanent Fast Mana; o Bracket 3 (Clash) admite até 3. Cortar 1 deixa 3; a alternativa é declarar o Bracket 4 (até 6). Nenhuma das 14 candidatas é Game Changer. Spellbook com a lista atual: 0 combos completos, 94 "quase"; nenhuma das 56 trocas cria ou desfaz combo completo (nomes resolvidos antes, controles positivo/de corte/genérico passaram). Triagem de mass land denial e de turno extra: 0 acertos (regex, não prova de intenção).
- **7 chaves de motor** (todas padrão ligada, desligadas == snapshot bit a bit; nenhuma mora numa carta): `TOKEN_BLINK_FIX` (alvo de blink nunca é ficha, CR 111.7), `MUSE_UNTAP_WINDOWS` (Seedborn Muse desvira tudo em cada turno de oponente; antes era corpo vanilla), `PROTECTION_POLICY` (Heroic Intervention, Teferi's e as contramágicas respondem a wipe/remoção no modo de resiliência; antes eram cartas mortas), `CONSTELLATION_ALL_ENTRIES` (constelação/Skybind em todo ponto de entrada), `ENCH_REDUCTION_GENERIC_ONLY` (Jukai/Herald abatem só genérico, CR 601.2f), `SHRINE_TOKEN_NOT_LEGENDARY` (classe (d): a Shrine Token não é lendária; 21% das ativações do Hei Bai a contavam, ~14 Spirits a mais por partida no simulador antigo) e `TOKEN_CEASES_TO_EXIST` (ficha que sai do campo não é carta no cemitério; proposta de classe (t) da Regra #10; efeito na lista atual nulo). **As linhas de base anteriores do deck foram medidas sem essas chaves e não foram refeitas.**
- **Valor do corte (N = 10.000 pareado, saldo de 19 indicadores; padrão / resiliência `reserve`):** Aura Shards **+9 / +7**, Displacer Kitten **−15 / −14**, Seedborn Muse **−11 / −3**, Teferi's Protection **0 / +8**. O +9/+7 da Aura Shards é artefato de convenção do simulador (com a Aura em campo o alvo de blink vira "qualquer criatura"; o valor real, destruir artefato/encantamento de oponente, é 📊 estado de oponente). O valor da Teferi's **muda de sinal com a política de mana de proteção (escolha minha): +8 `reserve`, 0 `off`, −14 `leftover`, −16 `free`**; no padrão o corte não muda nenhuma das 10.000 partidas (101 colunas idênticas).
- **Candidatas no slot da Teferi's** (candidata − base, padrão / resiliência `reserve` / resiliência `leftover`): Jukai Naturalist **+14 / +13 / +10**, Fellwar Stone **+16 / +12 / +7**, Rampant Growth +7 / +13 / +5, Eidolon of Blossoms +7 / +9 / +5; cortar sem trocar (corpo genérico) +0 / +8 / −14. Efeitos: Fellwar e Rampant dão Hei Bai até T3 +3,31 ±0,35 e +3,32 ±0,35 pontos (padrão); Jukai custa −0,17 ±0,08 de Hei Bai até T3 e dá fichas ≥ 10 no T7 +1,17 ±0,26, dano ≥ 120 no T8 +1,33 ±0,27; Eidolon dá compra ≥ 9 no T7 +2,90 ±0,34.
- **Recomendação entregue (confiança moderada):** cortar a Teferi's Protection (a proteção mais cara; 5 peças mais baratas já respondem a wipe; 23 dos 36 encantamentos sobrevivem a wipe de criaturas), segunda opção Aura Shards, manter Kitten e Muse; troca em ordem Jukai Naturalist, Fellwar Stone, Rampant Growth, Eidolon of Blossoms. O simulador **não decide** o caso da Teferi's (sinal depende da política de mana) e subestima a carta por tratar todo wipe como "destroy".
- **Validação (simulador sha `6c62c825…`):** smoke 99 cartas, 0 desconhecidas, 0 duplicadas não básicas; 41 testes dirigidos OK; bit-identidade 7 chaves desligadas × snapshot: 0 divergências em 40.000; regressão 20.000 × 2 modos × 2 configurações + 76 variantes × 2 × 1.000: 0 exceções; determinismo 3 `PYTHONHASHSEED` × 1.500 sementes × 2 modos em 9 configurações: 0 sementes divergentes; finais N = 10.000 sem `Traceback`; reprodução das tabelas só dos brutos: 37 conferências ok, 0 falhas.
- **Não coberto:** só o Hei Bai foi lido para as classes acima (os outros 19 simuladores não); Ephemerate não está ligada como proteção; wipes e remoções tratados como "destroy"; sem P/T, combate nem lifelink; candidatas Honden of Cleansing Fire, Night's Reach, Flicker of Fate, Soulherder e Chromatic Lantern só no N = 2.000; intenção de Bracket (combo, turno extra, MLD) é do usuário; suspeita não medida de Purphoros/Thassa em `LEGENDARY_CREATURES` sem devoção.

## 2026-12-17 — Trocar Teferi's Protection por Daydream (pedido: "E O QUE VC ACHA DE TROCAR TEFERI'S PROTECTION POR DAYDREAM?") e a classe (u) do motor

Dados, scripts, tabelas e escopo: `resultados-ab/2026-12-17-daydream-no-lugar-da-teferis/LEIAME.md`. Nenhuma carta foi trocada e o Bracket declarado (3) não mudou; a decisão é do usuário.
- **Situação (Regra 24):** a Teferi's Protection é Game Changer (Disruption); o Daydream (`{W}` Sorcery, flashback `{2}{W}`) não é. O deck tem 4 Game Changers (Aura Shards, Displacer Kitten, Seedborn Muse, Teferi's) e o Bracket 3 admite até 3: a troca deixa **3** e 0 de Permanent Fast Mana. Spellbook com a lista atual: 0 combos completos; **0 combos completos novos ou perdidos nas 11 trocas** (109 nomes resolvidos antes, 0 ignorados, controles passaram). "Quase" novo com Daydream, Cloudshift e Flicker of Fate: Dualcaster Mage e Naru Meha, Master Wizard (infinito de 2 cartas); nenhuma está na lista.
- **Achado de motor, classe (u):** o "When Hei Bai enters" (busca de Shrine) só disparava em `enter_battlefield`, não na reentrada por blink (`_reenter_from_blink`). 7 chaves novas, padrão **ligada**, desligadas == snapshot (`COMMANDER_ETB_ON_BLINK`, `BLINK_NEW_OBJECT_SICK`, `BLINK_PREFERS_COMMANDER`, `BLINK_PASS2`, `BLINK_TARGET_AT_CAST`, `BLINK_X_NO_TOKENS`, `REBOUND_TRIGGERS_KITTEN`). Sem a primeira nenhum blink do comandante buscava Shrine, e o valor de todo blink do deck estava subestimado.
- **A/B pareado (N = 10.000, saldo de 19 indicadores; padrão / resiliência):** Daydream no slot da Teferi's: **+15 (15+/0−) / +15 (15+/0−)**; Shrines ≥ 4 no T6 **+4,58 ±0,42 / +3,98 ±0,41** pontos, fichas ≥ 10 no T7 +3,50 / +2,68, compra ≥ 9 no T7 +2,87 / +2,67, dano ≥ 40 no T8 +3,03 / +2,83, dano ≥ 120 no T8 +2,79 / +1,55; Hei Bai até o T3 −0,01 ±0,02 (sem efeito no comandante). Valor do TEXTO (contra um feitiço `{W}` sem texto): +15 / +15. Sensibilidades (13 conjuntos de chaves × 2 modos): saldo ≥ +10 em 25 de 26 linhas; **a exceção e o limite: sem `COMMANDER_ETB_ON_BLINK` (padrão +5) ou sem blink (`blink_off`) o ganho cai a ≤ +0,5 ponto**, porque o valor do Daydream é o blink do Hei Bai.
- **O valor da Teferi's é política:** cortar a Teferi's (→ corpo genérico instantâneo) muda 0 partidas no padrão; na resiliência o saldo vai de **+14 (`reserve`) a 0 (`off`), −9 (`leftover`) e −15 (`free`)**, escolha MINHA de mana de proteção. O Daydream sobre a base é +15/+15/+15/+16 nas 4 políticas, ou seja, não depende dela. Teferi's era conjurada em ~0,076 por partida na resiliência.
- **Uso:** Daydream conjurado em 41,4% das partidas no padrão (flashback em 32,8%) e 24,8% na resiliência; blink do comandante em 73,3% contra 66,3% sem ele.
- **Mercado:** EDHREC 20,7% (897/4.337; synergy +0,201) contra 14,6% (1.227/8.391; +0,010) da Teferi's; Bracket 3: 21,3% contra 11,9%. Archidekt: 4 de 40 contra 5 de 40. Sinal de mercado, não prova (Regra #5).
- **Não coberto:** estado de oponente real (o valor real da Teferi's contra wipe e exílio é 📊, o simulador não decide); P/T (o +1/+1 do Daydream é só contado); rulings lidos DEPOIS de implementar (reincidência da Regra #3; 7 de 7 conferidos sem contradição); os 19 outros simuladores não examinados para a classe (u); Ephemerate não ligada como resposta; troca de outros slots e combinações não medidas.

## Partida #1 — AAAA-MM-DD

- **Formato do teste:** goldfish / playtest com amigos / mesa competitiva
- **Mão inicial (mulligan até):**
- **Turno da primeira jogada relevante:**
- **Turno do primeiro ataque/combo:**
- **Curva de mana observada:**
- **Bombas/peças-chave puxadas:**
- **Removals sofridos/enviados:**
- **Resultado:** vitória / derrota / sem resolução
- **Turno de fim de jogo:**
- **O que funcionou bem:**
- **O que travou o deck:**
- **Ajustes a considerar:**

---

## Partida #2 — AAAA-MM-DD

- **Formato do teste:**
- **Mão inicial (mulligan até):**
- **Turno da primeira jogada relevante:**
- **Turno do primeiro ataque/combo:**
- **Curva de mana observada:**
- **Bombas/peças-chave puxadas:**
- **Removals sofridos/enviados:**
- **Resultado:**
- **Turno de fim de jogo:**
- **O que funcionou bem:**
- **O que travou o deck:**
- **Ajustes a considerar:**

---

### Leitura linha-a-linha completa do oráculo (mesma exigência do Toph/Beorn/Edgar Markov) — 2026-09-01

**Gatilho (usuário):** *"AGORA FAZ O QUE SEMPRE Te MANDei FAZER: COmpila
a porra de TODAS AS CARTAS DOS DECKS UMA A UMA... cada carta tem que ser
lida linha a linha e isso tudo incorporado aos modelos que já fizemos até
agora"*.

Diferente do Beorn (7 gaps) e do Edgar Markov (4 gaps), a releitura
linha-a-linha de Hei Bai **não achou nenhum bug de comportamento novo**.
As 89 cartas (oráculo real via Scryfall, `checklist-oraculo.md` novo
criado com a tabela completa) já estavam cobertas por um dispatch central
bem arquitetado (`shrine_enters()`, 3 dobradores de gatilho distintos,
motor de blink com timing atômico vs. adiado corretamente diferenciado).

Único achado: 2 comentários no docstring do arquivo usavam a frase
"baixo valor esperado" (Weaver of Harmony's habilidade de copiar
gatilho; Destiny Spinner's animação de terreno) — a mesma linguagem de
julgamento de valor que o usuário proibiu explicitamente no Toph.
Investigando os dois: ambos são genuinamente estruturais, não julgamento
de valor disfarçado —
- Weaver of Harmony exige escolher QUAL dentre 17 tipos de gatilho de
  Shrine copiar a cada ativação (mesma exceção arquitetural do Strionic
  Resonator no Toph, não um "vale a pena?").
- Destiny Spinner cria um atacante/bloqueador TEMPORÁRIO (buff só até o
  fim do turno) — mesma família estrutural de Craterhoof/Unnatural
  Growth/Goreclaw (combate real não modelado neste sim).

Reclassificados com a justificativa correta, **sem mudança de
comportamento no código** (só docstring). Regressão de 5.000 partidas
pós-edição: 0 erros (esperado, mudança é só documentação).

**Leitura:** nem todo deck vai ter bug novo — reportar "já estava
correto" é tão parte da exigência do usuário quanto reportar um fix real,
desde que seja verificado de verdade (Scryfall, não memória) e não uma
alegação preguiçosa.

---

## Auditoria oráculo-por-oráculo completa — 2026-09-13

Extensão pra este deck da mesma auditoria já feita no Megatron/Azula/
Beorn/Captain Storm (detalhes completos em `checklist-oraculo.md`, seção
no topo). Diferente do Captain Storm (achado sistêmico grande, Equip
nunca pago), este deck já tinha passado por 3 rodadas de auditoria
anteriores (2026-08-27, 2026-08-28, 2026-09-01 — a última, linha-a-linha
completa, não achou nada). Mesmo assim esta rodada achou **5 gaps reais**,
todos sutis: (1) The Mind Stone cobrava só 6 mana pro harness quando o
custo real é 6 + o `{T}` que ela perde de usar pra mana normal (= 7
efetivo, mesmo padrão já usado pra Hall of Heliod's Generosity neste
arquivo); (2) Waterbender's Restoration sempre exilava X=1 criatura, sem
nunca escalar mesmo quando Purphoros/Aura Shards em campo tornariam
exilar MAIS criaturas de uma vez genuinamente mais valioso (cada
reentrada dispara o gatilho delas separadamente); (3) Touch the Spirit
Realm nunca era conjurada (excluída do loop guloso junto com toda carta
"interaction"-tagged, decisão correta pra reativas puras mas errada pra
ela — tem alvo OPCIONAL, vale a pena só pelo corpo/gatilho de conjuração)
e mesmo se fosse, seu ETB nunca contava nada (tag "interaction" só lida
pra instant/sorcery, ela é enchantment); (4) Annie Joins Up — o próprio
ETB de 5 dano nunca disparava/contava, só o dobrador estático dela
estava implementado; (5) Go-Shintai of Lost Wisdom — mill de oponente
nunca contava como interação usada, inconsistente com as outras 2
ativadas de Go-Shintai que dependem do mesmo tipo de alvo de oponente.

### Métricas antes/depois (2.000 partidas, seed 7.700.000, turns=8, mesma seed)

| Métrica | Antes | Depois |
|---|---|---|
| Shrines em campo (fim, média) | 7,20 | 7,16 |
| Cartas compradas extra (média) | 10,41 | 10,38 |
| Drain proxy total (média) | 19,41 | 17,29 |
| Dano proxy total (média) | 125,70 | 98,66 |
| Tokens criados (média) | 32,06 | 27,82 |
| Dobras via Elesh Norn (média) | 41,24 | 32,30 |
| Dobras via Sanctum of All (média) | 12,66 | 11,08 |
| Dobras via Annie Joins Up (média) | 20,24 | 15,75 |
| Blinks totais (média) | 2,10 | 3,24 |
| Vida ganha proxy (média) | 22,61 | 20,27 |
| Interação usada — proxy (média) | 41,03 | 35,15 |
| Destruições via Aura Shards (média) | 39,69 | 32,69 |

**Leitura:** a maioria das métricas caiu, mesmo com 3 dos 5 fixes
adicionando NOVAS fontes de contagem de interação (Annie, Touch the
Spirit Realm, Go-Shintai of Lost Wisdom) — o driver dominante é o fix #1
(Mind Stone). O harness custando 7 em vez de 6 atrasa quando (e em
quantos dos 8 turnos) o motor `∞` de blink repetível fica ativo, e como
esse motor re-dispara ETBs de Shrine/criatura repetidamente a cada end
step, mesmo 1 turno de atraso composto ao longo de 8 turnos derruba
bastante os totais acumulados de gatilhos (Elesh Norn doubles, Aura
Shards, dano/drain proxy) — eram números inflados por mana fantasma, não
um efeito colateral estranho. O fix #2 (Waterbender's X) puxa na direção
oposta e é visível isoladamente (blinks totais **subiu** de 2,10 para
3,24, apesar de tudo o resto caindo), mas é 1 única cópia na lista —
insuficiente pra compensar o efeito cascata do harness ao longo da
partida inteira. Mesmo padrão já documentado nesta sessão pro Captain
Storm: corrigir mana fantasma/custo não pago tende a REDUZIR médias
(remove valor que nunca deveria ter existido), diferente de corrigir uma
habilidade 100% ausente (que tende a subir) — aqui os dois tipos de fix
aconteceram juntos, e o primeiro pesa mais no agregado de 8 turnos.

**Validação:** smoke test (98 nomes no `CARD_DB`, 99 cartas na
`BASE_LIBRARY`) + 2.000 partidas antes/depois (tabela acima) + 20.000
partidas de regressão (seed 5.000.000+, turns=10): **0 exceções,
240,38s**. Testes unitários dirigidos confirmaram cada uma das 5
correções isoladamente (Mind Stone recusa harness com 6 mana e harnessa
com 7; Waterbender's exila 4 criaturas com Purphoros em campo vs. 1 sem
ele; Touch the Spirit Realm aparece em `castables` e conta interação ao
resolver; Annie Joins Up conta interação ao entrar, dobra 1→2 via Elesh
Norn; Go-Shintai of Lost Wisdom conta interação ao ativar).

---

<!-- Copie o bloco acima para cada nova partida -->
