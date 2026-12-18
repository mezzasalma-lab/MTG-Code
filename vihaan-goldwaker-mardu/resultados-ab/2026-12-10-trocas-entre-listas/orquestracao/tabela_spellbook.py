"""Gera a tabela markdown 'antes/depois' do Spellbook a partir dos JSON derivados (offline).
Uso: python3 -I tabela_spellbook.py <spellbook_comparativo.json> <trocas.json> <trocas2.json> > tabela_spellbook.md"""
import json, sys
base = json.load(open(sys.argv[1], encoding="utf-8"))
rows = []
for arq in sys.argv[2:]:
    d = json.load(open(arq, encoding="utf-8"))
    for rot, r in d["cenarios"].items():
        b = base["nossa" if r["base"] == "nossa" else "olivia"]
        inc = set(r["incluidos"]); binc = set(b["incluidos"]); alm = set(r["quase"]); balm = set(b["quase"]); e = r["estimate_bracket"]
        cur = lambda L: (", ".join(L) if len(L) <= 4 else f"{len(L)} cartas")
        nov = "; ".join(sorted(inc - binc)); per = "; ".join(sorted(binc - inc))
        cel = (("NOVO: " + nov) if nov else "") + ((" — " if nov and per else "") + ("PERDEU: " + per) if per else "")
        rows.append((rot, r["base"], cur(r["mais"]) or "—", cur(r["menos"]) or "—", f"{len(binc)} → {len(inc)}", cel or "nenhum",
                     f"{len(balm)} → {len(alm)} (+{len(alm - balm)} / −{len(balm - alm)})", ", ".join(e["game_changers"]) or "nenhum",
                     "sim" if r.get("controle_positivo_apareceu") else "NÃO", "sim" if r.get("controle_de_corte_sumiu") else "NÃO"))
out = ["| cenário | lista | entra | sai | combos | combo | \"quase\" | Game Changers | ctrl + | ctrl corte |", "|---|---|---|---|---|---|---|---|---|---|"]
out += ["| " + " | ".join(r) + " |" for r in rows]
print("\n".join(out))
