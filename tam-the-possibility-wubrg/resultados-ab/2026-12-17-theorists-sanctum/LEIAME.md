# Tam, the Possibility — Theorist's Sanctum como candidata à lista (2026-12-17/18)

**Estado: FECHADA em 2026-12-18.** Pedido do usuário (2026-12-17): *"E a adição de Theorist's Sanctum ao deck da Tam?"*. **Nenhuma carta foi trocada e nenhum Bracket mudou** (decisão dele); o usuário também não nomeou a carta que sairia, então os 8 slots testados são escolha MINHA (declarada abaixo). Medição, não alteração da `lista.md`.

## Veredito (verdade primeiro)

**A Theorist's Sanctum não melhora a lista da Tam em nenhum dos 8 slots medidos; o melhor que ela faz é ficar perto do neutro.** Com N = 10.000 pareado (padrão e resiliência) e N = 2.000 (também o perfil `playtester`):

- **Custo por magnitude** (modo padrão, comandante até o T2, base 17,85%): Starting Town **−1,25**, Command Tower (controle de corte) −1,00, Great Hall −0,65, Plaza of Heroes −0,63, Flooded Grove −0,34, Exotic Orchard −0,28, Leyline Immersion (37º terreno) −0,22, Baxter Building −0,19 pontos. O 1º planeswalker até o T4 (base 63,96%) segue a mesma ordem (de −0,08 n.s. na Leyline a −1,09 no controle).
- **O slot mais barato é o 37º terreno (no lugar da Leyline Immersion):** 1º PW até T4 −0,08 ±0,32 (n.s.), PWs no T6 −0,001 (n.s.), comandante até T3 **+0,54 ±0,22** e até T2 −0,22 ±0,17; saldo de indicadores significativos +0 (1 melhora, 1 piora) em padrão e −1 (1 melhora, 2 pioras) em resiliência (partida perdida +0,14 ±0,13). **Esse resultado é "+1 terreno −1 aura", não "a Sanctum ≈ um terreno qualquer": não há controle de um terreno comum no 37º slot**, então não separa o valor da Sanctum do valor do 37º terreno. Fica declarado como NÃO coberto.
- **O Baxter Building e a Exotic Orchard** (a leitura provisória de N = 2.000 dizia "neutra" nesses dois slots) **têm custos pequenos mas significativos com N = 10.000**: Baxter −0,19 (comandante T2), −0,36 (1º PW T4), −0,43 (1º ultimate T8), 9 de 11 indicadores piores e 1 melhor (o comandante até o T3, +0,35); Exotic Orchard −0,28 / −0,46 / −0,31, 8 piores e 0 melhores (padrão). **A leitura provisória do N = 2.000 foi corrigida por este N = 10.000.**
- **O texto da carta (`behold` / `Empower Jace 2`) vale ≈ 0 num goldfish de 12 turnos:** as 4 sensibilidades no slot do Baxter ficam a ≤ 0,12 ponto percentual (e ≤ 0,007 planeswalker por partida) do `baxter` completo em todos os indicadores, nos dois modos (`resumos/sensibilidades_vs_baxter_N10000.txt`; cada uma foi medida contra a base, e a diferença direta contra o `baxter` não tem IC próprio nesta pasta). A Sanctum entra em campo em 25,9% (padrão) / 25,0% (resiliência) das partidas, **virada em 57% (padrão) e 72% (resiliência) das entradas** (a lista não tem carta de Jace para "behold"; só a ficha de Jace em campo serve), e a ativação de `Empower Jace 2` acontece em 34% / 44% das partidas em que ela entrou.
- **Leitura por magnitude, não por contagem de asteriscos:** a contagem de indicadores "significativos" cresce com N e não separa um efeito de 0,2 ponto de um de 1,2 ponto (Baxter e o controle de corte têm saldos parecidos, −8 e −8, com magnitudes de −0,19 e −1,00 no comandante até o T2).
- **Mercado (sinal, não prova; Regra #5):** EDHREC (11.413 decks do Tam, 2026-12-17): Theorist's Sanctum 20,8% (sinergia +0,19) contra Karn's Bastion 44,7% (+0,41), Command Tower 91,3%, Exotic Orchard 71,1%, Plaza 26,8%, Great Hall 16,6%. **A Karn's Bastion (que serve às 9 cartas de proliferate) não foi modelada**, então não há comparação direta Sanctum × Bastion.
- **Game Changers/Bracket:** a Sanctum **não é Game Changer** (`game-changers/LISTA-VIGENTE.md`, 59 cartas); a troca não muda a contagem de Game Changers nem o Bracket declarado.

## A carta (oráculo e rulings lidos ANTES do código)

Theorist's Sanctum, Reality Fractured #191, rara, `Land — Island`, MV 0, legal em Commander: *"({T}: Add {U}.) As this land enters, you may behold a Jace. If you don't, this land enters tapped. (To behold a Jace, choose a Jace you control or reveal a Jace card from your hand.) {2}{U}, {T}: Empower Jace 2."* CR 701.4a (behold) e 701.71a (empower Jace) lidas em `rules-cache/comprehensive-rules.txt`. As 4 rulings (todas de 2026-08-21) e a conferência cláusula a cláusula estão no `checklist-oraculo.md` do Tam (seção da rodada de 2026-12-17). Contexto da lista (`resumos/curva_e_mana_sanctum.txt`, `enumera_condicoes_sanctum.txt`): 36 terrenos e 63 não terrenos (MV médio 3,81); **nenhuma carta da lista tem o subtipo Jace**; 8 "Way of the…", Sanctum Lurker e Overwrite the Multiverse criam/empoderam a ficha; 7 terrenos têm o tipo Island (8 com a Sanctum) e a Misty Rainforest passa de 12 para 13 alvos. A chance de ver a carta numa partida é de 9,1% até o T2 e 19,2% até o T12 (hipergeométrica, 1 cópia em 99, sem mulligan).

## Tabelas (todas geradas dos brutos arquivados; nenhum número foi digitado à mão)

**Como ler:** cada linha é "a Sanctum no lugar da carta X, na mesma posição da lista, mesma semente"; valor = diferença pareada (variante − base) em pontos percentuais (taxas) ou por partida (contagens); `*` = |dif| > IC95% (1,96·dp(dif)/√N), **sem correção para comparações múltiplas**. "Modo padrão" = goldfish sem oponente; "resiliência" = 3 oponentes simulados (os oponentes só passam a me alvejar a partir do T3, `OPP_TARGET_FROM_TURN = 3`, por isso comandante até T2/T3 e mana no T3 são **idênticos** nos dois modos: eles só diferem do T4 em diante).

### Indicadores-chave, N = 10.000 (`resumos/tabela_chave_N10000.md`, gerada por `orquestracao/saldo_indicadores.py`)

**Modo padrao, N = 10.000: diferença pareada (variante − base) nos 5 indicadores-chave; `*` = |dif| > IC95%**

| a Sanctum no lugar de | comandante ate T2 | comandante ate T3 | 1o PW ate T4 | PWs no T6 | mesa limpa ate T8 |
|---|---|---|---|---|---|
| (base: valor absoluto) | 17.850 | 90.030 | 63.960 | 3.244 | 17.090 |
| Baxter Building | -0.190±0.105* | +0.350±0.201* | -0.360±0.225* | -0.011±0.007* | -0.330±0.221* |
| Great Hall of the Citadel | -0.650±0.169* | -0.480±0.149* | -0.740±0.207* | -0.023±0.007* | -0.310±0.210* |
| Starting Town | -1.250±0.218* | -0.630±0.158* | -0.810±0.250* | -0.026±0.008* | -0.420±0.246* |
| Exotic Orchard | -0.280±0.117* | -0.270±0.195* | -0.460±0.230* | -0.020±0.006* | -0.420±0.243* |
| Plaza of Heroes | -0.630±0.169* | -0.620±0.156* | -0.680±0.212* | -0.025±0.007* | -0.300±0.198* |
| Flooded Grove | -0.340±0.159* | -0.430±0.142* | -0.350±0.206* | -0.005±0.006 | -0.110±0.199 |
| Leyline Immersion (37º terreno) | -0.220±0.173* | +0.540±0.220* | -0.080±0.320 | -0.001±0.011 | -0.250±0.298 |
| Command Tower (controle de corte) | -1.000±0.195* | -0.500±0.146* | -1.090±0.254* | -0.039±0.008* | -0.580±0.267* |

**Modo resiliencia, N = 10.000: diferença pareada (variante − base) nos 5 indicadores-chave; `*` = |dif| > IC95%**

| a Sanctum no lugar de | comandante ate T2 | comandante ate T3 | 1o PW ate T4 | PWs no T6 | mesa limpa ate T8 |
|---|---|---|---|---|---|
| (base: valor absoluto) | 17.850 | 90.030 | 52.050 | 1.677 | 0.530 |
| Baxter Building | -0.190±0.105* | +0.350±0.201* | -0.320±0.220* | -0.002±0.006 | -0.010±0.044 |
| Great Hall of the Citadel | -0.650±0.169* | -0.480±0.149* | -0.550±0.215* | -0.013±0.007* | -0.080±0.068* |
| Starting Town | -1.250±0.218* | -0.630±0.158* | -0.830±0.265* | -0.015±0.008* | -0.060±0.068 |
| Exotic Orchard | -0.280±0.117* | -0.270±0.195* | -0.380±0.238* | -0.011±0.007* | -0.030±0.052 |
| Plaza of Heroes | -0.630±0.169* | -0.620±0.156* | -0.510±0.226* | -0.012±0.006* | -0.060±0.062 |
| Flooded Grove | -0.340±0.159* | -0.430±0.142* | -0.200±0.211 | -0.006±0.006 | -0.020±0.039 |
| Leyline Immersion (37º terreno) | -0.220±0.173* | +0.540±0.220* | +0.000±0.314 | +0.002±0.009 | -0.010±0.044 |
| Command Tower (controle de corte) | -1.000±0.195* | -0.500±0.146* | -0.940±0.259* | -0.016±0.008* | -0.060±0.073 |

### Saldo de indicadores significativos (melhora − piora, dos 11 da tabela completa; `resumos/saldo_indicadores.txt`)

```
== modo padrao, N=2000 (11 indicadores; significativo = |dif| > IC95%, sem correcao para multiplas comparacoes)
slot (a Sanctum no lugar de ...)              melhora  piora  saldo
Baxter Building                                     0      2     -2
Great Hall of the Citadel                           0      7     -7
Starting Town                                       1      5     -4
Exotic Orchard                                      0      4     -4
Plaza of Heroes                                     0      9     -9
Flooded Grove                                       0      6     -6
Leyline Immersion (37º terreno)                     0      0     +0
Command Tower (controle de corte)                   0      8     -8

== modo resiliencia, N=2000 (11 indicadores; significativo = |dif| > IC95%, sem correcao para multiplas comparacoes)
slot (a Sanctum no lugar de ...)              melhora  piora  saldo
Baxter Building                                     1      2     -1
Great Hall of the Citadel                           1      5     -4
Starting Town                                       1      4     -3
Exotic Orchard                                      0      1     -1
Plaza of Heroes                                     0      8     -8
Flooded Grove                                       0      7     -7
Leyline Immersion (37º terreno)                     0      0     +0
Command Tower (controle de corte)                   0      7     -7

== modo playtester, N=2000 (11 indicadores; significativo = |dif| > IC95%, sem correcao para multiplas comparacoes)
slot (a Sanctum no lugar de ...)              melhora  piora  saldo
Baxter Building                                     0      2     -2
Great Hall of the Citadel                           0      6     -6
Starting Town                                       1      5     -4
Exotic Orchard                                      0      3     -3
Plaza of Heroes                                     0      9     -9
Flooded Grove                                       0      6     -6
Leyline Immersion (37º terreno)                     0      0     +0
Command Tower (controle de corte)                   0      7     -7

== modo padrao, N=10000 (11 indicadores; significativo = |dif| > IC95%, sem correcao para multiplas comparacoes)
slot (a Sanctum no lugar de ...)              melhora  piora  saldo
Baxter Building                                     1      9     -8
Great Hall of the Citadel                           0     10    -10
Starting Town                                       1      8     -7
Exotic Orchard                                      0      8     -8
Plaza of Heroes                                     0     10    -10
Flooded Grove                                       0      7     -7
Leyline Immersion (37º terreno)                     1      1     +0
Command Tower (controle de corte)                   1      9     -8

== modo resiliencia, N=10000 (11 indicadores; significativo = |dif| > IC95%, sem correcao para multiplas comparacoes)
slot (a Sanctum no lugar de ...)              melhora  piora  saldo
Baxter Building                                     1      6     -5
Great Hall of the Citadel                           0     10    -10
Starting Town                                       1      6     -5
Exotic Orchard                                      0      6     -6
Plaza of Heroes                                     0      7     -7
Flooded Grove                                       0      5     -5
Leyline Immersion (37º terreno)                     1      2     -1
Command Tower (controle de corte)                   1      6     -5
```

**Aviso de leitura:** os saldos de N = 10.000 são mais negativos que os de N = 2.000 só porque o IC encolhe com N (mais efeitos pequenos passam a ter asterisco); **não usar a contagem para ordenar os slots, usar as magnitudes** da tabela acima. Tabelas completas (11 indicadores, base e sensibilidades por modo): `resumos/tabela_leiame_N10000.md` (padrão e resiliência) e `resumos/tabela_leiame_N2000.md` (padrão, resiliência e `playtester`). No `playtester` (N = 2.000) o padrão é o mesmo: Command Tower −1,60 e Starting Town −1,50 pontos de comandante até o T2, Baxter −0,05 ±0,22 (n.s.), Leyline −0,05 ±0,43 (n.s.).

### Uso da Sanctum (`resumos/uso_sanctum_N10000.txt`, só os dois modos de N = 10.000; o `playtester` N = 2.000 está em `uso_sanctum_N2000.txt`)

| modo, variante `baxter` | partidas em que entrou | entrou virada | entrou desvirada | partidas com ≥ 1 `Empower Jace 2` | ativações |
|---|---|---|---|---|---|
| padrão | 2.589 (25,9%) | 1.468 | 1.124 | 890 | 1.560 |
| resiliência | 2.497 (25,0%) | 1.789 | 711 | 1.094 | 1.992 |

### As variantes de sensibilidade NÃO são vácuas (`resumos/variantes_diferem_jogo_N10000.txt`; Regra #10, item 4)

Em N = 10.000 padrão, `sem_behold` difere do `baxter` em 711 partidas (7,1%), `sem_empower` em 890 (8,9%), `ilha_virada_sem_texto` em 1.265 (12,7%) e `so_main2` em 686 (6,9%), **todas dentro das partidas em que a Sanctum entrou**. Em resiliência: 438 / 1.094 / 1.327 / 481. **Duas exceções, a mesma semente 3.007.702 (resiliência; `sem_behold` e `ilha_virada_sem_texto`)**: o jogo difere numa partida em que a Sanctum NÃO entrou em campo. Reexecutei a semente (`baxter` × `sem_behold`): no `baxter` a Sanctum fica na MÃO até o fim, no `sem_behold` ela nem foi comprada (fica na biblioteca com a Sanctum Lurker), ou seja, **as compras divergiram antes de qualquer entrada da carta**. A explicação provável é que a escolha de terreno do T1–T2 avalia a Sanctum na mão de forma diferente quando ela entra sempre virada (`land_enters_tapped`) e muda a jogada; **isso é hipótese, não foi demonstrado**, e afeta 1 partida em 10.000 por variante, sem efeito nas tabelas.

## Validação (todas as saídas arquivadas em `resumos/`)

| verificação | resultado | arquivo |
|---|---|---|
| Smoke (lista atual) | 99 cartas, 0 desconhecidas, 0 duplicadas, Sanctum fora da biblioteca; 200 partidas × 3 modos, 0 exceções (variante Sanctum: 40/41/51 de 200 partidas com a Sanctum em campo) | `smoke.txt` |
| Bit-identidade com a lista atual (Sanctum fora da biblioteca), N = 20.000 por modo, sementes 5.000.000+i, impressão digital do estado INTEIRO | **chaves desligadas × snapshot `3910548` e chaves ligadas × snapshot: BIT-IDÊNTICO nos 4 casos (padrão e resiliência, OFF e ON), 0 partidas diferentes** | `bitident_20000.txt` |
| Regressão, 20.000 × 3 modos × {lista atual, Sanctum no lugar do Baxter} × {chaves ligadas, desligadas} | **12 linhas, 0 exceções, 0 "carta acima do baralho", campos negativos `{}`** | `regressao_20000.txt` |
| Determinismo, 3 `PYTHONHASHSEED` × 1.500 sementes × 2 modos, lista atual e Sanctum no lugar do Baxter | **0 sementes divergentes em 4 de 4 linhas** (`campos: []`); simulador `ef836d2da7ad` | `determinismo_lista_atual.txt`, `determinismo_sanctum_no_lugar_do_baxter.txt` |
| Testes dirigidos | 17 novos (`testes/t_sanctum.py`, com controle de corte); suíte inteira do Tam **302 passam, 0 falham** | `testes_tam_todos_302.txt` |
| Varreduras de terreno da Regra #10 (`audit_tam_terrenos.py`) | 0 falhas na lista atual e na variante Sanctum | `audit_tam_terrenos_*.txt` |
| Variantes diferem entre si e do `baxter` | sim, N = 2.000 e N = 10.000 (acima) | `variantes_diferem_jogo_N*.txt` |
| Brutos do A/B | 39 (N = 2.000) + 26 (N = 10.000) arquivos `.json.xz`, `xz -t` ok, 1 sinal `.pronto_` cada; **0 `Traceback` em `logs/ab_10000.log`** | `dados/` |
| Reprodução das tabelas só dos brutos | `orquestracao/verificar_reproducao.sh`: ver o fim desta seção | — |

**Reprodução (`orquestracao/verificar_reproducao.sh`, 4 min 21 s, saída em `resumos/verificacao_reproducao.txt`): 148 conferências ok, 0 falhas** = 67 `xz -t` + 65 sinais `.pronto_` (132) e **16 tabelas refeitas só dos brutos e comparadas com `cmp`, todas IGUAL** (`ab_N2000_*` ×3, `ab_N10000_*` ×2, `resumo_compacto_N2000/N10000`, `tabela_leiame_N2000/N10000`, `uso_sanctum_N2000/N10000`, `variantes_diferem_jogo_N2000/N10000`, `saldo_indicadores`, `tabela_chave_N10000`, `sensibilidades_vs_baxter_N10000`). **Não foram refeitas** (saídas das execuções originais, só conferidas por `SHA256SUMS`): smoke, bit-identidade, regressão, determinismo, testes, varreduras de terreno, Spellbook, EDHREC, oráculo e rulings. A conferência do `SHA256SUMS` (`sha256sum -c`) foi feita DEPOIS de fechar este arquivo (ele contém este texto) e o resultado está em `orquestracao/logs/sha256_conferencia.txt`, que por isso fica fora do `SHA256SUMS`.

## Mapa arquivo → o que é → commit → status

| arquivo | o que é | commit | status |
|---|---|---|---|
| `tam_goldfish_v1.py` (raiz do deck) | simulador vivo, sha256 `ef836d2da7adfe1f…`; chaves `SANCTUM_BEHOLD`, `SANCTUM_EMPOWER`, `SANCTUM_EMPOWER_MAIN1` (padrão ligadas; desligadas = `3910548` bit a bit) | `41bae3c` | usado; **não editado durante os lotes nem a verificação** |
| `codigo/tam_goldfish_v1_ANTES.py` | snapshot do `HEAD` antes da rodada (sha256 `ade8685ea02da1fa…`), usado na bit-identidade | `41bae3c` | usado |
| `codigo/tam_cartas.json`, `codigo/tam_candidatas.json` | recortes do cache que o simulador lê (a Sanctum só em `tam_candidatas.json`, fora da biblioteca da lista atual) | `41bae3c` | usado |
| `dados/ab_N2000_s1000000_<modo>__<variante>.json.xz` (39) | bruto do A/B pareado N = 2.000 (sementes 1.000.000+i; padrão, resiliência, `playtester`; 13 variantes) | `41bae3c` | usado (tabelas de N = 2.000) |
| `dados/ab_N10000_s3000000_<modo>__<variante>.json.xz` (26) | bruto do A/B pareado N = 10.000 (sementes 3.000.000+i; padrão e resiliência; 13 variantes) | `d2b20a4` (6) e `5dfa133` (20) | usado (tabelas de N = 10.000) |
| `dados/edhrec_tam_commander_2026-12-17.json.xz`, `dados/spellbook_sanctum.json.xz` | resposta crua do EDHREC e do Commander Spellbook | `41bae3c` | usado |
| `resumos/*` | saídas de cada script (A/B, resumo compacto, uso, saldo, tabelas, validações, oráculo e rulings, EDHREC, Spellbook, curva e mana) | vários | usado |
| `orquestracao/ab_sanctum.py`, `abgen.py`, `config.json` | harness do A/B (13 variantes, 3 modos) e configuração (cada variante lista TODAS as chaves) | `41bae3c` | usado |
| `orquestracao/resumo_compacto.py`, `tabela_leiame.py`, `uso_sanctum.py`, `variantes_diferem_jogo.py`, `saldo_indicadores.py`, `sens_vs_baxter.py` | geram as tabelas só dos brutos | `41bae3c` (os 4 primeiros), `5dfa133` (`saldo_indicadores.py`), esta rodada (`sens_vs_baxter.py`) | usado |
| `orquestracao/valida_sanctum.py`, `enumera_condicoes_sanctum.py`, `curva_e_mana_sanctum.py`, `gera_tam_candidatas.py`, `csb_base.py`, `csb_sanctum.py` | validações, enumeração de condições por script, curva, Spellbook com controles | `41bae3c` | usado |
| `orquestracao/rodar_tudo.sh`, `rodar_determinismo.sh`, `espera_reg_e_det.sh` | lançadores originais | `41bae3c` (`rodar_tudo.sh`); os outros dois em `60a86d5`/`b673420` | usado em parte (ver orquestração) |
| `orquestracao/rodar_resto.sh`, `rodar_resto_pos_reinicio.sh` | continuações após o 1º reinício | `41bae3c` (`rodar_resto.sh`), `b673420` (`rodar_resto_pos_reinicio.sh`) | **SUPERADOS** (a regressão que valeu foi a refeita por `rodar_resto_pos_reinicio.sh`; o A/B foi cortado pelo 2º reinício) |
| `orquestracao/rodar_resto_pos_reinicio2.sh` | continuação após o 2º reinício | `03cc338` | **parcialmente superado** (só o determinismo dele vale; o A/B foi cortado pelo 3º reinício) |
| `orquestracao/rodar_resto_pos_reinicio3.sh` | retomada do A/B N = 10.000 após a pausa por limite de uso | `d2b20a4` | usado (fechou o N = 10.000) |
| `orquestracao/verificar_reproducao.sh` | refaz as tabelas dos brutos e compara com `cmp`; `xz -t`, sinais e `sha256sum -c` | esta rodada | usado |
| `orquestracao/logs/` | logs de cada etapa e `sinais.txt` | vários | registro |
| `SHA256SUMS`, `descomprimir.sh` | integridade e descompressão dos brutos | esta rodada | usado |

**Simulador sem edição entre commits:** o sha256 do `tam_goldfish_v1.py` vivo no fim da rodada é o mesmo (`ef836d2da7adfe1f…`) de todas as validações.

## O que NÃO foi coberto (Regra #7)

- **Karn's Bastion não foi modelada.** O EDHREC lista a Karn's Bastion em 44,7% dos decks do Tam (contra 20,8% da Theorist's Sanctum) e ela serve às 9 cartas de proliferate da lista, mas o usuário perguntou só da Sanctum e a lista atual não tem a Bastion: **não há comparação direta Sanctum × Bastion nesta pasta.** Seria outra rodada.
- **Slots:** a escolha dos 8 slots é minha (o usuário não nomeou carta para sair): 7 terrenos de utilidade/entrada condicional (Baxter Building, Great Hall of the Citadel, Starting Town, Exotic Orchard, Plaza of Heroes, Flooded Grove e a Command Tower como **controle de corte**, que se espera ruim) e a Leyline Immersion (aura de mana) cortada para a Sanctum virar o **37º terreno**. Os outros 28 terrenos e as demais cartas não-terreno **não foram medidos**.
- **Horizonte de 12 turnos de um goldfish solo:** o valor de longo prazo de uma ficha de Jace com mais lealdade (surveil/compra) só aparece até o T12; o simulador não tem estado de oponente, então o que depende dele (o que o Jace protege ou ataca) é 📊 estrutural.
- **A política de uso do `{2}{U},{T}: Empower Jace 2` é MINHA** (última ação do turno, só com mana que sobrou; também na fase principal 1). As quatro sensibilidades (`sem_behold`, `sem_empower`, `ilha_virada_sem_texto`, `so_main2`) medem o tamanho dela; **elas diferem do `baxter` em 2,9% a 13,6% das partidas** (`resumos/variantes_diferem_jogo_N2000.txt`), então não são vácuas, mas o efeito delas fica dentro do ruído.
- **Commander Spellbook não informa nada sobre a Sanctum:** a API reconhece o nome (104 nomes verificados, 0 não reconhecidos), mas devolve **zero variantes que contenham a carta** (`resumos/spellbook_variants_card_sanctum_vazio.json`); "0 combos novos" é, portanto, **não informativo** para cartas de FRA. Controles (`orquestracao/csb_sanctum.py`): positivo (trocar Sol Ring e Arcane Signet por Thassa's Oracle + Demonic Consultation: o combo aparece), de corte (trocar a Consultation por Mind Stone: o combo some) e de corte da lista (cortar The Chain Veil: 1 → 0 combos completos) passaram. A lista atual tem 1 combo completo (Chromatic Orrery + Tezzeret the Seeker + The Chain Veil) e 92 "quase"; **nenhuma das 8 trocas muda isso**.
- **Intervalo de confiança sem correção para comparações múltiplas:** são os 11 indicadores das tabelas (19 no resumo compacto) × 8 slots × 2 ou 3 modos; cerca de 1 em 20 asteriscos é esperado ao acaso. A leitura vale pelo PADRÃO (o mesmo slot ruim em vários indicadores e nos três modos), não por um asterisco isolado.
- **N = 10.000 só nos modos padrão e resiliência**; o `playtester` tem N = 2.000. O determinismo (`det_check.sh`) cobre só esses dois modos.
- **Sem controle de um terreno COMUM no 37º slot** (um básico ou terreno incolor no lugar da Leyline Immersion): o resultado "37º terreno ≈ neutro" mistura o valor da Sanctum com +1 terreno −1 aura de mana.
- **A divergência de 1 partida por variante fora das partidas em que a Sanctum entrou** (semente 3.007.702, resiliência) tem só uma hipótese (escolha de terreno que avalia a Sanctum na mão), **não demonstrada**.
- **A diferença DIRETA pareada de cada sensibilidade contra o `baxter` não foi calculada dos brutos** (só contra a base); `sens_vs_baxter.py` subtrai duas diferenças e não tem IC próprio.
- **A política de ativação, a escolha dos 8 slots e o perfil de oponente** são minhas; nenhum slot foi pedido pelo usuário.
- **Os outros 19 simuladores** não foram tocados; esta rodada altera só o do Tam.
- **Rulings:** as 4 rulings da Sanctum foram baixadas antes do código (18:44:59 contra 18:45:47 UTC, por data de arquivo); as das 8 Way of the…, da Overwrite the Multiverse e da Sanctum Lurker já estavam em `resultados-ab/2026-10-19-simulador-baseline/dados/rulings_deck.json` e **não foram relidas** nesta rodada.

## Como foi gerado

- **Simulador:** `tam-the-possibility-wubrg/tam_goldfish_v1.py` (arquivo vivo, sha256 `ef836d2da7adfe1f…`, commit `41bae3c`; **não editado** durante os lotes nem durante a verificação). Snapshot do `HEAD` antes da rodada (`3910548`, sha256 `ade8685ea02da1fa…`): `codigo/tam_goldfish_v1_ANTES.py`, usado na bit-identidade. `codigo/tam_cartas.json` (sha256 `7c1818852ae1e498…`) e `codigo/tam_candidatas.json` (a Sanctum; sha256 `0775bda3c3629ad1…`) são os recortes do cache que o simulador lê; a `lista.md` usada tem sha256 `eedece469a4cf26…` (`resumos/sha_antes.txt`).
- **Pareamento:** cada variante troca UMA carta da lista pela Sanctum **na mesma posição** (`SWAPS` + `SWAP_IN_PLACE`), **mesma semente nas duas pontas** (sementes 1.000.000+i com N = 2.000; 3.000.000+i com N = 10.000), 12 turnos. A base é a lista atual (36 terrenos, Sanctum fora). Diferença pareada (variante − base) com IC95% = 1,96·dp(dif)/√N, só indicadores **limitados** por partida (lista fixa `INDIC` em `orquestracao/resumo_compacto.py`, definida antes de ver o N = 10.000).
- **Três modos:** `padrao` = goldfish sem oponente; `resiliencia` = 3 oponentes simulados (wipe, remoção, ataque, descarte, contramágica); `playtester` = resiliência com o perfil de oponente calibrado nos 5 goldfish manuais do usuário (`OPP_PLAYTESTER`, `OPP_CARD_MIX`).
- **13 variantes** (`orquestracao/config.json`): `base`; 8 trocas (`baxter`, `great_hall`, `starting_town`, `exotic_orchard`, `plaza`, `flooded_grove`, `leyline_immersion_37`, `controle_command_tower`); 4 sensibilidades no slot do Baxter (`baxter__sem_behold`, `baxter__sem_empower`, `baxter__ilha_virada_sem_texto`, `baxter__so_main2`). **Cada variante lista as chaves todas** (as da Sanctum ligadas ou desligadas conforme o caso), para não herdar o padrão do arquivo (classe de variante vácua, Regra #10, item 4).
- **Orquestração e os 3 reinícios do contêiner (declarados):** `rodar_tudo.sh` (smoke → A/B N = 2.000 → bit-identidade → regressão → A/B N = 10.000) foi interrompido como lançador e continuado por `rodar_resto.sh`. **(1) 2026-12-17 21:13 UTC:** o contêiner reiniciou e derrubou a regressão de 20.000 iniciada às 19:54 (sem saída gravada) e as esperas; `rodar_resto_pos_reinicio.sh` refez a regressão do zero (fechou 22:04:21). **(2) 22:06–22:51 UTC (reinício registrado 22:52:14):** derrubou o determinismo e o A/B N = 10.000 em andamento; `rodar_resto_pos_reinicio2.sh` refez o determinismo (fechou 22:55:23; **é o determinismo publicado**) e iniciou o A/B N = 10.000, que a pausa seguinte cortou. **(3) ~23:15–23:33 UTC (pausa por limite de uso):** o A/B N = 10.000 parou com 6 dos 26 brutos prontos; `rodar_resto_pos_reinicio3.sh` retomou por arquivo de sinal (`.pronto_`, nunca `pgrep -f`) e fechou o grupo principal às 23:49:10 e o N = 10.000 inteiro às 00:01:20 de 2026-12-18. O A/B de N = 2.000 (19:22:50) e a bit-identidade (19:54:17) fecharam antes do 1º reinício e ficam como estão. Os scripts `rodar_resto.sh` e `rodar_resto_pos_reinicio.sh` ficam arquivados como SUPERADOS e `rodar_resto_pos_reinicio2.sh` como PARCIALMENTE superado (só o determinismo dele vale); os sinais estão em `orquestracao/logs/sinais.txt`.
- **Correção de harness (2026-12-17):** o filtro de `soma()` em `ab_sanctum.py` lia `first_sanctum_turn__nunca`, coluna que vale 0,0 em TODA partida (o atributo só existe quando a marca dispara) e por isso pegava as 2.000 sementes; o contador real é `m_sanctum_entered_*`. Por isso `resumo_compacto.py` usa `first_sanctum_turn__nunca` só para o tamanho e **a coluna `__nunca` não deve ser lida como taxa** (verificação vácua, Regra #10, item 4).
- **Tabelas do LEIAME:** `resumos/tabela_leiame_N<N>.md` é gerada por `orquestracao/tabela_leiame.py` só do `resumo_compacto_N<N>.txt` (que é só dos brutos); nenhum número abaixo foi digitado à mão.
- **Oráculo e rulings:** de `scryfall-cache/oracle-cache.json` e ao vivo em 2026-12-17 (`resumos/scryfall_card_theorists_sanctum.json`, `resumos/scryfall_rulings_theorists_sanctum.json`: 4 rulings, todas de 2026-08-21). CR 701.4a e 701.71a lidas em `rules-cache/comprehensive-rules.txt`. **Regra 15:** todo nome de carta citado nesta pasta foi conferido no cache.
- **EDHREC** (`dados/edhrec_tam_commander_2026-12-17.json.xz`; `resumos/edhrec_inclusao_2026-12-17.txt`): 11.413 decks do Tam; Theorist's Sanctum **20,8%** (synergy +0,19), Karn's Bastion 44,7%, Command Tower 91,3%, Exotic Orchard 71,1%, Plaza of Heroes 26,8%, Great Hall of the Citadel 16,6%; Baxter Building, Starting Town, Flooded Grove e Leyline Immersion **não listadas** (abaixo do corte de exibição da página). Sinal de mercado, não prova (Regra #5).

## Como reproduzir cada tabela

```
cd tam-the-possibility-wubrg/resultados-ab/2026-12-17-theorists-sanctum/orquestracao
python3 ab_sanctum.py sum 10000 3000000 padrao        # resumos/ab_N10000_padrao.txt (idem resiliencia; N=2000 seed 1000000 nos 3 modos)
python3 -I resumo_compacto.py 10000 3000000           # resumos/resumo_compacto_N10000.txt
python3 -I tabela_leiame.py 10000                     # resumos/tabela_leiame_N10000.md
python3 -I saldo_indicadores.py                       # resumos/saldo_indicadores.txt e resumos/tabela_chave_N10000.md
python3 -I uso_sanctum.py 10000 3000000               # resumos/uso_sanctum_N10000.txt
python3 -I variantes_diferem_jogo.py 10000 3000000    # resumos/variantes_diferem_jogo_N10000.txt
bash verificar_reproducao.sh                          # refaz tudo isso num diretório temporário e compara com cmp
```

Para refazer os BRUTOS (não só as tabelas): `python3 ab_sanctum.py run 10000 3000000 padrao principal` (e `resiliencia`, e o grupo `sensibilidade`); cada arquivo leva ~110 s com 4 núcleos livres (26 arquivos ≈ 48 min). `PYTHONHASHSEED=0` é fixado pelo próprio script.

## Lição de método

1. **O A/B de uma troca candidata é um achado de efeito pequeno; a contagem de asteriscos engana.** Com N = 2.000 a Sanctum parecia "neutra" no Baxter e na Exotic Orchard; com N = 10.000 os dois slots têm custo pequeno mas significativo. A leitura certa é por magnitude (a tabela-chave), e o veredito provisório foi **corrigido por dados mais pesados, não por um argumento novo**.
2. **Sem controle de um terreno comum no 37º slot, "o slot mais barato" não é "a Sanctum é aceitável".** O próximo passo, se o usuário quiser, é rodar esse controle (um básico ou um terreno incolor no 37º slot) e a Karn's Bastion no mesmo desenho.
3. **Três reinícios do contêiner em 6 horas:** guardar cada peça completa (commit) assim que fecha e usar relançadores retomáveis por sinal (`.pronto_`); nunca esperar com `pgrep -f`.
