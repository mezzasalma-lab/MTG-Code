"""Baixa os RULINGS (Scryfall `rulings_uri`) das cartas de protecao/contramagica do Hei Bai (Regra #3 do CLAUDE.md: ler a ruling ANTES de implementar a resposta de protecao no modo de resiliencia).
Saida: `../dados/rulings_protecao.json` e `../resumos/rulings_protecao.md`. Uso: python3 -I rulings_protecao.py"""
import json, os, sys, time, urllib.parse
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from scry import _curl
NOMES = ["Heroic Intervention", "An Offer You Can't Refuse", "Arcane Denial", "Dovin's Veto", "Swan Song", "Ephemerate"]
out, md = {}, []
for n in NOMES:
    c = _curl(["https://api.scryfall.com/cards/named?exact=" + urllib.parse.quote(n)])
    r = _curl([c["rulings_uri"]])["data"]
    out[n] = {"oracle_text": c.get("oracle_text"), "mana_cost": c.get("mana_cost"), "type_line": c.get("type_line"), "rulings": [{"data": x["published_at"], "fonte": x["source"], "texto": x["comment"]} for x in r]}
    md.append(f"## {n} {c.get('mana_cost')} ({len(r)} rulings)\n\nOraculo (Scryfall ao vivo): {c.get('oracle_text')}\n")
    md += [f"- {x['published_at']}: {x['comment']}" for x in r] or ["- (nenhum ruling)"]
    md.append("")
    time.sleep(0.15)
json.dump(out, open(os.path.join(AQUI, "..", "dados", "rulings_protecao.json"), "w"), ensure_ascii=False, indent=1)
open(os.path.join(AQUI, "..", "resumos", "rulings_protecao.md"), "w").write("\n".join(md) + "\n")
print({k: len(v["rulings"]) for k, v in out.items()})
