#!/bin/bash
# Determinismo entre processos (CLAUDE.md Regra #10, item 3): 3 PYTHONHASHSEED x 1.500 sementes x 2 modos (padrao, resiliencia), campo a campo, no estado final.
# Duas configuracoes: (a) a LISTA ATUAL (Sanctum fora da biblioteca) e (b) a Sanctum no lugar do Baxter Building (a Sanctum exercitada: behold, entrada virada/desvirada, empower, fetch).
# Roda de DENTRO de varredura-2026-10-05/scripts (o det_check.sh chama det_fields.py por caminho relativo; da raiz ele da' JSONDecodeError e um "0 divergentes" de mentira).
# NAO edite tam_goldfish_v1.py enquanto isto roda. O playtester (OPP_PLAYTESTER) nao e' coberto por este script (so' os 2 modos do det_check.sh).
R=/home/user/MTG-Code
RES="$R/tam-the-possibility-wubrg/resultados-ab/2026-12-17-theorists-sanctum/resumos"
cd "$R/varredura-2026-10-05/scripts" || exit 1
{ echo "Determinismo, LISTA ATUAL, $(date -u +%F\ %T) UTC, simulador $(sha256sum $R/tam-the-possibility-wubrg/tam_goldfish_v1.py | cut -c1-12)"; bash det_check.sh tam-the-possibility-wubrg tam_goldfish_v1.py 12 1500; } > "$RES/determinismo_lista_atual.txt" 2>&1
{ echo "Determinismo, SANCTUM NO LUGAR DO BAXTER, $(date -u +%F\ %T) UTC, simulador $(sha256sum $R/tam-the-possibility-wubrg/tam_goldfish_v1.py | cut -c1-12)"; FLAGS='{"SWAPS":[["Baxter Building","Theorist'"'"'s Sanctum"]]}' bash det_check.sh tam-the-possibility-wubrg tam_goldfish_v1.py 12 1500; } > "$RES/determinismo_sanctum_no_lugar_do_baxter.txt" 2>&1
echo "det $(date -u +%H:%M:%S)" >> "$R/tam-the-possibility-wubrg/resultados-ab/2026-12-17-theorists-sanctum/orquestracao/logs/sinais.txt"
