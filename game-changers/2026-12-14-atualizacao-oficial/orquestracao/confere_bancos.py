"""Confere os bancos de dados do repositorio que carregam a flag `game_changer` contra a lista oficial vigente (game-changers/lista-vigente.json).
Bancos: (1) scryfall-cache/oracle-cache.json (alterado por aplica_no_cache.py); (2) <deck>/scryfall_oracle.json (so o Tom Bombadil tem);
(3) spellbook-todos-os-decks-2026-10-28/dados/resumo_todos.json = FOTO HISTORICA de 2026-10-28 na lista antiga: so conferido e declarado, NAO alterado.
Uso: python3 -I confere_bancos.py <raiz do repositorio>   (saida em resumos/bancos_de_dados.txt)
"""
import glob, json, os, sys
RAIZ = os.path.abspath(sys.argv[1]); P = os.path.join(RAIZ, "game-changers", "2026-12-14-atualizacao-oficial")
lv = json.load(open(os.path.join(RAIZ, "game-changers", "lista-vigente.json"), encoding="utf-8"))
oficial = {c["nome"] for c in lv["cartas"]}
f = lambda n: n.split(" // ")[0]
out = []
cache = json.load(open(os.path.join(RAIZ, "scryfall-cache", "oracle-cache.json"), encoding="utf-8"))
verd = {n for n, c in cache.items() if c.get("game_changer") is True}
out.append(f"1. oracle-cache.json: {len(cache)} cartas; game_changer=True em {len(verd)}; iguais a lista oficial: {sorted(f(n) for n in verd) == sorted(oficial)}; "
           f"game_changer ausente: {sum(1 for c in cache.values() if 'game_changer' not in c)}")
assert len(verd) == 59 and sorted(f(n) for n in verd) == sorted(oficial)
for arq in sorted(glob.glob(os.path.join(RAIZ, "*", "scryfall_oracle.json"))):
    d = json.load(open(arq, encoding="utf-8"))
    t = {n for n, c in d.items() if isinstance(c, dict) and c.get("game_changer")}
    errados = sorted(n for n, c in d.items() if isinstance(c, dict) and bool(c.get("game_changer")) != (f(n) in oficial))
    out.append(f"2. {os.path.relpath(arq, RAIZ)}: {len(d)} cartas; game_changer=True em {len(t)} ({', '.join(sorted(t))}); divergentes da lista oficial: {errados or 'nenhuma'}")
    assert not errados
h = json.load(open(os.path.join(RAIZ, "spellbook-todos-os-decks-2026-10-28", "dados", "resumo_todos.json"), encoding="utf-8"))
out.append(f"3. spellbook-todos-os-decks-2026-10-28/dados/resumo_todos.json: foto historica de 2026-10-28 (lista antiga de 53 cartas), tipo {type(h).__name__} com {len(h)} entradas; NAO alterado de proposito (a rodada de 2026-12-14 esta em game-changers/2026-12-14-atualizacao-oficial/dados/spellbook/)")
open(os.path.join(P, "resumos", "bancos_de_dados.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print("\n".join(out))
