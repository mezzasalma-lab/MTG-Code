"""Quantas partidas (mesma semente) GANHAM e quantas PERDEM a Tam conjurada ate' T2 e ate' T3 entre `antes` e cada variante. Funcao so' do bruto arquivado
(dados/raw_ab_*.json.xz). Responde ao custo do `UNTAPPED_ENABLING_PICK` (so_T2 x so_T1): o A/B so' mostra a media; aqui estao as contagens por partida.
Uso:  python3 -I transicoes_comandante.py      (de qualquer pasta)"""
import os, sys, glob
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A

total_pares = 0
for arq in sorted(glob.glob(os.path.join(AQUI, "..", "dados", "raw_ab_*.json.xz"))):
    base = arq[:-len(".json.xz")]
    res = A.carregar_raw(base)
    n = len(res["antes"])
    print(f"== {os.path.basename(base)}  (N={n})")
    print("   %-18s %14s %14s %14s %14s %12s" % ("variante", "ganha ate T2", "perde ate T2", "ganha ate T3", "perde ate T3", "saldo ate T3"))
    for v in res:
        if v == "antes":
            continue
        g2 = p2 = g3 = p3 = 0
        for (fa, a), (fv, b) in zip(res["antes"], res[v]):
            a2, b2 = a["commander_cast_turn__ate_T2"], b["commander_cast_turn__ate_T2"]
            a3, b3 = a["commander_cast_turn__ate_T3"], b["commander_cast_turn__ate_T3"]
            g2 += (a2 == 0 and b2 == 1); p2 += (a2 == 1 and b2 == 0)
            g3 += (a3 == 0 and b3 == 1); p3 += (a3 == 1 and b3 == 0)
            total_pares += 1
        print("   %-18s %14d %14d %14d %14d %+12d" % (v, g2, p2, g3, p3, g3 - p3))
    print()
print("pares (antes, variante) comparados:", total_pares)
sys.exit(0 if total_pares > 0 else 1)
