#!/bin/bash
# Descomprime os resultados brutos (.json.xz) dos DOIS lotes para ./dados_json/ e ./dados_json/lote1_sem_fetch/ (NAO versionar: apague depois de usar; o .gitignore do repositorio nao as cobre). Uso: bash descomprimir.sh
cd "$(dirname "$0")"
mkdir -p dados_json dados_json/lote1_sem_fetch
for f in dados/*.json.xz; do
  xz -dkc "$f" > "dados_json/$(basename "${f%.xz}")"
done
for f in dados/lote1_sem_fetch/*.json.xz; do
  xz -dkc "$f" > "dados_json/lote1_sem_fetch/$(basename "${f%.xz}")"
done
echo "$(ls dados_json/*.json | wc -l) arquivos do lote 2 e $(ls dados_json/lote1_sem_fetch/*.json | wc -l) do lote 1 (superado) em $(pwd)/dados_json"
