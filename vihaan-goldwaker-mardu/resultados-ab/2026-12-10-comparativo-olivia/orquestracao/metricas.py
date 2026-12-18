"""Metricas estruturais das duas listas (nossa x Olivia), lidas do scryfall-cache/oracle-cache.json (oraculo ao vivo, ja' salvo) e das listas.
Tudo por script; as heuristicas por regex sao declaradas e as listas que elas produzem sao impressas para conferencia a mao.
Uso: python3 -I metricas.py <raiz do repo> <olivia_cartas.json>"""
import collections, json, re, sys
RAIZ, OLI = sys.argv[1], sys.argv[2]
cache = json.load(open(f"{RAIZ}/scryfall-cache/oracle-cache.json", encoding="utf-8"))
CM = "Vihaan, Goldwaker"
BAS = {"Plains", "Island", "Swamp", "Mountain", "Forest"}
nossa = collections.Counter()
for l in open(f"{RAIZ}/vihaan-goldwaker-mardu/lista.md", encoding="utf-8"):
    m = re.match(r"(\d+) (.+?)\s*$", l)
    if m and m.group(2) != CM: nossa[m.group(2)] += int(m.group(1))
oli = collections.Counter({c["nome"]: c["main"] for c in json.load(open(OLI, encoding="utf-8")) if not c["cmdr"]})
assert sum(nossa.values()) == 99 and sum(oli.values()) == 99

def front(e): return (e["type_line"] or "").split(" // ")[0]
def eh_terreno(n): return "Land" in front(cache[n])
def texto(n): return cache[n]["oracle_text"] or ""

# fontes de cor: heuristica declarada. Terreno produz R/W/B se (a) tipo basico/subtipo, (b) "Add ... {X}" no texto, (c) "any color", (d) busca (fetch) por subtipo
SUBT = {"Mountain": "R", "Plains": "W", "Swamp": "B"}
def cores(n):
    e = cache[n]; t = texto(n); tl = front(e); out = set()
    for s, c in SUBT.items():
        if s in tl: out.add(c)
    for m in re.finditer(r"\{T\}[^.\n]*?:\s*Add ([^.\n]*)", t):
        seg = m.group(1)
        out |= {c for c in "RWB" if "{" + c + "}" in seg}
        if "any color" in seg: out |= set("RWB")
    if re.search(r"Add one mana of any color", t): out |= set("RWB")
    if n in ("Arid Mesa",): out |= {"R", "W"}           # fetch (Mountain/Plains): conta como fonte dos dois por busca
    if n in ("Marsh Flats",): out |= {"W", "B"}         # fetch (Plains/Swamp)
    return out

def analisa(nome, deck):
    print(f"\n######## {nome}")
    terr = {n: q for n, q in deck.items() if eh_terreno(n)}
    nonl = {n: q for n, q in deck.items() if not eh_terreno(n)}
    nbas = sum(q for n, q in terr.items() if n in BAS)
    print(f"terrenos: {sum(terr.values())} (basicos {nbas}; nao-basicos {sum(terr.values()) - nbas}) | nao-terrenos: {sum(nonl.values())}")
    src = collections.Counter()
    for n, q in terr.items():
        for c in cores(n): src[c] += q
    print("fontes de cor (heuristica; fetches contam nas 2 cores):", {c: src[c] for c in "RWB"})
    incol = [n for n in terr if not cores(n)]
    print("terrenos SEM cor R/W/B (conferir):", incol)
    # tipos (face da frente)
    tipos = collections.Counter()
    for n, q in nonl.items():
        tl = front(cache[n])
        for t in ("Creature", "Planeswalker", "Artifact", "Enchantment", "Instant", "Sorcery"):
            if t in tl: tipos[t] += q; break
    print("nao-terrenos por tipo principal:", dict(tipos))
    mv = [(cache[n]["cmc"], q) for n, q in nonl.items()]
    tot = sum(q for _, q in mv)
    print(f"MV medio dos nao-terrenos: {sum(c*q for c,q in mv)/tot:.2f}")
    h = collections.Counter()
    for c, q in mv: h["6+" if c >= 6 else int(c)] += q
    print("curva (MV: qtd):", {k: h[k] for k in sorted(h, key=lambda x: 99 if x == "6+" else x)})
    # Treasure: cria (regex) e multiplica/duplica
    cria = sorted(n for n in nonl if re.search(r"[Cc]reate[^.]*Treasure|Treasure tokens? (?:equal|for each)|create a number of Treasure", texto(n)) or n in ("Academy Manufactor", "Xorn"))
    print(f"cartas que CRIAM Treasure (regex + Academy/Xorn que duplicam): {len(cria)}: {cria}")
    # outlaws por type_line (Assassin, Mercenary, Pirate, Rogue, Warlock) + changeling
    OUT = ("Assassin", "Mercenary", "Pirate", "Rogue", "Warlock")
    outl = sorted(n for n in nonl if "Creature" in front(cache[n]) and any(o in front(cache[n]) for o in OUT))
    chg = sorted(n for n in nonl if "hangeling" in texto(n) or "every creature type" in texto(n))
    ass = sorted(n for n in nonl if "Creature" in front(cache[n]) and "Assassin" in front(cache[n]))
    print(f"criaturas outlaw por type_line (+Vihaan, que e' Warlock): {len(outl)}: {outl}")
    print(f"criaturas Assassin por type_line: {len(ass)}: {ass}")
    print(f"changeling/'every creature type' no texto: {chg}")
    cri = [n for n in nonl if "Creature" in front(cache[n])]
    print(f"total de criaturas (face da frente): {len(cri)} | lendarias: {sum(1 for n in nonl if 'Legendary' in front(cache[n]))}")
    # ramp: rochas / fontes de mana nao-terreno
    ramp = sorted(n for n in nonl if re.search(r"\{T\}[^.\n]*: Add|Add \{C\}\{C\}|Add \{[WUBRG]\}\{[WUBRG]\}", texto(n)) and "Artifact" in front(cache[n]))
    print("rochas/artefatos de mana:", ramp)
    return dict(terr=terr, nonl=nonl)

a = analisa("NOSSA", nossa); b = analisa("OLIVIA", oli)
