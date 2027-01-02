#!/usr/bin/env python3
"""Agrega os brutos de `comparar_site.py` (json.xz) nas quantidades que o site mostra e imprime uma tabela em Markdown.

Uso:  python3 -I resumir.py <bruto.json.xz> [<outro.json.xz> ...]      (varios = uma secao por arquivo, na ordem)
Intervalos: proporcao = Wilson 95%; media = 1,96 * dp / sqrt(n).
Todas as medias por turno sao sobre as partidas que AINDA RODAM naquele turno (a partida termina so' quando o Revel in Riches vence; o site tira do jogo
quem foi eliminado, o que este simulador nao modela).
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

    def lin(j, t):       # linha do turno t (1-based) ou None
        return j["turnos"][t - 1] if len(j["turnos"]) >= t else None

    # --- abertura, mulligan
    k1 = sum(1 for j in J if j["mull"] >= 1)
    print("Mulligans: partidas com >=1 = %s; media por partida = %s; com >=2 = %s" % (pct(k1, N), media([j["mull"] for j in J]), pct(sum(1 for j in J if j["mull"] >= 2), N)))
    print("Terrenos na mao de abertura (apos o mulligan): %s" % media([j["open_lands"] for j in J]))

    # --- por turno
    print("\n| Turno | jogos | terrenos em campo | terr. campo+mao | mana disponivel (total c/ Treasure) | mana disponivel (terreno+rocha) | mana gasta | terreno jogado no turno | todos os terrenos ate aqui | comandante em campo no fim do turno | comandante ja conjurado ate aqui | magias conjuradas no turno | cartas extra ate aqui |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for t in range(1, min(T, 8) + 1):
        ls = [(j, lin(j, t)) for j in J if lin(j, t)]
        n = len(ls)
        if not n:
            continue
        col = lambda c: [l[C[c]] for _, l in ls]
        todos = 0
        for j, _ in ls:
            if all(lin(j, u)[C["drop"]] for u in range(1, t + 1)):
                todos += 1
        casted = sum(1 for j, _ in ls if j["cmd_cast"] is not None and j["cmd_cast"] <= t)
        print("| %d | %d | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            t, n, media(col("lands_bf")), media([a + b for a, b in zip(col("lands_bf"), col("lands_hand"))]), media(col("avail_tot")), media(col("avail_lr")),
            media(col("spent")), pct(sum(col("drop")), n), pct(todos, n), pct(sum(col("cmd_in")), n), pct(casted, n), media(col("ncasts")), media(col("extra"))))

    # --- consistencia, land screw, flood, eficiencia (so' partidas com 8 turnos jogados, para nao tratar fim por Revel como 'sem falta')
    comp = [j for j in J if len(j["turnos"]) >= 8]
    print("\nPartidas que chegam ao T8 (base das metricas de consistencia): %d de %d (as outras terminaram por Revel in Riches)" % (len(comp), N))
    falt4 = sum(1 for j in comp if any(not lin(j, t)[C["drop"]] for t in range(1, 5)))
    screw = sum(1 for j in comp if sum(1 for t in range(1, 6) if not lin(j, t)[C["drop"]]) >= 2)
    flood = sum(1 for j in comp if any(lin(j, t)[C["lands_hand"]] >= 2 and max(0, lin(j, t)[C["avail_tot"]] - lin(j, t)[C["spent"]]) >= 3 for t in range(5, 9)))
    flood_lr = sum(1 for j in comp if any(lin(j, t)[C["lands_hand"]] >= 2 and max(0, lin(j, t)[C["avail_lr"]] - lin(j, t)[C["spent"]]) >= 3 for t in range(5, 9)))
    cons = sum(1 for j in comp if j["mull"] <= 1
               and sum(1 for t in range(1, 6) if not lin(j, t)[C["drop"]]) < 2
               and not any(lin(j, t)[C["lands_hand"]] >= 2 and max(0, lin(j, t)[C["avail_tot"]] - lin(j, t)[C["spent"]]) >= 3 for t in range(5, 9)))
    n = len(comp)
    print("Falta de terreno ate o T4 (>=1 turno sem terreno pra jogar): %s" % pct(falt4, n))
    print("Land screw (sem terreno em 2+ dos 5 primeiros turnos): %s" % pct(screw, n))
    print("Flood (turno 5-8 com 2+ terrenos na mao e 3+ mana sem uso; mana = total com Treasure): %s | mana = so' terreno+rocha: %s" % (pct(flood, n), pct(flood_lr, n)))
    print("Consistencia (mulligans<=1, sem screw, sem flood): %s" % pct(cons, n))
    # eficiencia: turnos 2-6
    ef_pool_n = ef_pool_d = ef_pool_d_lr = 0
    ef = []
    for j in comp:
        s = sum(lin(j, t)[C["spent"]] for t in range(2, 7))
        a = sum(lin(j, t)[C["avail_tot"]] for t in range(2, 7))
        alr = sum(lin(j, t)[C["avail_lr"]] for t in range(2, 7))
        ef_pool_n += s
        ef_pool_d += a
        ef_pool_d_lr += alr
        if a:
            ef.append(min(1.0, s / a))
    print("Eficiencia (mana gasta / disponivel nos turnos 2-6): razao das somas = %.1f%% (disponivel c/ Treasure) | %.1f%% (so' terreno+rocha, pode passar de 100%% por mana de gatilho) | media por partida (teto 100%%) = %s" % (
        100 * ef_pool_n / ef_pool_d, 100 * ef_pool_n / ef_pool_d_lr, media([100 * x for x in ef])))

    # --- respostas
    resp = [sum(lin(j, t)[C["respostas"]] for t in range(1, len(j["turnos"]) + 1)) for j in J]
    boros = [sum(lin(j, t)[C["boros"]] for t in range(1, len(j["turnos"]) + 1)) for j in J]
    print("\nRespostas conjuradas por partida (7 remocoes/wipes + Teferi's Protection; ate o fim da partida simulada): %s | remocao/wipe do proprio contador `removal_cast_total`: %s | Boros Charm a parte: %s" % (
        media(resp), media([j["removal_sim"] for j in J]), media(boros)))
    resp8 = [sum(lin(j, t)[C["respostas"]] for t in range(1, min(8, len(j["turnos"])) + 1)) for j in J]
    print("Respostas ate o T8: %s" % media(resp8))

    # --- Revel in Riches
    rv = [j["revel"] for j in J if j["revel"] is not None]
    print("\nRevel in Riches (10+ Treasures, vence no upkeep): %s ate o T%d; turno medio = %s; ate T8: %s; ate T10: %s" % (
        pct(len(rv), N), T, media(rv), pct(sum(1 for x in rv if x <= 8), N), pct(sum(1 for x in rv if x <= 10), N)))

    # --- DIAGNOSTICO DE COR (otimista: nao desconta fonte ja usada no turno por outra magia; MDFC Pathway = uniao W+B; Treasure = qualquer cor)
    print("\n### Diagnostico de cor (o simulador NAO exige cor; isto so' CONTA as conjuracoes em que a cor nao bateria)")
    tot_casts = 0
    ruins = {}
    for j in J:
        for nome, k in j["ruins_por_nome"].items():
            ruins[nome] = ruins.get(nome, 0) + k
    ncasts_all = sum(lin(j, t)[C["ncasts"]] for j in J for t in range(1, len(j["turnos"]) + 1))
    nruins_all = sum(ruins.values())
    print("Conjuracoes de magia (nao-terreno) no total: %d; com cor inviavel (piso, otimista): %d = %.2f%%" % (ncasts_all, nruins_all, 100 * nruins_all / ncasts_all))
    cmd_bad = sum(1 for j in J if j["cmd_cast_cor_ruim"] > 0)
    cmd_cast = sum(1 for j in J if j["cmd_cast"] is not None)
    print("Partidas em que o comandante foi conjurado (1a vez ou recasts) numa hora em que R+W+B nao estavam todos nas fontes desvirtuadas: %s das %d que o conjuraram" % (pct(cmd_bad, cmd_cast), cmd_cast))
    for t in (3, 4, 5, 6):
        ls = [lin(j, t) for j in J if lin(j, t)]
        n = len(ls)
        casted = sum(1 for j in J if lin(j, t) and j["cmd_cast"] is not None and j["cmd_cast"] <= t)
        # primeiro turno <= t em que (mana >= 3 e cor ok) = o comandante poderia ter sido conjurado COM cor (contrafactual sobre a mesma trajetoria)
        feasible = sum(1 for j in J if lin(j, t) and any(lin(j, u)[C["avail_tot"]] >= 3 and lin(j, u)[C["cmd_cor_ok"]] for u in range(1, t + 1)))
        print("Comandante ate o T%d: conjurado no simulador (cor ignorada) = %s | viavel COM cor e mana >= 3 na mesma trajetoria = %s" % (t, pct(casted, n), pct(feasible, n)))
    print("Conjuracoes com cor inviavel, por carta (as 12 maiores): " + "; ".join("%s %d" % (k, v) for k, v in sorted(ruins.items(), key=lambda kv: -kv[1])[:12]))
    # partidas com cor inviavel ate o T5 (analogo a 'mana base' do site, OTIMISTA)
    sem_ruim = sum(1 for j in J if not any(lin(j, t)[C["ncor_ruim"]] for t in range(1, min(5, len(j["turnos"])) + 1)))
    print("Partidas SEM nenhuma conjuracao de cor inviavel nos turnos 1-5 (analogo otimista da barra Mana base): %s" % pct(sem_ruim, N))


if __name__ == "__main__":
    for c in sys.argv[1:]:
        secao(c)
