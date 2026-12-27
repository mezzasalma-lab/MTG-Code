"""Analise do Avatar of Burgeoning Echoes no Tam (2026-12-27): funcao so' dos BRUTOS arquivados. Le `dados/ab_N10000_s3000000_<modo>__<variante>.json.xz` desta pasta (slots novos S4-S8) e da pasta de
2026-12-18-mais-uma-fonte-de-empower-jace (base, S1-S3, controles) e os `dados/obs_*.json.xz` do observador (`observa_avatar.py`, so' leitura; fp conferido contra o arquivado).
Blocos: (A) NUMEROS POR SLOT (A1 troca real = Avatar - base na MESMA posicao; A2 corpo do slot = inerte - base; A3 texto do Avatar = Avatar - inerte); (B) MOTOR (uso do landfall e do [-10] nas partidas
com o Avatar); (C) CONDICIONAL: so' nas sementes em que a carta do slot foi vista ate o turno K (seletor = variante inerte do observador, exogeno ao que o Avatar faz), com o complemento (nao vista);
(D) quando o Avatar chega em campo. Soma = soma de 4 indicadores de TEMPO [comandante ate T3, 1o PW ate T4, 1a ativacao da Tam ate T8, mesa limpa ate T8] em pontos (agregacao MINHA de 2026-12-18; mede
tempo, nao valor de motor: 8 de 10 fontes de Empower Jace ja' jogadas dao negativo nela). IC95% = 1,96*dp(dif pareada)/raiz(N); '*' = |dif| > IC (sem correcao para multiplas comparacoes; ler a MAGNITUDE).
Uso: python3 -I analise_avatar.py  -> grava resumos/analise_avatar_N10000.md"""
import json, lzma, math, os, statistics as st, sys, collections
AQUI = os.path.dirname(os.path.abspath(__file__)); ARQ = os.path.abspath(os.path.join(AQUI, ".."))
OLD = os.path.abspath(os.path.join(ARQ, "..", "2026-12-18-mais-uma-fonte-de-empower-jace"))
N, SEED0 = 10000, 3000000
SLOTS = {"S1": "Teferi's Talent", "S2": "Kiora of Salt and Sand", "S3": "The Eternal Wanderer", "S4": "Liliana's Talent", "S5": "Patrolling Peacemaker", "S6": "Way of the Deathbringer", "S7": "Promise of Loyalty", "S8": "Way of the Warlord"}
IND = [("commander_cast_turn__ate_T3", "comandante ate T3 (%)", 100.0), ("first_pw_by_T4", "1o PW ate T4 (%)", 100.0), ("first_tam_activation_by_T8", "1a ativacao da Tam ate T8 (%)", 100.0), ("cleared_T8", "mesa limpa ate T8 (%)", 100.0)]
EXTRA = [("commander_cast_turn__ate_T2", "comandante ate T2 (%)", 100.0), ("first_empower_turn__ate_T4", "ficha de Jace ate T4 (%)", 100.0), ("pws_T6", "PWs no T6", 1.0), ("pw_types_T8", "tipos de PW no T8", 1.0),
         ("loyalty_T8", "lealdade total no T8", 1.0), ("first_ultimate_by_T8", "1o ultimate ate T8 (%)", 100.0), ("m_pw_act_by_Jace Token", "ativacoes da ficha de Jace (uso, sem teto)", 1.0),
         ("m_cards_drawn_extra", "compra extra (uso, sem teto)", 1.0), ("m_tam_activations", "ativacoes da Tam (uso, sem teto)", 1.0)]
MOTOR = [("m_avatar_landfall", "disparos do landfall do Avatar"), ("m_loyalty_counters_by_empower_avatar", "marcadores de lealdade postos pelo Avatar"), ("m_avatar_m10_resolved", "[-10] resolvido"),
         ("m_avatar_m10_counters", "+1/+1 postos pelo [-10]"), ("m_empower_events", "eventos de Empower Jace (todas as fontes)"), ("m_empower_loyalty", "lealdade por Empower (todas as fontes)"), ("m_lands_entered_total", "terrenos que entraram")]
CAMPOS = [c for c, _, _ in IND + EXTRA] + [c for c, _ in MOTOR]


def raw(modo, v):
    nome = f"ab_N{N}_s{SEED0}_{modo}__{v}"
    for d in (ARQ, OLD):
        p = os.path.join(d, "dados", nome)
        if os.path.exists(p + ".json.xz") and os.path.exists(os.path.join(d, "dados", f".pronto_{nome}")):
            j = json.load(lzma.open(p + ".json.xz", "rt"))["variantes"][v]
            return {c: j["campos"].get(c, [0.0] * j["n"]) for c in CAMPOS}
    return None


def obs(modo, v):
    p = os.path.join(ARQ, "dados", f"obs_N{N}_s{SEED0}_{modo}__{v}")
    if os.path.exists(p + ".json.xz") and os.path.exists(os.path.join(ARQ, "dados", f".pronto_obs_N{N}_s{SEED0}_{modo}__{v}")):
        return json.load(lzma.open(p + ".json.xz", "rt"))["partidas"]
    return None


def soma(d):
    return [sum(d[c][i] * e for c, _, e in IND) for i in range(len(d[IND[0][0]]))]


def dif(a, b, idx=None):
    if idx is not None:
        a = [a[i] for i in idx]; b = [b[i] for i in idx]
    d = [y - x for x, y in zip(a, b)]
    if len(d) < 2:
        return 0.0, 0.0
    return st.mean(d), (1.96 * st.stdev(d) / math.sqrt(len(d)) if len(set(d)) > 1 else 0.0)


def f(m, h, nd=2):
    return f"{m:+.{nd}f}±{h:.{nd}f}{'*' if abs(m) > h else ''}"


def col(d, c, e):
    return [x * e for x in d[c]]


L = [f"# Avatar of Burgeoning Echoes no Tam — análise dos brutos (N = {N}, sementes {SEED0}..{SEED0 + N - 1}); função só dos brutos arquivados", ""]
for modo in ("padrao", "resiliencia"):
    base = raw(modo, "base")
    if base is None:
        continue
    L += [f"## Modo {modo}", ""]
    A = {s: raw(modo, f"Avatar_{s}") for s in SLOTS}
    I = {s: raw(modo, f"inerte_{s}") for s in SLOTS}
    ss = [s for s in SLOTS if A[s] is not None and I[s] is not None]
    linhas = [(c, rot, e) for c, rot, e in IND + EXTRA]
    for titulo, fa, fb in (("A1. TROCA REAL: Avatar − base na MESMA posição (o que o usuário ganharia/perderia ao trocar a carta do slot pelo Avatar)", lambda s: A[s], lambda s: base),
                           ("A2. CORPO DO SLOT: corpo inerte − base (o valor de OCUPAR o slot; positivo = o slot é fraco NESTA métrica, não prova que a carta seja cortável)", lambda s: I[s], lambda s: base),
                           ("A3. TEXTO DO AVATAR: Avatar − corpo inerte no mesmo slot", lambda s: A[s], lambda s: I[s])):
        L += [f"### {titulo}", "", "| indicador | " + " | ".join(f"{s} {SLOTS[s]}" for s in ss) + " |", "|---|" + "---|" * len(ss)]
        L.append("| **soma dos 4 de tempo (pontos)** | " + " | ".join(f(*dif(soma(fb(s)), soma(fa(s)))) for s in ss) + " |")
        for c, rot, e in linhas:
            L.append(f"| {rot} | " + " | ".join(f(*dif(col(fb(s), c, e), col(fa(s), c, e))) for s in ss) + " |")
        L.append("")
    L += ["### B. MOTOR: o que o Avatar faz nas partidas em que ele joga (variante Avatar_<slot>, média por partida e P(≥1))", "", "| métrica | " + " | ".join(f"{s}" for s in ss) + " |", "|---|" + "---|" * len(ss)]
    for c, rot in MOTOR:
        L.append(f"| {rot} (média; P≥1) | " + " | ".join(f"{st.mean(A[s][c]):.3f}; {100 * sum(1 for x in A[s][c] if x) / N:.1f}%" for s in ss) + " |")
    L.append("")
    # C: condicional
    ob_A = {s: obs(modo, f"Avatar_{s}") for s in SLOTS}
    ob_I = {s: obs(modo, f"inerte_{s}") for s in SLOTS}
    sc = [s for s in ss if ob_A[s] is not None and ob_I[s] is not None]
    if sc:
        L += [f"### C. CONDICIONAL: só nas sementes em que a carta do slot (posição do slot na biblioteca) foi VISTA até o turno K (seletor: variante inerte do observador, exógeno ao que o Avatar faz)", ""]
        for K in (4, 6, 8, 12):
            L += [f"**K = {K}** — fração de sementes selecionadas e diferenças pareadas só nelas; «não vistas» = complemento", "",
                  "| | " + " | ".join(f"{s}" for s in sc) + " |", "|---|" + "---|" * len(sc)]
            idxs = {s: [i for i, x in enumerate(ob_I[s]) if x["visto"] is not None and x["visto"] <= K] for s in sc}
            nao = {s: [i for i, x in enumerate(ob_I[s]) if not (x["visto"] is not None and x["visto"] <= K)] for s in sc}
            L.append("| sementes com a carta vista até T" + str(K) + " | " + " | ".join(f"{len(idxs[s])} ({100 * len(idxs[s]) / N:.1f}%)" for s in sc) + " |")
            L.append("| **soma, TROCA REAL (Avatar − base), vista** | " + " | ".join(f(*dif(soma(base), soma(A[s]), idxs[s])) for s in sc) + " |")
            L.append("| soma, TEXTO (Avatar − inerte), vista | " + " | ".join(f(*dif(soma(I[s]), soma(A[s]), idxs[s])) for s in sc) + " |")
            L.append("| soma, TROCA REAL, NÃO vista (controle: deve ser ~0) | " + " | ".join(f(*dif(soma(base), soma(A[s]), nao[s])) for s in sc) + " |")
            for c, rot, e in IND + EXTRA[:6]:
                L.append(f"| {rot}, TROCA REAL, vista | " + " | ".join(f(*dif(col(base, c, e), col(A[s], c, e), idxs[s])) for s in sc) + " |")
            L.append("")
        # D
        L += ["### D. QUANDO o Avatar chega em campo (observador, variante Avatar_<slot>; `campo` = 1º turno em que está no campo ao fim de uma fase principal ou do turno)", "",
              "| | " + " | ".join(f"{s}" for s in sc) + " |", "|---|" + "---|" * len(sc)]
        for K in (3, 4, 5, 6, 8, 12):
            L.append(f"| P(em campo até T{K}) | " + " | ".join(f"{100 * sum(1 for x in ob_A[s] if x['campo'] is not None and x['campo'] <= K) / N:.1f}% (carta vista: {100 * sum(1 for x in ob_I[s] if x['visto'] is not None and x['visto'] <= K) / N:.1f}%)" for s in sc) + " |")
        for T in (6, 8, 10):
            L.append(f"| disparos do landfall até T{T}, média nas partidas em que o Avatar estava em campo até T{T - 2} | " + " | ".join(
                (lambda sel: f"{st.mean(x['lf_T' + str(T)] for x in sel):.2f} (n={len(sel)})" if sel else "n/d")([x for x in ob_A[s] if x["campo"] is not None and x["campo"] <= T - 2]) for s in sc) + " |")
        L.append("")
open(os.path.join(ARQ, "resumos", "analise_avatar_N10000.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
