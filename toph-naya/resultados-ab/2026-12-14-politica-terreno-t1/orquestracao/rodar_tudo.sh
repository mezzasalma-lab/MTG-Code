#!/bin/bash
# Validacao da politica do T1 (Regra 23 estendida) de UM deck (CLAUDE.md Regras #1 e #10). Uso: bash rodar_tudo.sh  (dentro de <deck>/resultados-ab/2026-12-14-politica-terreno-t1/orquestracao/)
# NAO edite o simulador enquanto roda (re-simula o arquivo VIVO). Espera o sinal ESPERA (arquivo com "tudo fim") antes de comecar, para nao disputar os 4 nucleos. Saidas em ../resumos/ e ../dados/.
cd "$(dirname "$0")" || exit 2
R=$(cd .. && pwd); ST="$R/resumos/status.txt"; LOG="$R/resumos/log_driver.txt"
DECK=$(basename "$(cd ../../.. && pwd)"); SIMF=$(python3 -I -c "import json;print(json.load(open('config.json'))['sim'])"); TURNS=$(python3 -I -c "import json;print(json.load(open('config.json'))['turns'])")
EXTRA=$(python3 -I -c "import json;e=json.load(open('config.json')).get('extra');print('' if e is None else json.dumps(e))")
if [ -n "$ESPERA" ]; then while ! grep -q "tudo fim" "$ESPERA" 2>/dev/null; do sleep 30; done; fi
# RETOMA (opcional): smoke | ab | reg | bitident | det. Retoma a partir desse estagio, SEM apagar status.txt nem log_driver.txt (usar so depois de o conteiner reiniciar e derrubar a rodada; os estagios anteriores ja gravaram os brutos em ../dados/). Vazio = rodada inteira.
case "$RETOMA" in ""|smoke) INI=0;; ab) INI=1;; reg) INI=2;; bitident) INI=3;; det) INI=4;; *) echo "RETOMA invalido: $RETOMA" >&2; exit 2;; esac
if [ "$INI" -eq 0 ]; then : > "$ST"; : > "$LOG"; fi
marca() { echo "$(date -u +%H:%M:%S) $1" >> "$ST"; }
if [ "$INI" -eq 0 ]; then marca "inicio"; else marca "retomado a partir de '$RETOMA' (o conteiner reiniciou e derrubou a rodada)"; fi
[ "$INI" -le 0 ] && { python3 driver.py config.json smoke >> "$LOG" 2>&1;       marca "smoke fim"; }
[ "$INI" -le 1 ] && { python3 driver.py config.json ab >> "$LOG" 2>&1;          marca "ab fim"; }
[ "$INI" -le 2 ] && { python3 driver.py config.json reg 20000 >> "$LOG" 2>&1;   marca "regressao fim"; }
if [ "$INI" -le 3 ]; then
  for k in 0 1 2 3; do
    PYTHONHASHSEED=0 python3 bitident_t1.py 5000 $((5000000 + k * 5000)) > "$R/resumos/bitident_chunk_$k.txt" 2>&1 &
  done
  wait; cat "$R"/resumos/bitident_chunk_*.txt > "$R/resumos/bitident_20000.txt"; marca "bitident fim"
fi
( cd /home/user/MTG-Code/varredura-2026-10-05/scripts && bash det_check.sh "$DECK" "$SIMF" "$TURNS" 1500 "$EXTRA" ) > "$R/resumos/determinismo.txt" 2>&1; marca "determinismo fim"
marca "tudo fim"
