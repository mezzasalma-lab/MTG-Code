"""Saldo de indicadores por slot e modo: quantos dos 11 indicadores da tabela do LEIAME a Sanctum MELHORA e quantos PIORA com significancia (|dif| > IC95%, sem correcao para multiplas comparacoes).
Funcao SO' das tabelas `resumos/tabela_leiame_N<N>.md` (que sao funcao so' dos brutos). Sentido: todo indicador e' "maior = melhor", exceto `partida perdida (morreu/deck-out)` (menor = melhor).
A linha `Sanctum entrou em campo` nao e' indicador (e' uso). Tambem grava `resumos/tabela_chave_N<N>.md`: so' os 5 indicadores-chave (comandante ate T2 e T3, 1o PW ate T4, PWs no T6, mesa limpa ate T8) por slot, para a leitura de MAGNITUDE (a contagem de asteriscos cresce com o N
e nao separa um efeito de 0,2 ponto de um de 1,2 ponto). Uso:  python3 -I saldo_indicadores.py   -> grava `resumos/saldo_indicadores.txt` e `resumos/tabela_chave_N<N>.md` e imprime o 1o."""
import os, re
AQUI = os.path.dirname(os.path.abspath(__file__))
ARQ = os.path.abspath(os.path.join(AQUI, ".."))
MENOR_MELHOR = {"partida perdida (morreu/deck-out)"}
CHAVE = ["comandante ate T2", "comandante ate T3", "1o PW ate T4", "PWs no T6", "mesa limpa ate T8"]
saida = []
chave = {}
for N in (2000, 10000):
    p = os.path.join(ARQ, "resumos", f"tabela_leiame_N{N}.md")
    if not os.path.exists(p):
        continue
    L = open(p, encoding="utf-8").read().splitlines()
    i = 0
    while i < len(L):
        if L[i].startswith("**Modo ") and "no lugar de cada carta" in L[i]:
            modo = L[i].split()[1].rstrip(",")
            cab = [c.strip() for c in L[i + 2].strip("|").split("|")]
            cols = cab[2:]
            melhora = [0] * len(cols); piora = [0] * len(cols); nind = 0
            j = i + 4
            while j < len(L) and L[j].startswith("|"):
                cel = [c.strip() for c in L[j].strip("|").split("|")]
                ind = cel[0]
                if ind != "Sanctum entrou em campo":
                    nind += 1
                    for k, c in enumerate(cel[2:]):
                        if c.endswith("*"):
                            v = float(re.match(r"([+-]\d+\.\d+)", c).group(1))
                            bom = (v < 0) if ind in MENOR_MELHOR else (v > 0)
                            if bom: melhora[k] += 1
                            else: piora[k] += 1
                j += 1
            if N == 10000:
                t = [f"**Modo {modo}, N = 10.000: diferença pareada (variante − base) nos 5 indicadores-chave; `*` = |dif| > IC95%**", "",
                     "| a Sanctum no lugar de | " + " | ".join(CHAVE) + " |", "|---|" + "---|" * len(CHAVE)]
                k0 = i + 4
                linhas = {}
                while k0 < len(L) and L[k0].startswith("|"):
                    cel = [c.strip() for c in L[k0].strip("|").split("|")]
                    linhas[cel[0]] = cel
                    k0 += 1
                t.append("| (base: valor absoluto) | " + " | ".join(linhas[x][1] for x in CHAVE) + " |")
                for k, c in enumerate(cols):
                    t.append(f"| {c} | " + " | ".join(linhas[x][2 + k] for x in CHAVE) + " |")
                chave[modo] = t
            saida.append(f"== modo {modo}, N={N} ({nind} indicadores; significativo = |dif| > IC95%, sem correcao para multiplas comparacoes)")
            saida.append(f"{'slot (a Sanctum no lugar de ...)':44s} {'melhora':>8s} {'piora':>6s} {'saldo':>6s}")
            for c, m, pi in zip(cols, melhora, piora):
                saida.append(f"{c:44s} {m:8d} {pi:6d} {m - pi:+6d}")
            saida.append("")
            i = j
        else:
            i += 1
s = "\n".join(saida)
open(os.path.join(ARQ, "resumos", "saldo_indicadores.txt"), "w", encoding="utf-8").write(s + "\n")
if chave:
    open(os.path.join(ARQ, "resumos", "tabela_chave_N10000.md"), "w", encoding="utf-8").write("\n\n".join("\n".join(t) for t in chave.values()) + "\n")
print(s)
