"""Resumo do A/B dos substitutos do Ancient Tomb: refaz as tabelas SO' dos brutos arquivados em `../dados/ab_ur_N<N>_s<seed0>_<modo>_<variante>.json.xz` (a tabela publicada e' funcao so'
do bruto). Diferenca pareada (variante - base, mesma semente, carta trocada NA MESMA POSICAO da lista) com IC95% = 1,96 * dp(dif) / raiz(N). So' metricas LIMITADAS por partida
(indicadores 0/1, contagens de turnos <= 8, mana por turno); contagens de uso (tutores, fetches...) sao so' o uso da carta, nao decidem.
Uso: python3 -I resumo_ab_ur.py <N> <seed0> [<arquivo_saida_sem_ext>]"""
import json, math, os, statistics as st, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A

N, SEED0 = int(sys.argv[1]), int(sys.argv[2])
ARQ = os.path.abspath(os.path.join(AQUI, ".."))
DADOS = os.path.join(ARQ, "dados")
SAIDA = sys.argv[3] if len(sys.argv) > 3 else os.path.join(ARQ, "resumos", f"ab_ur_N{N}_s{SEED0}")
MODOS = ("padrao", "resiliencia")

# (campo, rotulo, unidade): indicadores viram pontos percentuais
PRINCIPAIS = [
    ("commander_cast_turn__ate_T3", "comandante ate T3", "pp"),
    ("commander_cast_turn__ate_T4", "comandante ate T4", "pp"),
    ("commander_cast_turn__ate_T5", "comandante ate T5", "pp"),
    ("commander_cast_turn__ate_T6", "comandante ate T6", "pp"),
    ("commander_cast_turn__nunca", "comandante NUNCA (T8)", "pp"),
    ("color_screw_turns", "turnos com falta de cor", "n"),
    ("first_color_screw_turn__nunca", "nunca faltou cor", "pp"),
    ("base_mana_T3", "mana permanente T3", "n"),
    ("base_mana_T4", "mana permanente T4", "n"),
    ("base_mana_T5", "mana permanente T5", "n"),
    ("lethal_proxy_turn__ate_T6", "letal proxy ate T6", "pp"),
    ("lethal_proxy_turn__nunca", "letal proxy NUNCA (T8)", "pp"),
    ("bladewing_loop_turn__nunca", "infinito da Bladewing NUNCA (T8)", "pp"),
    ("life", "vida final", "n"),
]
USO = [("maelstrom_tutors_total", "tutores Maelstrom"), ("tutors_used_total", "tutores (todos)"), ("fetches_cracked_total", "fetches quebradas"), ("evolving_cracked_total", "Evolving Wilds"),
       ("crucible_mana_total", "mana da Crucible"), ("globe_counters_total", "contadores da Globe"), ("sphere_draws_total", "compras da Sphere"), ("orchard_tokens_given", "fichas dadas (Orchard)"),
       ("lapis_scries_total", "scry 2 (Lapis)")]


def carrega(modo, var):
    p = os.path.join(DADOS, f"ab_ur_N{N}_s{SEED0}_{modo}_{var}")
    if not os.path.exists(p + ".json.xz"):
        return None
    return A.carregar_raw(p)[var]


def diff(a, b):
    d = [y - x for x, y in zip(a, b)]
    m = st.mean(d)
    h = 0.0 if len(set(d)) == 1 else 1.96 * st.stdev(d) / math.sqrt(len(d))
    return m, h


def col(rs, campo):
    return [r[1].get(campo, 0.0) for r in rs]


def fmt(m, h, un):
    k = 100.0 if un == "pp" else 1.0
    s = "*" if h > 0 and abs(m) > h else " "
    return f"{m * k:+.2f} ±{h * k:.2f}{s}"


variantes = None
for md in MODOS:
    b = carrega(md, "base")
    assert b is not None and len(b) == N, f"base de {md} ausente"
variantes = sorted({f.split(f"_{MODOS[0]}_")[1].rsplit(".json.xz", 1)[0] for f in os.listdir(DADOS) if f.startswith(f"ab_ur_N{N}_s{SEED0}_{MODOS[0]}_") and f.endswith(".json.xz")} - {"base"})
linhas, js = [], {}
for md in MODOS:
    base = carrega(md, "base")
    linhas += [f"## Modo {md} (N={N}, sementes {SEED0}..{SEED0 + N - 1}; diferenca = variante - base; * = |dif| > IC95%)", "",
               "Base (lista atual, com o Ancient Tomb): " + " | ".join(f"{r} {st.mean(col(base, c)) * (100 if u == 'pp' else 1):.2f}{'%' if u == 'pp' else ''}" for c, r, u in PRINCIPAIS), ""]
    cab = "| candidata | " + " | ".join(r + (" (pp)" if u == "pp" else "") for c, r, u in PRINCIPAIS) + " | idênticas à base (todos os campos numéricos) |"
    linhas += [cab, "|" + "---|" * (len(PRINCIPAIS) + 2)]
    tab = {}
    for v in variantes:
        rs = carrega(md, v)
        if rs is None or len(rs) != N:
            continue
        cel, d = [], {}
        for c, r, u in PRINCIPAIS:
            a, bb = col(base, c), col(rs, c)
            m, h = diff(a, bb)
            d[c] = (m, h)
            cel.append(fmt(m, h, u))
        iguais = sum(1 for x, y in zip(base, rs) if x[1] == y[1])
        tab[v] = {"dif": d, "iguais": iguais, "uso": {c: st.mean(col(rs, c)) for c, _ in USO}}
        linhas.append(f"| {v} | " + " | ".join(cel) + f" | {100 * iguais / N:.1f}% |")
    linhas += ["", "Uso da carta (media por partida): " + "; ".join(f"{v}: " + ", ".join(f"{r} {t['uso'][c]:.3f}" for c, r in USO if t['uso'][c] > 0) for v, t in tab.items() if any(t['uso'][c] > 0 for c, _ in USO)), ""]
    js[md] = tab
    # --- segunda leitura: candidata - controle Wastes (terreno incolor sem nenhum texto = o "piso" de trocar a Tomb por um terreno de 1 mana) ---
    ctl = carrega(md, "wastes")
    if ctl is not None and len(ctl) == N:
        linhas += [f"### Modo {md}: candidata - controle Wastes (N={N}; positivo = melhor que um terreno incolor sem texto; * = |dif| > IC95%)", "",
                   "| candidata | " + " | ".join(r + (" (pp)" if u == "pp" else "") for c, r, u in PRINCIPAIS if c not in ("base_mana_T3",)) + " |",
                   "|" + "---|" * (len(PRINCIPAIS))]
        tabw = {}
        for v in variantes:
            if v == "wastes":
                continue
            rs = carrega(md, v)
            if rs is None or len(rs) != N:
                continue
            cel, d = [], {}
            for c, r, u in PRINCIPAIS:
                if c == "base_mana_T3":
                    continue
                m, h = diff(col(ctl, c), col(rs, c))
                d[c] = (m, h)
                cel.append(fmt(m, h, u))
            tabw[v] = d
            linhas.append(f"| {v} | " + " | ".join(cel) + " |")
        linhas.append("")
        # ranking por metrica (so' as que decidem; melhor primeiro; "menos e' melhor" para NUNCA/falta de cor)
        for c, r, u, sinal in (("commander_cast_turn__ate_T5", "comandante ate T5", "pp", 1), ("commander_cast_turn__ate_T6", "comandante ate T6", "pp", 1),
                               ("commander_cast_turn__nunca", "comandante NUNCA (T8)", "pp", -1), ("color_screw_turns", "turnos com falta de cor", "n", -1),
                               ("first_color_screw_turn__nunca", "nunca faltou cor", "pp", 1), ("base_mana_T4", "mana permanente T4", "n", 1),
                               ("lethal_proxy_turn__ate_T6", "letal proxy ate T6", "pp", 1), ("lethal_proxy_turn__nunca", "letal proxy NUNCA (T8)", "pp", -1)):
            ordem = sorted(tabw, key=lambda v: -sinal * tabw[v][c][0])
            linhas.append(f"Ranking vs Wastes, {r}: " + "; ".join(f"{v} {fmt(*tabw[v][c], u).strip()}" for v in ordem[:10]))
        linhas.append("")
        js[md + "_vs_wastes"] = {v: {c: list(x) for c, x in d.items()} for v, d in tabw.items()}
open(SAIDA + ".md", "w", encoding="utf-8").write("\n".join(linhas) + "\n")
json.dump(js, open(SAIDA + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\n".join(linhas))
