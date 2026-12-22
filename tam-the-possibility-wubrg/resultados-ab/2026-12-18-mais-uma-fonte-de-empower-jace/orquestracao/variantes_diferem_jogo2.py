"""Confere que as variantes de SENSIBILIDADE e de CONTROLE da rodada "mais uma fonte de Empower Jace" (Tam, 2026-12-18) NAO sao vacuas: em quantas partidas cada uma difere, em campo de JOGO, da variante-pai
(a mesma troca com todas as chaves ligadas; `<Cand>_S1__<sens>` -> pai `<Cand>_S1`) e da base. "Campo de jogo" = coluna numerica que nao comeca com `m_` e nao e' `len_m` (as colunas de uso `m_*` da
propria candidata so' existem/variam com ela, entao diferem trivialmente). Funcao so' dos brutos arquivados (`dados/ab_N<N>_s<seed0>_<modo>__<variante>.json.xz`). Le config.json (parte 1) e config2.json (parte 2).
Uso:  python3 -I variantes_diferem_jogo2.py [N] [seed0]      (padrao: 2000 1000000).
Regras de saida: uma sensibilidade que difere do pai em 0 partidas nos 3 modos e' VACUA (codigo de saida 1); uma que difere em 0 so' em ALGUM modo e' listada como `0 (esperado se a clausula so' atua no modo X)` e
conferida a mao no LEIAME. Cada candidata no slot tambem tem de diferir da base em > 0 partidas, e o corpo inerte tambem."""
import json, lzma, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
DADOS = os.path.join(AQUI, "..", "dados")
N = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
S0 = int(sys.argv[2]) if len(sys.argv) > 2 else 1000000
VARS = {}
for cfg in (("config5.json",) if N == 10000 else ("config.json", "config2.json", "config4.json")):          # config4 = 3a parte (Avatar, Cryomancer); config5 = lote N=10.000 das 5 finalistas
    if os.path.exists(os.path.join(AQUI, cfg)):
        VARS.update(json.load(open(os.path.join(AQUI, cfg)))["variantes"])
MODOS = ("padrao", "resiliencia", "playtester")


def caminho(modo, v):
    return os.path.join(DADOS, f"ab_N{N}_s{S0}_{modo}__{v}.json.xz")


def carrega(modo, v):
    return json.load(lzma.open(caminho(modo, v)))["variantes"][v]["campos"]


def difere(ref, o):
    cols = [k for k in ref if not k.startswith("m_") and k != "len_m" and k in o]
    n = len(ref[cols[0]])
    return sum(1 for i in range(n) if any(ref[k][i] != o[k][i] for k in cols)), n


sens = [v for v in VARS if "__" in v]
slots = [v for v in VARS if "__" not in v and v not in ("base",) and not v.startswith("inerte")]
inertes = [v for v in VARS if v.startswith("inerte")]
vazio = False
print(f"N={N}, sementes {S0}+i. Colunas de JOGO (sem m_*). 'pai' = a mesma troca com as chaves ligadas; 'base' = lista atual.")
print()
print("== SENSIBILIDADES: partidas que diferem do pai (por modo)")
for v in sens:
    pai = v.split("__")[0]
    linha = []
    todos0 = True
    lidos = 0
    for modo in MODOS:
        if not (os.path.exists(caminho(modo, v)) and os.path.exists(caminho(modo, pai))):
            linha.append(f"{modo}: sem bruto")
            continue
        lidos += 1
        d, n = difere(carrega(modo, pai), carrega(modo, v))
        linha.append(f"{modo}: {d:4d}/{n} ({100 * d / n:4.1f}%)")
        if d:
            todos0 = False
    todos0 = todos0 and lidos > 0
    if todos0:
        vazio = True
    print(f"   {v:46s} " + " | ".join(linha) + ("   <-- VACUA nos 3 modos" if todos0 else ""))
print()
print("== CANDIDATAS NOS SLOTS e CONTROLES: partidas que diferem da base")
for v in slots + inertes:
    linha = []
    todos0 = True
    lidos = 0
    for modo in MODOS:
        if not (os.path.exists(caminho(modo, v)) and os.path.exists(caminho(modo, "base"))):
            linha.append(f"{modo}: sem bruto")
            continue
        lidos += 1
        d, n = difere(carrega(modo, "base"), carrega(modo, v))
        linha.append(f"{modo}: {d:4d}/{n} ({100 * d / n:4.1f}%)")
        if d:
            todos0 = False
    todos0 = todos0 and lidos > 0
    if todos0:
        vazio = True
    print(f"   {v:46s} " + " | ".join(linha) + ("   <-- IGUAL A BASE nos 3 modos" if todos0 else ""))
sys.exit(1 if vazio else 0)
