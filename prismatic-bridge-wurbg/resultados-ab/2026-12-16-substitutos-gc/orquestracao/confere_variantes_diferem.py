"""Confere que as variantes do A/B DIFEREM entre si e da base (Regra #10, item 4: variante que nao difere das outras e' vacua). Para cada lote e modo: por variante, quantas partidas
diferem da base em algum campo numerico; e quantas diferem em cada par de variantes que o simulador modela com o mesmo custo/efeito. Saida: `../resumos/variantes_diferem_pb.txt`."""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import abgen as A
import ab_pb as P
LOTES = [(2000, 0), (10000, 1000000)]
out = []
for N, s0 in LOTES:
    for modo in P.MODOS:
        vs = {}
        for v in P.VARIANTES:
            f = os.path.join(P.ARQ, "dados", f"ab_pb_N{N}_s{s0}_{modo}_{v}")
            if os.path.exists(f + ".json.xz"):
                vs[v] = A.carregar_raw(f)[v]
        if "base" not in vs:
            continue
        def dif(a, b):
            return sum(1 for (_, na), (_, nb) in zip(vs[a], vs[b]) if any(na.get(k) != nb.get(k) for k in set(na) | set(nb)))
        out.append(f"== N={N} sementes+{s0} modo={modo}: partidas que diferem da base (de {len(vs['base'])})")
        for v in vs:
            if v != "base":
                out.append(f"   {v:32s} {dif(v, 'base'):6d}")
        for a, b in (("disallow", "force_of_negation_sem_pitch"), ("counterflux", "disallow"), ("negate", "arcane_denial")):
            if a in vs and b in vs:
                out.append(f"   par {a} x {b}: {dif(a, b)} partidas diferem")
open(os.path.join(P.ARQ, "resumos", "variantes_diferem_pb.txt"), "w").write("\n".join(out) + "\n")
print("\n".join(out))
