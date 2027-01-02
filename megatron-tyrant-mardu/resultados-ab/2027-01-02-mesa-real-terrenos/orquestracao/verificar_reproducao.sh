#!/bin/bash
# Verifica, so' a partir dos brutos arquivados, que (1) os hashes batem, (2) os .xz sao validos, (3) cada tabela de `resumos/` sai byte a byte igual ao regerar,
# (4) o simulador vivo reproduz jogo a jogo o bruto `sim_atual_std` (re-simula 10.000 partidas, ~11 s). Uso (da raiz da pasta): bash orquestracao/verificar_reproducao.sh
# NAO edite o simulador enquanto roda (a etapa 4 re-simula o arquivo vivo).
set -u
cd "$(dirname "$0")/.."; R="$(pwd)"; T="$(mktemp -d)"; ok=0; falha=0
chk() { if [ "$1" = ok ]; then ok=$((ok+1)); echo "ok    $2"; else falha=$((falha+1)); echo "FALHA $2"; fi; }
( sha256sum -c SHA256SUMS > "$T/sha.txt" 2>&1 ) && chk ok "SHA256SUMS" || chk f "SHA256SUMS (ver $T/sha.txt)"
for f in $(find dados -name '*.xz'); do xz -t "$f" 2>/dev/null && chk ok "xz -t $f" || chk f "xz -t $f"; done
cmpf() { if cmp -s "$1" "$2"; then chk ok "cmp $3"; else chk f "cmp $3"; fi; }
python3 -I orquestracao/comparar.py > "$T/c.md" 2>&1;                                    cmpf "$T/c.md" resumos/comparacao_site_simulador.md comparacao_site_simulador.md
python3 -I orquestracao/estrutura_deck.py > "$T/e.txt" 2>&1;                              cmpf "$T/e.txt" resumos/estrutura_deck.txt estrutura_deck.txt
python3 -I orquestracao/hiper_e_duas_partidas.py > "$T/h.txt" 2>&1;                       cmpf "$T/h.txt" resumos/hiper_e_duas_partidas.txt hiper_e_duas_partidas.txt
python3 -I orquestracao/pareado_wip.py > "$T/p.md" 2>&1;                                  cmpf "$T/p.md" resumos/pareado_wip.md pareado_wip.md
( for v in atual pre_wip; do for m in std resil; do python3 -I orquestracao/resumir.py dados/sim/sim_${v}_${m}.json.xz; done; done ) > "$T/r1.md" 2>&1; cmpf "$T/r1.md" resumos/resumo_sim_padrao_e_resil.md resumo_sim_padrao_e_resil.md
python3 -I orquestracao/resumir.py dados/sim/sim_atual_std_mao_dois_terrenos.json.xz dados/sim/sim_atual_std_mao_sempre.json.xz > "$T/r2.md" 2>&1; cmpf "$T/r2.md" resumos/resumo_sim_regra_de_mao.md resumo_sim_regra_de_mao.md
mkdir -p "$T/site"; for k in m1 m2 m3; do mkdir -p "$T/site/$k"; for f in dados/site/$k/*.xz; do xz -dc "$f" > "$T/site/$k/$(basename "$f" .xz)"; done; touch "$T/site/$k/DONE"; done
python3 -I orquestracao/extrai_site.py "$T/site" > "$T/s.txt" 2>&1;                       cmpf "$T/s.txt" resumos/site_extrai.txt site_extrai.txt
# SEM_RESIM=1 pula a etapa 4 (usado so' no controle de corte, numa copia da pasta fora da arvore do repositorio, onde o simulador vivo nao existe)
if [ "${SEM_RESIM:-0}" != 1 ]; then
python3 -s orquestracao/medir_terrenos.py atual std 10000 10 "$T/re.json.xz" 3000000 3 > "$T/re.log" 2>&1
python3 -I - "$T/re.json.xz" dados/sim/sim_atual_std.json.xz <<'PY' && chk ok "re-simulacao do simulador vivo == bruto sim_atual_std (jogo a jogo)" || chk f "re-simulacao do simulador vivo != bruto (o simulador vivo mudou desde 2027-01-02, ver codigo no LEIAME)"
import json, lzma, sys
a = json.load(lzma.open(sys.argv[1], "rt")); b = json.load(lzma.open(sys.argv[2], "rt"))
sys.exit(0 if a["jogos"] == b["jogos"] and len(a["jogos"]) == 10000 else 1)
PY
fi
echo "resumo: ok=$ok falha=$falha (temporarios em $T)"; [ "$falha" = 0 ]
