# Tam, the Possibility — mais uma fonte de Empower Jace (2026-12-17 a 2026-12-21)

**Estado: FECHADA em 2026-12-21.** Pedido do usuário: *"Acho que mais uma forma de Empower Jace Vale a pena no deck, não?"* **Nenhuma carta foi trocada e nenhum Bracket mudou** (decisão dele). Ele não nomeou a carta que entraria nem a que sairia: as 24 candidatas, os 3 slots de corte (Teferi's Talent, Kiora of Salt and Sand, The Eternal Wanderer), o controle de corte (Birds of Paradise) e as 5 finalistas do N = 10.000 são **escolha MINHA**, declarada abaixo. Medição, não alteração da `lista.md`.

## Veredito (verdade primeiro)

**O simulador não mostra ganho mensurável de uma 11ª fonte de Empower Jace; a intuição de que "vale a pena" não fica provada nem refutada por ele.** Os desfechos que o goldfish mede em 12 turnos (comandante em campo, 1º planeswalker, 1ª ativação da Tam, mesa limpa) não melhoram com nenhuma das 5 finalistas, comparada a um corpo inerte no mesmo slot. O que o simulador vê é que cada candidata faz a ficha de Jace aparecer mais cedo e ativar mais, e isso não chega aos desfechos que ele mede. Dois limites obrigam a ler isso com cuidado: o `soma` (4 indicadores, agregação MINHA) mede **tempo**, não o valor do motor de Jace, e a calibração mostra que 8 de 10 das fontes que o usuário JÁ joga também dão negativo nele (seção "Calibração"). Confiança: **moderada a baixa**.

- **Candidata − corpo inerte no mesmo slot, média dos 3 slots, soma em pontos percentuais ±IC95%, N = 10.000 pareado** (`resumos/candidata_vs_inerte_N10000.md`; `*` = |dif| > IC95%, sem correção para comparações múltiplas):
  - **modo padrão:** Tam's Resistance **+0.49±0.47***, Rewrite Regrets **+0.19±0.20**, Avatar of Burgeoning Echoes **-0.92±0.34***, Way of the Mentor **-1.14±0.30***, Jace, Reality Sculptor **-1.47±0.30***;
  - **modo resiliência:** Tam's Resistance **+0.05±0.27**, Rewrite Regrets **+0.03±0.13**, Jace, Reality Sculptor **-0.01±0.18**, Way of the Mentor **-0.72±0.19***, Avatar of Burgeoning Echoes **-0.79±0.23***.
  - Leitura: **só a Tam's Resistance e a Rewrite Regrets ficam do lado do zero ou acima nos dois modos; nenhuma se distingue de forma robusta de uma carta morta.** A mais popular no EDHREC (Jace, Reality Sculptor, 36,2% dos 11.413 decks; Way of the Mentor 27,4%) é a pior no modo padrão.
- **O texto de Empower Jace em si vale pouco** (candidata completa − a mesma candidata sem a cláusula de Empower, slot S1, `resumos/valor_empower_N10000.md`): Tam's Resistance **+1.09±0.50*** (padrão) e **+0.44±0.31*** (resiliência); Way of the Mentor **+0.45±0.32*** e **+0.26±0.18***; Rewrite Regrets **+0.13±0.13** e **+0.08±0.11** (não significativo). A Tam's Resistance faz 0.441 eventos de Empower Jace por partida (modo padrão) com uma cláusula que vale ≈ 1 ponto da soma.
- **O que as cartas fazem de verdade (uso, não desfecho):** a ficha de Jace em campo até o T4 (base 26,82% no modo padrão) sobe, na candidata no slot S1 menos a base, em pontos percentuais, **+5.47±0.45*** com a Tam's Resistance, **+4.39±0.41*** com o Avatar, **+1.44±0.26*** com o Way of the Mentor, **+0.73±0.18*** com a Jace, Reality Sculptor e **+0.05±0.07** (nada) com a Rewrite Regrets (`resumos/tabela_candidatas_N10000_padrao.md`). **A Tam's Resistance e o Avatar são as únicas que movem a ficha de forma material.** Mover a ficha não move os desfechos: a Tam's Resistance põe a ficha em campo até o T4 em 5,4 pontos a mais de partidas e o comandante até o T3 cai 0,16 ±0,13* pontos (candidata − inerte, S1, modo padrão; `resumos/candidata_vs_inerte_N10000.md`). **Hipótese minha, não medida:** a carta custa o mana e o turno que o deck gastaria em outra jogada.
- **O X da Tam não sobe de forma material** (`resumos/x_da_tam_N10000.md`; hipótese MINHA sobre o motor do deck, não dita por ele: mais uma fonte de Empower Jace põe a ficha, que conta como mais um tipo de planeswalker no X da Tam, mais cedo e então rende mais proliferates). Candidata − inerte, média dos 3 slots, por partida: ativações da Tam de **-0.033±0.007** (Avatar) a **-0.005±0.005** (Rewrite) no modo padrão e de **-0.008±0.006** (Mentor) a **+0.033±0.008** (Tam's Resistance) na resiliência; soma dos X da Tam de **-0.139±0.045** (Avatar) a **+0.053±0.034** (Rewrite) no padrão e de **-0.045±0.029** (Jace, Reality Sculptor) a **+0.105±0.038** (Tam's Resistance) na resiliência; proliferates de **-0.252±0.129** (Avatar) a **+0.215±0.098** (Rewrite) no padrão e **+0.245±0.086** (Tam's Resistance) na resiliência. O maior efeito é de 3,3 ativações extras da Tam a cada 100 partidas (Tam's Resistance, resiliência); a base tem até 8 ativações numa partida. É métrica de USO sem teto e **foi escolhida DEPOIS de ver a soma** (post hoc), então vale como descrição, não como teste.
- **O método detecta uma troca ruim:** o controle de corte (candidata no lugar do Birds of Paradise, esperado ruim) dá **-4.96±0.64*** (inerte), **-6.22±0.70*** (Jace, Reality Sculptor), **-4.07±0.75*** (Tam's Resistance) e **-5.65±0.69*** (Avatar) no modo padrão (`resumos/tabela_candidatas_N10000_padrao.md`).
- **Os 3 slots de corte são fracos NESTA métrica:** o corpo inerte no lugar deles dá **+1.22±0.29***, **+2.20±0.41*** e **+1.84±0.51*** de soma (S1, S2, S3, modo padrão). Isso NÃO prova que Teferi's Talent, Kiora e The Eternal Wanderer sejam cortáveis (a soma não vê o valor de longo prazo deles, Regra #5); só diz que o slot não é onde o tempo se perde.
- **Chance de VER uma fonte:** com 10 fontes em 99 cartas a chance de ter ao menos uma na mão até o T8 é de 82,28%; a 11ª sobe isso em **3.71** pontos no T1 e **2.99** no T8 (hipergeométrica, `resumos/hipergeometrica.txt`, piso analítico sem mulligan).
- **Se mesmo assim o usuário quiser a 11ª fonte, a menos ruim é a Tam's Resistance** (`{1}{G/U}`, feitiço, contador +1/+1 e Empower Jace 4): soma positiva nos dois modos (+0.49 e +0.05, o 2º dentro do ruído), maior efeito sobre a ficha de Jace e o maior valor próprio medido da cláusula de Empower (+1.09 e +0.44; o Way of the Mentor também fica acima do ruído, +0.45 e +0.26). A Rewrite Regrets também fica ≥ 0 nos dois modos (+0.19 e +0.03), mas por ser quase inerte em 12 turnos (0.126 eventos de Empower por partida, contra 0.441 da Tam's Resistance), não por ajudar. **O slot e a decisão são dele.**
- **Spellbook (Regra #4, adendo):** a lista como está tem 1 combo completo (Chromatic Orrery + Tezzeret the Seeker + The Chain Veil) e 92 "quase". Rodei a lista com cada uma das 15 cartas citadas que o Spellbook pôde receber (as 14 implementadas e a Countersculpt) em cada um dos 3 slots e como 100ª carta: **0 combos completos somem, 0 aparecem e 0 "quase" novos em todas** (`resumos/spellbook_empower.txt`, 110 nomes, e `resumos/spellbook_empower2.txt`, 111 nomes; 0 nomes não reconhecidos; controle positivo Thassa's Oracle + Demonic Consultation apareceu, controle de corte da Consultation fez sumir, e cortar The Chain Veil levou os combos de 1 para 0). **Esse "0" tem um limite que eu não sei medir:** para 14 das 15 cartas a pergunta direta ao Spellbook ("há variante com esta carta?") volta **"NENHUMA variante"** (`resumos/spellbook_variantes_por_carta.txt` e `..._2.txt`); o nome é reconhecido, mas **não distingo "não existe combo" de "a base ainda não catalogou combos de uma coleção recente (FRA)"**. **Exceção:** o Avatar of Burgeoning Echoes tem **12 variantes**, todas Way of the Paradox (já na lista) + Heart of Kiran + Avatar + um bounce land (Simic Growth Chamber, Guildless Commons, Arid Archway, Dimir Aqueduct, Gruul Turf, Golgari Rot Farm, Selesnya Sanctuary, Izzet Boilerworks, Azorius Chancery, Boros Garrison, Rakdos Carnarium, Orzhov Basilica), produzindo "Infinite landfall triggers, Infinite lifegain, Infinite lifegain triggers, Infinite surveil". **Heart of Kiran e o bounce land não estão na lista:** o combo precisaria de 3 cartas que a lista não tem (o Avatar e mais 2), então não é combo da lista atual nem "quase", e **o simulador não o executa** (`resumos/spellbook_variantes_avatar_2026-12-21.txt`, bruto da API em `dados/spellbook_variantes_avatar_2026-12-21.json.xz`). Fica como informação, **não medido**; não li o passo a passo de cada variante (só os campos que a API devolve).
- **Game Changers/Bracket:** nenhuma das 24 candidatas é Game Changer (`game-changers/LISTA-VIGENTE.md`, 59 cartas; `resumos/game_changers_candidatas.txt`); o Bracket declarado (3) não muda.

## As cartas (oráculo e rulings)

24 candidatas citadas: as 24 estão no `scryfall-cache/oracle-cache.json` (Regra 15; conferido por script, 0 ausentes, 0 com `oracle_text` vazio). **14 foram implementadas e medidas** (Way of the Mentor, Protege's Awakening, Jace's Machinations, Jace, Reality Sculptor, Mindseeker Oculus, Theorist's Proxy, Tam's Resistance, Vraska's Final Mercy, Rewrite Regrets, Fatehold Charm, Arcane Amphisbaena, Keeper of the Quiet Hour, Avatar of Burgeoning Echoes, Way of the Cryomancer), e **10 NÃO foram implementadas nem medidas** (Countersculpt, Academic Ascent, Hexhaven Battalion, Plan for All Outcomes, Solve for Disappointment, No Admittance, Violent Echoes, Repurposed Enforcer, Campus Crier, Inspired Tethermage). A conferência cláusula a cláusula de cada oráculo e de cada ruling está em `resumos/clausulas_candidatas.md` e na seção desta rodada do `checklist-oraculo.md`. CR 701.71a (Empower Jace) lida em `rules-cache/comprehensive-rules.txt`.

**Rulings comuns (2026-08-21, todas conferidas contra `empower_jace`):** com uma ficha de Jace em campo não se cria outra (os marcadores vão para a existente); a ficha entra com 0 de lealdade, `[−1]: Surveil 1`, `[−3]: Draw a card`; **não se põem marcadores em Jace que não seja ficha** (a lista não tem nenhuma carta de subtipo Jace: `resumos/enumera_condicoes.txt`); se todo alvo é ilegal a magia não resolve e não empodera.

**Ordem de leitura (Regra #3, por data de arquivo, não de memória):** `mtime` dos arquivos no contêiner, 2026-12-18 UTC: rulings da parte 1 e da parte 3 (`dados/rulings/`, incluindo Avatar e Cryomancer) 01:20:40–01:20:43; snapshot `codigo/tam_goldfish_v1_ANTES.py` 01:23:22; testes da parte 1 (`t_empower_jace.py`) 01:53:59; `codigo/tam_candidatas.json` 01:55:55; rulings da parte 2 (`dados/rulings2/`) 02:02:33–02:02:44; testes da parte 2 (`t_empower_jace2.py`) 02:29:14 (última modificação); simulador vivo e testes da parte 3 (`t_empower_jace3.py`) 04:34:20 (última modificação de cada). O momento exato de cada patch do simulador **não é verificável por `mtime`** (o arquivo foi reescrito às 04:34); os horários de patch que escrevi antes (02:08 e 02:42) vinham de `resumos/clausulas_candidatas.md` e ficam só como registro. Em todos os casos o `mtime` prova que os arquivos de rulings já existiam antes do último teste de cada parte; **não prova que li as rulings do Avatar e da Cryomancer antes de escrever o código da parte 3**: eu as reconferi linha a linha DEPOIS do código (sem contradição). Reincidência da Regra #3, declarada.

## Tabelas (todas geradas dos brutos arquivados; nenhum número foi digitado à mão nas tabelas)

**Como ler:** cada linha é "a candidata no lugar da carta X, na mesma posição da lista, mesma semente"; valor = diferença pareada em pontos percentuais; `*` = |dif| > IC95% (1,96·dp(dif)/√N), **sem correção para comparações múltiplas**. `soma` = soma dos 4 indicadores de probabilidade [comandante até o T3, 1º PW até o T4, 1ª ativação da Tam até o T8, mesa limpa até o T8] **= agregação MINHA, só para ordenar**; o IC usa a correlação real entre os 4 (por partida). O modo padrão é o goldfish sem oponente; a resiliência tem 3 oponentes simulados que passam a me alvejar a partir do T3.

### Candidata − corpo inerte no mesmo slot (N = 10.000; ordem pela MAGNITUDE da média dos 3 slots)

**Modo padrão**

| candidata | média 3 slots (S1,S2,S3) | S1 Teferi's Talent | S2 Kiora | S3 Eternal Wanderer | Birds (controle de corte) |
|---|---|---|---|---|---|
| TamRes | +0.49±0.47* | +0.43±0.65 | +0.44±0.68 | +0.61±0.67 | +0.89±0.63* |
| Rewrite | +0.19±0.20 | +0.03±0.32 | +0.06±0.31 | +0.48±0.31* | — |
| Avatar | -0.92±0.34* | -0.84±0.56* | -0.92±0.58* | -1.00±0.57* | -0.69±0.57* |
| Mentor | -1.14±0.30* | -0.98±0.49* | -1.43±0.52* | -1.02±0.51* | — |
| JaceRS | -1.47±0.30* | -1.45±0.50* | -1.53±0.49* | -1.44±0.53* | -1.26±0.51* |

**Modo resiliência**

| candidata | média 3 slots (S1,S2,S3) | S1 Teferi's Talent | S2 Kiora | S3 Eternal Wanderer | Birds (controle de corte) |
|---|---|---|---|---|---|
| TamRes | +0.05±0.27 | -0.09±0.41 | +0.09±0.44 | +0.16±0.44 | -0.09±0.41 |
| Rewrite | +0.03±0.13 | +0.03±0.24 | +0.11±0.24 | -0.04±0.20 | — |
| JaceRS | -0.01±0.18 | +0.17±0.31 | -0.18±0.30 | -0.01±0.29 | +0.14±0.29 |
| Mentor | -0.72±0.19* | -0.60±0.32* | -1.01±0.33* | -0.54±0.33* | — |
| Avatar | -0.79±0.23* | -0.83±0.38* | -0.87±0.38* | -0.66±0.40* | -0.48±0.40* |

Por slot e com os indicadores sozinhos: `resumos/candidata_vs_inerte_N10000.md`; candidata − base (sem o inerte): `resumos/tabela_candidatas_N10000_padrao.md` e `..._resiliencia.md`. No `playtester` (N = 2.000, só triagem) o quadro é o mesmo: Tam's Resistance +0.13±0.88 e Rewrite Regrets +0.13±0.44 (n.s.), Avatar −0.33±0.72 (`resumos/candidata_vs_inerte_N2000.md`).

### Valor da cláusula de Empower Jace em si (candidata completa − a mesma sem o Empower, slot S1; N = 10.000)

**Modo padrão**

| candidata | soma (pp) | comandante ate T3 | 1o PW ate T4 | 1a ativacao da Tam ate T8 | mesa limpa ate T8 | ficha de Jace ate T4 (pp) | PWs no T6 | 1o ultimate ate T8 (pp) | eventos de Empower Jace (uso) | ativacoes da ficha de Jace (uso) | compra extra (uso) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| TamRes | +1.09±0.50* | +0.18±0.08* | +0.10±0.15 | +0.23±0.36 | +0.58±0.27* | +5.65±0.45* | +0.076±0.008* | +0.61±0.29* | +0.441±0.036* | +0.313±0.028* | +0.220±0.100* |
| Mentor | +0.45±0.32* | +0.01±0.02 | +0.02±0.04 | +0.00±0.26 | +0.42±0.19* | +1.71±0.25* | +0.040±0.005* | +0.27±0.20* | +0.282±0.022* | +0.206±0.022* | +0.134±0.070* |
| Rewrite | +0.13±0.13 | +0.00±0.00 | +0.00±0.00 | +0.07±0.09 | +0.06±0.07 | +0.00±0.00 | +0.003±0.001* | -0.01±0.03 | +0.126±0.014* | +0.068±0.012* | +0.014±0.028 |

**Modo resiliência**

| candidata | soma (pp) | comandante ate T3 | 1o PW ate T4 | 1a ativacao da Tam ate T8 | mesa limpa ate T8 | ficha de Jace ate T4 (pp) | PWs no T6 | 1o ultimate ate T8 (pp) | eventos de Empower Jace (uso) | ativacoes da ficha de Jace (uso) | compra extra (uso) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| TamRes | +0.44±0.31* | +0.18±0.08* | +0.11±0.16 | +0.12±0.24 | +0.03±0.07 | +5.58±0.45* | +0.042±0.007* | +0.49±0.24* | +0.354±0.026* | +0.367±0.028* | +0.454±0.084* |
| Mentor | +0.26±0.18* | +0.01±0.02 | +0.06±0.06* | +0.15±0.17 | +0.04±0.04* | +1.80±0.26* | +0.030±0.005* | +0.41±0.17* | +0.236±0.060* | +0.282±0.023* | +0.276±0.064* |
| Rewrite | +0.08±0.11 | +0.00±0.00 | +0.00±0.00 | +0.09±0.11 | -0.01±0.02 | +0.06±0.05* | +0.005±0.002* | +0.08±0.07* | +0.132±0.014* | +0.115±0.013* | +0.083±0.036* |

### Calibração (N = 2.000): o `soma` mede tempo, não o valor do motor de Jace

Medi do mesmo jeito as 10 fontes de Empower Jace que o usuário JÁ joga (cada uma trocada pelo corpo inerte na mesma posição; `resumos/tabela_calibracao_N2000.md`). **No modo padrão, 8 das 10 dão soma negativa** (de Way of the Wildspeaker −3.60±1.28* a Overwrite the Multiverse −0.60±0.50*; só Way of the Pyromancer +1.75±1.35* e Way of the Necromancer +0.35±1.16 ficam positivas). Se eu lesse esse número como "valor da carta", teria de dizer que o usuário deveria cortar 8 fontes que ele joga e que o EDHREC põe em 11% a 74% dos decks do comandante. **Não é isso que o número diz:** a soma mede se o comandante, o 1º planeswalker, a ativação da Tam e a mesa limpa chegam mais cedo, e uma fonte de Empower que custa 3 mana de um turno pelo qual o deck poderia jogar outra coisa pesa no tempo sem aparecer no que ela faz depois. **Por isso o veredito acima é "o simulador não mostra ganho", e não "a carta não vale a pena".**

### Uso das candidatas (N = 10.000; contagens SEM TETO são só uso, e o texto abaixo traz também a média com teto)

**X da Tam e proliferates: candidata − corpo inerte (N = 10000, sementes 3000000..3009999); função só dos brutos arquivados**

Contagens SEM TETO são só USO (loops inflam a média): cada célula traz a diferença da média e, entre colchetes, a da média com teto (valores acima do percentil 99 da coluna na `base` cortados nele nas duas pontas). Positivo = a candidata prolifera mais que o corpo inerte no mesmo slot. Média dos 3 slots (S1, S2, S3).

## Modo padrao

Teto (p99 da base): ativacoes da Tam = 6, soma dos X da Tam = 36, proliferates (total) = 115, marcadores de lealdade por proliferate = 1259

| candidata | ativacoes da Tam | soma dos X da Tam | proliferates (total) | marcadores de lealdade por proliferate |
|---|---|---|---|---|
| TamRes | -0.010±0.010 [-0.010±0.010] | -0.091±0.070 [-0.076±0.066] | -0.197±0.206 [-0.144±0.182] | -3.087±2.513 [-2.037±2.010] |
| Rewrite | -0.005±0.005 [-0.005±0.005] | +0.053±0.034 [+0.050±0.032] | +0.215±0.098 [+0.204±0.086] | +2.948±1.229 [+2.657±1.004] |
| Avatar | -0.033±0.007 [-0.033±0.006] | -0.139±0.045 [-0.134±0.043] | -0.252±0.129 [-0.246±0.113] | -1.682±1.563 [-1.635±1.256] |
| Mentor | -0.030±0.006 [-0.029±0.006] | -0.105±0.041 [-0.101±0.040] | -0.130±0.112 [-0.128±0.103] | -0.329±1.403 [-0.200±1.161] |
| JaceRS | -0.031±0.007 [-0.031±0.006] | -0.127±0.045 [-0.128±0.043] | +0.196±0.126 [+0.181±0.115] | +6.001±1.613 [+5.487±1.330] |

Máximo por partida na `base`: ativacoes da Tam = 8, soma dos X da Tam = 72, proliferates (total) = 261, marcadores de lealdade por proliferate = 5133

## Modo resiliencia

Teto (p99 da base): ativacoes da Tam = 4, soma dos X da Tam = 20, proliferates (total) = 53, marcadores de lealdade por proliferate = 452

| candidata | ativacoes da Tam | soma dos X da Tam | proliferates (total) | marcadores de lealdade por proliferate |
|---|---|---|---|---|
| TamRes | +0.033±0.008 [+0.031±0.008] | +0.105±0.038 [+0.104±0.034] | +0.245±0.086 [+0.256±0.070] | +0.904±0.810 [+1.335±0.547] |
| Rewrite | +0.008±0.005 [+0.008±0.005] | +0.069±0.023 [+0.067±0.021] | +0.260±0.052 [+0.231±0.041] | +2.034±0.521 [+1.720±0.331] |
| Avatar | +0.006±0.006 [+0.006±0.006] | +0.019±0.029 [+0.023±0.026] | +0.048±0.067 [+0.066±0.055] | -0.024±0.656 [+0.356±0.422] |
| Mentor | -0.008±0.006 [-0.008±0.006] | -0.015±0.028 [-0.018±0.026] | +0.069±0.068 [+0.057±0.052] | +0.664±0.666 [+0.630±0.411] |
| JaceRS | -0.007±0.006 [-0.007±0.006] | -0.045±0.029 [-0.042±0.026] | -0.043±0.069 [-0.022±0.054] | +0.007±0.736 [+0.266±0.426] |

Máximo por partida na `base`: ativacoes da Tam = 8, soma dos X da Tam = 44, proliferates (total) = 165, marcadores de lealdade por proliferate = 2925

## As variantes de sensibilidade NÃO são vácuas (`resumos/variantes_diferem_jogo_N10000.txt`; Regra #10, item 4)

Em N = 10.000 (modo padrão), `Mentor_S1__sem_empower` difere do pai em **2183/10000** partidas, `TamRes_S1__sem_empower` em **3661/10000**, `Rewrite_S1__sem_empower` em **894/10000** e `Avatar_S1__sem_landfall` em **2512/10000** (na resiliência 1810, 2885, 1013 e 2128). As 4 sensibilidades diferem do pai em 8,9% a 36,6% das partidas (padrão) e em 10,1% a 28,9% (resiliência); as 22 variantes de slot e de controle (5 finalistas × 3 slots, 3 controles de corte e 4 corpos inertes) diferem da base em 14,2% (`inerte_S1`) a 51,6% (`TamRes_Birds`) no modo padrão e em 10,9% a 38,8% na resiliência. Isso prova que cada variante muda o jogo; **não prova** que duas variantes diferem entre si (não conferi par a par). O `playtester` não tem bruto de N = 10.000 (só N = 2.000). **Não conferido:** `Avatar_S1__sem_menos10` e `Avatar_S1__menos10_nao_ult` (rodada de N = 2.000, partes 1–3) diferem do pai em ~1,1–1,4% e em 0 a 5 de 2.000 partidas: **efetivamente não medíveis**, por isso não foram ao N = 10.000.

## Validação do simulador (Regra #10 do `CLAUDE.md`): o que foi e o que NÃO foi coberto

**Simulador vivo:** `tam-the-possibility-wubrg/tam_goldfish_v1.py`, sha256 `ca62de8d2e83977d…` (commit `b61b4fb`). A bateria final registra o prefixo `ca62de8d2e83` na linha de início (`orquestracao/logs/sinais.txt`) e o mesmo arquivo foi conferido de novo ao fim (`resumos/sha_depois_bateria_final.txt`). **Snapshot ANTES** (a lista atual sem nenhuma das mudanças da rodada): `codigo/tam_goldfish_v1_ANTES.py`, sha256 `ef836d2da7adfe1f…`. `resumos/sha_depois_final.txt` guarda o sha das partes 1+2 (`68394fd`, `03702c10…`) e está **superado** pelo arquivo da parte 3; ficou arquivado e marcado, não apagado. Os textos de cabeçalho dos resumos de bit-identidade e de regressão dizem "partes 1+2" porque o rótulo está fixo no script; o arquivo medido é o vivo (`ca62de8d2e83`).

Bateria final: `orquestracao/rodar_bateria_final.sh`, lançada em 2026-12-21 às 19:51:38 UTC; sinais com hora em `orquestracao/logs/sinais.txt`. O contêiner subiu às 18:26:42 UTC do mesmo dia e **não reiniciou** entre o início do lote de N = 10.000 (18:27:31) e o fim desta bateria; os lotes de 2026-12-18 (N = 2.000) rodaram antes deste boot e **não foram re-simulados**: só os brutos estão arquivados e a reprodução das tabelas parte deles.

| Verificação | Tamanho | Resultado | Arquivo |
|---|---|---|---|
| Smoke | 99 cartas; 200 partidas × 3 modos × (lista atual, ANTES, 14 candidatas, FOOD, `MACH_OPP_TURN`, controle inerte) | 99 cartas, 99 distintas, 0 desconhecidas, 0 duplicadas, 0 candidatas na biblioteca da lista atual; **0 exceções nas 57 linhas de partidas**; todo contador de uso das candidatas > 0 em pelo menos um modo ("contadores de uso com soma 0 nos 3 modos: nenhum"). **Limite:** o contador `proxy_activations` do Theorist's Proxy é 0 no modo padrão (38 e 49 ativações em 200 partidas na resiliência e no `playtester`); não investiguei a causa além de a ativação ser a proteção da carta | `resumos/smoke_final_parte3.txt` |
| Bit-identidade | 20.000 partidas por modo, sementes 5.000.000+i, impressão digital do resultado inteiro | padrão e resiliência: **chaves desligadas × ANTES: 0 partidas diferentes; chaves ligadas × ANTES: 0 partidas diferentes** (BIT-IDÊNTICO nos 4 casos); a variante informativa `FOOD_SACRIFICE_LIFE` difere em 111 (padrão) e 91 (resiliência) partidas, e a chave fica DESLIGADA por padrão | `resumos/bitident_final_20000_parte3.txt` |
| Regressão, lista atual | 20.000 × 2 modos × chaves ligadas/desligadas | 4 linhas, **0 exceções, 0 "carta acima do baralho", 0 campos negativos** | `resumos/regressao_final_20000_lista_atual.txt` |
| Regressão, candidatas | 5.000 × 27 configurações × 3 modos (inclui `playtester`) | 81 linhas, **0 exceções, 0 "carta acima do baralho", 0 campos negativos** (conferido por script: 81 de 81 linhas no padrão esperado; 0 `Traceback` em `orquestracao/logs/reg_cands.log`) | `resumos/regressao_final_5000_candidatas.txt` |
| Determinismo (3 `PYTHONHASHSEED` × 1.500 sementes × 2 modos, 12 turnos) | 3 configurações: lista atual; Avatar S1 + Cryomancer S2 + Protégé S3 + Machinations no lugar da Birds; Tam's Resistance S1 + Rewrite S2 + Jace RS S3 + Mentor no lugar da Birds | `PYTHONHASHSEED` 11, 22 e 33, campo a campo no estado final: **0 sementes divergentes nas 6 linhas** (3 configurações × padrão e resiliência, N = 1.500 cada; 0 `Traceback` nos três arquivos). **Sem controle positivo nesta rodada** (o detector achou 14/1.500 e 36/1.500 divergências no Thranduil em 2026-10-05, mas aquele simulador já foi corrigido, então um "0" de hoje prova a ausência de divergência nestas 9.000 combinações de semente, configuração e modo (27.000 execuções com os 3 hashes), não que o detector tenha sido re-testado) | `resumos/determinismo_*.txt` |
| Testes dirigidos | 40 testes em 3 arquivos (`t_empower_jace.py` 15, `t_empower_jace2.py` 13, `t_empower_jace3.py` 12), dentro da suíte inteira do Tam | **342 passaram, 0 falharam** (a contagem sozinha não pega a troca de um teste que falha por um que passa: `verificar_reproducao.sh` compara uma linha por teste) | `resumos/testes_tam_todos_342.txt` |
| Reprodução (`orquestracao/verificar_reproducao.sh`: refaz as 25 tabelas dos brutos num diretório temporário e compara com `cmp`; `xz -t` e sinal `.pronto_` de cada bruto; `sha256sum -c`. **Não re-executa** simulações, bit-identidade, regressão, determinismo, auditorias nem testes: essas saídas são das execuções originais) | **2 execuções, as duas arquivadas.** 1ª (21:30 a 21:42 UTC de 2026-12-21, com um `SHA256SUMS` provisório gerado às 21:30:29) | **981 conferências ok e 1 falha**: a falha é a do `SHA256SUMS` provisório, e `sha256sum -c` aponta o único arquivo diferente, `orquestracao/leiame_validacao.md`, que **eu editei às 21:32:22, durante a execução** (uma frase sobre o número de execuções do determinismo); nenhuma tabela e nenhum bruto falhou. Depois regenerei o `SHA256SUMS` e rodei a reprodução **uma 2ª vez**, sem editar nada da pasta durante ela (21:43:31 a 21:55:28 UTC): **982 conferências ok, 0 falhas** (25 tabelas `IGUAL` byte a byte com `cmp`, 956 conferências de `xz -t` e de sinal `.pronto_` e a linha "SHA256SUMS confere"; saída em `resumos/verificacao_reproducao.txt`, fora do `SHA256SUMS` por ser a saída da conferência que o usa). **Esta frase entrou no LEIAME depois da 2ª execução**, então o `SHA256SUMS` foi regenerado uma última vez e conferido só com `sha256sum -c` (`orquestracao/logs/sha256_conferencia.txt`), sem uma 3ª execução completa; o simulador vivo seguia com o sha256 `ca62de8d2e83977d…` ao fim | `resumos/verificacao_reproducao_1a_execucao.txt`, `resumos/verificacao_reproducao.txt` |

**O que a validação NÃO cobre (Regra #7):**
- **Determinismo só nos 2 modos `padrao` e `resiliencia`**, só nas 3 configurações acima e 12 turnos; o modo `playtester` e as 6 candidatas implementadas que ficaram de fora das duas configurações de candidatas (Mindseeker Oculus, Theorist's Proxy, Vraska's Final Mercy, Fatehold Charm, Arcane Amphisbaena, Keeper of the Quiet Hour) **não** entraram no teste de hash.
- **Os scripts `audit_*` de `varredura-2026-10-05/scripts/` (entrada de terreno, fetch, landfall, compra do T1 etc.) NÃO foram reexecutados nesta rodada**; o que a rodada mudou foi texto de carta e política de candidata, não terreno nem fase, mas isso é argumento, não medição.
- **As 10 candidatas não implementadas** (Countersculpt, Academic Ascent, Hexhaven Battalion, Plan for All Outcomes, Solve for Disappointment, No Admittance, Violent Echoes, Repurposed Enforcer, Campus Crier, Inspired Tethermage) não têm código e **não foram medidas**.
- **9 das 14 candidatas implementadas só têm N = 2.000** (as 5 finalistas têm N = 10.000), e N = 10.000 só nos modos padrão e resiliência.
- **Classes (s), (t), (u), constelação em todo ponto de entrada, redução só no genérico e ficha lendária** (Regra #10 do `CLAUDE.md`) **não foram examinadas nos outros 19 simuladores**; nada nesta rodada toca neles.
- **Combos do Spellbook que o simulador executaria:** o Avatar of Burgeoning Echoes tem 12 variantes de combo (Way of the Paradox + Heart of Kiran + um terreno que devolve terreno à mão), **nenhuma montável com a lista atual** (Heart of Kiran e os 12 terrenos não estão nela) e o simulador **não as executa**; as outras 14 das 15 cartas citadas não têm variante (o Spellbook não reconhece variantes com cartas de FRA, então "0 combos novos" é não informativo para elas).
- **Nenhum oponente real**: efeitos que dependem de estado de oponente (destruir artefato, contramágica, vida) ficam como métrica proxy (Regra #1, 📊).


## Mapa arquivo → o que é → commit → status

Commits lidos de `git log --diff-filter=A` (primeiro commit que contém o arquivo); o que é desta rodada final entra no commit que fecha a pasta (indicado como "fechamento").

| arquivo | o que é | commit | status |
|---|---|---|---|
| `tam_goldfish_v1.py` (raiz do deck) | simulador vivo, sha256 `ca62de8d2e83977d…`; as 14 candidatas por chave (padrão ligadas, fora da biblioteca da lista atual); partes 1+2 em `68394fd` (sha256 `03702c1048dd3253…`), parte 3 (Avatar, Cryomancer) em `b61b4fb` | `68394fd`, `b61b4fb` | usado; **não editado** durante o lote de N = 10.000 nem a bateria final (sha256 conferido antes e depois) |
| `codigo/tam_goldfish_v1_ANTES.py` | simulador antes da rodada (sha256 `ef836d2da7adfe1f…`, idêntico ao de `41bae3c` e `9c2459d`); referência da bit-identidade | `68394fd` | usado |
| `codigo/tam_cartas.json`, `codigo/tam_candidatas.json`, `codigo/tam_candidatas_ANTES.json` | oráculo, custo e cores que o simulador lê; as candidatas só em `tam_candidatas.json` | `68394fd` | usado |
| `dados/ab_N2000_s1000000_<modo>__<variante>.json.xz` (282, cada um com seu `.pronto_`) | bruto do A/B pareado de N = 2.000 (sementes 1.000.000+i; padrão, resiliência, `playtester`) | `68394fd` (185), `b61b4fb` (97) | usado (triagem, tabelas de N = 2.000) |
| `dados/ab_N10000_s3000000_<modo>__<variante>.json.xz` (54, cada um com seu `.pronto_`) | bruto do A/B pareado de N = 10.000 (sementes 3.000.000+i; padrão e resiliência; 27 variantes) | `1d3a78a` (17), `6a8b5fd` (37) | usado (tabelas de N = 10.000) |
| `dados/cal_N2000_*` (33) e `dados/triagem_N2000_*` (108) | brutos da calibração (as 10 fontes atuais trocadas pelo corpo inerte) e da triagem das candidatas | `b61b4fb` (cal), `68394fd` (triagem) | usado |
| `dados/edhrec_tam_commander_2026-12-17.json.xz`, `dados/spellbook_empower.json`, `spellbook_empower2.json`, `spellbook_resolve_candidatas.json`, `dados/rulings/`, `dados/rulings2/` (48 arquivos) | resposta crua do EDHREC, do Commander Spellbook e rulings do Scryfall | `68394fd` | usado |
| `dados/spellbook_variantes_avatar_2026-12-21.json.xz` | resposta crua do Spellbook para as 12 variantes com o Avatar | fechamento | usado |
| `resumos/*` | saída de cada script (tabelas, validação, oráculo e rulings, EDHREC, Spellbook, enumeração, hipergeométrica) | `68394fd`, `b61b4fb`, `6a8b5fd`, fechamento | usado; `conformidade_sim_final_partes1e2_N400.txt` e `testes_tam_todos_330.txt` são de etapas intermediárias, `testes_tam_todos_342.txt` é a final; `sha_depois_final.txt` (sha das partes 1+2) está **superado** por `sha_depois_bateria_final.txt`; `verificacao_reproducao_1a_execucao.txt` (981 ok, 1 falha explicada na seção Validação) é a 1ª execução da reprodução e `verificacao_reproducao.txt` a 2ª, **fora do `SHA256SUMS`** junto com `orquestracao/logs/sha256_conferencia.txt` e `orquestracao/logs/verif_rc.txt` (saídas da conferência que usa o `SHA256SUMS`) |
| `orquestracao/ab_empower.py`, `abgen.py`, `config.json`, `config2.json`, `config3.json` (calibração), `config4.json`, `config_triagem.json`, `gera_config*.py` | harness do A/B e configurações (cada variante lista TODAS as chaves) | `68394fd` | usado |
| `orquestracao/config5.json`, `gera_config5.py` | as 27 variantes das 5 finalistas (N = 10.000) | `b61b4fb` | usado |
| `orquestracao/tabela_candidatas.py`, `variantes_diferem_jogo2.py`, `rank_triagem.py`, `descritivo_base.py` | tabelas só dos brutos; `variantes_diferem_jogo2.py` atualizado no fechamento para ler `config5.json` quando N = 10.000 | `68394fd` | usado |
| `orquestracao/candidata_vs_inerte.py`, `valor_empower.py`, `tabela_calibracao.py` | tabelas candidata − inerte, valor do Empower, calibração | `b61b4fb` | usado |
| `orquestracao/x_da_tam.py` | X da Tam e proliferates (post hoc) | `6a8b5fd` | usado |
| `orquestracao/valida_empower.py`, `valida_empower2.py` | validação das 4 primeiras candidatas e das 12 (partes 1 e 1+2) | `68394fd` | **SUPERADOS** pela `valida_empower3.py` (as saídas que valem são as `_parte3`/`final`); guardados |
| `orquestracao/valida_empower3.py` | validação final (partes 1+2+3): smoke, bit-identidade, regressão; no fechamento ganhou os filtros `REG_SEL` e `REG_MODOS` | `68394fd` (criado) | usado |
| `orquestracao/rodar_bateria_final.sh` | bateria final de validação do simulador vivo (smoke, bit-identidade, regressão, determinismo) | fechamento | usado |
| `orquestracao/rodar_finalistas.sh` | lote de N = 10.000 (18:27:31 a 19:38:34 UTC de 2026-12-21) | `b61b4fb` | usado |
| `orquestracao/rodar_2000.sh`, `rodar_triagem.sh`, `rodar_pos_parte2.sh`, `rodar_parte3.sh`, `rodar_conformidade_final.sh` | lotes de N = 2.000 e conformidade das partes 1+2 contra o simulador final | `68394fd`, `b61b4fb` | usado |
| `orquestracao/smoke_candidatas.py`, `confere_variantes_antigas.py`, `gera_tam_candidatas.py` | smoke de desenvolvimento, conferência das variantes antigas contra o simulador vivo, geração de `tam_candidatas.json` | `68394fd` | usado em desenvolvimento |
| `orquestracao/csb_base.py`, `csb_empower.py`, `csb_empower2.py`, `spellbook_variantes.py`, `edhrec_empower.py`, `edhrec_empower2.py`, `enumera_condicoes.py`, `hipergeometrica.py` | Spellbook com controles, EDHREC, enumeração por script, hipergeométrica | `68394fd` | usado |
| `orquestracao/verificar_reproducao.sh` | refaz as tabelas dos brutos e compara com `cmp`; `xz -t`, sinais e `sha256sum -c` | `68394fd` (atualizado no fechamento) | usado |
| `orquestracao/gera_leiame.py`, `leiame_modelo.md`, `leiame_validacao.md` | geram este arquivo a partir dos resumos (os números digitados no veredito são conferidos contra os resumos) | fechamento | usado |
| `orquestracao/logs/` | logs de cada etapa e `sinais.txt` | `68394fd`, `b61b4fb`, fechamento | registro |
| `SHA256SUMS`, `descomprimir.sh` | integridade e descompressão dos brutos | `68394fd` (`descomprimir.sh`), fechamento (`SHA256SUMS`) | usado |
| `testes/t_empower_jace.py`, `t_empower_jace2.py`, `t_empower_jace3.py` (**na pasta do deck**, não nesta) | 15 + 13 + 12 = 40 testes dirigidos das candidatas, com controle de corte; a suíte inteira do Tam passa 342 de 342 (`resumos/testes_tam_todos_342.txt`) | `68394fd` (1 e 2), `b61b4fb` (3) | usado |

## O que NÃO foi coberto (Regra #7)

- **A métrica `soma` mede tempo, não o valor do motor de Jace** (calibração acima). **Não existe nesta pasta uma métrica que meça o valor da ficha de Jace em campo no longo prazo** (surveil e compra da ficha, proteção de planeswalkers, lealdade acumulada para o X da Tam além do T8). O goldfish tem 12 turnos e nenhum estado de oponente real; o que depende dele é 📊 estrutural. **A conclusão "o simulador não mostra ganho" não diz que a carta não ajuda no jogo real.**
- **10 das 24 candidatas NÃO foram implementadas nem medidas** (lista acima) e **9 das 14 implementadas só foram medidas no N = 2.000** (Protege's Awakening, Jace's Machinations, Mindseeker Oculus, Theorist's Proxy, Vraska's Final Mercy, Fatehold Charm, Arcane Amphisbaena, Keeper of the Quiet Hour, Way of the Cryomancer); as **5 finalistas** (Tam's Resistance, Rewrite Regrets, Avatar, Jace Reality Sculptor, Way of the Mentor) **foram escolha minha**, feita sobre o N = 2.000 e sobre o EDHREC, e podem ter deixado de fora uma carta que o N = 10.000 mostraria melhor. **Nenhuma foi descartada por julgamento de valor** (Regra #1): o que consta é o que foi medido e o que não foi.
- **Slots:** os 3 slots de corte e o controle de corte são escolha minha (ele não nomeou carta). **Nenhum outro slot foi medido** (os outros 96 não-comandante).
- **Rewrite Regrets é condicional** (precisa de criatura ou planeswalker de MV ≤ 6 no cemitério; sem alvo legal a magia não é conjurada): no goldfish de 12 turnos ela fica quase inerte (0.126 eventos de Empower por partida contra 0.441 da Tam's Resistance); com o cemitério cheio de um deck real a carta seria outra. Não medido.
- **Políticas MINHAS, declaradas:** prioridade de conjuração e de ativação de cada candidata (prioridade de conjuração no `CARD_PRIORITY` do simulador: Avatar 60, Way of the Cryomancer 52, Tam's Resistance 52; `[−10]` do Avatar com valor 44, abaixo do `[−3]` da ficha; `AVATAR_FIRST` por ensaio a seco, `CRYO_COPY`, `MACH_OPP_TURN`, `FOOD_SACRIFICE_LIFE` desligado por padrão), a agregação `soma` e a ordem de leitura dos 3 slots. Cada uma tem sensibilidade (variante `sem_*`) nos A/B de N = 2.000; só 4 foram ao N = 10.000.
- **Theorist's Proxy: o Flash não foi modelado como instante** (a carta é conjurada na minha fase principal); **Countersculpt está em `tam_candidatas.json` sem comportamento no simulador** e não entra em nenhuma tabela.
- **O que o Avatar of Burgeoning Echoes faz com o `[−10]`** (contador +1/+1 por terreno na criatura que ataca) está modelado só na fase principal 1 e só com atacante pronto; o efeito sobre a Tam como criatura atacante (comandante) não foi medido à parte.
- **Spellbook não informa nada sobre a maioria das candidatas** (a API reconhece os 111 nomes mas devolve "NENHUMA variante" para a maior parte das cartas de FRA): "0 combos novos" é **não informativo**. Controles positivo (Thassa's Oracle + Demonic Consultation aparece), de corte (sem a Consultation some) e de corte da lista (cortar The Chain Veil: 1 → 0 combos completos) passaram (`resumos/spellbook_empower*.txt`). **A resposta crua do Spellbook para o Avatar (12 variantes) está arquivada; o que cada passo do combo faz não foi lido linha a linha.**
- **Intervalo de confiança sem correção para comparações múltiplas** e **contagem de asteriscos que cresce com N**: ler a magnitude, não o asterisco (Regra de 2026-12-18, `goldfish-sim-card-rules.md`).
- **N = 10.000 só nos modos padrão e resiliência**; `playtester` só N = 2.000; o determinismo (`det_check.sh`) cobre só esses dois modos.
- **A métrica de X da Tam (`x_da_tam.py`) foi escolhida DEPOIS de ver a soma** (post hoc, declarada).
- **Os outros 19 simuladores** não foram tocados; esta rodada altera só o do Tam. As classes (t), (u), constelação em todo ponto de entrada, redução só no genérico e ficha lendária (Regra #10) **continuam sem varredura** nos outros 19.
- **Reinícios do contêiner:** não observei nenhum no lote de N = 10.000 (os sinais `ab5_10000 inicio 18:27:31` e `fim 19:38:34` UTC existem em `orquestracao/logs/sinais.txt` e o log tem 0 `Traceback`) nem na bateria final (ver Validação); **não verifiquei** as janelas das rodadas de 2026-12-18 e das partes 1 a 3 de 2026-12-21 além dos sinais e dos commits `68394fd` e `b61b4fb`.

## Como foi gerado

- **Simulador:** `tam-the-possibility-wubrg/tam_goldfish_v1.py` (arquivo vivo, sha256 `ca62de8d2e83977d…`, **não editado** durante o lote N = 10.000 nem a bateria final; 12 turnos). Snapshot do `HEAD` antes da rodada (commit `9c2459d`, sha256 `ef836d2da7adfe1f…`): `codigo/tam_goldfish_v1_ANTES.py`.
- **Pareamento:** cada variante troca UMA carta da lista pela candidata **na mesma posição** (`SWAPS` + `SWAP_IN_PLACE`), **mesma semente nas duas pontas** (1.000.000+i com N = 2.000; 3.000.000+i com N = 10.000). A base é a lista atual. Diferença pareada (variante − base, ou candidata − corpo inerte do mesmo slot) com IC95% = 1,96·dp(dif)/√N, só indicadores **limitados** por partida; contagens sem teto (eventos de Empower, ativações, proliferates) só como USO.
- **Três modos:** `padrao` = goldfish sem oponente; `resiliencia` = 3 oponentes simulados; `playtester` = resiliência com o perfil de oponente calibrado nas taxas dos 5 logs do usuário (só N = 2.000).
- **Variantes do N = 10.000 (`orquestracao/config5.json`, gerado por `gera_config5.py`):** `base`; 4 inertes (`inerte_S1`, `_S2`, `_S3`, `_Birds`); 5 finalistas × 3 slots (`Rewrite`, `TamRes`, `Avatar`, `JaceRS`, `Mentor` em S1, S2, S3); 3 controles de corte (`TamRes_Birds`, `Avatar_Birds`, `JaceRS_Birds`); 4 sensibilidades (`Mentor_S1__sem_empower`, `TamRes_S1__sem_empower`, `Rewrite_S1__sem_empower`, `Avatar_S1__sem_landfall`). **Cada variante lista as chaves todas** (as 27 chaves das candidatas, ligadas ou desligadas), para não herdar o padrão do arquivo.
- **Oráculo, rulings e EDHREC:** de `scryfall-cache/oracle-cache.json` e ao vivo em 2026-12-18 (`dados/rulings/`, `dados/rulings2/`); EDHREC (11.413 decks do Tam, 2026-12-17, `dados/edhrec_tam_commander_2026-12-17.json.xz`): sinal de mercado, não prova (Regra #5).

## Como reproduzir cada tabela

```
cd tam-the-possibility-wubrg/resultados-ab/2026-12-18-mais-uma-fonte-de-empower-jace/orquestracao
python3 -I tabela_candidatas.py 10000 3000000         # resumos/tabela_candidatas_N10000_<modo>.md e soma_candidatas_N10000.json
python3 -I candidata_vs_inerte.py 10000 3000000       # resumos/candidata_vs_inerte_N10000.md e .json
python3 -I valor_empower.py 10000 3000000             # resumos/valor_empower_N10000.md e .json
python3 -I x_da_tam.py 10000 3000000                  # resumos/x_da_tam_N10000.md
python3 -I tabela_calibracao.py 2000 1000000          # resumos/tabela_calibracao_N2000.md e .json
PYTHONHASHSEED=0 python3 -I variantes_diferem_jogo2.py 10000 3000000   # resumos/variantes_diferem_jogo_N10000.txt
bash verificar_reproducao.sh                          # refaz tudo isso num diretório temporário e compara com cmp
```

Para refazer os BRUTOS (não só as tabelas): `python3 -I ab_empower.py config5.json run 10000 3000000 todos todas` (54 arquivos em ~71 min com 4 núcleos livres; `PYTHONHASHSEED=0` é fixado pelo próprio script).

## Lição de método

1. **Um A/B de "mais uma carta de X" mede o que o simulador vê, e o que ele vê pode não ser o que a carta faz.** O `soma` mede tempo; a calibração (8 de 10 fontes que o usuário já joga dão negativo) mostra isso antes de a conclusão sair. **Calibrar a métrica com o que já está na lista é o que separa "a carta é fraca" de "a métrica não vê a carta".**
2. **A pergunta não trazia métrica nem carta.** A hipótese que testei (o X da Tam sobe) é minha leitura do motor do deck e eu só a medi depois de ver a soma (o maior efeito ficou em 3,3 ativações extras da Tam a cada 100 partidas). Hipótese que o simulador pode testar se define a métrica ANTES de olhar a soma.
3. **Reler as rulings depois do código não prova leitura antes** (reincidência da Regra #3): a data dos arquivos prova que existiam, não que foram lidas.
