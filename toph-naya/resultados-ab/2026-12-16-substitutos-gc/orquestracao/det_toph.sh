#!/bin/bash
# Determinismo entre processos (Regra #10, item 3) do simulador do Toph com os registros de candidatas do Mox Opal (2026-12-16):
# 3 PYTHONHASHSEED (11, 22, 33) x N sementes (1_000_000+i) x 2 modos, campo a campo, no estado final, com a MESMA comparacao de `varredura-2026-10-05/scripts/det_check.sh`,
# mas chamando `det_fields.py` com o argumento extra ENTRE ASPAS (o `det_check.sh` usa `$ex` sem aspas e quebra o JSON com nomes de carta que tem espaco: ver a tentativa 1 do Ur-Dragon,
# arquivada como INVALIDA). `simulate_one(seed, turns, swap)` e `simulate_one_with_interaction(seed, turns, swap)`: o extra e' [[sai, entra]] nos dois modos. 8 turnos. Configuracoes: a lista atual e as candidatas com codigo novo mais pesado.
# Uso: bash det_toph.sh [N]  (padrao 1500) -> imprime e grava `../resumos/determinismo_toph.txt`. Controle: a verificacao exige N lido > 0 em cada execucao.
N=${1:-1500}
SAIDA="$(cd "$(dirname "$0")/.." && pwd)/resumos/determinismo_toph.txt"
R=/home/user/MTG-Code
D=$R/toph-naya
cd $R/varredura-2026-10-05/scripts || exit 1
: > "$SAIDA"
rodar() {
  rot=$1; carta=$2
  echo "### $rot" | tee -a "$SAIDA"
  for modo in padrao resiliencia; do
    if [ -n "$carta" ]; then
      ex="[[\"Mox Opal\",\"$carta\"]]"
    else
      ex=""
    fi
    for hs in 11 22 33; do
      if [ -n "$ex" ]; then
        PYTHONHASHSEED=$hs python3 det_fields.py $D/toph_goldfish_v1.py $D $modo $N 8 "$ex" > /tmp/dct_${modo}_$hs.json 2>/tmp/dct_err_${modo}_$hs.txt &
      else
        PYTHONHASHSEED=$hs python3 det_fields.py $D/toph_goldfish_v1.py $D $modo $N 8 > /tmp/dct_${modo}_$hs.json 2>/tmp/dct_err_${modo}_$hs.txt &
      fi
    done
    wait
    python3 - "$modo" "$N" <<'PY' 2>&1 | tee -a "$SAIDA"
import json, sys, collections
modo, n = sys.argv[1:]
try:
    r = [json.load(open(f"/tmp/dct_{modo}_{hs}.json")) for hs in (11, 22, 33)]
except Exception as e:
    print("toph-naya", modo, "ERRO", type(e).__name__, str(e)[:100]); sys.exit()
assert len(r[0]) == int(n) > 0, (len(r[0]), n)
c = collections.Counter(); seeds = []
for i in range(len(r[0])):
    dif = sorted({f for f in r[0][i] if not (r[0][i][f] == r[1][i].get(f) == r[2][i].get(f))})
    for f in dif: c[f] += 1
    if dif: seeds.append(1_000_000 + i)
print(f"toph-naya {modo:12s} N={len(r[0])} campos/partida={len(r[0][0])} sementes divergentes entre 3 hash seeds: {len(seeds)} {seeds[:5]} campos: {c.most_common(5)}")
PY
  done
}
rodar "lista atual (Mox Opal)" ""
for c in "Fellwar Stone" "Birds of Paradise" "Lotus Petal" "Talisman of Conviction" "Bender's Waterskin" "Mind Stone" "Commander's Sphere" "All-Fates Scroll"; do
  rodar "candidata: $c" "$c"
done
echo "FIM" | tee -a "$SAIDA"
