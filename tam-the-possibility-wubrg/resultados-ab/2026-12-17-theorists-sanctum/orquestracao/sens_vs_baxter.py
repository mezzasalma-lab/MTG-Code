"""Quanto cada variante de SENSIBILIDADE (sem_behold, sem_empower, ilha_virada_sem_texto, so_main2) se afasta do `baxter` completo, em cada indicador da tabela do LEIAME.
Funcao SO' de `resumos/tabela_leiame_N10000.md` (que e' funcao so' dos brutos). Cada celula da tabela e' a diferenca pareada contra a BASE; aqui a diferenca e' entre duas dessas celulas
(sensibilidade - baxter). NAO tem IC proprio: a diferenca DIRETA pareada sensibilidade x baxter nao foi calculada dos brutos. Uso:  python3 -I sens_vs_baxter.py  -> grava `resumos/sensibilidades_vs_baxter_N10000.txt`."""
import os, re
AQUI = os.path.dirname(os.path.abspath(__file__))
ARQ = os.path.abspath(os.path.join(AQUI, ".."))
L = open(os.path.join(ARQ, "resumos", "tabela_leiame_N10000.md"), encoding="utf-8").read().splitlines()


def num(c):
    m = re.match(r"([+-]\d+\.\d+)", c.strip())
    return float(m.group(1)) if m else None


blocos = {}
i = 0
while i < len(L):
    if L[i].startswith("**Modo"):
        t = L[i]
        hdr = [c.strip() for c in L[i + 2].strip("|").split("|")]
        rows = []
        j = i + 4
        while j < len(L) and L[j].startswith("|"):
            rows.append([c.strip() for c in L[j].strip("|").split("|")])
            j += 1
        blocos[t] = (hdr, rows)
        i = j
    else:
        i += 1
out = ["Afastamento de cada sensibilidade em relacao ao `baxter` completo, N = 10.000: |(sens - base) - (baxter - base)| por indicador; maximo sobre as 4 sensibilidades (e as 4 em ordem: sem_behold, sem_empower, ilha_virada_sem_texto, so_main2).",
       "Taxas em pontos percentuais; contagens por partida. SEM IC proprio (a diferenca direta sensibilidade x baxter nao foi calculada dos brutos)."]
for modo in ("padrao", "resiliencia"):
    pri = [v for k, v in blocos.items() if f"Modo {modo}" in k and "no lugar" in k][0]
    sen = [v for k, v in blocos.items() if f"Modo {modo}" in k and "sensibilidades" in k][0]
    colb = pri[0].index("Baxter Building")
    out += ["", f"== modo {modo}"]
    for r_s in sen[1]:
        ind = r_s[0]
        r_p = [x for x in pri[1] if x[0] == ind]
        if not r_p or ind.startswith("Sanctum"):
            continue
        b = num(r_p[0][colb])
        v = [round(abs(num(c) - b), 3) for c in r_s[2:]]
        out.append(f"  {ind:36s} max {max(v):.3f}   {v}")
s = "\n".join(out) + "\n"
open(os.path.join(ARQ, "resumos", "sensibilidades_vs_baxter_N10000.txt"), "w", encoding="utf-8").write(s)
print(s)
