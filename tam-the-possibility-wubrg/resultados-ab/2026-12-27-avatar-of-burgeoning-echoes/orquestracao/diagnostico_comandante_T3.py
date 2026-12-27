"""Por que o Avatar custa ~0,26 ponto de 'comandante ate T3' (padrao, N=10.000)? Diagnostico SO' DE LEITURA (2026-12-27), em 2 partes:
(1) decomposicao por no. de mulligans (dos brutos arquivados de 2026-12-18): Avatar - corpo inerte no mesmo slot, partidas com o MESMO no. de mulligans x DIFERENTE;
(2) nas partidas em que o Avatar perde o comandante ate o T3 contra o corpo inerte COM O MESMO no. de mulligans (mesma mao inicial), reexecuta as duas variantes (simulador vivo, mesmas chaves e semente)
    com log e classifica: Avatar conjurado no T2/T3? terreno virado jogado no T3 (Avatar) x no T2 (inerte)? Tam conjurada no T3 na linha do inerte?
Uso: python3 diagnostico_comandante_T3.py   -> grava resumos/diagnostico_comandante_T3.txt  (re-executa o simulador vivo em ~30 partidas; nao altera nada)"""
import os, sys, json, lzma, math, statistics as st
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable] + sys.argv)   # re-executa sem -I: com -I o interpretador ignora PYTHONHASHSEED
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import abgen as A
ARQ = os.path.abspath(os.path.join(AQUI, "..")); OLD = os.path.abspath(os.path.join(ARQ, "..", "2026-12-18-mais-uma-fonte-de-empower-jace")); DECK = os.path.abspath(os.path.join(ARQ, "..", ".."))
N, S0, C = 10000, 3000000, "commander_cast_turn__ate_T3"
SAIDA = []
def p(*a):
    s = " ".join(str(x) for x in a); print(s); SAIDA.append(s)
def raw(v): return json.load(lzma.open(os.path.join(OLD, "dados", f"ab_N{N}_s{S0}_padrao__{v}.json.xz"), "rt"))["variantes"][v]["campos"]
cfg = json.load(open(os.path.join(OLD, "orquestracao", "config5.json")))
b = raw("base")
p("== (1) Avatar - corpo inerte, comandante ate T3 (pontos), por no. de mulligans (modo padrao, N=10.000)")
for s in ("S1", "S2", "S3"):
    a, i = raw(f"Avatar_{s}"), raw(f"inerte_{s}")
    ig = [k for k in range(N) if a["mulligans"][k] == i["mulligans"][k]]; df = [k for k in range(N) if a["mulligans"][k] != i["mulligans"][k]]
    d1 = [100 * (a[C][k] - i[C][k]) for k in ig]; d2 = [100 * (a[C][k] - i[C][k]) for k in df]
    dm = [a["mulligans"][k] - i["mulligans"][k] for k in range(N)]
    p(f"  {s}: mulligans por partida Avatar - inerte {st.mean(dm):+.4f} ±{1.96 * st.stdev(dm) / math.sqrt(N):.4f} | mesmo no. de mulligans n={len(ig)}: {st.mean(d1):+.3f} ±{1.96 * st.stdev(d1) / math.sqrt(len(d1)):.3f} | no. diferente n={len(df)}: {st.mean(d2):+.2f} ±{1.96 * st.stdev(d2) / math.sqrt(len(df)):.2f}")
a, i = raw("Avatar_S1"), raw("inerte_S1")
perd = [k for k in range(N) if a[C][k] < i[C][k]]; ganh = [k for k in range(N) if a[C][k] > i[C][k]]
mesmo = [k for k in perd if a["mulligans"][k] == i["mulligans"][k]]
p(f"== S1: partidas que o Avatar perde o comandante ate T3 contra o inerte: {len(perd)} (ganha: {len(ganh)}); dessas, com o MESMO no. de mulligans: {len(mesmo)}")
mods = {}
def mod(var):
    if var not in mods:
        fl = dict(cfg["variantes"][var]); fl["SWAPS"] = tuple(tuple(x) for x in fl.get("SWAPS", [])); fl.update(cfg["modos"]["padrao"]["flags"])
        m = A.carrega(os.path.join(DECK, "tam_goldfish_v1.py"), "dg_" + var, DECK)
        for k, v in fl.items(): setattr(m, k, v)
        mods[var] = m
    return mods[var]
def run(var, seed):
    m = mod(var); s = m.new_state(seed); s.verbose = True; m.play_rounds(s, 3); m.finalize(s); return s.log
cont = {}
for k in mesmo:
    sd = S0 + k; la, li = run("Avatar_S1", sd), run("inerte_S1", sd)
    av = "Avatar T2" if any(l.startswith("T2:") and "conjura: Avatar" in l for l in la) else ("Avatar T3" if any(l.startswith("T3:") and "conjura: Avatar" in l for l in la) else "Avatar nao conjurado ate T3")
    t3v = any(l.startswith("T3:") and "terreno:" in l and "(virado)" in l for l in la)
    t2i = any(l.startswith("T2:") and "terreno:" in l and "(virado)" in l for l in li)
    tam_i = any(l.startswith("T3:") and "conjura: Tam" in l for l in li)
    chave = f"{av}; terreno virado no T3 (Avatar): {t3v}; terreno virado no T2 (inerte): {t2i}; Tam no T3 (inerte): {tam_i}"
    cont.setdefault(chave, []).append(sd)
for c, ss in sorted(cont.items(), key=lambda x: -len(x[1])):
    p(f"  {len(ss):2d} partidas | {c} | sementes {ss}")
open(os.path.join(ARQ, "resumos", "diagnostico_comandante_T3.txt"), "w", encoding="utf-8").write("\n".join(SAIDA) + "\n")
