# The Prismatic Bridge: política do terreno do T1 (Regra 23, estendida em 2026-12-14): A/B, regressão, bit-identidade e determinismo

Arquivo da Regra #8 (`CLAUDE.md`). **Status: validado em 2026-12-14** (números lidos dos resumos arquivados por `orquestracao/gera_docs_t1.py`; o que NÃO foi coberto está em "Não coberto"). Origem: o usuário pediu a política no
simulador do Tam em 2026-12-11 (*"Quero que o terreno no T1 seja sempre tapped a não ser que não haja deste tipo (triomas, etc), no simulador. Se houver um terreno que entra desvirado e uma magia importante para o T1 (ex: Esper Sentinel, Authority of the consuls, etc), isso tb é prioridade. Caso contrario, sempre jogue um terreno virado no T1 para permitir jogar cartas melhores no T2 (especialmente geradores de mana, sejam criartuas, artefatos ou o que for!)."*)
e, perguntado se estendia aos outros simuladores, respondeu em 2026-12-14: ***"Sim, sempre"***. Visão geral dos 20 simuladores: `terreno-t1-todos-os-simuladores-2026-12-14/LEIAME.md`.

## A regra e o que muda neste simulador (`prismatic-bridge-wurbg/prismatic_bridge_goldfish_v1.py`)
No **T1**, havendo na mão um terreno que **não dá mana neste turno** (entra virado, ou uma fetch que busca um terreno virado: o que conta é o mana MEDIDO no ensaio a seco, não o nome) e um que dá, joga o primeiro, **salvo** se
o que dá mana faz sair da mão uma **magia importante** que o virado não faz sair; aí joga esse. Sem os dois tipos na mão, o comportamento de sempre. **O T2 não muda** (segue a regra de 2026-10-05, por MV do ensaio a seco).
Chaves (padrão ligadas; desligadas = `a62dc75`, bit a bit): `T1_ALL_ONE_DROPS_IMPORTANT`, `T1_MANA_GENERATORS_IMPORTANT`, `T1_TAPPED_LAND_FIRST`, mais `T1_IMPORTANT_SPELLS` (os dois nomes do usuário, só contam se a lista os tiver), `T1_MANA_GENERATORS` e o diagnóstico `T1_POLICY_DIAG`.

- **"Importante" tem duas partes, e só uma é do usuário.** Dele: *Esper Sentinel* e *Authority of the Consuls*. **Minha, declarada:** os geradores de mana de MV ≤ 1 contam como importantes (o objetivo declarado é o T2 forte "especialmente geradores de mana"). Lista deste deck, derivada por script do oráculo (`gera_geradores_t1.py`): Delighted Halfling, Sol Ring.
  Variante de sensibilidade `T1_sem_geradores` mede a leitura contrária; `T1_todos_1drops` (toda magia que o terreno desvirado libera conta) volta a jogar o desvirado sempre que ele libera uma magia, que é o que a regra antiga do T1 fazia (MV > 0): o teste dirigido `A1d` mostra o mecanismo e a tabela de sensibilidade mostra quantas partidas diferem do `antes` (se 100,0% idênticas, a variante coincide com a regra antiga nessas sementes e não acrescenta informação). **Se o usuário disser que não, é só desligar a chave.**
- Esper Sentinel nesta lista: não; Authority of the Consuls: não (conferido contra a `lista.md`).

## Particularidades deste simulador
# Notas do deck: Prismatic Bridge (`prismatic-bridge-wurbg/prismatic_bridge_goldfish_v1.py`), política do terreno do T1

Fatos conferidos por execução (`python3 -I`, estado mínimo, `play_land` real) e por leitura do arquivo ANTES de aplicar o patch; nada daqui é de memória.

- **Lista (99 cartas, `parse_decklist(DECKLIST_TEXT)`; 37 terrenos distintos):** Esper Sentinel e Authority of the Consuls **não estão** na lista (conferido no `CARD_DB`). Geradores de mana (critério de `gera_geradores_t1.py`): **Delighted Halfling** e **Sol Ring**. Outros 1-drops não-terreno: Oath of Nissa, Path to Exile, Swan Song, Swords to Plowshares, Veil of Summer (contam como "importante" só na sensibilidade `T1_todos_1drops`).
- **Terrenos que não dão mana no turno em que entram:** a regra antiga do T1 (`_tl_is_tapped`) conhecia só **The World Tree** ("This land enters tapped"). A política nova mede o mana depois do `play_land` do ensaio a seco (`total_mana`), então enxerga também: **Fabled Passage** (`total_mana` ignora a carta por tag `fabled_passage`: ela não tem habilidade de mana; busca um básico VIRADO com menos de 4 terrenos, `try_fabled_passage`) e **shockland que `_shock_pays_life` não paga** (entra virada). Conferido por execução (testes G2, G3): Forest 1, The World Tree 0, Fabled Passage 0, Steam Vents sem G na mão 0.
- **Shockland:** `_shock_pays_life` (convenção do motor, não minha) só paga os 2 de vida quando o mana muda o que se conjura neste turno (`_greedy_spend`). Efeito do T1: [Steam Vents, Snow-Covered Forest, Delighted Halfling] jogava a Steam Vents virada e **perdia o Halfling do T1**; agora joga o Forest (testes C1/C1c). [Steam Vents, Snow-Covered Island, Swan Song]: a Steam Vents paga e dá mana, mesma jogada com e sem a chave (C2).
- **O override `COMMANDER_ENABLING_LAND` não atua no T1:** ele só troca o terreno se algum terreno da mão deixar a Prismatic Bridge (MV 5, `{W}{U}{B}{R}{G}`) conjurável neste turno; com 1 terreno (e mesmo com Sol Ring) isso é impossível. Teste E1/E2: mesma jogada com a chave dele ligada e desligada, contador global do override em 0. No ensaio a seco `_TL_FORCED` já desliga o override.
- **Landfall × terreno:** `play_turn` chama `cast_landfall_payoffs_first` (Evolution Sage, MV 3) antes de `play_land`; no T1 a Sage nunca é conjurável (MV 3 com 0 mana), e o `_hoist_loses_a_play` chama `play_land` em cópias profundas, onde o `_t1_land_pick` roda de novo (custo de tempo, sem efeito no estado real: o ensaio é sobre cópia e restaura o `random`). `T1_POLICY_CHANGES_ANYWHERE` conta mudanças também nessas cópias, então a bit-identidade (grupo "sem troca") é conservadora.
- **Observação sobre o indicador:** `bridge_cast_turn__ate_T2` só pode valer perto de 0 (MV 5); o efeito da política aparece de T3 em diante e nos indicadores de mana/terrenos; o T2 é mantido no destaque por simetria com os outros decks.

## Resultado (pareado, mesmas sementes; `resumos/ab_*.txt`; diferenças em pontos percentuais, IC95%)
| N, modo | partidas idênticas ao antes | comandante até T2 | até T3 | até T4 | até T5 | até T6 | nunca conjurar |
|---|---|---|---|---|---|---|---|
| 10.000, padrão | 44,0% | 0,00 (nenhuma partida difere) | +0,06 ±0,06 | +0,05 ±0,20 | -0,02 ±0,27 | -0,26 ±0,30 | +0,11 ±0,13 |
| 10.000, resiliência | 44,7% | 0,00 (nenhuma partida difere) | +0,39 ±0,13 | +0,37 ±0,25 | +0,18 ±0,30 | +0,00 ±0,28 | +0,19 ±0,18 |
| 2.000, padrão | 43,0% | 0,00 (nenhuma partida difere) | 0,00 (nenhuma partida difere) | -0,20 ±0,44 | -0,45 ±0,66 | -0,75 ±0,67 | +0,05 ±0,29 |
| 2.000, resiliência | 43,9% | 0,00 (nenhuma partida difere) | +0,20 ±0,20 | +0,20 ±0,54 | +0,05 ±0,67 | -0,05 ±0,63 | -0,25 ±0,32 |

### Sensibilidade às decisões minhas (N = 10.000, padrão; pareado contra o `antes`)

| variante | partidas idênticas ao antes | comandante até T2 | até T3 | até T4 |
|---|---|---|---|---|
| `depois` | 44,0% | 0,00 (nenhuma partida difere) | +0,06 ±0,06 | +0,05 ±0,20 |
| `T1_sem_geradores` | 43,1% | -0,01 ±0,02 | -0,06 ±0,08 | +0,23 ±0,22 |
| `T1_todos_1drops` | 44,8% | 0,00 (nenhuma partida difere) | +0,07 ±0,05 | +0,26 ±0,20 |

**Leitura honesta (Regra #7):** o efeito sobre o comandante é pequeno. No padrão (N = 10.000) nenhum horizonte exclui 0 com folga: até T3 +0,06 ±0,06, T4 +0,05 ±0,20, T5 −0,02 ±0,27, T6 −0,26 ±0,30 pontos; na resiliência até T3 **+0,39 ±0,13** (significativo) e T4 +0,37 ±0,25 (não). Os indicadores de 1ª conjuração mostram o mesmo tamanho: `bridge_first_cast_turn__ate_T3` +0,44 ±0,13 (padrão) e +0,47 ±0,14 (resiliência) e `first_pw_hit_turn__ate_T4` +0,27 ±0,10 / +0,34 ±0,12 pontos (`resumos/ab_10000*.txt`). A política escolhe diferente da antiga em 33,23% das execuções, mas só uma fração disso muda o resultado medido; **a causa do ganho no T3 não foi investigada** (medi o resultado, não o mecanismo). `T1_sem_geradores` (Sol Ring e Delighted Halfling fora da lista de "importantes") dá T3 −0,06 ±0,08 e T4 +0,23 ±0,22 (n.s.) e `T1_todos_1drops` T4 +0,26 ±0,20 (n.s.): nesta lista a decisão minha sobre os geradores **não muda a conclusão**. O lote de 2.000 é compatível (intervalos incluem 0). **A 1ª geração deste texto usou o prefixo errado `commander_cast_turn` (o PB mede o comandante em `bridge_cast_turn`) e imprimiu "0,00 (nenhuma partida difere)" em toda a tabela, o que era vácuo; o gerador passou a ler o prefixo de `destaque` e a recusar prefixo ausente.**

Partidas em que a política escolheu diferente da regra antiga (medidas no teste de bit-identidade, `T1_POLICY_CHANGES_ANYWHERE`): **33,23%** das 40.000 execuções (2 modos).

## Validação (Regras #1 e #10)
- **Smoke** (`resumos/smoke.txt`): 99 cartas, 99 distintas, 0 desconhecidas, 0 duplicadas não-básicas; 200 partidas por modo, antes e depois, sem exceção.
- **Teste dirigido** (`testes/testes_dirigidos.py`, saída em `resumos/testes_dirigidos.txt`): **28 testes OK, 0 falhas**, cada caso com a chave ligada e com a chave desligada (controle de corte).
- **Regressão 20.000 × 2 modos × 2 configurações** (`resumos/regressao_20000.txt`): 0 exceções, 0 carta acima do baralho, com a chave ligada e desligada.
- **Bit-identidade 20.000 × 2 modos** (`resumos/bitident_20000.txt`, 4 blocos de 5.000 sementes 5.000.000–5.019.999; `orquestracao/bitident_t1.py`): chave desligada == `a62dc75` em **40.000 de 40.000** execuções; diagnóstico sem efeito em 40.000;
  chave ligada: **26.707 execuções em que a política nunca escolheu diferente, idênticas ao `a62dc75`** (ignorando os dois contadores legados `tapped_land_first_*`, que a política nova conta em mais situações sem mudar a jogada), e 13.293 com troca de decisão (as únicas que podem diferir); **0 divergências**. O script exige > 0 partidas em cada grupo.
- **Determinismo — 1ª execução INVÁLIDA, refeita à mão:** o `rodar_tudo.sh` desta pasta chamou `det_check.sh` sem o argumento `extra`, e o `simulate_one` do PB exige `with_greater_auramancy` (`TypeError`), então a 1ª execução deu `ERRO JSONDecodeError` no modo padrão (`resumos/determinismo_INVALIDO_1a_execucao.txt`, guardado e marcado). A `resumos/determinismo.txt` válida veio de `cd varredura-2026-10-05/scripts && bash det_check.sh prismatic-bridge-wurbg prismatic_bridge_goldfish_v1.py 8 1500 '[false]'`; o `rodar_tudo.sh` arquivado aqui já passa o `extra` do `config.json` (conserto feito depois da execução original).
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

Reproduz: `bash prismatic-bridge-wurbg/resultados-ab/2026-12-14-politica-terreno-t1/orquestracao/verificar_reproducao.sh` (refaz as 4 tabelas dos brutos e compara por `cmp`, refaz os testes dirigidos contra o simulador VIVO e compara por `cmp`, testa os `.xz` e confere o `SHA256SUMS`).
**Não re-executa** o A/B, a regressão, a bit-identidade e o determinismo: são as saídas das execuções originais (re-simular exigiria o simulador exatamente como estava; o hash do simulador vivo vai no `SHA256SUMS` do repositório).

## Não coberto (Regra #7)
- **A regra é do usuário só no T1 e só para o Tam em sua origem**; aqui foi estendida por pedido dele (*"Sim, sempre"*). O T2 em diante segue a regra de 2026-10-05; **não** portei o `UNTAPPED_ENABLING_PICK` do Tam (terreno que libera uma magia do T2, medido à parte no Tam: custo −0,68 ±0,19 pontos de comandante até o T3).
- A definição de "importante" (geradores de MV ≤ 1) é **decisão minha**, não dele; a variante `T1_sem_geradores` mede a leitura contrária.
- Não meço quanto o T2 melhora além do comandante (mana, permanentes no T2, geradores em campo): o indicador usado é o comandante até T2..T6 e os campos agregados do resultado final.
- O ensaio a seco olha o resto da fase pré-combate com o jogo que o simulador faz; não enxerga uma jogada melhor que o simulador não faz.
- Os números anteriores deste deck foram medidos com a regra antiga do T1; a linha de base inteira não foi refeita.
