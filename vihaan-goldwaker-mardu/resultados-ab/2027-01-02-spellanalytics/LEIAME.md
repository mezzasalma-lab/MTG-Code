# Vihaan, Goldwaker: o teste do spellanalytics.com comparado com o nosso simulador (2027-01-02)

Pedido do usuário (2027-01-02): *"Já rodei o Vihaan lá, pode fazer isso e comparar com nosso simulador?"* (depois de *"Vc consegue acessar o site spellanalytics.com?"*; a análise do site está em `referencias-externas/2027-01-02-spellanalytics/`).
Nenhuma carta foi trocada, nenhum Bracket mudou e **o simulador não foi alterado** (só lido e embrulhado por ganchos num módulo carregado à parte, com prova de que os ganchos não mudam o jogo).

## Veredito

1. **Desenvolvimento de terreno e mulligan: o simulador e o site concordam.** Terrenos em campo no T3/T5/T8 (simulador padrão 2,91 / 4,46 / 6,37; resiliência 2,91 / 4,44 / 6,16; site, média de 4 rodadas, 2,90 / 4,50 / 6,15), "todos os terrenos jogados até aqui" no T5 (63,3% / 61,7% / site 63,3%), turno sem terreno até o T4 (20,4% / 20,9% / site 19,8%, faixa 18–24) e land screw (13,7% / 14,2% / site 12,8%, faixa 12–14).
2. **Cor: o simulador é cego a cor (exceto na Mythos of Snapdax) e o site mostra que cor pesa neste deck.** Em 49–52% das partidas do site faltou uma cor até o T5 e o site diz que o branco está "short by 3" (15 fontes de terreno, precisaria de 18). No simulador, só pela contagem do diagnóstico (piso otimista), **51,4% das partidas conjuram o comandante numa hora em que R, W e B não estavam todas nas fontes**.
3. **Eficiência e velocidade do comandante: o simulador é bem mais rápido que o site.** Comandante conjurado até o T3: 93,4% (padrão) / 88,6% (resiliência) contra 62,3% do site (faixa 60–64); mana gasta nos turnos 2 a 6 sobre a disponível: 94,1% / 92,0% contra 82,4% do site (faixa 82–83). A diferença de cor explica pelo menos parte: o contrafactual "mana ≥ 3 e R+W+B presentes" dá 47,8% até o T3 e 70,4% até o T4, e o site (62% / 77%) cai entre o simulador e esse contrafactual (ver limites: os dois lados são cotas com vieses de sinais opostos).
4. **Taxa de vitória: não é comparável e o site varia entre rodadas.** O site dá 17% / 17% / 23% / 15% / 19% de vitórias (87 / 87 / 116 / 77 / 95 de 500; média 18,5%, desvio entre rodadas 2,9 pontos contra 1,7 esperado só por sorteio de 500 partidas). O simulador é goldfish sem oponente de verdade e não mede vitória contra precons.
5. **O impacto por carta do site é ruído neste deck.** Correlação de Spearman entre rodadas de 0,25 a 0,43 (40 cartas em comum), 27 de 40 cartas trocam de sinal entre as 4 rodadas, amplitude média de 11,2 pontos contra uma banda de ±10,4 por rodada. Nenhum corte ou inclusão se apoia nessa tabela.

Nada disso decide troca de carta; é evidência de apoio (Regra #5): o simulador e o site medem coisas diferentes (goldfish solo contra mesa de 4 com precons).

## Como foi gerado

### Site (spellanalytics.com)
- 5 testes de 500 partidas (mesa de 4: você + 3 precons sorteados entre 25; 40 de vida; máximo 40 turnos) da **mesma lista**, rodados em navegador headless (Playwright/Chromium) em 2027-01-02, em sequência. Lista enviada: `orquestracao/site_playwright/vihaan_import_plain.txt` (comandante + 93 linhas = 100 cartas; só nomes públicos de carta; nada pessoal foi enviado).
- Rodada `b` = `run500b.js`; rodadas `c`, `d1`, `d2`, `d3` = `run500c.js` (o `run_more.sh` lançou `d1`–`d3` em sequência). `run500c.js` importa a lista, espera o teste terminar (texto "Testing" some e o tamanho do texto estabiliza), e salva: cabeçalho e barras (`c0`), tabela de impacto por carta (`c1`), "needs" (`c3`), relatório "Mana and cards" (`c4`), recomendações (`c5`), HTML da página e `localStorage`. **A rodada `b` só tem o texto da página inteira (`r500_text.txt`), sem o relatório de mana** (o script `run500b.js` não o abria). O passo "details" (vitórias por turno) deu timeout nas 4 rodadas com `run500c.js` e **não foi capturado**.
- O usuário rodou o Vihaan no navegador dele; pelo funcionamento do site (o motor roda no navegador; `calibration.json` do site estava vazio em 2027-01-02) **esses resultados ficam só no navegador dele e não tenho acesso**. Fica o convite para ele mandar o texto ou uma foto da tela para entrar na comparação.
- Capturas de tela (PNG, ~10 MB por rodada) **não foram arquivadas**: todas as tabelas saem dos `.txt` comprimidos.

### Simulador
- `vihaan_goldfish_v1.py` vivo (sha256 `44f0c91f441550f6…`, `resumos/sha256_simuladores.txt`; último commit que o tocou `21e0315`, *"WIP: política do terreno do T1 … (NÃO validados)"*). Como o arquivo vivo tem a política de terreno do T1 (Regra 23) ligada por padrão **sem validação**, rodei as duas variantes: `atual` (arquivo vivo) e `pre_wip` (o arquivo do commit `21e0315^`, cópia em `codigo/`). A chave desligada do arquivo vivo é **bit a bit** igual ao `pre_wip` (0 de 5.000 partidas diferentes nos dois modos; `resumos/bitident_t1_pre_wip.txt`), e a política ligada muda 2,8% das partidas; no comparativo ela move só o comandante até o T3 (+0,59 ±0,15 pontos; `resumos/pareado_std.txt`, `pareado_resil.txt`). **Nenhuma conclusão deste arquivo depende dela.**
- N = 10.000 por lote, sementes 6.000.000 + i (as mesmas de `run_batch`), 12 turnos (a partida para quando o Revel in Riches vence), dois modos: `std` (`simulate_one`) e `resil` (`simulate_one_with_interaction`, 3 oponentes simulados que embaralham contramágica, wipe, ataque e remoção). `orquestracao/comparar_site.py` reproduz o laço de `simulate_one*` e embrulha `main_phase` e `cast_card` para medir mana disponível/gasta, terreno jogado, comandante em campo e, a cada conjuração, se `pips_ok(color_sources(state), pips)` fecharia (pips lidos do `mana_cost` do `scryfall-cache/oracle-cache.json`).
- O diagnóstico de cor **só conta**; não muda o jogo. Provas: `bitident_harness.py` (0 de 3.000 partidas diferentes entre o harness e o arquivo limpo, padrão e resiliência, `atual` e `pre_wip`); `controle_cor.py` (6 estados montados à mão, incluindo "Command Tower + 2 Plains" que tem de falhar por a fonte pagar um pip só; todos como esperado); determinismo (3 `PYTHONHASHSEED` × 2.000 sementes, resiliência: hash igual, `resumos/determinismo.txt`).

## Tabela de comparação

Site = média das **4 rodadas com relatório** (`c`, `d1`, `d2`, `d3`), faixa entre parênteses; as barras e a taxa de vitória têm as 5 rodadas. Simulador = `atual`, N = 10.000. "s" = padrão, "r" = resiliência.

| Medida | Site | Sim s | Sim r | Leitura |
|---|---|---|---|---|
| Terrenos em campo T3 / T5 / T8 | 2,90 / 4,50 / 6,15 | 2,91 / 4,46 / 6,37 | 2,91 / 4,44 / 6,16 | bate |
| Terrenos em campo + mão T5 | 5,00 (4,9–5,1) | 5,08 | 5,00 | bate |
| Todos os terrenos jogados até T4 / T6 / T8 | 80,5% / 45,8% / 22,0% | 79,7% / 48,2% / 25,9% | 79,1% / 44,6% / 19,4% | bate (s um pouco acima no T8) |
| Sem terreno pra jogar até o T4 | 19,8% (18–24) | 20,4% | 20,9% | bate |
| Land screw (2+ dos 5 primeiros) | 12,8% (12–14) | 13,7% | 14,2% | bate |
| Flood (T5–T8: 2+ terrenos na mão e 3+ mana sem uso) | 3,3% (3–4) | 6,6% | 4,1% | depende de definição (ver limites) |
| Partidas com mulligan | 47,8% (46–49) | 43,8% | 43,8% | sim ~4 pontos abaixo |
| Mulligans por partida | 0,85 (0,83–0,87) | 0,63 | 0,63 | sim abaixo |
| Consistência (barra) | 66,2% (64–68; 5 rodadas) | 67,6% | 69,2% | perto, mas por definições e erros diferentes |
| Mana gasta T2 / T3 / T4 / T5 / T6 | 1,00 / 2,82 / 3,40 / 4,45 / 5,53 | 1,36 / 2,98 / 3,61 / 5,12 / 6,33 | 1,36 / 2,98 / 3,58 / 4,89 / 5,77 | sim gasta mais, e a folga cresce com o turno |
| Eficiência (mana gasta / disponível, T2–T6) | 82,4% (82–83; 5 rodadas) | 94,1% | 92,0% | **diferença grande** |
| Comandante conjurado até T3 / T4 / T5 / T6 | 62,3 / 76,8 / 85,8 / 91,0% | 93,4 / 96,4 / 97,7 / 98,5% | 88,6 / 91,9 / 95,9 / 97,5% | **diferença grande** |
| Turno médio da 1ª conjuração do comandante | 3,82 (3,8–3,9) | 3,07 | 3,20 | sim ~0,75 turno antes |
| Contrafactual com cor (mana ≥ 3 e R+W+B) até T3 / T4 / T5 / T6 | n/d | 47,8 / 70,4 / 85,5 / 92,1% | 47,8 / 70,2 / 84,7 / 91,3% | cota (ver limites); site fica entre o sim e ela até o T4 |
| Conjurações de magia com cor inviável | n/d | 4,55% | 6,52% | piso otimista; só diagnóstico |
| Partidas com o comandante conjurado com R+W+B não todas nas fontes | n/d | 51,4% | 51,5% | idem |
| Cor faltando até o T5 (alguma) | 50,3% (49–52) | n/d | n/d | sim não mede a falta de cor |
| Interação (respostas por partida) | 1,0 (0,9–1,1; barra, partida toda) | 1,01 até o T8 (2,29 em 12 turnos) | 0,82 até o T8 (1,46 em 12 turnos) | bate até o T8 (lista de respostas é minha, ver limites) |
| Revel in Riches (10+ Treasures) | 0 a 8 partidas em 500 por rodada (média 4,4, 0,9%) | 14,9% até o T12 | 2,6% até o T12 | goldfish solo não sofre remoção nem a mesa |
| Taxa de vitória | 18,5% (15–23) | n/d | n/d | não comparável |

Por turno e por rodada, e as quatro tabelas de cor/mana do site: `resumos/site_extrai.txt`. Tabela inteira do simulador (com IC95%): `resumos/sim_resumo_atual.txt`. `pre_wip`: `resumos/sim_resumo_pre_wip.txt`.

## O que a comparação diz sobre o simulador (candidato a correção, NÃO aplicada)

O simulador ignora cor ao conjurar (comentário do próprio arquivo, linha 451: *"o resto do simulador ignora cor de mana"*; só a Mythos of Snapdax checa). É uma convenção do motor, não um limite da carta (Regra #5): **é candidato a FIX do simulador** (exigir `pips_ok(color_sources(state), pips)` em toda conjuração, com o mesmo `color_sources` que já existe), e exige a bateria da Regra #10 (chave, bit-identidade, regressão, A/B pareado, teste dirigido, determinismo). Não fiz sem o go-ahead do usuário. Enquanto isso, **qualquer número do simulador que dependa de o comandante entrar cedo (cortes, trocas, A/B) é um teto, não um valor central**: no site, o comandante entra até o T3 em 62% das partidas, não em 93%.

## Limites e o que NÃO foi verificado (Regra #7)

- **Definições do site não confirmadas.** As linhas "Mana you could spend", "Mana spent", "Spells it pays for" e "Every land drop so far" foram lidas do relatório "Mana and cards" (texto em `dados/site/*/c4_mana_table.txt.xz`); a definição exata no código do site não foi achada nos 50 arquivos JS baixados (`goldfish.js` de 4,6 MB inclusive). Meu `avail_tot` = `total_mana(state)` no início da 1ª fase principal (terrenos + rochas + Treasures + piscina), meu `spent` = `mana_spent_this_turn` no fim do turno: é minha leitura da correspondência. A tabela "typical game" com medianas (rodada `b`) **não foi usada**.
- **Flood** do simulador usa "mana total sem uso" com Treasure; com só terreno + rocha dá 5,1% (s) / 3,3% (r). **Consistência** do simulador usa `mulligans ≤ 1` (meu entendimento de "no máximo um mulligan, o primeiro é grátis"). A barra de **Mana base** do site ("turnos 1 a 5 sem magia esperando cor ou terreno virado") **não tem análogo** no simulador: a fração de partidas sem nenhuma conjuração de cor inviável até o T5 (41,1% s / 40,9% r) mede outra coisa (só as magias que o simulador de fato conjurou, sem terreno virado), então a proximidade com os 45,8% do site não valida nada.
- **Contrafactual de cor é uma cota, com dois vieses opostos**: (a) exige mana ≥ 3 e cor no **início** da fase principal, sem contar rocha ou ramp conjurada no mesmo turno antes do comandante (subestima a viabilidade); (b) `color_sources` é otimista (Treasure e Arcane Signet como qualquer cor, mana já gasta no turno não é descontada; superestima). O sinal do viés líquido **não foi medido**. Ler como "o site não contradiz a hipótese de cor", não como medida.
- **Lista de respostas da interação é minha**: as 7 remoções/wipes do simulador (Path to Exile, Shoot the Sheriff, Council's Judgment, Deadly Derision, Requisition Raid, Blasphemous Act, Mythos of Snapdax) + Teferi's Protection; a Boros Charm fica à parte (0,41 / 0,27 por partida). Não sei exatamente o que o site conta como "resposta".
- **Remoção do comandante** (site: 60–65% das partidas, 0,96–1,07 vezes por partida, "salvo por resposta sua" 3–4%) **não foi medida no simulador** (o modo de resiliência tem remoção e contramágica do oponente, mas não gravei isso neste harness).
- **Fontes de terreno por cor:** o script (`fontes_cor.py`, lendo o oráculo no cache) e a tabela `LAND_COLORS` do simulador dão W 14 / B 21 / R 17; o site mostra W 15 / B 22 / R 18 nas 4 rodadas. **+1 em cada cor, causa não identificada** (não testei qual terreno o site conta a mais).
- **Variabilidade do site:** 5 rodadas da mesma lista. As barras variam de 43–50% (Mana base), 64–68% (Consistência), 82–83% (Eficiência), 34–41% (Condições de vitória); a taxa de vitória de 15% a 23%. Cada rodada sorteia mesa e sementes diferentes; **não sei se a semente é controlável** (`calibration.json` do site estava vazio no dia). Uma única rodada do usuário cai provavelmente nessas faixas.
- **Tabela de impacto por carta:** as 4 rodadas com a tabela completa têm 58, 63, 66 e 60 cartas listadas; as 40 em comum foram comparadas. O site só lista cartas com 30+ partidas vistas e 30+ não vistas.
- **Não feito:** o Commander Spellbook não foi refeito (sem troca de carta); as recomendações do site (mais fontes vermelhas, "testar a contagem de terrenos", 4 cartas que fecham combo, 5 cartas que os bots jogam em parte ou nada) **não foram testadas** e nenhuma delas foi avaliada pela Regra #4; o sample de 10 minutos "Test these 8 with the bots" do site **não foi rodado**. As seis cartas citadas pelo site que não estavam no `scryfall-cache` (Bloodsoaked Champion, Oathsworn Vampire, Cauldron Familiar, Howlsquad Heavy, Nim Devourer, Dead Before Sunrise) tiveram o oráculo gravado no cache (Regra 15), sem análise.
- **Simulador:** nenhuma das classes sistêmicas da Regra #10 foi reexecutada (não houve alteração); o `audit_*` não foi rodado; o determinismo foi checado só no harness (3 hashes × 2.000 sementes, resiliência) e não no `det_check.sh` completo.
- **Comparação estrutural:** goldfish solo (o simulador) contra mesa de 4 com precons (o site); bots diferentes, regra de mulligan diferente (site 0,85 mulligan por partida, simulador 0,63) e sem a rede de decisões do usuário. Taxa de vitória e "vida perdida pela mesa" não têm análogo no simulador (o dreno é proxy).

## Mapa de arquivos

| Arquivo | O que é | Código/commit | Status | Tabela que usa |
|---|---|---|---|---|
| `dados/site/{b,c,d1,d2,d3}/*.xz` | texto da página, HTML e `localStorage` de cada rodada do site (xz -9) | `orquestracao/site_playwright/` | usado | `resumos/site_extrai.txt` |
| `dados/sim/sim_{atual,pre_wip}_{std,resil}.json.xz` | por partida e por turno: mulligans, terrenos, mana, comandante, cor, respostas (10.000 partidas × 12 turnos) | `orquestracao/comparar_site.py`; simulador `44f0c91f…` (atual) e `9ba28828…` (pre_wip) | usado | `resumos/sim_resumo_*.txt`, `pareado_*.txt`, `extra_cmd.txt` |
| `codigo/vihaan_goldfish_v1_ANTES_21e0315.py` | cópia do simulador em `21e0315^` (sem a política do T1) | `git show 21e0315^:vihaan-goldwaker-mardu/vihaan_goldfish_v1.py` | usado | variante `pre_wip` |
| `resumos/` | saída de cada script (ver abaixo), sha256 dos simuladores, bit-identidade, determinismo | | usado | |
| `orquestracao/` | scripts de extração, simulação, verificação e os do site | | usado | |
| `SHA256SUMS`, `descomprimir.sh` | integridade e descompressão | | | |

Nada foi marcado como superado ou inválido nesta rodada.

## Comandos que reproduzem cada tabela

```
bash descomprimir.sh /tmp/x                                    # layout site/<rodada>/ e sim/*.json.xz
python3 -I orquestracao/extrai_site.py /tmp/x/site             # resumos/site_extrai.txt
python3 -I orquestracao/resumir.py /tmp/x/sim/sim_atual_std.json.xz /tmp/x/sim/sim_atual_resil.json.xz      # resumos/sim_resumo_atual.txt
python3 -I orquestracao/resumir.py /tmp/x/sim/sim_pre_wip_std.json.xz /tmp/x/sim/sim_pre_wip_resil.json.xz  # resumos/sim_resumo_pre_wip.txt
python3 -I orquestracao/pareado.py /tmp/x/sim/sim_pre_wip_std.json.xz /tmp/x/sim/sim_atual_std.json.xz      # resumos/pareado_std.txt (idem resil)
python3 -I orquestracao/extra_cmd.py /tmp/x/sim/sim_atual_std.json.xz /tmp/x/sim/sim_atual_resil.json.xz    # resumos/extra_cmd.txt
python3 -I orquestracao/fontes_cor.py                          # resumos/fontes_cor.txt
python3 -I orquestracao/controle_cor.py                        # resumos/controle_cor.txt
bash orquestracao/rodar_sim.sh <pasta>                         # re-simula os 4 lotes (~1 min) -> sim_*.json.xz
python3 -I orquestracao/bitident_t1.py 5000                    # resumos/bitident_t1_pre_wip.txt
python3 -I orquestracao/bitident_harness.py atual 3000 12      # resumos/bitident_harness.txt (idem pre_wip)
bash orquestracao/verificar_reproducao.sh --sim                # sha256sum -c, xz -t, cmp das tabelas, re-simulação
```

## Verificação de reprodutibilidade (Regra #8, item 6)

`orquestracao/verificar_reproducao.sh --sim` (saída em `resumos/verificacao_reproducao_1.txt`): **52 conferências ok, 0 falhas**, a saber: `sha256sum -c SHA256SUMS`; `xz -t` nos 39 brutos `.xz` (35 do site e 4 do simulador); **`cmp` byte a byte das 8 tabelas regeradas dos brutos** (`site_extrai`, `sim_resumo_atual`, `sim_resumo_pre_wip`, `pareado_std`, `pareado_resil`, `extra_cmd`, `fontes_cor`, `controle_cor`); e a **re-simulação dos 4 lotes de 10.000 partidas** com o arquivo vivo, igual ao bruto arquivado (hash do JSON sem `segundos` e sem o caminho do simulador). Tempo: 40 s.

- **Controle negativo** (`verificar_reproducao.sh` numa cópia com um `.xz` truncado e uma tabela adulterada): 5 falhas, como tinha de dar (`sha256sum -c`, `xz -t`, `cmp pareado_std`; `fontes_cor` e `controle_cor` também falham na cópia só porque esses dois scripts acham o deck por caminho relativo e a cópia estava fora do repositório; é artefato da cópia, não da verificação).
- **Não conferidos por `cmp`:** `bitident_t1_pre_wip.txt`, `bitident_harness.txt`, `determinismo.txt`, `sha256_simuladores.txt`, `commit_simulador.txt` e `log_sim.txt` (saídas de execuções que o verificador não repete), e as capturas de tela (não arquivadas). `SHA256SUMS` não cobre `resumos/verificacao_reproducao_*.txt` (são a saída do próprio verificador).
- **Segunda execução** (sem `--sim`, depois de a última edição deste arquivo): `resumos/verificacao_reproducao_2.txt`, 48 conferências ok, 0 falhas (as 4 re-simulações só na primeira).
- **Conferido antes de commitar:** o texto deste arquivo foi relido contra `resumos/` número a número; uma linha foi corrigida (Revel in Riches do site: média de 4,4 partidas em 500, 0,9%, e não 1,1%).

