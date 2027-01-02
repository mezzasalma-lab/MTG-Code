#!/bin/bash
# Regra #8, item 6: (1) sha256sum -c; (2) xz -t em todo bruto; (3) regera as tabelas dos brutos e compara com resumos/ por cmp; (4) [--sim] re-simula os 4 lotes (N=10.000, ~1 min)
# e compara o JSON sem o campo `segundos` com o bruto arquivado. NAO edite o simulador enquanto roda (--sim re-simula o arquivo VIVO).
set -u
AQUI="$(cd "$(dirname "$0")" && pwd)"; RAIZ="$(cd "$AQUI/.." && pwd)"; ok=0; falha=0
chk() { if [ "$2" = "0" ]; then ok=$((ok+1)); echo "ok    $1"; else falha=$((falha+1)); echo "FALHA $1"; fi; }
(cd "$RAIZ" && sha256sum -c SHA256SUMS > /dev/null 2>&1); chk "sha256sum -c SHA256SUMS" $?
for f in $(find "$RAIZ/dados" -name '*.xz'); do xz -t "$f" > /dev/null 2>&1; chk "xz -t ${f#$RAIZ/}" $?; done
T="$(mktemp -d)"; bash "$AQUI/gera_resumos.sh" "$T" > /dev/null
for f in site_extrai sim_resumo_atual sim_resumo_pre_wip pareado_std pareado_resil extra_cmd fontes_cor controle_cor; do cmp -s "$T/$f.txt" "$RAIZ/resumos/$f.txt"; chk "cmp resumos/$f.txt" $?; done
if [ "${1:-}" = "--sim" ]; then
  S="$(mktemp -d)"; bash "$AQUI/rodar_sim.sh" "$S" > /dev/null 2>&1
  for v in atual pre_wip; do for m in std resil; do
    a=$(python3 -I -c "import lzma,json,sys,hashlib; d=json.load(lzma.open(sys.argv[1],'rt')); d.pop('segundos'); d.pop('sim'); print(hashlib.sha256(json.dumps(d,sort_keys=True).encode()).hexdigest())" "$S/sim_${v}_${m}.json.xz")
    b=$(python3 -I -c "import lzma,json,sys,hashlib; d=json.load(lzma.open(sys.argv[1],'rt')); d.pop('segundos'); d.pop('sim'); print(hashlib.sha256(json.dumps(d,sort_keys=True).encode()).hexdigest())" "$RAIZ/dados/sim/sim_${v}_${m}.json.xz")
    [ "$a" = "$b" ]; chk "re-simulacao $v $m == bruto arquivado" $?
  done; done; rm -rf "$S"
fi
rm -rf "$T"; echo "conferencias ok: $ok | falhas: $falha"; [ "$falha" = "0" ]
