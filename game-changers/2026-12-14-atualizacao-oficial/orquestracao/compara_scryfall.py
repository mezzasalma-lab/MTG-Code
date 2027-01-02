"""Compara o que o Scryfall devolvia em 2026-12-14 (`is:gamechanger`, legalidade de Griselbrand/Sylvan Primordial)
com a lista OFICIAL da Wizards do mesmo dia. Só lê os arquivos arquivados em dados/ e resumos/ (sem rede).

Uso: python3 -I compara_scryfall.py <pasta 2026-12-14-atualizacao-oficial>  > resumos/scryfall_vs_oficial.txt
"""
import json, os, sys

P = os.path.abspath(sys.argv[1])
busca = json.load(open(os.path.join(P, "dados", "scryfall", "search_is_gamechanger_p1.json"), encoding="utf-8"))
assert busca["has_more"] is False and busca["total_cards"] == len(busca["data"])
atual = json.load(open(os.path.join(P, "resumos", "lista_atual.json"), encoding="utf-8"))
anterior = json.load(open(os.path.join(P, "resumos", "lista_anterior_derivada.json"), encoding="utf-8"))


def frente(n):
    return n.split(" // ")[0]


sf = sorted(frente(c["name"]) for c in busca["data"])
ant = sorted(frente(n) for n in anterior["cartas"])
atu = sorted(frente(n) for n in atual["cartas"])
print(f"Scryfall is:gamechanger em 2026-12-14: {len(sf)} cartas")
print(f"Lista anterior derivada (oficial nova - 10 adicoes + 4 remocoes): {len(ant)} cartas")
print(f"Lista oficial de 2026-12-14: {len(atu)} cartas")
print()
print("Scryfall == lista ANTERIOR derivada:", sf == ant)
print("  so no Scryfall:", sorted(set(sf) - set(ant)))
print("  so na anterior derivada:", sorted(set(ant) - set(sf)))
print()
print("Scryfall == lista OFICIAL NOVA:", sf == atu)
print("  oficiais que o Scryfall ainda NAO marca (as 10 adicoes de hoje):", sorted(set(atu) - set(sf)))
print("  que o Scryfall ainda marca e a Wizards REMOVEU hoje:", sorted(set(sf) - set(atu)))
print()
for n in ("Griselbrand", "Sylvan Primordial"):
    f = os.path.join(P, "dados", "scryfall", f"named_{n.replace(' ', '%20')}.json")
    c = json.load(open(f, encoding="utf-8"))
    print(f"{n}: legalities.commander no Scryfall = {c['legalities']['commander']!r}; oficial (Banned and Restricted de 2026-12-14) = desbanida")
