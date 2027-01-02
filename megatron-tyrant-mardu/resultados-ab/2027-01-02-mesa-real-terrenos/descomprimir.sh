#!/bin/bash
# Descomprime os brutos (.xz) ao lado dos originais, sem apagar nada. Uso: bash descomprimir.sh
cd "$(dirname "$0")" && find dados -name '*.xz' | while read -r f; do xz -dk "$f" 2>/dev/null || true; done; echo ok
