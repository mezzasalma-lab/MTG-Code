"""Uso do Daydream no A/B (2026-12-17): lê só os brutos arquivados (lote principal `depois`, N=10.000, sementes +7.100.000) e conta, por modo, quanto a carta é CONJURADA (do Daydream: casts, flashbacks, contadores,
blinks do comandante, Shrines que o ETB do Hei Bai buscou por blink) e a frequência de partidas em que isso acontece. Uso: python3 -I uso_daydream.py > ../resumos/uso_daydream.txt"""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import abgen as A
V = "teferi_s_protection__daydream"
CAMPOS = ["daydream_casts_total", "daydream_flashbacks_total", "daydream_counters_total", "commander_blinks_total", "commander_etb_shrines_total", "commander_blink_etb_shrines_total", "protection_cast_total", "interaction_spells_cast"]
for modo in ("padrao", "resiliencia"):
    for var, rot in ((V, "Teferi's -> Daydream"), ("base", "lista atual (com Teferi's)")):
        f = os.path.join(AQUI, "..", "dados", f"ab_hb_N10000_s7100000_{modo}_depois__{var}")
        r = A.carregar_raw(f)[var]
        n = len(r)
        print(f"## {modo} | {rot} | N={n}")
        ks = sorted({k for _, d in r for k in d})
        for c in CAMPOS:
            if c not in ks:
                print(f"  {c:38s} (coluna ausente)")
                continue
            vals = [d.get(c, 0) or 0 for _, d in r]
            print(f"  {c:38s} media {sum(vals) / n:8.4f} | partidas com >=1: {sum(1 for v in vals if v > 0):5d} ({100 * sum(1 for v in vals if v > 0) / n:5.1f}%)")
        extra = [k for k in ks if "prote" in k.lower() or "teferi" in k.lower() or "phase" in k.lower()]
        for c in extra:
            vals = [d.get(c, 0) or 0 for _, d in r]
            if any(isinstance(v, (int, float)) for v in vals):
                print(f"  {c:38s} media {sum(v for v in vals if isinstance(v, (int, float))) / n:8.4f}")
        print()
