#!/bin/bash
# Refaz as tabelas SO' a partir dos brutos arquivados (.json.xz) e compara byte a byte (cmp) com os resumos salvos:
#   - `ab_sanctum.py sum <N> <seed0> <modo>`  -> resumos/ab_N<N>_<modo>.txt   (N=2000 nos 3 modos; N=10000 nos modos em que a base existe)
#   - `resumo_compacto.py <N> <seed0>`        -> resumos/resumo_compacto_N<N>.txt
#   - `uso_sanctum.py <N> <seed0>`            -> resumos/uso_sanctum_N<N>.txt  (entrada virada x desvirada, empowers)
#   - `tabela_leiame.py <N>`                  -> resumos/tabela_leiame_N<N>.md  (as tabelas do LEIAME, so' funcao do resumo compacto)
#   - `saldo_indicadores.py`                  -> resumos/saldo_indicadores.txt e resumos/tabela_chave_N10000.md (so' funcao das tabelas_leiame)
#   - `variantes_diferem_jogo.py 2000 1000000`-> resumos/variantes_diferem_jogo_N2000.txt (e `10000 3000000` -> ..._N10000.txt, quando existe)
# Alem disso: `xz -t` de todo bruto, conferencia do sinal `.pronto_` de cada um e `sha256sum -c SHA256SUMS`.
# Uso (de qualquer pasta):  bash verificar_reproducao.sh
# NAO re-executa as simulacoes (A/B, bit-identidade, regressao, determinismo, auditorias, testes): essas saidas sao das execucoes originais; ver o LEIAME.
# NAO edite o simulador enquanto roda outra verificacao.
cd "$(dirname "$0")" || exit 2
ARQ="$(cd .. && pwd)"
ok=0; ruim=0
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
T="$tmp/t"; mkdir -p "$T/orquestracao" "$T/resumos"
cp ab_sanctum.py abgen.py config.json resumo_compacto.py tabela_leiame.py uso_sanctum.py variantes_diferem_jogo.py saldo_indicadores.py sens_vs_baxter.py "$T/orquestracao/"
ln -s "$ARQ/dados" "$T/dados"
ln -s "$ARQ/codigo" "$T/codigo"

for f in "$ARQ"/dados/*.xz; do
    if xz -t "$f"; then ok=$((ok+1)); else echo "XZ RUIM | $f"; ruim=$((ruim+1)); fi
    b="$(basename "$f" .json.xz)"
    case "$b" in ab_N*) if [ -f "$ARQ/dados/.pronto_$b" ]; then ok=$((ok+1)); else echo "SEM SINAL | $b"; ruim=$((ruim+1)); fi;; esac
done
echo "xz -t e sinais conferidos: $ok ok, $ruim falhas ate aqui"

conf() { local f="$1"; if cmp -s "$T/resumos/$f" "$ARQ/resumos/$f"; then echo "IGUAL   | resumos/$f"; ok=$((ok+1)); else echo "DIFERE  | resumos/$f"; ruim=$((ruim+1)); fi; }

for spec in "2000 1000000" "10000 3000000"; do
    set -- $spec; N=$1; S=$2
    for modo in padrao resiliencia playtester; do
        if [ -f "$ARQ/dados/.pronto_ab_N${N}_s${S}_${modo}__base" ]; then
            ( cd "$T/orquestracao" && python3 ab_sanctum.py sum "$N" "$S" "$modo" > /dev/null ) && conf "ab_N${N}_${modo}.txt"
        fi
    done
    if [ -f "$ARQ/resumos/resumo_compacto_N${N}.txt" ]; then
        ( cd "$T/orquestracao" && python3 -I resumo_compacto.py "$N" "$S" > /dev/null ) && conf "resumo_compacto_N${N}.txt"
        ( cd "$T/orquestracao" && python3 -I tabela_leiame.py "$N" > /dev/null ) && conf "tabela_leiame_N${N}.md"
        ( cd "$T/orquestracao" && python3 -I uso_sanctum.py "$N" "$S" > /dev/null ) && conf "uso_sanctum_N${N}.txt"
    fi
done
( cd "$T/orquestracao" && python3 -I variantes_diferem_jogo.py 2000 1000000 > "$T/resumos/variantes_diferem_jogo_N2000.txt" 2>&1 ) && conf variantes_diferem_jogo_N2000.txt
if [ -f "$ARQ/resumos/variantes_diferem_jogo_N10000.txt" ]; then
    ( cd "$T/orquestracao" && python3 -I variantes_diferem_jogo.py 10000 3000000 > "$T/resumos/variantes_diferem_jogo_N10000.txt" 2>&1 ) && conf variantes_diferem_jogo_N10000.txt
fi

if [ -f "$ARQ/resumos/saldo_indicadores.txt" ]; then
    ( cd "$T/orquestracao" && python3 -I saldo_indicadores.py > /dev/null ) && conf saldo_indicadores.txt && conf tabela_chave_N10000.md
    ( cd "$T/orquestracao" && python3 -I sens_vs_baxter.py > /dev/null ) && conf sensibilidades_vs_baxter_N10000.txt
fi

if [ -f "$ARQ/SHA256SUMS" ]; then if (cd "$ARQ" && sha256sum -c --quiet SHA256SUMS); then echo "SHA256  | SHA256SUMS confere"; ok=$((ok+1)); else echo "SHA256  | SHA256SUMS NAO confere"; ruim=$((ruim+1)); fi; fi
echo "---"; echo "$ok conferencias ok, $ruim falhas"
[ "$ruim" -eq 0 ]
