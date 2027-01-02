#!/bin/bash
# Refaz os resumos do goldfish manual #7 so' do bruto (dados/goldfish_manual_7_bruto.json) e compara byte a byte (cmp) com os salvos.
# Os replays, a medicao do terreno e os testes usam o simulador do repositorio (../../../tam_goldfish_v1.py): se o simulador mudar, eles mudam.
# Uso: bash verificar_reproducao.sh   -> resumos do bruto + 3 replays + replay em 300 ordens (3 modos) + medicao descritiva do terreno (2.000 x 2 modos) + replay exploratorio da variante do terreno (4 saidas) + testes
# NAO re-executa: rulings_ao_vivo.py (API do Scryfall, nao reproduz offline) nem fatos_das_duvidas.py (so' do bruto; ver abaixo, esta' incluido).
cd "$(dirname "$0")"
ok=0; total=0; T=$(mktemp -d)
cmpf() { total=$((total+1)); if cmp -s "$T/$1" "../resumos/$2"; then echo "IGUAL  $2"; ok=$((ok+1)); else echo "DIFERE $2"; fi; }
python3 -I linha_do_tempo.py > $T/a; cmpf a linha_do_tempo.txt
python3 -I eventos_compactos.py > $T/b; cmpf b eventos_compactos.txt
python3 -I deltas_lealdade.py > $T/c; cmpf c deltas_lealdade.txt
python3 -I pws_por_turno.py > $T/d; cmpf d pws_por_turno.txt
python3 -I pws_por_turno.py --com-copias-garruk > $T/e; cmpf e pws_por_turno_com_copias_garruk.txt
python3 -I fatos_das_duvidas.py > $T/f; cmpf f fatos_das_duvidas.txt
for n in 1 2 3; do PYTHONHASHSEED=0 python3 -I replay_manual_7.py $n > $T/r$n 2>&1; cmpf r$n replay_semente_$n.txt; done
for cfg in "padrao default" "resiliencia default" "resiliencia playtester"; do set -- $cfg; PYTHONHASHSEED=0 python3 -I replay_escala_7.py 300 $1 $2 > $T/s_$1_$2 2>&1; cmpf s_$1_$2 replay_escala_300_$1_$2.txt; done
for m in padrao resiliencia; do PYTHONHASHSEED=0 python3 -I mede_terreno_libera_magia.py 2000 $m > $T/m_$m 2>&1; cmpf m_$m mede_terreno_libera_magia_$m.txt; done
for cfg in "padrao default" "resiliencia playtester"; do set -- $cfg; for v in atual variante; do PYTHONHASHSEED=0 python3 -I replay_escala_7_variante_terreno.py 300 $1 $2 $v > $T/v_$1_$2_$v 2>&1; cmpf v_$1_$2_$v replay_escala_300_$1_$2_terreno_$v.txt; done; done   # EXPLORATORIO
(cd ../../../testes && PYTHONHASHSEED=0 python3 -I rodar_testes.py 2>&1 | tail -1) > $T/t; cmpf t testes_tam_todos.txt
PYTHONHASHSEED=0 python3 -I lista_testes_manual7.py > $T/l 2>&1; cmpf l testes_manual7_lista.txt      # uma linha por teste: pega troca de teste que falha por um que passa
rm -rf $T
echo "$ok/$total saidas byte a byte iguais"
