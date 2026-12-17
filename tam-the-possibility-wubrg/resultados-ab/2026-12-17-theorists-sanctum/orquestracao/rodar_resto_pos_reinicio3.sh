#!/bin/bash
# 3o reinicio do conteiner (2026-12-17 ~23:32 UTC, pausa por limite de uso): o determinismo ja fechou (sinal `det` 22:55:23) e 6 dos 26 brutos de N=10.000 ja tinham sinal `.pronto_`.
# O ab_sanctum.py e' retomavel por sinal `.pronto_`: refaz so' o que falta. NAO edite tam_goldfish_v1.py enquanto isto roda.
cd "$(dirname "$0")" || exit 1
L=logs
python3 ab_sanctum.py run 10000 3000000 padrao principal >> $L/ab_10000.log 2>&1
python3 ab_sanctum.py run 10000 3000000 resiliencia principal >> $L/ab_10000.log 2>&1
echo "ab10000_principal $(date -u +%H:%M:%S)" >> $L/sinais.txt
python3 ab_sanctum.py run 10000 3000000 padrao sensibilidade >> $L/ab_10000.log 2>&1
python3 ab_sanctum.py run 10000 3000000 resiliencia sensibilidade >> $L/ab_10000.log 2>&1
echo "ab10000 $(date -u +%H:%M:%S)" >> $L/sinais.txt
touch ../dados/.rodada_pronta
