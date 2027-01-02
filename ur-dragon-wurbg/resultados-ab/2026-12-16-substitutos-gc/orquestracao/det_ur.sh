#!/bin/bash
# Determinismo entre processos (Regra #10, item 3) do simulador do Ur-Dragon com os registros de candidatas do Ancient Tomb (2026-12-16):
# 3 PYTHONHASHSEED (11, 22, 33) x N sementes (1_000_000+i) x 2 modos, campo a campo, no estado final, com a MESMA comparacao de `varredura-2026-10-05/scripts/det_check.sh`,
# mas chamando `det_fields.py` com o argumento extra ENTRE ASPAS: o `det_check.sh` usa `$ex` sem aspas e quebra o JSON com nomes de carta que tem espaco (tentativa 1, arquivada como
# INVALIDA em `det_ur_tentativa1_INVALIDA.sh`). Configuracoes: a lista atual e as candidatas com codigo novo mais pesado (iteracao de dict/set, tutor, fichas, contadores).
# Uso: bash det_ur.sh [N]   (padrao 1500)  -> imprime e grava `../resumos/determinismo_ur.txt`. Controle: a verificacao exige N lido > 0 em cada execucao.
N=${1:-1500}
SAIDA="$(cd "$(dirname "$0")/.." && pwd)/resumos/determinismo_ur.txt"
R=/home/user/MTG-Code
cd $R/varredura-2026-10-05/scripts || exit 1
: > "$SAIDA"
rodar() {
  rot=$1; extra=$2
  echo "### $rot" | tee -a "$SAIDA"
  for modo in padrao resiliencia; do
    for hs in 11 22 33; do
      if [ -n "$extra" ]; then
        PYTHONHASHSEED=$hs python3 det_fields.py $R/ur-dragon-wurbg/urdragon_goldfish_v1.py $R/ur-dragon-wurbg $modo $N 8 "$extra" > /tmp/dcu_${modo}_$hs.json 2>/tmp/dcu_err_${modo}_$hs.txt &
      else
        PYTHONHASHSEED=$hs python3 det_fields.py $R/ur-dragon-wurbg/urdragon_goldfish_v1.py $R/ur-dragon-wurbg $modo $N 8 > /tmp/dcu_${modo}_$hs.json 2>/tmp/dcu_err_${modo}_$hs.txt &
      fi
    done
    wait
    python3 - "$modo" "$N" <<'PY' 2>&1 | tee -a "$SAIDA"
import json, sys, collections
modo, n = sys.argv[1:]
try:
    r = [json.load(open(f"/tmp/dcu_{modo}_{hs}.json")) for hs in (11, 22, 33)]
except Exception as e:
    print("ur-dragon-wurbg", modo, "ERRO", type(e).__name__, str(e)[:100]); sys.exit()
assert len(r[0]) == int(n) > 0, (len(r[0]), n)
c = collections.Counter(); seeds = []
for i in range(len(r[0])):
    dif = sorted({f for f in r[0][i] if not (r[0][i][f] == r[1][i].get(f) == r[2][i].get(f))})
    for f in dif: c[f] += 1
    if dif: seeds.append(1_000_000 + i)
print(f"ur-dragon-wurbg {modo:12s} N={len(r[0])} campos/partida={len(r[0][0])} sementes divergentes entre 3 hash seeds: {len(seeds)} {seeds[:5]} campos: {c.most_common(5)}")
PY
  done
}
rodar "lista atual (Ancient Tomb)" ""
for c in "Maelstrom of the Spirit Dragon" "Fellwar Stone" "Crucible of the Spirit Dragon" "Dragonstorm Globe" "Carnelian Orb of Dragonkind" "Forbidden Orchard" "Mox Jasper" "The World Tree" "Raugrin Triome"; do
  rodar "candidata: $c" "[[\"Ancient Tomb\",\"$c\"]]"
done
echo "FIM" | tee -a "$SAIDA"
