#!/bin/bash
# Refaz, com o simulador VIVO (politica de terreno do T1 ligada, Regra 23), os replays e a medicao descritiva do goldfish manual #7
# e guarda as saidas em ../resumos/manual7_com_politica_nova/ . Os scripts sao os da pasta do manual #7 (nao copiados; estao no repositorio).
# As saidas ORIGINAIS do manual #7 (simulador a62dc75) ficam intactas em ../../2026-12-11-goldfish-manual-7/resumos/ .
# Uso: bash replay_manual7_politica_nova.sh   (~2 min)
cd "$(dirname "$0")"
M7=../../2026-12-11-goldfish-manual-7/orquestracao
OUT="$(pwd)/../resumos/manual7_com_politica_nova"
mkdir -p "$OUT"
cd "$M7" || exit 1
for n in 1 2 3; do PYTHONHASHSEED=0 python3 -I replay_manual_7.py $n > "$OUT/replay_semente_$n.txt" 2>&1; done
for cfg in "padrao default" "resiliencia default" "resiliencia playtester"; do set -- $cfg; PYTHONHASHSEED=0 python3 -I replay_escala_7.py 300 $1 $2 > "$OUT/replay_escala_300_$1_$2.txt" 2>&1; done
for m in padrao resiliencia; do PYTHONHASHSEED=0 python3 -I mede_terreno_libera_magia.py 2000 $m > "$OUT/mede_terreno_libera_magia_$m.txt" 2>&1; done
echo "fim $(date -u +%H:%M:%S)" > "$OUT/status.txt"
