# Ms. Bumbleflower: política do terreno do T1 (Regra 23, estendida em 2026-12-14): A/B, regressão, bit-identidade e determinismo

Arquivo da Regra #8 (`CLAUDE.md`). **Status: validado em 2026-12-14** (números lidos dos resumos arquivados por `orquestracao/gera_docs_t1.py`; o que NÃO foi coberto está em "Não coberto"). Origem: o usuário pediu a política no
simulador do Tam em 2026-12-11 (*"Quero que o terreno no T1 seja sempre tapped a não ser que não haja deste tipo (triomas, etc), no simulador. Se houver um terreno que entra desvirado e uma magia importante para o T1 (ex: Esper Sentinel, Authority of the consuls, etc), isso tb é prioridade. Caso contrario, sempre jogue um terreno virado no T1 para permitir jogar cartas melhores no T2 (especialmente geradores de mana, sejam criartuas, artefatos ou o que for!)."*)
e, perguntado se estendia aos outros simuladores, respondeu em 2026-12-14: ***"Sim, sempre"***. Visão geral dos 20 simuladores: `terreno-t1-todos-os-simuladores-2026-12-14/LEIAME.md`.

## A regra e o que muda neste simulador (`ms-bumbleflower-bant/bumbleflower_goldfish_v1.py`)
No **T1**, havendo na mão um terreno que **não dá mana neste turno** (entra virado, ou uma fetch que busca um terreno virado: o que conta é o mana MEDIDO no ensaio a seco, não o nome) e um que dá, joga o primeiro, **salvo** se
o que dá mana faz sair da mão uma **magia importante** que o virado não faz sair; aí joga esse. Sem os dois tipos na mão, o comportamento de sempre. **O T2 não muda** (segue a regra de 2026-10-05, por MV do ensaio a seco).
Chaves (padrão ligadas; desligadas = `6d967b1`, bit a bit): `T1_ALL_ONE_DROPS_IMPORTANT`, `T1_MANA_GENERATORS_IMPORTANT`, `T1_TAPPED_LAND_FIRST`, mais `T1_IMPORTANT_SPELLS` (os dois nomes do usuário, só contam se a lista os tiver), `T1_MANA_GENERATORS` e o diagnóstico `T1_POLICY_DIAG`.

- **"Importante" tem duas partes, e só uma é do usuário.** Dele: *Esper Sentinel* e *Authority of the Consuls*. **Minha, declarada:** os geradores de mana de MV ≤ 1 contam como importantes (o objetivo declarado é o T2 forte "especialmente geradores de mana"). Lista deste deck, derivada por script do oráculo (`gera_geradores_t1.py`): Birds of Paradise, Elvish Mystic, Sol Ring.
  Variante de sensibilidade `T1_sem_geradores` mede a leitura contrária; `T1_todos_1drops` (toda magia que o terreno desvirado libera conta) volta a jogar o desvirado sempre que ele libera uma magia, que é o que a regra antiga do T1 fazia (MV > 0): o teste dirigido `A1d` mostra o mecanismo e a tabela de sensibilidade mostra quantas partidas diferem do `antes` (se 100,0% idênticas, a variante coincide com a regra antiga nessas sementes e não acrescenta informação). **Se o usuário disser que não, é só desligar a chave.**
- Esper Sentinel nesta lista: sim; Authority of the Consuls: não (conferido contra a `lista.md`).

## Particularidades deste simulador
- **Ensaio a seco:** o `_tl_dry_run_mv` de 2026-10-05 virou `_tl_dry_run` (devolve o que saiu da mão e o mana do terreno recém-jogado); o `_tl_dry_run_mv` antigo é um invólucro sobre ele (a regra do T2 não mudou). O ensaio joga o terreno pelo `play_land(sim, [])` forçado.
  O "mana do terreno neste turno" é `total_mana(sim)` logo depois desse `play_land`; no T1 o `total_mana` antes do terreno é 0 (teste E1) e o ensaio mede Island = 1, Seaside Citadel = 0 (teste E2). `lands_available` desconta o terreno marcado em `tapped_land_this_turn`.
- **Terrenos virados deste deck:** `_tl_is_tapped` = `land_enters_tapped` (lido do arquivo, não alterado): `etb_tapped` (Seaside Citadel), reveal land (virado se a mão não tem Forest/Island), check lands (por tipo ou contagem), `surveil_opponent_tapped` (premissa 1v1 antiga: sempre desvirado) e shock land sempre desvirada (paga os 2 de vida).
- **Esper Sentinel e Authority of the Consuls:** Esper Sentinel está na lista (`{W}`, MV 1) e conta como magia importante pelo nome que o usuário deu (testes A6/A6c com controle de corte: com `T1_IMPORTANT_SPELLS` vazio o resultado volta a ser o terreno virado).
- **Geradores de mana da lista** (derivados do oráculo por `gera_geradores_t1.py`): Birds of Paradise, Elvish Mystic e Sol Ring. **Decisão minha, não dele** (`T1_MANA_GENERATORS_IMPORTANT`); a variante `T1_sem_geradores` mede a leitura contrária.
- **ACHADO FORA DO ESCOPO, NÃO CORRIGIDO: mana fantasma da Tranquil Landscape.** O oráculo (`{T}, Sacrifice this land: Search your library for a basic Forest, Island, or Plains card, put it onto the battlefield tapped`) manda o terreno buscado entrar virado. O `play_land` deste simulador põe o básico em campo com `tapped=True`, mas não marca `tapped_land_this_turn`, e `lands_available` conta todo permanente de `LAND_NAMES`: **o básico buscado dá mana no próprio turno** (execução: mão `[Tranquil Landscape]` no T1 deixa `[Forest(tapped=True)]` em campo com `total_mana = 1`, igual a um Forest jogado desvirado; `Seaside Citadel` dá 0). É a classe "mana fantasma" da taxonomia da Regra #1. Consequência para esta política: o ensaio mede a Tranquil Landscape como terreno que **dá mana** (1), então a política a trata como desvirada, o oposto do oráculo (teste F1 documenta o valor atual). **Por que não corrigi aqui:** é uma correção de motor com efeito próprio (toda partida que joga a Tranquil Landscape muda), que precisa da sua chave, bit-identidade, A/B e teste, e misturá-la com a política confundiria as duas medidas. Fica registrada como pendência para o usuário decidir.

## Resultado (pareado, mesmas sementes; `resumos/ab_*.txt`; diferenças em pontos percentuais, IC95%)
| N, modo | partidas idênticas ao antes | comandante até T2 | até T3 | até T4 | até T5 | até T6 | nunca conjurar |
|---|---|---|---|---|---|---|---|
| 10.000, padrão | 63,6% | +0,12 ±0,07 | +0,25 ±0,31 | -1,05 ±0,30 | -0,40 ±0,18 | -0,07 ±0,12 | +0,00 ±0,04 |
| 10.000, resiliência | 63,6% | +0,12 ±0,07 | +0,25 ±0,30 | -0,98 ±0,34 | -0,25 ±0,27 | -0,07 ±0,23 | +0,04 ±0,10 |
| 2.000, padrão | 65,4% | +0,20 ±0,20 | +0,15 ±0,61 | -0,65 ±0,70 | -0,50 ±0,37 | -0,30 ±0,24 | 0,00 (nenhuma partida difere) |
| 2.000, resiliência | 65,4% | +0,20 ±0,20 | +0,25 ±0,60 | -0,40 ±0,76 | -0,50 ±0,48 | -0,25 ±0,49 | +0,00 ±0,14 |

### Sensibilidade às decisões minhas (N = 10.000, padrão; pareado contra o `antes`)

| variante | partidas idênticas ao antes | comandante até T2 | até T3 | até T4 |
|---|---|---|---|---|
| `depois` | 63,6% | +0,12 ±0,07 | +0,25 ±0,31 | -1,05 ±0,30 |
| `T1_sem_geradores` | 58,6% | -0,54 ±0,15 | -0,51 ±0,33 | -1,12 ±0,31 |
| `T1_todos_1drops` | 72,2% | +0,12 ±0,07 | -0,08 ±0,24 | -0,98 ±0,24 |

**Leitura honesta (Regra #7):** neste deck a política **não melhora** o comandante: até T2 e T3 a diferença está dentro do ruído (+0,12 ±0,07 e +0,25 ±0,31 pontos) e até T4 e T5 é uma **perda pequena e significativa** (−1,05 ±0,30 e −0,40 ±0,18 pontos no padrão; −0,98 ±0,34 e −0,25 ±0,27 na resiliência). A causa **não foi investigada** (não medi, por exemplo, quantas das 30,46% de partidas com troca perdem o desvirado que a regra antiga jogava para liberar uma magia que não é gerador). Quem decide manter, desligar (`T1_TAPPED_LAND_FIRST = False`) ou refinar a política neste deck é o usuário. A decisão minha de contar os geradores de mana como importantes **vale +0,66 pontos de comandante até T2** sobre a leitura contrária (`T1_sem_geradores`: −0,54 ±0,15 contra +0,12 ±0,07).

Partidas em que a política escolheu diferente da regra antiga (medidas no teste de bit-identidade, `T1_POLICY_CHANGES_ANYWHERE`): **30,46%** das 40.000 execuções (2 modos).

## Validação (Regras #1 e #10)
- **Smoke** (`resumos/smoke.txt`): 99 cartas, 93 distintas, 0 desconhecidas, 0 duplicadas não-básicas; 200 partidas por modo, antes e depois, sem exceção.
- **Teste dirigido** (`testes/testes_dirigidos.py`, saída em `resumos/testes_dirigidos.txt`): **18 testes OK, 0 falhas**, cada caso com a chave ligada e com a chave desligada (controle de corte).
- **Regressão 20.000 × 2 modos × 2 configurações** (`resumos/regressao_20000.txt`): 0 exceções, 0 carta acima do baralho, com a chave ligada e desligada.
- **Bit-identidade 20.000 × 2 modos** (`resumos/bitident_20000.txt`, 4 blocos de 5.000 sementes 5.000.000–5.019.999; `orquestracao/bitident_t1.py`): chave desligada == `6d967b1` em **40.000 de 40.000** execuções; diagnóstico sem efeito em 40.000;
  chave ligada: **27.814 execuções em que a política nunca escolheu diferente, idênticas ao `6d967b1`** (ignorando os dois contadores legados `tapped_land_first_*`, que a política nova conta em mais situações sem mudar a jogada), e 12.186 com troca de decisão (as únicas que podem diferir); **0 divergências**. O script exige > 0 partidas em cada grupo.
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

Reproduz: `bash ms-bumbleflower-bant/resultados-ab/2026-12-14-politica-terreno-t1/orquestracao/verificar_reproducao.sh` (refaz as 4 tabelas dos brutos e compara por `cmp`, refaz os testes dirigidos contra o simulador VIVO e compara por `cmp`, testa os `.xz` e confere o `SHA256SUMS`).
**Não re-executa** o A/B, a regressão, a bit-identidade e o determinismo: são as saídas das execuções originais (re-simular exigiria o simulador exatamente como estava; o hash do simulador vivo vai no `SHA256SUMS` do repositório).

## Não coberto (Regra #7)
- **A regra é do usuário só no T1 e só para o Tam em sua origem**; aqui foi estendida por pedido dele (*"Sim, sempre"*). O T2 em diante segue a regra de 2026-10-05; **não** portei o `UNTAPPED_ENABLING_PICK` do Tam (terreno que libera uma magia do T2, medido à parte no Tam: custo −0,68 ±0,19 pontos de comandante até o T3).
- A definição de "importante" (geradores de MV ≤ 1) é **decisão minha**, não dele; a variante `T1_sem_geradores` mede a leitura contrária.
- Não meço quanto o T2 melhora além do comandante (mana, permanentes no T2, geradores em campo): o indicador usado é o comandante até T2..T6 e os campos agregados do resultado final.
- O ensaio a seco olha o resto da fase pré-combate com o jogo que o simulador faz; não enxerga uma jogada melhor que o simulador não faz.
- Os números anteriores deste deck foram medidos com a regra antiga do T1; a linha de base inteira não foi refeita.
