# Captain Storm, Cosmium Raider: política do terreno do T1 (Regra 23, estendida em 2026-12-14): A/B, regressão, bit-identidade e determinismo

Arquivo da Regra #8 (`CLAUDE.md`). **Status: validado em 2026-12-14** (números lidos dos resumos arquivados por `orquestracao/gera_docs_t1.py`; o que NÃO foi coberto está em "Não coberto"). Origem: o usuário pediu a política no
simulador do Tam em 2026-12-11 (*"Quero que o terreno no T1 seja sempre tapped a não ser que não haja deste tipo (triomas, etc), no simulador. Se houver um terreno que entra desvirado e uma magia importante para o T1 (ex: Esper Sentinel, Authority of the consuls, etc), isso tb é prioridade. Caso contrario, sempre jogue um terreno virado no T1 para permitir jogar cartas melhores no T2 (especialmente geradores de mana, sejam criartuas, artefatos ou o que for!)."*)
e, perguntado se estendia aos outros simuladores, respondeu em 2026-12-14: ***"Sim, sempre"***. Visão geral dos 20 simuladores: `terreno-t1-todos-os-simuladores-2026-12-14/LEIAME.md`.

## A regra e o que muda neste simulador (`captain-storm-izzet/captainstorm_goldfish_v1.py`)
No **T1**, havendo na mão um terreno que **não dá mana neste turno** (entra virado, ou uma fetch que busca um terreno virado: o que conta é o mana MEDIDO no ensaio a seco, não o nome) e um que dá, joga o primeiro, **salvo** se
o que dá mana faz sair da mão uma **magia importante** que o virado não faz sair; aí joga esse. Sem os dois tipos na mão, o comportamento de sempre. **O T2 não muda** (segue a regra de 2026-10-05, por MV do ensaio a seco).
Chaves (padrão ligadas; desligadas = `91f4173`, bit a bit): `T1_ALL_ONE_DROPS_IMPORTANT`, `T1_MANA_GENERATORS_IMPORTANT`, `T1_TAPPED_LAND_FIRST`, mais `T1_IMPORTANT_SPELLS` (os dois nomes do usuário, só contam se a lista os tiver), `T1_MANA_GENERATORS` e o diagnóstico `T1_POLICY_DIAG`.

- **"Importante" tem duas partes, e só uma é do usuário.** Dele: *Esper Sentinel* e *Authority of the Consuls*. **Minha, declarada:** os geradores de mana de MV ≤ 1 contam como importantes (o objetivo declarado é o T2 forte "especialmente geradores de mana"). Lista deste deck, derivada por script do oráculo (`gera_geradores_t1.py`): Sol Ring.
  Variante de sensibilidade `T1_sem_geradores` mede a leitura contrária; `T1_todos_1drops` (toda magia que o terreno desvirado libera conta) volta a jogar o desvirado sempre que ele libera uma magia, que é o que a regra antiga do T1 fazia (MV > 0): o teste dirigido `A1d` mostra o mecanismo e a tabela de sensibilidade mostra quantas partidas diferem do `antes` (se 100,0% idênticas, a variante coincide com a regra antiga nessas sementes e não acrescenta informação). **Se o usuário disser que não, é só desligar a chave.**
- Esper Sentinel nesta lista: não; Authority of the Consuls: não (conferido contra a `lista.md`).

## Particularidades deste simulador
- **Ensaio a seco:** o `_tl_dry_run_mv` de 2026-10-05 virou `_tl_dry_run` (devolve o que saiu da mão e o mana do terreno recém-jogado); o `_tl_dry_run_mv` antigo é um invólucro sobre ele (a regra do T2 não mudou). O ensaio joga o terreno pelo `play_land(sim, [])` forçado.
  O "mana do terreno neste turno" é `total_mana(sim)` logo depois desse `play_land`; no T1 o `total_mana` antes do terreno é 0 (teste E1) e o ensaio mede Island = 1, Swiftwater Cliffs = 0 (teste E2). O terreno que entra virado fica em `tapped_land_this_turn` e `lands_available` o desconta.
- **Este deck não tem fetch** (`grep -ci "fetch|Panorama|Evolving|Terramorphic|Prismatic Vista|Myriad Landscape"` no snapshot `codigo/captainstorm_goldfish_v1_ANTES_91f4173.py`: 0; no arquivo patchado só aparece a palavra "fetch" nos meus comentários): o caso da fetch buscando terreno virado, que existe na política, não ocorre aqui. Passei `fetch="True"` (sem pré-filtro) ao aplicador, só por segurança: o ensaio roda para cada terreno distinto quando há 2+ nomes distintos na mão.
- **Terrenos virados deste deck:** `_tl_is_tapped` = `enters_tapped` (lido do arquivo, não alterado): tag que começa com `etb_tapped` (Swiftwater Cliffs, Temple of Epiphany, Silverbluff Bridge), Silverbluff Bridge por nome e o bounceland Izzet Boilerworks (`BOUNCELAND_ENTRY_ENABLED`).
  **Bounceland:** o `play_land` já tira o bounceland do conjunto de candidatos quando não há terreno em campo (sem outro terreno ele devolve a si mesmo), então no T1 ele nunca chega ao `tapped_first_pick` (teste B1b: com [Izzet Boilerworks, Island, Spyglass Siren] joga o Island).
- **Gerador de mana da lista:** só `Sol Ring` (lista derivada do oráculo por `gera_geradores_t1.py`); Esper Sentinel e Authority of the Consuls, os dois nomes do usuário, estão em `T1_IMPORTANT_SPELLS` e só contam se a lista os tiver (o simulador não os tem).

## Resultado (pareado, mesmas sementes; `resumos/ab_*.txt`; diferenças em pontos percentuais, IC95%)
| N, modo | partidas idênticas ao antes | comandante até T2 | até T3 | até T4 | até T5 | até T6 | nunca conjurar |
|---|---|---|---|---|---|---|---|
| 10.000, padrão | 88,8% | +9,27 ±0,57 | +1,20 ±0,23 | +0,33 ±0,11 | +0,10 ±0,06 | 0,00 (nenhuma partida difere) | 0,00 (nenhuma partida difere) |
| 10.000, resiliência | 88,8% | +9,27 ±0,57 | +1,81 ±0,27 | +0,57 ±0,15 | +0,23 ±0,11 | +0,08 ±0,07 | -0,03 ±0,03 |
| 2.000, padrão | 88,3% | +9,25 ±1,27 | +1,30 ±0,50 | +0,20 ±0,20 | 0,00 (nenhuma partida difere) | 0,00 (nenhuma partida difere) | 0,00 (nenhuma partida difere) |
| 2.000, resiliência | 88,3% | +9,25 ±1,27 | +1,85 ±0,59 | +0,50 ±0,31 | +0,30 ±0,24 | +0,15 ±0,17 | -0,05 ±0,10 |

### Sensibilidade às decisões minhas (N = 10.000, padrão; pareado contra o `antes`)

| variante | partidas idênticas ao antes | comandante até T2 | até T3 | até T4 |
|---|---|---|---|---|
| `depois` | 88,8% | +9,27 ±0,57 | +1,20 ±0,23 | +0,33 ±0,11 |
| `T1_sem_geradores` | 86,9% | +10,56 ±0,60 | +1,30 ±0,24 | +0,36 ±0,12 |
| `T1_todos_1drops` | 98,5% | -1,21 ±0,21 | -0,02 ±0,03 | 0,00 (nenhuma partida difere) |

Partidas em que a política escolheu diferente da regra antiga (medidas no teste de bit-identidade, `T1_POLICY_CHANGES_ANYWHERE`): **10,88%** das 40.000 execuções (2 modos).

## Validação (Regras #1 e #10)
- **Smoke** (`resumos/smoke.txt`): 98 cartas, 74 distintas, 0 desconhecidas, 0 duplicadas não-básicas; 200 partidas por modo, antes e depois, sem exceção.
- **Teste dirigido** (`testes/testes_dirigidos.py`, saída em `resumos/testes_dirigidos.txt`): **17 testes OK, 0 falhas**, cada caso com a chave ligada e com a chave desligada (controle de corte).
- **Regressão 20.000 × 2 modos × 2 configurações** (`resumos/regressao_20000.txt`): 0 exceções, o invariante genérico 'carta acima do baralho' dispara em 3.947 (padrão) e 1.844 (resiliência) das 20.000 partidas com a chave LIGADA e em 3.948 e 1.855 com a DESLIGADA: **não vem da política** (diferença de 1 e 11 partidas). Causa lida em amostra de 300 partidas (`orquestracao/notas_deck.md`): cópias-ficha do Bloodforged Battle-Axe (63 de 64 partidas sinalizadas; oráculo: *"create a token that's a copy of this Equipment"*) e 2 do Academy Manufactor (causa não confirmada). Falso positivo pré-existente: aqui só 0 exceções e 0 contadores negativos estão provados, com a chave ligada e desligada.
- **Bit-identidade 20.000 × 2 modos** (`resumos/bitident_20000.txt`, 4 blocos de 5.000 sementes 5.000.000–5.019.999; `orquestracao/bitident_t1.py`): chave desligada == `91f4173` em **40.000 de 40.000** execuções; diagnóstico sem efeito em 40.000;
  chave ligada: **35.646 execuções em que a política nunca escolheu diferente, idênticas ao `91f4173`** (ignorando os dois contadores legados `tapped_land_first_*`, que a política nova conta em mais situações sem mudar a jogada), e 4.354 com troca de decisão (as únicas que podem diferir); **0 divergências**. O script exige > 0 partidas em cada grupo.
- **Determinismo** (`resumos/determinismo.txt`): 3 `PYTHONHASHSEED` (11, 22, 33) × 1.500 sementes × 2 modos, campo a campo no estado final: **0 e 0 sementes divergentes** (padrão e resiliência).

## Arquivos
| arquivo | o que é | status |
|---|---|---|
| `dados/raw_ab_{2000,10000}{,_resiliencia}.json.xz` | bruto do A/B (variantes `antes`, `depois` e de sensibilidade; colunas-v1) | usado |
| `resumos/ab_*.txt` | tabelas (função só do bruto: `driver.py sum`) | usado (`cmp`) |
| `resumos/{smoke,regressao_20000,bitident_20000,determinismo,testes_dirigidos,status,log_driver}.txt`, `resumos/bitident_chunk_*.txt` | saída de cada etapa | usado |
| `codigo/*_ANTES_91f4173.py` | o simulador como estava (commit `91f4173`) | snapshot |
| `testes/testes_dirigidos.py` | testes dirigidos com controle de corte | usado |
| `orquestracao/{abgen.py,driver.py,config.json,bitident_t1.py,rodar_tudo.sh,verificar_reproducao.sh,notas_deck.md}` | harness (`driver.py`/`abgen.py` do Tam, com os indicadores de T2) | usado |
| `SHA256SUMS`, `descomprimir.sh` | somas e descompressão | ver abaixo |

Reproduz: `bash captain-storm-izzet/resultados-ab/2026-12-14-politica-terreno-t1/orquestracao/verificar_reproducao.sh` (refaz as 4 tabelas dos brutos e compara por `cmp`, refaz os testes dirigidos contra o simulador VIVO e compara por `cmp`, testa os `.xz` e confere o `SHA256SUMS`).
**Não re-executa** o A/B, a regressão, a bit-identidade e o determinismo: são as saídas das execuções originais (re-simular exigiria o simulador exatamente como estava; o hash do simulador vivo vai no `SHA256SUMS` do repositório).

## Não coberto (Regra #7)
- **A regra é do usuário só no T1 e só para o Tam em sua origem**; aqui foi estendida por pedido dele (*"Sim, sempre"*). O T2 em diante segue a regra de 2026-10-05; **não** portei o `UNTAPPED_ENABLING_PICK` do Tam (terreno que libera uma magia do T2, medido à parte no Tam: custo −0,68 ±0,19 pontos de comandante até o T3).
- A definição de "importante" (geradores de MV ≤ 1) é **decisão minha**, não dele; a variante `T1_sem_geradores` mede a leitura contrária.
- Não meço quanto o T2 melhora além do comandante (mana, permanentes no T2, geradores em campo): o indicador usado é o comandante até T2..T6 e os campos agregados do resultado final.
- O ensaio a seco olha o resto da fase pré-combate com o jogo que o simulador faz; não enxerga uma jogada melhor que o simulador não faz.
- Os números anteriores deste deck foram medidos com a regra antiga do T1; a linha de base inteira não foi refeita.
