"""Mede, nas aberturas que o simulador do Toph de fato joga (mao mantida depois do mulligan, sementes 5.000.000+i), quantas tem fetch junto de outro terreno e quantas tem a combinacao em que a politica do T1 age
(terreno que nao da' mana neste turno + terreno que da'). O mana de cada terreno e' o MESMO que a politica usa: o ensaio a seco `_tl_dry_run` no T1 (a fetch e' medida pelo terreno que ela busca na biblioteca real).
Uso (de qualquer pasta): python3 -I mede_aberturas_fetch.py [N]   (saida em stdout; arquivada em ../resumos/aberturas_fetch.txt)"""
import importlib.util, os, random, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); DECK = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
os.chdir(DECK)
spec = importlib.util.spec_from_file_location("th_aberturas", os.path.join(DECK, "toph_goldfish_v1.py")); M = importlib.util.module_from_spec(spec); sys.modules["th_aberturas"] = M; spec.loader.exec_module(M)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
c = dict(total=0, com_terreno=0, fetch=0, fetch_e_outro=0, fetch_virado_desvirado=0, sem_fetch_virado_desvirado=0, qualquer_virado_desvirado=0)
for i in range(N):
    hand, lib, mulls = M.mulligan(random.Random(5_000_000 + i))
    s = M.GameState(hand=list(hand), library=list(lib), mulligans=mulls); s.turn = 1
    lands = [n for n in hand if n in M.LAND_NAMES]
    c["total"] += 1
    if not lands:
        continue
    c["com_terreno"] += 1
    fet = [n for n in lands if "fetch" in M.CARD_DB[n].tags]
    outros = [n for n in dict.fromkeys(lands) if n not in fet]
    if fet:
        c["fetch"] += 1
    if fet and outros:
        c["fetch_e_outro"] += 1
    mana = {n: M._tl_dry_run(s, n)[1] for n in outros}
    vir = [n for n in outros if mana[n] == 0]; des = [n for n in outros if mana[n] > 0]
    if fet and vir and des:
        c["fetch_virado_desvirado"] += 1
    if not fet and vir and des:
        c["sem_fetch_virado_desvirado"] += 1
    if vir and des:
        c["qualquer_virado_desvirado"] += 1
assert c["total"] == N and c["fetch"] > 0 and c["fetch_e_outro"] > 0 and c["fetch_virado_desvirado"] > 0 and c["sem_fetch_virado_desvirado"] > 0
p = lambda k: f"{c[k]} ({100.0 * c[k] / N:.2f}%)"
print(f"Toph: {N} aberturas (mao mantida depois do mulligan, sementes 5000000..{5_000_000 + N - 1}); mana de cada terreno medido pelo ensaio a seco do T1")
print(f"  com pelo menos 1 terreno na mao:                                   {p('com_terreno')}")
print(f"  com fetch:                                                         {p('fetch')}")
print(f"  com fetch E outro terreno (a fetch bloqueava a politica):          {p('fetch_e_outro')}")
print(f"  com fetch + terreno nao-fetch virado + terreno nao-fetch desvirado: {p('fetch_virado_desvirado')}")
print(f"  SEM fetch, com terreno virado + desvirado (onde a politica agia):  {p('sem_fetch_virado_desvirado')}")
print(f"  com terreno nao-fetch virado + desvirado (com ou sem fetch):       {p('qualquer_virado_desvirado')}")
