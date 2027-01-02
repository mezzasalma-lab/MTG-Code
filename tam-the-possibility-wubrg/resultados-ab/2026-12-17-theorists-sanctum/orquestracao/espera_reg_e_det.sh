#!/bin/bash
# Espera o sinal "reg" (arquivo, nunca pgrep -f) e so' entao roda o determinismo (3 PYTHONHASHSEED x 1.500 sementes x 2 modos).
S=/home/user/MTG-Code/tam-the-possibility-wubrg/resultados-ab/2026-12-17-theorists-sanctum/orquestracao/logs/sinais.txt
until grep -q '^reg ' "$S" 2>/dev/null; do sleep 30; done
bash /home/user/MTG-Code/tam-the-possibility-wubrg/resultados-ab/2026-12-17-theorists-sanctum/orquestracao/rodar_determinismo.sh
