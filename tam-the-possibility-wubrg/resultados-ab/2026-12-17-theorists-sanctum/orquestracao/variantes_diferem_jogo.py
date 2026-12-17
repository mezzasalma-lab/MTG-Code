"""Confere que as variantes de SENSIBILIDADE do A/B da Theorist's Sanctum (sem_behold, sem_empower, ilha_virada_sem_texto, so_main2) NAO sao vacuas: em quantas partidas cada uma difere,
em campo de JOGO, da variante `baxter` (a mesma troca, com todas as chaves ligadas). "Campo de jogo" = coluna numerica que nao comeca com `m_`, nao e' `len_m` e nao tem "sanctum" no nome
(as colunas da propria Sanctum so' existem nas variantes com ela, entao diferem trivialmente). Funcao so' dos brutos arquivados (`dados/ab_N<N>_s<seed0>_<modo>__<variante>.json.xz`).
Uso:  python3 -I variantes_diferem_jogo.py [N] [seed0]      (padrao: 2000 1000000). Sai com codigo 1 se algum par tiver 0 partidas diferentes (vacuo)."""
import json, lzma, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
DADOS = os.path.join(AQUI, "..", "dados")
N = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
S0 = int(sys.argv[2]) if len(sys.argv) > 2 else 1000000
SENS = ("baxter__sem_behold", "baxter__sem_empower", "baxter__ilha_virada_sem_texto", "baxter__so_main2")


def carrega(modo, v):
    p = os.path.join(DADOS, f"ab_N{N}_s{S0}_{modo}__{v}.json.xz")
    return json.load(lzma.open(p))["variantes"][v]["campos"]


vazio = False
for modo in ("padrao", "resiliencia", "playtester"):
    if not os.path.exists(os.path.join(DADOS, f"ab_N{N}_s{S0}_{modo}__baxter.json.xz")):
        print(f"== {modo}: sem bruto de N={N} (modo nao rodado nesse N)")
        continue
    ref = carrega(modo, "baxter")
    n = len(ref["m_sanctum_entered_tapped"])
    entrou = {i for i in range(n) if ref["m_sanctum_entered_tapped"][i] + ref["m_sanctum_entered_untapped"][i] > 0}
    cols_ref = [k for k in ref if not k.startswith("m_") and k != "len_m" and "sanctum" not in k]
    print(f"== {modo} (N={n}; a Sanctum entrou em campo em {len(entrou)} partidas = {100 * len(entrou) / n:.1f}%)")
    for v in SENS:
        o = carrega(modo, v)
        cols = [k for k in cols_ref if k in o]
        dif = {i for i in range(n) if any(ref[k][i] != o[k][i] for k in cols)}
        fora = len(dif - entrou)
        print(f"   {v:34s} difere de `baxter` em {len(dif):4d} partidas ({100 * len(dif) / n:5.1f}% do total; {100 * len(dif) / max(1, len(entrou)):5.1f}% das em que a Sanctum entrou); fora dessas: {fora}")
        if not dif:
            vazio = True
sys.exit(1 if vazio else 0)
