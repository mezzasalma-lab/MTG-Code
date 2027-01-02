"""Resumo OFFLINE dos cenarios do Spellbook (trocas.json, uniao.json) contra as bases arquivadas (spellbook_comparativo.json).
Uso: python3 -I resumo_trocas.py <spellbook_comparativo.json> <trocas.json> [<uniao.json>]"""
import json, os, sys
base = json.load(open(sys.argv[1], encoding="utf-8"))
def linha(rot, r, b):
    inc, alm = set(r["incluidos"]), set(r["quase"])
    binc, balm = set(b["incluidos"]), set(b["quase"])
    e = r["estimate_bracket"]
    cur = lambda L: (str(L) if len(L) <= 4 else f"[{len(L)} cartas: {L[0]}, {L[1]}, ...]")
    s = (f"{rot:20s} base={r['base']:6s} +{cur(r['mais'])} -{cur(r['menos'])} cartas={r['n_cartas']} | combos={len(inc)} "
         f"(novos {sorted(inc - binc)} | sumiram {sorted(binc - inc)}) | quase={len(alm)} (novos {len(alm - balm)}, sumiram {len(balm - alm)}) | "
         f"tag={e['bracketTag']} GC={e['game_changers']} | ctrl+={r.get('controle_positivo_apareceu')} ctrl-corte={r.get('controle_de_corte_sumiu')}")
    return s, sorted(alm - balm), sorted(balm - alm)
for arq in sys.argv[2:]:
    d = json.load(open(arq, encoding="utf-8"))
    print(f"\n#### {os.path.basename(arq)} (data {d['data']}; nomes nao reconhecidos: {d['nao_reconhecidos']})")
    for rot, r in d["cenarios"].items():
        s, novos, perdidos = linha(rot, r, base["nossa" if r["base"] == "nossa" else "olivia"])
        print(s)
        if novos: print("      quase NOVOS:", novos[:6])
        if perdidos: print("      quase que SUMIRAM:", perdidos[:6])
