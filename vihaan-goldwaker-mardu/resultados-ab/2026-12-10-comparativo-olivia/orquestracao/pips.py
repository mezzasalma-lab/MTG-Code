import collections, json, re, sys
RAIZ, OLI = sys.argv[1], sys.argv[2]
cache = json.load(open(f"{RAIZ}/scryfall-cache/oracle-cache.json", encoding="utf-8"))
CM = "Vihaan, Goldwaker"
nossa = collections.Counter()
for l in open(f"{RAIZ}/vihaan-goldwaker-mardu/lista.md", encoding="utf-8"):
    m = re.match(r"(\d+) (.+?)\s*$", l)
    if m and m.group(2) != CM: nossa[m.group(2)] += int(m.group(1))
oli = collections.Counter({c["nome"]: c["main"] for c in json.load(open(OLI, encoding="utf-8")) if not c["cmdr"]})
def front(e): return (e["type_line"] or "").split(" // ")[0]
def custo_frente(e):
    mc = e["mana_cost"] or ""
    return mc.split(" // ")[0] if " // " in mc else mc
for nome, deck in (("NOSSA", nossa), ("OLIVIA", oli)):
    pips = collections.Counter(); cartas = collections.Counter(); duplos = collections.defaultdict(list)
    for n, q in deck.items():
        e = cache[n]
        if "Land" in front(e): continue
        mc = custo_frente(e) or (e.get("card_faces") or [{}])[0].get("mana_cost", "")
        for c in "RWB":
            k = mc.count("{" + c + "}")
            if k: cartas[c] += q; pips[c] += k * q
            if k >= 2: duplos[c].append(n)
    print(f"== {nome}: cartas que pedem cada cor {dict(cartas)} | pips {dict(pips)}")
    for c in "RWB": print(f"   {c}{c} ou mais: {len(duplos[c])} -> {duplos[c]}")
