# Ulalek, Fused Atrocity: política do terreno do T1 (Regra 23, estendida em 2026-12-14): A/B, regressão, bit-identidade e determinismo

Arquivo da Regra #8 (`CLAUDE.md`). **Status: validado em 2026-12-14** (números lidos dos resumos arquivados por `orquestracao/gera_docs_t1.py`; o que NÃO foi coberto está em "Não coberto"). Origem: o usuário pediu a política no
simulador do Tam em 2026-12-11 (*"Quero que o terreno no T1 seja sempre tapped a não ser que não haja deste tipo (triomas, etc), no simulador. Se houver um terreno que entra desvirado e uma magia importante para o T1 (ex: Esper Sentinel, Authority of the consuls, etc), isso tb é prioridade. Caso contrario, sempre jogue um terreno virado no T1 para permitir jogar cartas melhores no T2 (especialmente geradores de mana, sejam criartuas, artefatos ou o que for!)."*)
e, perguntado se estendia aos outros simuladores, respondeu em 2026-12-14: ***"Sim, sempre"***. Visão geral dos 20 simuladores: `terreno-t1-todos-os-simuladores-2026-12-14/LEIAME.md`.

## A regra e o que muda neste simulador (`ulalek-wurbg/ulalek_goldfish_v1.py`)
No **T1**, havendo na mão um terreno que **não dá mana neste turno** (entra virado, ou uma fetch que busca um terreno virado: o que conta é o mana MEDIDO no ensaio a seco, não o nome) e um que dá, joga o primeiro, **salvo** se
o que dá mana faz sair da mão uma **magia importante** que o virado não faz sair; aí joga esse. Sem os dois tipos na mão, o comportamento de sempre. **O T2 não muda** (segue a regra de 2026-10-05, por MV do ensaio a seco).
Chaves (padrão ligadas; desligadas = `a62dc75`, bit a bit): `T1_ALL_ONE_DROPS_IMPORTANT`, `T1_MANA_GENERATORS_IMPORTANT`, `T1_TAPPED_LAND_FIRST`, mais `T1_IMPORTANT_SPELLS` (os dois nomes do usuário, só contam se a lista os tiver), `T1_MANA_GENERATORS` e o diagnóstico `T1_POLICY_DIAG`.

- **"Importante" tem duas partes, e só uma é do usuário.** Dele: *Esper Sentinel* e *Authority of the Consuls*. **Minha, declarada:** os geradores de mana de MV ≤ 1 contam como importantes (o objetivo declarado é o T2 forte "especialmente geradores de mana"). Lista deste deck, derivada por script do oráculo (`gera_geradores_t1.py`): Sol Ring.
  Variante de sensibilidade `T1_sem_geradores` mede a leitura contrária; `T1_todos_1drops` (toda magia que o terreno desvirado libera conta) volta a jogar o desvirado sempre que ele libera uma magia, que é o que a regra antiga do T1 fazia (MV > 0): o teste dirigido `A1d` mostra o mecanismo e a tabela de sensibilidade mostra quantas partidas diferem do `antes` (se 100,0% idênticas, a variante coincide com a regra antiga nessas sementes e não acrescenta informação). **Se o usuário disser que não, é só desligar a chave.**
- Esper Sentinel nesta lista: não; Authority of the Consuls: não (conferido contra a `lista.md`).

## Particularidades deste simulador
- **Modelo de mana agregado (sem pips):** `battlefield` é uma lista de nomes e o mana é `total_mana` = terrenos + rochas + `bonus_mana_pool` + bônus do Forsaken Monument − `tapped_phantom_mana_this_turn`. O ensaio a seco chama `play_land(sim)` forçado e mede `total_mana(sim)` logo depois (no T1 o `total_mana` antes do terreno é 0: teste E1). Mede-se Wastes 1, Command Tower 1, **Ancient Tomb 2** (conta como terreno que dá mana, não muda nada na classificação) e **Ruins of Oran-Rief 0** (teste E2).
- **Único terreno que entra virado:** Ruins of Oran-Rief (`_tl_is_tapped` → "This land enters tapped."; o simulador o deduz do total com `tapped_phantom_mana_this_turn`, teste A7). Não há triome, check/slow land nem shockland cadastrados com condição de entrada neste simulador; o resto dos terrenos entra desvirado por convenção do modelo agregado (a restrição de cor de terreno não é rastreada por construção, Regra #10, achado de 2026-11-11).
- **Sem fetch na lista:** nenhum terreno tem `Sacrifice ...: Search your library` sem custo de mana (testes B1/B2/B3, com controle positivo na Wooded Foothills). Urza's Cave (`{3}, {T}, Sacrifice`: busca terreno virado) e Sanctum of Ugin (sacrifica ao conjurar incolor MV ≥ 7) não são fetch de T1 e ficam como estão.
- **Esper Sentinel e Authority of the Consuls não estão na lista** (conferido contra `BASE_LIBRARY`); o mecanismo do nome dado pelo usuário é testado com uma carta de MV 1 qualquer em `T1_IMPORTANT_SPELLS` (teste A5, só do mecanismo; o padrão fica com os dois nomes dele).
- **Geradores de mana da lista:** só `Sol Ring` (critério de `gera_geradores_t1.py`). Os outros 1-drops do deck (An Offer You Can't Refuse, Eldritch Immunity, Expedition Map, Null Elemental Blast, Swan Song, Swords to Plowshares) NÃO contam como "importantes" no padrão; a variante `T1_todos_1drops` mede a leitura em que qualquer magia que o terreno desvirado libere passa na frente.
- **Comandante:** Ulalek, Fused Atrocity `{C/W}{C/U}{C/B}{C/R}{C/G}` (MV 5, conferido no `scryfall-cache`): a coluna "até T2" do A/B só vale perto de 0; o efeito aparece de T3 em diante.
- **Invariante genérico "carta acima do baralho":** o `abgen.regressao` dispara em muitas partidas do Ulalek com a chave ligada E desligada (14.604 de 20.000 no padrão com a chave ligada, 14.606 desligada), e **já dispara no simulador ANTES da política** (`resumos/causa_acima_do_baralho.txt`: 222 de 300 partidas, 74,0%; as cartas mais frequentes são Chittering Dispatcher, Sowing Mycospawn, Roaming Throne e Writhing Chrysalis com 2 nas zonas contra 1 na lista). **Correlação por partida** (`resumos/correlaciona_copias.txt`, 300 partidas do snapshot): das 222 partidas com carta acima da contagem, as 222 têm alguma cópia de feitiço ou ficha-cópia registrada no estado (`spell_token_copies_total`, `ulalek_copies_total` ou `echoes_spell_copies_total` > 0); **0 partidas têm carta acima da contagem sem cópia**; 17 partidas têm cópia e nenhuma carta acima. Isso é coerente com o oráculo do comandante ("copy all spells you control"), mas **só mostra a coincidência por partida: não rastreia o objeto, então a causa de cada carta individual não está provada**. Aqui a regressão prova só **0 exceções** e que os dois lados disparam quase o mesmo número de vezes; não prova a conservação de cartas.

## Resultado (pareado, mesmas sementes; `resumos/ab_*.txt`; diferenças em pontos percentuais, IC95%)
| N, modo | partidas idênticas ao antes | comandante até T2 | até T3 | até T4 | até T5 | até T6 | nunca conjurar |
|---|---|---|---|---|---|---|---|
| 10.000, padrão | 96,8% | 0,00 (nenhuma partida difere) | +0,08 ±0,07 | +0,07 ±0,06 | +0,02 ±0,03 | 0,00 (nenhuma partida difere) | 0,00 (nenhuma partida difere) |
| 10.000, resiliência | 96,8% | 0,00 (nenhuma partida difere) | +0,09 ±0,06 | +0,08 ±0,07 | +0,02 ±0,05 | +0,01 ±0,04 | -0,02 ±0,03 |
| 2.000, padrão | 96,5% | 0,00 (nenhuma partida difere) | +0,10 ±0,20 | 0,00 (nenhuma partida difere) | 0,00 (nenhuma partida difere) | 0,00 (nenhuma partida difere) | 0,00 (nenhuma partida difere) |
| 2.000, resiliência | 96,5% | 0,00 (nenhuma partida difere) | +0,10 ±0,20 | -0,05 ±0,10 | -0,05 ±0,10 | -0,05 ±0,10 | 0,00 (nenhuma partida difere) |

### Sensibilidade às decisões minhas (N = 10.000, padrão; pareado contra o `antes`)

| variante | partidas idênticas ao antes | comandante até T2 | até T3 | até T4 |
|---|---|---|---|---|
| `depois` | 96,8% | 0,00 (nenhuma partida difere) | +0,08 ±0,07 | +0,07 ±0,06 |
| `T1_sem_geradores` | 96,1% | -0,04 ±0,04 | +0,14 ±0,08 | +0,07 ±0,06 |
| `T1_todos_1drops` | 99,7% | 0,00 (nenhuma partida difere) | +0,07 ±0,05 | +0,00 ±0,03 |

**Leitura honesta (Regra #7):** o efeito neste deck é desprezível: 96,8% das partidas são idênticas ao `antes` e a política escolhe diferente em só 2,98% das execuções, o que é coerente com o único terreno que entra virado ser a Ruins of Oran-Rief e a lista ter só um gerador de mana de MV ≤ 1 (Sol Ring) (não medi quanto de cada fator). Em 10.000 partidas (padrão) o comandante (MV 5) até T3 muda +0,08 ±0,07 pontos e até T4 +0,07 ±0,06: ao lado do limite do ruído (T3 passa por 0,01); T2 e T6 sem nenhuma partida diferente; no lote de 2.000, nada significativo. `T1_sem_geradores` dá T3 +0,14 ±0,08 (a decisão sobre os geradores move o T3 em torno de 0,06 ponto, mesma ordem do ruído) e `T1_todos_1drops` (99,7% idênticas) T4 +0,00 ±0,03. O mecanismo (qual jogada mudou) **não foi investigado**; isto é o que a medição mostra, não uma explicação.

Partidas em que a política escolheu diferente da regra antiga (medidas no teste de bit-identidade, `T1_POLICY_CHANGES_ANYWHERE`): **2,98%** das 40.000 execuções (2 modos).

## Validação (Regras #1 e #10)
- **Smoke** (`resumos/smoke.txt`): 99 cartas, 99 distintas, 0 desconhecidas, 0 duplicadas não-básicas; 200 partidas por modo, antes e depois, sem exceção.
- **Teste dirigido** (`testes/testes_dirigidos.py`, saída em `resumos/testes_dirigidos.txt`): **23 testes OK, 0 falhas**, cada caso com a chave ligada e com a chave desligada (controle de corte).
- **Regressão 20.000 × 2 modos × 2 configurações** (`resumos/regressao_20000.txt`): 0 exceções, o invariante genérico 'carta acima do baralho' dispara em 14604 (padrão) e 11265 (resiliência) das 20.000 partidas com a chave LIGADA e em 14606 e 11267 com a DESLIGADA (ordem das linhas de `regressao_20000.txt`): **não vem da política** (a diferença é de 2 e 2 partidas); o invariante também dispara no simulador ANTES da política (`resumos/causa_acima_do_baralho.txt`: 300 partidas do snapshot, com as cartas acima da contagem da lista); a **causa de cada disparo NÃO foi confirmada** (a leitura provável são cópias-ficha da lista); só 0 exceções e 0 contadores negativos são provados aqui, com a chave ligada e desligada.
- **Bit-identidade 20.000 × 2 modos** (`resumos/bitident_20000.txt`, 4 blocos de 5.000 sementes 5.000.000–5.019.999; `orquestracao/bitident_t1.py`): chave desligada == `a62dc75` em **40.000 de 40.000** execuções; diagnóstico sem efeito em 40.000;
  chave ligada: **38.808 execuções em que a política nunca escolheu diferente, idênticas ao `a62dc75`** (ignorando os dois contadores legados `tapped_land_first_*`, que a política nova conta em mais situações sem mudar a jogada), e 1.192 com troca de decisão (as únicas que podem diferir); **0 divergências**. O script exige > 0 partidas em cada grupo.
- **Determinismo** (`resumos/determinismo.txt`): 3 `PYTHONHASHSEED` (11, 22, 33) × 1.500 sementes × 2 modos, campo a campo no estado final: **0 e 0 sementes divergentes** (padrão e resiliência).

## Arquivos
| arquivo | o que é | status |
|---|---|---|
| `dados/raw_ab_{2000,10000}{,_resiliencia}.json.xz` | bruto do A/B (variantes `antes`, `depois` e de sensibilidade; colunas-v1) | usado |
| `resumos/ab_*.txt` | tabelas (função só do bruto: `driver.py sum`) | usado (`cmp`) |
| `resumos/{smoke,regressao_20000,bitident_20000,determinismo,testes_dirigidos,status,log_driver}.txt`, `resumos/bitident_chunk_*.txt` | saída de cada etapa | usado |
| `codigo/*_ANTES_a62dc75.py` | o simulador como estava (commit `a62dc75`) | snapshot |
| `testes/testes_dirigidos.py` | testes dirigidos com controle de corte | usado |
| `orquestracao/{abgen.py,driver.py,config.json,bitident_t1.py,rodar_tudo.sh,verificar_reproducao.sh,notas_deck.md}` | harness (`driver.py`/`abgen.py` do Tam, com os indicadores de T2) | usado |
| `SHA256SUMS`, `descomprimir.sh` | somas e descompressão | ver abaixo |

Reproduz: `bash ulalek-wurbg/resultados-ab/2026-12-14-politica-terreno-t1/orquestracao/verificar_reproducao.sh` (refaz as 4 tabelas dos brutos e compara por `cmp`, refaz os testes dirigidos contra o simulador VIVO e compara por `cmp`, testa os `.xz` e confere o `SHA256SUMS`).
**Não re-executa** o A/B, a regressão, a bit-identidade e o determinismo: são as saídas das execuções originais (re-simular exigiria o simulador exatamente como estava; o hash do simulador vivo vai no `SHA256SUMS` do repositório).

## Não coberto (Regra #7)
- **A regra é do usuário só no T1 e só para o Tam em sua origem**; aqui foi estendida por pedido dele (*"Sim, sempre"*). O T2 em diante segue a regra de 2026-10-05; **não** portei o `UNTAPPED_ENABLING_PICK` do Tam (terreno que libera uma magia do T2, medido à parte no Tam: custo −0,68 ±0,19 pontos de comandante até o T3).
- A definição de "importante" (geradores de MV ≤ 1) é **decisão minha**, não dele; a variante `T1_sem_geradores` mede a leitura contrária.
- Não meço quanto o T2 melhora além do comandante (mana, permanentes no T2, geradores em campo): o indicador usado é o comandante até T2..T6 e os campos agregados do resultado final.
- O ensaio a seco olha o resto da fase pré-combate com o jogo que o simulador faz; não enxerga uma jogada melhor que o simulador não faz.
- Os números anteriores deste deck foram medidos com a regra antiga do T1; a linha de base inteira não foi refeita.
