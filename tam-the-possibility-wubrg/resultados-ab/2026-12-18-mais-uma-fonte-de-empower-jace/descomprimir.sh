#!/bin/bash
# Descomprime os resultados brutos (.json.xz) para ./dados_json/ (NAO versionar: apague depois de usar; o .gitignore do repositorio nao os cobre). Uso: bash descomprimir.sh
cd "$(dirname "$0")" || exit 1
mkdir -p dados_json
for f in dados/*.json.xz; do
  xz -dkc "$f" > "dados_json/$(basename "${f%.xz}")"
done
echo "$(ls dados_json/*.json | wc -l) arquivos descomprimidos em $(pwd)/dados_json"
