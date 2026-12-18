# Triagem por regex do oraculo (heuristica; lista nomes para leitura a mao). Uso: python3 -I categorias.py RAIZ OLIVIA_JSON
import collections, json, re, sys
RAIZ, OLI = sys.argv[1], sys.argv[2]
cache = json.load(open(f"{RAIZ}/scryfall-cache/oracle-cache.json", encoding="utf-8"))
CM = "Vihaan, Goldwaker"
nossa = collections.Counter()
for l in open(f"{RAIZ}/vihaan-goldwaker-mardu/lista.md", encoding="utf-8"):
    m = re.match(r"(\d+) (.+?)\s*$", l)
    if m and m.group(2) != CM: nossa[m.group(2)] += int(m.group(1))
oli = collections.Counter({c["nome"]: c["main"] for c in json.load(open(OLI, encoding="utf-8")) if not c["cmdr"]})
def nl(n): return "Land" not in (cache[n]["type_line"] or "").split(" // ")[0]
CAT = {
 "compra/impulse": r"\bdraw (a|two|three|that many|X)\b|\bdraws? a card\b|draw a card for|exile the top (card|\w+ cards) of your library\. (until|you may)|look at the top|reveal the top|hideaway",
 "remocao direcionada": r"(destroy|exile) target (?!land)|deals? (X|\d+|that much) damage to (any target|target (creature|planeswalker))|return target .* to (its owner's|their owner's) hand",
 "varredura de mesa": r"destroy all|deals? \d+ damage to each creature|each player (chooses|sacrifices)|sacrifices the rest",
 "recursao (cemiterio)": r"return (target|up to|X|that many|any number)[^.]*from your graveyard|from your graveyard to (the battlefield|your hand)|cast [^.]*from your graveyard|flashback|escape",
 "protecao": r"hexproof|indestructible|protection from|phase out|can't be countered|counter target",
 "tutor": r"search your library for",
}
for nome, deck in (("NOSSA", nossa), ("OLIVIA", oli)):
    print(f"\n######## {nome}")
    for k, rx in CAT.items():
        ach = sorted(n for n in deck if nl(n) and re.search(rx, cache[n]["oracle_text"] or "", re.I))
        print(f"{k}: {len(ach)} -> {ach}")
