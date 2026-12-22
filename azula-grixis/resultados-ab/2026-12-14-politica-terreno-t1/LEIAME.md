# Fire Lord Azula: política do terreno do T1 (Regra 23, estendida em 2026-12-14): A/B, regressão, bit-identidade e determinismo

Arquivo da Regra #8 (`CLAUDE.md`). **Status: validado em 2026-12-14** (números lidos dos resumos arquivados por `orquestracao/gera_docs_t1.py`; o que NÃO foi coberto está em "Não coberto"). Origem: o usuário pediu a política no
simulador do Tam em 2026-12-11 (*"Quero que o terreno no T1 seja sempre tapped a não ser que não haja deste tipo (triomas, etc), no simulador. Se houver um terreno que entra desvirado e uma magia importante para o T1 (ex: Esper Sentinel, Authority of the consuls, etc), isso tb é prioridade. Caso contrario, sempre jogue um terreno virado no T1 para permitir jogar cartas melhores no T2 (especialmente geradores de mana, sejam criartuas, artefatos ou o que for!)."*)
e, perguntado se estendia aos outros simuladores, respondeu em 2026-12-14: ***"Sim, sempre"***. Visão geral dos 20 simuladores: `terreno-t1-todos-os-simuladores-2026-12-14/LEIAME.md`.

## A regra e o que muda neste simulador (`azula-grixis/azula_goldfish_v1.py`)
No **T1**, havendo na mão um terreno que **não dá mana neste turno** (entra virado, ou uma fetch que busca um terreno virado: o que conta é o mana MEDIDO no ensaio a seco, não o nome) e um que dá, joga o primeiro, **salvo** se
o que dá mana faz sair da mão uma **magia importante** que o virado não faz sair; aí joga esse. Sem os dois tipos na mão, o comportamento de sempre. **O T2 não muda** (segue a regra de 2026-10-05, por MV do ensaio a seco).
Chaves (padrão ligadas; desligadas = `6d967b1`, bit a bit): `T1_ALL_ONE_DROPS_IMPORTANT`, `T1_MANA_GENERATORS_IMPORTANT`, `T1_TAPPED_LAND_FIRST`, mais `T1_IMPORTANT_SPELLS` (os dois nomes do usuário, só contam se a lista os tiver), `T1_MANA_GENERATORS` e o diagnóstico `T1_POLICY_DIAG`.

- **"Importante" tem duas partes, e só uma é do usuário.** Dele: *Esper Sentinel* e *Authority of the Consuls*. **Minha, declarada:** os geradores de mana de MV ≤ 1 contam como importantes (o objetivo declarado é o T2 forte "especialmente geradores de mana"). Lista deste deck, derivada por script do oráculo (`gera_geradores_t1.py`): Sol Ring.
  Variante de sensibilidade `T1_sem_geradores` mede a leitura contrária; `T1_todos_1drops` (toda magia que o terreno desvirado libera conta) volta a jogar o desvirado sempre que ele libera uma magia, que é o que a regra antiga do T1 fazia (MV > 0): o teste dirigido `A1d` mostra o mecanismo e a tabela de sensibilidade mostra quantas partidas diferem do `antes` (se 100,0% idênticas, a variante coincide com a regra antiga nessas sementes e não acrescenta informação). **Se o usuário disser que não, é só desligar a chave.**
- Esper Sentinel nesta lista: não; Authority of the Consuls: não (conferido contra a `lista.md`).

## Particularidades deste simulador
- **Ensaio a seco:** o `_tl_dry_run_mv` de 2026-10-05 virou `_tl_dry_run` (devolve o que saiu da mão e o mana do terreno recém-jogado); o `_tl_dry_run_mv` antigo é um invólucro sobre ele (a regra do T2 não mudou). O ensaio joga o terreno pelo `play_land(sim, [])` forçado.
  O "mana do terreno neste turno" é `total_mana(sim)` logo depois desse `play_land`; no T1 o `total_mana` antes do terreno é 0 (teste E1), então o valor absoluto é o do próprio terreno.
- **Fetch (Seething Landscape, Grixis Panorama):** as duas têm a tag `sac_fetch_ubr`. O oráculo (cache) manda o terreno buscado entrar **virado** ("put it onto the battlefield tapped"), e o `crack_fetch` deste simulador faz isso (`tapped_land_this_turn = pick`), então o ensaio mede 0 de mana: a fetch conta como terreno virado para a regra (teste B1: com a chave ligada joga a fetch, o terreno buscado entra virado e o mana do turno é 0; com a chave desligada joga o Island da mão e o mana é 1). A Grixis Panorama só cracka se houver `{1}` sobrando (`remaining_mana >= 1`); no T1 não há, e ela fica em campo dando `{C}`, o que o ensaio mede mana 1, desvirada (conferido por execução: mão [Grixis Panorama, Gingerbrute] no T1 deixa só a Panorama em campo, mana 1). Sem prefiltro de nome: o `play_land` do ensaio decide.
- **Terrenos virados deste deck:** `_tl_is_tapped` = `land_enters_tapped` (lido do arquivo, não alterado): `etb_tapped`, reveal lands (virado se a mão não tem Island/Swamp ou Island/Mountain), check lands e battle land (condição lida do campo), `basicland_tapped` (Fire Nation Palace: virado enquanto não houver Island/Mountain/Swamp em campo) e shock lands sempre desviradas (premissa antiga do simulador: paga os 2 de vida). A face de terreno de MDFC fica fora do dilema virado × desvirado (`MDFC_LAND_FACES`), como já ficava.
- **Gerador de mana da lista:** só `Sol Ring` (lista derivada do oráculo por `gera_geradores_t1.py`); Esper Sentinel e Authority of the Consuls, os dois nomes do usuário, estão em `T1_IMPORTANT_SPELLS` e só contam se a lista os tiver.

## Resultado (pareado, mesmas sementes; `resumos/ab_*.txt`; diferenças em pontos percentuais, IC95%)
| N, modo | partidas idênticas ao antes | comandante até T2 | até T3 | até T4 | até T5 | até T6 | nunca conjurar |
|---|---|---|---|---|---|---|---|
| 10.000, padrão | 87,1% | +0,03 ±0,03 | +0,56 ±0,19 | +0,17 ±0,28 | -0,44 ±0,21 | -0,25 ±0,17 | +0,13 ±0,08 |
| 10.000, resiliência | 87,1% | +0,03 ±0,03 | +0,54 ±0,18 | +0,09 ±0,29 | -0,36 ±0,22 | -0,31 ±0,18 | +0,14 ±0,09 |
| 2.000, padrão | 86,8% | 0,00 (nenhuma partida difere) | +0,65 ±0,40 | +0,45 ±0,70 | -0,30 ±0,50 | -0,20 ±0,42 | +0,10 ±0,20 |
| 2.000, resiliência | 86,8% | 0,00 (nenhuma partida difere) | +0,55 ±0,38 | +0,40 ±0,73 | -0,30 ±0,55 | -0,15 ±0,45 | +0,15 ±0,22 |

### Sensibilidade às decisões minhas (N = 10.000, padrão; pareado contra o `antes`)

| variante | partidas idênticas ao antes | comandante até T2 | até T3 | até T4 |
|---|---|---|---|---|
| `depois` | 87,1% | +0,03 ±0,03 | +0,56 ±0,19 | +0,17 ±0,28 |
| `T1_sem_geradores` | 84,4% | -0,43 ±0,13 | +0,55 ±0,22 | +0,16 ±0,30 |
| `T1_todos_1drops` | 90,4% | +0,03 ±0,03 | +0,49 ±0,17 | +0,06 ±0,26 |

Partidas em que a política escolheu diferente da regra antiga (medidas no teste de bit-identidade, `T1_POLICY_CHANGES_ANYWHERE`): **11,00%** das 40.000 execuções (2 modos).

## Validação (Regras #1 e #10)
- **Smoke** (`resumos/smoke.txt`): 99 cartas, 86 distintas, 0 desconhecidas, 0 duplicadas não-básicas; 200 partidas por modo, antes e depois, sem exceção.
- **Teste dirigido** (`testes/testes_dirigidos.py`, saída em `resumos/testes_dirigidos.txt`): **17 testes OK, 0 falhas**, cada caso com a chave ligada e com a chave desligada (controle de corte).
- **Regressão 20.000 × 2 modos × 2 configurações** (`resumos/regressao_20000.txt`): 0 exceções, 0 carta acima do baralho, com a chave ligada e desligada.
- **Bit-identidade 20.000 × 2 modos** (`resumos/bitident_20000.txt`, 4 blocos de 5.000 sementes 5.000.000–5.019.999; `orquestracao/bitident_t1.py`): chave desligada == `6d967b1` em **40.000 de 40.000** execuções; diagnóstico sem efeito em 40.000;
  chave ligada: **35.600 execuções em que a política nunca escolheu diferente, idênticas ao `6d967b1`** (ignorando os dois contadores legados `tapped_land_first_*`, que a política nova conta em mais situações sem mudar a jogada), e 4.400 com troca de decisão (as únicas que podem diferir); **0 divergências**. O script exige > 0 partidas em cada grupo.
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

Reproduz: `bash azula-grixis/resultados-ab/2026-12-14-politica-terreno-t1/orquestracao/verificar_reproducao.sh` (refaz as 4 tabelas dos brutos e compara por `cmp`, refaz os testes dirigidos contra o simulador VIVO e compara por `cmp`, testa os `.xz` e confere o `SHA256SUMS`).
**Não re-executa** o A/B, a regressão, a bit-identidade e o determinismo: são as saídas das execuções originais (re-simular exigiria o simulador exatamente como estava; o hash do simulador vivo vai no `SHA256SUMS` do repositório).

## Não coberto (Regra #7)
- **A regra é do usuário só no T1 e só para o Tam em sua origem**; aqui foi estendida por pedido dele (*"Sim, sempre"*). O T2 em diante segue a regra de 2026-10-05; **não** portei o `UNTAPPED_ENABLING_PICK` do Tam (terreno que libera uma magia do T2, medido à parte no Tam: custo −0,68 ±0,19 pontos de comandante até o T3).
- A definição de "importante" (geradores de MV ≤ 1) é **decisão minha**, não dele; a variante `T1_sem_geradores` mede a leitura contrária.
- Não meço quanto o T2 melhora além do comandante (mana, permanentes no T2, geradores em campo): o indicador usado é o comandante até T2..T6 e os campos agregados do resultado final.
- O ensaio a seco olha o resto da fase pré-combate com o jogo que o simulador faz; não enxerga uma jogada melhor que o simulador não faz.
- Os números anteriores deste deck foram medidos com a regra antiga do T1; a linha de base inteira não foi refeita.
