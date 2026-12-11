#!/usr/bin/env bash
# Descomprime os .xz de dados/ para um diretório de trabalho (padrão: ./descomprimido). Uso: bash descomprimir.sh [destino]
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; DEST="${1:-$AQUI/descomprimido}"
mkdir -p "$DEST"
for f in "$AQUI"/dados/*.xz; do xz -dc "$f" > "$DEST/$(basename "${f%.xz}")"; done
echo "descomprimido em $DEST"
