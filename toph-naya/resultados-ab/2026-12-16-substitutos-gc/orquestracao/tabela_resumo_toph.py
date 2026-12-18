"""Tabela-resumo do A/B do Toph (N=10.000), GERADA SO' do `../resumos/ab_toph_N10000_s3000000.json` (que e' funcao so' dos brutos).
Uso: python3 -I tabela_resumo_toph.py > ../resumos/tabela_resumo_toph.md
Colunas: diferenca pareada (candidata - Mox Opal = base) e (candidata - artefato de {2} sem habilidade no mesmo slot = valor do TEXTO), em pontos percentuais (probabilidades) ou
unidades por partida (mana permanente), com IC95%; `*` = |dif| > IC95%. Metricas LIMITADAS por partida (indicadores 0/1 e mana com teto 30)."""
import json, os
AQUI = os.path.dirname(os.path.abspath(__file__))
j = json.load(open(os.path.join(AQUI, "..", "resumos", "ab_toph_N10000_s3000000.json")))
CAMPOS = [("commander_cast_turn__ate_T3", "Toph <=T3", 100), ("commander_cast_turn__ate_T4", "Toph <=T4", 100), ("commander_cast_turn__ate_T5", "Toph <=T5", 100),
          ("perm_mana_T4", "mana perm. T4", 1), ("first_finisher_turn__ate_T6", "finalizador <=T6", 100), ("lethal_turn__nunca", "letal nunca (T8)", 100),
          ("td40_T8", "dano mesa>=40 T8", 100), ("td120_T8", "dano mesa>=120 T8", 100)]


def cel(d, k, esc):
    if d is None or k not in d:
        return "n/d"
    m, ic = d[k]
    return f"{m * esc:+.2f} ±{ic * esc:.2f}{'*' if abs(m) > ic else ''}"


for modo in ("padrao", "resiliencia"):
    print(f"### Modo {modo} (N=10.000, pareado; pp para probabilidades, unidades por partida para mana permanente; `*` = |dif| > IC95%)\n")
    for ref, rot in (("base", "Mox Opal (lista atual)"), ("control_blank_artifact", "artefato de {2} sem habilidade no mesmo slot")):
        bloco = j[f"{modo}_vs_{ref}"]
        print(f"**candidata − {rot}**\n")
        print("| candidata | " + " | ".join(r for _, r, _ in CAMPOS) + " |")
        print("|---|" + "---|" * len(CAMPOS))
        ordem = sorted(bloco, key=lambda c: -bloco[c]["commander_cast_turn__ate_T4"][0])
        for c in ordem:
            print(f"| {c} | " + " | ".join(cel(bloco[c], k, esc) for k, _, esc in CAMPOS) + " |")
        print()
