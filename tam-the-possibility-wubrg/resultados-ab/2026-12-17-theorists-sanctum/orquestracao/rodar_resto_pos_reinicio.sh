#!/bin/bash
# Continuacao de rodar_resto.sh depois do REINICIO DO CONTEINER (2026-12-17 21:13 UTC), que derrubou a regressao `reg 20000 20000` (iniciada 19:54, sem saida gravada) e as esperas.
# O A/B N=2000 (sinal ab2000, 19:22:50) e a bit-identidade (sinal bitid, 19:54:17) JA' tinham fechado e ficam como estao. Aqui: reg -> sinal -> A/B N=10000 (padrao e resiliencia) -> sinal -> .rodada_pronta.
# NAO editar tam_goldfish_v1.py enquanto isto roda.
cd "$(dirname "$0")" || exit 1
L=logs
python3 valida_sanctum.py reg 20000 20000 > $L/reg.log 2>&1
echo "reg $(date -u +%H:%M:%S)" >> $L/sinais.txt
python3 ab_sanctum.py run 10000 3000000 padrao principal sensibilidade >> $L/ab_10000.log 2>&1
python3 ab_sanctum.py run 10000 3000000 resiliencia principal sensibilidade >> $L/ab_10000.log 2>&1
echo "ab10000 $(date -u +%H:%M:%S)" >> $L/sinais.txt
touch ../dados/.rodada_pronta
