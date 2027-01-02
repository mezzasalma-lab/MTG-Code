#!/bin/bash
# Descomprime os brutos para uma pasta (padrao /tmp/vihaan-spellanalytics-dados), mantendo o layout: site/<rodada>/<arquivo> e sim/<arquivo>.json.xz (os do simulador ficam comprimidos, os scripts leem .xz).
# Uso: bash descomprimir.sh [pasta_destino]
set -eu
AQUI="$(cd "$(dirname "$0")" && pwd)"; DEST="${1:-/tmp/vihaan-spellanalytics-dados}"
mkdir -p "$DEST/site" "$DEST/sim"
for d in "$AQUI"/dados/site/*/; do r="$(basename "$d")"; mkdir -p "$DEST/site/$r"; for f in "$d"*.xz; do xz -dc "$f" > "$DEST/site/$r/$(basename "${f%.xz}")"; done; done
cp "$AQUI"/dados/sim/*.json.xz "$DEST/sim/"
echo "ok: $DEST"
