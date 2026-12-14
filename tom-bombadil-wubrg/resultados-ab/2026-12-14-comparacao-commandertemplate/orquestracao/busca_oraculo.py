"""Busca no Scryfall (POST /cards/collection via curl) o oraculo das cartas passadas em `--nomes-json` que NAO estao no
`scryfall-cache/oracle-cache.json` e as grava no cache (Regras 14 e 15), no formato das entradas existentes.
Uso (da raiz do repositorio): python3 -I <este arquivo> <arquivo.json com lista de nomes> <saida-bruta.json>
Nomes nao encontrados sao listados (Regra #2 do CLAUDE.md: checar flavor_name antes de dizer que a carta nao existe)."""
import json, subprocess, sys, os, time
nomes = json.load(open(sys.argv[1], encoding="utf-8")); saida = sys.argv[2]
CACHE = "scryfall-cache/oracle-cache.json"
cache = json.load(open(CACHE, encoding="utf-8"))
front = lambda s: s.split(" // ")[0]
ja = {front(k) for k in cache}
alvo = [n for n in nomes if front(n) not in ja]
GC = {c["nome"] for c in json.load(open("game-changers/lista-vigente.json", encoding="utf-8"))["cartas"]}
FIELDS = ["cmc", "collector_number", "color_identity", "colors", "keywords", "legalities", "loyalty", "mana_cost", "name",
          "oracle_text", "power", "prices", "released_at", "scryfall_uri", "set", "toughness", "type_line"]
achadas, faltam, bruto = {}, [], []
for i in range(0, len(alvo), 70):
    lote = alvo[i:i + 70]
    corpo = json.dumps({"identifiers": [{"name": n} for n in lote]})
    r = subprocess.run(["curl", "-sS", "-m", "60", "-X", "POST", "-H", "Content-Type: application/json", "-H", "Accept: application/json", "-H", "User-Agent: mtg-code-cache/1.0",
                        "--data", corpo, "https://api.scryfall.com/cards/collection"], capture_output=True, text=True)
    j = json.loads(r.stdout); bruto.append(j)
    for c in j.get("data", []): achadas[c["name"]] = c
    faltam += [x["name"] for x in j.get("not_found", [])]
    time.sleep(0.2)
def entrada(c):
    e = {k: c.get(k) for k in FIELDS if k in c}
    if c.get("card_faces") and "oracle_text" not in c:
        fs = [{"name": f["name"], "mana_cost": f.get("mana_cost", ""), "type_line": f.get("type_line"), "oracle_text": f.get("oracle_text", ""), "power": f.get("power"), "toughness": f.get("toughness")} for f in c["card_faces"]]
        e["card_faces"] = fs
        e["oracle_text"] = "\n // \n".join(f"{f['name']} ({f['mana_cost']}): {f['oracle_text']}" for f in fs)
        e["type_line"] = c.get("type_line") or " // ".join(f["type_line"] for f in fs)
        e["mana_cost"] = c.get("mana_cost") or fs[0]["mana_cost"]
        e.setdefault("cmc", c.get("cmc"))
    e["game_changer"] = c["name"] in GC
    return e
novas = {}
for nome, c in achadas.items():
    assert not c.get("oracle_text") is None or c.get("card_faces"), nome
    novas[nome] = entrada(c)
n0 = len(cache); cache.update({k: v for k, v in novas.items() if k not in cache})
open(CACHE, "w", encoding="utf-8").write(json.dumps(cache, indent=2, ensure_ascii=False) + "\n")  # mesmo formato do arquivo existente (fetch_set.py)
json.dump({"pedidas": alvo, "achadas": sorted(achadas), "nao_encontradas": faltam, "resposta_bruta": bruto}, open(saida, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"pedidas={len(alvo)} achadas={len(achadas)} nao_encontradas={len(faltam)} cache {n0} -> {len(cache)}")
print("nao encontradas:", faltam)
