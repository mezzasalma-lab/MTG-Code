"""Tabela-resumo do A/B do Ur-Dragon (N=10.000), GERADA SO' do `../resumos/ab_ur_N10000_s3000000.json` (que e' funcao so' dos brutos). Uso: python3 -I tabela_resumo_ur.py > ../resumos/tabela_resumo_ur.md
Colunas: diferenca pareada (candidata - Ancient Tomb) e (candidata - Wastes, o controle incolor), em pontos percentuais, com IC95%; `*` = |dif| > IC95%."""
import json, os
AQUI = os.path.dirname(os.path.abspath(__file__))
j = json.load(open(os.path.join(AQUI, "..", "resumos", "ab_ur_N10000_s3000000.json")))
CAMPOS = [("commander_cast_turn__ate_T5", "cmd <=T5"), ("commander_cast_turn__ate_T6", "cmd <=T6"), ("color_screw_turns", "turnos s/ cor"), ("first_color_screw_turn__nunca", "nunca faltou cor"), ("lethal_proxy_turn__ate_T6", "letal <=T6")]


def f(d, k):
    if k not in d["dif"]:
        return "n/d"
    m, ic = d["dif"][k]
    return f"{m * 100:+.2f} ±{ic * 100:.2f}{'*' if abs(m) > ic else ''}" if k != "color_screw_turns" else f"{m:+.3f} ±{ic:.3f}{'*' if abs(m) > ic else ''}"


def g(d, k):
    m, ic = d[k] if k in d else (None, None)
    return "n/d"


for modo in ("padrao", "resiliencia"):
    print(f"### Modo {modo} (N=10.000, sementes 3000000..3009999). Pontos percentuais; `turnos s/ cor` em turnos por partida.\n")
    print("| candidata | " + " | ".join(f"{r} vs Tomb" for _, r in CAMPOS) + " | " + " | ".join(f"{r} vs Wastes" for _, r in CAMPOS) + " |")
    print("|---|" + "---|" * (2 * len(CAMPOS)))
    ordem = sorted(j[modo], key=lambda c: -j[modo][c]["dif"]["commander_cast_turn__ate_T5"][0])
    for c in ordem:
        a = j[modo][c]
        b = j[modo + "_vs_wastes"].get(c)
        col_a = [f(a, k) for k, _ in CAMPOS]
        if b is None:
            col_b = ["controle"] * len(CAMPOS)
        else:
            col_b = []
            for k, _ in CAMPOS:
                if k in b:
                    m, ic = b[k]
                    col_b.append((f"{m:+.3f} ±{ic:.3f}" if k == "color_screw_turns" else f"{m * 100:+.2f} ±{ic * 100:.2f}") + ("*" if abs(m) > ic else ""))
                else:
                    col_b.append("n/d")
        print(f"| {c} | " + " | ".join(col_a) + " | " + " | ".join(col_b) + " |")
    print()
