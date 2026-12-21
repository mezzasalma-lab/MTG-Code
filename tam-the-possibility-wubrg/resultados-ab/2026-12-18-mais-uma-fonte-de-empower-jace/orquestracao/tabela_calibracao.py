"""Calibracao do metodo (2026-12-18): valor do TEXTO de cada fonte de Empower Jace JA' NA LISTA do Tam, medido do mesmo jeito que o das candidatas.
Variante `sem_<fonte>` = a fonte trocada, na MESMA posicao da lista, pelo corpo inerte "Controle inerte (harness)"; a diferenca (base - sem_<fonte>) por partida e' o valor do texto da fonte
(positivo = a fonte ajuda). Se o metodo tem poder para achar o valor de uma carta que o usuario ja' joga, as candidatas medidas do mesmo jeito (`candidata_vs_inerte.py`) sao comparaveis.
Funcao so' dos brutos arquivados (`dados/cal_N<N>_s<seed0>_<modo>__<variante>.json.xz`). Unidades: soma dos 4 indicadores de probabilidade [comandante ate T3, 1o PW ate T4, 1a ativacao da Tam ate T8,
mesa limpa ate T8] em pontos percentuais (agregacao MINHA, so' para ordenar; igual a `candidata_vs_inerte.py`), IC95% = 1,96 * dp(dif por partida) / raiz(N); `*` = |dif| > IC (sem correcao para
multiplas comparacoes). Colunas extras: ficha de Jace ate T4 (pontos percentuais), eventos de Empower Jace por partida e ativacoes da ficha de Jace por partida (os dois ultimos sao contagens de USO, sem teto).
Uso: python3 -I tabela_calibracao.py <N> [seed0] -> grava resumos/tabela_calibracao_N<N>.md e .json"""
import json, math, os, statistics as st, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A

ARQ = os.path.abspath(os.path.join(AQUI, ".."))
N = int(sys.argv[1])
SEED0 = int(sys.argv[2]) if len(sys.argv) > 2 else (1000000 if N == 2000 else 3000000)
IND = [("commander_cast_turn__ate_T3", "comandante ate T3", 100.0), ("first_pw_by_T4", "1o PW ate T4", 100.0),
       ("first_tam_activation_by_T8", "1a ativacao da Tam ate T8", 100.0), ("cleared_T8", "mesa limpa ate T8", 100.0)]
EXTRA = [("first_empower_turn__ate_T4", "ficha de Jace ate T4 (pp)", 100.0), ("m_empower_events", "eventos de Empower Jace (uso)", 1.0),
         ("m_pw_act_by_Jace Token", "ativacoes da ficha de Jace (uso)", 1.0), ("pws_T6", "PWs no T6", 1.0)]
cfg = json.load(open(os.path.join(AQUI, "config3.json")))
FONTES = [v[len("sem_"):] for v in cfg["variantes"] if v.startswith("sem_")]
assert len(FONTES) == 10, FONTES


def carrega(modo, v):
    nome = f"cal_N{N}_s{SEED0}_{modo}__{v}"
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


out = [f"# Calibração: valor do texto de cada fonte de Empower Jace que já está na lista (N = {N}, sementes {SEED0}..{SEED0 + N - 1}); função só dos brutos arquivados", "",
       "Valor da fonte = base − (fonte trocada pelo corpo inerte na mesma posição); positivo = a fonte ajuda. Soma em pontos percentuais dos 4 indicadores (agregação minha, só para ordenar).", ""]
resumo = {}
vazio = True
for modo in ("padrao", "resiliencia", "playtester"):
    base = carrega(modo, "base")
    if base is None:
        continue
    assert len(base) == N
    linhas = []
    for f in FONTES:
        r = carrega(modo, f"sem_{f}")
        if r is None:
            continue
        assert len(r) == N
        m, ic = dif(soma(r), soma(base))  # base - sem = valor da fonte
        ind = {rot: dif(vals(r, c, e), vals(base, c, e)) for c, rot, e in IND}
        ext = {rot: dif(vals(r, c, e), vals(base, c, e)) for c, rot, e in EXTRA}
        linhas.append((m, ic, f, ind, ext))
        resumo.setdefault(modo, {})[f] = {"soma": [m, ic], **{k: list(v) for k, v in {**ind, **ext}.items()}}
        vazio = False
    if not linhas:
        continue
    linhas.sort(key=lambda t: -t[0])
    out.append(f"## Modo {modo}")
    out.append("")
    out.append("| fonte já na lista | soma (pp) | " + " | ".join(rot for _, rot, _ in IND + EXTRA) + " |")
    out.append("|---|---|" + "---|" * len(IND + EXTRA))
    for m, ic, f, ind, ext in linhas:
        cel = [fmt(*ind[rot]) for _, rot, _ in IND] + [fmt(*ext[rot], 3 if "uso" in rot or "PWs" in rot else 2) for _, rot, _ in EXTRA]
        out.append(f"| {f.replace('_', ' ')} | {fmt(m, ic)} | " + " | ".join(cel) + " |")
    out.append("")
assert not vazio, "vacuo: nenhuma variante de calibracao lida"
open(os.path.join(ARQ, "resumos", f"tabela_calibracao_N{N}.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
json.dump(resumo, open(os.path.join(ARQ, "resumos", f"tabela_calibracao_N{N}.json"), "w"), indent=1, sort_keys=True)
print("\n".join(out))
