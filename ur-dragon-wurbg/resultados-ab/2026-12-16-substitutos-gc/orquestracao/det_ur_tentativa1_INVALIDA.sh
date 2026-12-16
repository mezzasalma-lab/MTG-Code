#!/bin/bash
# TENTATIVA 1 (INVALIDA PARA AS CANDIDATAS, so a "lista atual" vale: 0 e 0 divergencias, N=1500): `det_check.sh` usa `$ex` SEM aspas, o JSON com espacos (nomes de carta) quebrou em varias palavras e o `det_fields.py` deu JSONDecodeError em <1 s (a mesma "resposta vazia" da Regra #10, item 4). Substituida por `det_ur.sh`.
# Determinismo entre processos (Regra #10, item 3) do simulador do Ur-Dragon com os registros de candidatas do Ancient Tomb (2026-12-16):
# 3 PYTHONHASHSEED (11, 22, 33) x N sementes (1_000_000+i) x 2 modos, campo a campo, no estado final, via `varredura-2026-10-05/scripts/det_check.sh`
# (que TEM de rodar de dentro de `varredura-2026-10-05/scripts/`). Configuracoes: a lista atual e as candidatas com codigo novo mais pesado
# (iteracao de dict/set, tutor, fichas, contadores). Uso: bash det_ur.sh [N]   (padrao 1500)  -> imprime e grava `../resumos/determinismo_ur.txt`.
N=${1:-1500}
SAIDA="$(cd "$(dirname "$0")/.." && pwd)/resumos/determinismo_ur.txt"
cd /home/user/MTG-Code/varredura-2026-10-05/scripts || exit 1
: > "$SAIDA"
rodar() {
  rot=$1; extra=$2
  echo "### $rot" | tee -a "$SAIDA"
  bash det_check.sh ur-dragon-wurbg urdragon_goldfish_v1.py 8 "$N" "$extra" 2>&1 | tee -a "$SAIDA"
}
rodar "lista atual (Ancient Tomb)" ""
for c in "Maelstrom of the Spirit Dragon" "Fellwar Stone" "Crucible of the Spirit Dragon" "Dragonstorm Globe" "Carnelian Orb of Dragonkind" "Forbidden Orchard" "Mox Jasper" "The World Tree" "Raugrin Triome"; do
  rodar "candidata: $c" "[[\"Ancient Tomb\",\"$c\"]]"
done
echo "FIM" | tee -a "$SAIDA"
