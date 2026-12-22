# The Ur-Dragon: política do terreno do T1 (Regra 23, estendida em 2026-12-14): A/B, regressão, bit-identidade e determinismo

Arquivo da Regra #8 (`CLAUDE.md`). **Status: validado em 2026-12-14** (números lidos dos resumos arquivados por `orquestracao/gera_docs_t1.py`; o que NÃO foi coberto está em "Não coberto"). Origem: o usuário pediu a política no
simulador do Tam em 2026-12-11 (*"Quero que o terreno no T1 seja sempre tapped a não ser que não haja deste tipo (triomas, etc), no simulador. Se houver um terreno que entra desvirado e uma magia importante para o T1 (ex: Esper Sentinel, Authority of the consuls, etc), isso tb é prioridade. Caso contrario, sempre jogue um terreno virado no T1 para permitir jogar cartas melhores no T2 (especialmente geradores de mana, sejam criartuas, artefatos ou o que for!)."*)
e, perguntado se estendia aos outros simuladores, respondeu em 2026-12-14: ***"Sim, sempre"***. Visão geral dos 20 simuladores: `terreno-t1-todos-os-simuladores-2026-12-14/LEIAME.md`.

## A regra e o que muda neste simulador (`ur-dragon-wurbg/urdragon_goldfish_v1.py`)
No **T1**, havendo na mão um terreno que **não dá mana neste turno** (entra virado, ou uma fetch que busca um terreno virado: o que conta é o mana MEDIDO no ensaio a seco, não o nome) e um que dá, joga o primeiro, **salvo** se
o que dá mana faz sair da mão uma **magia importante** que o virado não faz sair; aí joga esse. Sem os dois tipos na mão, o comportamento de sempre. **O T2 não muda** (segue a regra de 2026-10-05, por MV do ensaio a seco).
Chaves (padrão ligadas; desligadas = `6d967b1`, bit a bit): `T1_ALL_ONE_DROPS_IMPORTANT`, `T1_MANA_GENERATORS_IMPORTANT`, `T1_TAPPED_LAND_FIRST`, mais `T1_IMPORTANT_SPELLS` (os dois nomes do usuário, só contam se a lista os tiver), `T1_MANA_GENERATORS` e o diagnóstico `T1_POLICY_DIAG`.

- **"Importante" tem duas partes, e só uma é do usuário.** Dele: *Esper Sentinel* e *Authority of the Consuls*. **Minha, declarada:** os geradores de mana de MV ≤ 1 contam como importantes (o objetivo declarado é o T2 forte "especialmente geradores de mana"). Lista deste deck, derivada por script do oráculo (`gera_geradores_t1.py`): Birds of Paradise, Sol Ring.
  Variante de sensibilidade `T1_sem_geradores` mede a leitura contrária; `T1_todos_1drops` (toda magia que o terreno desvirado libera conta) volta a jogar o desvirado sempre que ele libera uma magia, que é o que a regra antiga do T1 fazia (MV > 0): o teste dirigido `A1d` mostra o mecanismo e a tabela de sensibilidade mostra quantas partidas diferem do `antes` (se 100,0% idênticas, a variante coincide com a regra antiga nessas sementes e não acrescenta informação). **Se o usuário disser que não, é só desligar a chave.**
- Esper Sentinel nesta lista: não; Authority of the Consuls: não (conferido contra a `lista.md`).

## Particularidades deste simulador
- **Simulador coberto:** `urdragon_goldfish_v1.py` (o da lista oficial). **`urdragon_goldfish_physical_v1.py` (variante da lista física) NÃO tem a chave `TAPPED_LAND_FIRST` e NÃO foi alterado nem medido** (Regra #7): a política só vale no simulador principal.
- **Fetch já chega à política:** o `play_land` deste simulador ordena `lands_in_hand` com as fetches na frente e chama `tapped_first_pick`; a fetch é medida pelo ensaio a seco, que quebra a fetch de verdade (`crack_fetch` busca o terreno da cor mais escassa na biblioteca, `pay_life(1)`, `land_enters`). Por isso o ensaio já mede o terreno que ela busca (testes B1–B4, com controle de corte B2c: com a chave desligada, `[Wooded Foothills, Forest, Birds]` e biblioteca só de Jetmir's Garden joga a fetch). Não foi preciso uma chave de fetch à parte, como no Toph.
- **Terrenos que entram virados:** `ETB_TAPPED_LANDS` (Jetmir's Garden, Ketria Triome, Path of Ancestry, Raging Ravine, Rugged Highlands, Zagoth Triome, Ziatora's Proving Ground) e as slow lands `SLOW_LANDS` (Rockfall Vale, Sundown Pass) com menos de 2 outros terrenos em campo (teste A7). Shocklands pagam os 2 de vida e entram desvirados (convenção do simulador, teste A6). Ancient Tomb dá 2 de mana no T1 (medido 2, teste E2).
- **Esper Sentinel e Authority of the Consuls não estão na lista** (conferido contra `BASE_LIBRARY` no teste); o mecanismo do nome dado pelo usuário é testado com uma carta qualquer em `T1_IMPORTANT_SPELLS` (teste A1e). O padrão fica com os dois nomes dele.
- **Geradores de mana de MV ≤ 1 da lista:** Birds of Paradise e Sol Ring (critério de `gera_geradores_t1.py`; decisão MINHA, declarada, de contá-los como "importantes"; a variante `T1_sem_geradores` mede a leitura contrária). Os outros 1-drops (An Offer You Can't Refuse, Swan Song, Swords to Plowshares) são instantes que o simulador segura no T1, então o terreno desvirado não "libera" nada que o simulador jogue (teste A4); a variante `T1_todos_1drops` conta qualquer magia que o terreno libere.
- **Caso em que a regra nova difere da antiga e que NÃO é um erro, mas uma consequência declarada:** `[Ancient Tomb, Jetmir's Garden, Arcane Signet]`: a regra antiga (e `T1_ALL_ONE_DROPS_IMPORTANT=True`) joga o Ancient Tomb (2 de mana no T1, libera o Arcane Signet de MV 2); a regra nova joga o Jetmir's Garden porque o Signet (MV 2, rocha de mana) **não está na lista de geradores de MV ≤ 1** e portanto não conta como "magia importante do T1" (testes A1, A1c, A1d). A mesma consequência vale para as outras rochas e ramps de MV 2 da lista (Arcane Signet, Farseek, Nature's Lore, Three Visits, Magda, Orb of Dragonkind, Sylvan Library etc.) que um terreno desvirado liberaria no T1: a regra do usuário só lista 1-drops como exemplos (Esper Sentinel, Authority of the Consuls) e **estender "importante" ao MV 2 foi decisão que NÃO tomei**; a variante `T1_todos_1drops` mede essa extensão (qualquer magia que o terreno libere, inclusive de MV 2).
- **Comandante:** The Ur-Dragon, MV 9 (`{4}{W}{U}{B}{R}{G}`): a coluna "até T4" do A/B só vale perto de 0; o efeito do T1 aparece, se aparecer, na cor (`color_screw_turns`) e em T6 em diante.
- **Esperado (antes de medir, não é resultado):** efeito pequeno neste deck, porque a política só difere da regra antiga quando há um terreno virado e outro desvirado na mão no T1 e o desvirado libera um gerador, ou a fetch busca um terreno virado. **A medição de quantas partidas diferem em campo de JOGO (como o `jogo_difere.py` do Tam) NÃO foi feita neste deck**; só há a fração de partidas idênticas no resultado final (A/B) e a fração de execuções em que a política escolheu diferente (bit-identidade).

## Resultado (pareado, mesmas sementes; `resumos/ab_*.txt`; diferenças em pontos percentuais, IC95%)
| N, modo | partidas idênticas ao antes | comandante até T2 | até T3 | até T4 | até T5 | até T6 | nunca conjurar |
|---|---|---|---|---|---|---|---|
| 10.000, padrão | 91,8% | 0,00 (nenhuma partida difere) | 0,00 (nenhuma partida difere) | +0,05 ±0,05 | +0,41 ±0,14 | +0,42 ±0,17 | -0,13 ±0,10 |
| 10.000, resiliência | 91,8% | 0,00 (nenhuma partida difere) | 0,00 (nenhuma partida difere) | +0,03 ±0,04 | +0,33 ±0,14 | +0,30 ±0,18 | -0,20 ±0,16 |
| 2.000, padrão | 92,0% | 0,00 (nenhuma partida difere) | 0,00 (nenhuma partida difere) | +0,10 ±0,14 | +0,30 ±0,31 | +0,30 ±0,31 | -0,25 ±0,29 |
| 2.000, resiliência | 92,0% | 0,00 (nenhuma partida difere) | 0,00 (nenhuma partida difere) | +0,05 ±0,10 | +0,20 ±0,28 | +0,35 ±0,32 | -0,25 ±0,43 |

### Sensibilidade às decisões minhas (N = 10.000, padrão; pareado contra o `antes`)

| variante | partidas idênticas ao antes | comandante até T2 | até T3 | até T4 |
|---|---|---|---|---|
| `depois` | 91,8% | 0,00 (nenhuma partida difere) | 0,00 (nenhuma partida difere) | +0,05 ±0,05 |
| `T1_sem_geradores` | 86,3% | 0,00 (nenhuma partida difere) | -0,06 ±0,05 | -0,13 ±0,12 |
| `T1_todos_1drops` | 91,2% | 0,00 (nenhuma partida difere) | 0,00 (nenhuma partida difere) | +0,12 ±0,07 |

**Leitura honesta (Regra #7):** o comandante (MV 9) só aparece nos números a partir do T5: **até T5 +0,41 ±0,14 (padrão) / +0,33 ±0,14 (resiliência) e até T6 +0,42 ±0,17 / +0,30 ±0,18 pontos**, e "nunca conjurar" −0,13 ±0,10 / −0,20 ±0,16; T4 não é significativo e T2/T3 não têm nenhuma partida diferente; no lote de 2.000 nada é significativo. 91,8% das partidas são idênticas ao `antes` e a política escolhe diferente em 6,59% das execuções. No A/B de 10.000 (padrão, `resumos/ab_10000.txt`) a falta de cor também se move: `color_screw_turns` 0,7857 → 0,7586 por partida (−0,0271 ±0,0075) e a chance de a 1ª falta de cor ocorrer até o T2 cai 0,69 ±0,19 pontos. Isso é coerente com a nota do deck (o efeito do T1 aparece na cor), mas **o mecanismo não foi investigado** (qual jogada mudou) e não prova a causa. `T1_sem_geradores` dá T3 −0,06 ±0,05 e T4 −0,13 ±0,12 (a leitura contrária dos geradores não ajuda); `T1_todos_1drops` T4 +0,12 ±0,07. As contagens médias sem teto do A/B (`combat_damage_proxy_total`, `len_battlefield`) não são usadas como conclusão (Regra de A/B: média de contagem sem teto é dominada por partidas em loop).

Partidas em que a política escolheu diferente da regra antiga (medidas no teste de bit-identidade, `T1_POLICY_CHANGES_ANYWHERE`): **6,59%** das 40.000 execuções (2 modos).

## Validação (Regras #1 e #10)
- **Smoke** (`resumos/smoke.txt`): 99 cartas, 99 distintas, 0 desconhecidas, 0 duplicadas não-básicas; 200 partidas por modo, antes e depois, sem exceção.
- **Teste dirigido** (`testes/testes_dirigidos.py`, saída em `resumos/testes_dirigidos.txt`): **30 testes OK, 0 falhas**, cada caso com a chave ligada e com a chave desligada (controle de corte).
- **Regressão 20.000 × 2 modos × 2 configurações** (`resumos/regressao_20000.txt`): 0 exceções, 0 carta acima do baralho, com a chave ligada e desligada.
- **Bit-identidade 20.000 × 2 modos** (`resumos/bitident_20000.txt`, 4 blocos de 5.000 sementes 5.000.000–5.019.999; `orquestracao/bitident_t1.py`): chave desligada == `6d967b1` em **40.000 de 40.000** execuções; diagnóstico sem efeito em 40.000;
  chave ligada: **37.364 execuções em que a política nunca escolheu diferente, idênticas ao `6d967b1`** (ignorando os dois contadores legados `tapped_land_first_*`, que a política nova conta em mais situações sem mudar a jogada), e 2.636 com troca de decisão (as únicas que podem diferir); **0 divergências**. O script exige > 0 partidas em cada grupo.
- **Determinismo** (`resumos/determinismo.txt`): 3 `PYTHONHASHSEED` (11, 22, 33) × 1.500 sementes × 2 modos, campo a campo no estado final: **0 e 0 sementes divergentes** (padrão e resiliência).

## Arquivos
| arquivo | o que é | status |
|---|---|---|
| `dados/raw_ab_{2000,10000}{,_resiliencia}.json.xz` | bruto do A/B (variantes `antes`, `depois` e de sensibilidade; colunas-v1) | usado |
| `resumos/ab_*.txt` | tabelas (função só do bruto: `driver.py sum`) | usado (`cmp`) |
| `resumos/{smoke,regressao_20000,bitident_20000,determinismo,testes_dirigidos,status,log_driver}.txt`, `resumos/bitident_chunk_*.txt` | saída de cada etapa | usado |
| `codigo/*_ANTES_6d967b1.py` | o simulador como estava (commit `6d967b1`) | snapshot |
| `testes/testes_dirigidos.py` | testes dirigidos com controle de corte | usado |
| `orquestracao/{abgen.py,driver.py,config.json,bitident_t1.py,rodar_tudo.sh,verificar_reproducao.sh,notas_deck.md}` | harness (`driver.py`/`abgen.py` do Tam, com os indicadores de T2) | usado |
| `SHA256SUMS`, `descomprimir.sh` | somas e descompressão | ver abaixo |

Reproduz: `bash ur-dragon-wurbg/resultados-ab/2026-12-14-politica-terreno-t1/orquestracao/verificar_reproducao.sh` (refaz as 4 tabelas dos brutos e compara por `cmp`, refaz os testes dirigidos contra o simulador VIVO e compara por `cmp`, testa os `.xz` e confere o `SHA256SUMS`).
**Não re-executa** o A/B, a regressão, a bit-identidade e o determinismo: são as saídas das execuções originais (re-simular exigiria o simulador exatamente como estava; o hash do simulador vivo vai no `SHA256SUMS` do repositório).

## Não coberto (Regra #7)
- **A regra é do usuário só no T1 e só para o Tam em sua origem**; aqui foi estendida por pedido dele (*"Sim, sempre"*). O T2 em diante segue a regra de 2026-10-05; **não** portei o `UNTAPPED_ENABLING_PICK` do Tam (terreno que libera uma magia do T2, medido à parte no Tam: custo −0,68 ±0,19 pontos de comandante até o T3).
- A definição de "importante" (geradores de MV ≤ 1) é **decisão minha**, não dele; a variante `T1_sem_geradores` mede a leitura contrária.
- Não meço quanto o T2 melhora além do comandante (mana, permanentes no T2, geradores em campo): o indicador usado é o comandante até T2..T6 e os campos agregados do resultado final.
- O ensaio a seco olha o resto da fase pré-combate com o jogo que o simulador faz; não enxerga uma jogada melhor que o simulador não faz.
- Os números anteriores deste deck foram medidos com a regra antiga do T1; a linha de base inteira não foi refeita.
