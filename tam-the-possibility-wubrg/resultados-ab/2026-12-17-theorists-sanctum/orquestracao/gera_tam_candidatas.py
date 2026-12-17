"""Gera `tam-the-possibility-wubrg/tam_candidatas.json`: recorte do oraculo das cartas CANDIDATAS (fora da lista) que o simulador do Tam precisa conhecer para uma variante de A/B.
Fonte: `scryfall-cache/oracle-cache.json` (Regra 14), mesmos campos de `tam_cartas.json`. O simulador carrega este arquivo SO' para entradas que NAO estao em `tam_cartas.json`
(`_DATA.setdefault`), entao a lista atual e o `CARD_DB` das 100 cartas ficam intactos. Uso: python3 gera_tam_candidatas.py  (de qualquer pasta)."""
import json, os, sys
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
cache = json.load(open(os.path.join(R, "scryfall-cache", "oracle-cache.json"), encoding="utf-8"))
NOMES = ["Theorist's Sanctum"]
out = {}
for n in NOMES:
    v = cache[n]
    assert v.get("oracle_text"), n
    out[n] = {k: v.get(k) for k in ("mana_cost", "cmc", "type_line", "power", "toughness", "loyalty", "oracle_text", "colors", "color_identity")}
json.dump(out, open(os.path.join(R, "tam-the-possibility-wubrg", "tam_candidatas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
print(len(out), "candidatas gravadas:", ", ".join(out))
