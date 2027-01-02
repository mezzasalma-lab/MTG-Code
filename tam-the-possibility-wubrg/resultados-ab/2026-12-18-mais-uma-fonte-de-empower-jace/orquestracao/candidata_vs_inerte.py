"""Valor do TEXTO de cada candidata de Empower Jace no Tam (2026-12-18): diferenca PAREADA entre a candidata e o corpo inerte "Controle inerte (harness)" no MESMO slot e na MESMA semente
(decomposicao da regra de 2026-09-25: a candidata x um corpo generico no mesmo slot; o corpo inerte separa o valor do TEXTO do valor de ocupar o slot). Funcao so' dos brutos arquivados
(`dados/ab_N<N>_s<seed0>_<modo>__<variante>.json.xz`); le config.json, config2.json e (se existir) config4.json so' para saber quais variantes sao candidatas.
Unidade: por PARTIDA, soma dos 4 indicadores de probabilidade [comandante ate T3, 1o PW ate T4, 1a ativacao da Tam ate T8, mesa limpa ate T8], em pontos percentuais (agregacao MINHA, declarada, so' para ordenar);
a diferenca por partida e' (soma da candidata) - (soma do inerte) e o IC95% = 1,96 * dp(dif por partida) / raiz(N) (usa a correlacao verdadeira entre os 4 indicadores, ao contrario da quadratura de `tabela_candidatas.py`).
Colunas extras: cada indicador sozinho, PWs no T6 e a ficha de Jace ate o T4. `media dos 3 slots` = media por partida das diferencas nos slots S1, S2, S3 (uma quantidade por partida, entao a correlacao
entre slots entra no IC). `*` = |dif| > IC95% (sem correcao para multiplas comparacoes; a contagem de asteriscos cresce com N: ler a MAGNITUDE).
Uso: python3 -I candidata_vs_inerte.py <N> [seed0]  -> grava resumos/candidata_vs_inerte_N<N>.md"""
import json, math, os, statistics as st, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A

ARQ = os.path.abspath(os.path.join(AQUI, ".."))
N = int(sys.argv[1])
SEED0 = int(sys.argv[2]) if len(sys.argv) > 2 else (1000000 if N == 2000 else 3000000)
IND = [("commander_cast_turn__ate_T3", "comandante ate T3", 100.0), ("first_pw_by_T4", "1o PW ate T4", 100.0), ("first_tam_activation_by_T8", "1a ativacao da Tam ate T8", 100.0), ("cleared_T8", "mesa limpa ate T8", 100.0)]
EXTRA = [("pws_T6", "PWs no T6", 1.0), ("first_empower_turn__ate_T4", "ficha de Jace ate T4 (%)", 100.0), ("m_pw_act_by_Jace Token", "ativacoes da ficha de Jace (uso, sem teto)", 1.0),
         ("first_ultimate_by_T8", "1o ultimate ate T8 (%)", 100.0), ("m_cards_drawn_extra", "compra extra (uso, sem teto)", 1.0)]
SLOTS = {"S1": "Teferi's Talent", "S2": "Kiora of Salt and Sand", "S3": "The Eternal Wanderer", "Birds": "Birds of Paradise (controle de corte)"}
CANDS = {}
for cfg in ("config.json", "config2.json", "config4.json"):
    p = os.path.join(AQUI, cfg)
    if os.path.exists(p):
        for k, v in json.load(open(p))["candidatas"].items():
            CANDS.setdefault(k, v)


def carrega(modo, v):
    nome = f"ab_N{N}_s{SEED0}_{modo}__{v}"
    p = os.path.join(ARQ, "dados", nome)
    if not os.path.exists(p + ".json.xz") or not os.path.exists(os.path.join(ARQ, "dados", f".pronto_{nome}")):
        return None
    return A.carregar_raw(p)[v]


def soma_jogo(r):
    return [sum(x[1].get(c, 0.0) * e for c, _, e in IND) for x in r]


def vals(r, c, e):
    return [x[1].get(c, 0.0) * e for x in r]


def dif(a, b):
    d = [y - x for x, y in zip(a, b)]
    return st.mean(d), (1.96 * st.stdev(d) / math.sqrt(len(d)) if len(set(d)) > 1 else 0.0), d


def fmt(m, ic, nd=2):
    return f"{m:+.{nd}f}±{ic:.{nd}f}{'*' if abs(m) > ic else ''}"


out = [f"# Candidata − corpo inerte no mesmo slot (N = {N}, sementes {SEED0}..{SEED0 + N - 1}); função só dos brutos arquivados", ""]
vazio = True
resumo = {}
for modo in ("padrao", "resiliencia", "playtester"):
    ine = {s: carrega(modo, f"inerte_{s}") for s in SLOTS}
    if any(v is None for v in ine.values()):
        continue
    tab = {}
    for cand in CANDS:
        por_slot = {}
        for s in SLOTS:
            r = carrega(modo, f"{cand}_{s}")
            if r is None:
                continue
            assert len(r) == N and len(ine[s]) == N, "tamanho"
            sj_c, sj_i = soma_jogo(r), soma_jogo(ine[s])
            m, ic, d = dif(sj_i, sj_c)
            ind = {rot: dif(vals(ine[s], c, e), vals(r, c, e))[:2] for c, rot, e in IND}
            ext = {rot: dif(vals(ine[s], c, e), vals(r, c, e))[:2] for c, rot, e in EXTRA}
            por_slot[s] = (m, ic, d, ind, ext)
            vazio = False
        if por_slot:
            tab[cand] = por_slot
    if not tab:
        continue
    out.append(f"## Modo {modo}")
    out.append("")
    out.append("Soma (pp) da candidata menos a do corpo inerte no mesmo slot, por slot; `média 3 slots` = média por partida de S1, S2 e S3. Ordem: pela MAGNITUDE da média dos 3 slots.")
    out.append("")
    out.append("| candidata | média 3 slots (S1,S2,S3) | S1 Teferi's Talent | S2 Kiora | S3 Eternal Wanderer | Birds (controle de corte) |")
    out.append("|---|---|---|---|---|---|")
    linhas = []
    for cand, ps in tab.items():
        if all(s in ps for s in ("S1", "S2", "S3")):
            dm = [(a + b + c) / 3.0 for a, b, c in zip(ps["S1"][2], ps["S2"][2], ps["S3"][2])]
            m = st.mean(dm)
            ic = 1.96 * st.stdev(dm) / math.sqrt(len(dm)) if len(set(dm)) > 1 else 0.0
        else:
            m, ic = float("nan"), 0.0
        linhas.append((m, ic, cand, ps))
        resumo.setdefault(modo, {})[cand] = {"media3": [m, ic], **{s: [ps[s][0], ps[s][1]] for s in ps}}
    linhas.sort(key=lambda t: -(t[0] if t[0] == t[0] else -1e9))
    for m, ic, cand, ps in linhas:
        cel = [fmt(*ps[s][:2]) if s in ps else "—" for s in SLOTS]
        out.append(f"| {cand} | {fmt(m, ic) if m == m else '—'} | " + " | ".join(cel) + " |")
    out.append("")
    out.append("Indicadores sozinhos (candidata − inerte), só no slot S1 e na média dos 3 slots seria outra tabela; aqui, por slot, os 4 indicadores e os extras:")
    out.append("")
    for s in ("S1", "S2", "S3"):
        out.append(f"**{modo}, slot {s} ({SLOTS[s]})**")
        out.append("")
        out.append("| candidata | " + " | ".join(r for _, r, _ in IND + EXTRA) + " |")
        out.append("|---|" + "---|" * len(IND + EXTRA))
        for m, ic, cand, ps in linhas:
            if s in ps:
                out.append(f"| {cand} | " + " | ".join(fmt(*(ps[s][3].get(r) or ps[s][4].get(r)), 3 if r in ("PWs no T6", "ativacoes da ficha de Jace (uso, sem teto)", "compra extra (uso, sem teto)") else 2) for _, r, _ in IND + EXTRA) + " |")
        out.append("")
assert not vazio, "vacuo: nenhuma candidata lida"
open(os.path.join(ARQ, "resumos", f"candidata_vs_inerte_N{N}.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
json.dump(resumo, open(os.path.join(ARQ, "resumos", f"candidata_vs_inerte_N{N}.json"), "w"), indent=1, sort_keys=True)
print("\n".join(out[:45]))
