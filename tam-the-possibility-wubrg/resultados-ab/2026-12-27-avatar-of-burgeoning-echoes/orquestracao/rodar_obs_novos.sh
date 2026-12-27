#!/bin/bash
# Observador nos 5 slots novos (S4-S8), DEPOIS do A/B deles (o fp de referencia e' o do `ab_*` desta pasta). Sinal de fim: logs/FIM_OBS2.txt.
cd "$(dirname "$0")" || exit 1
while [ ! -f logs/FIM.txt ]; do sleep 20; done
for modo in padrao resiliencia; do
  for v in Avatar_S4 Avatar_S5 Avatar_S6 Avatar_S7 Avatar_S8 inerte_S4 inerte_S5 inerte_S6 inerte_S7 inerte_S8; do
    [ -f "../dados/.pronto_obs_N10000_s3000000_${modo}__${v}" ] && continue
    python3 -I observa_avatar.py $modo $v 10000 3000000 >> logs/observador2.log 2>&1
  done
done
echo "fim $(date -u +%FT%TZ)" > logs/FIM_OBS2.txt
