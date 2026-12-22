"""Tabela em markdown (a do `goldfish-log.md`) a partir SO' dos brutos `dados/raw_ab_10000*.json.xz`. Uso: python3 -I tabela_log.py > ../resumos/tabela_log.md"""
import os
import statistics as st
import sys

sys.argv = ["unm_ab.py", "10000"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unm_ab as A
from raw_io import carregar_raw

LINHAS = [("so' a Raid custando 2 (correcao de custo no simulador)", "base_raid2", "base"),
          ("**Unmaking no lugar da Raid, convencao do arquivo (main), cor conferida**, Raid custo real", "unm_main_cor", "base_raid2_cor"),
          ("**Unmaking como instantanea (so' mana de terreno/rocha que sobra), cor conferida**, Raid custo real", "unm_held_cor", "base_raid2_cor"),
          ("referencia: Raid sai e entra carta morta", "blank_raid", "base"),
          ("**controle** cortar Sol Ring", "ctrl_sol_ring", "base"),
          ("**controle** cortar Arcane Signet", "ctrl_signet", "base")]
COLS = (("win8", "win<=T8 (pp)", 100), ("cmd3", "cmd<=T3 (pp)", 100), ("cmd4", "cmd<=T4 (pp)", 100), ("treas", "Treasures", 1), ("combat", "combate", 1), ("drain", "drain", 1), ("life", "vida final", 1), ("removal", "remocoes", 1))
for modo, arq in (("padrao", "raw_ab_10000"), ("resiliencia", "raw_ab_10000_resiliencia")):
    bruto = carregar_raw(os.path.join(A.C.HERE, "dados", arq))
    res = {k: A.vec(v) for k, v in bruto.items()}
    print("**Modo %s, N=10.000 (sementes 3.000.000+i, 8 turnos), diferenca pareada (variante − base) com IC95%%:**\n" % modo)
    print("| troca (variante − base) | " + " | ".join(c[1] for c in COLS) + " |")
    print("|---|" + "---|" * len(COLS))
    for rot, nome, base in LINHAS:
        cel = []
        for k, _, f in COLS:
            m, h = A.ci(res[base][k], res[nome][k])
            cel.append("%+.2f ±%.2f" % (f * m, f * h))
        print("| %s (`%s` − `%s`) | %s |" % (rot, nome, base, " | ".join(cel)))
    n = len(bruto["base"])
    print("\nDisponibilidade (% das partidas em que a carta ja' foi conjurada ate' o fim do turno):\n")
    print("| carta/politica | " + " | ".join("<=T%d" % t for t in range(3, 9)) + " |")
    print("|---|" + "---|" * 6)
    for rot, nome, chave in (("Requisition Raid (custo real 2, cor)", "base_raid2_cor", "raid_t"), ("Anguished Unmaking, main (cor)", "unm_main_cor", "unm_t"), ("Anguished Unmaking, instantanea (cor)", "unm_held_cor", "unm_t")):
        print("| %s | " % rot + " | ".join("%.1f%%" % (100 * sum(1 for r in bruto[nome] if 0 < r[chave] <= t) / n) for t in range(3, 9)) + " |")
    print()
