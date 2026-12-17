#!/bin/bash
set -e
cd /home/user/MTG-Code/hei-bai-wurbg/resultados-ab/2026-12-16-substitutos-gc/orquestracao
F="jukai_naturalist,fellwar_stone,rampant_growth,eidolon_of_blossoms,setessan_champion,sanctum_of_tranquil_light,honden_of_infinite_rage,go_shintai_of_boundless_vigor,cloudshift"
python3 -I ab_hei_bai.py run 10000 7000000 resiliencia prot_leftover "finalistas:teferi_s_protection:$F"
echo ok > /tmp/claude-0/s/116410532163/scratchpad/hb/sens_leftover_cand.done
