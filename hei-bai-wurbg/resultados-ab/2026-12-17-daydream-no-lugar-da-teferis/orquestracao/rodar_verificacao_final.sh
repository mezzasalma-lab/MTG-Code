#!/bin/bash
# Verificacao FINAL do simulador do Hei Bai (arquivo vivo = commit cecfbbc, sem edicao desde o lote de A/B), em sequencia: smoke, bit-identidade 20.000 x 2 (chaves novas desligadas == snapshot a44b5d9),
# regressao (atual 20.000 x 2 modos, 14 chaves e 7 desligadas; matriz 1.000; sensibilidades 2.000), variantes que diferem (confere_variantes_diferem_hb.py), determinismo (3 PYTHONHASHSEED x 1.500 x 2 modos).
# Espera o sinal `reg` do Tam (arquivo, nunca pgrep -f) para nao disputar CPU com a regressao dele. Sinal final: logs/verificacao_final.done (conteudo: etapa e hora); falha: logs/verificacao_final.falhou.
cd "$(dirname "$0")" || exit 1
S=/home/user/MTG-Code/tam-the-possibility-wubrg/resultados-ab/2026-12-17-theorists-sanctum/orquestracao/logs/sinais.txt
until grep -q '^reg ' "$S" 2>/dev/null; do sleep 30; done
rm -f logs/verificacao_final.done logs/verificacao_final.falhou
passo() { echo "== $1 $(date -u +%H:%M:%S)" >> logs/verificacao_final.log; shift; "$@" >> logs/verificacao_final.log 2>&1 || { echo "FALHOU: $*" > logs/verificacao_final.falhou; exit 1; }; }
passo smoke python3 -I driver.py config.json smoke
passo bitid python3 -I driver.py config.json bitid 20000
passo regressao python3 -I regressao_hei_bai.py 20000 1000 2000
passo variantes_diferem python3 -I confere_variantes_diferem_hb.py
passo determinismo bash det_hei_bai.sh 1500
echo "ok $(date -u +%FT%TZ)" > logs/verificacao_final.done
