#!/bin/bash
# Refaz as tabelas SO' a partir dos brutos arquivados (.json.xz) e compara byte a byte (cmp) com os resumos salvos, para os DOIS lotes da pasta:
#   lote 2 (o que vale; simulador com FETCH_TARGET_AS_LAND): dados/raw_*.json.xz  -> resumos/
#   lote 1 (SUPERADO, guardado e marcado; sem a extensao do fetch): dados/lote1_sem_fetch/raw_*.json.xz -> resumos/lote1_sem_fetch/ (config_lote1.json)
# Por lote: as 4 tabelas do A/B principal (`driver.py sum`), as 2 do A/B suplementar de desenvolvimento T2 (`ab_t2.py sum`), a fracao de partidas identicas entre variantes
# (`variantes_diferem.py`), as transicoes do comandante por partida (`transicoes_comandante.py`), a fracao de partidas que mudam DE JOGO (`jogo_difere.py`) e as comparacoes diretas entre variantes (`pares_diretos.py`). Alem disso: testa os .xz e confere o SHA256SUMS da pasta.
# Uso (de qualquer pasta):  bash verificar_reproducao.sh
# NAO re-executa as simulacoes (A/B, regressao, bit-identidade, determinismo, auditorias, suite de testes, replay do manual #7): saidas das execucoes originais; ver o LEIAME.
# NAO edite o simulador enquanto roda outra verificacao.
cd "$(dirname "$0")" || exit 2
ARQ="$(cd .. && pwd)"
ok=0; ruim=0
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

# confere uma lista de arquivos de $1 (saida refeita) contra $2 (arquivado)
conf() { local novo="$1" velho="$2"; shift 2; for f in "$@"; do if cmp -s "$novo/$f" "$velho/$f"; then echo "IGUAL   | $velho/$f"; ok=$((ok+1)); else echo "DIFERE  | $velho/$f"; ruim=$((ruim+1)); fi; done; }

# $1 = rotulo, $2 = pasta dos brutos (dados[/lote1_sem_fetch]), $3 = pasta dos resumos arquivados, $4 = config
lote() {
    local rot="$1" dados="$2" resumos="$3" cfg="$4"
    local T="$tmp/$rot"; mkdir -p "$T/orquestracao" "$T/dados" "$T/saida/resumos"
    cp driver.py abgen.py ab_t2.py variantes_diferem.py transicoes_comandante.py jogo_difere.py pares_diretos.py "$T/orquestracao/"
    cp "$cfg" "$T/orquestracao/config.json"
    ln -s "$ARQ/codigo" "$T/codigo"
    for f in "$ARQ/$dados"/*.xz; do
        if xz -t "$f"; then echo "XZ ok   | $f"; ok=$((ok+1)); else echo "XZ RUIM | $f"; ruim=$((ruim+1)); fi
        ln -s "$f" "$T/dados/$(basename "$f")"
    done
    ( cd "$T/orquestracao" && DRIVER_OUT="$T/saida" python3 driver.py config.json sum > /dev/null && DRIVER_OUT="$T/saida" python3 ab_t2.py sum > /dev/null )
    ( cd "$T/orquestracao" && python3 -I variantes_diferem.py > "$T/saida/resumos/variantes_diferem.txt" 2>&1 )
    ( cd "$T/orquestracao" && python3 -I transicoes_comandante.py > "$T/saida/resumos/transicoes_comandante.txt" 2>&1 )
    ( cd "$T/orquestracao" && python3 -I jogo_difere.py > "$T/saida/resumos/jogo_difere.txt" 2>&1 )
    ( cd "$T/orquestracao" && python3 -I pares_diretos.py > "$T/saida/resumos/pares_diretos.txt" 2>&1 )
    conf "$T/saida/resumos" "$ARQ/$resumos" ab_2000.txt ab_10000.txt ab_2000_resiliencia.txt ab_10000_resiliencia.txt ab_t2_10000.txt ab_t2_10000_resiliencia.txt variantes_diferem.txt transicoes_comandante.txt jogo_difere.txt pares_diretos.txt
}

echo "== LOTE 2 (vale)"; lote lote2 dados resumos config.json
echo "== LOTE 1 (superado)"; lote lote1 dados/lote1_sem_fetch resumos/lote1_sem_fetch config_lote1.json

if [ -f "$ARQ/SHA256SUMS" ]; then if (cd "$ARQ" && sha256sum -c --quiet SHA256SUMS); then echo "SHA256  | SHA256SUMS confere"; ok=$((ok+1)); else echo "SHA256  | SHA256SUMS NAO confere"; ruim=$((ruim+1)); fi; fi
echo "---"; echo "$ok conferencias ok, $ruim falhas"
[ "$ruim" -eq 0 ]
