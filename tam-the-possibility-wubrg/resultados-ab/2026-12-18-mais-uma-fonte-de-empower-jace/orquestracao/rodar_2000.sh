#!/bin/bash
# Orquestracao da rodada "mais uma fonte de Empower Jace no Tam" (2026-12-18), etapa 1: A/B N=2.000 (3 modos) e bit-identidade. Retomavel (o A/B pula arquivo ja' pronto).
# Cada etapa grava o log em logs/ e um sinal em logs/sinais.txt (nunca pgrep -f). NAO editar tam_goldfish_v1.py enquanto isto roda.
D="$(cd "$(dirname "$0")" && pwd)"
L="$D/logs"
python3 -I "$D/ab_empower.py" "$D/config.json" run 2000 1000000 todos todas >> "$L/ab_2000.log" 2>&1
echo "ab2000 $(date -u +%H:%M:%S)" >> "$L/sinais.txt"
python3 -I "$D/valida_empower.py" bitid 20000 20000 > "$L/bitid.log" 2>&1
echo "bitid $(date -u +%H:%M:%S)" >> "$L/sinais.txt"
