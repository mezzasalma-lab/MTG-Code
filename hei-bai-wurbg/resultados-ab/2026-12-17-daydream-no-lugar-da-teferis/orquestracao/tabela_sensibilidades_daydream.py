"""Tabela UNICA de sensibilidades do A/B 'Teferi's Protection -> Daydream' (Hei Bai, 2026-12-17), GERADA SO' de `../resumos/ab_hb_N10000_s7100000_<chaves>.json` (funcao so' dos brutos).
Uso: python3 -I tabela_sensibilidades_daydream.py > ../resumos/tabela_sensibilidades_daydream_N10000.md
Linhas = conjuntos de chaves (o `depois` e' a lista atual do motor; as outras desligam UMA chave de motor ou trocam a POLITICA DE MANA DE PROTECAO, que e' escolha MINHA);
colunas = (1) valor do TEXTO da Teferi's = (Teferi's -> corpo generico instantaneo) - base [positivo = o corte MELHORA o deck], (2) Daydream - base [a troca pedida], (3) Daydream - corpo generico feitico
[o valor do TEXTO do Daydream no slot]. `*` = |dif| > IC95%. Saldo = indicadores limitados significativamente melhores menos significativamente piores (19 indicadores; correlacionados: resumo de leitura, nao teste)."""
import json, os
AQUI = os.path.dirname(os.path.abspath(__file__))
N, S = 10000, 7100000
ORDEM = ["depois", "motor_1216", "prot_off", "prot_leftover", "prot_free", "blink_always", "blink_off", "sem_pass2", "sem_cmd_etb", "sem_new_object_sick", "sem_target_at_cast", "sem_x_no_tokens", "sem_rebound_kitten"]
SINAL = {"commander_cast_turn__nunca": -1}
COLS = [("sh4_T6", "Shrines≥4 T6", 100), ("tok10_T7", "fichas≥10 T7", 100), ("draw9_T7", "compra≥9 T7", 100), ("tdw40_T8", "dano≥40 T8", 100), ("tdw120_T8", "dano≥120 T8", 100)]


def saldo(d):
    pos = sum(1 for k, (m, ic) in d.items() if ic > 0 and abs(m) > ic and m * SINAL.get(k, 1) > 0)
    neg = sum(1 for k, (m, ic) in d.items() if ic > 0 and abs(m) > ic and m * SINAL.get(k, 1) < 0)
    return pos - neg, pos, neg


def cel(d, k, esc=100):
    if d is None or k not in d:
        return "n/d"
    m, ic = d[k]
    return f"{m * esc:+.2f}{'*' if ic > 0 and abs(m) > ic else ''}"


print(f"# Sensibilidades do A/B Teferi's Protection -> Daydream (Hei Bai, N={N}, sementes +{S}, pareado)\n")
print("Cada linha e' um conjunto de chaves do motor/politica. `depois` = lista atual do motor; `motor_1216` = o motor como estava em 2026-12-16 (antes das 7 chaves novas); `prot_*` = politica de mana de protecao "
      "(escolha MINHA: `off` nao reserva mana pra protecao, `leftover` so' usa a sobra, `free` so' protecao gratis); `blink_*` e `sem_*` = uma chave de motor por vez.\n")
for modo in ("padrao", "resiliencia"):
    print(f"## Modo {modo}\n")
    print("| chaves | corte (Teferi's -> corpo) − base: saldo | Daydream − base: saldo | " + " | ".join(r + " (pp)" for _, r, _ in COLS) + " | Daydream − corpo feitiço: saldo |")
    print("|---|---|---|" + "---|" * len(COLS) + "---|")
    for c in ORDEM:
        p = os.path.join(AQUI, "..", "resumos", f"ab_hb_N{N}_s{S}_{c}.json")
        if not os.path.exists(p):
            print(f"| {c} | arquivo ausente |")
            continue
        j = json.load(open(p))[modo]
        vc = {k: tuple(v) for k, v in j["teferi_s_protection__valor_do_corte"].items()}
        vb = {k: tuple(v) for k, v in j["teferi_s_protection_vs_base"]["teferi_s_protection__daydream"].items()}
        vs = {k: tuple(v) for k, v in j["teferi_s_protection_vs_control_blank_sorcery"]["teferi_s_protection__daydream"].items()}
        a, b, d = saldo(vc), saldo(vb), saldo(vs)
        print(f"| {c} | {a[0]:+d} ({a[1]}+/{a[2]}−) | {b[0]:+d} ({b[1]}+/{b[2]}−) | " + " | ".join(cel(vb, k, e) for k, _, e in COLS) + f" | {d[0]:+d} ({d[1]}+/{d[2]}−) |")
    print()
