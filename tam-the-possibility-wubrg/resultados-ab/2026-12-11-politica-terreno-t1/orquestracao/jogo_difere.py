"""Fracao de partidas em que cada variante difere do `antes` (snapshot a62dc75) em algum campo de JOGO, contra a fracao "qualquer campo".
Existe porque a linha "partidas com resultado IDENTICO ao da base" das tabelas do A/B (`driver.py sum`, impressao digital do resultado inteiro) SUPERESTIMA a diferenca de jogo: o dicionario `m` ganha uma chave nova
(`len_m` muda) e os contadores `m_tapped_land_first_plays` / `m_tapped_land_skipped_for_play` / `m_commander_land_overrides` sobem quando a politica so' CONTA uma decisao que ja' coincidia com a antiga.
Aqui "campo de jogo" = qualquer campo numerico comum ao `antes` e `a variante` que NAO comece com `m_` e nao seja `len_m` (permanentes, vida, biblioteca, lealdades, mao, `next_uid`...).
Funcao so' dos brutos arquivados (dados/raw_ab_*.json.xz).  Uso:  python3 -I jogo_difere.py      (de qualquer pasta)"""
import os, sys, glob
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A

pares = 0
for arq in sorted(glob.glob(os.path.join(AQUI, "..", "dados", "raw_ab_*.json.xz"))):
    base = arq[:-len(".json.xz")]
    res = A.carregar_raw(base)
    n = len(res["antes"])
    print(f"== {os.path.basename(base)}  (N={n})")
    print("   %-18s %26s %26s" % ("variante", "difere em campo de JOGO", "difere em QUALQUER campo"))
    for v in res:
        if v == "antes":
            continue
        dj = dq = 0
        for (fa, x), (fb, y) in zip(res["antes"], res[v]):
            comuns = set(x) & set(y)
            dj += any(x[c] != y[c] for c in comuns if not c.startswith("m_") and c != "len_m")
            dq += any(x[c] != y[c] for c in comuns)
            pares += 1
        print("   %-18s %14d (%5.1f%%) %14d (%5.1f%%)" % (v, dj, 100 * dj / n, dq, 100 * dq / n))
    print()
print("pares (antes, variante) comparados:", pares)
sys.exit(0 if pares > 0 else 1)
