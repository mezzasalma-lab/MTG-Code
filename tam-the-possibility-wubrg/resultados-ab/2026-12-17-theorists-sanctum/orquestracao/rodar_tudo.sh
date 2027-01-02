#!/bin/bash
# Orquestracao da rodada "Theorist's Sanctum no Tam" (2026-12-17). Cada etapa grava o log em logs/ e um sinal em ../dados/ ou ../resumos/ (nunca pgrep -f).
# Retomavel: o A/B pula arquivo ja' pronto. NAO editar tam_goldfish_v1.py enquanto isto roda.
cd "$(dirname "$0")" || exit 1
L=logs
python3 valida_sanctum.py smoke > $L/smoke.log 2>&1
python3 ab_sanctum.py run 2000 1000000 todos principal sensibilidade >> $L/ab_2000.log 2>&1
echo "ab2000 $(date -u +%H:%M:%S)" >> $L/sinais.txt
python3 valida_sanctum.py bitid 20000 20000 > $L/bitid.log 2>&1
echo "bitid $(date -u +%H:%M:%S)" >> $L/sinais.txt
python3 valida_sanctum.py reg 20000 20000 > $L/reg.log 2>&1
echo "reg $(date -u +%H:%M:%S)" >> $L/sinais.txt
python3 ab_sanctum.py run 10000 3000000 todos principal sensibilidade >> $L/ab_10000.log 2>&1
echo "ab10000 $(date -u +%H:%M:%S)" >> $L/sinais.txt
touch ../dados/.rodada_pronta
