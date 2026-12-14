#!/bin/bash
# Validacao da politica do T1 (Regra 23 estendida) de UM deck (CLAUDE.md Regras #1 e #10). Uso: bash rodar_tudo.sh  (dentro de <deck>/resultados-ab/2026-12-14-politica-terreno-t1/orquestracao/)
# NAO edite o simulador enquanto roda (re-simula o arquivo VIVO). Espera o sinal ESPERA (arquivo com "tudo fim") antes de comecar, para nao disputar os 4 nucleos. Saidas em ../resumos/ e ../dados/.
cd "$(dirname "$0")" || exit 2
R=$(cd .. && pwd); ST="$R/resumos/status.txt"; LOG="$R/resumos/log_driver.txt"
DECK=$(basename "$(cd ../../.. && pwd)"); SIMF=$(python3 -I -c "import json;print(json.load(open('config.json'))['sim'])"); TURNS=$(python3 -I -c "import json;print(json.load(open('config.json'))['turns'])")
EXTRA=$(python3 -I -c "import json;e=json.load(open('config.json')).get('extra');print('' if e is None else json.dumps(e))")
if [ -n "$ESPERA" ]; then while ! grep -q "tudo fim" "$ESPERA" 2>/dev/null; do sleep 30; done; fi
: > "$ST"; : > "$LOG"
marca() { echo "$(date -u +%H:%M:%S) $1" >> "$ST"; }
marca "inicio"
python3 driver.py config.json smoke >> "$LOG" 2>&1;           marca "smoke fim"
python3 driver.py config.json ab >> "$LOG" 2>&1;              marca "ab fim"
python3 driver.py config.json reg 20000 >> "$LOG" 2>&1;       marca "regressao fim"
for k in 0 1 2 3; do
  PYTHONHASHSEED=0 python3 bitident_t1.py 5000 $((5000000 + k * 5000)) > "$R/resumos/bitident_chunk_$k.txt" 2>&1 &
done
wait; cat "$R"/resumos/bitident_chunk_*.txt > "$R/resumos/bitident_20000.txt"; marca "bitident fim"
( cd /home/user/MTG-Code/varredura-2026-10-05/scripts && bash det_check.sh "$DECK" "$SIMF" "$TURNS" 1500 "$EXTRA" ) > "$R/resumos/determinismo.txt" 2>&1; marca "determinismo fim"
marca "tudo fim"
