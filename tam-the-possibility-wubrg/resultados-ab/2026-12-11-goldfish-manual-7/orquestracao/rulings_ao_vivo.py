"""Rulings (Scryfall, ao vivo) das cartas do goldfish manual #7 do Tam, gravadas CRUAS em dados/rulings_ao_vivo.json (Regra #3: ler as rulings ANTES de concluir; Regra #8).
Consulta a API: nao se reproduz offline, por isso o bruto fica arquivado. Uso: python3 -I rulings_ao_vivo.py <saida.json>"""
import json, sys, time, urllib.parse, urllib.request
H = {"User-Agent": "mtg-deck-research/1.0", "Accept": "application/json"}
def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=30) as r:
        return json.load(r)
NOMES = ["Tam, the Possibility", "Garruk Wildspeaker", "Tamiyo, Field Researcher", "Saheeli, Sublime Artificer",
         "Chandra, Legacy of Fire", "Way of the Wildspeaker", "Way of the Pyromancer", "Oath of Teferi",
         "Chromatic Orrery", "Bloom Tender", "Mossfire Valley", "Fellwar Stone", "Undergrowth Stadium",
         "Boseiju, Who Endures", "Staff of Compleation", "Archivist of Oghma", "Spara's Headquarters", "Zagoth Triome"]
out = {"consultado_em": time.strftime("%Y-%m-%d", time.gmtime()), "cartas": {}}
for n in NOMES:
    c = get("https://api.scryfall.com/cards/named?exact=" + urllib.parse.quote(n)); time.sleep(0.12)
    r = get(c["rulings_uri"]); time.sleep(0.12)
    out["cartas"][n] = {"oracle_id": c["oracle_id"], "oracle_text": c.get("oracle_text"),
                        "rulings": [[e["published_at"], e["comment"]] for e in r["data"]]}
json.dump(out, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for n, v in out["cartas"].items(): print(f"{n}: {len(v['rulings'])} rulings")
