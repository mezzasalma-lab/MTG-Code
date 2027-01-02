"""Oraculo e rulings ao vivo (Scryfall) da Anguished Unmaking e da Requisition Raid, gravados crus em `dados/oraculo_rulings_ao_vivo.json` (Regra #8; Regra #3: rulings lidos antes de codar).
Consulta a API ao vivo: nao se reproduz offline; por isso o bruto esta arquivado. Uso: python3 -I oraculo_ao_vivo.py <saida.json>"""
import json
import sys
import time
import urllib.parse
import urllib.request

H = {"User-Agent": "mtg-deck-research/1.0", "Accept": "application/json"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=30) as r:
        return json.load(r)


out = {"consultado_em": time.strftime("%Y-%m-%d", time.gmtime()), "cartas": {}}
for nome in ("Anguished Unmaking", "Requisition Raid"):
    c = get("https://api.scryfall.com/cards/named?exact=" + urllib.parse.quote(nome))
    time.sleep(0.15)
    r = get(c["rulings_uri"])
    out["cartas"][nome] = {k: c.get(k) for k in ("name", "oracle_id", "mana_cost", "cmc", "type_line", "oracle_text", "color_identity", "legalities", "rulings_uri")}
    out["cartas"][nome]["rulings"] = [[e["published_at"], e["comment"]] for e in r["data"]]
    time.sleep(0.15)
json.dump(out, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for n, c in out["cartas"].items():
    print(n, c["mana_cost"], "|", c["oracle_text"].replace("\n", " / "), "|", len(c["rulings"]), "rulings")
