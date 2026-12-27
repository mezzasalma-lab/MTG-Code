#!/bin/bash
# Rodada Avatar of Burgeoning Echoes no Tam (2026-12-27). Roda em sequencia (4 processos cada): (1) observador so' de leitura nas 6 variantes de S1-S3 (Avatar e corpo inerte) x 2 modos;
# (2) A/B pareado das variantes novas (slots S4-S8, Avatar e corpo inerte) x 2 modos, N = 10.000, sementes 3.000.000..3.009.999. Sinal de fim: logs/FIM.txt (nunca pgrep -f).
cd "$(dirname "$0")" || exit 1
mkdir -p logs
for modo in padrao resiliencia; do
  for v in Avatar_S1 Avatar_S2 Avatar_S3 inerte_S1 inerte_S2 inerte_S3; do
    [ -f "../dados/.pronto_obs_N10000_s3000000_${modo}__${v}" ] && continue
    python3 -I observa_avatar.py $modo $v 10000 3000000 >> logs/observador.log 2>&1
  done
done
python3 -I ab_empower.py config.json run 10000 3000000 padrao novos >> logs/ab_novos.log 2>&1
python3 -I ab_empower.py config.json run 10000 3000000 resiliencia novos >> logs/ab_novos.log 2>&1
echo "fim $(date -u +%FT%TZ)" > logs/FIM.txt
