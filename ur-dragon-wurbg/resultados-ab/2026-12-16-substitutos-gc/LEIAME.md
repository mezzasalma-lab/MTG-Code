# The Ur-Dragon: substitutos do Ancient Tomb (2026-12-16): A/B pareado, Spellbook, mercado, regressão, bit-identidade e determinismo

**Pedido do usuário (2026-12-16):** *"Tb preciso tirar o Ancient Tomb do Ur Dragon, procure alternativas nas listas disponíveis na internet e no EDHREC"*.
**Por quê (fato, `game-changers/LISTA-VIGENTE.md`, 2026-12-14):** o Ancient Tomb é Game Changer **e** Permanent Fast Mana; é a única carta que leva o deck do Bracket 3 (Clash) ao 4 (High-Power) pelo critério duro (`auditoria.md`, adendo de 2026-12-14). **Nenhuma carta foi trocada e o Bracket declarado não foi alterado**: a decisão é do usuário; esta pasta só mede e arquiva.

## Veredito (resumo; números nas tabelas abaixo e em `resumos/`)

1. **Nenhuma candidata recupera o Ancient Tomb.** No modo padrão (N=10.000, pareado) toda candidata fica **−1,6 a −2,7 pontos** de comandante em campo até o T5 e **−2,2 a −3,3 pontos** até o T6 contra o Tomb. O Tomb vale **≈ +2,3 pontos (T5) e +2,6 pontos (T6)** sobre um terreno incolor sem texto (`Wastes`, o controle).
2. **A melhor por papel** (medida contra o controle incolor, o que isola o que a carta faz além de ser um terreno):
   - tempo + cor: **Fellwar Stone** (+0,63 ±0,28 pontos de comandante até o T5; −0,086 turno com falta de cor por partida; nunca faltou cor +2,04 pontos);
   - só cor, sem pagar mana: **City of Brass / Forbidden Orchard** (−0,11 turno com falta de cor, nunca faltou cor +2,56 pontos; comandante sem ganho significativo até o T5) e **Spire Garden** (R/G, entra desvirado com 2+ oponentes: +0,19 ±0,12 pontos até o T5 e +1,12 pontos de nunca faltar cor);
   - utilidade do motor do deck: **Maelstrom of the Spirit Dragon** (tutor de Dragão: letal proxy "nunca" −0,44 ±0,22 pontos; comandante ≈ controle).
3. **O que NÃO ajuda:** entradas viradas (Frontier Bivouac −0,23 ±0,18 e Raugrin Triome −0,45 ±0,20 pontos de comandante até o T5 contra o controle, as duas medidas em N=10.000), Chromatic Lantern, Commander's Sphere e Dragonstorm Globe (3 de mana: custo de desenvolvimento maior que o ganho; letal proxy pior que o controle).
4. **Game Changer / Bracket:** nenhuma das 40 candidatas (nem o controle Wastes) é Game Changer nem Permanent Fast Mana (`resumos/candidatas_vs_game_changers.txt`). Sem o Tomb o deck fica com **2 Game Changers (Smothering Tithe, Teferi's Protection) e 0 de Permanent Fast Mana**: o critério duro do Bracket 3 (Clash) passa a caber. **Fica pendente de decisão do usuário** (intenção): dois combos de 2 cartas no Commander Spellbook (Ancient Gold Dragon + Dragon Tempest; Hellkite Charger + Old Gnawbone; não mudam com nenhuma troca) e, se for o caso, se o **Mox Jasper** (`{0}`, fast mana condicionado a controlar um Dragão, **fora** das 12 de Permanent Fast Mana da lista oficial) deve ser lido como fast mana no espírito do Bracket 3.

## Como foi gerado

- **Simulador:** `ur-dragon-wurbg/urdragon_goldfish_v1.py` (arquivo vivo). Snapshot anterior: `codigo/urdragon_goldfish_v1_antes.py` (sha256 `e859b35016c32a57…`, igual ao `HEAD` de `c8f4d29`). As 40 candidatas (e o controle `Wastes`) só existem no `CARD_DB`/tabelas e **só chegam ao jogo por `simulate_one(seed, turns, ("Ancient Tomb", X))`**: nenhuma está na `lista.md`, então o jogo da lista atual é o mesmo, bit a bit (ver "Validação").
- **Pareamento:** cada variante troca o Ancient Tomb pela candidata **na mesma posição da lista** (`library_with_swap`), **mesma semente nas duas pontas**; a base é a lista atual. Diferença pareada (variante − base) com IC95% = 1,96·dp(dif)/√N. Só métricas **limitadas** por partida (indicadores 0/1, contagens de turnos ≤ 8, mana permanente por turno); contagens de uso (tutores, fetches quebradas, fichas) são só uso da carta e não decidem. **Controle esperado ruim:** `Wastes` (terreno básico incolor). A coluna "vs Wastes" é a que separa "o texto da carta" de "ser um terreno no lugar do Tomb".
- **Lotes:** N=2.000, sementes 1.000.000+i (46 variantes × 2 modos = 92 arquivos) e N=10.000, sementes 3.000.000+i (20 variantes × 2 modos = 40 arquivos: as candidatas que passam do corte do N=2.000 mais o controle). Modo `padrao` = goldfish; `resiliencia` = oponentes simulados (wipe, remoção, contramágica). 8 turnos. Instrumentação só de leitura (`base_mana_T3..T6`, mana permanente sem Treasure nem pool de um turno), bit-idêntica com e sem o embrulho (`orquestracao/bitident_instrumentacao.py`).
- **Mercado (pedido: "listas disponíveis na internet e no EDHREC"):** EDHREC (geral, bracket-3 e média) e 40 listas públicas do Archidekt do Ur-Dragon; fonte e contagens em `resumos/mercado_ur_dragon.md`; brutos em `dados/edhrec_*.json.xz`, `dados/archidekt_*.json`. Entram na triagem as linhas com EDHREC ≥ 10% (geral ou b3) ou Archidekt ≥ 4 listas, **mais** as candidatas escolhidas pelos motores do deck (Regra #4: `Maelstrom`, `Unclaimed Territory`, `Temple of the Dragon Queen`, `Crucible`, `Mox Jasper`, as Orbs, `Dragonstorm Globe`).
- **Oráculo e rulings:** de `scryfall-cache/oracle-cache.json` (varredura Regra 15: `resumos/regra15_varredura_ur.txt`, 180 nomes, 0 ausentes); rulings baixados **antes** de escrever o código em `dados/rulings_candidatas.json` (Regra #3): Reflecting Pool (ruling de 2025-07-25: confere os efeitos das habilidades de mana, não o custo; duas Pools não se ajudam), The World Tree (2021-02-05), Chromatic Lantern (2018-10-05), Temple of the Dragon Queen (2021-07-23: o tipo de criatura "Dragon" conta, o nome não).
- **Commander Spellbook** (`orquestracao/spellbook_substitutos_ur.py`; `resumos/spellbook_substitutos_ur.txt`; bruto `dados/spellbook_substitutos_ur_raw.json.xz`): lista atual = 3 combos (Ancient Gold Dragon + Dragon Tempest; Bladewing the Risen + Miirym, Sentinel Wyrm + Terror of the Peaks; Hellkite Charger + Old Gnawbone); **nenhuma das 40 candidatas (+ o controle Wastes) muda nenhum**; nomes resolvidos antes (0 ignorados), controle positivo (Basalt Monolith + Rings of Brighthearth aparece), controle de corte (sem Bladewing o infinito de 3 cartas some), controle genérico (Basalt Monolith + Mind Stone sem combo novo).

## Resultado (N=10.000, pareado, pontos percentuais; `*` = |dif| > IC95%) — gerado por `orquestracao/tabela_resumo_ur.py` só de `resumos/ab_ur_N10000_s3000000.json`

Tabela completa (todas as colunas, padrão e resiliência, N=2.000 e N=10.000): `resumos/ab_ur_N10000_s3000000.md`, `resumos/ab_ur_N2000_s1000000.md` e `resumos/tabela_resumo_ur.md`. Base (Ancient Tomb), modo padrão: comandante até T4 2,47%, até T5 16,97%, até T6 41,06%, nunca (T8) 13,39%; 0,76 turno com falta de cor por partida; nunca faltou cor 78,58%.

Resumo do modo padrão (ordenado por comandante até T5 contra o Tomb; as outras colunas e o modo resiliência estão em `resumos/tabela_resumo_ur.md`):

| candidata | cmd ≤T5 vs Tomb | cmd ≤T6 vs Tomb | cmd ≤T5 vs Wastes | cmd ≤T6 vs Wastes | nunca faltou cor vs Wastes |
|---|---|---|---|---|---|
| Fellwar Stone | −1,62 ±0,34* | −2,17 ±0,41* | +0,63 ±0,28* | +0,42 ±0,36* | +2,04 ±0,34* |
| Spire Garden | −2,06 ±0,31* | −2,41 ±0,33* | +0,19 ±0,12* | +0,18 ±0,14* | +1,12 ±0,22* |
| Mox Jasper | −2,12 ±0,34* | −2,55 ±0,40* | +0,13 ±0,23 | +0,04 ±0,34 | +0,78 ±0,27* |
| Carnelian Orb of Dragonkind | −2,14 ±0,35* | −2,72 ±0,41* | +0,11 ±0,27 | −0,13 ±0,35 | +1,04 ±0,30* |
| City of Brass / Forbidden Orchard | −2,14 ±0,31* | −2,41 ±0,34* | +0,11 ±0,14 | +0,18 ±0,18* | +2,56 ±0,31* |
| Unclaimed Territory | −2,16 ±0,30* | −2,61 ±0,34* | +0,09 ±0,09* | −0,02 ±0,11 | +0,42 ±0,13* |
| Reflecting Pool | −2,19 ±0,31* | −2,53 ±0,34* | +0,06 ±0,10 | +0,06 ±0,14 | +0,97 ±0,23* |
| Scrubland | −2,20 ±0,31* | −2,64 ±0,36* | +0,05 ±0,14 | −0,05 ±0,18 | +0,10 ±0,22 |
| Maelstrom of the Spirit Dragon | −2,22 ±0,31* | −2,78 ±0,35* | +0,03 ±0,09 | −0,19 ±0,13* | +0,40 ±0,13* |
| Wastes (controle) | −2,25 ±0,30* | −2,59 ±0,32* | — | — | — |
| Crucible of the Spirit Dragon | −2,26 ±0,29* | −2,49 ±0,32* | −0,01 ±0,08 | +0,10 ±0,13 | −0,02 ±0,06 |
| Chromatic Lantern | −2,30 ±0,35* | −2,91 ±0,41* | −0,05 ±0,27 | −0,32 ±0,36 | +1,58 ±0,31* |
| Dragonstorm Globe | −2,31 ±0,35* | −2,86 ±0,41* | −0,06 ±0,27 | −0,27 ±0,36 | +1,53 ±0,31* |
| Island | −2,31 ±0,31* | −2,63 ±0,35* | −0,06 ±0,11 | −0,04 ±0,16 | +0,41 ±0,18* |
| Commander's Sphere | −2,32 ±0,35* | −2,92 ±0,41* | −0,07 ±0,27 | −0,33 ±0,36 | +1,49 ±0,31* |
| Frontier Bivouac | −2,48 ±0,33* | −2,96 ±0,37* | −0,23 ±0,18* | −0,37 ±0,23* | +1,80 ±0,29* |
| Raugrin Triome | −2,70 ±0,34* | −3,27 ±0,39* | −0,45 ±0,20* | −0,68 ±0,27* | +1,58 ±0,32* |

Modo resiliência: Fellwar Stone é a única com ganho significativo sobre o controle no comandante até o T5 (+0,45 ±0,26); City of Brass/Forbidden Orchard tiram 0,12 turno com falta de cor por partida (+2,84 ±0,33 pontos de nunca faltar cor); Crucible deixa o comandante "nunca" −0,31 ±0,17 pontos melhor que o controle; nenhuma candidata recupera o Tomb (−1,2 a −2,8 pontos de comandante até T5/T6).

**Leitura honesta (Regra #7):**
- City of Brass e Forbidden Orchard dão **os mesmos números** (o simulador as trata igual; só a vida difere, +0,31 vs +0,64 por partida): o gatilho da Forbidden Orchard ("target opponent creates a 1/1 colorless Spirit") é **proxy contado** (`orchard_tokens_given`), nunca board de oponente (📊 estado de oponente real não modelado; Regra #1). **Num jogo real a Orchard dá ao oponente uma criatura por mana gasto**; o simulador não mede esse custo, então a Orchard aparece **melhor** do que é.
- As Orbs (Carnelian/Jade/Lapis) usam **limite superior declarado** (📝 política minha): cada Orb em campo bonifica a 1ª magia de criatura Dragão do turno que custou mana, no máximo uma vez por turno; o simulador agregado não sabe de qual fonte saiu cada mana. A Carnelian aparece **melhor** do que seria na mesa.
- A Fellwar Stone usa o **proxy da Exotic Orchard por analogia** (extensão MINHA: o usuário decidiu o proxy, qualquer cor da identidade do comandante, só para a Exotic Orchard em 2026-11-11, não para a Fellwar Stone). Numa mesa em que os oponentes não produzem todas as 5 cores ela é pior; se ele não quiser a extensão, o número da Fellwar Stone cai.
- Maelstrom: a política do tutor é **minha** (só com mana sobrando depois do loop, `MAELSTROM_MIN_LANDS` terrenos, biblioteca não baixa; "combo-aware" escolhe a peça que fecha o infinito Miirym + Bladewing + Terror of the Peaks). Sensibilidade medida: `maelstrom_semcombo`, `maelstrom_min4`, `maelstrom_min6`, `maelstrom_sem_tutor` (N=2.000: `resumos/ab_ur_N2000_s1000000.md`); `maelstrom_sem_tutor` ≈ `unclaimed_territory`, ou seja, **o ganho de letal do Maelstrom vem do tutor**.
- A coluna de comandante mede **tempo até a comandante**; o Ancient Tomb também acelera o resto do deck (dragões de MV alto), que está nas colunas de letal proxy e mana permanente (`resumos/ab_ur_N10000_s3000000.md`). Em todas as candidatas o letal proxy até o T6 cai ≈ 0,7–1,2 ponto contra o Tomb.
- **Sinergias do deck, não só números:** (a) Ur-Dragon (`{4}{W}{U}{B}{R}{G}`, MV 9) é a razão do Tomb: `{C}{C}` num turno sem cor pesa mais que fixar cor, e **todas** as candidatas perdem mais de 2 pontos de comandante até o T6 por esse motivo; (b) o deck tem o infinito de 3 cartas (Miirym + Bladewing + Terror of the Peaks) e o Maelstrom é o único terreno candidato que **tutora uma das peças** (Regra #4, item 2: motores = tutor/combo); (c) Cavern of Souls / Haven of the Spirit Dragon / Secluded Courtyard já estão na lista como fixadores de Dragão (Regra 6 do usuário); o Unclaimed Territory repete esse papel (1 mana de qualquer cor só para Dragão), e por isso mede ≈ controle no comandante.

## Validação (Regras #1 e #10)

| verificação | resultado | arquivo |
|---|---|---|
| bit-identidade (lista atual: simulador novo × snapshot), 2.000 e 20.000 sementes × 2 modos | **0 divergências** em 4.000 e em 40.000 (não vácuo: `checked` > 0) | `resumos/bitidentidade_ur.txt`, `orquestracao/bitid_ur.py` |
| regressão, lista atual, 20.000 × 2 modos (sementes 5.000.000+i) | **0 exceções**, 0 "carta acima do baralho", 0 campos negativos | `resumos/regressao_ur.txt`, `orquestracao/regressao_ur.py` |
| regressão, **cada** variante com troca (45 variantes = 41 cartas + 4 chaves de sensibilidade do Maelstrom), 2.000 × 2 modos, sementes 5.000.000+i | **0 exceções, 0 "carta acima do baralho" e 0 campos negativos em 90 de 90 linhas** (45 variantes × 2 modos); linha final de `resumos/regressao_ur.txt`: "Linhas com excecoes != 0: 0 de 92" (as 92 = 2 da lista atual + 90 das variantes) | idem |
| determinismo entre 3 `PYTHONHASHSEED` (11, 22, 33) × 1.500 sementes × 2 modos, campo a campo, lista atual + 9 candidatas de código mais pesado | **0 sementes divergentes em 20 de 20 linhas** (10 configurações = lista atual + Maelstrom, Fellwar Stone, Crucible, Dragonstorm Globe, Carnelian Orb, Forbidden Orchard, Mox Jasper, The World Tree, Raugrin Triome; × 2 modos; 145 a 147 campos por partida; não vácuo: `campos/partida` > 0 e `N=1500` em todas as linhas) | `orquestracao/det_ur.sh`; **tentativa 1 INVÁLIDA e arquivada** (`det_check.sh` usa `$ex` sem aspas; os nomes com espaço quebraram o JSON e o `det_fields.py` deu `JSONDecodeError` em < 1 s para as 9 candidatas; só a "lista atual" daquela tentativa vale): `resumos/determinismo_ur_tentativa1_INVALIDA_candidatas.txt`, `orquestracao/det_ur_tentativa1_INVALIDA.sh`, `orquestracao/log_det_ur_tentativa1_INVALIDA.txt` |
| testes dirigidos | `test_candidatas_ur.py` **28/28** (um por mecânica das candidatas: arquétipo de entrada de cada terreno contra o oráculo, Regra 12; Reflecting Pool sozinha não produz; World Tree com 6 terrenos; Temple escolhe cor; Orbs; Globe; Crucible; Sphere; Maelstrom), `test_urdragon_goldfish.py` **98/98** | `resumos/testes_ur.txt` |
| tabelas publicadas = função só dos brutos | `resumo_ab_ur.py` refeito dos `.json.xz` e comparado com `cmp`: `ab_ur_N2000_s1000000.{md,json}` e `ab_ur_N10000_s3000000.{md,json}` **idênticos byte a byte** | `reproduz_tabelas.sh` |
| Regra 15 (oráculo de toda carta citada no cache) | 180 nomes, 0 ausentes | `resumos/regra15_varredura_ur.txt` |
| N=10.000 sem `Traceback` | 0 em `log_ab_N10000.txt` e `log_ab_N10000_extras_rochas.txt` (o harness do A/B não tem `try/except`: uma exceção em qualquer variante teria derrubado o lote) | `orquestracao/log_ab_*.txt` |

## Arquivos

| arquivo / pasta | o que é | status |
|---|---|---|
| `dados/ab_ur_N2000_s1000000_<modo>_<variante>.json.xz` (92) | bruto por partida (colunas-v1 de `abgen.py`: todos os campos numéricos), 46 variantes × 2 modos | usado (`resumos/ab_ur_N2000_s1000000.*`) |
| `dados/ab_ur_N10000_s3000000_<modo>_<variante>.json.xz` (40) | idem, N=10.000, 20 variantes × 2 modos | usado (`resumos/ab_ur_N10000_s3000000.*`, `tabela_resumo_ur.md`) |
| `dados/.pronto_*`, `dados/.tudo_*` | arquivos de sinal do harness (um por arquivo de dados / por lote; `.tudo_N10000_s3000000_ambos` foi regravado pelo lote extra das 3 rochas) | auxiliar |
| `dados/edhrec_*.json.xz`, `dados/archidekt_*.json`, `dados/scryfall_fora_do_cache_antes.json.xz`, `dados/rulings_candidatas.json` | respostas cruas de EDHREC, Archidekt, Scryfall (cartas que faltavam no cache) e rulings | usado |
| `dados/spellbook_substitutos_ur*.json*` | resposta crua do Commander Spellbook (40 candidatas + Wastes + controles) | usado |
| `orquestracao/ab_ur.py`, `abgen.py`, `resumo_ab_ur.py`, `tabela_resumo_ur.py` | harness do A/B pareado, utilidades e geradores de tabela | usado |
| `orquestracao/mercado_ur.py`, `coleta_listas.py`, `spellbook_substitutos_ur.py`, `checa_gc_candidatas.py`, `scry.py`, `regra15_varredura.py` | coleta de mercado, Spellbook, Game Changer e varredura de oráculo | usado |
| `orquestracao/bitid_ur.py`, `bitident_instrumentacao.py`, `regressao_ur.py`, `det_ur.sh`, `reproduz_tabelas.sh` | validação | usado |
| `orquestracao/log_ab_N2000.txt`, `log_ab_N10000.txt`, `log_ab_N10000_extras_rochas.txt`, `log_regressao_ur.txt`, `log_det_ur.txt` | logs de execução | usado |
| `orquestracao/det_ur_tentativa1_INVALIDA.sh`, `log_det_ur_tentativa1_INVALIDA.txt`, `resumos/determinismo_ur_tentativa1_INVALIDA_candidatas.txt` | primeira tentativa do determinismo (aspas) | **INVÁLIDA para as candidatas; só a lista atual vale** |
| `codigo/urdragon_goldfish_v1_antes.py` | snapshot do simulador antes desta rodada | usado (bit-identidade) |
| `resumos/` | saída de cada script (A/B, mercado, Spellbook, GC, testes, regressão, determinismo, bit-identidade) | usado |
| `SHA256SUMS`, `descomprimir.sh` | integridade e descompressão (`bash descomprimir.sh` → `dados_json/`, ignorado pelo git) | — |

## Como reproduzir cada tabela

```
cd ur-dragon-wurbg/resultados-ab/2026-12-16-substitutos-gc/orquestracao
python3 -I ab_ur.py lista                                   # variantes e chaves
python3 -I ab_ur.py run 10000 3000000 ambos                 # re-simula (retoma o que ja existe em ../dados)
python3 -I resumo_ab_ur.py 2000 1000000                     # -> ../resumos/ab_ur_N2000_s1000000.{md,json}
python3 -I resumo_ab_ur.py 10000 3000000                    # -> ../resumos/ab_ur_N10000_s3000000.{md,json}
python3 -I tabela_resumo_ur.py > ../resumos/tabela_resumo_ur.md
bash reproduz_tabelas.sh                                    # refaz as tabelas (5 arquivos) dos .json.xz e compara com cmp
python3 -I regressao_ur.py 20000 2000                       # -> ../resumos/regressao_ur.txt
bash det_ur.sh 1500                                         # -> ../resumos/determinismo_ur.txt (de dentro de orquestracao/)
python3 -I bitid_ur.py 20000 0                              # bit-identidade
```

## Não coberto (Regra #7: escopo declarado, nunca "completo")

- **Mercado:** só as linhas com EDHREC ≥ 10% (geral ou b3), Archidekt ≥ 4 listas ou escolhidas pelos motores do deck foram medidas. **NÃO medidos:** Herd Heirloom, Chromatic Orrery, Talisman of Curiosity/Impulse, Timeless Lotus, Arena of Glory, Three Tree City, Mistrise Village, Cascading Cataracts, os duais/terrenos de 2 cores de contagem baixa do Archidekt além dos listados em `ab_ur.py lista`, e qualquer carta que o mercado de hoje não cita. Linhas de mercado com tipo desconhecido (12 nomes, `resumos/mercado_ur_dragon.md`) ficaram de fora.
- **Estado de oponente real:** Forbidden Orchard (fichas do oponente), City of Brass (vida só como contador), Fellwar Stone (proxy = identidade), hexproof da Jade Orb "until your next turn" (sem efeito num goldfish sem oponente que mire): 📊 estrutural, com a cláusula do oráculo no `checklist-oraculo.md`; o simulador **superestima** Orchard, Carnelian/Jade/Lapis e Fellwar.
- **Boseiju, Who Endures** (channel, destrói permanente do oponente) e **The World Tree** têm só o terreno e a mana: o channel do Boseiju ("Destroy target artifact, enchantment, or nonbasic land an opponent controls") é 📊 oponente real; a última habilidade do The World Tree ("Search your library for any number of God cards, put them onto the battlefield") não faz nada com a lista atual: enumerado por script, **0 cartas com "God" na linha de tipo entre as 100 da `lista.md`** (o Tiamat, Dragon God, é só candidata de outra rodada e não está na lista); o "any color com 6+ terrenos" do The World Tree está implementado.
- **Políticas minhas** (Maelstrom, Crucible, Commander's Sphere, scry da Lapis Orb, cor do Temple): declaradas no código com `📝` e, no Maelstrom, com variantes de sensibilidade; Crucible, Sphere, Lapis e Temple **não** têm sensibilidade medida.
- **Intenção do usuário e Bracket:** não decidida (ver veredito, item 4). A probabilidade/turno dos dois combos de 2 cartas **não foi recalculada** nesta rodada (o cálculo da Regra 7 continua registrado no `auditoria.md` do deck).
- **Ordem do pagamento de mana, classe (s) (carta sai da mão antes do pagamento, CR 601.2a):** o simulador do Ur-Dragon tem `REMOVE DEPOIS DO PAY` na triagem estática e **não foi executado nem corrigido** aqui; ver a rodada do Toph desta mesma data.
- **Outros 19 simuladores e os outros decks:** não tocados.
