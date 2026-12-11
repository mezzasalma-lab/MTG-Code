"""Resume OFFLINE do JSON derivado do Spellbook (spellbook_comparativo.json): combos, quase, tag, Game Changers, controles.
Uso: python3 -I resume_spellbook.py <spellbook_comparativo.json>"""
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
print("data:", d["data"], "| nomes resolvidos:", len(d["reconhece"]), "| nao reconhecidos:", d["nao_reconhecidos"])
for k in ("nossa", "olivia"):
    o = d[k]; e = o["estimate_bracket"]
    print(f"\n== {k}: combos={len(o['incluidos'])} quase={len(o['quase'])} tag={e['bracketTag']} GC={e['game_changers']} banidas={e['banidas']} "
          f"mass_land_denial={e['mass_land_denial']} extra_turn={e['extra_turn']} controle+={o['controle_positivo_apareceu']} controle-corte={o['controle_de_corte_sumiu']} nao_reconhecidos={o['n_nomes_nao_reconhecidos']}")
    for nome, v in o["incluidos"].items(): print("  combo:", v["bracketTag"], "|", nome, "->", "; ".join(v["produz"]))
mine = set(d["nossa"]["incluidos"]) | set()
# 'quase' da Olivia cuja peca que falta esta' na NOSSA lista (as 3 pecas do combo menos as que ela tem nao sao listadas no JSON; lista o nome)
print("\n'quase' da Olivia (", len(d["olivia"]["quase"]), "):")
for nome, v in d["olivia"]["quase"].items(): print("  ", v["bracketTag"], "|", nome, "->", "; ".join(v["produz"]))
