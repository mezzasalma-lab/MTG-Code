"""Hei Bai: enumera por script (cache de oraculo, nunca de memoria) (1) as 4 Game Changers e suas categorias oficiais; (2) quem satisfaz as condicoes da Displacer Kitten
('Whenever you cast a noncreature spell, exile up to one target nonland permanent you control, then return it'): magias nao-criatura da lista (gatilho) e permanentes nao-terreno
com gatilho de entrada (alvo do blink, o 'enters'); (3) quantas Shrines (subtipo) e quantos permanentes tem 'enters' no texto. Uso (da raiz): python3 -I <este arquivo>"""
import json, re
C = json.load(open("scryfall-cache/oracle-cache.json", encoding="utf-8"))
txt = open("hei-bai-wurbg/lista.md", encoding="utf-8").read()
nomes = []
for l in txt[txt.lower().find("## comandante"):].split("\n"):
    m = re.match(r"^\s*(\d+)\s*x?\s+(.+?)\s*$", l)
    if m: nomes += [m.group(2).strip()] * int(m.group(1))
assert len(nomes) == 100, len(nomes)
def e(n):
    for k in (n, ) + tuple(k for k in C if k.split(" // ")[0] == n):
        if k in C: return C[k]
    raise KeyError(n)
GC = [n for n in nomes if e(n).get("game_changer")]
print("Game Changers da lista (flag do cache = anuncio da Wizards de 2026-12-14):", len(GC))
for n in GC:
    x = e(n); print(f"  {n} | {x.get('mana_cost')} | categoria {x.get('game_changer_categoria')} | {x['type_line']}")
    print("     ", (x.get("oracle_text") or "").replace("\n", " / ")[:400])
nonland = [n for n in nomes if "Land" not in e(n)["type_line"].split(" // ")[0]]
noncre = [n for n in nonland if "Creature" not in e(n)["type_line"].split(" // ")[0]]
print(f"\nnao-terrenos: {len(nonland)}; magias NAO-criatura (ativam a Kitten): {len(noncre)}")
etb = [n for n in nonland if re.search(r"\bwhen(ever)?\b[^.\n]*\benters?\b|\benters? (the battlefield )?(under your control|with)\b|\bwhen this [a-z ]*enters", (e(n).get("oracle_text") or ""), re.I)]
shr = [n for n in nonland if "Shrine" in e(n)["type_line"]]
print(f"permanentes nao-terreno com 'enters' no texto (alvos de blink com valor, triagem por regex): {len(etb)}")
print(f"Shrines (subtipo no type_line): {len(shr)}: {', '.join(shr)}")
print("etb:", ", ".join(etb))
assert GC and noncre and etb and shr
