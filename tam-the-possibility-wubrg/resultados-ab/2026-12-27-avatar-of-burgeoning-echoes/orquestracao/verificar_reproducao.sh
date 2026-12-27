#!/bin/bash
# Refaz as tabelas SO' a partir dos brutos arquivados e compara byte a byte (cmp) com os resumos salvos:
#   - `analise_avatar.py`  -> resumos/analise_avatar_N10000.md  (le dados/ab_*.json.xz e dados/obs_*.json.xz desta pasta e os brutos da pasta de 2026-12-18)
#   - `enumera_landfall.py` -> resumos/enumera_landfall.txt     (le scryfall-cache/oracle-cache.json e tam-the-possibility-wubrg/lista.md AO VIVO: se o cache ou a lista mudarem depois, DIFERE de proposito)
#   - `edhrec_avatar.py`   -> resumos/edhrec_avatar_2026-12-27.txt (le dados/edhrec_tam_commander_2026-12-27.json.xz e o cache)
# Alem disso: `xz -t` de todo bruto, conferencia do sinal `.pronto_` de cada `ab_*`/`obs_*`, `sha256sum -c SHA256SUMS`.
# NAO re-executa simulacoes, Spellbook, API do Scryfall nem testes (saidas das execucoes originais; ver o LEIAME). Uso (de qualquer pasta): bash verificar_reproducao.sh
cd "$(dirname "$0")" || exit 2
ARQ="$(cd .. && pwd)"; DECK="$(cd ../../.. && pwd)"; REPO="$(cd ../../../.. && pwd)"; NOME="$(basename "$ARQ")"
ok=0; ruim=0
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
T="$tmp/tam-the-possibility-wubrg/resultados-ab/$NOME"; mkdir -p "$T/orquestracao" "$T/resumos" "$tmp/tam-the-possibility-wubrg/resultados-ab"
cp abgen.py analise_avatar.py enumera_landfall.py edhrec_avatar.py "$T/orquestracao/"
ln -s "$ARQ/dados" "$T/dados"
ln -s "$DECK/resultados-ab/2026-12-18-mais-uma-fonte-de-empower-jace" "$tmp/tam-the-possibility-wubrg/resultados-ab/2026-12-18-mais-uma-fonte-de-empower-jace"
ln -s "$REPO/scryfall-cache" "$tmp/scryfall-cache"; ln -s "$DECK/lista.md" "$tmp/tam-the-possibility-wubrg/lista.md"
for f in "$ARQ"/dados/*.xz; do
    if xz -t "$f"; then ok=$((ok+1)); else echo "XZ RUIM | $f"; ruim=$((ruim+1)); fi
    b="$(basename "$f" .json.xz)"
    case "$b" in ab_N*|obs_N*) if [ -f "$ARQ/dados/.pronto_$b" ]; then ok=$((ok+1)); else echo "SEM SINAL | $b"; ruim=$((ruim+1)); fi;; esac
done
echo "xz -t e sinais conferidos: $ok ok, $ruim falhas ate aqui"
conf() { local f="$1"; if cmp -s "$T/resumos/$f" "$ARQ/resumos/$f"; then echo "IGUAL   | resumos/$f"; ok=$((ok+1)); else echo "DIFERE  | resumos/$f"; ruim=$((ruim+1)); fi; }
( cd "$T/orquestracao" && python3 -I analise_avatar.py > /dev/null ) && conf analise_avatar_N10000.md
( cd "$T/orquestracao" && python3 -I enumera_landfall.py > /dev/null ) && conf enumera_landfall.txt
( cd "$T/orquestracao" && python3 -I edhrec_avatar.py > /dev/null ) && conf edhrec_avatar_2026-12-27.txt
if [ -f "$ARQ/SHA256SUMS" ]; then if (cd "$ARQ" && sha256sum -c --quiet SHA256SUMS); then echo "SHA256  | SHA256SUMS confere"; ok=$((ok+1)); else echo "SHA256  | SHA256SUMS NAO confere"; ruim=$((ruim+1)); fi; fi
echo "---"; echo "$ok conferencias ok, $ruim falhas"
[ "$ruim" -eq 0 ]
