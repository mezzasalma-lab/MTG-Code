# Toph, the First Metalbender: política do terreno do T1 (Regra 23, estendida em 2026-12-14): A/B, regressão, bit-identidade e determinismo

Arquivo da Regra #8 (`CLAUDE.md`). **Status: validado em 2026-12-14** (números lidos dos resumos arquivados por `orquestracao/gera_docs_t1.py`; o que NÃO foi coberto está em "Não coberto"). Origem: o usuário pediu a política no
simulador do Tam em 2026-12-11 (*"Quero que o terreno no T1 seja sempre tapped a não ser que não haja deste tipo (triomas, etc), no simulador. Se houver um terreno que entra desvirado e uma magia importante para o T1 (ex: Esper Sentinel, Authority of the consuls, etc), isso tb é prioridade. Caso contrario, sempre jogue um terreno virado no T1 para permitir jogar cartas melhores no T2 (especialmente geradores de mana, sejam criartuas, artefatos ou o que for!)."*)
e, perguntado se estendia aos outros simuladores, respondeu em 2026-12-14: ***"Sim, sempre"***. Visão geral dos 20 simuladores: `terreno-t1-todos-os-simuladores-2026-12-14/LEIAME.md`.

## A regra e o que muda neste simulador (`toph-naya/toph_goldfish_v1.py`)
No **T1**, havendo na mão um terreno que **não dá mana neste turno** (entra virado, ou uma fetch que busca um terreno virado: o que conta é o mana MEDIDO no ensaio a seco, não o nome) e um que dá, joga o primeiro, **salvo** se
o que dá mana faz sair da mão uma **magia importante** que o virado não faz sair; aí joga esse. Sem os dois tipos na mão, o comportamento de sempre. **O T2 não muda** (segue a regra de 2026-10-05, por MV do ensaio a seco).
Chaves (padrão ligadas; desligadas = `1b7dd73`, bit a bit): `T1_ALL_ONE_DROPS_IMPORTANT`, `T1_FETCH_IN_POLICY`, `T1_MANA_GENERATORS_IMPORTANT`, `T1_TAPPED_LAND_FIRST`, mais `T1_IMPORTANT_SPELLS` (os dois nomes do usuário, só contam se a lista os tiver), `T1_MANA_GENERATORS` e o diagnóstico `T1_POLICY_DIAG`.

- **"Importante" tem duas partes, e só uma é do usuário.** Dele: *Esper Sentinel* e *Authority of the Consuls*. **Minha, declarada:** os geradores de mana de MV ≤ 1 contam como importantes (o objetivo declarado é o T2 forte "especialmente geradores de mana"). Lista deste deck, derivada por script do oráculo (`gera_geradores_t1.py`): Sol Ring.
  Variante de sensibilidade `T1_sem_geradores` mede a leitura contrária; `T1_todos_1drops` (toda magia que o terreno desvirado libera conta) volta a jogar o desvirado sempre que ele libera uma magia, que é o que a regra antiga do T1 fazia (MV > 0): o teste dirigido `A1d` mostra o mecanismo e a tabela de sensibilidade mostra quantas partidas diferem do `antes` (se 100,0% idênticas, a variante coincide com a regra antiga nessas sementes e não acrescenta informação). **Se o usuário disser que não, é só desligar a chave.**
- Esper Sentinel nesta lista: sim; Authority of the Consuls: não (conferido contra a `lista.md`).

## Particularidades deste simulador
- **Ensaio a seco (diferença deste simulador):** no Toph `play_land` roda DENTRO de `main_phase(first=True)` (depois de `cast_landfall_payoffs_first`), então o ensaio não chama `play_land` por conta própria como nos outros decks. O mana que o terreno recém-jogado dá neste turno é gravado por `play_land` em `state._tl_probe = available_mana(state)`, só na cópia de ensaio (`_TL_FORCED is not None`) e só no primeiro terreno; `_tl_dry_run` lê `sim._tl_probe` (e devolve `-1` se nenhum terreno foi jogado, caso em que a política não classifica). O estado real nunca recebe a marca (teste E1/E3). O ensaio mede: Snow-Covered Forest 1, Jetmir's Garden 0, Ba Sing Se 0, Canopy Vista 0, Temple Garden 1 (paga os 2 de vida: convenção deste simulador), Plains 1 (teste E2).
- **Fetch (diferença deste simulador e extensão minha, `T1_FETCH_IN_POLICY`):** `pick_land_to_play` dava prioridade FIXA à fetch (`return fetches[0]`, "2 landfalls": a própria fetch e o terreno que ela busca), então a fetch nunca chegava ao `tapped_first_pick`, nem à regra antiga nem à nova. **Medido nas aberturas que o simulador joga** (`orquestracao/mede_aberturas_fetch.py`, saída em `resumos/aberturas_fetch.txt`, N = 10.000, sementes 5.000.000+, mão mantida depois do mulligan): **25,12%** têm fetch; **24,39%** têm fetch E outro terreno (a fetch bloqueava a política); **10,89%** têm fetch + terreno virado + terreno desvirado; **37,06%** não têm fetch e têm virado + desvirado (onde a política já agia sem a extensão). (Uma medição exploratória anterior desta mesma classe deu 44,00% para o último grupo: era outra classificação, não arquivada, e **este** número é o que vale.) Sem a extensão a política não valeria em 10,89% das aberturas em que a regra do usuário manda jogar o virado. Com `T1_FETCH_IN_POLICY` (padrão ligada), no T1, com fetch E outro terreno na mão, a fetch passa a disputar pela política com o MESMO critério dos outros terrenos: o que conta é o mana MEDIDO no ensaio, ou seja, o terreno que ela de fato busca na biblioteca (biblioteca de Forest: mana 1, desvirada; biblioteca só de Jetmir's Garden: mana 0, conta como terreno virado: testes B6/B7/E4; fetch que busca {G} não libera o Esper Sentinel {W}: teste B4d). Desligada, a fetch volta a ter prioridade fixa, bit a bit; a sensibilidade `T1_sem_fetch` (política do T1 ligada, fetch com prioridade fixa) mede o que a extensão acrescenta. Fetches da lista: Arid Mesa, Windswept Heath, Wooded Foothills. **A política não olha o que acontece com os 2 landfalls (a fetch dispara dois) quando troca a fetch por outro terreno:** o custo disso está dentro da medição do A/B (landfall do deck), não foi isolado.
- **Terrenos virados deste deck:** `resolve_land_enters_tapped` / `_land_tapped_now`: Ba Sing Se ("enters tapped unless you control a basic land"), Canopy Vista e Cinder Glade ("... unless you control two or more basic lands"), que no T1, sem terreno em campo, sempre entram virados, Jetmir's Garden (triome), Gruul Turf (bounceland, não é candidato quando não há outro terreno em campo: teste B1) e as shocklands (pagam os 2 de vida: mana 1). Os terrenos que entram virados NÃO são classificados por nome, e sim pelo mana medido.
- **Esper Sentinel e Authority of the Consuls:** Esper Sentinel ESTÁ na lista (`{W}`, MV 1) e conta como magia importante pelo nome que o usuário deu (testes A3/A3c e B4/B4c com controle de corte); Authority of the Consuls não está.
- **Gerador de mana da lista:** só `Sol Ring` (critério de `gera_geradores_t1.py`). Decisão minha, não dele (`T1_MANA_GENERATORS_IMPORTANT`).
- **Comandante:** Toph, the First Metalbender `{1}{R}{G}{W}` (MV 4, conferido no `scryfall-cache`): a coluna "até T2" do A/B só vale perto de 0; o efeito aparece de T3 em diante.
- **Invariante genérico "carta acima do baralho":** dispara também no simulador ANTES da política (`resumos/causa_acima_do_baralho.txt`, script `terreno-t1-todos-os-simuladores-2026-12-14/orquestracao/causa_acima_do_baralho.py`: 300 partidas do snapshot, 8 turnos, modo padrão, **80 (26,7%) com alguma carta acima da contagem da lista**), então não vem da política. As cartas que passam da contagem incluem Crucible of Worlds, Conduit of Worlds, Sol Ring, Unstable Obelisk, Esper Sentinel e Arcane Signet (2 nas zonas contra 1 na lista) e **Scute Swarm (até 8)**, que o oráculo no cache explica ("If you control six or more lands, create a token that's a copy of this creature instead"). **A causa de cada disparo NÃO foi confirmada**; a leitura provável são cópias-ficha.

## Resultado (pareado, mesmas sementes; `resumos/ab_*.txt`; diferenças em pontos percentuais, IC95%)
| N, modo | partidas idênticas ao antes | comandante até T2 | até T3 | até T4 | até T5 | até T6 | nunca conjurar |
|---|---|---|---|---|---|---|---|
| 10.000, padrão | 78,5% | +0,02 ±0,03 | +0,03 ±0,27 | +1,73 ±0,35 | +0,68 ±0,24 | +0,32 ±0,16 | -0,04 ±0,08 |
| 10.000, resiliência | 78,7% | +0,02 ±0,03 | +0,01 ±0,25 | +1,45 ±0,36 | +0,83 ±0,29 | +0,33 ±0,24 | -0,02 ±0,16 |
| 2.000, padrão | 79,0% | +0,05 ±0,10 | +0,45 ±0,61 | +1,75 ±0,81 | +0,65 ±0,53 | +0,25 ±0,40 | -0,05 ±0,22 |
| 2.000, resiliência | 79,0% | +0,05 ±0,10 | +0,50 ±0,59 | +1,80 ±0,77 | +1,05 ±0,64 | +0,40 ±0,55 | -0,25 ±0,29 |

### Sensibilidade às decisões minhas (N = 10.000, padrão; pareado contra o `antes`)

| variante | partidas idênticas ao antes | comandante até T2 | até T3 | até T4 |
|---|---|---|---|---|
| `depois` | 78,5% | +0,02 ±0,03 | +0,03 ±0,27 | +1,73 ±0,35 |
| `T1_sem_geradores` | 75,7% | -0,05 ±0,04 | +0,10 ±0,29 | +1,64 ±0,37 |
| `T1_todos_1drops` | 85,4% | +0,02 ±0,03 | +0,51 ±0,22 | +1,44 ±0,28 |
| `T1_sem_fetch` | 92,8% | 0,00 (nenhuma partida difere) | -0,33 ±0,14 | +0,05 ±0,19 |

**Leitura honesta (Regra #7):** o comandante deste deck (MV 4) quase não é conjurado até T3 (T2 +0,02 ±0,03 e T3 +0,03 ±0,27 pontos, nada); o efeito aparece em T4: **comandante até T4 +1,73 ±0,35 (padrão) / +1,45 ±0,36 (resiliência), até T5 +0,68 ±0,24 / +0,83 ±0,29 e até T6 +0,32 ±0,16 / +0,33 ±0,24 pontos** (significativos); no lote de 2.000, T4 +1,75 ±0,81 / +1,80 ±0,77. 78,5% das partidas são idênticas ao `antes` (a política escolhe diferente em 20,43% das execuções). **Quase todo o ganho vem da extensão da fetch (`T1_FETCH_IN_POLICY`, decisão MINHA):** a variante `T1_sem_fetch` (política ligada, fetch com prioridade fixa) dá T3 −0,33 ±0,14 e T4 +0,05 ±0,19 (92,8% idênticas ao `antes`), isto é, sem a extensão a política sozinha quase não muda o resultado do Toph. `T1_sem_geradores` dá T4 +1,64 ±0,37 (a decisão sobre os geradores quase não move T4) e `T1_todos_1drops` T3 +0,51 ±0,22 / T4 +1,44 ±0,28. A causa do ganho (quanto é a fetch que busca mais cedo o terreno virado, quanto é o landfall) **não foi investigada**.

Partidas em que a política escolheu diferente da regra antiga (medidas no teste de bit-identidade, `T1_POLICY_CHANGES_ANYWHERE`): **20,43%** das 40.000 execuções (2 modos).

## Validação (Regras #1 e #10)
- **Smoke** (`resumos/smoke.txt`): 99 cartas, 97 distintas, 0 desconhecidas, 0 duplicadas não-básicas; 200 partidas por modo, antes e depois, sem exceção.
- **Teste dirigido** (`testes/testes_dirigidos.py`, saída em `resumos/testes_dirigidos.txt`): **45 testes OK, 0 falhas**, cada caso com a chave ligada e com a chave desligada (controle de corte).
- **Regressão 20.000 × 2 modos × 2 configurações** (`resumos/regressao_20000.txt`): 0 exceções, o invariante genérico 'carta acima do baralho' dispara em 6111 (padrão) e 3090 (resiliência) das 20.000 partidas com a chave LIGADA e em 6099 e 3064 com a DESLIGADA (ordem das linhas de `regressao_20000.txt`): **não vem da política** (a diferença é de 12 e 26 partidas); o invariante também dispara no simulador ANTES da política (`resumos/causa_acima_do_baralho.txt`: 300 partidas do snapshot, com as cartas acima da contagem da lista); a **causa de cada disparo NÃO foi confirmada** (a leitura provável são cópias-ficha da lista); só 0 exceções e 0 contadores negativos são provados aqui, com a chave ligada e desligada.
- **Bit-identidade 20.000 × 2 modos** (`resumos/bitident_20000.txt`, 4 blocos de 5.000 sementes 5.000.000–5.019.999; `orquestracao/bitident_t1.py`): chave desligada == `1b7dd73` em **40.000 de 40.000** execuções; diagnóstico sem efeito em 40.000;
  chave ligada: **31.828 execuções em que a política nunca escolheu diferente, idênticas ao `1b7dd73`** (ignorando os dois contadores legados `tapped_land_first_*`, que a política nova conta em mais situações sem mudar a jogada), e 8.172 com troca de decisão (as únicas que podem diferir); **0 divergências**. O script exige > 0 partidas em cada grupo.
- **Determinismo** (`resumos/determinismo.txt`): 3 `PYTHONHASHSEED` (11, 22, 33) × 1.500 sementes × 2 modos, campo a campo no estado final: **0 e 0 sementes divergentes** (padrão e resiliência).

## Arquivos
| arquivo | o que é | status |
|---|---|---|
| `dados/raw_ab_{2000,10000}{,_resiliencia}.json.xz` | bruto do A/B (variantes `antes`, `depois` e de sensibilidade; colunas-v1) | usado |
| `resumos/ab_*.txt` | tabelas (função só do bruto: `driver.py sum`) | usado (`cmp`) |
| `resumos/{smoke,regressao_20000,bitident_20000,determinismo,testes_dirigidos,status,log_driver}.txt`, `resumos/bitident_chunk_*.txt` | saída de cada etapa | usado |
| `codigo/*_ANTES_1b7dd73.py` | o simulador como estava (commit `1b7dd73`) | snapshot |
| `testes/testes_dirigidos.py` | testes dirigidos com controle de corte | usado |
| `orquestracao/{abgen.py,driver.py,config.json,bitident_t1.py,rodar_tudo.sh,verificar_reproducao.sh,notas_deck.md}` | harness (`driver.py`/`abgen.py` do Tam, com os indicadores de T2) | usado |
| `SHA256SUMS`, `descomprimir.sh` | somas e descompressão | ver abaixo |

Reproduz: `bash toph-naya/resultados-ab/2026-12-14-politica-terreno-t1/orquestracao/verificar_reproducao.sh` (refaz as 4 tabelas dos brutos e compara por `cmp`, refaz os testes dirigidos contra o simulador VIVO e compara por `cmp`, testa os `.xz` e confere o `SHA256SUMS`).
**Não re-executa** o A/B, a regressão, a bit-identidade e o determinismo: são as saídas das execuções originais (re-simular exigiria o simulador exatamente como estava; o hash do simulador vivo vai no `SHA256SUMS` do repositório).

## Não coberto (Regra #7)
- **A regra é do usuário só no T1 e só para o Tam em sua origem**; aqui foi estendida por pedido dele (*"Sim, sempre"*). O T2 em diante segue a regra de 2026-10-05; **não** portei o `UNTAPPED_ENABLING_PICK` do Tam (terreno que libera uma magia do T2, medido à parte no Tam: custo −0,68 ±0,19 pontos de comandante até o T3).
- A definição de "importante" (geradores de MV ≤ 1) é **decisão minha**, não dele; a variante `T1_sem_geradores` mede a leitura contrária.
- Não meço quanto o T2 melhora além do comandante (mana, permanentes no T2, geradores em campo): o indicador usado é o comandante até T2..T6 e os campos agregados do resultado final.
- O ensaio a seco olha o resto da fase pré-combate com o jogo que o simulador faz; não enxerga uma jogada melhor que o simulador não faz.
- Os números anteriores deste deck foram medidos com a regra antiga do T1; a linha de base inteira não foi refeita.
