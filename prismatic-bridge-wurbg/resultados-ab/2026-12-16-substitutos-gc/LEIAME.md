# Esika / The Prismatic Bridge: substitutos da Mana Drain (2026-12-16): A/B pareado, Spellbook, mercado, regressão, bit-identidade e determinismo

**Pedido do usuário (2026-12-16):** *"Me ajude a achar um substituto pra Mana Drain na Prismatic Bridge, e pra Mox opal no Toph"*.
**Por quê (fato, `game-changers/LISTA-VIGENTE.md`, 2026-12-14):** a Mana Drain entrou na lista de Game Changers (Resource Advantage) e é o **4º** Game Changer do deck (Farewell, Mana Drain, Narset Parter of Veils, Rhystic Study); o Bracket 3 (Clash) admite até 3. O deck tem 0 de Permanent Fast Mana. **Nenhuma carta foi trocada e o Bracket declarado não foi alterado**: a decisão é do usuário; esta pasta só mede e arquiva.

## Veredito (resumo; números nas tabelas abaixo e em `resumos/`)

1. **O melhor substituto no simulador é o Fellwar Stone, e não é uma contramágica.** Modo resiliência (N=10.000, pareado, contra a Mana Drain no mesmo slot): Bridge em campo até o T4 **+4,23 ±0,43 pontos**, até o T6 +2,11 ±0,36; 1º ultimate até o T8 **+1,50 ±0,40**, "nunca ultimate (T10)" −1,65 ±0,48; PW-turnos vivos +0,60 ±0,12 por partida; morreu −1,09 ±0,30 pontos. A Bridge sai antes porque o Fellwar Stone ({2}, 1 mana de qualquer cor) acelera o motor do deck, que é planeswalker + Bridge, e não depende de segurar mana para uma resposta.
2. **Entre as contramágicas, a ordem é Pact of Negation > An Offer You Can't Refuse > Force of Negation; as outras ≈ a Mana Drain.** 1º ultimate até o T8 contra a Mana Drain: Pact **+0,69 ±0,25**, Offer +0,37 ±0,20, Force of Negation +0,24 ±0,22 (só com o exílio de carta azul: sem ele −0,50 ±0,19), Heroic Intervention +0,03 ±0,13, Arcane Denial +0,02 ±0,12, Negate −0,06 ±0,11 (empates). Disallow e Counterflux saíram no N=2.000 (−0,60 ±0,34). **Custos reais que o simulador não mede:** o Pact exige pagar {3}{U}{U} no upkeep seguinte ou perder o jogo (na política `PACT_MIN_MANA_SOURCES = 5` o Pact foi pago em 0,099 por partida e o jogo foi perdido por ele em 0,0005 por partida, 5 em 10.000), o Offer dá 2 Treasures ao oponente e o Arcane Denial dá até 2 cartas (📊 estado de oponente real).
3. **O valor da Mana Drain neste simulador é pequeno.** Contra uma carta morta no mesmo slot: 1º ultimate até o T8 −0,27 ±0,23 (pior), PW-turnos vivos +0,06 ±0,06, PWs vivos no fim +0,08 ±0,03, remoções que passaram −0,06 ±0,01 por partida. O {C} do próximo main phase vale +0,15 ±0,09 pontos de ultimate até o T8 (`mana_drain_sem_bonus_de_mana`). Segurar mana para a resposta custa tempo; o ganho é proteção de planeswalker. **O oponente do modo resiliência não foi calibrado contra a sua mesa** (só o Tam tem esse perfil), então a leitura de "pouco valor" é do modelo, não da Mana Drain no jogo real (Regra #5).
4. **Game Changer / Bracket:** nenhuma das 9 candidatas é Game Changer nem Permanent Fast Mana (`resumos/candidatas_vs_game_changers.txt`). **Fierce Guardianship e Force of Will, as contramágicas mais citadas no mercado (EDHREC 16,0% e 7,0%), SÃO Game Changers e manteriam 4.** Sem a Mana Drain o deck fica com **3 Game Changers (Farewell, Narset, Rhystic Study) e 0 de Permanent Fast Mana**, o que cabe no critério duro do Bracket 3 (Clash). **Fica pendente de decisão do usuário (intenção):** os 5 combos de 2 cartas no Commander Spellbook (Vorinclex + Vraska; Teferi Temporal Archmage + The Chain Veil; Innkeeper's Talent + Vraska; Teferi Who Slows the Sunset + The Chain Veil; Teferi Who Slows the Sunset + The Peregrine Dynamo; **nenhuma das 9 candidatas muda nenhum**), a Ichormoon Gauntlet (turno extra) e o sinal de mass land denial (Liliana, Dreadhorde General), todos já registrados no `auditoria.md`.

## Como foi gerado

- **Simulador:** `prismatic-bridge-wurbg/prismatic_bridge_goldfish_v1.py` (arquivo vivo). Snapshot anterior: `codigo/prismatic_bridge_goldfish_v1_antes.py` (sha256 `4114a8fce87c6d7d…`, igual ao `HEAD` de `35d83f2`). As 9 candidatas e o controle `Control Dead Card` (carta azul de MV 99, nunca conjurável) só existem no `CARD_DB`/tabelas e **só chegam ao jogo por `simulate_one(seed, turns, False, swap=("Mana Drain", X))`**: nenhuma está na `lista.md`, então o jogo da lista atual é o mesmo, bit a bit (ver "Validação").
- **O que foi implementado (Regra #1, cláusula por cláusula do oráculo em `checklist-oraculo.md`):** contramágicas entram na mesma cadeia de resposta da Mana Drain, Swan Song, Counterspell e Dovin's Veto (`COUNTER_ORDER`); Arcane Denial (compra 1 no meu próximo upkeep, +2 cartas ao oponente contadas), An Offer You Can't Refuse (2 Treasures ao oponente contados), Force of Negation (custo alternativo: exilar carta azul da mão fora do meu turno; "exile instead" 📊), Pact of Negation ({0}; pagar {3}{U}{U} no upkeep seguinte, política `PACT_MIN_MANA_SOURCES = 5` minha), Heroic Intervention (hexproof + indestrutível até o fim do turno), Fellwar Stone (proxy = qualquer cor da identidade, **extensão minha por analogia** com a decisão do usuário de 2026-11-11, que valeu só para a Exotic Orchard).
- **Pareamento:** cada variante troca a Mana Drain pela candidata **na mesma posição da lista** (`apply_swaps`), **mesma semente nas duas pontas**; a base é a lista atual. Diferença pareada (variante − base) com IC95% = 1,96·dp(dif)/√N. Só métricas **limitadas** por partida (indicadores 0/1 de 1º ultimate e Bridge até T4..T10, PW-turnos vivos, PWs vivos no fim, morreu); contagens de uso (contramágicas, Treasures dados, Pact pago) são só uso da carta e não decidem. **Controle esperado ruim:** `Control Dead Card`. A segunda tabela (candidata − carta morta) isola o valor do TEXTO do valor do slot.
- **Lotes:** N=2.000 com `seed0 = 0` (12 variantes + base × 2 modos = 26 arquivos; triagem; sementes 3.000.000–3.001.999 no padrão e 6.000.000–6.001.999 na resiliência) e N=10.000 com `seed0 = 1.000.000` (10 variantes + base × 2 modos = 22 arquivos: as que passam do corte do N=2.000, mais o controle e as duas chaves de sensibilidade; sementes 4.000.000–4.009.999 no padrão e 7.000.000–7.009.999 na resiliência). As bases por modo (3.000.000 e 6.000.000) são somadas ao `seed0`. 10 turnos. **O sinal está na resiliência** (oponentes simulados: remoção, wipe, contramágica na Bridge, combate nos planeswalkers): no modo padrão contramágica e proteção ficam INERTES e só gastam mana no main phase, então `mana_drain_sem_bonus_de_mana` é idêntico à base em 0 de 10.000 partidas e `control_dead_card` aparece **melhor** que a Mana Drain (+0,64 ±0,19 pontos de ultimate até o T8) por não gastar o mana: isso é limite do modo, não valor das cartas (`resumos/variantes_diferem_pb.txt` mostra quantas partidas cada variante muda).
- **Variantes que são idênticas por construção (conferido, `resumos/variantes_diferem_pb.txt`):** `disallow` e `force_of_negation_sem_pitch` diferem em **0 de 2.000** partidas (mesmo custo `{1}{U}{U}`, mesmo efeito modelado); `counterflux` difere delas em 5 de 2.000 na resiliência e em 18 de 2.000 no padrão (a cor `{R}`). Contra a base, na **resiliência** cada variante difere em 214 (`mana_drain_sem_bonus_de_mana`) a 747 (`fellwar_stone`) de 2.000 partidas no N=2.000 e em 1.082 a 3.683 de 10.000 no N=10.000, então nenhuma é vácua ali. **No modo padrão** `arcane_denial` e `negate` diferem da base em só 4 de 2.000 (42 de 10.000) e `mana_drain_sem_bonus_de_mana` em 0: contramágica é inerte nesse modo (a leitura do padrão para elas é quase vácua; a decisão sobre elas sai da resiliência); `arcane_denial` e `negate` não diferem entre si no padrão (0 partidas).
- **Mercado:** EDHREC (geral e bracket-3) e 40 listas públicas do Archidekt do Esika; `resumos/mercado_esika-god-of-the-tree.md`, brutos em `dados/edhrec_*.json.xz` e `dados/archidekt_*.json`. **O mercado só cobre contramágicas (a função da Mana Drain).** Fellwar Stone e Heroic Intervention entram pelos motores do deck (Regra #4), sem número de mercado.
- **Oráculo e rulings:** de `scryfall-cache/oracle-cache.json` (varredura Regra 15: `resumos/regra15_varredura_pb.txt`, 124 nomes, 1 ausente = `Control Dead Card`, carta fictícia do controle). **Rulings baixados DEPOIS de implementar e de rodar o A/B** (falha de ordem: a Regra #3 manda baixar antes), conferidos contra o código em `checklist-oraculo.md`: `dados/rulings_candidatas.json`, `resumos/rulings_candidatas.md`; nenhuma ruling contradiz a implementação.
- **Commander Spellbook** (`orquestracao/spellbook_substitutos_pb.py`; `resumos/spellbook_substitutos_pb.txt`; bruto `dados/spellbook_substitutos_pb_raw.json.xz`): lista atual = 12 combos (5 de 2 cartas); **nenhuma das 9 candidatas muda nenhum**; nomes resolvidos antes, controle positivo (Basalt Monolith + Rings of Brighthearth aparece), controle de corte (sem The Chain Veil os combos dela somem).

## Resultado (N=10.000, pareado; `*` = |dif| > IC95%) — gerado por `orquestracao/tabela_resumo_pb.py` só de `resumos/ab_pb_N10000_s1000000.json`

Base (Mana Drain), modo resiliência: 1º ultimate até T6 3,80% | até T8 24,16% | até T10 52,75% (nunca 47,25%) | Bridge até T4 34,26% | até T6 74,64% | PW-turnos vivos 15,84 | PWs vivos no fim 5,34 | morreu 15,44%. Tabelas completas (todas as colunas, os dois modos, N=2.000 e N=10.000): `resumos/ab_pb_N10000_s1000000.md`, `resumos/ab_pb_N2000_s0.md`, `resumos/tabela_resumo_pb.md`.

Modo resiliência, **candidata − Mana Drain** (pontos percentuais; PW-turnos vivos e PWs vivos em unidades por partida):

| candidata | ult ≤T8 | nunca ult (T10) | Bridge ≤T4 | Bridge ≤T6 | PW-turnos vivos | PWs vivos no fim | morreu |
|---|---|---|---|---|---|---|---|
| Fellwar Stone | +1,50 ±0,40* | −1,65 ±0,48* | +4,23 ±0,43* | +2,11 ±0,36* | +0,60 ±0,12* | +0,12 ±0,05* | −1,09 ±0,30* |
| Pact of Negation | +0,69 ±0,25* | −0,75 ±0,32* | +0,09 ±0,06* | +0,30 ±0,12* | +0,19 ±0,06* | +0,05 ±0,03* | −0,17 ±0,17* |
| An Offer You Can't Refuse | +0,37 ±0,20* | −0,49 ±0,25* | +0,02 ±0,08 | +0,05 ±0,08 | +0,14 ±0,05* | +0,05 ±0,03* | −0,17 ±0,15* |
| Carta morta (controle) | +0,27 ±0,23* | +0,37 ±0,30* | +0,00 ±0,03 | −0,02 ±0,07 | −0,06 ±0,06* | −0,08 ±0,03* | −0,03 ±0,14 |
| Force of Negation | +0,24 ±0,22* | −0,31 ±0,28* | +0,01 ±0,03 | −0,01 ±0,07 | +0,08 ±0,05* | +0,01 ±0,03 | −0,11 ±0,17 |
| Heroic Intervention | +0,03 ±0,13 | −0,02 ±0,18 | +0,01 ±0,03 | −0,01 ±0,04 | +0,00 ±0,03 | −0,00 ±0,02 | +0,05 ±0,09 |
| Arcane Denial | +0,02 ±0,12 | +0,00 ±0,18 | +0,00 ±0,03 | +0,00 ±0,00 | +0,01 ±0,03 | +0,00 ±0,02 | −0,02 ±0,07 |
| Negate | −0,06 ±0,11 | +0,10 ±0,15 | +0,00 ±0,03 | −0,01 ±0,02 | −0,03 ±0,03* | −0,02 ±0,02* | +0,00 ±0,06 |
| Mana Drain sem o {C} do próximo main phase | −0,15 ±0,09* | +0,25 ±0,13* | −0,01 ±0,02 | −0,01 ±0,02 | −0,07 ±0,02* | −0,03 ±0,01* | +0,03 ±0,04 |
| Force of Negation sem exilar carta | −0,50 ±0,19* | +0,62 ±0,25* | +0,00 ±0,03 | −0,03 ±0,06 | −0,20 ±0,05* | −0,08 ±0,02* | +0,16 ±0,13* |

N=2.000 (triagem, resiliência, contra a Mana Drain, 1º ultimate até o T8): Fellwar Stone +1,60 ±0,84, Pact +0,55 ±0,55, Force of Negation +0,15 ±0,49, Offer +0,10 ±0,44, Arcane Denial 0,00 ±0,20, Heroic −0,10 ±0,31, Negate −0,10 ±0,24, controle −0,25 ±0,45, Counterflux e Disallow −0,60 ±0,34 (as duas últimas e a Force sem exílio saíram do N=10.000).

**Leitura honesta (Regra #7):**
- O sinal inteiro está na resiliência, cujo oponente é um modelo (taxas de remoção, wipe e contramágica supostas, sem calibração contra a mesa real do usuário); no modo padrão, contramágica e proteção são inertes (ver "Como foi gerado").
- **Restrições que NÃO mordem no simulador:** Negate, An Offer You Can't Refuse e Force of Negation só anulam magia que não seja criatura, e o simulador só tenta anular 3 tipos de ação do oponente (remoção com alvo, wipe de criatura e contramágica, as 3 chamadas de `_try_counter`), todas não-criatura; descarte, wipe de artefato/encantamento e hate de cemitério do modo de resiliência **não são respondidos por contramágica nenhuma**, nem pela Mana Drain. Na mesa real, ameaças de criatura passam por elas, então o simulador as **superestima** contra a Mana Drain, o Arcane Denial, o Pact e o Disallow (que anulam qualquer magia).
- **Custos de oponente não modelados:** os 2 Treasures do Offer e as 2 cartas do Arcane Denial vão para o oponente (só contagem: 0,256 Treasures e 0,238 cartas por partida); "exile it instead" da Force of Negation; Disallow anula também habilidade (só magia modelada). Todos 📊 estado de oponente real (Regra #1).
- **Políticas minhas:** a carta azul a exilar na Force of Negation (a de menor MV que não seja terreno, planeswalker nem resposta segurada; sensibilidade `force_of_negation_sem_pitch`); quando conjurar o Pact (`PACT_MIN_MANA_SOURCES = 5`, sem sensibilidade medida: com ela o Pact foi pago em 0,099 por partida e o jogo foi perdido por ele em 0,0005 por partida, 5 em 10.000, resiliência N=10.000; `pact_paid_total` e `pact_losses_total` do bruto).
- O Fellwar Stone usa o proxy "qualquer cor da identidade do comandante, que é WUBRG" como **extensão minha, por analogia** com a decisão do usuário de 2026-11-11 (que valeu só para a Exotic Orchard; o Fellwar Stone não foi decidido por ele). Numa mesa em que os oponentes não produzem as 5 cores ele é pior.
- **Sinergias do deck, não só números (Regra #4):** (a) o Fellwar Stone é artefato de {2} que o Esika/Bridge usa para chegar antes (Bridge até o T4 +4,23 pontos), e **não muda nenhum dos 12 combos** do Spellbook; (b) o Pact de {0} é a única contramágica que não pede mana aberta no meu turno, mas cobra {3}{U}{U} no upkeep seguinte, justamente o turno em que o deck quer gastar mana em planeswalkers; (c) as contramágicas que a lista já tem (Swan Song, Counterspell, Dovin's Veto) entram na mesma cadeia de resposta, então uma 5ª contramágica tem valor decrescente.

## Validação (Regras #1 e #10)

| verificação | resultado | arquivo |
|---|---|---|
| bit-identidade (lista atual: simulador novo × snapshot), 20.000 sementes × 2 modos | **0 divergências em 40.000** partidas (20.000 × 2 modos, estado final inteiro com o estado do RNG; sementes 3.000.000+i no padrão e 6.000.000+i na resiliência; `checked 40000 diverge 0`) | `resumos/bitidentidade_pb.txt`, `orquestracao/bitid_pb.py` |
| regressão, lista atual, 20.000 × 2 modos (sementes 5.000.000+i) | **0 exceções** (20.000 de 20.000 ok em cada modo; carta acima do baralho 0 e contadores negativos 0 na resiliência, o único modo que devolve um `GameState`; o padrão devolve `dict` e só prova as exceções) | `resumos/regressao_pb.txt`, `orquestracao/regressao_pb.py` |
| regressão, **cada** variante com troca ou chave (12 variantes), 1.000 × 2 modos, sementes 5.000.000+i | **0 exceções nas 24 linhas** (12 variantes × 2 modos; 1.000 partidas ok em cada; carta acima do baralho 0 e negativos 0 na resiliência); `Linhas com excecoes != 0: 0 de 26` | idem |
| determinismo entre 3 `PYTHONHASHSEED` (11, 22, 33) × 1.500 sementes × 2 modos, campo a campo, lista atual + 7 candidatas de código mais pesado | **0 sementes divergentes em 16 de 16 linhas** (8 configurações = lista atual + Fellwar Stone, Pact of Negation, An Offer You Can't Refuse, Force of Negation, Heroic Intervention, Counterflux, Disallow; × 2 modos; 60 campos por partida no padrão e 199 na resiliência; não vácuo: `N=1500` e `campos/partida` > 0 em todas as linhas) | `orquestracao/det_pb.sh` (extra entre aspas; o `det_check.sh` quebra com nome de carta com espaço), `resumos/determinismo_pb.txt` |
| testes dirigidos | `test_candidatas_mana_drain.py` **26/26** (um por mecânica: contramágica entra na cadeia, Pact paga ou perde, Force exila carta azul só fora do meu turno, Heroic protege, Fellwar produz, swap preserva posição e contagem), `test_prismatic_bridge_goldfish.py` **142/142**; 168 `PASS`, 0 `FAIL` | `resumos/testes_pb.txt` |
| tabelas publicadas = função só dos brutos | `resumo_ab_pb.py` e `tabela_resumo_pb.py` refeitos dos `.json.xz` e comparados com `cmp`: `ab_pb_N2000_s0.{md,json}`, `ab_pb_N10000_s1000000.{md,json}`, `tabela_resumo_pb.md` **idênticos byte a byte (5 conferências, 0 falhas)** | `orquestracao/reproduz_tabelas.sh` |
| variantes diferem entre si e da base (variante que não difere é vácua) | conferido; só `disallow` ≡ `force_of_negation_sem_pitch` por construção (0 de 2.000) | `resumos/variantes_diferem_pb.txt` |
| Regra 15 (oráculo de toda carta citada no cache) | 124 nomes, 1 ausente (`Control Dead Card`, fictícia) | `resumos/regra15_varredura_pb.txt` |
| N=10.000 sem `Traceback` | 0 em `log_ab_N10000_parte2_padrao.txt`, `log_ab_N10000_parte2_resiliencia.txt` e `log_ab_N10000_parte1_interrompido_reboot_0411.txt` (o harness do A/B não tem `try/except`: uma exceção em qualquer variante teria derrubado o lote) | `orquestracao/log_ab_*.txt` |

**Execução do N=10.000 em duas partes:** o contêiner reiniciou às ≈04:11 UTC e derrubou o lote; o `log_ab_N10000_parte1_interrompido_reboot_0411.txt` fica marcado como interrompido, e o driver foi relançado (`parte2`), que **retoma os arquivos já gravados** (cada arquivo é uma variante completa de 10.000 partidas; nenhum arquivo parcial entra nas tabelas).

## Arquivos

| arquivo / pasta | o que é | status |
|---|---|---|
| `dados/ab_pb_N2000_s0_<modo>_<variante>.json.xz` (26) | bruto por partida (colunas-v1 de `abgen.py`: todos os campos numéricos), 13 variantes × 2 modos | usado (`resumos/ab_pb_N2000_s0.*`) |
| `dados/ab_pb_N10000_s1000000_<modo>_<variante>.json.xz` (22) | idem, N=10.000, 11 variantes × 2 modos | usado (`resumos/ab_pb_N10000_s1000000.*`, `tabela_resumo_pb.md`) |
| `dados/.pronto_*`, `dados/.tudo_*` | arquivos de sinal do harness | auxiliar |
| `dados/edhrec_*.json.xz`, `dados/archidekt_*.json`, `dados/rulings_candidatas.json` | respostas cruas de EDHREC, Archidekt e Scryfall (rulings) | usado |
| `dados/spellbook_substitutos_pb*.json*` | resposta crua do Commander Spellbook | usado |
| `orquestracao/ab_pb.py`, `abgen.py`, `resumo_ab_pb.py`, `tabela_resumo_pb.py`, `confere_variantes_diferem.py` | harness do A/B pareado, utilidades e geradores de tabela | usado |
| `orquestracao/mercado_geral.py`, `coleta_listas.py`, `spellbook_substitutos_pb.py`, `checa_gc_candidatas_pb.py`, `scry.py`, `regra15_varredura.py`, `rulings_candidatas.py` | coleta de mercado, Spellbook, Game Changer, varredura de oráculo e rulings | usado |
| `orquestracao/bitid_pb.py`, `regressao_pb.py`, `det_pb.sh`, `reproduz_tabelas.sh` | validação | usado |
| `orquestracao/log_ab_N2000.txt`, `log_ab_N10000_parte2_*.txt`, `log_regressao_pb.txt`, `log_det_pb.txt` | logs de execução | usado |
| `orquestracao/log_ab_N10000_parte1_interrompido_reboot_0411.txt` | 1ª tentativa do N=10.000, derrubada pelo reinício do contêiner | **interrompido**; só registro |
| `codigo/prismatic_bridge_goldfish_v1_antes.py` | snapshot do simulador antes desta rodada | usado (bit-identidade) |
| `resumos/` | saída de cada script (A/B, mercado, Spellbook, GC, testes, regressão, determinismo, bit-identidade, rulings) | usado |
| `SHA256SUMS`, `descomprimir.sh` | integridade e descompressão (`bash descomprimir.sh` → `dados_json/`, ignorado pelo git) | — |

## Como reproduzir cada tabela

```
cd prismatic-bridge-wurbg/resultados-ab/2026-12-16-substitutos-gc/orquestracao
python3 ab_pb.py lista                                      # variantes e chaves
python3 ab_pb.py run 10000 1000000 ambos                    # re-simula o arquivo VIVO (retoma o que ja existe em ../dados); nao editar o simulador enquanto roda
python3 -I confere_variantes_diferem.py                     # -> ../resumos/variantes_diferem_pb.txt
python3 -I resumo_ab_pb.py 2000 0                           # -> ../resumos/ab_pb_N2000_s0.{md,json}
python3 -I resumo_ab_pb.py 10000 1000000                    # -> ../resumos/ab_pb_N10000_s1000000.{md,json}
python3 -I tabela_resumo_pb.py > ../resumos/tabela_resumo_pb.md
bash reproduz_tabelas.sh                                    # refaz as tabelas (5 arquivos) dos .json.xz e compara com cmp
python3 -I regressao_pb.py 20000 1000                       # -> ../resumos/regressao_pb.txt
bash det_pb.sh 1500                                         # -> ../resumos/determinismo_pb.txt
python3 -I bitid_pb.py 20000 0                              # bit-identidade
```

## Não coberto (Regra #7: escopo declarado, nunca "completo")

- **Mercado:** só contramágicas (a função da Mana Drain) com ≥ 4,0% em EDHREC ou Archidekt entraram na triagem; as 9 candidatas são as que o simulador consegue modelar com as mecânicas já presentes. **NÃO modeladas nem medidas:** Annul, Invert Polarity, Ertai Resurrected, Jin-Gitaxias Progress Tyrant, Frost Titan, Reidane, Deflecting Swat, Beast Within, pillowfort, Mystic Remora, Cultivate, Commander's Sphere, Birds of Paradise e qualquer carta que o mercado de hoje não cita. **Fierce Guardianship e Force of Will foram excluídas de propósito por serem Game Changers** (manteriam 4).
- **Estado de oponente real e calibração:** Offer (Treasures), Arcane Denial (cartas), "exile it instead" da Force, Disallow em habilidade: 📊, com a cláusula do oráculo no `checklist-oraculo.md`; o simulador **superestima** Offer, Denial, Negate e Force por não ter criaturas ameaçadoras do oponente e não cobrar o presente ao oponente.
- **Políticas minhas:** pitch da Force e quando conjurar o Pact; só o pitch tem sensibilidade medida.
- **Combos:** a probabilidade/turno dos 5 combos de 2 cartas **não foi recalculada** nesta rodada; o simulador **não** executa esses combos como linha de jogo (Regra #4, adendo, item 3), então o valor das peças deles é piso.
- **Intenção do usuário e Bracket:** não decidida (ver veredito, item 4).
- **Ordem do pagamento de mana, classe (s) (carta sai da mão antes do pagamento, CR 601.2a):** o simulador da Prismatic Bridge **não entrou na triagem estática** da rodada do Toph desta data (`varredura_remove_depois_do_pay.txt` não cobre o arquivo) e **não foi executado nem corrigido** aqui: **não sei** se tem o defeito.
- **Regressão no modo padrão:** o resultado do `simulate_one` é um `dict` e a invariante "carta acima do baralho" do `abgen.regressao` só olha objetos com `__dict__` (estado do modo de resiliência), então no padrão a regressão prova **só o número de exceções**.
- **Outros 19 simuladores e os outros decks:** não tocados.
