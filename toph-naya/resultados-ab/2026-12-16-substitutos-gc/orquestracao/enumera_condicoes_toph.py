"""Regra #4 (adendo, item 4): enumera POR SCRIPT, lendo o oraculo do cache, quem satisfaz as condicoes de que o motor do Toph depende e que decidem se uma candidata ao lugar do Mox Opal mantem o motor.
Toph, the First Metalbender: "Nontoken artifacts you control are lands in addition to their other types" => todo artefato nao-ficha que entra dispara landfall e conta como terreno de nome diferente
para o Field of the Dead; o Mox Opal, a Ichor Wellspring, o Inventors' Fair e a Urza's Saga leem a quantidade de artefatos. Uso: python3 -I enumera_condicoes_toph.py   (da raiz do repositorio ou desta pasta)."""
import json, os, re
RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
cache = json.load(open(os.path.join(RAIZ, "scryfall-cache", "oracle-cache.json"), encoding="utf-8"))


def card(n):
    return cache.get(n) or next((v for k, v in cache.items() if k.startswith(n + " // ")), None)


t = card("Toph, the First Metalbender")
print("Toph:", t["type_line"], "|", t["oracle_text"].replace("\n", " / "))
print()
cands = ["Mox Opal", "Fellwar Stone", "Birds of Paradise", "Ornithopter of Paradise", "Talisman of Conviction", "Talisman of Impulse", "Talisman of Unity", "Lotus Petal", "Mind Stone",
         "Chromatic Lantern", "Commander's Sphere", "All-Fates Scroll", "Bender's Waterskin", "Joiner Adept"]
print(f"{'carta':26s} {'tipo':40s} mv  GC   artefato(=terreno sob o Toph)  criatura")
for n in cands:
    c = card(n)
    print(f"{n:26s} {c['type_line']:40s} {c['cmc']:.0f}   {str(c.get('game_changer')):5s} {str('Artifact' in c['type_line']):6s} {str('Creature' in c['type_line'])}")
print()
lista = open(os.path.join(RAIZ, "toph-naya", "lista.md"), encoding="utf-8").read()
nomes = [re.sub(r"^\d+\s+", "", l).strip() for l in lista.splitlines() if re.match(r"^\d+\s+\S", l)]
print(len(nomes), "linhas de carta na lista.md do Toph")
for pat, rot in ((r"(?i)landfall|whenever a land (you control )?enters", "gatilho de landfall (todo artefato entra como terreno sob o Toph)"),
                 (r"(?i)different names?", "terrenos com nomes diferentes"),
                 (r"(?i)metalcraft|three or more artifacts|number of artifacts|for each artifact|artifacts you control|artifact enters", "conta ou reage a artefatos")):
    hit = [n for n in nomes if card(n) and re.search(pat, card(n).get("oracle_text") or "")]
    print(f"{rot}: {len(hit)} -> {hit}")
