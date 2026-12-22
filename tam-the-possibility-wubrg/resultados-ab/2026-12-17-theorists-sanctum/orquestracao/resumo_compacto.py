"""Tabela compacta do A/B da Theorist's Sanctum: para cada modo, os indicadores LIMITADOS que decidem a troca, como diferenca pareada (variante - base, mesma semente) +- IC95% = 1,96*dp(dif)/raiz(N).
Funcao so' dos brutos arquivados (`dados/ab_N<N>_s<seed0>_<modo>__<variante>.json.xz`). Sem escolher o que olhar: os indicadores estao na lista INDIC abaixo (fixa, definida antes de ver o N=10.000).
Uso:  python3 -I resumo_compacto.py <N> <seed0> [modo ...]      (padrao: 3 modos). Grava `resumos/resumo_compacto_N<N>.txt`. Marca `*` quando |dif| > IC (95%, sem correcao para multiplas comparacoes)."""
import json, lzma, math, os, sys, statistics as st

AQUI = os.path.dirname(os.path.abspath(__file__))
ARQ = os.path.abspath(os.path.join(AQUI, ".."))
DADOS = os.path.join(ARQ, "dados")
CFG = json.load(open(os.path.join(AQUI, "config.json")))
N = int(sys.argv[1])
S0 = int(sys.argv[2])
MODOS = sys.argv[3:] or list(CFG["modos"])
# (coluna, rotulo, escala): 100 = em pontos percentuais
INDIC = [
    ("commander_cast_turn__ate_T2", "comandante ate T2", 100),
    ("commander_cast_turn__ate_T3", "comandante ate T3", 100),
    ("first_pw_by_T4", "1o PW ate T4", 100),
    ("pws_T4", "PWs no T4", 1),
    ("pws_T6", "PWs no T6", 1),
    ("pws_T8", "PWs no T8", 1),
    ("pw_types_T8", "tipos de PW no T8", 1),
    ("first_tam_activation_by_T8", "1a ativacao da Tam ate T8", 100),
    ("first_ultimate_by_T8", "1o ultimate ate T8", 100),
    ("first_ultimate_by_T10", "1o ultimate ate T10", 100),
    ("mana_T3", "mana no T3", 1),
    ("mana_T4", "mana no T4", 1),
    ("mana_T6", "mana no T6", 1),
    ("lands_T6", "terrenos no T6", 1),
    ("hand_T6", "cartas na mao no T6", 1),
    ("spells_T4", "magias ate T4", 1),
    ("cleared_T8", "mesa limpa ate T8", 100),
    ("cleared_T10", "mesa limpa ate T10", 100),
    ("self_lost", "partida perdida (morreu/deck-out)", 100),
]
ORDEM = [v for g in ("principal", "sensibilidade") for v in CFG["grupos"][g] if v != "base"]


def carrega(modo, v):
    p = os.path.join(DADOS, f"ab_N{N}_s{S0}_{modo}__{v}.json.xz")
    pr = os.path.join(DADOS, f".pronto_ab_N{N}_s{S0}_{modo}__{v}")
    if not (os.path.exists(p) and os.path.exists(pr)):
        return None
    return json.load(lzma.open(p))["variantes"][v]["campos"]


def par(b, r, col, esc):
    d = [(y - x) * esc for x, y in zip(b[col], r[col])]
    n = len(d)
    m = sum(d) / n
    ic = 1.96 * st.pstdev(d) / math.sqrt(n) if n > 1 else float("nan")
    return m, ic, sum(b[col]) / n * esc


linhas = [f"Resumo compacto do A/B da Theorist's Sanctum: N={N}, sementes {S0}..{S0 + N - 1}; dif = variante - base (mesma semente, troca na mesma posicao); IC95% = 1,96*dp(dif)/raiz(N); `*` = |dif| > IC.",
          "Indicadores em pontos percentuais (pp) quando sao taxas; os demais, em unidades por partida. Variantes: " + ", ".join(ORDEM)]
for modo in MODOS:
    base = carrega(modo, "base")
    if base is None:
        linhas += ["", f"== {modo}: SEM a base de N={N}"]
        continue
    linhas += ["", f"== modo {modo} (base = lista atual; valores da base na 1a coluna)"]
    cab = "%-34s %8s " % ("indicador", "base") + " ".join("%-19s" % v[:19] for v in ORDEM)
    linhas.append(cab)
    pres = {v: carrega(modo, v) for v in ORDEM}
    for col, rot, esc in INDIC:
        if col not in base:
            continue
        cel = []
        for v in ORDEM:
            r = pres[v]
            if r is None or col not in r:
                cel.append("%-19s" % "-")
                continue
            m, ic, _ = par(base, r, col, esc)
            cel.append("%-19s" % (f"{m:+.3f}±{ic:.3f}" + ("*" if abs(m) > ic else "")))
        linhas.append("%-34s %8.3f " % (rot, sum(base[col]) / len(base[col]) * esc) + " ".join(cel))
    # frequencia de entrada da Sanctum (so' nas variantes com ela)
    e = []
    for v in ORDEM:
        r = pres[v]
        if r is None:
            e.append("%-19s" % "-")
            continue
        n = len(r["first_sanctum_turn__nunca"])
        zt, zu = r.get("m_sanctum_entered_tapped", [0.0] * n), r.get("m_sanctum_entered_untapped", [0.0] * n)    # a coluna some quando nenhuma partida a gera (ex.: behold desligado nunca entra desvirado)
        k = sum(1 for i in range(n) if zt[i] + zu[i] > 0)
        e.append("%-19s" % f"{100 * k / n:.1f}%")
    linhas.append("%-34s %8s " % ("Sanctum entrou em campo", "") + " ".join(e))
txt = "\n".join(linhas)
open(os.path.join(ARQ, "resumos", f"resumo_compacto_N{N}.txt"), "w").write(txt + "\n")
print(txt)
