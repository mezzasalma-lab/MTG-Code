"""Cada candidata (e a Mana Drain) contra a lista VIGENTE de Game Changers/Permanent Fast Mana (`game-changers/lista-vigente.json`, anuncio oficial da Wizards de 2026-12-14; Regra 24), e a contagem
de Game Changers da lista da Prismatic Bridge antes e depois de tirar a Mana Drain. Nao usa Scryfall `is:gamechanger` nem a flag do Spellbook (estavam na lista antiga).
Uso (da raiz): python3 -I prismatic-bridge-wurbg/resultados-ab/2026-12-16-substitutos-gc/orquestracao/checa_gc_candidatas_pb.py
Saida: resumos/candidatas_vs_game_changers.txt. Falha se a lista nao tiver 59 cartas ou se a Mana Drain nao constar (controle positivo)."""
import json, os, re, sys
RAIZ = os.getcwd()
PASTA = os.path.join(RAIZ, "prismatic-bridge-wurbg", "resultados-ab", "2026-12-16-substitutos-gc")
L = json.load(open(os.path.join(RAIZ, "game-changers", "lista-vigente.json"), encoding="utf-8"))
cartas = {c["nome"]: c for c in L["cartas"]}
assert len(cartas) == 59, len(cartas)
assert cartas["Mana Drain"]["categoria"] == "Resource Advantage"     # controle positivo
src = open(os.path.join(PASTA, "orquestracao", "ab_pb.py"), encoding="utf-8").read()
grupos = eval(src.split("GRUPOS = ", 1)[1].split("\n# sensibilidade", 1)[0])
nomes = [n for g in grupos.values() for n in g if n != "Control Dead Card"]   # o controle e' sintetico (nao existe)
assert len(nomes) == 9, len(nomes)
# lista atual (a da lista.md)
txt = open(os.path.join(RAIZ, "prismatic-bridge-wurbg", "lista.md"), encoding="utf-8").read()
lista = [m.group(1).strip() for l in txt.split("\n") for m in [re.match(r"^1 (.+?)\s*$", l)] if m]
lista = [n for n in lista if not n.startswith("Esika, God of the Tree")]
assert len(lista) == 99 and "Mana Drain" in lista, len(lista)
gc_lista = sorted(n for n in lista if n in cartas)
pfm = [n for n in gc_lista if cartas[n]["categoria"] == "Permanent Fast Mana"]
linhas = [f"Lista vigente: {L['fonte']} ({L['data']}), {len(cartas)} Game Changers; Permanent Fast Mana = {sum(1 for c in cartas.values() if c['categoria'] == 'Permanent Fast Mana')}.",
          f"Mana Drain: Game Changer ({cartas['Mana Drain']['categoria']}).",
          f"Lista atual da Prismatic Bridge: {len(gc_lista)} Game Changers: " + "; ".join(f"{n} ({cartas[n]['categoria']})" for n in gc_lista) + f" | Permanent Fast Mana: {len(pfm)}",
          f"Sem a Mana Drain: {len([n for n in gc_lista if n != 'Mana Drain'])} Game Changers (Clash admite ate 3), {len(pfm)} de Permanent Fast Mana.", ""]
for g, ns in grupos.items():
    for n in ns:
        if n == "Control Dead Card":
            continue
        c = cartas.get(n)
        linhas.append(f"{n:34s} [{g}] -> " + (f"GAME CHANGER ({c['categoria']})" if c else "nao e' Game Changer nem Permanent Fast Mana"))
gc = [n for n in nomes if n in cartas]
linhas += ["", f"candidatas que sao Game Changer: {gc if gc else 'nenhuma'} (de {len(nomes)})",
           "Control Dead Card: carta sintetica do simulador, nao existe (controle esperado ruim)."]
open(os.path.join(PASTA, "resumos", "candidatas_vs_game_changers.txt"), "w", encoding="utf-8").write("\n".join(linhas) + "\n")
print("\n".join(linhas))
