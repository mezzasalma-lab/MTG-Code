# Goldfish manual #7 do Tam (jogado pelo usuário no playtester do Archidekt) — 2026-12-11

> **STATUS: COMPILADA em 2026-12-11, depois das 8 respostas dele** (`dados/respostas_usuario_2026-12-11.txt`). Seguindo a instrução permanente (*"me pergunte qq dúvida antes de começar a compilar qq coisa"*): perguntei primeiro (`dados/duvidas_a_enviar_2026-12-11.txt`), esperei, e só então fiz linha do tempo, testes dirigidos e replay. **Resolvida depois, no mesmo dia:** a causa dos `+1` do Jace (resposta 5, item 5 abaixo) foi confirmada por ele (*"VC ACERTOU, FOI EFEITO DO WAY OF THE PYROMANCER MESMO!"*). **Abertas:** a parte `{R}{R}` da resposta 5 não foi respondida; o que fazer com a política de escolha de terreno (item "Achado no simulador") é decisão dele. **O simulador (`tam_goldfish_v1.py`) não foi alterado nesta rodada** (último commit dele: `a62dc75`, 2026-11-11).

**O jogo (do bruto):** mão inicial (foto, 7 cartas, Mulligan (0), Interaction simulator On) e o log colado **sem nenhum texto**: 6 blocos, T1 a T6 (9, 6, 8, 13, 31 e 87 eventos). `lista.md` sem troca. Mesa de 4 (3 oponentes): o Undergrowth Stadium entra desvirado. Mão: Zagoth Triome, Garruk Wildspeaker, Chromatic Orrery, Overwrite the Multiverse, Undergrowth Stadium, Spara's Headquarters, Bloom Tender; compra do T1 = Mossfire Valley (a compra do T1 existe: 8 cartas na mão).

| turno | terreno jogado | conjurou | planeswalkers no fim do turno | lealdade no fim do bloco |
|---|---|---|---|---|
| T1 | Spara's Headquarters (entra virado) | — | 0 | — |
| T2 | Undergrowth Stadium (desvirado) | Bloom Tender | 0 | — |
| T3 | Mossfire Valley | **Tam** (comandante) | 0 | — |
| T4 | Zagoth Triome (entra virado) | Garruk, Fellwar Stone | 1 | Garruk 2 |
| T5 | **nenhum** (Boseiju na mão desde o T3) | Saheeli, Tamiyo (a Tam proliferou 3×) | 3 | Saheeli 8, Garruk 6, Tamiyo 8 |
| T6 | Boseiju, Who Endures | Tamiyo −7 (emblema), Orrery, Way of the Wildspeaker, Chandra (as 3 de graça pelo emblema), Way of the Pyromancer e Oath of Teferi (do exílio); Tam proliferou 5× e foi exilada pelo Oath | 5 | Garruk 9, Tamiyo 5, Jace 10, Chandra 7, Saheeli 12 |

(`resumos/linha_do_tempo.txt`, `resumos/pws_por_turno.txt`; **sem** as 6 fichas-cópia de Garruk do T6, ver resposta 2; com elas o T6 teria 11, `resumos/pws_por_turno_com_copias_garruk.txt`.)

## As 8 dúvidas e as respostas (literais em `dados/respostas_usuario_2026-12-11.txt`)

| # | resposta dele | o que o log e as regras mostram | status |
|---|---|---|---|
| 1 | "Esquecimento" (T5 sem terreno com o Boseiju na mão) | Boseiju entrou na mão no T3 (bloco T3, ev 2) e só foi jogado no T6 (ev 7); o T5 não tem terreno. O simulador jogaria o Boseiju (teste dirigido). | **confirmado: esquecimento** |
| 2 | "Misclick, erro ao clicar no menu, reverti e apaguei as fichas" (6 fichas-cópia de Garruk no T6, ev 8–13) | As 6 `tokenCopy` entram sem contador e nunca mais aparecem (0 eventos depois); **o log não registra ficha que some**, então a exclusão não está no bruto. Contei os planeswalkers sem elas. | **confirmado pela resposta**; o log não prova a exclusão |
| 3 | O emblema só vale para a mão? ("Achei que era aplicável ao exílio, errei, mas acho que tinha mana suficiente…") | **Sim:** o emblema da Tamiyo diz *"You may cast spells from your hand without paying their mana costs."* A Chandra `0` (ruling de 2023-07-28) exige pagar todos os custos. Pyromancer (`{1}{R}`) + Oath (`{3}{W}{U}`) do exílio = **7 de mana**. **O log registra eventos de terreno/Fellwar/Tender virado em todos os outros turnos (1, 2, 3, 5 e 7 nos T1–T5; o do T1 é o Spara's entrando virado) e no T6 nenhum: só o Orrery (ev 45) e a Tam (ev 46) viraram; no fim do T6 todas essas fontes estão desviradas.** O simulador paga os 7 com as fontes que ele tinha (teste dirigido), então a falta de mana não explica. | **erro de execução, reconhecido por ele ("errei")**: as duas magias do exílio estão sem custo pago no log. O log não registra o que ele pensou; registra que nenhuma fonte virou |
| 4 | "Pyromancer e Oath não fiz os servos!" | 5 magias não-criatura com a Saheeli em campo (Orrery, Way of the Wildspeaker, Chandra, Pyromancer, Oath) e 3 Servos no log (ev 28, 42, 44): faltam 2. | **confirmado: 2 Servos esquecidos** |
| 5 | "O −3 foi ativação, os +1 foram de proliferate da ativação da Tam!" | O `−3` do Jace (ev 38–40, três cliques, L7 → L4) é 1 ativação: **confere**. Os dois `+1` (ev 85 e 86, L8 → L9 → L10) vêm **depois** de a Tam sair do campo (ev 84) e das 5 ondas de proliferate (ev 47–71): **não podem ser proliferate**. Eles têm a assinatura de `empower Jace 2` (Way of the Pyromancer, ev 82: *"empower Jace 2"* = 2 contadores, CR 701.71a), um clique por contador, igual ao `empower Jace 7` do ev 31–37. Outra leitura possível: duas ativações do `[+1]: Add {R}` que o Pyromancer dá a todo planeswalker (seriam 3 ativações do Jace no turno; o Oath dá no máximo 2, ruling de 2018-04-27). O log sozinho não decide, mas a 2ª leitura passaria o limite do Oath (teste `limite do Oath`). **Depois da compilação ele escreveu (literal, `dados/respostas_usuario_2026-12-11.txt`): *"VC ACERTOU, FOI EFEITO DO WAY OF THE PYROMANCER MESMO!"*.** Leio isso como a confirmação da leitura que eu tinha dado como a mais provável (`empower Jace 2`, Jace 8 → 10); a frase dele não cita "empower" nem "ativação", então a leitura de "acertou" é minha. A parte do `{R}{R}` não foi respondida. | **A causa que ele deu (proliferate) não cabe no log; o efeito do Way of the Pyromancer, confirmado por ele depois** |
| 6 | "Sim, eu ativei e dei tap nela para proliferar 5 vezes (eram 5 PWs), então exilei ela para voltar untapped no final do turno" | Tam virada no ev 46; 5 tipos de planeswalker (Garruk, Saheeli, Tamiyo, Jace, Chandra) e 5 ondas (ev 47–71); Oath exila a Tam no ev 84; o Oath devolve **no início do próximo end step** (ruling de 2018-04-27: volta mesmo que o Oath saia) e como objeto novo, desvirada. O log termina antes do end step. | **confirmado** (legal) |
| 7 | "Sim, já achei que estava muito forte o board" | O bloco T6 termina no ev 86; nenhum evento depois. | **confirmado: parou de propósito** |
| 8 | "Só o archivist mesmo, mas não busquei nada no grimório" ; "Não simulei combate algum" | Só 1 carta de oponente no log (Archivist of Oghma, T5 ev 30); compras da biblioteca [8, 1, 1, 1, 1, 5] e as únicas saídas da biblioteca que não vão à mão são os 5 exílios da Chandra (T6 ev 77–81): nenhuma busca. O Archivist exige que um oponente busque (*"Whenever an opponent searches their library, you gain 1 life and draw a card"*); sem busca, sem gatilho. | **confirmado** |

**Ordem de pilha do T6 (correção de uma explicação minha):** a ordem dos registros 82 (Pyromancer), 83 (Oath), 84 (exílio da Tam), 85–86 (Jace) é a ordem dos **cliques**; o playtester não impõe pilha e o log não prova ordem de resolução. Pela CR 303.1 (*"A player who has priority may cast an enchantment card from their hand during a main phase of their turn when the stack is empty"*) o Oath só podia ser conjurado com a pilha vazia, logo o gatilho de entrada do Pyromancer já tinha resolvido. Não afirmo mais que isso.

## Testes dirigidos (`testes/t_manual7.py`; 18, todos passam; suíte do Tam 257/257)

Cada teste lê o bruto e o simulador e confere os dois (e, onde há divergência, traz um controle de corte). `resumos/testes_manual7_lista.txt` tem **uma linha por teste** (a contagem sozinha não pega troca de um teste que falha por um que passa); `resumos/testes_tam_todos.txt`: **257 passaram, 0 falharam**.

- **O simulador reproduz o jogo do usuário onde ele jogou certo:** compra do T1 (8 cartas); Spara's e Zagoth Triome entram viradas; **Undergrowth Stadium entra desvirado com 3 oponentes** (controle de corte: com 1 oponente entraria virado; correção dele); Bloom Tender no T2 com Stadium + Spara's; **Tam no T3** (Stadium + Spara's + Mossfire Valley; o filtro paga o genérico; com 2 terrenos não conjura); Garruk entra com 3 e o `−1` cria Beast (L3 → L2); a Fellwar do T4 se paga só com o Bloom Tender (Vivid; controle: sem o Tender não conjura); T5: Saheeli, Garruk `+1` (desvira 2 terrenos), Tamiyo, Tam com X = 3 → lealdades 8, 6, 8; T6: Garruk `−1`, Tamiyo `−7` (compra 3 e emblema), as 3 magias da mão de graça com 3 Servos, `empower Jace 7`, `−3` compra a Chandra, a Tam com X = 5 paga pelo Orrery (`{T}: {C}{C}{C}{C}{C}`, gasto como qualquer cor) → 10, 13, 6, 9, 8, Chandra `0` → 9, 12, 5, 8, 7 e 5 exílios.
- **Divergências entre o relato e as regras (o simulador está certo):** T5 sem terreno (resposta 1); Pyromancer e Oath do exílio sem custo pago (resposta 3; o teste confere agora também o **controle** de que o log registra viradas nos T1–T5: `[1, 2, 3, 5, 7, 0]` por turno); 2 Servos esquecidos (resposta 4); os `+1` do Jace (resposta 5: a causa que ele deu, proliferate, não cabe no log; ele confirmou depois que foi o efeito do Way of the Pyromancer).
- **Limites e regras do Oath, da Tam e do exílio:** com o Oath, cada planeswalker ativa 2 vezes por turno; o Oath exila a Tam e ela volta desvirada no início do próximo end step mesmo depois de ter sido virada.

## Replay no simulador (mesma mão e mesmas 3 primeiras compras do log; o resto do baralho em 300 ordens)

Planeswalkers em campo no fim do turno (mediana [Q1–Q3]); o usuário: T4 **1**, T5 **3**, T6 **5**:

| modo / perfil | T4 | T5 | T6 | P(simulador ≥ usuário) T4 / T5 / T6 |
|---|---|---|---|---|
| padrão / default | 0 [0–0] | 3 [3–3] | 3 [3–3] | 0% / 99% / 0% |
| resiliência / default | 0 [0–0] | 2 [0–2] | 2 [1–2] | 2% / 23% / 0% |
| resiliência / `playtester` | 0 [0–0] | 3 [2–3] | 3 [2–3] | 0,7% / 61% / 0% |

A Tam sai no T3 em 300 de 300 partidas (como no log). **O simulador fica abaixo do usuário no T4 e no T6.** Os traços das sementes 1–3 (`resumos/replay_semente_{1,2,3}.txt`) mostram a causa do T4: o simulador joga **Zagoth Triome no T1** e **Spara's Headquarters virado no T2**, e por isso **não conjura o Bloom Tender no T2** (o Tender e a Fellwar vêm no T4 em vez do Garruk). O usuário jogou o Spara's no T1 e o **Stadium desvirado no T2**, o que paga o Tender. **Não é validação:** o perfil `playtester` foi calibrado nos logs #1–#5; o simulador joga outras linhas; o usuário teve esquecimentos (T5 sem terreno, Servos) e uma execução com custo não pago no T6.

## Achado no simulador (CORRIGIDO depois, em 2026-12-11, por decisão do usuário; o texto abaixo é o da compilação, ANTES da correção)

> **Atualização 2026-12-11 (mesmo dia, depois da compilação):** ao eu perguntar "quer que eu corrija a escolha do terreno?" (pergunta 2 abaixo), ele respondeu com uma regra de T1 (*"Quero que o terreno no T1 seja sempre tapped a não ser que não haja deste tipo (triomas, etc), no simulador. Se houver um terreno que entra desvirado e uma magia importante para o T1 (ex: Esper Sentinel, Authority of the consuls, etc), isso tb é prioridade. Caso contrario, sempre jogue um terreno virado no T1 para permitir jogar cartas melhores no T2 (especialmente geradores de mana, sejam criartuas, artefatos ou o que for!)."*). Foi implementada, validada com a bateria completa da Regra #10 e arquivada em [`../2026-12-11-politica-terreno-t1/LEIAME.md`](../2026-12-11-politica-terreno-t1/LEIAME.md) (Regra 23 de `references/user-standing-rules.md`; só o Tam). **Os resumos desta pasta que re-simulam o simulador (replays, medição descritiva do terreno, `testes_tam_todos.txt`) são do simulador `a62dc75` (ANTES da política) e ficam como estão**: com o simulador de hoje, `verificar_reproducao.sh` dá 7 de 20 iguais (os 13 que diferem são exatamente os que re-simulam; `linha_do_tempo`, `eventos_compactos`, `deltas_lealdade`, `pws_por_turno*`, `fatos_das_duvidas`, `testes_manual7_lista` seguem iguais). Para reproduzir os originais: `git show a62dc75:tam-the-possibility-wubrg/tam_goldfish_v1.py` (a cópia exata também está em `../2026-12-11-politica-terreno-t1/codigo/tam_goldfish_v1_ANTES_a62dc75.py`). **Os replays refeitos com a política nova estão em `../2026-12-11-politica-terreno-t1/resumos/manual7_com_politica_nova/`.**

**A escolha do terreno ignora um terreno desvirado que libera mais magias neste turno.** `tapped_first_pick` (T1–T2) devolve `None` quando um terreno desvirado da mão aumenta `count_castable`, mas o `max(cands, key=land_play_score)` do fallback ainda pode escolher o terreno VIRADO (ex.: Spara's virado em vez do Stadium desvirado no T2: o Tender não sai). É a mesma classe (o) da Regra #10 (a política de terreno só olha o comandante, declarado como "não coberto" em 2026-11-11), agora para qualquer magia.

- **Medido, só descritivo** (`orquestracao/mede_terreno_libera_magia.py`, N = 2.000, T1–T2, os dois modos dão o mesmo número): 3.995 turnos com terreno jogado, **309 ocasiões perdidas (T1 178, T2 131)**, em **291 de 2.000 partidas (14,6%)**. A métrica conta "o nº de magias conjuráveis da mão sobe com o terreno desvirado": é **teto**, não valor medido do ganho.
- **Replay exploratório** (`orquestracao/replay_escala_7_variante_terreno.py`, monkeypatch só na execução; **não é correção** e não toca o simulador): com a escolha "o desvirado que mais libera magias, desempatando por `land_play_score`", T1–T2: padrão/default **T4 2 [2–2] (P ≥ usuário 100%), T5 3 (100%), T6 5 [5–6] (84,3%)**; resiliência/`playtester` **T4 2 [1–2] (88,3%), T5 3 (63,3%), T6 4 [3–4] (20,0%)**. A política "atual" desse script dá os mesmos números do replay base nos dois modos (as 2 saídas `..._terreno_atual.txt` só diferem das do replay normal pelo cabeçalho "EXPLORATORIO"). Uma extensão da checagem ao **T3** piorou o replay (T6 mediana 3 em 12 de 12 ordens) e foi **descartada; os números dessa tentativa não foram arquivados**.
- **Corrigir de verdade exigiria** a bateria da Regra #10 (chave com padrão ligado, bit-identidade 20.000 × 2 modos, regressão 20.000 × 2, A/B pareado 2.000 e 10.000 com IC, teste dirigido, determinismo, arquivo). **Nada disso foi feito.**

## Erros meus nesta rodada (declarados)

1. Na 1ª resposta tratei o **Undergrowth Stadium como terreno que entra virado** e escrevi que a Tam só seria possível a partir do T4. Errado: o usuário corrigiu (*"Vc errou, Undergrowth Stadium entra desvirado em um jogo tipico de commander com 3 oponentes!"*); a documentação do Tam já dizia mesa de 4 e eu não a li (Regras 11 e 12 de `references/user-standing-rules.md`). No log a Tam sai no T3.
2. Comecei a **analisar o log antes de lhe perguntar as dúvidas** e antes de reler as regras permanentes (*"Não é para vc analisar o que eu mando sem ler as regras e segui-las!"*, *"Do que adianta nós criarmos regras se vc não as segue?"*). Daí o hook de consulta (Regra 22, commit `20fc592`).
3. Numa nota de trabalho li "o log não mostra viradas depois do evento 46" como "o playtester talvez não imponha mana" e deixei o ponto da resposta 3 fraco; o bruto registra as viradas dos T1–T5, então a ausência no T6 é informativa. O teste agora traz o controle.
4. Uma explicação minha de "pilha LIFO" para o Jace `+2` depois do Oath estava errada (acima).

## Arquivos

| arquivo | o que é | status |
|---|---|---|
| `dados/mao_inicial.txt` | a mão da foto, transcrita por mim (a imagem chegou embutida e **não foi salva**) | transcrição |
| `dados/mensagem_usuario_original.txt` e `dados/goldfish_manual_7_bruto.json` | o log inteiro como chegou (80.088 bytes; idênticos entre si, extraídos do transcript da sessão) | bruto, intocado |
| `dados/rulings_ao_vivo.json` | oráculo e rulings (Scryfall, 2026-12-11) de 18 cartas; `orquestracao/rulings_ao_vivo.py` | bruto da API; não reproduz offline |
| `dados/correcoes_do_usuario_2026-12-11.txt` | as 3 correções dele, literais | bruto |
| `dados/duvidas_a_enviar_2026-12-11.txt` / `dados/respostas_usuario_2026-12-11.txt` | as 8 perguntas / as respostas literais (mais o complemento sobre a 5, depois da compilação) | usado |
| `resumos/linha_do_tempo.txt` (`orquestracao/linha_do_tempo.py`) | por turno: compras, terreno, magias, buscas, saídas, lealdade | usado |
| `resumos/eventos_compactos.txt`, `resumos/fatos_das_duvidas.txt`, `resumos/deltas_lealdade.txt` | um evento por linha; fatos das perguntas; variação de lealdade por evento (só do bruto) | usado |
| `resumos/pws_por_turno.txt` e `..._com_copias_garruk.txt` | planeswalkers no fim de cada turno, sem e com as 6 fichas-cópia | usado |
| `resumos/rulings_ao_vivo_contagem.txt` | nº de rulings por carta | usado |
| `resumos/replay_semente_{1,2,3}.txt` (`replay_manual_7.py`) | traços turno a turno de 3 sementes (afirma a mão e as 3 primeiras compras) | usado |
| `resumos/replay_escala_300_*.txt` (`replay_escala_7.py`) | replay em 300 ordens, 3 configurações | usado |
| `resumos/mede_terreno_libera_magia_{padrao,resiliencia}.txt` | medição descritiva da escolha de terreno (T1–T2, 2.000) | usado; **teto**, não ganho |
| `resumos/replay_escala_300_*_terreno_{atual,variante}.txt` | replay exploratório da variante do terreno (4 saídas) | **EXPLORATÓRIO**, não é correção |
| `resumos/testes_manual7_lista.txt`, `resumos/testes_tam_todos.txt` | uma linha por teste do #7 / suíte inteira (257/257) | usado |
| `resumos/verificacao_reproducao.txt` | saída do `verificar_reproducao.sh`: **20/20 saídas byte a byte iguais** (com o teste da resposta 3 já reforçado, ver abaixo) | usado |
| `orquestracao/*.py`, `orquestracao/verificar_reproducao.sh` | os scripts que geram cada resumo; `rulings_ao_vivo.py` não reproduz offline | usado |

Todas as cartas do log (24 distintas, fora fichas) e as citadas aqui (Way of the Pyromancer, Oath of Teferi, Archivist of Oghma, Wooded Foothills, Verdant Catacombs, The World Tree, Overflowing Basin, Plaza of Heroes, Staff of Compleation, Jace, Cunning Castaway) têm oráculo no `scryfall-cache/oracle-cache.json` (conferido por script em 2026-12-11).

## Como reproduzir

`bash orquestracao/verificar_reproducao.sh` (de qualquer pasta; leva alguns minutos): refaz os resumos do bruto, os 3 replays, os 3 replays em 300 ordens, as 2 medições do terreno, as 4 saídas exploratórias e os testes, e compara com `cmp` com os arquivos de `resumos/`. Resultado salvo: **20/20 iguais, `FIM rc=0`**, rodado com os arquivos finais. Uma 1ª execução (também 20/20) foi feita antes de eu reforçar o teste da resposta 3 (controle das viradas por turno e estado final das fontes) e foi **substituída** por esta; as 18 linhas de `testes_manual7_lista.txt` não mudaram com o reforço (`diff` idêntico) e a suíte continua 257/257.

## O que NÃO foi verificado (Regra #7)

- **Combate e estado de oponente** (ele não simulou combate; o log não tem vida nem blocos); o Archivist é a única carta de oponente.
- **Qual mana pagou o quê** nos T5 e T6: o log registra viradas, não o gasto; a prova do pagamento da Tam (Orrery) e das magias do T5 é aritmética do simulador, não leitura do log.
- **O replay não é validação** do simulador (perfil calibrado nos logs #1–#5; mesma mão e compras, resto aleatório).
- **A política de terreno:** só T1–T2; T3+ não funcionou; a mesma classe nos outros 17 simuladores **não foi medida**; as classes (k) e (l) da Regra #10 não foram medidas no Tam neste log.
- **Ordem de pilha no T6** (acima) e a leitura do que ele pensou: só o que ele respondeu.
- Na compilação, nenhum A/B, regressão de 20.000 partidas, bit-identidade ou determinismo foi rodado: **não houve alteração no simulador** (só um teste novo e um monkeypatch exploratório fora do arquivo do simulador). **Isso mudou no mesmo dia:** a política de terreno foi implementada depois e tem a bateria própria em `../2026-12-11-politica-terreno-t1/`.

## Perguntas em aberto para o usuário

1. **Resposta 5, `{R}{R}`:** o `{R}{R}` serviu para algo? (A causa dos dois `+1` do Jace, ev 85 e 86, já está respondida: *"VC ACERTOU, FOI EFEITO DO WAY OF THE PYROMANCER MESMO!"*, item 5 da tabela.)
2. **Política de terreno:** ~~quer que eu corrija a escolha do terreno (preferir o desvirado que libera mais magias em T1–T2) com a bateria completa da Regra #10, ou deixo só registrada?~~ **RESPONDIDA em 2026-12-11:** a regra de T1 acima (Regra 23). Feita e validada só no Tam; os outros 19 simuladores não foram alterados (ver a pasta nova, "Não coberto").
