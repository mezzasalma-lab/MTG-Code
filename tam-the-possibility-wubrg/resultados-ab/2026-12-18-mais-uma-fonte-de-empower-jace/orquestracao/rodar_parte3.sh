#!/bin/bash
# Parte 3 (Avatar of Burgeoning Echoes e Way of the Cryomancer): N=2.000 nos 3 modos; base e inerte_* ja' existem (arquivos .pronto_ pulados). Sinal em logs/sinais.txt (nunca pgrep -f).
D="$(cd "$(dirname "$0")" && pwd)"; L="$D/logs"
python3 -I "$D/ab_empower.py" "$D/config4.json" run 2000 1000000 todos todas >> "$L/ab3_2000.log" 2>&1
echo "ab3_2000 $(date -u +%H:%M:%S)" >> "$L/sinais.txt"
