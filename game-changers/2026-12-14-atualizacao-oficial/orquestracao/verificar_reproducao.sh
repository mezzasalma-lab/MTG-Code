#!/bin/bash
# Refaz, a partir dos dados arquivados, as saidas publicadas da rodada de 2026-12-14 e compara com `cmp` com o que esta commitado.
# Uso: bash orquestracao/verificar_reproducao.sh   (de qualquer pasta; grava o resultado em resumos/verificacao_reproducao.txt)
# NAO refaz: a coleta na rede (csb_2026_12_14.py, curl do Scryfall) nem anota_auditorias.py (idempotente, so confere a marca).
set -u
P="$(cd "$(dirname "$0")/.." && pwd)"; R="$(cd "$P/../.." && pwd)"; T="$(mktemp -d)"; OUT="$P/resumos/verificacao_reproducao.txt"
ok=0; ruim=0; linhas=()
conf() { if cmp -s "$1" "$2"; then ok=$((ok+1)); linhas+=("ok      $3"); else ruim=$((ruim+1)); linhas+=("DIFERE  $3"); fi; }
run() { local saida="$1"; shift; if [ "$saida" = "-" ]; then "$@" > /dev/null; else "$@" > "$saida"; fi || { ruim=$((ruim+1)); linhas+=("FALHOU  $*"); }; }
# snapshot do que esta commitado
for f in lista_atual.json lista_anterior_derivada.json parse_conferencias.txt scryfall_vs_oficial.txt revisao_decks.json revisao_decks.md banlist_commander_2026-12-14.txt banlist_antiga_vs_vigente.txt bancos_de_dados.txt texto_vs_html.txt; do cp "$P/resumos/$f" "$T/$f"; done
cp "$R/game-changers/LISTA-VIGENTE.md" "$T/LISTA-VIGENTE.md"; cp "$R/game-changers/lista-vigente.json" "$T/lista-vigente.json"
for d in $(ls -d "$R"/*/resultados-ab/2026-12-14-bracket); do n="$(basename "$(dirname "$(dirname "$d")")")"; cp "$d/LEIAME.md" "$T/LEIAME_$n.md"; done
# refaz
run - python3 -I "$P/orquestracao/parse_lista.py" "$P"
run "$P/resumos/scryfall_vs_oficial.txt" python3 -I "$P/orquestracao/compara_scryfall.py" "$P"
run - python3 -I "$P/orquestracao/gera_lista_vigente.py" "$R"
run - python3 -I "$P/orquestracao/revisa_decks.py" "$R" --por-deck
run - python3 -I "$P/orquestracao/confere_bancos.py" "$R"
run - python3 -I "$P/orquestracao/confere_texto_html.py" "$P"
# compara
for f in lista_atual.json lista_anterior_derivada.json parse_conferencias.txt scryfall_vs_oficial.txt revisao_decks.json revisao_decks.md banlist_commander_2026-12-14.txt banlist_antiga_vs_vigente.txt bancos_de_dados.txt texto_vs_html.txt; do conf "$T/$f" "$P/resumos/$f" "resumos/$f"; done
conf "$T/LISTA-VIGENTE.md" "$R/game-changers/LISTA-VIGENTE.md" "game-changers/LISTA-VIGENTE.md"
conf "$T/lista-vigente.json" "$R/game-changers/lista-vigente.json" "game-changers/lista-vigente.json"
nl=0; for d in $(ls -d "$R"/*/resultados-ab/2026-12-14-bracket); do n="$(basename "$(dirname "$(dirname "$d")")")"; if cmp -s "$T/LEIAME_$n.md" "$d/LEIAME.md"; then ok=$((ok+1)); nl=$((nl+1)); else ruim=$((ruim+1)); linhas+=("DIFERE  $n/resultados-ab/2026-12-14-bracket/LEIAME.md"); fi; done
linhas+=("ok      $nl LEIAMEs por deck (resultados-ab/2026-12-14-bracket/LEIAME.md)")
# controle negativo: o mesmo cmp tem de DIFERIR de um arquivo adulterado (senao a verificacao e vacua)
sed "s/Clash/Clxsh/" "$R/game-changers/LISTA-VIGENTE.md" > "$T/adulterado.md"
if cmp -s "$T/adulterado.md" "$R/game-changers/LISTA-VIGENTE.md"; then ruim=$((ruim+1)); linhas+=("FALHOU  controle negativo do cmp nao detectou adulteracao"); else ok=$((ok+1)); linhas+=("ok      controle negativo: arquivo adulterado difere (cmp detecta)"); fi
# skill: copia viva do repositorio == game-changers/LISTA-VIGENTE.md
conf "$R/game-changers/LISTA-VIGENTE.md" "$R/skills-backup/mtg-commander/references/game-changers-brackets.md" "skills-backup/mtg-commander/references/game-changers-brackets.md == LISTA-VIGENTE.md"
# cache: idempotencia (--dry nao deve achar nada a mudar) e bancos
python3 -I "$P/orquestracao/aplica_no_cache.py" "$R" --dry > "$T/dry.txt"
if grep -q "^entradas cujo game_changer mudou (incl. ausente -> False): 0$" "$T/dry.txt" && grep -q "legalidade alterada: \[\]" "$T/dry.txt"; then ok=$((ok+1)); linhas+=("ok      aplica_no_cache.py --dry: 0 entradas a mudar (idempotente)"); else ruim=$((ruim+1)); linhas+=("DIFERE  aplica_no_cache.py --dry achou algo a mudar"); fi
{ echo "Verificacao de reproducao (rodada 2026-12-14): $ok conferencias ok, $ruim divergencias"; printf '%s\n' "${linhas[@]}"; } | tee "$OUT"
rm -rf "$T"
[ "$ruim" -eq 0 ]
