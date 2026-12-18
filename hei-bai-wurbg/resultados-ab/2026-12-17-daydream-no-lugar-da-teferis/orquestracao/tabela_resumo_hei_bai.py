"""Tabela-resumo COMPACTA do A/B do Hei Bai (Daydream no lugar da Teferi's Protection, 2026-12-17; adaptada da de 2026-12-16), GERADA SO' de `../resumos/ab_hb_N<N>_s<seed0>_<chaves>.json` (que e' funcao so' dos brutos; ver `resumo_ab_hei_bai.py`).
Uso: python3 -I tabela_resumo_hei_bai.py [N seed0 chaves] > ../resumos/tabela_resumo_hei_bai_N<N>.md   (padrao: 10000 7100000 depois)
Por modo e por corte: (1) VALOR DO CORTE = (corte -> corpo generico do mesmo tipo/custo) - BASE; (2) candidatas ordenadas pelo SALDO contra a BASE (= quantos dos 19 indicadores LIMITADOS ficam
significativamente acima menos quantos significativamente abaixo; indicadores correlacionados, entao o saldo e' um RESUMO de leitura, nao um teste), com as colunas mais legiveis; (3) o mesmo contra o
CONTROLE (valor do TEXTO da candidata). `*` = |dif| > IC95%. pp = pontos percentuais; Shrines T8 = Shrines em campo no fim do T8 (teto 12)."""
import json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
N = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
SEED0 = int(sys.argv[2]) if len(sys.argv) > 2 else 7100000
CHAVES = sys.argv[3] if len(sys.argv) > 3 else "depois"
j = json.load(open(os.path.join(AQUI, "..", "resumos", f"ab_hb_N{N}_s{SEED0}_{CHAVES}.json")))
CORTES = {"aura_shards": "Aura Shards", "displacer_kitten": "Displacer Kitten", "seedborn_muse": "Seedborn Muse", "teferi_s_protection": "Teferi's Protection"}
CONTROLES = ("control_blank_instant", "control_blank_sorcery")
CAMPOS = [("commander_cast_turn__ate_T3", "Hei Bai ≤T3", 100), ("sh4_T6", "Shrines≥4 T6", 100), ("shc_T8", "Shrines T8", 1), ("tok10_T7", "fichas≥10 T7", 100), ("draw9_T7", "compra≥9 T7", 100),
          ("tdw40_T7", "dano≥40 T7", 100), ("tdw40_T8", "dano≥40 T8", 100), ("tdw120_T8", "dano≥120 T8", 100)]
SINAL = {"commander_cast_turn__nunca": -1}


def cel(d, k, esc):
    if d is None or k not in d:
        return "n/d"
    m, ic = d[k]
    return f"{m * esc:+.2f} ±{ic * esc:.2f}{'*' if ic > 0 and abs(m) > ic else ''}"


def saldo(d):
    pos = sum(1 for k, (m, ic) in d.items() if ic > 0 and abs(m) > ic and m * SINAL.get(k, 1) > 0)
    neg = sum(1 for k, (m, ic) in d.items() if ic > 0 and abs(m) > ic and m * SINAL.get(k, 1) < 0)
    return pos - neg, pos, neg


print(f"Tabela-resumo do A/B do Hei Bai (N={N}, sementes +{SEED0}, chaves `{CHAVES}`). pp para probabilidades; `*` = |dif| > IC95%; saldo = (indicadores significativamente melhores) − (significativamente piores) de {len(next(iter(next(iter(j.values())).values())))} indicadores limitados.\n")
for modo in ("padrao", "resiliencia"):
    print(f"## Modo {modo}\n")
    for corte, nome in CORTES.items():
        if not any(k.startswith(corte) for k in j[modo]):
            continue
        print(f"### {modo}: corte = {nome}\n")
        vc = j[modo].get(f"{corte}__valor_do_corte")
        if vc:
            print(f"**Valor do corte** (corte -> corpo generico) − base: negativo = o texto de {nome} faz falta; saldo {saldo(vc)[0]:+d} ({saldo(vc)[1]}+/{saldo(vc)[2]}−)\n")
            print("| " + " | ".join(r for _, r, _ in CAMPOS) + " |")
            print("|" + "---|" * len(CAMPOS))
            print("| " + " | ".join(cel(vc, k, e) for k, _, e in CAMPOS) + " |\n")
        vs2 = j[modo].get(f"{corte}__control_blank_sorcery_vs_base")
        if vs2:
            print(f"**control_blank_sorcery − base** (o slot com feitiço sem texto: o Daydream sem o texto); saldo {saldo(vs2)[0]:+d} ({saldo(vs2)[1]}+/{saldo(vs2)[2]}−)\n")
            print("| " + " | ".join(r for _, r, _ in CAMPOS) + " |")
            print("|" + "---|" * len(CAMPOS))
            print("| " + " | ".join(cel(vs2, k, e) for k, _, e in CAMPOS) + " |\n")
        refs = [("base", f"candidata − BASE (positivo = melhor que manter {nome})")] + [(c, f"candidata − CONTROLE {c} (corpo generico no mesmo slot) = valor do TEXTO da candidata") for c in CONTROLES]
        for ref, rot in refs:
            bloco = j[modo].get(f"{corte}_vs_{ref}")
            if not bloco:
                continue
            print(f"**{rot}**\n")
            print("| candidata | saldo | " + " | ".join(r for _, r, _ in CAMPOS) + " |")
            print("|---|---|" + "---|" * len(CAMPOS))
            for v in sorted(bloco, key=lambda x: -saldo({k: tuple(t) for k, t in bloco[x].items()})[0]):
                d = {k: tuple(t) for k, t in bloco[v].items()}
                s, p, n = saldo(d)
                print(f"| {v.split('__', 1)[1]} | {s:+d} ({p}+/{n}−) | " + " | ".join(cel(d, k, e) for k, _, e in CAMPOS) + " |")
            print()
