#!/bin/bash
cd /home/user/MTG-Code/hei-bai-wurbg/resultados-ab/2026-12-16-substitutos-gc/orquestracao
echo "== confere_variantes_diferem $(date -u +%T)" > /tmp/claude-0/s/116410532163/scratchpad/hb/bateria.log
python3 -I confere_variantes_diferem_hb.py >> /tmp/claude-0/s/116410532163/scratchpad/hb/bateria.log 2>&1
echo "rc=$? confere" >> /tmp/claude-0/s/116410532163/scratchpad/hb/bateria.log
echo "== smoke $(date -u +%T)" >> /tmp/claude-0/s/116410532163/scratchpad/hb/bateria.log
python3 driver.py config.json smoke > ../resumos/smoke_hei_bai.txt 2>&1
echo "rc=$? smoke" >> /tmp/claude-0/s/116410532163/scratchpad/hb/bateria.log
echo "== instr $(date -u +%T)" >> /tmp/claude-0/s/116410532163/scratchpad/hb/bateria.log
python3 -I ab_hei_bai.py instr 300 > ../resumos/instrumentacao_so_leitura.txt 2>&1
echo "rc=$? instr" >> /tmp/claude-0/s/116410532163/scratchpad/hb/bateria.log
echo "== regressao $(date -u +%T)" >> /tmp/claude-0/s/116410532163/scratchpad/hb/bateria.log
python3 -I regressao_hei_bai.py 20000 1000 > ../resumos/log_regressao_hei_bai.txt 2>&1
echo "rc=$? regressao" >> /tmp/claude-0/s/116410532163/scratchpad/hb/bateria.log
echo "== det $(date -u +%T)" >> /tmp/claude-0/s/116410532163/scratchpad/hb/bateria.log
bash det_hei_bai.sh 1500 > ../resumos/log_det_hei_bai.txt 2>&1
echo "rc=$? det" >> /tmp/claude-0/s/116410532163/scratchpad/hb/bateria.log
echo ok > /tmp/claude-0/s/116410532163/scratchpad/hb/bateria.done
