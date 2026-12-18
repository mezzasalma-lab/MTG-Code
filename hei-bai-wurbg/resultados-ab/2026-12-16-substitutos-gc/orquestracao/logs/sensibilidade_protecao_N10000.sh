#!/bin/bash
set -e
cd /home/user/MTG-Code/hei-bai-wurbg/resultados-ab/2026-12-16-substitutos-gc/orquestracao
for K in prot_off prot_leftover prot_free; do
  python3 -I ab_hei_bai.py run 10000 7000000 ambos "$K" controles
done
echo ok > /tmp/claude-0/s/116410532163/scratchpad/hb/sens_prot.done
