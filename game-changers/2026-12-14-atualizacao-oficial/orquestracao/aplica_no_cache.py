"""Aplica a lista OFICIAL de Game Changers (Wizards, 2026-12-14) ao scryfall-cache/oracle-cache.json.

Por que não confiar só no Scryfall: em 2026-12-14 (horas depois do anúncio) `is:gamechanger` ainda devolvia a lista ANTERIOR
(53 cartas) e Griselbrand/Sylvan Primordial ainda constavam como `banned` (ver dados/scryfall/ e resumos/scryfall_vs_oficial.txt).
Por isso a fonte de verdade aqui é o anúncio da Wizards; cada entrada alterada recebe `game_changer_fonte`.

Para TODA carta do cache:
  game_changer           = True se está na lista oficial de 2026-12-14, senão False (antes: ausente em 4.826 entradas e False em 630)
Para as 59 cartas da lista:
  game_changer_categoria = Disruption | Tutors | Resource Advantage | Permanent Fast Mana | Combo Pieces
  game_changer_fonte     = "Wizards of the Coast, 2026-12-14 (Commander Brackets Beta Update)"
Para as 4 removidas hoje (se estiverem no cache): game_changer_fonte registra a remoção.
Para Griselbrand e Sylvan Primordial: legalities.commander = "legal" (desbanidas hoje) + `legalities_nota`.

Uso: python3 -I aplica_no_cache.py <raiz do repositório> [--dry]
"""
import json, os, sys

RAIZ = os.path.abspath(sys.argv[1])
DRY = "--dry" in sys.argv
PASTA = os.path.join(RAIZ, "game-changers", "2026-12-14-atualizacao-oficial")
CACHE = os.path.join(RAIZ, "scryfall-cache", "oracle-cache.json")
atual = json.load(open(os.path.join(PASTA, "resumos", "lista_atual.json"), encoding="utf-8"))
anterior = json.load(open(os.path.join(PASTA, "resumos", "lista_anterior_derivada.json"), encoding="utf-8"))
FONTE = "Wizards of the Coast, 2026-12-14 (Commander Brackets Beta Update)"
DESBANIDAS = ["Griselbrand", "Sylvan Primordial"]

raw = open(CACHE, encoding="utf-8").read()
cache = json.loads(raw)
assert json.dumps(cache, indent=2, ensure_ascii=False) + "\n" == raw, "formato do cache mudou: ajustar o dump"


def chave(nome):
    """Chave do cache para um nome da lista oficial (face da frente de carta de 2 faces)."""
    if nome in cache:
        return nome
    achados = [k for k in cache if k.split(" // ")[0] == nome]
    assert len(achados) <= 1, (nome, achados)
    return achados[0] if achados else None


faltando = []
chaves_atual = {}
for n in atual["cartas"]:
    k = chave(n)
    if k is None:
        faltando.append(n)
    else:
        chaves_atual[n] = k
removidas = anterior["remocoes_hoje"]
chaves_removidas = {n: chave(n) for n in removidas}
if faltando:
    print("FALTAM NO CACHE (buscar no Scryfall e gravar antes de continuar, Regra 14):", faltando)
    sys.exit(2)

antes = {"true": sum(1 for v in cache.values() if v.get("game_changer") is True),
         "false": sum(1 for v in cache.values() if v.get("game_changer") is False),
         "ausente": sum(1 for v in cache.values() if "game_changer" not in v)}
set_chaves = set(chaves_atual.values())
alter = {"game_changer_mudou": [], "legalidade_mudou": []}
for k, v in cache.items():
    novo = k in set_chaves
    if v.get("game_changer") != novo:
        alter["game_changer_mudou"].append((k, v.get("game_changer", "<ausente>"), novo))
    v["game_changer"] = novo
for n, k in chaves_atual.items():
    cache[k]["game_changer_categoria"] = atual["categoria_de"][n]
    cache[k]["game_changer_fonte"] = FONTE
for n, k in chaves_removidas.items():
    if k is not None:
        cache[k].pop("game_changer_categoria", None)
        cache[k]["game_changer_fonte"] = "REMOVIDA da lista em " + FONTE
for n in DESBANIDAS:
    k = chaves_atual[n]
    leg = cache[k]["legalities"]
    if leg.get("commander") != "legal":
        alter["legalidade_mudou"].append((k, leg.get("commander"), "legal"))
        leg["commander"] = "legal"
    cache[k]["legalities_nota"] = ("commander: desbanida em 2026-12-14 (Commander Banned and Restricted Announcement); "
                                   "o Scryfall ainda mostrava 'banned' nesse dia. Fonte: " + FONTE)

depois = {"true": sum(1 for v in cache.values() if v.get("game_changer") is True),
          "false": sum(1 for v in cache.values() if v.get("game_changer") is False),
          "ausente": sum(1 for v in cache.values() if "game_changer" not in v)}
assert depois["true"] == len(set_chaves) == atual["total"] and depois["ausente"] == 0, depois
linhas = [f"cache: {len(cache)} cartas", f"antes: {antes}", f"depois: {depois}",
          f"entradas cujo game_changer mudou (incl. ausente -> False): {len(alter['game_changer_mudou'])}",
          f"  das quais viraram True: {[k for k, a, b in alter['game_changer_mudou'] if b]}",
          f"  das quais eram True e viraram False: {[k for k, a, b in alter['game_changer_mudou'] if a is True and not b]}",
          f"legalidade alterada: {alter['legalidade_mudou']}",
          f"removidas hoje presentes no cache: {[k for k in chaves_removidas.values() if k]}"]
print("\n".join(linhas))
if not DRY:
    open(CACHE, "w", encoding="utf-8").write(json.dumps(cache, indent=2, ensure_ascii=False) + "\n")
    open(os.path.join(PASTA, "resumos", "cache_alteracoes.txt"), "w", encoding="utf-8").write("\n".join(linhas) + "\n")
    print("gravado.")
