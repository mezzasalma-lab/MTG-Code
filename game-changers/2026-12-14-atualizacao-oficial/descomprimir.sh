#!/bin/bash
# Recria os brutos descomprimidos (HTML dos anuncios e JSON brutos do Spellbook) ao lado dos .xz. Nao apaga os .xz.
set -e
cd "$(dirname "$0")/dados"
for f in *.html.xz spellbook/*.raw.json.xz; do xz -dc "$f" > "${f%.xz}"; done
echo "descomprimidos: $(ls *.html spellbook/*.raw.json 2>/dev/null | wc -l) arquivos"
