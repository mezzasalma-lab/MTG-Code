"""Descritivo da LISTA ATUAL (variante `base`) do A/B de 2026-12-18: com que frequencia a ficha de Jace aparece por turno, quantos empowers e quanta lealdade por partida, em cada modo. Funcao so' do bruto
arquivado (`dados/ab_N<N>_s<seed0>_<modo>__base.json.xz`). E' o que responde "quanto uma fonte NOVA de Empower Jace tem para melhorar": a ficha ja' existe em tal fracao das partidas.
Uso: python3 -I descritivo_base.py <N> [seed0]  -> grava resumos/descritivo_base_N<N>.txt"""
import os, statistics as st, sys, math
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import abgen as A
ARQ = os.path.abspath(os.path.join(AQUI, ".."))
N = int(sys.argv[1]); SEED0 = int(sys.argv[2]) if len(sys.argv) > 2 else (1000000 if N == 2000 else 3000000)
linhas = [f"Lista atual (base), N={N}, sementes {SEED0}..{SEED0 + N - 1}, 12 turnos. Fracao das partidas com ficha de Jace em campo ate o turno T (first_empower_turn__ate_T*), e uso por partida."]
for modo in ("padrao", "resiliencia", "playtester"):
    p = os.path.join(ARQ, "dados", f"ab_N{N}_s{SEED0}_{modo}__base")
    if not os.path.exists(p + ".json.xz"):
        continue
    r = A.carregar_raw(p)["base"]
    assert len(r) == N and sum(1 for x in r if x[1].get("first_empower_turn__ate_T6", 0.0) > 0) > 0, "vacuo"
    def pct(c):
        v = [x[1].get(c, 0.0) for x in r]; m = st.mean(v); return 100 * m, 196 * math.sqrt(m * (1 - m) / N)
    cel = "  ".join(f"T{t}: {pct(f'first_empower_turn__ate_T{t}')[0]:5.2f}% (+-{pct(f'first_empower_turn__ate_T{t}')[1]:.2f})" for t in (2, 3, 4, 5, 6))
    linhas.append(f"modo {modo:12s} ficha de Jace ate  {cel}")
    for c, rot in (("m_empower_events", "empowers por partida"), ("m_empower_loyalty", "contadores de lealdade postos por empower"), ("m_jace_tokens_created", "fichas de Jace criadas")):
        v = [x[1].get(c, 0.0) for x in r]
        linhas.append(f"             {rot:42s} media {st.mean(v):7.3f}  mediana {st.median(v):6.1f}  P(>=1) {100 * sum(1 for y in v if y > 0) / N:5.1f}%")
s = "\n".join(linhas)
open(os.path.join(ARQ, "resumos", f"descritivo_base_N{N}.txt"), "w", encoding="utf-8").write(s + "\n")
print(s)
