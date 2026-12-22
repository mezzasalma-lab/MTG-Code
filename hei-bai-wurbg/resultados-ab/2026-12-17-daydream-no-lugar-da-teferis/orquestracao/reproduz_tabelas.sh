#!/bin/bash
# Refaz as tabelas do A/B "Daydream no lugar da Teferi's Protection" SO' dos brutos `../dados/ab_hb_*.json.xz` (a tabela publicada e' funcao so' do bruto) e compara byte a byte (cmp) com as publicadas em `../resumos/`.
# Uso (de qualquer pasta):  bash reproduz_tabelas.sh --gera     -> escreve as tabelas em ../resumos/ (primeira vez e depois de um lote novo)
#                           bash reproduz_tabelas.sh            -> refaz em pasta temporaria e compara: imprime "igual"/"DIFERE" por arquivo e "N conferencias ok, M falhas".
# Descobre os (N, semente, conjunto de chaves) a partir dos arquivos `..._padrao_<chaves>__base.json.xz` da pasta de dados (nao inclui `superado_*`, o piloto de 2.000 partidas).
# Alem da tabela por conjunto de chaves, refaz a comparacao ENTRE MOTORES (`depois` x `motor_1216`) para cada lote que tem os dois.
cd "$(dirname "$0")" || exit 1
MODO=${1:-confere}
T=$(mktemp -d); ok=0; falha=0
lotes=$(ls ../dados | sed -nE 's/^ab_hb_N([0-9]+)_s([0-9]+)_padrao_([a-z0-9_]+)__base\.json\.xz$/\1 \2 \3/p' | sort -u)
confere() { # $1 = nome do arquivo gerado em $T
  f="$1"
  if [ "$MODO" = "--gera" ]; then cp "$T/$f" "../resumos/$f"; echo "gerado: $f"; elif cmp -s "$T/$f" "../resumos/$f"; then echo "igual:  $f"; ok=$((ok+1)); else echo "DIFERE: $f"; falha=$((falha+1)); fi
}
while read -r N S C; do
  [ -z "$N" ] && continue
  python3 -I resumo_ab_hei_bai.py $N $S $C "$T/ab_hb_N${N}_s${S}_$C" > /dev/null || { echo "ERRO ao gerar N=$N s=$S $C"; falha=$((falha+1)); continue; }
  for e in md json; do confere "ab_hb_N${N}_s${S}_$C.$e"; done
  if [ "$N" = "10000" ]; then
    SUF=""; [ "$C" != "depois" ] && SUF="_$C"
    f="tabela_resumo_hei_bai_N$N$SUF.md"
    python3 -I tabela_resumo_hei_bai.py $N $S $C > "$T/$f" || { echo "ERRO tabela_resumo N=$N $C"; falha=$((falha+1)); continue; }
    confere "$f"
  fi
  if [ "$C" != "depois" ] && echo "$lotes" | grep -q "^$N $S depois$" && [ "$C" = "motor_1216" ]; then
    python3 -I resumo_motor_hei_bai.py $N $S depois motor_1216 "$T/motor_hb_N${N}_s${S}_depois_vs_motor_1216" > /dev/null || { echo "ERRO motor N=$N"; falha=$((falha+1)); continue; }
    for e in md json; do confere "motor_hb_N${N}_s${S}_depois_vs_motor_1216.$e"; done
  fi
done <<< "$lotes"
# Tabelas derivadas dos mesmos brutos (acrescentadas na versao final de 2026-12-17): sensibilidades (le `../resumos/ab_hb_*.json`, ja' conferidos acima) e uso do Daydream (le `../dados/`)
python3 -I tabela_sensibilidades_daydream.py > "$T/tabela_sensibilidades_daydream_N10000.md" && confere tabela_sensibilidades_daydream_N10000.md || { echo "ERRO tabela_sensibilidades_daydream"; falha=$((falha+1)); }
PYTHONHASHSEED=0 python3 -I uso_daydream.py > "$T/uso_daydream.txt" && confere uso_daydream.txt || { echo "ERRO uso_daydream"; falha=$((falha+1)); }
rm -rf "$T"
[ "$MODO" = "--gera" ] && exit 0
echo "$ok conferencias ok, $falha falhas"
