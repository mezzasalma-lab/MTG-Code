"""Matriz de MOTORES por carta nao-terreno (heuristica por regex sobre o oraculo do cache; as listas sao impressas para leitura a mao)
e enumeracao por script das cartas que satisfazem as condicoes das candidatas (Regra #4, adendo, item 4).
Uso: python3 -I motores.py <raiz> <olivia_cartas.json>"""
import collections, json, re, sys
RAIZ, OLI = sys.argv[1], sys.argv[2]
C = json.load(open(f"{RAIZ}/scryfall-cache/oracle-cache.json", encoding="utf-8"))
CM = "Vihaan, Goldwaker"
nossa = collections.Counter()
for l in open(f"{RAIZ}/vihaan-goldwaker-mardu/lista.md", encoding="utf-8"):
    m = re.match(r"(\d+) (.+?)\s*$", l)
    if m and m.group(2) != CM: nossa[m.group(2)] += int(m.group(1))
oli = collections.Counter({c["nome"]: c["main"] for c in json.load(open(OLI, encoding="utf-8")) if not c["cmdr"]})
def tl(n): return (C[n]["type_line"] or "")
def front(n): return tl(n).split(" // ")[0]
def orc(n): return C[n]["oracle_text"] or ""
def land(n): return "Land" in front(n)
OUTLAW = re.compile(r"Assassin|Mercenary|Pirate|Rogue|Warlock")
FLAGS = {
 "TESOURO":   r"create[^.]*Treasure|Treasure token[^.]*(create|enters)|(Academy|Xorn)",
 "MULT":      r"would create[^.]*(Treasure|token)",
 "SAC-OUT":   r"(?<![\w])Sacrifice (a|an|another|two|three|five|X|any number of)\b[^:.]*:|, Sacrifice (a|an|another) [^:]*: ",
 "MORTE":     r"\bdies\b|put into a graveyard from the battlefield|creature (an opponent controls )?dies",
 "FICHA":     r"(create|sacrifice)[^.]*\btoken|token[^.]*(enter|leaves)",
 "COMBATE":   r"deals combat damage|whenever [^.]*attacks|beginning of combat|additional combat",
 "COUNT-TES": r"number of Treasures|ten or more Treasures|Sacrifice (five|three|two|X) Treasures|Treasure[^.]*spent",
 "RECURSAO":  r"from your graveyard",
 "COMPRA":    r"\bdraw\b|exile the top[^.]*(play|cast)",
 "REMOCAO":   r"(Destroy|Exile) target|destroy all|13 damage|sacrifices the rest|votes?\b",
 "DRENO":     r"loses? \d+ life|loses life|each opponent loses",
}
def matriz(nome, deck):
    print(f"\n######## {nome}")
    linhas = []
    for n in sorted(deck):
        if land(n): continue
        fl = [k for k, rx in FLAGS.items() if re.search(rx, orc(n), re.I)]
        if OUTLAW.search(tl(n).split(" // ")[0].split("—")[-1] if "—" in tl(n) else ""): fl.append("OUTLAW")
        linhas.append((len(fl), n, fl))
    for k, n, fl in sorted(linhas): print(f"{k} | {n} | {' '.join(fl)}")
matriz("NOSSA", nossa); matriz("OLIVIA", oli)

def enum(titulo, rx, deck_nome, deck, campo="oracle"):
    ach = []
    for n in sorted(deck):
        txt = orc(n) if campo == "oracle" else tl(n)
        if re.search(rx, txt, re.I): ach.append(n)
    print(f"[{deck_nome}] {titulo}: {len(ach)} -> {ach}")
print("\n######## ENUMERACOES POR SCRIPT (condicoes das candidatas)")
for nome, deck in (("NOSSA", nossa), ("OLIVIA", oli)):
    nl = {n: q for n, q in deck.items() if not land(n)}
    enum("gatilhos de MORTE de criatura (Teysa dobra)", r"\bdies\b|put into a graveyard from the battlefield|leaves the battlefield", nome, nl)
    enum("compartilham TIPO de criatura (Maskwood)", r"shares? a creature type|share a creature type|creature type", nome, nl)
    enum("cria ou sacrifica FICHA (Maskwood/Bats)", r"create[^.]*\btoken|sacrifices? a token|create or sacrifice", nome, nl)
    enum("historicas (Layla: lendaria|artefato|Saga) NAO-terreno", r"Legendary|Artifact|Saga", nome, nl, campo="tipo")
    enum("outlaw por type_line", r"Assassin|Mercenary|Pirate|Rogue|Warlock", nome, {n: q for n, q in nl.items() if "Creature" in front(n)}, campo="tipo")
    enum("custo de {R}{R} ou mais (pips)", r"\{R\}\{R\}", nome, {n: q for n, q in nl.items() if "{R}{R}" in (C[n]["mana_cost"] or "")}, campo="oracle")
