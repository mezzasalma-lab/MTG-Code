#!/bin/bash
# 2o REINICIO/RECICLAGEM DO CONTEINER (processos mortos entre 22:06 e 22:51 UTC de 2026-12-17; `up 0 min` as 22:51): a regressao `reg 20000 20000` JA' tinha fechado (sinal `reg 22:04:21`, resumos/regressao_20000.txt, 12 linhas, 0 excecoes) e fica como esta'.
# Refaz do zero o que morreu: o determinismo (3 PYTHONHASHSEED x 1.500 sementes x 2 modos, 2 configuracoes) e o A/B N=10000, agora com os lotes PRINCIPAIS (padrao, resiliencia) antes das SENSIBILIDADES (retoma: pula arquivo com sinal `.pronto_`).
# NAO editar tam_goldfish_v1.py enquanto isto roda.
cd "$(dirname "$0")" || exit 1
L=logs
bash rodar_determinismo.sh >> $L/det2.log 2>&1
python3 ab_sanctum.py run 10000 3000000 padrao principal >> $L/ab_10000.log 2>&1
python3 ab_sanctum.py run 10000 3000000 resiliencia principal >> $L/ab_10000.log 2>&1
echo "ab10000_principal $(date -u +%H:%M:%S)" >> $L/sinais.txt
python3 ab_sanctum.py run 10000 3000000 padrao sensibilidade >> $L/ab_10000.log 2>&1
python3 ab_sanctum.py run 10000 3000000 resiliencia sensibilidade >> $L/ab_10000.log 2>&1
echo "ab10000 $(date -u +%H:%M:%S)" >> $L/sinais.txt
touch ../dados/.rodada_pronta
