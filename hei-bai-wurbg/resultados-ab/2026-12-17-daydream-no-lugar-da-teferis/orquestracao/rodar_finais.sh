#!/bin/bash
# Finais N=10.000 (sementes 7.000.000..7.009.999), os dois modos, chaves `depois`. Uso: bash rodar_finais.sh <arquivo_de_sinal>
# base + controles (cada corte -> blank do mesmo tipo/custo) + 9 finalistas nos 4 cortes (as 9 melhores da triagem N=2.000, escolhidas ANTES de ver o lote final).
set -e
cd "$(dirname "$0")"
SINAL="$1"
F="jukai_naturalist,fellwar_stone,rampant_growth,eidolon_of_blossoms,setessan_champion,sanctum_of_tranquil_light,honden_of_infinite_rage,go_shintai_of_boundless_vigor,cloudshift"
python3 -I ab_hei_bai.py run 10000 7000000 ambos depois base controles \
  "finalistas:aura_shards:$F" "finalistas:displacer_kitten:$F" "finalistas:seedborn_muse:$F" "finalistas:teferi_s_protection:$F"
echo ok > "$SINAL"
