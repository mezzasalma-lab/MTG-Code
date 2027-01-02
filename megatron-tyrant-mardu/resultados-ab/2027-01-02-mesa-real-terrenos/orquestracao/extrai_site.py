#!/usr/bin/env python3
"""Extrai numeros dos textos salvos das rodadas do site (spellanalytics.com) e imprime a tabela comparativa entre rodadas.
Uso: python3 -I extrai_site.py <pasta> [--json]
  <pasta> tem uma subpasta por rodada (b, c, d1, d2, d3) com c0_after_test.txt (cabecalho e barras), c1_show_all_cards.txt (impacto de carta) e
  c4_mana_table.txt (relatorio 'Mana and cards'); a rodada b so' tem r500_text.txt (sem relatorio de mana).
Le so' texto (nunca executa nada do que foi baixado). Regexes conferidas contra os 5 textos; uma chave que falhar vira None e aparece como '-' na tabela."""
import json, os, re, statistics as st, sys

def num(s):
    return float(s.replace(",", "").replace("\u2212", "-"))

def ler(p):
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""

def g(rx, t, cast=num, grp=1, flags=0):
    m = re.search(rx, t, flags)
    return cast(m.group(grp)) if m else None

def extrai(base, nome):
    d = os.path.join(base, nome)
    t0 = ler(os.path.join(d, "r500_text.txt" if nome == "b" else "c0_after_test.txt"))
    t4 = ler(os.path.join(d, "c4_mana_table.txt"))
    r = {}
    r["vitorias"] = g(r"(\d+) wins in 500 games", t0, int)
    r["vit_pct"] = g(r"wins in 500 games \((\d+)%", t0, int)
    r["vit_mais_menos"] = g(r"wins in 500 games \(\d+% \u00b1 (\d+)\)", t0, int)
    r["x_fair_share"] = g(r"([\d.]+)\u00d7 a fair share", t0)
    r["turno_vit_medio"] = g(r"WIN TURN\n([\d.]+)", t0)
    r["vit_mais_rapida"] = g(r"fastest (\d+)", t0, int)
    for k, rot in (("mana_base", "Mana base"), ("consist", "Consistency"), ("eficiencia", "Efficiency"), ("win_cond", "Win conditions")):
        r[k] = g(r"\n" + rot + r"\n(\d+)%", t0, int)
    r["interacao"] = g(r"\nInteraction\n([\d.]+) a game", t0)
    r["rota_combate"] = g(r"Combat damage\t(\d+)\t", t0, int)
    r["rota_combo_alt"] = g(r"Combo or alternate win\t(\d+)\t", t0, int)
    r["rota_outras"] = g(r"Other ways\t(\d+)\t", t0, int)
    r["revel_jogos"] = g(r"Combo or alternate win\t\d+\t\d+%\n\u00b1 \d+\t[\d.]+\t\n(\d+) games?", t0, int)
    r["jogadores_fora"] = g(r"AT THE TABLE: ([\d,]+) PLAYERS OUT", t0)
    if t4:
        r["falta_terreno_T4"] = g(r"MISSED A LAND DROP BY TURN 4\n(\d+)%", t4, int)
        r["faltas_ate_T6"] = g(r"([\d.]+) missed by turn 6", t4)
        r["land_screw"] = g(r"STUCK ON TOO FEW LANDS\n(\d+)%", t4, int)
        r["flood"] = g(r"FLOODED\n(\d+)%", t4, int)
        r["mull_pct"] = g(r"MULLIGANS\n(\d+)%", t4, int)
        r["mull_por_jogo"] = g(r"games with a mulligan \(([\d.]+) a game\)", t4)
        r["cmd_1a_conj_turno"] = g(r"first cast on turn ([\d.]+) on average", t4)
        r["cmd_removido_pct"] = g(r"removed your commander in (\d+)% of games", t4, int)
        r["cmd_removido_vezes"] = g(r"\(([\d.]+) times a game on average\)", t4)
        r["cmd_salvo_pct"] = g(r"an answer of yours saved it in (\d+)%", t4, int)
        r["cor_faltando_T5"] = g(r"a color wasn't in (\d+)% of games", t4, int)
        r["cor_faltando_W"] = g(r"\(white (\d+)%", t4, int)
        r["cor_faltando_R"] = g(r"red (\d+)%, black", t4, int)
        r["cor_faltando_B"] = g(r"black (\d+)%\)", t4, int)
        r["terreno_virado_custou"] = g(r"entered tapped cost a play in (\d+)%", t4, int)
        r["terr_virados_ate_T5"] = g(r"\(([\d.]+) lands entered tapped by turn 5", t4)
        r["ramp_T2"] = g(r"Ramp cast by turn 2 in (\d+)%", t4, int)
        r["ramp_T3"] = g(r"by turn 3 in (\d+)%; ", t4, int)
        r["ramp_ate_T4"] = g(r"([\d.]+) ramp spells cast by turn 4", t4)
        r["fontes_W"] = g(r"\nWhite\t[^\t]*\t(\d+) \(", t4, int)
        r["fontes_B"] = g(r"\nBlack\t[^\t]*\t(\d+) \(", t4, int)
        r["fontes_R"] = g(r"\nRed\t[^\t]*\t(\d+) \(", t4, int)
        r["mao_T7"] = g(r"about ([\d.]+) cards in hand on turn 7", t4)
        r["magias_por_turno"] = g(r"([\d.]+) spells cast a turn", t4)
        r["custo_medio"] = g(r"Your spells cost ([\d.]+) on average", t4)
        r["cmd_ate_T6_pct"] = g(r"by turn 6 in (\d+)% of games\. Out by turn 6", t4, int)
        r["cmd_custo_mana_T"] = g(r"The mana for its cost was there on turn ([\d.]+) on average", t4)
        r["tab_mana"] = [[int(a), num(b), num(c), int(d), num(e), num(f), int(h), int(i)] for a, b, c, d, e, f, h, i in
                         re.findall(r"^(\d)\t([\d.]+)\t([\d.]+)\t(\d+)%\t([\d.]+)\t([\d.]+)\t(\d+)%\t(\d+)$", t4, flags=re.M)]
        r["tab_cmd"] = [[int(a), num(b), int(c), num(d), int(e)] for a, b, c, d, e in
                        re.findall(r"^(\d)\t([\d.]+)\t(\d+)% \([\d.]+ a game\)\t([\d.]+)\t(\d+)%$", t4, flags=re.M)]
        r["tab_cor"] = [[int(x) for x in row] for row in re.findall(r"^(\d)\t(\d+)%\t(\d+)%\t(\d+)%\t(\d+)%\t(\d+)%$", t4, flags=re.M)]
    return r

def impacto(base, nome):
    t = ler(os.path.join(base, nome, "c1_show_all_cards.txt"))
    out = {}
    for m in re.finditer(r"\n([^\n\t$]+)\n\$[\d.,]+\n\t([+\u2212-]?\d+) \u00b1 (\d+)\t(\d+)\t(\d+)\t", t):
        out[m.group(1)] = (num(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5)))
    return out

def spearman(a, b):
    def rk(x):
        o = sorted(range(len(x)), key=lambda i: x[i]); r = [0.0] * len(x); i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and x[o[j + 1]] == x[o[i]]:
                j += 1
            for k in range(i, j + 1):
                r[o[k]] = (i + j) / 2
            i = j + 1
        return r
    ra, rb = rk(a), rk(b); n = len(a); m = (n - 1) / 2
    cov = sum((x - m) * (y - m) for x, y in zip(ra, rb)); va = sum((x - m) ** 2 for x in ra); vb = sum((y - m) ** 2 for y in rb)
    return cov / (va * vb) ** 0.5

if __name__ == "__main__":
    base = sys.argv[1]
    rod = [n for n in ("m1", "m2", "m3") if os.path.isdir(os.path.join(base, n)) and os.path.exists(os.path.join(base, n, "DONE"))]
    R = {n: extrai(base, n) for n in rod}
    if "--json" in sys.argv:
        json.dump(R, sys.stdout, indent=1, ensure_ascii=False); sys.exit()
    chaves = [k for k in R[rod[-1]] if not k.startswith("tab_")]
    print("| metrica | " + " | ".join(rod) + " | media | min-max |\n|---|" + "---|" * (len(rod) + 2))
    for k in chaves:
        v = [R[n].get(k) for n in rod]
        nums = [x for x in v if isinstance(x, (int, float))]
        print("| %s | %s | %s | %s |" % (k, " | ".join("-" if x is None else str(x) for x in v),
              ("%.2f" % st.mean(nums)) if nums else "", ("%s-%s" % (min(nums), max(nums))) if nums else ""))
    vit = [R[n]["vitorias"] for n in rod]
    print("\nVitorias por rodada (de 500): %s | media %.1f (%.1f%%) | desvio amostral %.1f jogos (%.1f pontos) | desvio binomial esperado em N=500 com a mesma media: %.1f pontos" % (
        vit, st.mean(vit), 100 * st.mean(vit) / 500, st.stdev(vit), 100 * st.stdev(vit) / 500, 100 * (st.mean(vit) / 500 * (1 - st.mean(vit) / 500) / 500) ** 0.5))
    com = [n for n in rod if R[n].get("tab_mana")]
    print("\nPor turno (media das %d rodadas com relatorio; entre parenteses min-max):" % len(com))
    print("| T | terrenos em campo | terrenos campo+mao | todos os terrenos ate aqui | mana que poderia gastar | mana gasta | magias pagas | comandante fora | cor faltando (alguma) |\n|---|---|---|---|---|---|---|---|---|")
    for t in range(8):
        def col(tab, i, key):
            xs = [R[n][tab][t][i] for n in com if len(R[n][tab]) > t]
            return "%.2f (%.2f-%.2f)" % (st.mean(xs), min(xs), max(xs)) if xs else "n/d"
        cor = [R[n]["tab_cor"][t][1] for n in com if len(R[n]["tab_cor"]) > t]
        print("| %d | %s | %s | %s | %s | %s | %s | %s | %s |" % (t + 1, col("tab_mana", 1, ""), col("tab_mana", 2, ""), col("tab_mana", 3, ""), col("tab_mana", 4, ""), col("tab_mana", 5, ""), col("tab_mana", 6, ""),
              col("tab_cmd", 4, ""), ("%.1f (%d-%d)" % (st.mean(cor), min(cor), max(cor))) if cor else "n/d"))
    I = {n: impacto(base, n) for n in rod}
    print("\nImpacto de carta: cartas na tabela completa por rodada:", {n: len(v) for n, v in I.items()})
    if len(I) >= 2:
        nomes = sorted(set.intersection(*[set(v) for v in I.values()]))
        ks = list(I)
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                print("  Spearman do impacto entre %s e %s (%d cartas em comum): %.2f" % (ks[i], ks[j], len(nomes), spearman([I[ks[i]][n][0] for n in nomes], [I[ks[j]][n][0] for n in nomes])))
        sinal = {n: [I[k][n][0] for k in ks] for n in nomes}
        print("  cartas cujo impacto troca de sinal entre as %d rodadas: %d de %d" % (len(ks), sum(1 for v in sinal.values() if max(v) > 0 > min(v)), len(nomes)))
        print("  amplitude media (max-min) do impacto entre as rodadas: %.1f pontos; banda +- tipica de uma rodada: %.1f pontos" % (
            st.mean(max(v) - min(v) for v in sinal.values()), st.mean(I[ks[0]][n][1] for n in nomes)))
        for n in ("Cityscape Leveler", "Triplicate Titan", "Warstorm Surge", "Portal to Phyrexia", "Steel Seraph", "Sol Ring", "Arcane Signet", "Mind Stone", "Fellwar Stone"):
            if n in sinal:
                print("  %-26s %s" % (n, sinal[n]))
