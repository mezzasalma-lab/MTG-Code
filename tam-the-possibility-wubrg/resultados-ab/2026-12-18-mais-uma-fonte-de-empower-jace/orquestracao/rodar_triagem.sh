#!/bin/bash
# triagem de slot: leave-one-out (carta -> corpo inerte), N=2.000, padrao + resiliencia
R=/home/user/MTG-Code/tam-the-possibility-wubrg/resultados-ab/2026-12-18-mais-uma-fonte-de-empower-jace
python3 -I $R/orquestracao/ab_empower.py $R/orquestracao/config_triagem.json run 2000 1000000 todos todas >> $R/orquestracao/logs/triagem.log 2>&1
echo FIM >> $R/orquestracao/logs/triagem.log
