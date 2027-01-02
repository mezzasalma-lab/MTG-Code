#!/bin/bash
# Bateria FINAL do simulador (partes 1+2+3) da rodada "mais uma fonte de Empower Jace" (Tam, 2026-12-21; Regra #10 do CLAUDE.md).
# smoke -> bit-identidade (20.000 x 2 modos) -> regressao da LISTA ATUAL (20.000 x 2 modos x chaves ON/OFF) -> regressao das candidatas (5.000 x 3 modos) -> determinismo (3 PYTHONHASHSEED x 1.500 sementes x 2 modos, 3 configuracoes).
# NAO edite tam_goldfish_v1.py enquanto isto roda. Sinais em logs/sinais.txt.
R=/home/user/MTG-Code
D=$R/tam-the-possibility-wubrg/resultados-ab/2026-12-18-mais-uma-fonte-de-empower-jace
cd $D/orquestracao || exit 1
SIN=$D/orquestracao/logs/sinais.txt
echo "bateria inicio $(date -u +%F\ %T) sim=$(sha256sum $R/tam-the-possibility-wubrg/tam_goldfish_v1.py | cut -c1-12)" >> $SIN
python3 -I valida_empower3.py smoke 0 0 _parte3 > logs/smoke_final.log 2>&1; echo "smoke fim $(date -u +%T)" >> $SIN
python3 -I valida_empower3.py bitid 20000 0 _parte3 > logs/bitid_final.log 2>&1; echo "bitid fim $(date -u +%T)" >> $SIN
REG_SEL=lista REG_MODOS=padrao,resiliencia python3 -I valida_empower3.py reg 0 20000 _lista_atual > logs/reg_lista.log 2>&1; echo "reg_lista fim $(date -u +%T)" >> $SIN
REG_SEL=cands python3 -I valida_empower3.py reg 0 5000 _candidatas > logs/reg_cands.log 2>&1; echo "reg_cands fim $(date -u +%T)" >> $SIN
RES=$D/resumos
cd $R/varredura-2026-10-05/scripts || exit 1
SH=$(sha256sum $R/tam-the-possibility-wubrg/tam_goldfish_v1.py | cut -c1-12)
{ echo "Determinismo, LISTA ATUAL, $(date -u +%F\ %T) UTC, simulador $SH"; bash det_check.sh tam-the-possibility-wubrg tam_goldfish_v1.py 12 1500; } > $RES/determinismo_lista_atual.txt 2>&1
echo "det1 fim $(date -u +%T)" >> $SIN
{ echo "Determinismo, AVATAR no S1 + CRYOMANCER no S2 + PROTEGE no S3 + MACHINATIONS no lugar da Birds, $(date -u +%F\ %T) UTC, simulador $SH"; FLAGS='{"SWAPS":[["Teferi'"'"'s Talent","Avatar of Burgeoning Echoes"],["Kiora of Salt and Sand","Way of the Cryomancer"],["The Eternal Wanderer","Protege'"'"'s Awakening"],["Birds of Paradise","Jace'"'"'s Machinations"]]}' bash det_check.sh tam-the-possibility-wubrg tam_goldfish_v1.py 12 1500; } > $RES/determinismo_avatar_cryo_protege_machinations.txt 2>&1
echo "det2 fim $(date -u +%T)" >> $SIN
{ echo "Determinismo, TAM'S RESISTANCE no S1 + REWRITE REGRETS no S2 + JACE RS no S3 + MENTOR no lugar da Birds, $(date -u +%F\ %T) UTC, simulador $SH"; FLAGS='{"SWAPS":[["Teferi'"'"'s Talent","Tam'"'"'s Resistance"],["Kiora of Salt and Sand","Rewrite Regrets"],["The Eternal Wanderer","Jace, Reality Sculptor"],["Birds of Paradise","Way of the Mentor"]]}' bash det_check.sh tam-the-possibility-wubrg tam_goldfish_v1.py 12 1500; } > $RES/determinismo_tamres_rewrite_jacers_mentor.txt 2>&1
echo "det3 fim $(date -u +%T)" >> $SIN
echo "bateria fim $(date -u +%F\ %T)" >> $SIN
