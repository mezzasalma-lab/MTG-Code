#!/bin/bash
# Reproduz o que da' para reproduzir sem a rede (o Spellbook e o Scryfall sao consultados so' na coleta; as respostas cruas estao em dados/):
#  1) refaz o estatico e a probabilidade e compara byte a byte (cmp) com o que esta arquivado;
#  2) refaz os conjuntos de combos so' a partir das respostas cruas e compara com os JSON derivados;
#  3) confere SHA256SUMS.
# Uso: bash tom-bombadil-wubrg/resultados-ab/2026-12-14-comparacao-commandertemplate/orquestracao/verificar_reproducao.sh   (de qualquer pasta)
set -u
RAIZ="$(cd "$(dirname "$0")/../../../.." && pwd)"; cd "$RAIZ" || exit 1
P=tom-bombadil-wubrg/resultados-ab/2026-12-14-comparacao-commandertemplate
T="$(mktemp -d)"; ok=0; falha=0
for f in estatico.json estatico.txt prob_combos.txt; do cp "$P/resumos/$f" "$T/$f"; done
python3 -I $P/orquestracao/analisa_estatico.py > /dev/null && python3 -I $P/orquestracao/prob_combos.py > /dev/null || { echo "FALHA ao rodar os scripts"; exit 1; }
for f in estatico.json estatico.txt prob_combos.txt; do
  if cmp -s "$T/$f" "$P/resumos/$f"; then ok=$((ok+1)); echo "ok  $f (cmp)"; else falha=$((falha+1)); echo "DIFERE $f"; fi
done
out="$(python3 -I $P/orquestracao/confere_spellbook_do_bruto.py 2>&1)"; echo "$out"
if echo "$out" | grep -q "conferencias ok"; then ok=$((ok+1)); else falha=$((falha+1)); fi
( cd $P && sha256sum -c SHA256SUMS --quiet ) && { ok=$((ok+1)); echo "ok  SHA256SUMS"; } || { falha=$((falha+1)); echo "SHA256SUMS FALHOU"; }
echo "$ok conferencias ok, $falha falhas"; rm -rf "$T"; [ "$falha" = 0 ]
