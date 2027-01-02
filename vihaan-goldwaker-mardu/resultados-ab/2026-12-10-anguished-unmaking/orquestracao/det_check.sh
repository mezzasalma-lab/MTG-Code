#!/bin/bash
# Determinismo entre processos (CLAUDE.md, Regra #10, item 3): o A/B de 1.500 sementes x 11 variantes x 2 modos com 3 PYTHONHASHSEED diferentes tem de dar os MESMOS dados brutos, campo a campo.
# NAO usa `python3 -I` (o -I ignora PYTHONHASHSEED). Uso: bash det_check.sh   (de dentro de orquestracao/)
set -e
cd "$(dirname "$0")"
T=$(mktemp -d)
for modo in padrao resiliencia; do
  for h in 0 1 12345; do
    PYTHONHASHSEED=$h UNM_MODO=$modo UNM_RAW=$T/raw_${modo}_$h python3 unm_ab.py 1500 > /dev/null
  done
  for h in 1 12345; do
    if cmp -s <(xz -dc $T/raw_${modo}_0.json.xz) <(xz -dc $T/raw_${modo}_$h.json.xz); then echo "modo $modo: PYTHONHASHSEED 0 x $h IDENTICO ($(xz -dc $T/raw_${modo}_0.json.xz | wc -c) bytes de dados brutos)"; else echo "modo $modo: PYTHONHASHSEED 0 x $h DIVERGE"; exit 1; fi
  done
done
rm -rf "$T"
