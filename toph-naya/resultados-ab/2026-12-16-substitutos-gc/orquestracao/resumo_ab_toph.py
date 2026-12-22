"""Resumo do A/B dos substitutos do Mox Opal: refaz as tabelas SO' dos brutos arquivados em `../dados/ab_toph_N<N>_s<seed0>_<modo>_<variante>.json.xz` (a tabela publicada e' funcao so' do bruto).
Diferenca pareada (variante - referencia, mesma semente, carta trocada NA MESMA POSICAO da lista) com IC95% = 1,96 * dp(dif) / raiz(N). So' metricas LIMITADAS por partida (indicadores 0/1 e mana
permanente limitada a 30); vida e dano de combate cruos (ate 1e15 em loop) NAO entram. Duas referencias: a BASE (lista atual, com o Mox Opal) e o CONTROLE `control_blank_artifact` (artefato de {2}
sem habilidade no mesmo slot = valor do TEXTO da candidata). Sensibilidade `*_sem_sac` = politica de sacrificio para comprar (minha, declarada) desligada.
Uso: python3 -I resumo_ab_toph.py <N> <seed0> [<arquivo_saida_sem_ext>]"""
import json, math, os, statistics as st, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A

N, SEED0 = int(sys.argv[1]), int(sys.argv[2])
ARQ = os.path.abspath(os.path.join(AQUI, ".."))
DADOS = os.path.join(ARQ, "dados")
SAIDA = sys.argv[3] if len(sys.argv) > 3 else os.path.join(ARQ, "resumos", f"ab_toph_N{N}_s{SEED0}")
MODOS = ("padrao", "resiliencia")
CONTROLE = "control_blank_artifact"

# (campo, rotulo, unidade, sinal: +1 = mais e' melhor, -1 = menos e' melhor, 0 = nao ranqueia, clip)
PRINCIPAIS = [
    ("commander_cast_turn__ate_T3", "Toph ate T3", "pp", 1, None),
    ("commander_cast_turn__ate_T4", "Toph ate T4", "pp", 1, None),
    ("commander_cast_turn__ate_T5", "Toph ate T5", "pp", 1, None),
    ("commander_cast_turn__ate_T6", "Toph ate T6", "pp", 1, None),
    ("commander_cast_turn__nunca", "Toph nunca (T8)", "pp", -1, None),
    ("perm_mana_T3", "mana permanente T3 (cap 30)", "n", 1, (0, 30)),
    ("perm_mana_T4", "mana permanente T4 (cap 30)", "n", 1, (0, 30)),
    ("perm_mana_T5", "mana permanente T5 (cap 30)", "n", 1, (0, 30)),
    ("perm_mana_T6", "mana permanente T6 (cap 30)", "n", 1, (0, 30)),
    ("first_finisher_turn__ate_T5", "1o finalizador ate T5", "pp", 1, None),
    ("first_finisher_turn__ate_T6", "1o finalizador ate T6", "pp", 1, None),
    ("first_finisher_turn__nunca", "finalizador nunca (T8)", "pp", -1, None),
    ("lethal_turn__ate_T6", "letal ate T6", "pp", 1, None),
    ("lethal_turn__nunca", "letal nunca (T8)", "pp", -1, None),
    ("td40_T6", "dano mesa>=40 T6", "pp", 1, None),
    ("td40_T7", "dano mesa>=40 T7", "pp", 1, None),
    ("td40_T8", "dano mesa>=40 T8", "pp", 1, None),
    ("td120_T7", "dano mesa>=120 T7", "pp", 1, None),
    ("td120_T8", "dano mesa>=120 T8", "pp", 1, None),
]
USO = [("rock_sac_draws_total", "sacrificios para comprar"), ("rock_sac_cards_drawn", "cartas compradas por sacrificio"), ("pain_damage_total", "dano de Talisman"),
       ("cards_drawn_extra", "compra extra (todas as fontes)"), ("landfall_triggers_fired", "gatilhos de landfall"), ("spells_cast_total", "magias conjuradas"),
       ("mana_generated_extra", "mana extra gerada")]


def carrega(modo, var):
    p = os.path.join(DADOS, f"ab_toph_N{N}_s{SEED0}_{modo}_{var}")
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
                    if f.startswith(f"ab_toph_N{N}_s{SEED0}_{MODOS[0]}_") and f.endswith(".json.xz")} - {"base"})
linhas, js = [], {}
for md in MODOS:
    base = carrega(md, "base")
    ctl = carrega(md, CONTROLE)
    linhas += [f"## Modo {md} (N={N}, sementes +{SEED0}; diferenca = variante - referencia; * = |dif| > IC95%)", "",
               "Base (lista atual, com o Mox Opal): " + " | ".join(
                   (f"{r} {st.mean(col(base, c, k)) * (100 if u == 'pp' else 1):.2f}{'%' if u == 'pp' else ''}" if tem(base, c) else f"{r} n/d") for c, r, u, s, k in PRINCIPAIS), ""]
    for ref_nome, ref, rot in (("base", base, "candidata - BASE (Mox Opal)"), (CONTROLE, ctl, "candidata - CONTROLE (artefato de {2} sem habilidade no mesmo slot = valor do texto)")):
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
            if s == 0 or not all(c in t["dif"] for t in tab.values()) or c not in ("commander_cast_turn__ate_T4", "commander_cast_turn__ate_T6", "perm_mana_T4", "perm_mana_T6", "first_finisher_turn__ate_T6", "lethal_turn__nunca", "td40_T7", "td40_T8", "td120_T8"):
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
