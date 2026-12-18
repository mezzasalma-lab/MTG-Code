"""Regra #4 adendo, item 4: enumera POR SCRIPT, lendo `type_line` e `oracle_text` ao vivo do cache (`scryfall-cache/oracle-cache.json`), quem satisfaz cada condicao das candidatas
(Way of the Mentor: 'whenever you gain life'; Jace, Reality Sculptor: 'Islands you control' e 'Jaces'; Avatar of Burgeoning Echoes: 'landfall'; todas: 'empower Jace'; Jace's Machinations: 'Jace
planeswalkers'). Lista = `lista.md` (99 do deck + comandante). Saida: resumos/enumera_condicoes.txt"""
import json, os, re
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
cache = json.load(open(os.path.join(R, "scryfall-cache", "oracle-cache.json"), encoding="utf-8"))
txt = open(os.path.join(R, "tam-the-possibility-wubrg", "lista.md"), encoding="utf-8").read()
sec = txt.split("## Deck (99)")[1].split("## Sideboard")[0] if "## Sideboard" in txt else txt.split("## Deck (99)")[1]
nomes = ["Tam, the Possibility"] + re.findall(r"^1 (.+)$", sec, re.M)
saida = [f"Lista lida de lista.md: {len(nomes)} nomes (comandante + deck); todos no cache: {all(n in cache for n in nomes)}"]
def oc(n): return (cache[n].get("oracle_text") or "")
def tl(n): return cache[n].get("type_line") or ""
conds = {
 "ganha vida ('gain'+'life' no oraculo, ou lifelink)": lambda n: bool(re.search(r"\bgain(s)?\b[^.]*\blife\b|\blifelink\b", oc(n), re.I)),
 "gatilho 'whenever you gain life'": lambda n: "whenever you gain life" in oc(n).lower(),
 "terreno com tipo Island": lambda n: "Land" in tl(n) and re.search(r"\bIsland\b", tl(n)) is not None,
 "terreno que PODE virar Island/da Island por texto (nao no type_line)": lambda n: "Land" in tl(n) and "Island" not in tl(n) and re.search(r"is (a|an) (Island|every basic land type)|every basic land type|Island in addition", oc(n)) is not None,
 "'Jace' no type_line (planeswalker Jace)": lambda n: re.search(r"\bJace\b", tl(n)) is not None,
 "'empower Jace' no oraculo": lambda n: "empower jace" in oc(n).lower(),
 "'Jace' no oraculo (qualquer mencao)": lambda n: "jace" in oc(n).lower(),
 "landfall / 'whenever a land (you control) enters' (gatilho de OUTRO terreno; 'this land enters tapped' nao conta, era falso positivo da 1a versao)": lambda n: bool(re.search(r"landfall|whenever (a|another) land (you control )?enters|whenever one or more lands? (you control )?enters?", oc(n), re.I)),
 "planeswalker (type_line)": lambda n: "Planeswalker" in tl(n),
 "loyalty counter / proliferate no oraculo (mexe com lealdade)": lambda n: bool(re.search(r"loyalty counter|proliferate", oc(n), re.I)),
}
for k, f in conds.items():
    hit = [n for n in nomes if f(n)]
    saida.append(f"\n== {k}: {len(hit)}")
    for n in hit:
        saida.append(f"   - {n} | {tl(n)}")
isl = [n for n in nomes if conds["terreno com tipo Island"](n)]
saida.append(f"\nIslands por type_line na lista: {len(isl)} -> {', '.join(isl)}")
saida.append("Nota: Yavimaya, Cradle of Growth ('Each land is a Forest in addition') nao da Island; Dryad/Prismatic Omen nao estao na lista.")
os.makedirs(os.path.join(R, "tam-the-possibility-wubrg", "resultados-ab", "2026-12-18-mais-uma-fonte-de-empower-jace", "resumos"), exist_ok=True)
open(os.path.join(R, "tam-the-possibility-wubrg", "resultados-ab", "2026-12-18-mais-uma-fonte-de-empower-jace", "resumos", "enumera_condicoes.txt"), "w", encoding="utf-8").write("\n".join(saida) + "\n")
print("\n".join(saida))
