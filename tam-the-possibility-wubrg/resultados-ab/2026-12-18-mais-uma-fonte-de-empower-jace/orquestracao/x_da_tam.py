"""Metrica de USO que o `soma` de 4 indicadores nao ve (2026-12-21): quanto a Tam realmente prolifera. Compara candidata - corpo inerte (mesmo slot, mesma semente) em
`m_tam_activations`, `m_tam_x_total` (soma dos X das ativacoes da Tam), `m_proliferates_total` e `m_loyalty_counters_by_proliferate`, N=10.000. Sao CONTAGENS SEM TETO (uso, nao desfecho; regra de 2026-09-25: loops
inflam a media), entao reporta a media, a media com teto (winsorizada no percentil 99 da PROPRIA coluna na base) e o maximo. IC95% = 1,96*dp(dif)/raiz(N). Funcao so' dos brutos arquivados.
Uso: python3 -I x_da_tam.py <N> [seed0] -> grava resumos/x_da_tam_N<N>.md"""
import math, os, statistics as st, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A
ARQ = os.path.abspath(os.path.join(AQUI, ".."))
N = int(sys.argv[1]); SEED0 = int(sys.argv[2]) if len(sys.argv) > 2 else (1000000 if N == 2000 else 3000000)
COLS = [("m_tam_activations", "ativacoes da Tam"), ("m_tam_x_total", "soma dos X da Tam"), ("m_proliferates_total", "proliferates (total)"), ("m_loyalty_counters_by_proliferate", "marcadores de lealdade por proliferate")]
CANDS = ["TamRes", "Rewrite", "Avatar", "Mentor", "JaceRS"]; SLOTS = ["S1", "S2", "S3"]


def carrega(modo, v):
    nome = f"ab_N{N}_s{SEED0}_{modo}__{v}"
    p = os.path.join(ARQ, "dados", nome)
    if not os.path.exists(p + ".json.xz") or not os.path.exists(os.path.join(ARQ, "dados", f".pronto_{nome}")):
        return None
    return A.carregar_raw(p)[v]


def dif(a, b):
    d = [y - x for x, y in zip(a, b)]
    return st.mean(d), (1.96 * st.stdev(d) / math.sqrt(len(d)) if len(set(d)) > 1 else 0.0)


def q99(v):
    s = sorted(v); return s[int(0.99 * (len(s) - 1))]


out = [f"# X da Tam e proliferates: candidata − corpo inerte (N = {N}, sementes {SEED0}..{SEED0 + N - 1}); função só dos brutos arquivados\n",
       "Contagens SEM TETO são só USO (loops inflam a média): cada célula traz a diferença da média e, entre colchetes, a da média com teto (valores acima do percentil 99 da coluna na `base` cortados nele nas duas pontas). Positivo = a candidata prolifera mais que o corpo inerte no mesmo slot. Média dos 3 slots (S1, S2, S3).\n"]
for modo in ("padrao", "resiliencia"):
    base = carrega(modo, "base")
    if base is None:
        continue
    cap = {c: q99([x[1].get(c, 0.0) for x in base]) for c, _ in COLS}
    out += [f"## Modo {modo}\n", "Teto (p99 da base): " + ", ".join(f"{n} = {cap[c]:.0f}" for c, n in COLS) + "\n",
            "| candidata | " + " | ".join(n for _, n in COLS) + " |", "|---|" + "---|" * len(COLS)]
    for cand in CANDS:
        cells = []
        for c, n in COLS:
            ds, dc = [], []
            ok = True
            for s in SLOTS:
                a, b = carrega(modo, f"inerte_{s}"), carrega(modo, f"{cand}_{s}")
                if a is None or b is None:
                    ok = False; break
                ds.append([y[1].get(c, 0.0) - x[1].get(c, 0.0) for x, y in zip(a, b)])
                dc.append([min(y[1].get(c, 0.0), cap[c]) - min(x[1].get(c, 0.0), cap[c]) for x, y in zip(a, b)])
            if not ok:
                cells.append("—"); continue
            m = [sum(z) / 3 for z in zip(*ds)]; mc = [sum(z) / 3 for z in zip(*dc)]
            cells.append(f"{st.mean(m):+.3f}±{1.96*st.stdev(m)/math.sqrt(len(m)):.3f} [{st.mean(mc):+.3f}±{1.96*st.stdev(mc)/math.sqrt(len(mc)):.3f}]")
        out.append(f"| {cand} | " + " | ".join(cells) + " |")
    mx = {c: max(x[1].get(c, 0.0) for x in base) for c, _ in COLS}
    out += ["", "Máximo por partida na `base`: " + ", ".join(f"{n} = {mx[c]:.0f}" for c, n in COLS), ""]
open(os.path.join(ARQ, "resumos", f"x_da_tam_N{N}.md"), "w", encoding="utf-8").write("\n".join(out))
print("\n".join(out))
