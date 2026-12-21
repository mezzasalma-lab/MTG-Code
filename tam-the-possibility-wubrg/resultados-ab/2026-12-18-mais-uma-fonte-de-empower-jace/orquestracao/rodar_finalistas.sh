#!/bin/bash
# Finalistas em N=10.000 (config5.json: 27 variantes, modos padrao e resiliencia; sementes 3.000.000..). Retoma de onde parou (pula `.pronto_*`). Sinal em logs/sinais.txt (nunca pgrep -f).
D="$(cd "$(dirname "$0")" && pwd)"; L="$D/logs"
echo "ab5_10000 inicio $(date -u +%H:%M:%S)" >> "$L/sinais.txt"
python3 -I "$D/ab_empower.py" "$D/config5.json" run 10000 3000000 todos todas >> "$L/ab5_10000.log" 2>&1
echo "ab5_10000 fim $(date -u +%H:%M:%S)" >> "$L/sinais.txt"
