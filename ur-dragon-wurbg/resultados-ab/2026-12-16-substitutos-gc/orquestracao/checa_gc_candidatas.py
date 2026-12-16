"""Cada candidata (e o Ancient Tomb) contra a lista VIGENTE de Game Changers/Permanent Fast Mana (`game-changers/lista-vigente.json`, anuncio oficial da Wizards de 2026-12-14; Regra 24).
Nao usa Scryfall `is:gamechanger` nem a flag do Spellbook (estavam na lista antiga). Uso (da raiz): python3 -I ur-dragon-wurbg/resultados-ab/2026-12-16-substitutos-gc/orquestracao/checa_gc_candidatas.py
Saida: resumos/candidatas_vs_game_changers.txt. Falha se a lista nao tiver 59 cartas ou se o Ancient Tomb nao constar (controle positivo)."""
import json, os, re, sys
RAIZ = os.getcwd()
PASTA = os.path.join(RAIZ, "ur-dragon-wurbg", "resultados-ab", "2026-12-16-substitutos-gc")
L = json.load(open(os.path.join(RAIZ, "game-changers", "lista-vigente.json"), encoding="utf-8"))
cartas = {c["nome"]: c for c in L["cartas"]}
assert len(cartas) == 59, len(cartas)
assert cartas["Ancient Tomb"]["categoria"] == "Permanent Fast Mana"     # controle positivo
src = open(os.path.join(PASTA, "orquestracao", "ab_ur.py"), encoding="utf-8").read()
grupos = eval(src.split("GRUPOS = ", 1)[1].split("\nSENSIBILIDADE", 1)[0])
nomes = [n for g in grupos.values() for n in g]
assert len(nomes) == 41
linhas = [f"Lista vigente: {L['fonte']} ({L['data']}), {len(cartas)} Game Changers; Permanent Fast Mana = {sum(1 for c in cartas.values() if c['categoria'] == 'Permanent Fast Mana')}.",
          f"Ancient Tomb: Game Changer ({cartas['Ancient Tomb']['categoria']}).", ""]
for g, ns in grupos.items():
    for n in ns:
        c = cartas.get(n)
        linhas.append(f"{n:34s} [{g}] -> " + (f"GAME CHANGER ({c['categoria']})" if c else "nao e' Game Changer nem Permanent Fast Mana"))
gc = [n for n in nomes if n in cartas]
linhas += ["", f"candidatas que sao Game Changer: {gc if gc else 'nenhuma'} (de {len(nomes)})",
           "Mox Jasper: pela lista oficial NAO e' Game Changer nem Permanent Fast Mana (so' Mox Amber, Mox Diamond, Mox Opal e Chrome Mox constam); e' um 'mox' pelo nome: PERGUNTA de leitura para o usuario."]
open(os.path.join(PASTA, "resumos", "candidatas_vs_game_changers.txt"), "w", encoding="utf-8").write("\n".join(linhas) + "\n")
print("\n".join(linhas))
