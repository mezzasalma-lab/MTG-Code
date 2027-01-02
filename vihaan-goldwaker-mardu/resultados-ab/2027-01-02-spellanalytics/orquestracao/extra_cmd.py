#!/usr/bin/env python3
"""Turno medio da 1a conjuracao do comandante no simulador (cor ignorada) e no contrafactual com cor (1o turno com mana >= 3 E R+W+B nas fontes, avaliado no inicio da fase principal,
sobre a MESMA trajetoria; e' um PISO: nao conta rocha/ramp conjurada no proprio turno antes do comandante). Compara com o site (first cast on turn X, 4 rodadas com relatorio).
Uso: python3 -I extra_cmd.py <sim_*.json.xz> ..."""
import json, lzma, statistics as st, sys
for p in sys.argv[1:]:
    d = json.load(lzma.open(p, "rt")); C = {c: i for i, c in enumerate(d["campos_turno"])}
    sim, cf, nunca = [], [], 0
    for j in d["jogos"]:
        if j["cmd_cast"] is not None: sim.append(j["cmd_cast"])
        t = next((l[C["t"]] for l in j["turnos"] if l[C["avail_tot"]] >= 3 and l[C["cmd_cor_ok"]]), None)
        if t is None: nunca += 1
        else: cf.append(t)
    print("%s | %s: 1a conjuracao (cor ignorada) = %.2f turnos (n=%d); 1o turno viavel COM cor e mana>=3 = %.2f (n=%d; %d partidas nunca, ate o T%d)" % (
        d["variante"], d["modo"], st.mean(sim), len(sim), st.mean(cf), len(cf), nunca, d["turnos"]))
