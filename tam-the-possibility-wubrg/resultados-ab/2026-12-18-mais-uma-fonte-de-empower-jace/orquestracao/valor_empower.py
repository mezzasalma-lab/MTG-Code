"""Valor da CLAUSULA "Empower Jace" em si (2026-12-18): para cada candidata no slot S1, diferenca PAREADA entre a candidata completa e a MESMA candidata com so' a clausula de Empower Jace desligada
(variante `<cand>_S1__sem_empower`: mesmo corpo, mesmo custo, mesmo slot, mesma semente; o resto do texto da carta fica ligado). E' a medida mais direta de "quanto vale mais uma forma de Empower Jace":
o que a carta faz alem de empoderar Jace fica nas duas pontas e cancela. Funcao so' dos brutos arquivados (`dados/ab_N<N>_s<seed0>_<modo>__<variante>.json.xz`).
Unidade: por PARTIDA; soma dos 4 indicadores de probabilidade em pontos percentuais (agregacao MINHA, so' para ordenar); IC95% = 1,96*dp(dif)/raiz(N); `*` = |dif| > IC (sem correcao para multiplas comparacoes).
Colunas extras: ficha de Jace ate T4 (pp), PWs no T6, 1o ultimate ate T8 (pp), e as contagens de USO (sem teto): eventos de Empower Jace, ativacoes da ficha, compra extra.
Uso: python3 -I valor_empower.py <N> [seed0] -> grava resumos/valor_empower_N<N>.md e .json"""
import json, math, os, statistics as st, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A

ARQ = os.path.abspath(os.path.join(AQUI, ".."))
N = int(sys.argv[1])
SEED0 = int(sys.argv[2]) if len(sys.argv) > 2 else (1000000 if N == 2000 else 3000000)
IND = [("commander_cast_turn__ate_T3", "comandante ate T3", 100.0), ("first_pw_by_T4", "1o PW ate T4", 100.0),
       ("first_tam_activation_by_T8", "1a ativacao da Tam ate T8", 100.0), ("cleared_T8", "mesa limpa ate T8", 100.0)]
EXTRA = [("first_empower_turn__ate_T4", "ficha de Jace ate T4 (pp)", 100.0), ("pws_T6", "PWs no T6", 1.0), ("first_ultimate_by_T8", "1o ultimate ate T8 (pp)", 100.0),
         ("m_empower_events", "eventos de Empower Jace (uso)", 1.0), ("m_pw_act_by_Jace Token", "ativacoes da ficha de Jace (uso)", 1.0), ("m_cards_drawn_extra", "compra extra (uso)", 1.0)]
ROT_USO = ("uso", "PWs")


def carrega(modo, v):
    nome = f"ab_N{N}_s{SEED0}_{modo}__{v}"
    p = os.path.join(ARQ, "dados", nome)
    if not os.path.exists(p + ".json.xz") or not os.path.exists(os.path.join(ARQ, "dados", f".pronto_{nome}")):
        return None
    return A.carregar_raw(p)[v]


def vals(r, c, e):
    return [x[1].get(c, 0.0) * e for x in r]


def soma(r):
    return [sum(x[1].get(c, 0.0) * e for c, _, e in IND) for x in r]


def dif(a, b):
    d = [y - x for x, y in zip(a, b)]
    return st.mean(d), (1.96 * st.stdev(d) / math.sqrt(len(d)) if len(set(d)) > 1 else 0.0)


def fmt(m, ic, nd=2):
    return f"{m:+.{nd}f}±{ic:.{nd}f}{'*' if abs(m) > ic else ''}"


cands = []
for cfg in ("config.json", "config2.json", "config4.json"):
    p = os.path.join(AQUI, cfg)
    if os.path.exists(p):
        for k in json.load(open(p))["variantes"]:
            if k.endswith("_S1__sem_empower"):
                cands.append(k[: -len("_S1__sem_empower")])
cands = list(dict.fromkeys(cands))
out = [f"# Valor da cláusula Empower Jace em si: candidata completa − mesma candidata sem o Empower (slot S1 = Teferi's Talent; N = {N}, sementes {SEED0}..{SEED0 + N - 1}); função só dos brutos arquivados", "",
       "Positivo = a cláusula de Empower Jace ajuda. O resto do texto da carta fica ligado nas duas pontas e cancela. Soma em pontos percentuais dos 4 indicadores (agregação minha, só para ordenar).", ""]
resumo, vazio = {}, True
for modo in ("padrao", "resiliencia", "playtester"):
    linhas = []
    for c in cands:
        a, b = carrega(modo, f"{c}_S1"), carrega(modo, f"{c}_S1__sem_empower")
        if a is None or b is None:
            continue
        assert len(a) == N and len(b) == N
        m, ic = dif(soma(b), soma(a))                       # candidata completa - sem o empower
        ind = {rot: dif(vals(b, k, e), vals(a, k, e)) for k, rot, e in IND}
        ext = {rot: dif(vals(b, k, e), vals(a, k, e)) for k, rot, e in EXTRA}
        linhas.append((m, ic, c, ind, ext))
        resumo.setdefault(modo, {})[c] = {"soma": [m, ic], **{k: list(v) for k, v in {**ind, **ext}.items()}}
        vazio = False
    if not linhas:
        continue
    linhas.sort(key=lambda t: -t[0])
    out.append(f"## Modo {modo}")
    out.append("")
    out.append("| candidata | soma (pp) | " + " | ".join(r for _, r, _ in IND + EXTRA) + " |")
    out.append("|---|---|" + "---|" * len(IND + EXTRA))
    for m, ic, c, ind, ext in linhas:
        cel = [fmt(*ind[r]) for _, r, _ in IND] + [fmt(*ext[r], 3 if any(t in r for t in ROT_USO) else 2) for _, r, _ in EXTRA]
        out.append(f"| {c} | {fmt(m, ic)} | " + " | ".join(cel) + " |")
    out.append("")
assert not vazio, "vacuo: nenhuma variante sem_empower lida"
open(os.path.join(ARQ, "resumos", f"valor_empower_N{N}.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
json.dump(resumo, open(os.path.join(ARQ, "resumos", f"valor_empower_N{N}.json"), "w"), indent=1, sort_keys=True)
print("\n".join(out))
