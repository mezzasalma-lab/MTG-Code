# Megatron — "falta de mana, mão cheia e pouco land drop" nas duas partidas da mesa real (2027-01-02)

Pedido literal do usuário (2027-01-02): *"Nós conseguimos fazer bots para jogar contra em uma mesa de 4 jogadores como no spellanalytics? Outra pergunta: joguei com o Megatron na mesa duas partidas e senti falta de mana, muitas cartas na mão e pouco land drop nas duas partidas ao vivo!"*

**Nenhuma carta foi trocada, nenhum Bracket mudou e o simulador NÃO foi alterado** (o medidor carrega o arquivo por `importlib` e troca só funções do módulo em memória).
O relato do usuário ainda não tem detalhes (mulligans, mãos iniciais, turno de cada terreno, se manteve mão de 2 terrenos, como conjurou o Megatron): a conclusão abaixo é sobre o que os números **esperam**, não sobre o que aconteceu nas duas partidas.

## Veredito (com o limite dito)

1. **Compatível com o que a lista faz:** o site (3 rodadas × 500 partidas contra 3 precons) e o simulador (N = 10.000 × 2 modos) concordam em quase tudo sobre terreno: mulligan em 47–49% das partidas, falta de land drop até o T4 em 19–25%, "land screw" (sem terreno em 2+ dos 5 primeiros turnos) em 13–17%. Pelo simulador, **perder pelo menos 1 land drop até o T6 acontece em 51% das partidas** (56% no modo de resiliência).
2. **A estrutura da lista explica a sensação de "falta de mana":** 34 terrenos (7 deles entram virados ou buscam um virado) + 7 rochas de MV ≤ 2 (Sol Ring, Arcane Signet, Fellwar Stone, Mind Stone, 3 Talismans), mais Cursed Mirror (MV 3) e The Eternity Elevator (MV 5), contra uma curva de média 4,32, com 18 magias de MV ≥ 6 (12 de MV ≥ 8). O site diz que a lista "fica travada com cartas que não consegue conjurar (~4,0 cartas na mão no T7)" e que tem "menos mana que a maioria dos precons a partir do T7". O site sugere 39–41 terrenos para esta lista (regra prática dele; **não conferi a fórmula**).
3. **Duas partidas são amostra pequena:** "pelo menos 1 land drop perdido até o T6 nas DUAS" sai 26% (assumindo as partidas independentes, premissa minha); a leitura estrita (perder 2+ drops **e** mão ≥ 5 sem terreno nela até o T6, nas duas) sai ≈ 0,3%. Qual das duas descreve o que aconteceu depende do relato dele.
4. **A regra de mão do piloto pesa muito:** no simulador, manter qualquer mão de 2 terrenos (em vez de só 3+, ou 2 + rocha/comandante) sobe a falta de drop até o T4 de 19,2% para 27,7%; nunca dar mulligan, para 41,8%. Esta é a alavanca que o jogador controla na mesa, **não uma recomendação**: o simulador escolhe a regra, não a mesa.

## Bots em mesa de 4 (o que existe hoje e o que não foi testado)

- **spellanalytics.com** roda no navegador e funciona sem interface gráfica (Playwright; 500 partidas ≈ 2 min); só aceita os 25 precons dele como oponentes, o resultado varia entre rodadas (vitórias 49, 49, 56 de 500 para a mesma lista) e a lógica do bot dele não é editável por nós.
- **Repositório:** `references/pod-simulator-design.md` (projeto, 2026-09-02) e `pod-simulator/pod_engine_v1.py` (Fase 1: Megatron × Rat King, 20.000 partidas, 0 exceções, só 2 jogadores, sem interação real; as Fases 2–4 nunca foram feitas); **modo de resiliência** em ~9 simuladores (3 oponentes simulados: remoção, wipe, ataque, contramágica, descarte, ódio de cemitério) e o perfil `playtester` só no Tam.
- **Motor externo (Forge/XMage, Java):** Java, Maven e Gradle existem neste contêiner; **não foi testado**: uma única verificação de acesso a `github.com/Card-Forge/forge` devolveu HTTP 403 do proxy do ambiente, e parei aí (sem repetir nem testar outros hosts).

## Como foi gerado

- **Simulador:** `megatron-tyrant-mardu/megatron_goldfish_v1.py` (sha256 `4adf9133e0c65541…`, inclui a política WIP `T1_TAPPED_LAND_FIRST = True` do commit `21e0315`, **não validada** para o Megatron) = variante `atual`; cópia de `21e0315^` (sha256 `458d10c71ee8ca4d…`, em `codigo/`) = `pre_wip`. Sementes `3.000.000 + i`, N = 10.000, 10 turnos jogados (turno extra conta), modos `std` (goldfish com `NUM_OPPONENTS = 3` como proxy) e `resil` (`interaction_rng = Random(seed + 999999)` e 3 oponentes simulados por rodada). `orquestracao/medir_terrenos.py` replica `simulate_one`/`simulate_one_with_interaction` e registra, por turno, terrenos em campo/na mão, mana disponível/gasta, mão e se houve land drop; o controle "a regra padrão reproduz o lote anterior jogo a jogo" passou (True).
- **Regras de mão what-if** (`sim_atual_std_mao_*`): `dois_terrenos` = manter toda mão de 7 com ≥ 2 terrenos; `sempre` = nunca dar mulligan. Só trocam `should_keep` no módulo carregado.
- **Site:** `orquestracao/site_playwright/` (`run500c.js`, `run_meg.sh`, a lista importada `megatron_import_plain.txt` = `lista-exportacao.txt` sem as linhas `//`, 100 cartas); três rodadas `m1`, `m2`, `m3`; texto e HTML de cada aba guardados comprimidos em `dados/site/`. As imagens (`.png`) não foram arquivadas.
- **Hipergeométrica, estrutura e probabilidade em duas partidas:** `orquestracao/hiper_e_duas_partidas.py`, `orquestracao/estrutura_deck.py` (lê `lista.md` e `scryfall-cache/oracle-cache.json`; 100 nomes resolvidos, 0 faltando).

## Mapa arquivo → o que é → status → saída que o usa

| arquivo | o que é | status | saída |
|---|---|---|---|
| `dados/sim/sim_atual_std.json.xz`, `sim_atual_resil.json.xz` | simulador vivo, 10.000 partidas | usado | `resumos/resumo_sim_padrao_e_resil.md`, `comparacao_site_simulador.md`, `hiper_e_duas_partidas.txt` |
| `dados/sim/sim_pre_wip_std.json.xz`, `sim_pre_wip_resil.json.xz` | simulador sem a política WIP do T1 | usado (só o efeito pareado da política) | `resumos/pareado_wip.md` |
| `dados/sim/sim_atual_std_mao_dois_terrenos.json.xz`, `sim_atual_std_mao_sempre.json.xz` | what-if de regra de mão | usado | `resumos/resumo_sim_regra_de_mao.md`, `hiper_e_duas_partidas.txt` |
| `dados/site/m1`, `m2`, `m3` | texto do relatório e das abas do site | usado | `resumos/site_extrai.txt`, `comparacao_site_simulador.md` |
| `orquestracao/medir_terrenos.py`, `rodar_sim.sh` | gera os brutos do simulador | usado | — |
| `orquestracao/extrai_site.py` | regex do relatório do site (adaptado do `extrai_site.py` do Vihaan) | usado | `resumos/site_extrai.txt` |
| `orquestracao/comparar.py`, `resumir.py`, `pareado_wip.py`, `hiper_e_duas_partidas.py`, `estrutura_deck.py` | tabelas | usado | `resumos/*` |
| `orquestracao/verificar_reproducao.sh` | verificação (hashes, `xz -t`, `cmp` de cada tabela, re-simulação) | usado | stdout |
| `codigo/megatron_goldfish_v1_ANTES_21e0315.py` | cópia do simulador antes da política WIP | usado | — |

## Números principais (fonte: `resumos/`)

**Site × simulador** (`comparacao_site_simulador.md`; site = média das 3 rodadas de 500, entre colchetes min–max):

| métrica | site | simulador padrão | simulador resiliência |
|---|---|---|---|
| partidas com mulligan | 49% [47–54] | 46,5% | 46,5% |
| falta de land drop até o T4 | 22,3% [21–25] | 19,2% | 19,9% |
| turnos sem terreno até o T6 (média) | 0,97 [0,94–1,02] | 0,86 | 0,94 |
| land screw (2+ dos 5 primeiros turnos) | 14,7% [13–17] | 12,7% | 13,3% |
| todos os terrenos jogados até o T6 | 47,3% [45–49] | 48,7% | 43,6% |
| terrenos em campo no fim do T6 | 5,17 | 5,25 | 5,15 |
| terrenos em campo + na mão no fim do T8 | 6,57 | 7,66 | 7,02 |
| 1ª conjuração do comandante (turno médio) | 5,8 [5,7–5,8] | 3,94 | 4,09 |

- **Onde os dois divergem (e o que NÃO sei):** (a) o simulador vê ≈ 1,1 terreno a mais (campo + mão) no T8 que o site; não investiguei a causa; (b) **a 1ª conjuração do comandante:** o Megatron custa `{3}{R}{W}{B}` (MV 6) ou `{1}{R}{W}{B}` (4 de mana) pelo "More Than Meets the Eye" (oráculo no cache). O site diz que "a mana para o custo dele estava lá no T5,5" e a própria tabela de mana do site só chega a 6 por volta do T5, o que é **compatível com o site precificar o comandante em 6**; é inferência minha, não li o código do site; (c) "flood" tem definições diferentes (site 4,7%; simulador 8,6% com a mana gasta do simulador).
- **Simulador, mulligans:** ≥ 1 em 46,6% [45,6; 47,5], ≥ 2 em 21,3%, ≥ 3 em 9,8%; terrenos na mão de abertura 3,18; 2 terrenos em 17,4% das aberturas.
- **Curva (`estrutura_deck.txt`):** 65 magias sem o comandante, soma de MV 281, média 4,323; MV 1: 7, 2: 12, 3: 16, 4: 4, 5: 8, 6: 5, 7: 1, 8: 4, 9: 6, 11: 1, 12: 1; terrenos que entram virados: Myriad Landscape, Nomad Outpost, Rocky Tar Pit, Sunlit Marsh, Susur Secundi (+ Smoldering Marsh condicional) e 2 buscas (Evolving Wilds, Terramorphic Expanse) que trazem um terreno virado.
- **Hipergeométrica pura** (99 cartas, 34 terrenos, sem mulligan nem ramp, compra no T1): nenhum land drop perdido até T3 73,7%, T4 56,3%, T5 39,4%, T6 25,4%, T8 8,5%; o mulligan e o ramp/busca do simulador sobem isso para 93,8 / 80,8 / 63,7 / 48,7 / 26,7% (`hiper_e_duas_partidas.txt`).
- **Política WIP do T1 no Megatron (pareado, N = 10.000):** 97,8% das partidas com tabela por turno idêntica; comandante até o T3 +0,44 ±0,13 pontos (padrão), +0,41 ±0,13 (resiliência); até o T4, diferença dentro do ruído; **a política não explica o que ele sentiu** (`pareado_wip.md`).

## O que NÃO foi verificado (Regra #7)

- Nada do que aconteceu nas duas partidas reais (não tenho o log nem o relato detalhado); "duas partidas independentes" é premissa minha.
- As classes sistêmicas da Regra #10 **não foram reexecutadas** (`audit_*`, determinismo com 3 `PYTHONHASHSEED`, regressão de 20.000 partidas, bit-identidade): o simulador não foi alterado, mas o medidor só provou 0 exceções e o controle "regra padrão reproduz o lote" em N = 10.000 × 6 lotes.
- A política WIP `T1_TAPPED_LAND_FIRST` continua **não validada** para o Megatron (Regra 23 só vale para o Tam); a comparação `atual` × `pre_wip` só mede o efeito dela sobre terreno e comandante.
- O simulador é goldfish solo com proxy de oponentes: comandante removido, descarte e pressão de mesa só existem no modo de resiliência e de forma simplificada (Regra #5); **o site também é simplificado** (precons, bot próprio).
- Não investiguei por que o simulador vê mais terrenos que o site no T8 nem se o site precifica o comandante em 6; "flood" dos dois não é a mesma definição.
- Não medi o efeito de adicionar terrenos (35–37) nem qual carta sairia: **não foi pedido e não mexo na lista**; uma troca passaria pela Regra #4 (motores, combos, Spellbook antes/depois) e pela regra 10 do usuário (curva, estrutura, A/B).
- As 3 rodadas do site e o simulador são aproximações do que um jogador real faz (mulligan, ordem de jogadas, leitura do comandante).

## Reprodução

```
cd megatron-tyrant-mardu/resultados-ab/2027-01-02-mesa-real-terrenos
bash orquestracao/verificar_reproducao.sh      # hashes, xz -t, cmp de cada tabela, re-simulação do simulador vivo
bash orquestracao/rodar_sim.sh <pasta_saida>   # regenera os 4 lotes principais (atual/pre_wip × std/resil)
python3 -s orquestracao/medir_terrenos.py atual std 10000 10 <saida.json.xz> 3000000 3 dois_terrenos   # regra de mão what-if
python3 -I orquestracao/comparar.py            # tabela site × simulador
```

O resultado da verificação está no fim deste arquivo, na seção **Verificação**.

## Verificação (2027-01-02)

- `bash orquestracao/verificar_reproducao.sh`, dentro da árvore do repositório: **42 conferências ok, 0 falhas** (saída em `resumos/verificacao.txt`): `SHA256SUMS`, `xz -t` dos 33 brutos, `cmp` byte a byte das 7 tabelas regeradas dos `.json.xz`/`.xz`, e a **re-simulação do simulador vivo** (10.000 partidas, sementes 3.000.000+i) igual ao bruto `sim_atual_std` jogo a jogo. `SHA256SUMS` não cobre `LEIAME.md`, ele mesmo nem `resumos/verificacao.txt` (o resultado da verificação entra depois).
- **Controle de corte:** numa cópia da pasta com uma célula de `resumos/pareado_wip.md` adulterada, a verificação acusou `FALHA cmp pareado_wip.md` (e a de `SHA256SUMS`); a cópia só roda com `SEM_RESIM=1` e **fora da árvore do repositório falha por construção** em `estrutura_deck.txt` (o script lê `lista.md` e o cache por caminho relativo à raiz): **rode sempre de dentro do repositório**. Uma 1ª tentativa de controle, sem `SEM_RESIM`, travou na re-simulação porque a cópia não tem o simulador vivo; parei por PID e refiz.
- **Não conferido:** reprodução dos brutos DO SITE (o site não é determinístico; a tabela é função só do texto arquivado); imagens (`.png`) do site não arquivadas.
