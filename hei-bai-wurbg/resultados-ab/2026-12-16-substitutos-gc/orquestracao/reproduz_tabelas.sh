#!/bin/bash
# Refaz as tabelas do A/B do Hei Bai SO' dos brutos `../dados/ab_hb_*.json.xz` (a tabela publicada e' funcao so' do bruto) e compara byte a byte (cmp) com as publicadas em `../resumos/`.
# Uso (de qualquer pasta):  bash reproduz_tabelas.sh --gera     -> escreve as tabelas em ../resumos/ (primeira vez e depois de um lote novo)
#                           bash reproduz_tabelas.sh            -> refaz em pasta temporaria e compara: imprime "igual"/"DIFERE" por arquivo e "N conferencias ok, M falhas".
# Descobre os (N, semente, conjunto de chaves) a partir dos arquivos `..._padrao_<chaves>__base.json.xz` da pasta de dados (nao inclui `superado_*`).
cd "$(dirname "$0")" || exit 1
MODO=${1:-confere}
T=$(mktemp -d); ok=0; falha=0
lotes=$(ls ../dados | sed -nE 's/^ab_hb_N([0-9]+)_s([0-9]+)_padrao_([a-z_]+)__base\.json\.xz$/\1 \2 \3/p' | sort -u)
while read -r N S C; do
  [ -z "$N" ] && continue
  python3 -I resumo_ab_hei_bai.py $N $S $C "$T/ab_hb_N${N}_s${S}_$C" > /dev/null || { echo "ERRO ao gerar N=$N s=$S $C"; falha=$((falha+1)); continue; }
  for e in md json; do
    f="ab_hb_N${N}_s${S}_$C.$e"
    if [ "$MODO" = "--gera" ]; then cp "$T/$f" "../resumos/$f"; echo "gerado: $f"; continue; fi
    if cmp -s "$T/$f" "../resumos/$f"; then echo "igual:  $f"; ok=$((ok+1)); else echo "DIFERE: $f"; falha=$((falha+1)); fi
  done
  if [ "$C" = "depois" ] || { [ "${C#prot_}" != "$C" ] && [ "$N" = "10000" ]; }; then
    SUF=""; [ "$C" != "depois" ] && SUF="_$C"
    f="tabela_resumo_hei_bai_N$N$SUF.md"
    python3 -I tabela_resumo_hei_bai.py $N $S $C > "$T/$f" || { echo "ERRO tabela_resumo N=$N $C"; falha=$((falha+1)); continue; }
    if [ "$MODO" = "--gera" ]; then cp "$T/$f" "../resumos/$f"; echo "gerado: $f"; elif cmp -s "$T/$f" "../resumos/$f"; then echo "igual:  $f"; ok=$((ok+1)); else echo "DIFERE: $f"; falha=$((falha+1)); fi
  fi
done <<< "$lotes"
rm -rf "$T"
[ "$MODO" = "--gera" ] && exit 0
echo "$ok conferencias ok, $falha falhas"
