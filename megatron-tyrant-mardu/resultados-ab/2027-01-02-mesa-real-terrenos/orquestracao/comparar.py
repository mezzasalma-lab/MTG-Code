#!/usr/bin/env python3
"""Tabela simulador x site (spellanalytics.com) do Megatron, so' a partir dos BRUTOS arquivados (Regra #8: a tabela publicada e' funcao so' do bruto).

Uso (da raiz da pasta de resultados):  python3 -I orquestracao/comparar.py
 - site: `dados/site/m1..m3/*.xz` (descomprimidos numa pasta temporaria e lidos por `extrai_site.py`, as MESMAS regex do relatorio)
 - simulador: `dados/sim/sim_atual_{std,resil}.json.xz` (N=10.000, sementes 3.000.000+i)
Saida: Markdown em stdout.
"""
import importlib.util
import json
import lzma
import os
import statistics as st
import sys
import tempfile
import subprocess

AQUI = os.path.abspath(os.path.dirname(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, ".."))


def carrega_extrator():
    spec = importlib.util.spec_from_file_location("extrai_site", os.path.join(AQUI, "extrai_site.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def site_descomprimido(tmp):
    for k in ("m1", "m2", "m3"):
        os.makedirs(os.path.join(tmp, k))
        d = os.path.join(RAIZ, "dados", "site", k)
        for f in os.listdir(d):
            if f.endswith(".xz"):
                with lzma.open(os.path.join(d, f), "rb") as src, open(os.path.join(tmp, k, f[:-3]), "wb") as dst:
                    dst.write(src.read())
    return tmp


def sim(caminho):
    d = json.load(lzma.open(caminho, "rt"))
    J, C = d["jogos"], {c: i for i, c in enumerate(d["campos_turno"])}
    lin = lambda j, t: j["turnos"][t - 1]
    N = len(J)
    r = {}
    r["mull_pct"] = 100 * sum(1 for j in J if j["mull"] >= 1) / N
    r["mull_jogo"] = st.mean(j["mull"] for j in J)
    r["falta_T4"] = 100 * sum(1 for j in J if any(not lin(j, t)[C["drop"]] for t in range(1, 5))) / N
    r["faltas_T6"] = st.mean(sum(1 for t in range(1, 7) if not lin(j, t)[C["drop"]]) for j in J)
    r["screw"] = 100 * sum(1 for j in J if sum(1 for t in range(1, 6) if not lin(j, t)[C["drop"]]) >= 2) / N
    r["flood"] = 100 * sum(1 for j in J if any(lin(j, t)[C["lands_hand"]] >= 2 and max(0, lin(j, t)[C["avail_tot"]] - lin(j, t)[C["spent"]]) >= 3 for t in range(5, 9))) / N
    r["todos"] = [100 * sum(1 for j in J if all(lin(j, u)[C["drop"]] for u in range(1, t + 1))) / N for t in range(1, 9)]
    r["campo"] = [st.mean(lin(j, t)[C["lands_bf"]] for j in J) for t in range(1, 9)]
    r["campo_mao"] = [st.mean(lin(j, t)[C["lands_bf"]] + lin(j, t)[C["lands_hand"]] for j in J) for t in range(1, 9)]
    r["cmd"] = st.mean(j["cmd_cast"] for j in J if j["cmd_cast"] is not None)
    return r


def main():
    E = carrega_extrator()
    with tempfile.TemporaryDirectory() as tmp:
        site_descomprimido(tmp)
        S = {k: E.extrai(tmp, k) for k in ("m1", "m2", "m3")}
    media = lambda k: st.mean(S[r][k] for r in S if S[r].get(k) is not None)
    lo = lambda k: min(S[r][k] for r in S if S[r].get(k) is not None)
    hi = lambda k: max(S[r][k] for r in S if S[r].get(k) is not None)
    A, R = sim(os.path.join(RAIZ, "dados", "sim", "sim_atual_std.json.xz")), sim(os.path.join(RAIZ, "dados", "sim", "sim_atual_resil.json.xz"))
    f = lambda x, n=1: ("%." + str(n) + "f") % x
    print("| metrica | site (media das 3 rodadas de 500) [min-max] | simulador padrao (N=10.000) | simulador resiliencia |")
    print("|---|---|---|---|")
    print("| partidas com mulligan | %s%% [%s-%s] | %s%% | %s%% |" % (f(media("mull_pct"), 0), lo("mull_pct"), hi("mull_pct"), f(A["mull_pct"]), f(R["mull_pct"])))
    print("| mulligans por partida | %s [%s-%s] | %s | %s |" % (f(media("mull_por_jogo"), 2), lo("mull_por_jogo"), hi("mull_por_jogo"), f(A["mull_jogo"], 2), f(R["mull_jogo"], 2)))
    print("| falta de terreno ate o T4 | %s%% [%s-%s] | %s%% | %s%% |" % (f(media("falta_terreno_T4")), lo("falta_terreno_T4"), hi("falta_terreno_T4"), f(A["falta_T4"]), f(R["falta_T4"])))
    print("| turnos sem terreno ate o T6 (media) | %s [%s-%s] | %s | %s |" % (f(media("faltas_ate_T6"), 2), lo("faltas_ate_T6"), hi("faltas_ate_T6"), f(A["faltas_T6"], 2), f(R["faltas_T6"], 2)))
    print("| land screw (sem terreno em 2+ dos 5 primeiros turnos) | %s%% [%s-%s] | %s%% | %s%% |" % (f(media("land_screw")), lo("land_screw"), hi("land_screw"), f(A["screw"]), f(R["screw"])))
    print("| flood (T5-8: 2+ terrenos na mao e 3+ mana sem uso; a mana do simulador e' `mana_spent_this_turn`, definicao NAO identica) | %s%% [%s-%s] | %s%% | %s%% |" % (f(media("flood")), lo("flood"), hi("flood"), f(A["flood"]), f(R["flood"])))
    tab = {k: [[S[r]["tab_mana"][t] for r in S] for t in range(8)] for k in ("m",)}["m"]
    for t in (3, 4, 5, 6, 7, 8):
        xs = [row[3] for row in tab[t - 1]]
        print("| todos os terrenos jogados ate o T%d | %s%% [%s-%s] | %s%% | %s%% |" % (t, f(st.mean(xs)), min(xs), max(xs), f(A["todos"][t - 1]), f(R["todos"][t - 1])))
    for t in (3, 4, 5, 6, 7, 8):
        xs = [row[1] for row in tab[t - 1]]
        print("| terrenos em campo no fim do T%d | %s [%s-%s] | %s | %s |" % (t, f(st.mean(xs), 2), min(xs), max(xs), f(A["campo"][t - 1], 2), f(R["campo"][t - 1], 2)))
    for t in (4, 6, 8):
        xs = [row[2] for row in tab[t - 1]]
        print("| terrenos em campo + na mao no fim do T%d | %s [%s-%s] | %s | %s |" % (t, f(st.mean(xs), 2), min(xs), max(xs), f(A["campo_mao"][t - 1], 2), f(R["campo_mao"][t - 1], 2)))
    print("| 1a conjuracao do comandante (turno medio) | %s [%s-%s] (so' a face de 6 de mana) | %s | %s |" % (f(media("cmd_1a_conj_turno")), lo("cmd_1a_conj_turno"), hi("cmd_1a_conj_turno"), f(A["cmd"], 2), f(R["cmd"], 2)))
    print("\nCustos e estrutura que o SITE reporta (mesmos 3 lotes): custo medio das magias %s; cartas na mao no T7 (momento nao definido pelo site) %s [%s-%s]; magias conjuradas por turno %s; cor faltando ate o T5 em %s%% das partidas; terreno virado custou uma jogada em %s%% (%s-%s)." % (
        f(media("custo_medio"), 2), f(media("mao_T7")), lo("mao_T7"), hi("mao_T7"), f(media("magias_por_turno")), f(media("cor_faltando_T5"), 0), f(media("terreno_virado_custou"), 0), lo("terreno_virado_custou"), hi("terreno_virado_custou")))


if __name__ == "__main__":
    main()
