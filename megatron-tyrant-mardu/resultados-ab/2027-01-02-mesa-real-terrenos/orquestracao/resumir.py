#!/usr/bin/env python3
"""Agrega os brutos de `medir_terrenos.py` (json.xz) nas quantidades que o site (spellanalytics.com) mostra em "Mana and cards" e imprime Markdown.

Uso:  python3 -I resumir.py <bruto.json.xz> [<outro.json.xz> ...]      (varios = uma secao por arquivo, na ordem)
Intervalos: proporcao = Wilson 95%; media = 1,96 * dp / sqrt(n).
Definicoes do site (mesmas palavras do relatorio dele, arquivadas na Regra #8):
  MISSED A LAND DROP BY TURN 4 = algum turno ate o T4 sem terreno pra jogar; "0.96 missed by turn 6" = media de turnos sem terreno ate o T6
  STUCK ON TOO FEW LANDS       = sem terreno pra jogar em 2+ dos 5 primeiros turnos
  FLOODED                      = turno de 5 a 8 que terminou com 2+ terrenos na mao e 3+ mana sem uso
  MULLIGANS                    = partidas com mulligan (e mulligans por partida)
O simulador joga SEMPRE o terreno quando ha um na mao, entao `drop == 0` equivale a "nao havia terreno pra jogar".
"""
import json
import lzma
import math
import statistics as st
import sys


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"),) * 3
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return p, c - h, c + h


def pct(k, n):
    p, lo, hi = wilson(k, n)
    return "%.1f%% [%.1f; %.1f]" % (100 * p, 100 * lo, 100 * hi)


def media(xs):
    if not xs:
        return "n/d"
    m = st.mean(xs)
    e = 1.96 * (st.pstdev(xs) / math.sqrt(len(xs)) if len(xs) > 1 else 0)
    return "%.2f ±%.2f" % (m, e)


def secao(caminho):
    d = json.load(lzma.open(caminho, "rt"))
    J, T, N = d["jogos"], d["turnos"], d["N"]
    C = {c: i for i, c in enumerate(d["campos_turno"])}
    print("\n## %s | modo %s | N=%d | %d turnos | sementes %d.. | %s\n" % (d["variante"], d["modo"], N, T, d["seed_base"], caminho.split("/")[-1]))

    def lin(j, t):
        return j["turnos"][t - 1] if len(j["turnos"]) >= t else None

    k1 = sum(1 for j in J if j["mull"] >= 1)
    print("Mulligans: partidas com >=1 = %s; media por partida = %s; com >=2 = %s; com >=3 = %s" % (
        pct(k1, N), media([j["mull"] for j in J]), pct(sum(1 for j in J if j["mull"] >= 2), N), pct(sum(1 for j in J if j["mull"] >= 3), N)))
    print("Terrenos na mao de abertura (depois do mulligan): %s | rocks baratos (Sol Ring/Signet/Fellwar/Mind Stone) na abertura: %s" % (
        media([j["open_lands"] for j in J]), media([j["open_rocks"] for j in J])))
    print("Aberturas com 0-1 terreno: %s | 2 terrenos: %s | 3-4: %s | 5+: %s" % (
        pct(sum(1 for j in J if j["open_lands"] <= 1), N), pct(sum(1 for j in J if j["open_lands"] == 2), N),
        pct(sum(1 for j in J if 3 <= j["open_lands"] <= 4), N), pct(sum(1 for j in J if j["open_lands"] >= 5), N)))

    print("\n| Turno | jogos | terrenos em campo | terr. campo+mao | todos os terrenos ate aqui | terreno jogado no turno | mana disponivel (1a main) | mao no fim do turno | mao >=5 no fim | terrenos na mao no fim | comandante em campo | comandante ja conjurado |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for t in range(1, min(T, 10) + 1):
        ls = [(j, lin(j, t)) for j in J if lin(j, t)]
        n = len(ls)
        if not n:
            continue
        col = lambda c: [l[C[c]] for _, l in ls]
        todos = sum(1 for j, _ in ls if all(lin(j, u)[C["drop"]] for u in range(1, t + 1)))
        casted = sum(1 for j, _ in ls if j["cmd_cast"] is not None and j["cmd_cast"] <= t)
        print("| %d | %d | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            t, n, media(col("lands_bf")), media([a + b for a, b in zip(col("lands_bf"), col("lands_hand"))]), pct(todos, n),
            pct(sum(col("drop")), n), media(col("avail_tot")), media(col("hand")), pct(sum(1 for h in col("hand") if h >= 5), n),
            media(col("lands_hand")), pct(sum(col("cmd_in")), n), pct(casted, n)))

    comp = [j for j in J if len(j["turnos"]) >= 8]
    n = len(comp)
    falt4 = sum(1 for j in comp if any(not lin(j, t)[C["drop"]] for t in range(1, 5)))
    faltas6 = [sum(1 for t in range(1, 7) if not lin(j, t)[C["drop"]]) for j in comp]
    screw = sum(1 for j in comp if sum(1 for t in range(1, 6) if not lin(j, t)[C["drop"]]) >= 2)
    flood_so_terr = sum(1 for j in comp if any(lin(j, t)[C["lands_hand"]] >= 2 for t in range(5, 9)))
    flood = sum(1 for j in comp if any(lin(j, t)[C["lands_hand"]] >= 2 and max(0, lin(j, t)[C["avail_tot"]] - lin(j, t)[C["spent"]]) >= 3 for t in range(5, 9)))
    print("\nPartidas com >= 8 turnos jogados (base das metricas abaixo): %d de %d" % (n, N))
    print("Falta de terreno ate o T4 (>=1 turno sem terreno pra jogar): %s | turnos sem terreno ate o T6 (media): %s" % (pct(falt4, n), media(faltas6)))
    print("Land screw (sem terreno em 2+ dos 5 primeiros turnos): %s" % pct(screw, n))
    print("Flood (turno 5-8 com 2+ terrenos na mao): %s | com 3+ mana sem uso tambem (`mana_spent_this_turn` do simulador, ver LEIAME): %s" % (pct(flood_so_terr, n), pct(flood, n)))

    # --- a queixa do usuario: mao cheia + pouco terreno em campo + falta de mana
    print("\n### A queixa da mesa real: mao cheia, pouco terreno em campo, falta de mana")
    for t in (4, 5, 6, 7):
        ls = [lin(j, t) for j in comp]
        ls = [l for l in ls if l]
        nn = len(ls)
        low = {4: 3, 5: 4, 6: 4, 7: 5}[t]   # "pouco terreno" = no maximo (t-1)... ver abaixo
        a = sum(1 for l in ls if l[C["lands_bf"]] <= t - 2)                        # perdeu 2+ land drops
        b = sum(1 for l in ls if l[C["lands_bf"]] <= t - 2 and l[C["hand"]] >= 5)  # ... E mao >= 5 no fim do turno
        c = sum(1 for l in ls if l[C["hand"]] >= 5 and l[C["lands_hand"]] == 0)     # mao >= 5 e nenhum terreno nela
        e = sum(1 for l in ls if l[C["lands_bf"]] <= t - 2 and l[C["hand"]] >= 5 and l[C["lands_hand"]] == 0)
        print("- fim do T%d: perdeu 2+ land drops (terrenos em campo <= %d) = %s | E mao >= 5 = %s | mao >= 5 sem terreno nela = %s | as tres juntas = %s" % (
            t, t - 2, pct(a, nn), pct(b, nn), pct(c, nn), pct(e, nn)))
    print("\nTurno medio da 1a conjuracao do comandante (so' as que conjuraram): %s | nunca conjurado em %d turnos: %s" % (
        media([j["cmd_cast"] for j in J if j["cmd_cast"] is not None]), T, pct(sum(1 for j in J if j["cmd_cast"] is None), N)))


if __name__ == "__main__":
    for p in sys.argv[1:]:
        secao(p)
