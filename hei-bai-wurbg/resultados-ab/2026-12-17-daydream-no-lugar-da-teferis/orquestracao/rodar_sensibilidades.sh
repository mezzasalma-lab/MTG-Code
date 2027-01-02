#!/bin/bash
# Sensibilidades do A/B "Daydream no lugar da Teferi's" (2026-12-17): cada conjunto de chaves de sensibilidade (uma chave de motor por vez desligada, ou politica alternativa escolhida por MIM)
# com as 4 variantes que decidem: base, Teferi's -> Daydream, Teferi's -> Control Blank Sorcery (o Daydream sem o texto), Teferi's -> Control Blank Instant (a Teferi's sem o texto).
# N=10.000, sementes 7.100.000+ (as MESMAS do lote principal: pareavel com `depois`), os dois modos. Espera o sinal do lote principal (arquivo, nunca `pgrep -f`).
# Sinal: ../dados/.sensibilidades_pronto (ou .sensibilidades_falhou).
cd "$(dirname "$0")" || exit 1
while [ ! -f ../dados/.lote_principal_pronto ]; do
  [ -f ../dados/.lote_principal_falhou ] && { echo "lote principal falhou" > ../dados/.sensibilidades_falhou; exit 1; }
  sleep 20
done
rm -f ../dados/.sensibilidades_pronto ../dados/.sensibilidades_falhou
for CH in prot_off prot_leftover prot_free blink_always blink_off sem_pass2 sem_cmd_etb sem_new_object_sick sem_target_at_cast sem_x_no_tokens sem_rebound_kitten; do
  python3 -I ab_hei_bai.py run 10000 7100000 ambos $CH base par:teferi_s_protection:daydream par:teferi_s_protection:control_blank_sorcery par:teferi_s_protection:control_blank_instant \
    || { echo "FALHOU $CH" > ../dados/.sensibilidades_falhou; exit 1; }
done
date -u +%FT%TZ > ../dados/.sensibilidades_pronto
