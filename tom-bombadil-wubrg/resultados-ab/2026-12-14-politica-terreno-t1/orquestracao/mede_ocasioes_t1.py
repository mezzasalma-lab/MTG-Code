"""Medicao DESCRITIVA da politica do T1 no Tom Bombadil: em N partidas de 1 turno (sementes 1_000_000+i), quantas vezes ha' terreno virado E desvirado na mao (a ocasiao em que a politica decide) e em
quantas a politica joga um terreno DIFERENTE do que o `play_land` antigo jogaria (o `default`), com o que cada lado deixa de soltar da mao (ensaio a seco). Nao altera o simulador (embrulha `_t1_land_pick`).
Uso: python3 -I mede_ocasioes_t1.py [N]   (de qualquer pasta)"""
import importlib.util, os, sys, json
from collections import Counter
AQUI = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
os.chdir(DECK)
spec = importlib.util.spec_from_file_location("tmm", os.path.join(DECK, "tom_goldfish_v1.py"))
M = importlib.util.module_from_spec(spec); sys.modules["tmm"] = M; spec.loader.exec_module(M)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 10000; S0 = 1_000_000
orig = M._t1_land_pick
chamadas = [0]; com_dois_tipos = [0]; rec = []
def wrap(state, default):
    chamadas[0] += 1
    cand = [n for n in dict.fromkeys(c for c in state.hand if c in M.LAND_NAMES) if not (n in M.FETCHES and M.fetch_target(state, n) is None)]
    info = {n: M._t1_dry_run(state, n) for n in cand}
    tapped = [n for n in cand if info[n][1] == 0]; untapped = [n for n in cand if info[n][1] > 0]
    if len(cand) >= 2 and tapped and untapped:
        com_dois_tipos[0] += 1
    p = orig(state, default)
    if p != default:
        rec.append((("novo joga virado" if p in tapped else "novo joga desvirado"), ("antigo era virado" if default in tapped else "antigo era desvirado"),
                    tuple(sorted((info[default][0] - info[p][0]).elements())), tuple(sorted((info[p][0] - info[default][0]).elements()))))
    return p
M._t1_land_pick = wrap
com_terreno = com_ocasiao = 0
for i in range(N):
    chamadas[0] = 0; antes = com_dois_tipos[0]
    M.simulate_one(S0 + i, turns=1)
    com_terreno += chamadas[0] > 0
    com_ocasiao += com_dois_tipos[0] > antes
assert com_ocasiao > 0 and rec, "medicao vacua"
print(json.dumps({"N": N, "partidas_com_terreno_na_mao_no_T1": com_terreno, "partidas_com_virado_e_desvirado": com_ocasiao, "pct_ocasiao": round(100 * com_ocasiao / N, 2),
                  "partidas_em_que_a_politica_difere": len(rec), "pct_difere": round(100 * len(rec) / N, 2)}))
print("(novo, antigo):", Counter((a, b) for a, b, _, _ in rec).most_common())
print("o antigo liberava e o novo nao:", Counter(x for _, _, x, _ in rec).most_common(12))
print("o novo liberava e o antigo nao:", Counter(y for _, _, _, y in rec).most_common(12))
