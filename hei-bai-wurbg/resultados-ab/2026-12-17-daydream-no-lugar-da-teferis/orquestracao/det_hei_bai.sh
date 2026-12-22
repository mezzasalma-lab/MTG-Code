#!/bin/bash
# Determinismo entre processos (Regra #10, item 3) do simulador do Hei Bai (2026-12-17: Daydream no lugar da Teferi's; motor com as 7 chaves novas de blink, padrao do arquivo = ligadas):
# 3 PYTHONHASHSEED (11, 22, 33) x N sementes (1_000_000+i) x 2 modos, campo a campo, no estado final, com `varredura-2026-10-05/scripts/det_fields.py` (a MESMA comparacao do `det_check.sh`,
# mas com o argumento extra ENTRE ASPAS: o `det_check.sh` usa `$ex` sem aspas e quebra o JSON com nome de carta com espaco). Roda de DENTRO de `varredura-2026-10-05/scripts/` (da raiz o
# `det_fields.py` nao acha o `abgen`). `simulate_one(seed, turns, swap)`: o extra e' [[sai, entra]]. 8 turnos. Configuracoes: a lista atual (Muse + Teferi's + Skybind + Kitten + Aura Shards: exercita
# TODAS as chaves) e as trocas que exercitam o codigo novo de blink/flashback. NAO cobre as politicas alternativas de chave (blink_always etc.): o `det_fields.py` roda o padrao do arquivo. Controle: a verificacao exige N lido > 0 em cada execucao.
# Uso: bash det_hei_bai.sh [N]  (padrao 1500) -> imprime e grava `../resumos/determinismo_hei_bai.txt`.
N=${1:-1500}
SAIDA="$(cd "$(dirname "$0")/.." && pwd)/resumos/determinismo_hei_bai.txt"
R=/home/user/MTG-Code
D=$R/hei-bai-wurbg
cd $R/varredura-2026-10-05/scripts || exit 1
: > "$SAIDA"
TMP=$(mktemp -d)
rodar() {
  rot=$1; sai=$2; entra=$3; fl=${4:-'{}'}   # $4 = chaves de motor (JSON) passadas ao det_fields.py pela variavel FLAGS
  echo "### $rot" | tee -a "$SAIDA"
  for modo in padrao resiliencia; do
    if [ -n "$entra" ]; then ex="[[\"$sai\",\"$entra\"]]"; else ex=""; fi
    for hs in 11 22 33; do
      if [ -n "$ex" ]; then
        FLAGS="$fl" PYTHONHASHSEED=$hs python3 det_fields.py $D/heibai_goldfish_v1.py $D $modo $N 8 "$ex" > $TMP/${modo}_$hs.json 2>$TMP/err_${modo}_$hs.txt &
      else
        FLAGS="$fl" PYTHONHASHSEED=$hs python3 det_fields.py $D/heibai_goldfish_v1.py $D $modo $N 8 > $TMP/${modo}_$hs.json 2>$TMP/err_${modo}_$hs.txt &
      fi
    done
    wait
    python3 - "$modo" "$N" "$TMP" <<'PY' 2>&1 | tee -a "$SAIDA"
import json, sys, collections
modo, n, tmp = sys.argv[1:]
try:
    r = [json.load(open(f"{tmp}/{modo}_{hs}.json")) for hs in (11, 22, 33)]
except Exception as e:
    print("hei-bai-wurbg", modo, "ERRO", type(e).__name__, str(e)[:100]); sys.exit()
assert len(r[0]) == int(n) > 0, (len(r[0]), n)
c = collections.Counter(); seeds = []
for i in range(len(r[0])):
    dif = sorted({f for f in r[0][i] if not (r[0][i][f] == r[1][i].get(f) == r[2][i].get(f))})
    for f in dif: c[f] += 1
    if dif: seeds.append(1_000_000 + i)
print(f"hei-bai-wurbg {modo:12s} N={len(r[0])} campos/partida={len(r[0][0])} sementes divergentes entre 3 hash seeds: {len(seeds)} {seeds[:5]} campos: {c.most_common(5)}")
PY
  done
}
rodar "lista atual (14 chaves ligadas)" "" ""
rodar "Teferi's Protection -> Daydream (blink + flashback + Kitten)" "Teferi's Protection" "Daydream"
rodar "Teferi's Protection -> Cloudshift (blink instantaneo)" "Teferi's Protection" "Cloudshift"
rodar "Teferi's Protection -> Jukai Naturalist (reducao de custo)" "Teferi's Protection" "Jukai Naturalist"
rodar "Teferi's Protection -> Control Blank Sorcery (feitico morto)" "Teferi's Protection" "Control Blank Sorcery"
rodar "Teferi's Protection -> Daydream, BLINK_PREFERS_COMMANDER=always (politica alternativa)" "Teferi's Protection" "Daydream" '{"BLINK_PREFERS_COMMANDER":"always"}'
rodar "Teferi's Protection -> Daydream, BLINK_PREFERS_COMMANDER=off, BLINK_PASS2=False" "Teferi's Protection" "Daydream" '{"BLINK_PREFERS_COMMANDER":"off","BLINK_PASS2":false}'
rodar "lista atual, PROTECTION_POLICY=leftover" "" "" '{"PROTECTION_POLICY":"leftover"}'
rodar "Aura Shards -> Eidolon of Blossoms (constelacao)" "Aura Shards" "Eidolon of Blossoms"
rodar "Displacer Kitten -> Soulherder (blink no fim do turno)" "Displacer Kitten" "Soulherder"
echo "FIM" | tee -a "$SAIDA"
rm -rf "$TMP"
