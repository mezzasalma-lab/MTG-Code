"""Tabela-resumo do A/B da Prismatic Bridge (N=10.000), GERADA SO' do `../resumos/ab_pb_N10000_s1000000.json` (que e' funcao so' dos brutos).
Uso: python3 -I tabela_resumo_pb.py > ../resumos/tabela_resumo_pb.md
Colunas: diferenca pareada (candidata - Mana Drain = base) e (candidata - carta morta no mesmo slot = valor do TEXTO), em pontos percentuais (probabilidades) ou unidades por partida
(PW-turnos vivos, PWs vivos no fim), com IC95%; `*` = |dif| > IC95%. O sinal das candidatas esta' na RESILIENCIA (oponentes simulados): no modo padrao contramagica e protecao ficam inertes."""
import json, os
AQUI = os.path.dirname(os.path.abspath(__file__))
j = json.load(open(os.path.join(AQUI, "..", "resumos", "ab_pb_N10000_s1000000.json")))
CAMPOS = [("ult_ate_T8", "ult <=T8", 100), ("first_ult_turn__nunca", "nunca ult (T10)", 100), ("bridge_ate_T4", "Bridge <=T4", 100), ("bridge_ate_T6", "Bridge <=T6", 100),
          ("pw_turns_alive_total", "PW-turnos vivos", 1), ("pw_alive_end", "PWs vivos no fim", 1), ("died", "morreu", 100)]


def cel(d, k, esc):
    if d is None or k not in d:
        return "n/d"
    m, ic = d[k]
    return f"{m * esc:+.2f} ±{ic * esc:.2f}{'*' if abs(m) > ic else ''}"


for modo in ("resiliencia", "padrao"):
    print(f"### Modo {modo} (N=10.000, pareado; pp para probabilidades, unidades por partida para PW-turnos e PWs vivos; `*` = |dif| > IC95%)\n")
    for ref, rot in (("base", "Mana Drain (lista atual)"), ("control_dead_card", "carta morta no mesmo slot")):
        bloco = j[f"{modo}_vs_{ref}"]
        print(f"**candidata − {rot}**\n")
        print("| candidata | " + " | ".join(r for _, r, _ in CAMPOS) + " |")
        print("|---|" + "---|" * len(CAMPOS))
        ordem = sorted(bloco, key=lambda c: -bloco[c]["ult_ate_T8"][0])
        for c in ordem:
            print(f"| {c} | " + " | ".join(cel(bloco[c], k, esc) for k, _, esc in CAMPOS) + " |")
        print()
