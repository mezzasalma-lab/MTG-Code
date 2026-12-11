# Goldfish manual #7 do Tam (jogado pelo usuário no playtester do Archidekt) — 2026-12-11

> **STATUS: ABERTA — aguardando as respostas do usuário às 8 dúvidas (`dados/duvidas_a_enviar_2026-12-11.txt`).** Pela instrução permanente dele (*"me pergunte qq dúvida antes de começar a compilar qq coisa"*), **nada foi compilado**: não há replay, teste dirigido nem comparação com o simulador. Só o bruto, resumos mecânicos do bruto, as rulings lidas ao vivo e as perguntas.

**O que é:** mão inicial (foto, 7 cartas, Mulligan (0), Interaction simulator On) e o log do playtester colado pelo usuário **sem nenhum texto** (a mensagem é só o JSON): **6 blocos, T1 a T6** (9, 6, 8, 13, 31 e 87 eventos). `lista.md` sem troca. Mesa de 4 (3 oponentes): o Undergrowth Stadium entra desvirado.

## Erros meus nesta rodada (declarados)

1. Na 1ª resposta tratei o **Undergrowth Stadium como terreno que entra virado** e escrevi que a Tam só seria possível a partir do T4. Errado: o usuário corrigiu (*"Vc errou, Undergrowth Stadium entra desvirado em um jogo tipico de commander com 3 oponentes!"*), a documentação do Tam já dizia mesa de 4 e eu não a li (Regra 11 e Regra 12 de `references/user-standing-rules.md`). No log a Tam sai no T3.
2. Comecei a **analisar o log antes de lhe perguntar as dúvidas** e antes de reler as regras permanentes. Corrigido: li `user-standing-rules.md`, a documentação do Tam e as rulings; o que sobrou é pergunta.

## Arquivos

| arquivo | o que é | status |
|---|---|---|
| `dados/mao_inicial.txt` | a mão da foto, transcrita por mim (a imagem chegou embutida e **não foi salva**) | transcrição |
| `dados/mensagem_usuario_original.txt` e `dados/goldfish_manual_7_bruto.json` | o log inteiro como chegou (80.088 bytes; idênticos entre si, extraídos do transcript da sessão, linha 1908) | bruto, intocado |
| `dados/rulings_ao_vivo.json` | oráculo e rulings (Scryfall, 2026-12-11) das 18 cartas relevantes; `orquestracao/rulings_ao_vivo.py` | bruto da API; não reproduz offline |
| `dados/correcoes_do_usuario_2026-12-11.txt` | as 3 correções dele, literais | bruto |
| `dados/duvidas_a_enviar_2026-12-11.txt` | as 8 perguntas enviadas | usado |
| `resumos/eventos_compactos.txt` (de `orquestracao/eventos_compactos.py`) | um evento por linha, só do bruto, sem interpretar | usado |
| `resumos/fatos_das_duvidas.txt` (de `orquestracao/fatos_das_duvidas.py`) | os fatos do bruto em que cada pergunta se apoia | usado |
| `resumos/rulings_ao_vivo_contagem.txt` | nº de rulings por carta | usado |

Todas as cartas do log (24 distintas, fora fichas) já têm oráculo no `scryfall-cache/oracle-cache.json`.

## O que NÃO foi feito

Replay no simulador, testes dirigidos, contas de mana por turno, comparação com o `lista.md` e qualquer conclusão sobre erros do usuário: tudo depende das respostas.
