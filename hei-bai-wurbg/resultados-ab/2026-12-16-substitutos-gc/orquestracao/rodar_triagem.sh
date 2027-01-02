#!/bin/bash
# Triagem N=2.000 (sementes 6.000.000..6.001.999), os dois modos. Uso: bash rodar_triagem.sh <arquivo_de_sinal>
# Ordem: (1) matriz completa com as 7 chaves de motor ligadas; (2) simulador "antigo" (7 chaves desligadas): base + controles; (3) uma sensibilidade por vez: base + controles.
# Sai com falha no 1o erro (set -e) e so' escreve o sinal se TUDO terminou.
set -e
cd "$(dirname "$0")"
SINAL="$1"
python3 -I ab_hei_bai.py run 2000 6000000 ambos depois matriz
python3 -I ab_hei_bai.py run 2000 6000000 ambos antigo controles
for K in muse_inicio sem_muse prot_off prot_leftover prot_free sem_token_fix sem_constelacao sem_reducao_generico sem_shrine_token_fix sem_token_cemiterio; do
  python3 -I ab_hei_bai.py run 2000 6000000 ambos "$K" controles
done
echo ok > "$SINAL"
