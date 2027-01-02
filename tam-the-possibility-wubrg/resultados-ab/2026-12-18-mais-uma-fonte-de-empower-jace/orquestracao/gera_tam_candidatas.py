"""Gera `tam-the-possibility-wubrg/tam_candidatas.json` da rodada "mais uma fonte de Empower Jace" (2026-12-18).
Fonte: `scryfall-cache/oracle-cache.json` (Regra 14), mesmos campos de `tam_cartas.json`. O simulador carrega este arquivo SO' para entradas que NAO estao em `tam_cartas.json`
(`_DATA.setdefault`). Mantem a Theorist's Sanctum da rodada anterior (as chaves dela continuam resolvendo) e acrescenta as candidatas reais e UM corpo sintetico de controle.
O corpo sintetico "Controle inerte (harness)" NAO e' carta do jogo e NAO entra no cache de oraculo: encantamento incolor de custo generico 99 (nunca conjuravel), usado so' para medir
o valor de um slot (a carta que sai e' trocada por um corpo morto na mao). Uso: python3 gera_tam_candidatas.py [caminho_de_saida]  (de qualquer pasta; sem argumento grava no repositorio).
Rodada de 2026-12-18, 2a metade: acrescenta 8 fontes extras de Empower Jace (Mindseeker Oculus, Theorist's Proxy, Tam's Resistance, Vraska's Final Mercy, Rewrite Regrets, Fatehold Charm,
Arcane Amphisbaena, Keeper of the Quiet Hour); Avatar of Burgeoning Echoes, Way of the Cryomancer e Countersculpt ficam no arquivo mas o simulador NAO implementa o texto delas (nao medidas)."""
import json, os, sys
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
cache = json.load(open(os.path.join(R, "scryfall-cache", "oracle-cache.json"), encoding="utf-8"))
NOMES = ["Theorist's Sanctum", "Way of the Mentor", "Protege's Awakening", "Jace's Machinations", "Jace, Reality Sculptor", "Avatar of Burgeoning Echoes", "Way of the Cryomancer", "Countersculpt",
         "Mindseeker Oculus", "Theorist's Proxy", "Tam's Resistance", "Vraska's Final Mercy", "Rewrite Regrets", "Fatehold Charm", "Arcane Amphisbaena", "Keeper of the Quiet Hour"]
CAMPOS = ("mana_cost", "cmc", "type_line", "power", "toughness", "loyalty", "oracle_text", "colors", "color_identity")
out = {}
for n in NOMES:
    v = cache[n]
    assert v.get("oracle_text"), n
    out[n] = {k: v.get(k) for k in CAMPOS}
out["Controle inerte (harness)"] = {"mana_cost": "{99}", "cmc": 99.0, "type_line": "Enchantment", "power": None, "toughness": None, "loyalty": None, "oracle_text": "", "colors": [], "color_identity": []}
SAIDA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, "tam-the-possibility-wubrg", "tam_candidatas.json")
json.dump(out, open(SAIDA, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
print(len(out), "candidatas gravadas:", ", ".join(out))
