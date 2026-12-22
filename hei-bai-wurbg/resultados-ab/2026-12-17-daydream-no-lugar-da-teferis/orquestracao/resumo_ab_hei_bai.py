"""Resumo do A/B "Daydream no lugar da Teferi's Protection" (2026-12-17; adaptado do resumo de 2026-12-16): refaz as tabelas SO' dos brutos arquivados em
`../dados/ab_hb_N<N>_s<seed0>_<modo>_<chaves>__<variante>.json.xz` (a tabela publicada e' funcao so' do bruto).
Diferenca pareada (variante - referencia, mesma semente, carta trocada NA MESMA POSICAO da lista) com IC95% = 1,96 * dp(dif) / raiz(N).
So' metricas LIMITADAS por partida (indicadores 0/1 e contagens com teto gravadas pela instrumentacao: Shrines <= 12, fichas <= 60, compra extra <= 30, dano pesado de mesa <= 300);
contadores de uso (sem teto) so' descrevem uso e nao decidem.
Referencias por corte: (1) BASE (lista atual); (2) os CONTROLES do corte (corpo generico do mesmo tipo e custo no mesmo slot; no slot da Teferi's ha DOIS: instantanea sem texto = a Teferi's sem o
texto, feitico sem texto = o Daydream sem o texto); (3) a propria candidata contra cada CONTROLE (valor do TEXTO da candidata) = (corte->cand) - (corte->controle). O VALOR DO CORTE e'
(corte->controle) - base: quanto o texto da carta cortada vale naquele slot.
Uso: python3 -I resumo_ab_hei_bai.py <N> <seed0> <chaves> [<arquivo_saida_sem_ext>]"""
import json, math, os, statistics as st, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A

N, SEED0, CHAVES = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
ARQ = os.path.abspath(os.path.join(AQUI, ".."))
DADOS = os.path.join(ARQ, "dados")
SAIDA = sys.argv[4] if len(sys.argv) > 4 else os.path.join(ARQ, "resumos", f"ab_hb_N{N}_s{SEED0}_{CHAVES}")
MODOS = ("padrao", "resiliencia")
CORTES = {"aura_shards": "Aura Shards", "displacer_kitten": "Displacer Kitten", "seedborn_muse": "Seedborn Muse", "teferi_s_protection": "Teferi's Protection"}
BLANKS_DO_CORTE = {"aura_shards": ["control_blank_enchantment"], "displacer_kitten": ["control_blank_creature_4"],
                   "seedborn_muse": ["control_blank_creature_5"], "teferi_s_protection": ["control_blank_instant", "control_blank_sorcery"]}

# (campo, rotulo, unidade, sinal: +1 mais e' melhor, -1 menos e' melhor, clip)
PRINCIPAIS = [
    ("commander_cast_turn__ate_T2", "Hei Bai ate T2", "pp", 1, None),
    ("commander_cast_turn__ate_T3", "Hei Bai ate T3", "pp", 1, None),
    ("commander_cast_turn__ate_T5", "Hei Bai ate T5", "pp", 1, None),
    ("commander_cast_turn__nunca", "Hei Bai nunca (T8)", "pp", -1, None),
    ("sh3_T5", "Shrines>=3 T5", "pp", 1, None),
    ("sh4_T6", "Shrines>=4 T6", "pp", 1, None),
    ("sh6_T8", "Shrines>=6 T8", "pp", 1, None),
    ("shc_T8", "Shrines T8 (cap 12)", "n", 1, None),
    ("tok10_T7", "fichas>=10 T7", "pp", 1, None),
    ("tok20_T8", "fichas>=20 T8", "pp", 1, None),
    ("tokc_T8", "fichas T8 (cap 60)", "n", 1, None),
    ("draw9_T7", "compra extra>=9 T7", "pp", 1, None),
    ("draw10_T8", "compra extra>=10 T8", "pp", 1, None),
    ("drawc_T8", "compra extra T8 (cap 30)", "n", 1, None),
    ("tdw40_T6", "dano mesa>=40 T6", "pp", 1, None),
    ("tdw40_T7", "dano mesa>=40 T7", "pp", 1, None),
    ("tdw40_T8", "dano mesa>=40 T8", "pp", 1, None),
    ("tdw120_T8", "dano mesa>=120 T8", "pp", 1, None),
    ("tdwc_T8", "dano mesa T8 (cap 300)", "n", 1, None),
]
# campos que entram no ranking por corte (um subconjunto legivel)
RANK = ("commander_cast_turn__ate_T3", "sh4_T6", "shc_T8", "tok10_T7", "draw9_T7", "tdw40_T7", "tdw40_T8", "tdw120_T8")
USO = [("aura_shards_destroys_total", "Aura Shards: destruicoes (proxy)"), ("muse_windows_total", "janelas do Muse"), ("muse_window_mana_spent_total", "mana gasta nas janelas do Muse"),
       ("protection_cards_cast_total", "protecoes conjuradas"), ("protection_events_nullified_total", "eventos anulados"), ("blinks_total", "blinks"),
       ("constellation_draws_total", "compras de constelacao"), ("shrine_counters_total", "marcadores de Shrine"), ("tranquil_taps_total", "Tranquil Light: usos"),
       ("opp_discard_total", "descartes de oponente"), ("interaction_spells_cast_total", "magias de interacao"), ("tokens_created_total", "fichas criadas (sem teto)"),
       ("cards_drawn_extra", "compra extra (sem teto)")]


def carrega(modo, var):
    p = os.path.join(DADOS, f"ab_hb_N{N}_s{SEED0}_{modo}_{CHAVES}__{var}")
    if not os.path.exists(p + ".json.xz"):
        return None
    d = A.carregar_raw(p)
    assert list(d) == [var], (p, list(d))
    return d[var]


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


def pares(ref, rs):
    d = {}
    for c, r, u, s, k in PRINCIPAIS:
        if tem(ref, c) and tem(rs, c):
            d[c] = diff(col(ref, c, k), col(rs, c, k))
    return d


def iguais(ref, rs):
    return sum(1 for x, y in zip(ref, rs) if x[1] == y[1])


def linha(v, d, ig):
    cel = [fmt(*d[c], u) if c in d else "n/d" for c, r, u, s, k in PRINCIPAIS]
    return f"| {v} | " + " | ".join(cel) + f" | {100 * ig / N:.1f}% |"


def cab(rotulo="variante"):
    return [f"| {rotulo} | " + " | ".join(r + (" (pp)" if u == "pp" else "") for c, r, u, s, k in PRINCIPAIS) + " | partidas identicas |", "|" + "---|" * (len(PRINCIPAIS) + 2)]


linhas, js = [], {}
for md in MODOS:
    base = carrega(md, "base")
    assert base is not None and len(base) == N, f"base de {md} ausente em {DADOS}"
    prefixo = f"ab_hb_N{N}_s{SEED0}_{md}_{CHAVES}__"
    candidatas = sorted(f[len(prefixo):-len(".json.xz")] for f in os.listdir(DADOS) if f.startswith(prefixo) and f.endswith(".json.xz") and f[len(prefixo):-len(".json.xz")] != "base")
    linhas += [f"## Modo {md} (N={N}, sementes +{SEED0}, conjunto de chaves `{CHAVES}`; diferenca = variante - referencia; * = |dif| > IC95%)", "",
               "Base (lista atual): " + " | ".join(
                   (f"{r} {st.mean(col(base, c, k)) * (100 if u == 'pp' else 1):.2f}{'%' if u == 'pp' else ''}" if tem(base, c) else f"{r} n/d") for c, r, u, s, k in PRINCIPAIS), ""]
    js[md] = {}
    for corte, nome_corte in CORTES.items():
        vs = sorted(v for v in candidatas if v.startswith(corte + "__"))
        ctls = []
        for b in BLANKS_DO_CORTE[corte]:
            cid = f"{corte}__{b}"
            rs_c = carrega(md, cid)
            if rs_c is not None and len(rs_c) == N:
                ctls.append((cid, rs_c))
        if not ctls:
            continue
        linhas += [f"### {md}: corte = {nome_corte}", ""]
        # (1) valor do corte: (corte -> corpo generico do MESMO TIPO que a carta cortada) - base = controle 1
        for k, (cid, ctl) in enumerate(ctls):
            d = pares(base, ctl)
            rot = ("**Valor do corte** = (corte -> corpo generico do mesmo tipo/custo) - BASE. Negativo = o texto de " + nome_corte + " fazia falta naquele slot.") if k == 0 else f"**{cid} - BASE** (o mesmo slot com um corpo generico de outro tipo; o Daydream sem o texto e' esta linha)"
            linhas += [rot, ""] + cab() + [linha(cid, d, iguais(base, ctl)), ""]
            if k == 0:
                js[md][f"{corte}__valor_do_corte"] = {c: list(x) for c, x in d.items()}
            else:
                js[md][f"{corte}__{cid.split('__', 1)[1]}_vs_base"] = {c: list(x) for c, x in d.items()}
        refs = [("base", base, f"candidata - BASE: positivo = melhor que manter {nome_corte}")]
        for cid, ctl in ctls:
            refs.append((cid, ctl, f"candidata - CONTROLE {cid.split('__', 1)[1]} (corpo generico no mesmo slot) = valor do TEXTO da candidata"))
        for ref_nome, ref, rot in refs:
            if not vs:
                continue
            linhas += [f"**{md} / {nome_corte}: {rot}**", ""] + cab()
            tab = {}
            for v in vs:
                if v == ref_nome:
                    continue
                rs = carrega(md, v)
                if rs is None or len(rs) != N:
                    continue
                d = pares(ref, rs)
                tab[v] = d
                linhas.append(linha(v.split("__", 1)[1], d, iguais(ref, rs)))
            linhas.append("")
            for c, r, u, s, k in PRINCIPAIS:
                if c not in RANK or not tab or not all(c in t for t in tab.values()):
                    continue
                ordem = sorted(tab, key=lambda v: -s * tab[v][c][0])
                linhas.append(f"Ranking vs {ref_nome if ref_nome == 'base' else ref_nome.split('__', 1)[1]}, {r}: " + "; ".join(f"{v.split('__', 1)[1]} {fmt(*tab[v][c], u).strip()}" for v in ordem))
            linhas.append("")
            chave_ref = "base" if ref_nome == "base" else ref_nome.split("__", 1)[1]
            js[md][f"{corte}_vs_{chave_ref}"] = {v: {c: list(x) for c, x in t.items()} for v, t in tab.items()}
    uso = {}
    for v in ["base"] + sorted(candidatas):
        rs = carrega(md, v)
        if rs is not None and len(rs) == N:
            uso[v] = {c: (st.mean(col(rs, c)) if tem(rs, c) else 0.0) for c, _ in USO}
    linhas += [f"### {md}: uso (media por partida, so' contagem; NAO decide)", "", "| variante | " + " | ".join(r for c, r in USO) + " |", "|" + "---|" * (len(USO) + 1)]
    for v, t in uso.items():
        linhas.append(f"| {v} | " + " | ".join(f"{t[c]:.3f}" for c, _ in USO) + " |")
    linhas.append("")
open(SAIDA + ".md", "w", encoding="utf-8").write("\n".join(linhas) + "\n")
json.dump(js, open(SAIDA + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"escrito {SAIDA}.md ({len(linhas)} linhas) e .json")
