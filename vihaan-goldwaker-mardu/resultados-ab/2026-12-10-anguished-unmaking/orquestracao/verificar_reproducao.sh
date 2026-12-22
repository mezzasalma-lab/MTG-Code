#!/bin/bash
# Reprodutibilidade (CLAUDE.md, Regra #8). Sem argumento: refaz as 4 tabelas do A/B SO' a partir dos `.json.xz` (`unm_ab.py --sum`) e compara com `cmp` as saidas de `resumos/`, e confere o SHA256SUMS.
# `--tudo`: RE-EXECUTA tambem o A/B (re-simula e compara os brutos descomprimidos), os testes dirigidos, a bit-identidade (20.000 x 2), a regressao (20.000 x 14), o controle de mutacao e o determinismo.
# ATENCAO: `--tudo` roda contra o simulador VIVO (`vihaan_goldfish_v1.py`): nao edite o simulador enquanto roda. Uso (de dentro de orquestracao/): bash verificar_reproducao.sh [--tudo]
cd "$(dirname "$0")"
R=../resumos; T=$(mktemp -d); rc=0
(cd .. && sha256sum -c SHA256SUMS | grep -v ': OK$' | head) ; [ ${PIPESTATUS[0]} -eq 0 ] || true
for L in 2000 10000; do for M in padrao resiliencia; do
  suf=""; [ $M = resiliencia ] && suf="_resiliencia"
  UNM_MODO=$M python3 -I unm_ab.py $L --sum > $T/ab_${L}${suf}.txt 2>&1
  if cmp -s $T/ab_${L}${suf}.txt $R/ab_${L}${suf}.txt; then echo "IDENTICO  ab_${L}${suf}.txt (refeito dos .json.xz)"; else echo "DIFERE    ab_${L}${suf}.txt"; rc=1; fi
done; done
python3 -I tabela_log.py > $T/tabela_log.md 2>&1
if cmp -s $T/tabela_log.md $R/tabela_log.md; then echo "IDENTICO  tabela_log.md (refeita dos .json.xz)"; else echo "DIFERE    tabela_log.md"; rc=1; fi
if [ "$1" = "--tudo" ]; then
  for L in 2000 10000; do for M in padrao resiliencia; do
    suf=""; [ $M = resiliencia ] && suf="_resiliencia"
    UNM_MODO=$M UNM_RAW=$T/novo_${L}${suf} python3 -I unm_ab.py $L > /dev/null 2>&1
    if cmp -s <(xz -dc $T/novo_${L}${suf}.json.xz) <(xz -dc ../dados/raw_ab_${L}${suf}.json.xz); then echo "IDENTICO  bruto raw_ab_${L}${suf} re-simulado"; else echo "DIFERE    bruto raw_ab_${L}${suf} re-simulado"; rc=1; fi
  done; done
  python3 -I testes_dirigidos.py | tail -n 1
  python3 -I bitident.py 20000
  python3 -I regressao.py 20000 | tail -n 1
  python3 -I controle_mutacao.py 2000 | cut -c1-120
  bash det_check.sh
fi
rm -rf "$T"; exit $rc
