#!/usr/bin/env bash
# Descomprime os .xz de dados/ desta pasta E os da pasta irmã 2026-12-10-comparativo-olivia (lista dela e base do Spellbook) em um diretório.
# Uso: bash descomprimir.sh [destino]   (padrão: ./descomprimido)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; DEST="${1:-$AQUI/descomprimido}"; IRMA="$AQUI/../2026-12-10-comparativo-olivia/dados"
mkdir -p "$DEST"
for f in "$AQUI"/dados/*.xz "$IRMA"/olivia_cartas.json.xz "$IRMA"/spellbook_comparativo.json.xz; do xz -dc "$f" > "$DEST/$(basename "${f%.xz}")"; done
echo "descomprimido em $DEST"
