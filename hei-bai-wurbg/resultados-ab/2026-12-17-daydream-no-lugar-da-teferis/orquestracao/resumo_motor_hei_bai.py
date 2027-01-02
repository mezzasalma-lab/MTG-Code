"""Comparacao ENTRE MOTORES do A/B "Daydream no lugar da Teferi's Protection" (2026-12-17): o mesmo conjunto de variantes e as MESMAS sementes rodados no motor corrigido (`depois`, 14 chaves ligadas) e no motor de
2026-12-16 (`motor_1216` = as 7 chaves novas de 2026-12-17 desligadas = snapshot do commit a44b5d9). Refaz as tabelas SO' dos brutos de `../dados/` (a tabela publicada e' funcao so' do bruto).
Duas leituras, so' com os 19 indicadores LIMITADOS por partida (mesmos de `resumo_ab_hei_bai.py`):
  (A) EFEITO DO MOTOR por variante = variante(motor novo) - variante(motor antigo), mesma semente: quanto a correcao de motor muda cada lista (a base, o Daydream, ...).
  (B) EFEITO DA CARTA SOB CADA MOTOR e a DIFERENCA entre os dois = [cand(novo) - base(novo)] - [cand(antigo) - base(antigo)], por partida: a conclusao "a carta e' melhor/pior que a Teferi's" muda com o motor?
IC95% = 1,96 * dp(dif) / raiz(N); `*` = |dif| > IC95%. Uso: python3 -I resumo_motor_hei_bai.py <N> <seed0> <chaves_novo> <chaves_antigo> [<saida_sem_ext>]"""
import json, math, os, statistics as st, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A

N, SEED0, NOVO, ANTIGO = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
ARQ = os.path.abspath(os.path.join(AQUI, ".."))
DADOS = os.path.join(ARQ, "dados")
SAIDA = sys.argv[5] if len(sys.argv) > 5 else os.path.join(ARQ, "resumos", f"motor_hb_N{N}_s{SEED0}_{NOVO}_vs_{ANTIGO}")
MODOS = ("padrao", "resiliencia")
PRINCIPAIS = [
    ("commander_cast_turn__ate_T2", "Hei Bai ate T2", "pp"), ("commander_cast_turn__ate_T3", "Hei Bai ate T3", "pp"), ("commander_cast_turn__ate_T5", "Hei Bai ate T5", "pp"),
    ("commander_cast_turn__nunca", "Hei Bai nunca (T8)", "pp"), ("sh3_T5", "Shrines>=3 T5", "pp"), ("sh4_T6", "Shrines>=4 T6", "pp"), ("sh6_T8", "Shrines>=6 T8", "pp"),
    ("shc_T8", "Shrines T8 (cap 12)", "n"), ("tok10_T7", "fichas>=10 T7", "pp"), ("tok20_T8", "fichas>=20 T8", "pp"), ("tokc_T8", "fichas T8 (cap 60)", "n"),
    ("draw9_T7", "compra extra>=9 T7", "pp"), ("draw10_T8", "compra extra>=10 T8", "pp"), ("drawc_T8", "compra extra T8 (cap 30)", "n"),
    ("tdw40_T6", "dano mesa>=40 T6", "pp"), ("tdw40_T7", "dano mesa>=40 T7", "pp"), ("tdw40_T8", "dano mesa>=40 T8", "pp"), ("tdw120_T8", "dano mesa>=120 T8", "pp"), ("tdwc_T8", "dano mesa T8 (cap 300)", "n")]
USO = [("blinks_total", "blinks"), ("commander_blinks_total", "blinks do Hei Bai"), ("commander_blink_etb_shrines_total", "Shrines postos pelo ETB re-disparado"), ("daydream_casts_total", "Daydream conjurado"),
       ("daydream_flashbacks_total", "Daydream flashback"), ("daydream_counters_total", "contadores +1/+1 (so' contagem)")]


def carrega(modo, chaves, var):
    p = os.path.join(DADOS, f"ab_hb_N{N}_s{SEED0}_{modo}_{chaves}__{var}")
    if not os.path.exists(p + ".json.xz"):
        return None
    d = A.carregar_raw(p)
    assert list(d) == [var], (p, list(d))
    return d[var]


def col(rs, c):
    return [r[1].get(c, 0.0) for r in rs]


def tem(rs, c):
    return rs is not None and len(rs) > 0 and c in rs[0][1]


def mi(d):
    m = st.mean(d)
    h = 0.0 if len(set(d)) == 1 else 1.96 * st.stdev(d) / math.sqrt(len(d))
    return m, h


def fmt(m, h, un):
    k = 100.0 if un == "pp" else 1.0
    return f"{m * k:+.2f} ±{h * k:.2f}{'*' if h > 0 and abs(m) > h else ' '}"


def cab(r):
    return [f"| {r} | " + " | ".join(n + (" (pp)" if u == "pp" else "") for c, n, u in PRINCIPAIS) + " |", "|" + "---|" * (len(PRINCIPAIS) + 1)]


L, J = [], {}
for md in MODOS:
    nomes = lambda ch: sorted(f.split("__", 1)[1][:-len(".json.xz")] for f in os.listdir(DADOS) if f.startswith(f"ab_hb_N{N}_s{SEED0}_{md}_{ch}__") and f.endswith(".json.xz"))
    comuns = [v for v in nomes(NOVO) if v in set(nomes(ANTIGO))]
    assert "base" in comuns, f"sem base nos dois motores ({md})"
    L += [f"## Modo {md} (N={N}, sementes +{SEED0}; motor novo `{NOVO}` x motor antigo `{ANTIGO}`; `*` = |dif| > IC95%)", "", f"Variantes presentes nos dois motores: {len(comuns)}.", ""]
    J[md] = {"efeito_do_motor": {}, "efeito_da_carta_diferenca": {}}
    L += [f"### {md} (A): efeito do MOTOR = variante(novo) − variante(antigo), mesma semente", ""] + cab("variante")
    for v in comuns:
        a, b = carrega(md, NOVO, v), carrega(md, ANTIGO, v)
        if len(a) != N or len(b) != N:
            continue
        d = {c: mi([y - x for x, y in zip(col(b, c), col(a, c))]) for c, n, u in PRINCIPAIS if tem(a, c) and tem(b, c)}
        J[md]["efeito_do_motor"][v] = {c: list(x) for c, x in d.items()}
        L.append(f"| {v} | " + " | ".join(fmt(*d[c], u) if c in d else "n/d" for c, n, u in PRINCIPAIS) + " |")
    L += ["", f"### {md} (B): efeito da CARTA sob cada motor e a diferenca entre os dois = [cand(novo) − base(novo)] − [cand(antigo) − base(antigo)]", ""]
    bn, bo = carrega(md, NOVO, "base"), carrega(md, ANTIGO, "base")
    for v in comuns:
        if v == "base":
            continue
        a, b = carrega(md, NOVO, v), carrega(md, ANTIGO, v)
        if len(a) != N or len(b) != N:
            continue
        L += [f"**{v}**", "", "| leitura | " + " | ".join(n + (" (pp)" if u == "pp" else "") for c, n, u in PRINCIPAIS) + " |", "|" + "---|" * (len(PRINCIPAIS) + 1)]
        linhas = {"motor novo: cand − base": [], "motor antigo: cand − base": [], "diferenca (novo − antigo)": []}
        for c, n, u in PRINCIPAIS:
            if not (tem(a, c) and tem(b, c) and tem(bn, c) and tem(bo, c)):
                for k in linhas:
                    linhas[k].append("n/d")
                continue
            dn = [y - x for x, y in zip(col(bn, c), col(a, c))]
            do = [y - x for x, y in zip(col(bo, c), col(b, c))]
            dd = [x - y for x, y in zip(dn, do)]
            linhas["motor novo: cand − base"].append(fmt(*mi(dn), u))
            linhas["motor antigo: cand − base"].append(fmt(*mi(do), u))
            linhas["diferenca (novo − antigo)"].append(fmt(*mi(dd), u))
            J[md]["efeito_da_carta_diferenca"].setdefault(v, {})[c] = [list(mi(dn)), list(mi(do)), list(mi(dd))]
        for k, cel in linhas.items():
            L.append(f"| {k} | " + " | ".join(cel) + " |")
        L.append("")
    L += [f"### {md}: uso (media por partida, so' contagem; NAO decide)", "", "| variante | motor | " + " | ".join(n for c, n in USO) + " |", "|" + "---|" * (len(USO) + 2)]
    for v in comuns:
        for ch in (NOVO, ANTIGO):
            rs = carrega(md, ch, v)
            L.append(f"| {v} | {ch} | " + " | ".join(f"{st.mean(col(rs, c)):.3f}" if tem(rs, c) else "n/d" for c, n in USO) + " |")
    L.append("")
open(SAIDA + ".md", "w", encoding="utf-8").write("\n".join(L) + "\n")
json.dump(J, open(SAIDA + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"escrito {SAIDA}.md ({len(L)} linhas) e .json")
