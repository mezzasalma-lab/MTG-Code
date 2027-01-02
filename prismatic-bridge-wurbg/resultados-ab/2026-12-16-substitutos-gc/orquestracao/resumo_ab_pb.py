"""Resumo do A/B dos substitutos da Mana Drain: refaz as tabelas SO' dos brutos arquivados em `../dados/ab_pb_N<N>_s<seed0>_<modo>_<variante>.json.xz` (a tabela publicada e' funcao so' do bruto).
Diferenca pareada (variante - referencia, mesma semente, carta trocada NA MESMA POSICAO da lista) com IC95% = 1,96 * dp(dif) / raiz(N). So' metricas LIMITADAS por partida (indicadores 0/1,
turnos <= 10, contagens pequenas, vida limitada a [-50, 200]); contagens de uso (compras do Arcane Denial, Treasures dados...) sao so' o uso da carta e NAO decidem (media sem teto e'
dominada pelas partidas em loop). Duas referencias: a BASE (lista atual, com a Mana Drain) e o CONTROLE `control_dead_card` (carta nunca conjuravel no mesmo slot = valor do TEXTO da candidata).
Uso: python3 -I resumo_ab_pb.py <N> <seed0> [<arquivo_saida_sem_ext>]"""
import json, math, os, statistics as st, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A

N, SEED0 = int(sys.argv[1]), int(sys.argv[2])
ARQ = os.path.abspath(os.path.join(AQUI, ".."))
DADOS = os.path.join(ARQ, "dados")
SAIDA = sys.argv[3] if len(sys.argv) > 3 else os.path.join(ARQ, "resumos", f"ab_pb_N{N}_s{SEED0}")
MODOS = ("resiliencia", "padrao")
CONTROLE = "control_dead_card"

# (campo, rotulo, unidade, sinal: +1 = mais e' melhor, -1 = menos e' melhor, 0 = nao ranqueia, clip)
PRINCIPAIS = [
    ("ult_ate_T6", "1o ultimate ate T6", "pp", 1, None),
    ("ult_ate_T8", "1o ultimate ate T8", "pp", 1, None),
    ("ult_ate_T10", "1o ultimate ate T10", "pp", 1, None),
    ("first_ult_turn__nunca", "nunca ultimate (T10)", "pp", -1, None),
    ("bridge_ate_T4", "Bridge ate T4", "pp", 1, None),
    ("bridge_ate_T6", "Bridge ate T6", "pp", 1, None),
    ("pw_turns_alive_total", "PW-turnos vivos", "n", 1, None),
    ("pw_alive_end", "PWs vivos no fim", "n", 1, None),
    ("turns_with_ult", "turnos com ultimate", "n", 1, None),
    ("died", "morreu", "pp", -1, None),
    ("life", "vida final (limitada)", "n", 1, (-50, 200)),
    ("smart_removals_total", "remocoes que passaram", "n", -1, None),
    ("smart_wipes_total", "wipes de criatura que passaram", "n", -1, None),
    ("smart_counters_total", "Bridge contramagicada", "n", -1, None),
    ("pw_combat_deaths_total", "PWs mortos em combate", "n", -1, None),
]
USO = [("our_counters_cast_total", "contramagicas nossas"), ("opp_spells_stopped_total", "magias de oponente paradas"), ("protective_instants_total", "protecoes"), ("heroic_saves_total", "Heroic"),
       ("force_pitched_total", "FoN por exilio"), ("denial_cards_drawn_total", "compras Denial"), ("opp_cards_gifted_total", "cartas dadas (Denial)"), ("opp_treasures_gifted_total", "Treasures dados (Offer)"),
       ("pact_paid_total", "Pact pago"), ("pact_losses_total", "Pact PERDEU"), ("interaction_spells_cast_total", "magias de interacao")]


def carrega(modo, var):
    p = os.path.join(DADOS, f"ab_pb_N{N}_s{SEED0}_{modo}_{var}")
    if not os.path.exists(p + ".json.xz"):
        return None
    return A.carregar_raw(p)[var]


def col(rs, campo, clip=None):
    v = [r[1].get(campo, 0.0) for r in rs]
    return [max(clip[0], min(x, clip[1])) for x in v] if clip else v


def tem(rs, campo):
    return rs is not None and campo in rs[0][1]


def diff(a, b):
    d = [y - x for x, y in zip(a, b)]
    m = st.mean(d)
    h = 0.0 if len(set(d)) == 1 else 1.96 * st.stdev(d) / math.sqrt(len(d))
    return m, h


def fmt(m, h, un):
    k = 100.0 if un == "pp" else 1.0
    s = "*" if h > 0 and abs(m) > h else " "
    return f"{m * k:+.2f} ±{h * k:.2f}{s}"


for md in MODOS:
    b = carrega(md, "base")
    assert b is not None and len(b) == N, f"base de {md} ausente"
variantes = sorted({f.split("_" + MODOS[0] + "_")[1].rsplit(".json.xz", 1)[0] for f in os.listdir(DADOS)
                    if f.startswith(f"ab_pb_N{N}_s{SEED0}_{MODOS[0]}_") and f.endswith(".json.xz")} - {"base"})
linhas, js = [], {}
for md in MODOS:
    base = carrega(md, "base")
    ctl = carrega(md, CONTROLE)
    linhas += [f"## Modo {md} (N={N}, sementes +{SEED0}; diferenca = variante - referencia; * = |dif| > IC95%)", "",
               "Base (lista atual, com a Mana Drain): " + " | ".join(
                   (f"{r} {st.mean(col(base, c, k)) * (100 if u == 'pp' else 1):.2f}{'%' if u == 'pp' else ''}" if tem(base, c) else f"{r} n/d") for c, r, u, s, k in PRINCIPAIS), ""]
    for ref_nome, ref, rot in (("base", base, "candidata - BASE (Mana Drain)"), (CONTROLE, ctl, "candidata - CONTROLE (carta morta no mesmo slot = valor do texto)")):
        if ref is None or len(ref) != N:
            continue
        linhas += [f"### {md}: {rot}", "", "| variante | " + " | ".join(r + (" (pp)" if u == "pp" else "") for c, r, u, s, k in PRINCIPAIS) + " | idênticas (todos os campos numéricos) |",
                   "|" + "---|" * (len(PRINCIPAIS) + 2)]
        tab = {}
        for v in variantes + (["base"] if ref_nome == CONTROLE else []):
            if v == ref_nome:
                continue
            rs = carrega(md, v)
            if rs is None or len(rs) != N:
                continue
            cel, d = [], {}
            for c, r, u, s, k in PRINCIPAIS:
                if not (tem(ref, c) and tem(rs, c)):      # campo que o modo nao grava (o modo padrao devolve um dicionario menor): n/d, nunca zero
                    cel.append("n/d")
                    continue
                m, h = diff(col(ref, c, k), col(rs, c, k))
                d[c] = (m, h)
                cel.append(fmt(m, h, u))
            iguais = sum(1 for x, y in zip(ref, rs) if x[1] == y[1])
            tab[v] = {"dif": d, "iguais": iguais}
            linhas.append(f"| {v} | " + " | ".join(cel) + f" | {100 * iguais / N:.1f}% |")
        linhas.append("")
        for c, r, u, s, k in PRINCIPAIS:
            if s == 0 or not all(c in t["dif"] for t in tab.values()) or c not in ("ult_ate_T8", "first_ult_turn__nunca", "pw_turns_alive_total", "died", "smart_removals_total", "smart_counters_total", "bridge_ate_T6"):
                continue
            ordem = sorted(tab, key=lambda v: -s * tab[v]["dif"][c][0])
            linhas.append(f"Ranking vs {ref_nome}, {r}: " + "; ".join(f"{v} {fmt(*tab[v]['dif'][c], u).strip()}" for v in ordem))
        linhas.append("")
        js[f"{md}_vs_{ref_nome}"] = {v: {c: list(x) for c, x in t["dif"].items()} for v, t in tab.items()}
    uso = {}
    for v in ["base"] + variantes:
        rs = carrega(md, v)
        if rs is not None and len(rs) == N:
            uso[v] = {c: (st.mean(col(rs, c)) if tem(rs, c) else 0.0) for c, _ in USO}
    linhas += ["Uso da carta (media por partida, so' contagem; NAO decide): " + "; ".join(
        f"{v}: " + ", ".join(f"{r} {t[c]:.3f}" for c, r in USO if t[c] > 0) for v, t in uso.items() if any(t[c] > 0 for c, _ in USO)), ""]
open(SAIDA + ".md", "w", encoding="utf-8").write("\n".join(linhas) + "\n")
json.dump(js, open(SAIDA + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\n".join(linhas))
