"""Triagem de slots (leave-one-out com corpo inerte), Tam, 2026-12-18: para cada uma das 53 cartas nao-terreno e nao-Empower da lista, o `sem_<carta>` poe o corpo inerte "Controle inerte (harness)" (encantamento
incolor de MV 99, nunca conjuravel; so' existe no harness, NAO e' carta de verdade) NO LUGAR da carta (`SWAPS`, `SWAP_IN_PLACE`), mesma semente. `sem_X - base` = o que a lista PERDE sem a carta X (negativo = a carta
ajuda). Ordem: pelo CUSTO de tirar a carta = soma, em pontos percentuais, da perda nos 4 indicadores de probabilidade [comandante ate o T3, 1o PW ate o T4, 1a ativacao da Tam ate o T8, mesa limpa ate o T8];
a soma e' agregacao MINHA (declarada), os indicadores de contagem (PWs no T6) vao em coluna a parte. A ordem pela MAGNITUDE e nao pelos asteriscos (regra de 2026-12-18). So' le os brutos arquivados (`dados/`).
Uso: python3 -I rank_triagem.py [N] [seed0]  -> grava resumos/rank_triagem_N<N>.md e .txt"""
import json, math, os, statistics as st, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A

ARQ = os.path.abspath(os.path.join(AQUI, ".."))
N = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
SEED0 = int(sys.argv[2]) if len(sys.argv) > 2 else 1000000
CFG = json.load(open(os.path.join(AQUI, "config_triagem.json")))
PCT = [("commander_cast_turn__ate_T3", "comandante ate T3"), ("first_pw_by_T4", "1o PW ate T4"), ("first_tam_activation_by_T8", "1a ativacao da Tam ate T8"), ("cleared_T8", "mesa limpa ate T8")]
CNT = [("pws_T6", "PWs no T6"), ("pw_types_T6", "tipos de PW no T6")]


def carrega(modo, v):
    p = os.path.join(ARQ, "dados", f"triagem_N{N}_s{SEED0}_{modo}__{v}")
    if not os.path.exists(p + ".json.xz") or not os.path.exists(os.path.join(ARQ, "dados", f".pronto_triagem_N{N}_s{SEED0}_{modo}__{v}")):
        return None
    return A.carregar_raw(p)[v]


def col(r, c, esc):
    return [x[1].get(c, 0.0) * esc for x in r]


def dif(a, b):
    d = [y - x for x, y in zip(a, b)]
    if len(d) < 2:
        return 0.0, 0.0
    return st.mean(d), (1.96 * st.stdev(d) / math.sqrt(len(d)) if len(set(d)) > 1 else 0.0)


out_md, out_txt = [], []
por_modo = {}
for modo in ("padrao", "resiliencia"):
    base = carrega(modo, "base")
    if base is None:
        out_txt.append(f"modo {modo}: base ausente")
        continue
    linhas = []
    for v in CFG["variantes"]:
        if v == "base":
            continue
        r = carrega(modo, v)
        if r is None:
            continue
        carta = CFG["variantes"][v]["SWAPS"][0][0]
        cel = {}
        soma = 0.0
        for c, rot in PCT:
            m, ic = dif(col(base, c, 100.0), col(r, c, 100.0))
            cel[rot] = (m, ic)
            soma += m
        for c, rot in CNT:
            cel[rot] = dif(col(base, c, 1.0), col(r, c, 1.0))
        linhas.append((carta, soma, cel))
    # custo de tirar = -soma(sem - base): maior custo = carta mais valiosa; a ordem vai da MAIS BARATA de tirar
    linhas.sort(key=lambda t: -t[1])        # soma(sem - base) maior (menos negativa) = tirar custa menos
    por_modo[modo] = {c: s for c, s, _ in linhas}
    out_md.append(f"**Modo {modo}, N = {N}: `sem_<carta>` (corpo inerte no lugar) − base, diferenca pareada; ordem = tirar custa menos primeiro; `*` = |dif| > IC95%; soma = soma dos 4 indicadores de probabilidade (pontos percentuais; agregacao minha)**")
    out_md.append("")
    out_md.append("| carta tirada | " + " | ".join(r for _, r in PCT) + " | soma (pp) | " + " | ".join(r for _, r in CNT) + " |")
    out_md.append("|---|" + "---|" * (len(PCT) + 1 + len(CNT)))
    base_abs = {rot: st.mean(col(base, c, 100.0)) for c, rot in PCT}
    base_abs.update({rot: st.mean(col(base, c, 1.0)) for c, rot in CNT})
    out_md.append("| (base: valor absoluto) | " + " | ".join(f"{base_abs[r]:.2f}" for _, r in PCT) + " | | " + " | ".join(f"{base_abs[r]:.3f}" for _, r in CNT) + " |")
    for carta, soma, cel in linhas:
        def f(rot, nd):
            m, ic = cel[rot]
            return f"{m:+.{nd}f}±{ic:.{nd}f}{'*' if abs(m) > ic else ''}"
        out_md.append(f"| {carta} | " + " | ".join(f(r, 2) for _, r in PCT) + f" | {soma:+.2f} | " + " | ".join(f(r, 3) for _, r in CNT) + " |")
    out_md.append("")
comb = []
if len(por_modo) == 2:
    for c in por_modo["padrao"]:
        if c in por_modo["resiliencia"]:
            comb.append((c, por_modo["padrao"][c], por_modo["resiliencia"][c]))
    comb.sort(key=lambda t: -(t[1] + t[2]))
    out_md.append("**Os 15 slots mais baratos de tirar (soma dos dois modos; mais barato primeiro)**")
    out_md.append("")
    out_md.append("| # | carta | soma padrao (pp) | soma resiliencia (pp) | soma dos dois |")
    out_md.append("|---|---|---|---|---|")
    for i, (c, a, b) in enumerate(comb[:15], 1):
        out_md.append(f"| {i} | {c} | {a:+.2f} | {b:+.2f} | {a + b:+.2f} |")
md = "\n".join(out_md)
open(os.path.join(ARQ, "resumos", f"rank_triagem_N{N}.md"), "w", encoding="utf-8").write(md + "\n")
print(md)
