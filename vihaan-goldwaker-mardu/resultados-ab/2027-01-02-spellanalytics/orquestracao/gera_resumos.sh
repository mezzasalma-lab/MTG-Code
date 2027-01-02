#!/bin/bash
# Regera TODAS as tabelas de resumos/ a partir de dados/ (so' dos brutos arquivados). Uso: bash gera_resumos.sh <pasta_de_saida_dos_resumos>
set -eu
AQUI="$(cd "$(dirname "$0")" && pwd)"; RAIZ="$(cd "$AQUI/.." && pwd)"; OUT="$1"; mkdir -p "$OUT"
TMP="$(mktemp -d)"; bash "$RAIZ/descomprimir.sh" "$TMP" > /dev/null
python3 -I "$AQUI/extrai_site.py" "$TMP/site" > "$OUT/site_extrai.txt"
python3 -I "$AQUI/resumir.py" "$TMP/sim/sim_atual_std.json.xz" "$TMP/sim/sim_atual_resil.json.xz" > "$OUT/sim_resumo_atual.txt"
python3 -I "$AQUI/resumir.py" "$TMP/sim/sim_pre_wip_std.json.xz" "$TMP/sim/sim_pre_wip_resil.json.xz" > "$OUT/sim_resumo_pre_wip.txt"
python3 -I "$AQUI/pareado.py" "$TMP/sim/sim_pre_wip_std.json.xz" "$TMP/sim/sim_atual_std.json.xz" > "$OUT/pareado_std.txt"
python3 -I "$AQUI/pareado.py" "$TMP/sim/sim_pre_wip_resil.json.xz" "$TMP/sim/sim_atual_resil.json.xz" > "$OUT/pareado_resil.txt"
python3 -I "$AQUI/extra_cmd.py" "$TMP/sim/sim_atual_std.json.xz" "$TMP/sim/sim_atual_resil.json.xz" > "$OUT/extra_cmd.txt"
python3 -I "$AQUI/fontes_cor.py" > "$OUT/fontes_cor.txt"
python3 -I "$AQUI/controle_cor.py" > "$OUT/controle_cor.txt"
rm -rf "$TMP"; echo "resumos regerados em $OUT"
