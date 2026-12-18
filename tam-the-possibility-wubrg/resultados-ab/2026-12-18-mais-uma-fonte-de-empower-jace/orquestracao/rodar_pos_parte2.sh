#!/bin/bash
# Espera o lote da parte 2 (PID dado em $1) acabar e roda a CALIBRACAO (config3.json: tirar cada uma das 10 fontes atuais de Empower Jace), N=2.000 nos 3 modos. Sinal em logs/sinais.txt (nunca pgrep -f).
D="$(cd "$(dirname "$0")" && pwd)"; L="$D/logs"
while kill -0 "$1" 2>/dev/null; do sleep 10; done
echo "ab2_2000 $(date -u +%H:%M:%S)" >> "$L/sinais.txt"
python3 -I "$D/ab_empower.py" "$D/config3.json" run 2000 1000000 todos todas >> "$L/cal_2000.log" 2>&1
echo "cal2000 $(date -u +%H:%M:%S)" >> "$L/sinais.txt"
