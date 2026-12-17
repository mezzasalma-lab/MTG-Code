"""Tabelas em Markdown do LEIAME, como funcao SO' de `resumos/resumo_compacto_N<N>.txt` (que por sua vez e' funcao so' dos brutos arquivados). Nenhum numero do LEIAME e' digitado a mao.
Uso:  python3 -I tabela_leiame.py <N>     -> grava `resumos/tabela_leiame_N<N>.md` e imprime.
Duas tabelas por modo: (1) a Sanctum em cada slot de terreno; (2) as quatro sensibilidades do slot do Baxter Building. `*` = |dif| > IC95% (sem correcao para multiplas comparacoes)."""
import os, re, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
ARQ = os.path.abspath(os.path.join(AQUI, ".."))
N = int(sys.argv[1])
txt = open(os.path.join(ARQ, "resumos", f"resumo_compacto_N{N}.txt"), encoding="utf-8").read().splitlines()
SLOTS = ["baxter", "great_hall", "starting_town", "exotic_orchard", "plaza", "flooded_grove", "leyline_immersion_3", "controle_command_to"]   # nomes cortados em 19 colunas, como no cabecalho
SENS = ["baxter__sem_behold", "baxter__sem_empower", "baxter__ilha_virada_sem_texto", "baxter__so_main2"]
ROTULO = {"baxter": "Baxter Building", "great_hall": "Great Hall of the Citadel", "starting_town": "Starting Town", "exotic_orchard": "Exotic Orchard", "plaza": "Plaza of Heroes",
          "flooded_grove": "Flooded Grove", "leyline_immersion_3": "Leyline Immersion (37º terreno)", "controle_command_to": "Command Tower (controle de corte)",
          "baxter__sem_behold": "sem behold", "baxter__sem_empower": "sem empower", "baxter__ilha_virada_sem_texto": "só ilha virada", "baxter__so_main2": "empower só na 2ª fase"}
MOSTRA = ["comandante ate T2", "comandante ate T3", "1o PW ate T4", "PWs no T4", "PWs no T6", "1o ultimate ate T8", "mana no T3", "mana no T4", "magias ate T4", "mesa limpa ate T8", "partida perdida (morreu/deck-out)", "Sanctum entrou em campo"]
out = []
i = 0
while i < len(txt):
    l = txt[i]
    if l.startswith("== modo "):
        modo = l.split()[2]
        cab = txt[i + 1]
        nomes = cab[44:].split()
        linhas = {}
        j = i + 2
        while j < len(txt) and txt[j].strip() and not txt[j].startswith("== "):
            r = txt[j]
            linhas[r[:34].strip()] = (r[35:43].strip(), r[44:].split())
            j += 1
        for titulo, quais in (("a Sanctum no lugar de cada carta", SLOTS), ("sensibilidades do slot do Baxter Building", SENS)):
            nn = f"{N:,}".replace(",", ".")
            out.append(f"**Modo {modo}, N = {nn} ({titulo}); diferença pareada variante − base; `*` = |dif| > IC95%**")
            out.append("")
            out.append("| indicador | base | " + " | ".join(ROTULO[q] for q in quais) + " |")
            out.append("|---|---|" + "---|" * len(quais))
            for ind in MOSTRA:
                if ind not in linhas:
                    continue
                base, cel = linhas[ind]
                vals = [cel[nomes.index(q[:19])] if q[:19] in nomes else "-" for q in quais]   # o cabecalho corta o nome em 19 caracteres
                out.append(f"| {ind} | {base} | " + " | ".join(vals) + " |")
            out.append("")
        i = j
    else:
        i += 1
s = "\n".join(out)
open(os.path.join(ARQ, "resumos", f"tabela_leiame_N{N}.md"), "w", encoding="utf-8").write(s + "\n")
print(s)
