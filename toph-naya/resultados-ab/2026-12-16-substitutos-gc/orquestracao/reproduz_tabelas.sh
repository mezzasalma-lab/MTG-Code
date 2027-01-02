#!/bin/bash
# Refaz as tabelas do A/B SO' dos brutos `../dados/*.json.xz` e compara byte a byte (cmp) com as publicadas em `../resumos/`.
# Uso (de qualquer pasta): bash reproduz_tabelas.sh   -> imprime "igual"/"DIFERE" por arquivo e "N conferencias ok, M falhas".
cd "$(dirname "$0")" || exit 1
T=$(mktemp -d); ok=0; falha=0
for a in "2000 1000000" "10000 3000000"; do
  set -- $a
  python3 -I resumo_ab_toph.py $1 $2 "$T/ab_toph_N$1_s$2" > /dev/null || { echo "ERRO ao gerar N=$1"; falha=$((falha+1)); continue; }
  for e in md json; do
    if cmp -s "$T/ab_toph_N$1_s$2.$e" "../resumos/ab_toph_N$1_s$2.$e"; then echo "igual:  ab_toph_N$1_s$2.$e"; ok=$((ok+1)); else echo "DIFERE: ab_toph_N$1_s$2.$e"; falha=$((falha+1)); fi
  done
done
python3 -I tabela_resumo_toph.py > "$T/tabela_resumo_toph.md" && if cmp -s "$T/tabela_resumo_toph.md" ../resumos/tabela_resumo_toph.md; then echo "igual:  tabela_resumo_toph.md"; ok=$((ok+1)); else echo "DIFERE: tabela_resumo_toph.md"; falha=$((falha+1)); fi
rm -rf "$T"
echo "$ok conferencias ok, $falha falhas"
