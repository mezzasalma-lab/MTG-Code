"""Inclusao no EDHREC (pagina do comandante Tam, json.edhrec.com/pages/commanders/tam-the-possibility.json, baixada em 2026-12-27) do Avatar of Burgeoning Echoes, das 8 cartas de corte medidas e das
cartas nao-terreno da lista, em ordem crescente de inclusao; e as listas de EDHREC em que o Avatar aparece. SINAL DE MERCADO, nao prova (Regra #5): carta que a pagina nao lista esta' abaixo do corte
de exibicao (nao se sabe o valor; NAO e' 0%). Uso: python3 -I edhrec_avatar.py -> grava resumos/edhrec_avatar_2026-12-27.txt"""
import json, lzma, os, re, collections
AQUI = os.path.dirname(os.path.abspath(__file__)); ARQ = os.path.abspath(os.path.join(AQUI, "..")); R = os.path.abspath(os.path.join(ARQ, "..", "..", ".."))
d = json.load(lzma.open(os.path.join(ARQ, "dados", "edhrec_tam_commander_2026-12-27.json.xz"), "rt"))
cv = {}; listas = collections.defaultdict(list)
for lst in d["container"]["json_dict"]["cardlists"]:
    for c in lst["cardviews"]:
        cv.setdefault(c["name"], c); listas[c["name"]].append(lst.get("header") or lst.get("tag"))
tot = max(c["potential_decks"] for c in cv.values())
cache = json.load(open(os.path.join(R, "scryfall-cache", "oracle-cache.json"), encoding="utf-8"))
txt = open(os.path.join(R, "tam-the-possibility-wubrg", "lista.md"), encoding="utf-8").read()
sec = txt.split("## Deck (99)")[1].split("## Sideboard")[0]
nomes = re.findall(r"^1 (.+)$", sec, re.M)
def pct(n): return f"{100 * cv[n]['num_decks'] / cv[n]['potential_decks']:5.1f}% ({cv[n]['num_decks']} decks) | sinergia {cv[n]['synergy']:+.2f}" if n in cv else "NAO LISTADA (abaixo do corte de exibicao)"
L = [f"EDHREC, pagina do comandante Tam, the Possibility, baixada em 2026-12-27: {tot} decks; {len(cv)} cartas listadas. (A de 2026-12-17 tinha 11.413 decks e o Avatar em 18,0%.)", "",
     f"Avatar of Burgeoning Echoes: {pct('Avatar of Burgeoning Echoes')} | listas do EDHREC em que aparece: {listas.get('Avatar of Burgeoning Echoes')}", "",
     "As 8 cartas de corte medidas (S1-S8; escolha do criterio MINHA, o usuario nao nomeou carta):"]
for s, n in [("S1", "Teferi's Talent"), ("S2", "Kiora of Salt and Sand"), ("S3", "The Eternal Wanderer"), ("S4", "Liliana's Talent"), ("S5", "Patrolling Peacemaker"), ("S6", "Way of the Deathbringer"), ("S7", "Promise of Loyalty"), ("S8", "Way of the Warlord")]:
    L.append(f"  {s} {n:26s} {pct(n)}")
L += ["", "Cartas NAO-TERRENO da lista por inclusao crescente (as 30 menores; 'NAO LISTADA' = abaixo do corte; as nao listadas vem primeiro):"]
nt = [n for n in nomes if "Land" not in cache[n]["type_line"]]
ordem = sorted(nt, key=lambda n: (n in cv, cv[n]["num_decks"] / cv[n]["potential_decks"] if n in cv else 0))
for n in ordem[:30]:
    L.append(f"  {n:30s} MV {cache[n]['cmc']:.0f} | {cache[n]['type_line'][:42]:42s} | {pct(n)}")
cria = [n for n in nt if "Creature" in cache[n]["type_line"]]
L += ["", f"Criaturas da lista ({len(cria)} sem o comandante; EDHREC medio 14): " + ", ".join(cria)]
s = "\n".join(L)
open(os.path.join(ARQ, "resumos", "edhrec_avatar_2026-12-27.txt"), "w", encoding="utf-8").write(s + "\n")
print(s)
