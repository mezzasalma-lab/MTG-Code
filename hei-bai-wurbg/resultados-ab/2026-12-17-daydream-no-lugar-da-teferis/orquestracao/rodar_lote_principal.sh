#!/bin/bash
# Lote principal do A/B "Daydream no lugar da Teferi's Protection" (2026-12-17): N=10.000, sementes 7.100.000+, os dois modos.
#  A) motor novo (`depois`, 14 chaves ligadas): base + spec `teferis` (13 trocas no slot da Teferi's) + `controles` (blank de cada um dos 4 Game Changers)
#  B) motor de 2026-12-16 (`motor_1216` = as 7 chaves novas desligadas = snapshot HEAD a44b5d9): as MESMAS variantes, nas MESMAS sementes (pareamento entre motores)
# Retoma de onde parou (`ab_hei_bai.py run` pula arquivo existente). Sinal: ../dados/.lote_principal_pronto (nunca `pgrep -f`).
cd "$(dirname "$0")" || exit 1
rm -f ../dados/.lote_principal_pronto
for CH in depois motor_1216; do
  python3 -I ab_hei_bai.py run 10000 7100000 ambos $CH base teferis controles || { echo "FALHOU $CH" > ../dados/.lote_principal_falhou; exit 1; }
done
date -u +%FT%TZ > ../dados/.lote_principal_pronto
