"""Compara os 6 arquivos padrao (N=10.000, sementes 3.000.000+i) gerados ANTES do conserto `CAST_LEAVES_ZONE_BEFORE_PAY` (em `dados/superado_pre_conserto_cast/`)
com os refeitos DEPOIS dele (em `dados/`). Mesma semente, mesma variante: so' o codigo do `cast_spell` mudou. Imprime, por variante, quantas partidas diferem em algum
campo numerico (exceto o contador novo `cast_pay_hand_mutations`) e quais campos. Saida em `../resumos/compara_pre_pos_conserto.txt`."""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import abgen as A
ARQ = os.path.abspath(os.path.join(AQUI, ".."))
VARS = ["base", "birds_of_paradise", "control_blank_artifact", "fellwar_stone", "ornithopter_of_paradise", "talisman_of_conviction"]
out = []
tot_n = 0
for v in VARS:
    nome = f"ab_toph_N10000_s3000000_padrao_{v}"
    ant = A.carregar_raw(os.path.join(ARQ, "dados", "superado_pre_conserto_cast", nome))[v]
    dep = A.carregar_raw(os.path.join(ARQ, "dados", nome))[v]
    assert len(ant) == len(dep) > 0, (v, len(ant), len(dep))
    dif = 0; campos = {}
    for (fa, na), (fd, nd) in zip(ant, dep):
        ks = (set(na) | set(nd)) - {"cast_pay_hand_mutations"}
        d = [k for k in ks if na.get(k, 0.0) != nd.get(k, 0.0)]
        if d:
            dif += 1
            for k in d: campos[k] = campos.get(k, 0) + 1
    mut_ant = sum(na.get("cast_pay_hand_mutations", 0.0) for _, na in ant); mut_dep = sum(nd.get("cast_pay_hand_mutations", 0.0) for _, nd in dep)
    out.append(f"{v:28s} N={len(ant)} partidas que diferem (fora cast_pay_hand_mutations)={dif} campos={dict(sorted(campos.items(), key=lambda x: -x[1])[:8])} "
               f"| cast_pay_hand_mutations antes={mut_ant:.0f} depois={mut_dep:.0f}")
    tot_n += len(ant)
out.append(f"total de partidas comparadas: {tot_n}")
open(os.path.join(ARQ, "resumos", "compara_pre_pos_conserto.txt"), "w").write("\n".join(out) + "\n")
print("\n".join(out))
