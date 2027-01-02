#!/bin/bash
# Roda a bateria do simulador para a comparacao com o site (4 lotes: {atual, pre_wip} x {std, resil}), N=10.000, 12 turnos, sementes 6.000.000+i.
# Uso: bash rodar_sim.sh <pasta_saida>   (escreve <saida>/sim_<variante>_<modo>.json.xz e o marcador <saida>/SIM_PRONTO)
set -u
OUT="$1"; AQUI="$(cd "$(dirname "$0")" && pwd)"; mkdir -p "$OUT"
for v in atual pre_wip; do for m in std resil; do
  python3 -I "$AQUI/comparar_site.py" $v $m 10000 12 "$OUT/sim_${v}_${m}.json.xz" 6000000 3 >> "$OUT/log_sim.txt" 2>&1
done; done
echo "fim $(date -u +%FT%TZ)" > "$OUT/SIM_PRONTO"
