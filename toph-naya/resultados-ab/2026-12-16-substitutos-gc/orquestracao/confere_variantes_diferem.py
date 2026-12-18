"""Confere que as variantes do A/B DIFEREM entre si e da base (Regra #10, item 4: variante que nao difere das outras e' vacua). Para cada lote e modo: por variante, quantas partidas
diferem da base em algum campo numerico; e quantas diferem em cada par (carta x a mesma carta com a politica de sacrificio desligada; cartas parecidas entre si). Saida: `../resumos/variantes_diferem_toph.txt`."""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import abgen as A
import ab_toph as T
LOTES = [(2000, 1000000), (10000, 3000000)]
PARES = (("mind_stone", "mind_stone_sem_sac"), ("commander_s_sphere", "commander_s_sphere_sem_sac"), ("all_fates_scroll", "all_fates_scroll_sem_sac"),
         ("talisman_of_impulse", "talisman_of_conviction"), ("talisman_of_impulse", "talisman_of_unity"), ("talisman_of_unity", "talisman_of_conviction"),
         ("fellwar_stone", "talisman_of_impulse"), ("birds_of_paradise", "ornithopter_of_paradise"), ("mind_stone", "control_blank_artifact"))
out = []
for N, s0 in LOTES:
    for modo in T.MODOS:
        vs = {}
        for v in T.VARIANTES:
            f = os.path.join(T.ARQ, "dados", f"ab_toph_N{N}_s{s0}_{modo}_{v}")
            if os.path.exists(f + ".json.xz"):
                vs[v] = A.carregar_raw(f)[v]
        if "base" not in vs:
            continue
        def dif(a, b):
            return sum(1 for (_, na), (_, nb) in zip(vs[a], vs[b]) if any(na.get(k) != nb.get(k) for k in set(na) | set(nb)))
        out.append(f"== N={N} sementes+{s0} modo={modo}: partidas que diferem da base (de {len(vs['base'])})")
        for v in vs:
            if v != "base":
                out.append(f"   {v:34s} {dif(v, 'base'):6d}")
        for a, b in PARES:
            if a in vs and b in vs:
                out.append(f"   par {a} x {b}: {dif(a, b)} partidas diferem")
open(os.path.join(T.ARQ, "resumos", "variantes_diferem_toph.txt"), "w").write("\n".join(out) + "\n")
print("\n".join(out))
