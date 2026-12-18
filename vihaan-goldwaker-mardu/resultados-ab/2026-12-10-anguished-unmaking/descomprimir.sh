#!/bin/bash
# Descomprime os brutos por partida desta pasta em `dados_json/` (ignorado pelo git): um .json por lote/modo, formato `colunas-v1` ({"variantes": {nome: {"n": N, "campos": {campo: [valor por semente]}}}}).
cd "$(dirname "$0")"; mkdir -p dados_json
for f in dados/*.json.xz; do xz -dc "$f" > "dados_json/$(basename "${f%.xz}")"; done; ls -la dados_json
