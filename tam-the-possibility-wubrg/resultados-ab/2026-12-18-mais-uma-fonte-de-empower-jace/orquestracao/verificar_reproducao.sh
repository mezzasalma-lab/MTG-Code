#!/bin/bash
# Refaz as tabelas SO' a partir dos brutos arquivados (.json.xz) e compara byte a byte (cmp) com os resumos salvos:
#   - `tabela_candidatas.py <N>`            -> resumos/tabela_candidatas_N<N>_<modo>.md e resumos/soma_candidatas_N<N>.json (N=2000; N=10000 quando existe)
#   - `variantes_diferem_jogo2.py <N> <s0>` -> resumos/variantes_diferem_jogo_N<N>.txt
#   - `rank_triagem.py 2000`                -> resumos/rank_triagem_N2000.md
#   - `descritivo_base.py <N>`              -> resumos/descritivo_base_N<N>.txt
#   - `ab_empower.py config3.json sum 2000 1000000 <modo>` -> resumos/cal_N2000_<modo>.txt (calibracao: tirar cada fonte ATUAL de Empower Jace)
# Alem disso: `xz -t` de todo bruto, conferencia do sinal `.pronto_` de cada um e `sha256sum -c SHA256SUMS`.
# Uso (de qualquer pasta):  bash verificar_reproducao.sh
# NAO re-executa as simulacoes (A/B, bit-identidade, regressao, determinismo, auditorias, testes): essas saidas sao das execucoes originais; ver o LEIAME.
# NAO edite o simulador enquanto roda outra verificacao. Cada comparacao so' roda se o arquivo-resumo ja' existe na pasta (senao nao ha o que comparar).
cd "$(dirname "$0")" || exit 2
ARQ="$(cd .. && pwd)"
ok=0; ruim=0
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
T="$tmp/t"; mkdir -p "$T/orquestracao" "$T/resumos"
cp ab_empower.py abgen.py config.json config2.json config3.json config4.json config_triagem.json tabela_candidatas.py variantes_diferem_jogo2.py rank_triagem.py descritivo_base.py "$T/orquestracao/"
ln -s "$ARQ/dados" "$T/dados"
ln -s "$ARQ/codigo" "$T/codigo"

for f in "$ARQ"/dados/*.xz; do
    if xz -t "$f"; then ok=$((ok+1)); else echo "XZ RUIM | $f"; ruim=$((ruim+1)); fi
    b="$(basename "$f" .json.xz)"
    case "$b" in ab_N*|cal_N*|triagem_N*) if [ -f "$ARQ/dados/.pronto_$b" ]; then ok=$((ok+1)); else echo "SEM SINAL | $b"; ruim=$((ruim+1)); fi;; esac
done
echo "xz -t e sinais conferidos: $ok ok, $ruim falhas ate aqui"

conf() { local f="$1"; if cmp -s "$T/resumos/$f" "$ARQ/resumos/$f"; then echo "IGUAL   | resumos/$f"; ok=$((ok+1)); else echo "DIFERE  | resumos/$f"; ruim=$((ruim+1)); fi; }

for spec in "2000 1000000" "10000 3000000"; do
    set -- $spec; N=$1; S=$2
    if [ -f "$ARQ/resumos/soma_candidatas_N${N}.json" ]; then
        ( cd "$T/orquestracao" && python3 -I tabela_candidatas.py "$N" "$S" > /dev/null ) && {
            for modo in padrao resiliencia playtester; do [ -f "$ARQ/resumos/tabela_candidatas_N${N}_${modo}.md" ] && conf "tabela_candidatas_N${N}_${modo}.md"; done
            conf "soma_candidatas_N${N}.json"; }
        ( cd "$T/orquestracao" && python3 -I variantes_diferem_jogo2.py "$N" "$S" > "$T/resumos/variantes_diferem_jogo_N${N}.txt" 2>&1 ) ; [ -f "$ARQ/resumos/variantes_diferem_jogo_N${N}.txt" ] && conf "variantes_diferem_jogo_N${N}.txt"
    fi
    [ -f "$ARQ/resumos/descritivo_base_N${N}.txt" ] && ( cd "$T/orquestracao" && python3 -I descritivo_base.py "$N" "$S" > /dev/null ) && conf "descritivo_base_N${N}.txt"
done
[ -f "$ARQ/resumos/rank_triagem_N2000.md" ] && ( cd "$T/orquestracao" && python3 -I rank_triagem.py 2000 1000000 > /dev/null ) && conf rank_triagem_N2000.md
for modo in padrao resiliencia playtester; do
    if [ -f "$ARQ/resumos/cal_N2000_${modo}.txt" ]; then ( cd "$T/orquestracao" && python3 ab_empower.py config3.json sum 2000 1000000 "$modo" > /dev/null ) && conf "cal_N2000_${modo}.txt"; fi
done

if [ -f "$ARQ/SHA256SUMS" ]; then if (cd "$ARQ" && sha256sum -c --quiet SHA256SUMS); then echo "SHA256  | SHA256SUMS confere"; ok=$((ok+1)); else echo "SHA256  | SHA256SUMS NAO confere"; ruim=$((ruim+1)); fi; fi
echo "---"; echo "$ok conferencias ok, $ruim falhas"
[ "$ruim" -eq 0 ]
