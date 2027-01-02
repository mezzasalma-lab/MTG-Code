"""Enumera POR SCRIPT (oraculo ao vivo do `scryfall-cache/oracle-cache.json`, nunca de memoria; Regra #4 adendo item 4) quem satisfaz as condicoes da Theorist's Sanctum no deck do Tam (2026-12-17):
(a) "behold a Jace": cartas Jace (subtipo Jace) na lista e quem cria a FICHA de Jace (texto "Jace" / "empower Jace" no oraculo);
(b) tipo "Island": terrenos da lista com o subtipo Island (alvos de busca da fetch, tipo para a Misty Rainforest) e a alcance de cada fetch com e sem a Sanctum;
(c) planeswalkers e tipos de planeswalker (X da Tam) com e sem o tipo Jace; (d) terrenos que entram virados (sempre/condicional) na lista e em cada troca; (e) fontes de cor por cor (fixas, excluindo condicionais) antes e depois de cada troca;
(f) cartas da lista cujo oraculo cita "Island", "empower", "behold", "Jace", "proliferate" (leitura a mao dos acertos). Uso: python3 enumera_condicoes_sanctum.py <raiz do repo>"""
import json, re, sys, collections, os
R = sys.argv[1]
C = json.load(open(os.path.join(R, "scryfall-cache/oracle-cache.json"), encoding="utf-8"))
lista = open(os.path.join(R, "tam-the-possibility-wubrg/lista.md"), encoding="utf-8").read()
deck, sec = [], None
for l in lista.splitlines():
    if l.startswith("#"):
        sec = l.lstrip("# ").strip().lower(); continue
    m = re.match(r"^(\d+)\s+(.+)$", l)
    if m and sec and not sec.startswith("sideboard") and not sec.startswith("comandante"):
        deck += [m.group(2).strip()] * int(m.group(1))
assert len(deck) == 99, len(deck)
SANC = "Theorist's Sanctum"
card = lambda n: C[n]
tl = lambda n: card(n).get("type_line", "")
txt = lambda n: (card(n).get("oracle_text") or "")
print(f"cartas do deck: {len(deck)} | no cache: {sum(1 for n in deck if n in C)} | Sanctum no cache: {SANC in C}")
print("\n(a) Jace na lista (subtipo Jace) e quem cria/menciona a ficha:")
print("   cartas com subtipo Jace:", [n for n in deck if re.search(r"Planeswalker\s+—.*\bJace\b", tl(n))] or "NENHUMA")
for n in deck:
    t = txt(n)
    if re.search(r"\bJace\b|empower", t, re.I):
        print(f"   {n}: ", " | ".join(s.strip() for s in re.split(r"\n", t) if re.search(r"\bJace\b|empower", s, re.I))[:300])
print("\n(b) terrenos com subtipo Island (alvo de 'Search ... Island card' e de behold nao conta; so' o tipo):")
lands = [n for n in deck if "Land" in tl(n)]
isl = [n for n in lands if re.search(r"\bIsland\b", tl(n))]
print(f"   terrenos na lista: {len(lands)} | com tipo Island: {len(isl)} {isl} | Sanctum e' Island: {bool(re.search(chr(92) + 'bIsland' + chr(92) + 'b', tl(SANC)))}")
fetches = [n for n in lands if re.search(r"Sacrifice .*: Search your library for", txt(n))]
for f in fetches:
    ts = re.findall(r"(Plains|Island|Swamp|Mountain|Forest)", re.search(r"Search your library for ([^.]*)\.", txt(f)).group(1))
    alvos = [n for n in deck if "Land" in tl(n) and n != f and any(re.search(r"\b" + t + r"\b", tl(n)) for t in ts)]
    com = alvos + ([SANC] if "Island" in ts else [])
    print(f"   {f}: busca {ts}: alvos na lista {len(alvos)} -> com a Sanctum {len(com)}")
print("\n(c) planeswalkers e tipos (X da Tam):")
pws = [n for n in deck if "Planeswalker" in tl(n)]
tipos = collections.Counter()
for n in pws:
    for t in re.split(r"\s", tl(n).split("—")[1].strip()) if "—" in tl(n) else []:
        tipos[t] += 1
print(f"   planeswalkers na lista: {len(pws)} | tipos distintos: {len(tipos)} | 'Jace' entre eles: {'Jace' in tipos} | com a ficha de Jace (criada por 8 Ways/Sanctum Lurker/Overwrite/Sanctum): {len(tipos) + (0 if 'Jace' in tipos else 1)}")
print("\n(d) terrenos que entram virados (oraculo):")
def entra_virado(n):
    t = txt(n)
    if re.search(r"enters tapped\.?$|^This land enters tapped\.", t, re.M) and not re.search(r"unless|you may pay", t): return "sempre"
    if re.search(r"enters tapped unless|enters tapped unless|may pay 2 life|If you don't, .* enters tapped|behold", t): return "condicional"
    return None
v = {n: entra_virado(n) for n in lands}
print("   sempre virados:", sorted(n for n, x in v.items() if x == "sempre"))
print("   condicionais:", sorted(n for n, x in v.items() if x == "condicional"))
print(f"   Sanctum: {entra_virado(SANC)} ('As this land enters, you may behold a Jace. If you don't, this land enters tapped.')")
print("\n(e) fontes de cor fixas por troca (terrenos + pedras/criaturas de mana que produzem a cor com so' `{T}`, sem restricao de gasto; NAO e' o numero da auditoria de 2026-10-19 (W 17, U 20, B 16, R 17, G 33), que usa outra contagem; o que vale aqui e' a DIFERENCA entre as trocas; filtros `{X}, {T}` e pay1 contam como conversores, nao como fonte):")
def diretas(n):
    """Cores que o terreno produz SO' com `{T}` (ou `{T}, Pay N life`), sem restricao de gasto e sem outra condicao (filtro `{X}, {T}`, pay1 `{1}, {T}`, 'enters tapped' ficam em (d)): le o oraculo."""
    t = txt(n)
    if re.search(r"Spend this mana only|any color that a land an opponent|among legendary", t) and not re.search(r"\{T\}: Add \{[WUBRG]\}", t):
        return set()
    s = set()
    for g in re.findall(r"(?:^|\()\{T\}(?:, Pay \d+ life)?: Add ([^.\n]*)", t, re.M):
        if re.search(r"any color in your commander", g) or (re.search(r"one mana of any color", g) and "Spend this mana only" not in t.split(g)[1][:60]): s |= set("WUBRG")
        s |= set(re.findall(r"\{([WUBRG])\}", g))
    return s
def fetch_alcance(n, L):
    ts = re.findall(r"(Plains|Island|Swamp|Mountain|Forest)", re.search(r"Search your library for ([^.]*)\.", txt(n)).group(1)) if re.search(r"Search your library for ([^.]*)\.", txt(n)) else []
    s = set()
    for a in L:
        if a != n and a in C and "Land" in tl(a) and any(re.search(r"\b" + t + r"\b", tl(a)) for t in ts):
            s |= diretas(a)
            if a == SANC: s |= {"U"}
            for t in ts:
                pass
    return s
def fontes(L):
    c = collections.Counter(); d = collections.Counter()
    for n in L:
        if n not in C: continue
        if "Land" not in tl(n) and not ("Creature" in tl(n) or "Artifact" in tl(n)): continue      # terrenos + pedras/criaturas de mana (convencao da auditoria: Arcane Signet, Birds, Noble e Ignoble Hierarch)
        for k in diretas(n): c[k] += 1
        if re.search(r"Sacrifice .*: Search your library for", txt(n)):
            for k in fetch_alcance(n, L): d[k] += 1
    return c, d
bd, bf = fontes(deck)
print("   base: diretas", dict(sorted(bd.items())), "| +fetches (alcance por tipo de terreno)", dict(sorted((bd + bf).items())), "| filtros, pay1, Plaza, Great Hall, Exotic Orchard e Yavimaya/World Tree condicional ficam fora (Regra 6)")
for cut in ["Baxter Building", "Great Hall of the Citadel", "Starting Town", "Exotic Orchard", "Plaza of Heroes", "Flooded Grove", "Command Tower", "Leyline Immersion"]:
    L = [SANC if n == cut else n for n in deck]
    d1, f1 = fontes(L)
    print(f"   {cut} -> Sanctum: diretas {dict(sorted(d1.items()))} | +fetches {dict(sorted((d1 + f1).items()))}")
print("\n(f) cartas da lista cujo oraculo cita Island/empower/behold:")
for n in deck:
    t = txt(n)
    if re.search(r"\bIsland\b|behold|empower", t) and "Land" not in tl(n):
        print("  ", n, "|", t[:160].replace("\n", " / "))
print("\n(g) legendarias na lista (para Great Hall e Plaza: 'Spend this mana only to cast legendary spells'):")
leg = [n for n in deck if "Legendary" in tl(n)]
print(f"   {len(leg)} cartas com o supertipo Legendary entre as 99 (+ a Tam): nao-terreno {len([n for n in leg if 'Land' not in tl(n)])}; planeswalkers legendarios {len([n for n in pws if 'Legendary' in tl(n)])} de {len(pws)}")
