#!/bin/bash
# Continuacao de rodar_tudo.sh (2026-12-17). O rodar_tudo.sh original (smoke -> A/B N=2000 nos 3 modos -> bitid -> reg -> A/B N=10000 nos 3 modos) foi INTERROMPIDO como lancador
# (o processo `ab_sanctum.py run 2000 ...` que ele havia iniciado continuou ate' o fim) para reduzir o N=10000 a dois modos (padrao e resiliencia; o perfil playtester fica so' em N=2000).
# Motivo: o tempo; a CPU (4 nucleos) e' dividida com o lote do Hei Bai. Declarado no LEIAME. NAO editar tam_goldfish_v1.py enquanto isto roda.
cd "$(dirname "$0")" || exit 1
L=logs
# espera o fim do A/B N=2000 (ultimo arquivo do ultimo modo)
until [ -f ../dados/.pronto_ab_N2000_s1000000_playtester__baxter__so_main2 ]; do sleep 20; done
echo "ab2000 $(date -u +%H:%M:%S)" >> $L/sinais.txt
python3 valida_sanctum.py bitid 20000 20000 > $L/bitid.log 2>&1
echo "bitid $(date -u +%H:%M:%S)" >> $L/sinais.txt
python3 valida_sanctum.py reg 20000 20000 > $L/reg.log 2>&1
echo "reg $(date -u +%H:%M:%S)" >> $L/sinais.txt
python3 ab_sanctum.py run 10000 3000000 padrao principal sensibilidade >> $L/ab_10000.log 2>&1
python3 ab_sanctum.py run 10000 3000000 resiliencia principal sensibilidade >> $L/ab_10000.log 2>&1
echo "ab10000 $(date -u +%H:%M:%S)" >> $L/sinais.txt
touch ../dados/.rodada_pronta
