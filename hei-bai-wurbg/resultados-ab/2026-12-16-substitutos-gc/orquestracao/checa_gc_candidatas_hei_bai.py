"""Cada candidata e cada corte contra a lista VIGENTE de Game Changers/Permanent Fast Mana (`game-changers/lista-vigente.json`, anuncio oficial da Wizards de 2026-12-14; Regra 24).
Nao usa Scryfall `is:gamechanger` nem a flag do Spellbook (estavam na lista antiga). Confere tambem a lista.md do Hei Bai: quantos Game Changers tem hoje e depois de cada corte.
Uso (de qualquer pasta): python3 -I checa_gc_candidatas_hei_bai.py   Saida: ../resumos/candidatas_vs_game_changers.txt
Falha se a lista nao tiver 59 cartas, se o Mox Opal nao constar como Permanent Fast Mana (controle positivo) ou se a lista do Hei Bai nao tiver exatamente os 4 Game Changers esperados."""
import json, os, re, sys, importlib.util
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", "..", ".."))
PASTA = os.path.abspath(os.path.join(AQUI, ".."))
L = json.load(open(os.path.join(RAIZ, "game-changers", "lista-vigente.json"), encoding="utf-8"))
cartas = {c["nome"]: c for c in L["cartas"]}
assert len(cartas) == 59, len(cartas)
assert cartas["Mox Opal"]["categoria"] == "Permanent Fast Mana"     # controle positivo
spec = importlib.util.spec_from_file_location("ab_hei_bai", os.path.join(AQUI, "ab_hei_bai.py"))
src = open(os.path.join(AQUI, "ab_hei_bai.py"), encoding="utf-8").read()
def lista(nome):
    m = re.search(rf"^{nome}\s*=\s*(\[.*?\])\s*$", src, re.S | re.M)
    return eval(m.group(1))
CORTES, CANDIDATAS, BLANKS = lista("CORTES"), lista("CANDIDATAS"), lista("BLANKS")
assert len(CORTES) == 4 and len(CANDIDATAS) == 14 and len(BLANKS) == 5, (len(CORTES), len(CANDIDATAS), len(BLANKS))
deck = []
for l in open(os.path.join(RAIZ, "hei-bai-wurbg", "lista.md"), encoding="utf-8"):
    m = re.match(r"^(\d+)\s+(.+?)\s*$", l)
    if m: deck += [m.group(2)] * int(m.group(1))
assert len(deck) == 100, len(deck)
gc_deck = sorted({n for n in deck if n in cartas})
assert gc_deck == sorted(CORTES), (gc_deck, CORTES)
linhas = [f"Lista vigente: {L['fonte']} ({L['data']}), {len(cartas)} Game Changers; Permanent Fast Mana = {sum(1 for c in cartas.values() if c['categoria'] == 'Permanent Fast Mana')}.",
          f"Mox Opal: Game Changer ({cartas['Mox Opal']['categoria']}) [controle positivo].", "",
          f"Hei Bai (lista.md, 100 cartas): {len(gc_deck)} Game Changers = {gc_deck}; Permanent Fast Mana na lista: {sum(1 for n in gc_deck if cartas[n]['categoria']=='Permanent Fast Mana')}.",
          f"Bracket 3 (Clash) = ate 3 Game Changers e nenhum Permanent Fast Mana: a lista tem {len(gc_deck)}; precisa sair exatamente 1 (ou o usuario declara Bracket 4, ate 6).", ""]
for n in CORTES:
    linhas.append(f"{n:34s} [corte] -> GAME CHANGER ({cartas[n]['categoria']}); depois do corte: {len(gc_deck)-1} Game Changers")
linhas.append("")
for n in CANDIDATAS:
    c = cartas.get(n)
    linhas.append(f"{n:34s} [candidata] -> " + (f"GAME CHANGER ({c['categoria']})" if c else "nao e' Game Changer nem Permanent Fast Mana"))
gc = [n for n in CANDIDATAS if n in cartas]
linhas += ["", f"candidatas que sao Game Changer: {gc if gc else 'nenhuma'} (de {len(CANDIDATAS)})",
           "Blanks (" + ", ".join(BLANKS) + "): cartas sinteticas do simulador, nao existem (controles)."]
open(os.path.join(PASTA, "resumos", "candidatas_vs_game_changers.txt"), "w", encoding="utf-8").write("\n".join(linhas) + "\n")
print("\n".join(linhas))
