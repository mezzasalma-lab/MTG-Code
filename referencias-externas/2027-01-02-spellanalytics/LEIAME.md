# spellanalytics.com: o que o site documenta sobre como analisa decks (lido em 2027-01-02)

Pedido do usuário (2027-01-02): *"Vc consegue acessar o site spellanalytics.com? Olha o que ele faz para analisar os decks!!!"*.
Este arquivo guarda **o que o site diz de si mesmo**; nada aqui foi verificado por mim contra o comportamento real dos bots.

## Como foi lido
- `curl` (agente padrão `Mozilla/5.0`, sem cookie, sem enviar deck nem nenhum dado do usuário) em 2027-01-02, ~04:30 UTC. HTTP 200 nas 5 páginas.
- **Só o HTML estático.** O site é um aplicativo que roda no navegador (a página de privacidade diz que os bots jogam no navegador e que só a lista de cartas do deck sobe ao servidor, em 5 casos). **Nenhum deck foi colado, nenhum teste foi rodado, nenhum cartão de resultado foi visto por mim.**
- Páginas: `index`, `how-we-test.html`, `calibration.html`, `privacy.html`, `whats-new.html`, mais `docs/calibration.json` (o arquivo que a página de calibração carrega).

## Mapa dos arquivos
| arquivo | o que é |
|---|---|
| `dados/*.html.xz` | HTML bruto de cada página (`xz -9`); `cmp` com o baixado: igual nas 5 |
| `dados/calibration.json` | `{"version": 1, "updated": "", "games": []}`: **0 jogos reais registrados** nesse dia |
| `dados/home_cabecalhos_http.txt` | cabeçalhos HTTP da página inicial |
| `resumos/*.txt` | texto visível de cada página, gerado por `orquestracao/strip.py` |
| `SHA256SUMS` | `sha256sum -c SHA256SUMS` |

Reprodução dos textos: `xz -dc dados/how-we-test.html.xz > /tmp/x.html && python3 -I orquestracao/strip.py /tmp/x.html /tmp/x.txt && cmp /tmp/x.txt resumos/how-we-test.txt` (feito para as 5 páginas: `cmp` igual).

## O que o site afirma (páginas dele; números dele, não conferidos)
- **Teste:** 500 jogos de 4 jogadores por teste (2.000 para "número mais firme"), 40 de vida, 21 de dano de comandante, no máximo 40 turnos; **os 3 oponentes saem de 25 precons**, sorteados pela semente do jogo; duas versões de uma lista são comparadas **nos mesmos jogos** (mesmos oponentes, assentos e embaralhamentos).
- **Bots:** atacam, bloqueiam, removem, contramagiam, protegem e reanimam; **sem pilha** (cada remoção ou wipe recebe uma única resposta de quem é atingido), sem política, sem blefe, nunca olham cartas escondidas; mulligan por nota fixa da mão, nunca abaixo de 5 cartas; combos conhecidos (9.913, do Commander Spellbook) viram "estado" em vez de serem jogados.
- **Cobertura:** 85,7% das 32.654 cartas legais "totalmente jogadas" nos jogos de 4, 999 das 1.000 mais jogadas; "carta que os bots não jogam conta como nada, então todo resultado é um piso". Concordância de 92,6% com o XMage **na leitura das linhas das cartas** (não em resultados de jogo).
- **Saídas do cartão do deck:** jogos ganhos ± margem (25% é a parte justa numa mesa de 4), *Power* (≈100 = precon, ≥300 = Bracket 5 antigo), mana por turno, cinco barras com cortes fixos (base de mana, consistência, eficiência, interação, condições de vitória), **impacto de cada carta** = win% nos jogos em que a carta foi vista até o T6 menos win% nos que não foi, só jogos em que você ainda estava vivo, banda de 95%, mínimo de 30 jogos de cada lado, "não prova que a carta ganhou o jogo"; lista ordenada de mudanças e sugestões (EDHREC); "Your game plan" (plano que o usuário corrige e os bots passam a jogar).
- **Definições das barras** (texto dele): consistência = mão com no máximo 1 mulligan e sem *land screw* (sem terreno para jogar em 2 ou mais dos 5 primeiros turnos) nem *flood* (turno 5 a 8 terminando com 2+ terrenos na mão e 3+ de mana sem uso); eficiência = parte do mana dos turnos 2 a 6 que foi gasta; base de mana = jogos em que os turnos 1 a 5 passaram sem magia esperando cor ou terreno virado.

## Limites do que li (Regra #7)
- **Calibração:** `docs/calibration.json` tinha `games: []` em 2027-01-02, e a página diz que serão "poucos jogos, da pessoa que constrói o site". **Não há, nesse dia, evidência publicada de que o win% previsto bate com jogos reais.**
- Não sei quais cartas dos nossos decks os bots jogam por inteiro; não rodei nenhuma lista lá.
- Não li as páginas `strategies`, `creators`, `rules`, `about`, `terms` nem o código do site.
- O cabeçalho da página `how-we-test` traz "Numbers from Oct 24, 2026" e, mais abaixo, "measured 2027-01-02": a página mistura datas.
