#!/bin/bash
# Conformidade do simulador FINAL (partes 1+2+3) com as variantes arquivadas das partes 1 e 2 (mesma semente, mesmas chaves): bit a bit, N primeiras sementes de 1.000.000.
# Uso: bash rodar_conformidade_final.sh <N> <saida.txt>
N=${1:-400}; OUT=${2:-/dev/stdout}
cd "$(dirname "$0")"
SIM=../../../tam_goldfish_v1.py
P1="base inerte_S1 Mentor_S1 Protege_S2 Machinations_S3 JaceRS_S1 JaceRS_Birds Mentor_S1__sem_vida Machinations_S1__turno_oponente Protege_S1__sem_compra"
P2="Oculus_S1 Proxy_S1__sem_protecao TamRes_S2 VFM_S1__sem_modo_destruir Rewrite_S3 Fatehold_S1__sem_compra Amphisbaena_Birds Keeper_S1 Rewrite_S1__sem_reanimacao"
{
for modo in padrao resiliencia playtester; do
  echo "== parte 1, $modo"; python3 -I confere_variantes_antigas.py $SIM $N $modo $P1
  echo "== parte 2, $modo"; CFG_FILE=config2.json python3 -I confere_variantes_antigas.py $SIM $N $modo $P2
done
echo "FIM"
} > "$OUT" 2>&1
