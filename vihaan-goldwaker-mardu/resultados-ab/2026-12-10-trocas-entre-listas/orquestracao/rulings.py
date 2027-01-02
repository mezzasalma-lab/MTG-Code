"""Baixa as rulings (rulings_uri) das cartas citadas na avaliacao de trocas. Uso: python3 -I rulings.py <saida.json> "Nome 1" "Nome 2" ..."""
import json, sys, time, urllib.parse, urllib.request
out = {}
HDR = {"User-Agent": "mtg-deck-research/1.0", "Accept": "application/json"}
def get(u):
    for i in range(4):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=HDR), timeout=40))
        except Exception as e:
            err = e; time.sleep(1.5 * (i + 1))
    raise err
for n in sys.argv[2:]:
    c = get("https://api.scryfall.com/cards/named?exact=" + urllib.parse.quote(n))
    r = get(c["rulings_uri"])
    out[n] = {"name": c["name"], "oracle_id": c["oracle_id"], "rulings": [(x["published_at"], x["comment"]) for x in r["data"]]}
    time.sleep(0.12)
json.dump(out, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for n, v in out.items():
    print(f"\n## {v['name']} ({len(v['rulings'])} rulings)")
    for d, t in v["rulings"]: print(f"  [{d}] {t}")
