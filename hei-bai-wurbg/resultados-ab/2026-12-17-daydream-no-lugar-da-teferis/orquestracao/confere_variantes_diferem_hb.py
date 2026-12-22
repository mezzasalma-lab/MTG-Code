"""[2026-12-17: Daydream no lugar da Teferi's; so' o lote 10.000/7.100.000, cortes = so' o slot da Teferi's + os 3 controles dos outros cortes; mais: o motor novo (`depois`) x o antigo (`motor_1216`) na mesma variante]
Confere que as variantes do A/B DIFEREM entre si e da base (Regra #10, item 4: variante que nao difere das outras e' vacua). Para cada lote e modo: por variante, quantas partidas diferem da base em
algum campo numerico (comparando todos os campos do bruto); pares de cartas parecidas (Hondens entre si, Eidolon x Setessan, Cloudshift x Flicker, Chromatic Lantern x Fellwar Stone, controles entre si);
e, para cada conjunto de chaves de sensibilidade, quantas partidas da variante-base e dos 4 controles diferem do conjunto `depois`.
Saida: `../resumos/variantes_diferem_hb.txt`. Uso: python3 -I confere_variantes_diferem_hb.py [N seed0 ...]  (padrao: lotes 2000/6000000 e 10000/7000000)."""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import abgen as A
import ab_hei_bai as H
LOTES = [(10000, 7100000)]
PARES = (("daydream", "control_blank_sorcery"), ("daydream", "cloudshift"), ("cloudshift", "flicker_of_fate"), ("daydream", "control_blank_instant"), ("control_blank_sorcery", "control_blank_instant"),
         ("jukai_naturalist", "fellwar_stone"), ("fellwar_stone", "rampant_growth"), ("rampant_growth", "control_blank_instant"), ("eidolon_of_blossoms", "setessan_champion"),
         ("honden_of_infinite_rage", "go_shintai_of_boundless_vigor"), ("go_shintai_of_boundless_vigor", "sanctum_of_tranquil_light"))
CONJ_SENS = [c for c in H.CONJUNTOS_DE_CHAVES if c not in ("depois",)]
out = []


def carrega(N, s0, modo, chaves, var):
    f = os.path.join(H.ARQ, "dados", f"ab_hb_N{N}_s{s0}_{modo}_{chaves}__{var}")
    return A.carregar_raw(f)[var] if os.path.exists(f + ".json.xz") else None


def dif(a, b):
    return sum(1 for (_, na), (_, nb) in zip(a, b) if any(na.get(k) != nb.get(k) for k in set(na) | set(nb)))


for N, s0 in LOTES:
    for modo in H.MODOS:
        base = carrega(N, s0, modo, "depois", "base")
        if base is None:
            continue
        out.append(f"== N={N} sementes+{s0} modo={modo} chaves=depois: partidas que diferem da base (de {len(base)})")
        for corte in H.CORTES:
            for cand in H.CANDIDATAS + H.BLANKS:
                v = H.var_id(corte, cand)
                rs = carrega(N, s0, modo, "depois", v)
                if rs is not None:
                    out.append(f"   {v:62s} {dif(rs, base):6d}")
        for corte in H.CORTES:
            for a, b in PARES:
                ra, rb = carrega(N, s0, modo, "depois", f"{H.slug(corte)}__{a}"), carrega(N, s0, modo, "depois", f"{H.slug(corte)}__{b}")
                if ra is not None and rb is not None:
                    out.append(f"   par {H.slug(corte)}: {a} x {b}: {dif(ra, rb)} partidas diferem")
        for ch in CONJ_SENS:
            partes = []
            for v in ["base", "teferi_s_protection__daydream", "teferi_s_protection__control_blank_sorcery", "teferi_s_protection__control_blank_instant"]:
                x, y = carrega(N, s0, modo, ch, v), carrega(N, s0, modo, "depois", v)
                if x is not None and y is not None:
                    partes.append(f"{v.split('__')[1] if v != 'base' else 'base'}={dif(x, y)}")
            if partes:
                out.append(f"   conjunto `{ch}` x `depois` (partidas que diferem): " + ", ".join(partes))
for N, s0 in LOTES:
    for modo in H.MODOS:
        partes = []
        for v in ["base", "teferi_s_protection__daydream", "teferi_s_protection__control_blank_sorcery", "teferi_s_protection__control_blank_instant", "teferi_s_protection__cloudshift",
                  "teferi_s_protection__jukai_naturalist", "teferi_s_protection__fellwar_stone"]:
            x, y = carrega(N, s0, modo, "motor_1216", v), carrega(N, s0, modo, "depois", v)
            if x is not None and y is not None:
                partes.append(f"{v.split('__')[1] if v != 'base' else 'base'}={dif(x, y)}")
        if partes:
            out.append(f"== N={N} modo={modo}: motor `motor_1216` x `depois`, partidas que diferem (de {N}): " + ", ".join(partes))
open(os.path.join(H.ARQ, "resumos", "variantes_diferem_hb.txt"), "w").write("\n".join(out) + "\n")
print("\n".join(out))
