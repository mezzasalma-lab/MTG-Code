"""Tabela dos A/B pareados da rodada "mais uma fonte de Empower Jace" no Tam (2026-12-18), das DUAS metades (`config.json`: Mentor, Protege, Machinations, Jace RS; `config2.json`: Oculus, Proxy, Tam's
Resistance, Vraska's Final Mercy, Rewrite Regrets, Fatehold Charm, Arcane Amphisbaena, Keeper of the Quiet Hour). Funcao SO' dos brutos arquivados (`dados/ab_N<N>_s<seed0>_<modo>__<variante>.json.xz`).
Cada linha: variante - base (mesma semente, troca NA MESMA POSICAO), diferenca pareada em pontos percentuais (indicadores de probabilidade) ou na unidade (contagens), com IC95% = 1,96*dp(dif)/raiz(N);
`*` = |dif| > IC95% (sem correcao para multiplas comparacoes; a contagem de asteriscos cresce com N e NAO ordena magnitudes: ler os numeros). Indicadores-chave: comandante ate T2 e T3, 1o PW ate T4, 1a
ativacao da Tam ate T8, mesa limpa ate T8 (probabilidades) e PWs no T6 (contagem). `soma (pp)` = soma dos 4 indicadores de probabilidade [T3, PW T4, Tam T8, mesa T8] = agregacao MINHA (declarada), so' para
ordenar. Colunas de USO (nao sao desfecho): ficha de Jace ate o T4 (%) e contadores de lealdade postos por empower por partida (contagem sem teto: so' uso da carta).
Uso: python3 -I tabela_candidatas.py <N> [seed0]   -> grava resumos/tabela_candidatas_N<N>_<modo>.md (um arquivo por modo com dados) e imprime o resumo por modo."""
import json, math, os, statistics as st, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A

ARQ = os.path.abspath(os.path.join(AQUI, ".."))
N = int(sys.argv[1])
SEED0 = int(sys.argv[2]) if len(sys.argv) > 2 else (1000000 if N == 2000 else 3000000)
PCT = [("commander_cast_turn__ate_T2", "comandante ate T2"), ("commander_cast_turn__ate_T3", "comandante ate T3"), ("first_pw_by_T4", "1o PW ate T4"),
       ("first_tam_activation_by_T8", "1a ativacao da Tam ate T8"), ("cleared_T8", "mesa limpa ate T8")]
SOMA = {"commander_cast_turn__ate_T3", "first_pw_by_T4", "first_tam_activation_by_T8", "cleared_T8"}
CNT = [("pws_T6", "PWs no T6")]
USO = [("first_empower_turn__ate_T4", "ficha de Jace ate T4 (%)", 100.0), ("m_empower_loyalty", "lealdade por empower (media)", 1.0)]
CFG1 = json.load(open(os.path.join(AQUI, "config.json")))
CFG2 = json.load(open(os.path.join(AQUI, "config2.json")))
CFGS = [CFG1, CFG2] + ([json.load(open(os.path.join(AQUI, "config4.json")))] if os.path.exists(os.path.join(AQUI, "config4.json")) else [])      # config4 = 3a parte (Avatar, Cryomancer)
VARS = dict(CFG1["variantes"])
for c_ in CFGS[1:]:
    for k, v in c_["variantes"].items():
        VARS.setdefault(k, v)
GR = {"principal": [k for c_ in CFGS for k in c_["grupos"]["principal"]], "controles": [k for k in dict.fromkeys(k for c_ in CFGS for k in c_["grupos"]["controles"])],
      "sensibilidade": [k for c_ in CFGS for k in c_["grupos"]["sensibilidade"]]}


def carrega(modo, v):
    nome = f"ab_N{N}_s{SEED0}_{modo}__{v}"
    p = os.path.join(ARQ, "dados", nome)
    if not os.path.exists(p + ".json.xz") or not os.path.exists(os.path.join(ARQ, "dados", f".pronto_{nome}")):
        return None
    return A.carregar_raw(p)[v]


def col(r, c, esc):
    return [x[1].get(c, 0.0) * esc for x in r]


def dif(a, b):
    d = [y - x for x, y in zip(a, b)]
    if len(d) < 2:
        return 0.0, 0.0
    return st.mean(d), (1.96 * st.stdev(d) / math.sqrt(len(d)) if len(set(d)) > 1 else 0.0)


def fmt(m, ic, nd):
    return f"{m:+.{nd}f}±{ic:.{nd}f}{'*' if abs(m) > ic else ''}"


tudo = {}
for modo in ("padrao", "resiliencia", "playtester"):
    base = carrega(modo, "base")
    if base is None:
        continue
    linhas = {}
    for v in VARS:
        if v == "base":
            continue
        r = carrega(modo, v)
        if r is None:
            continue
        cel = {}
        for c, rot in PCT:
            cel[rot] = dif(col(base, c, 100.0), col(r, c, 100.0))
        for c, rot in CNT:
            cel[rot] = dif(col(base, c, 1.0), col(r, c, 1.0))
        for c, rot, esc in USO:
            cel[rot] = dif(col(base, c, esc), col(r, c, esc))
        soma = sum(cel[rot][0] for c, rot in PCT if c in SOMA)
        soma_ic = math.sqrt(sum(cel[rot][1] ** 2 for c, rot in PCT if c in SOMA))
        dj = sum(1 for (fa, x), (fb, y) in zip(base, r) if any(x[c] != y[c] for c in (set(x) & set(y)) if not c.startswith("m_") and c != "len_m"))
        linhas[v] = (cel, soma, soma_ic, 100.0 * dj / len(r))
    if not linhas:
        continue
    tudo[modo] = linhas
    out = [f"**Modo {modo}, N = {N} (sementes {SEED0}..{SEED0 + N - 1}): variante − base, diferença pareada (troca na mesma posição); `*` = |dif| > IC95%. soma = soma dos 4 indicadores de probabilidade [T3, PW T4, Tam T8, mesa T8] em pontos percentuais (agregação minha, ±IC por quadratura). jogo difere = % de partidas que diferem em campo de jogo.**", ""]
    bs = {rot: (st.mean(col(base, c, 100.0)) if (c, rot) in PCT else 0.0) for c, rot in PCT}
    cab = [rot for _, rot in PCT] + ["soma (pp)"] + [rot for _, rot in CNT] + [rot for _, rot, _ in USO] + ["jogo difere"]
    def bloco(titulo, ks, ordena=True):
        ks = [k for k in ks if k in linhas]
        if not ks:
            return
        if ordena:
            ks = sorted(ks, key=lambda k: -linhas[k][1])
        out.append(f"*{titulo}*")
        out.append("")
        out.append("| variante | " + " | ".join(cab) + " |")
        out.append("|---|" + "---|" * len(cab))
        for k in ks:
            cel, soma, soma_ic, dj = linhas[k]
            cs = [fmt(*cel[rot], 2) for _, rot in PCT] + [f"{soma:+.2f}±{soma_ic:.2f}{'*' if abs(soma) > soma_ic else ''}"] + [fmt(*cel[rot], 3) for _, rot in CNT] + [fmt(*cel[rot], 2) for _, rot, _ in USO] + [f"{dj:.1f}%"]
            out.append(f"| {k} | " + " | ".join(cs) + " |")
        out.append("")
    out.append("(base, valor absoluto: " + "; ".join(f"{rot} {st.mean(col(base, c, 100.0)):.2f}%" for c, rot in PCT) + "; " + "; ".join(f"{rot} {st.mean(col(base, c, 1.0)):.3f}" for c, rot in CNT)
               + "; " + "; ".join(f"{rot} {st.mean(col(base, c, e)):.3f}" for c, rot, e in USO) + ")")
    out.append("")
    for s in ("S1", "S2", "S3"):
        bloco(f"slot {s} ({CFG1['slots'][s]}): candidata no lugar da carta, ordem pela soma", [k for k in GR["principal"] if k.endswith("_" + s)])
    bloco("controles de slot (corpo inerte no lugar da carta) e controle de corte (candidata no lugar do Birds of Paradise)", GR["controles"], ordena=False)
    bloco("sensibilidade (candidata no slot S1, uma cláusula desligada por vez)", GR["sensibilidade"], ordena=False)
    open(os.path.join(ARQ, "resumos", f"tabela_candidatas_N{N}_{modo}.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    print(f"== modo {modo}: {len(linhas)} variantes; escrito resumos/tabela_candidatas_N{N}_{modo}.md")
json.dump({m: {v: {"soma": l[1], "soma_ic": l[2]} for v, l in ls.items()} for m, ls in tudo.items()}, open(os.path.join(ARQ, "resumos", f"soma_candidatas_N{N}.json"), "w"), indent=1)
