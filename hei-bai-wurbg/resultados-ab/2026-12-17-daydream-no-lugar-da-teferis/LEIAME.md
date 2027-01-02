# Hei Bai, Forest Guardian: trocar Teferi's Protection por Daydream (2026-12-17): A/B pareado, Spellbook, mercado, defeito de motor (classe u), regressão, bit-identidade e determinismo

**Pedido do usuário (2026-12-16):** *"E O QUE VC ACHA DE TROCAR TEFERI'S PROTECTION POR DAYDREAM?"* (continuação da rodada de `../2026-12-16-substitutos-gc/`, em que a Teferi's Protection ficou como o corte recomendado entre os 4 Game Changers do deck). Confirmação posterior: *"sim, continua a avaliação do Daydream"*.
**Fatos de partida (`game-changers/LISTA-VIGENTE.md`, 2026-12-14; cache):** a Teferi's Protection (`{2}{W}`, Instant) é **Game Changer** (Disruption); o Daydream (`{W}`, Sorcery, MV 1, Flashback `{2}{W}`; SOS #9, uncommon, 2026-04-24, conforme `dados/scryfall/`) **não é**. O deck tem 4 Game Changers (Aura Shards, Displacer Kitten, Seedborn Muse, Teferi's Protection) e 0 de Permanent Fast Mana; o Bracket declarado é o 3 (Clash: até 3 Game Changers, nenhum Permanent Fast Mana). **Nenhuma carta foi trocada e o Bracket declarado não foi alterado**: a decisão é do usuário; esta pasta só mede e arquiva.

> **Estado (2026-12-17, versão FECHADA):** medição e validação concluídas. O contêiner reiniciou às 21:13 UTC e derrubou a primeira verificação final (`rodar_verificacao_final.sh`, que esperava o sinal `reg` da rodada do Tam); ela foi **refeita do zero** por `orquestracao/rodar_verificacao_final_pos_reinicio.sh` (sem a espera) e todos os resultados da tabela "Validação" são dessa segunda execução, sobre o arquivo vivo (`sha256` `5163e66af096b082…`, não editado).
>
> **Escopo desta rodada (Regra #7): só o Hei Bai.** O simulador do Hei Bai foi lido e alterado; os outros 19 simuladores NÃO foram examinados para a classe de defeito (u) achada aqui.

## Veredito (resumo; números nas tabelas abaixo e em `resumos/`)

1. **No simulador, o Daydream no lugar da Teferi's Protection é um ganho robusto:** saldo **+15 (15+/0−) nos 19 indicadores, nos dois modos** (padrão e resiliência), nas 4 políticas de mana de proteção da resiliência (+15/+15/+15/+16) e saldo ≥ +10 em 25 das 26 linhas (13 conjuntos de chaves × 2 modos; a exceção é `sem_cmd_etb` no padrão, +5). O valor do TEXTO do Daydream (contra um feitiço `{W}` sem texto no mesmo slot) também é **+15 / +15**.
2. **De onde vem o valor: quase todo do blink do Hei Bai.** O "When Hei Bai enters" (revelar até um Shrine e pôr em campo) dispara de novo toda vez que o comandante reentra (objeto novo, CR 400.7; gatilho de entrada, CR 603.6a). O Daydream é blink barato com flashback, e também dispara o Displacer Kitten (feitiço não-criatura) — dois blinks por conjuração quando o Kitten está em campo. **O ganho desaparece (≤ +0,5 ponto) quando o motor não dispara o ETB do comandante no blink** (`COMMANDER_ETB_ON_BLINK` desligada: +0,08 de Shrines ≥ 4 no T6; motor antigo `motor_1216`: +0,10) **e quando a política de blink é desligada** (`blink_off`: +0,42). Ou seja, o veredito depende de uma regra do jogo que o simulador só passou a modelar nesta rodada; está certo pelas regras (CR 603.6a, 400.7), mas é essa a perna da conclusão.
3. **O corte da Teferi's, sozinho, não é decidido pelo simulador:** no padrão ela é carta morta (cortá-la muda 0 partidas, saldo 0); na resiliência o valor do corte **muda de sinal com a política de manter mana de proteção, escolha MINHA**: **+14** (`reserve`, padrão), **0** (`off`), **−9** (`leftover`), **−15** (`free`). O Daydream sobre a base é positivo nas quatro. **O valor real da Teferi's (proteção contra wipe/exílio/sacrifício; estado de OPONENTE) segue 📊 estrutural** e o simulador o subestima por construção (todo wipe é tratado como "destroy", o que favorece a Heroic Intervention).
4. **Bracket (Regra 24, só leitura):** a troca deixa o deck com **3 Game Changers** e 0 de Permanent Fast Mana: cabe no critério duro do Bracket 3. **Intenção do Bracket 3 fica com o usuário** (combo de 2 cartas pretendido, turno extra, mass land denial).
5. **Spellbook:** lista atual 0 combos completos; **0 combos completos novos ou perdidos nas 11 trocas**. "Quase" novos com Daydream (também Cloudshift e Flicker of Fate): **Dualcaster Mage** e **Naru Meha, Master Wizard** (infinito de 2 cartas). **Nenhuma das duas está na lista**; incluí-las criaria um combo de 2 cartas e afetaria o Bracket 3.
6. **Mercado (sinal, não prova; Regra #5):** EDHREC Daydream **20,7%** (897 de 4.337; synergy +0,201; Bracket 3: 21,3%) contra Teferi's Protection **14,6%** (1.227 de 8.391; synergy +0,010; Bracket 3: 11,9%). Archidekt: Daydream em 4 de 40 listas, Teferi's em 5 de 40.
7. **Alternativas no mesmo slot (padrão: saldo / Shrines ≥ 4 no T6):** Fellwar Stone +19 / +0,78 (Hei Bai em campo até o T3 **+3,12 ±0,34**; perfil diferente: aceleração do comandante, não blink), Cloudshift +15 / +3,08, **Daydream +15 / +4,58**, Flicker of Fate +15 / +1,88, Jukai Naturalist +14 (15+/1−) / +1,22 (Hei Bai até o T3 −0,14 ±0,09), Rampant Growth +13 / +0,43 (Hei Bai até o T3 +3,10 ±0,34). O Daydream tem o maior ganho de Shrines; a Fellwar Stone, o maior saldo e o único ganho no comandante.
8. **Recomendação (confiança MODERADA, decisão do usuário):** trocar a Teferi's Protection pelo Daydream **é bem sustentado pelo A/B e pelos motores do deck** (blink do comandante, Displacer Kitten, constelação do Skybind, ETBs de Shrine que escalam com Shrines em campo), **reduz o deck a 3 Game Changers** e **não troca a proteção instantânea por nada equivalente**: o Daydream é feitiço (sem resposta no turno do oponente); a lista mantém Ephemerate `{W}` como blink instantâneo, mais Heroic Intervention, Swan Song, Arcane Denial, Dovin's Veto e An Offer You Can't Refuse. O principal risco aberto é o valor da Teferi's contra wipes reais, que não é medível aqui.

## O que NÃO foi coberto (Regra #7)

- **Estado de oponente real:** o valor da Teferi's Protection e de qualquer proteção contra wipe/exílio/sacrifício é 📊 estrutural (cláusula do oráculo: "Until your next turn, your life total can't change and you gain protection from everything. All permanents you control phase out"). Política de proteção (`reserve`/`off`/`leftover`/`free`) é escolha minha e o resultado depende dela no corte (não no Daydream).
- **Rulings lidos DEPOIS de implementar** (reincidência da Regra #3): as 7 rulings do Daydream foram baixadas em 2026-12-17 14:11 UTC, depois da última edição do simulador (14:03 UTC); conferidas depois, **7 de 7 sem contradição** (`resumos/rulings_daydream.md`). Duas ficam fora: o contador +1/+1 só é contado (P/T não modelado) e a ruling 2 (flashback de um Daydream que foi ao cemitério sem ser conjurado) não é uma linha própria.
- **Os 19 outros simuladores** não foram examinados para a classe (u) (gatilho compartilhado ligado só em alguns pontos de entrada).
- **Troca de outros slots, combinações de duas trocas e candidatas além das 11 medidas** não foram medidas.
- **A política do blink do comandante (`BLINK_PREFERS_COMMANDER=safe`, `BLINK_PASS2`) é minha** (não vem do oráculo): as sensibilidades `blink_off`, `blink_always`, `sem_pass2` mostram o tamanho dela.
- **Dualcaster Mage e Naru Meha** só foram checadas no Spellbook ("quase"); não foram simuladas.

## Como foi gerado

- **Simulador:** `hei-bai-wurbg/heibai_goldfish_v1.py` (arquivo vivo, sha256 `5163e66af96b082d…`, commit `cecfbbc`, **não editado durante as medições finais nem durante a verificação final**). Snapshot do `HEAD` antes da rodada (= `a44b5d9`): `codigo/heibai_goldfish_v1_antes.py`, usado na bit-identidade.
- **Defeito de motor achado (classe u):** o "When Hei Bai enters" só disparava em `enter_battlefield`, não em `_reenter_from_blink`. Com a lista atual nenhum blink do comandante buscava Shrine, e o valor de TODO blink do deck (Ephemerate, Cloudshift, Displacer Kitten, Deadeye Navigator, Thassa, Teleportation Circle, Skybind) estava subestimado. **Sete chaves novas, padrão LIGADA; desligadas == snapshot bit a bit** (as 7 de 2026-12-16 seguem ligadas):

| chave | o que faz (oráculo/regra) |
|---|---|
| `COMMANDER_ETB_ON_BLINK` | **classe (u).** O ETB do Hei Bai ("reveal cards from the top of your library until you reveal a Shrine card. You may put that card onto the battlefield. Then shuffle.") só disparava em `enter_battlefield` (carta conjurada ou posta em campo), não em `_reenter_from_blink` (Ephemerate, Cloudshift, Displacer Kitten, Deadeye Navigator, Thassa, Skybind...). Regra: CR 603.6a (lida em `rules-cache/comprehensive-rules.txt`); o Scryfall tem 0 rulings do Hei Bai |
| `BLINK_NEW_OBJECT_SICK` | regra (CR 302.6, 400.7): a criatura que reentra é outro objeto e a doença de invocação vale de novo (comandante e dorks blinkados não ativam `{T}` no mesmo turno). Antes `_reenter_from_blink` não atualizava `creature_cast_turn`; agora `commander_entered_turn` é o turno da entrada atual |
| `BLINK_PREFERS_COMMANDER` (`off`/`safe`/`always`; padrão `safe`) | **política MINHA** (3 valores medidos): `off` = os pickers só escolhem o Hei Bai quando Purphoros/Aura Shards o tornam alvo genérico (antigo); `safe` = o Hei Bai vem primeiro (o ETB põe uma Shrine em campo), menos quando exilá-lo custaria a ativação `{W}{U}{B}{R}{G}, {T}` do turno; `always` = sempre que há Shrine na biblioteca (teto) |
| `BLINK_PASS2` | **política MINHA:** com `safe`, depois de ativar o Hei Bai o `main_phase` repete a passada dos blinks (Deadeye Navigator, magias de blink na mão e o flashback do Daydream), para o piloto ativar primeiro e exilar depois; o mesmo na janela do Seedborn Muse |
| `BLINK_TARGET_AT_CAST` | regra (CR 601.2c): o alvo da magia de blink é escolhido ao conjurar; o gatilho do Displacer Kitten resolve ANTES da magia e, se exilasse o mesmo permanente, o alvo viraria objeto novo e a magia falharia. Com a chave a magia escolhe primeiro e o Kitten mira outra coisa |
| `BLINK_X_NO_TOKENS` | regra (CR 111.7): Waterbender's Restoration com Purphoros/Aura Shards em campo exilava TODAS as criaturas, fichas incluídas, e as devolvia no end step; a ficha exilada deixa de existir |
| `REBOUND_TRIGGERS_KITTEN` | regra (CR 702.88a): o rebound da Ephemerate ("you may cast this card from exile without paying its mana cost") é conjurar e dispara o Displacer Kitten |

Teste dirigido de cada chave com **controle de corte** (`testes/t_daydream.py`). **Escopo (Regra #7): só o Hei Bai foi lido para a classe (u); os outros 19 simuladores NÃO foram examinados** (ETB de comandante só em `enter_battlefield` pode existir em qualquer um deles, sobretudo nos que têm blink).

- **Daydream no simulador:** `{W}` feitiço MV 1, tag de blink; flashback `{2}{W}` (custo alternativo, carta exilada depois, MV continua 1); `daydream_casts_total`, `daydream_flashbacks_total`, `daydream_counters_total` são contadores só de leitura (o +1/+1 é contado, P/T não é modelado). 43 testes dirigidos (`testes/t_daydream.py`; saída em `resumos/testes_dirigidos.txt`: **43 | falhas: 0**), com controle de corte.
- **Pareamento:** cada variante troca a carta cortada pela candidata **na mesma posição da lista** (`library_with_swap`), **mesma semente nas duas pontas** (sementes 7.100.000+i, N = 10.000; piloto de 2.000 em 7.090.000+i, SUPERADO, marcado `superado_`). Diferença pareada (variante − base) com IC95% = 1,96·dp(dif)/√N. Só indicadores **limitados** por partida (19, `PRINCIPAIS` em `orquestracao/resumo_ab_hei_bai.py`; mesmos da rodada de 2026-12-16): `commander_cast_turn__ate_T2/T3/T5/__nunca`, `sh3_T5`, `sh4_T6`, `sh6_T8`, `shc_T8`, `tok10_T7`, `tok20_T8`, `tokc_T8`, `draw9_T7`, `draw10_T8`, `drawc_T8`, `tdw40_T6/T7/T8`, `tdw120_T8`, `tdwc_T8`. O **saldo** (indicadores significativamente melhores − significativamente piores) é um resumo de leitura, **não um teste** (indicadores correlacionados).
- **Variantes no slot da Teferi's (posição da lista):** `base` (lista atual), `teferi_s_protection__control_blank_instant` (corte → instantâneo sem texto, MV 3, mesma cor), `teferi_s_protection__control_blank_sorcery` (corte → feitiço sem texto, MV 1 `{W}`: o Daydream sem o texto), `teferi_s_protection__daydream`; mais, na configuração `depois`, os cortes Aura Shards/Displacer Kitten/Seedborn Muse → corpo genérico (as 3 cartas sintéticas `Control Blank *` **não são cartas reais**) e as outras candidatas (Cloudshift, Flicker of Fate, Jukai Naturalist, Fellwar Stone, Rampant Growth, Eidolon of Blossoms, Sanctum of Tranquil Light, Honden of Infinite Rage, Setessan Champion, Go-Shintai of Boundless Vigor).
- **Dois modos:** `padrao` = goldfish (sem oponente); `resiliencia` = 3 oponentes simulados (wipe, remoção, ataque, descarte, contramágica). 8 turnos.
- **13 conjuntos de chaves** (`orquestracao/config.json`, `flags_off`/`flags_depois`): `depois` (todas ligadas), `motor_1216` (as 7 novas desligadas = motor de 2026-12-16), `prot_off`/`prot_leftover`/`prot_free` (política de mana de proteção), `blink_always`/`blink_off` (política de blink), e uma chave por vez desligada (`sem_cmd_etb`, `sem_new_object_sick`, `sem_pass2`, `sem_rebound_kitten`, `sem_target_at_cast`, `sem_x_no_tokens`).
- **Oráculo e rulings:** de `scryfall-cache/oracle-cache.json`; ao vivo em `dados/scryfall/` (Daydream e Hei Bai; 7 rulings do Daydream, 0 do Hei Bai). **Regra 15:** todo nome citado conferido no cache (Daydream, Teferi's Protection, Hei Bai, Displacer Kitten, Seedborn Muse, Aura Shards e as 11 candidatas).
- **Commander Spellbook** (`orquestracao/spellbook_daydream.py`; `resumos/spellbook_daydream.txt`; bruto `dados/spellbook_daydream_raw.json.xz`): **109 nomes resolvidos antes, 0 não reconhecidos** (Daydream resolvido como "Daydream"); controle positivo (Basalt Monolith + Rings of Brighthearth aparece), de corte (só o Basalt Monolith: o combo some) e genérico (Ghostly Prison + Propaganda: 0 combos novos) passaram. O Spellbook com a lista atual: 0 combos completos, 94 "quase"; a Teferi's está em 7 deles (Ad Nauseam, Apocalypse, Balancing Act, Obliterate, Spellbinder, Worldfire, Zethi, Arcane Blademaster), e **nenhuma dessas 7 cartas está no deck**: cortá-la só desfaz "quase" que dependem de uma carta que a lista não tem (4 deles são mass land denial/Worldfire).
- **Mercado:** `resumos/mercado_daydream.txt`, a partir dos dados de EDHREC/Archidekt arquivados em 2026-12-16 (`../2026-12-16-substitutos-gc/dados/`; não foram baixados de novo).

## Resultado (N = 10.000, pareado, pontos percentuais; `*` = |dif| > IC95%)

Tabelas completas: `resumos/tabela_resumo_hei_bai_N10000.md` (configuração `depois`) e `resumos/tabela_resumo_hei_bai_N10000_<chaves>.md`; sensibilidades resumidas: `resumos/tabela_sensibilidades_daydream_N10000.md`. Base (lista atual), padrão: Hei Bai em campo até T3 **51,68%**; Shrines ≥ 4 no T6 **46,21%**; fichas ≥ 10 no T7 **40,86%**; compra ≥ 9 no T7 **41,16%**; dano da mesa ≥ 40 no T8 **56,58%**; dano ≥ 120 no T8 **34,22%** (que esses níveis sejam os da base foi conferido em `resumos/ab_hb_N10000_s7100000_depois.md`). Base, resiliência: Hei Bai até T3 e demais em `resumos/tabela_resumo_hei_bai_N10000.md`; dano ≥ 40 no T8 27,70%; dano ≥ 120 no T8 12,45%; Shrines ≥ 4 no T6 25,48%; fichas ≥ 10 no T7 20,56%; compra ≥ 9 no T7 22,32%.

### Daydream no lugar da Teferi's Protection (configuração `depois`; diferença pareada − base)

| indicador | padrão | resiliência |
|---|---|---|
| saldo (19 indicadores) | **+15 (15+/0−)** | **+15 (15+/0−)** |
| Hei Bai em campo até T3 | −0,01 ±0,02 | −0,01 ±0,02 |
| Shrines ≥ 4 no T6 | **+4,58 ±0,42*** | **+3,98 ±0,41*** |
| fichas ≥ 10 no T7 | +3,50 ±0,43* | +2,68 ±0,37* |
| compra ≥ 9 no T7 | +2,87 ±0,38* | +2,67 ±0,35* |
| dano da mesa ≥ 40 no T8 | +3,03 ±0,42* | +2,83 ±0,41* |
| dano da mesa ≥ 120 no T8 | +2,79 ±0,44* | +1,55 ±0,35* |
| Daydream − corpo feitiço sem texto (valor do TEXTO), saldo | +15 | +15 |
| corte (Teferi's → instantâneo sem texto) − base, saldo | **0 (0+/0−)** | **+14 (14+/0−)** |

### Sensibilidade a política de proteção e a chaves do motor (saldo Daydream − base; resiliência entre parênteses quando difere)

| chaves | Daydream − base | Shrines ≥ 4 T6 (padrão) | observação |
|---|---|---|---|
| `depois` | +15 (+15) | +4,58* | referência |
| `prot_off` / `prot_leftover` / `prot_free` | +15 / +15 / +15 (+15 / +15 / **+16**) | +4,58* | o Daydream não depende da política de proteção |
| `blink_always` | +15 (+15) | +4,20* | |
| **`blink_off`** | **+13 (+15)** | **+0,42*** | sem política de blink o ganho de Shrines cai a ≤ +0,5 |
| `sem_pass2` | +15 (+15) | +4,12* | |
| **`sem_cmd_etb`** | **+5 (6+/1−) (+10)** | **+0,08** | sem o ETB do comandante no blink: o ganho some |
| `sem_new_object_sick` / `sem_target_at_cast` / `sem_x_no_tokens` / `sem_rebound_kitten` | +15 (+15) | +4,57 / +4,65 / +4,58 / +4,66 | irrelevantes para o Daydream |
| **`motor_1216`** (motor antes das 7 chaves) | **+10 (+10)** | **+0,10** | o motor anterior subestimava todo blink |

### Corte da Teferi's Protection × política de proteção (resiliência; corte → instantâneo sem texto − base, saldo)

| política | `depois` (`reserve`) | `prot_off` | `prot_leftover` | `prot_free` |
|---|---|---|---|---|
| saldo do corte | +14 | 0 | −9 | −15 |

(Na rodada de 2026-12-16, com o motor antigo e outras sementes, os mesmos números eram +8 / 0 / −14 / −16; o `motor_1216` desta rodada, com as sementes 7.100.000, dá +7 na política padrão. A mudança de +8 para +14 é efeito do blink do comandante no motor novo.)

### Uso do Daydream (`resumos/uso_daydream.txt`, N = 10.000)

| | padrão | resiliência |
|---|---|---|
| partidas com Daydream conjurado ≥ 1× | **41,4%** (0,69 por partida) | **24,8%** (0,39) |
| partidas com flashback ≥ 1× | 32,8% (0,33) | 16,5% (0,16) |
| blinks do comandante por partida (≥ 1× em % das partidas) | **3,25** (73,3%) contra 2,94 (66,3%) na lista atual | **2,26** (59,5%) contra 1,94 (50,5%) |
| Shrines buscados por blink do comandante por partida | **3,18** contra 2,88 | 2,27 contra 1,95 |
| proteções conjuradas por partida (`protection_cards_cast_total`, as 6 peças; a diferença de 0,0763 é a Teferi's) | 0 (sem oponente) | 0,4952 contra 0,5715 na lista atual |

### Alvos do Daydream e das cartas do deck que o blink toca (`resumos/enumera_alvos_daydream.txt`, por script sobre o cache)

22 criaturas na lista (Hei Bai + 8 criaturas sem tipo de encantamento + **13 encantamento-criatura, 5 deles Go-Shintai Shrines**); só 3 têm gatilho de entrada pelo oráculo (Hei Bai; Go-Shintai of Life's Origin; Purphoros), e 6 não-criaturas premiam a reentrada (Crescent Island Temple, Kyoshi Island Plaza, Northern Air Temple, Southern Air Temple, The Spirit Oasis, Skybind). **O Daydream só mira criatura que o jogador controla** (oráculo: "Exile target creature you control"). `resumos/enumera_pt_contadores.txt`: enumeração por script, sobre o cache, das cartas da lista que leem ou produzem poder, resistência ou contadores +1/+1; o simulador não modela P/T, então o contador do Daydream só é contado.

## Validação (Regra #10 do `CLAUDE.md`)

| verificação | resultado | arquivo |
|---|---|---|
| smoke (cartas, desconhecidas, duplicadas, exceções) | 99 cartas, 0 desconhecidas, 0 duplicadas, 0 exceções (200 partidas × 2 modos, vivo e snapshot) | `resumos/smoke.txt` |
| testes dirigidos (com controle de corte) | 43 testes, 0 falhas | `resumos/testes_dirigidos.txt` |
| bit-identidade (chaves novas desligadas == snapshot `a44b5d9`, 20.000 partidas × 2 modos, sementes 5.000.000+i, impressão digital do resultado inteiro) | **0 divergências nos dois modos → BIT-IDENTICO** (padrão 0/20.000; resiliência 0/20.000), no arquivo final | `resumos/bitident_20000.txt` (`bitident_2000.txt`: rodada anterior, N = 2.000) |
| regressão (exceções; invariantes "carta acima do baralho" e "campos negativos"), **62 linhas** | **0 exceções, 0 "carta acima do baralho", 0 campos negativos em 62 de 62 linhas**: lista atual com as 14 chaves ligadas e com as 7 novas desligadas (20.000 × 2 modos), 13 conjuntos de chaves na lista atual (2.000 × 2 modos) e as 16 trocas/candidatas (1.000 × 2 modos) | `resumos/regressao_hei_bai.txt` |
| variantes diferem entre si (não vácuas) | **sim, com zeros estruturais declarados:** no padrão (sem oponente) `prot_off`/`prot_leftover`/`prot_free` e o corte da Teferi's → instantâneo sem texto diferem da base em **0 partidas** (a proteção é carta morta sem oponente, esperado); na resiliência as quatro políticas diferem em 4.951 a 6.188 de 10.000 partidas. Todas as demais variantes diferem da base em 125 a 7.405 de 10.000 (padrão) e 54 a 6.110 (resiliência) | `resumos/variantes_diferem_hb.txt` |
| determinismo (3 `PYTHONHASHSEED` × 1.500 sementes × 2 modos, 84 campos por partida, 10 configurações) | **0 sementes divergentes em 20 de 20 linhas** (lista atual + 9 trocas/chaves), sem `ERRO`/`Traceback` | `resumos/determinismo_hei_bai.txt` |
| tabelas refeitas só dos brutos e comparadas com `cmp` | **43 conferências, 0 falhas** (as 13 tabelas `ab_hb_*` em `.md` e `.json`, as 13 `tabela_resumo_*`, a comparação entre motores `depois` × `motor_1216`, `tabela_sensibilidades_daydream_N10000.md` e `uso_daydream.txt`) | `resumos/reproducao_tabelas_2026-12-17.txt` |
| **NÃO conferido por `cmp`** | `enumera_alvos_daydream.txt`, `enumera_pt_contadores.txt`, `mercado_daydream.txt`, `spellbook_daydream.txt`, `rulings_daydream.md`, `smoke.txt`, os testes e a regressão/determinismo (saídas das execuções originais, não refeitas pelo `reproduz_tabelas.sh`) | — |

## Mapa de arquivos (arquivo → o que é → commit do código → status → onde é usado)

| arquivo/pasta | o que é | código (commit) | status | usado em |
|---|---|---|---|---|
| `dados/ab_hb_N10000_s7100000_<modo>_<chaves>__<variante>.json.xz` (156) | brutos por partida, formato `colunas-v1` (78 por modo, 13 conjuntos de chaves) | `cecfbbc` (simulador vivo) | **usado** | todas as tabelas de `resumos/` |
| `dados/superado_piloto_ab_hb_N2000_s7090000_*.json.xz` (5) | piloto N = 2.000 | simulador anterior à rodada de sensibilidades | **SUPERADO** (guardado e marcado, não apagado) | nenhuma tabela publicada |
| `dados/spellbook_daydream_raw.json.xz`, `dados/spellbook_daydream.json` | resposta da API do Commander Spellbook | `orquestracao/spellbook_daydream.py` | usado | `resumos/spellbook_daydream.txt` |
| `dados/scryfall/` | oráculo e rulings ao vivo (Daydream, Hei Bai) | — | usado | `resumos/rulings_daydream.md` |
| `codigo/heibai_goldfish_v1_antes.py` | snapshot do simulador antes (`a44b5d9`) | `a44b5d9` | usado | bit-identidade |
| `testes/t_daydream.py` | 43 testes dirigidos | `cecfbbc` | usado | `resumos/testes_dirigidos.txt` |
| `orquestracao/` | lançadores (`rodar_*.sh`), `ab_hei_bai.py`, `abgen.py`, `driver.py`, resumos, `reproduz_tabelas.sh`, `det_hei_bai.sh`, `regressao_hei_bai.py`, `confere_variantes_diferem_hb.py`, `logs/` | — | usado | reprodução |
| `orquestracao/rodar_verificacao_final.sh` | 1ª verificação final (esperava o sinal `reg` da rodada do Tam) | — | **SUPERADO**: derrubado pelo reinício do contêiner de 21:13 UTC; guardado e marcado, não apagado | nenhuma saída publicada |
| `orquestracao/rodar_verificacao_final_pos_reinicio.sh` | a mesma verificação, sem a espera; refeita do zero | — | **usado** | a tabela "Validação" |
| `resumos/` | saída de cada script de resumo, regressões, bit-identidade, respostas de API | — | usado | — |

## Reprodução

- Tabelas só dos brutos: `bash orquestracao/reproduz_tabelas.sh` (compara com `cmp` as tabelas de `resumos/`).
- Descomprimir os brutos: `bash descomprimir.sh`; conferir: `sha256sum -c SHA256SUMS` (da pasta).
- Refazer um lote: `python3 orquestracao/ab_hei_bai.py` (argumentos em `orquestracao/rodar_lote_principal.sh`).
- Verificação final: `bash orquestracao/rodar_verificacao_final_pos_reinicio.sh` (smoke → bit-identidade 20.000 → regressão → variantes diferem → determinismo; ~30 min com 4 núcleos livres; **não editar o simulador enquanto roda**; o `rodar_verificacao_final.sh` original está superado e espera um sinal de outra pasta).

## Lição de método (classe (u), Regra #10)

O valor do Daydream só apareceu quando o motor passou a disparar o ETB do comandante na reentrada por blink: com o motor de 2026-12-16 o mesmo A/B dava +0,10 ponto de Shrines (saldo +10 por outros motivos); com o motor corrigido, +4,58. **Um A/B de troca obriga o simulador a executar a carta de um jeito que a lista atual raramente exercita**, e é assim que acha defeito de motor (mesma observação da rodada de 2026-12-16 com a classe (t)). Escopo: só o Hei Bai.
