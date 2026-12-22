"""Bit-identidade da lista atual da Prismatic Bridge: simulador novo (com os registros de candidatas) x snapshot de antes (`../codigo/prismatic_bridge_goldfish_v1_antes.py`), estado final campo a campo,
`simulate_one(3_000_000+i, 10, False)` (padrao) e `simulate_one_with_interaction(6_000_000+i, 10, False)` (resiliencia), i = lo..lo+N-1. Uso: python3 -I bitid_pb.py <N> [lo]. Imprime `checked X diverge Y {campos}`;
o esperado e' diverge 0 com checked > 0 (nao vacuo). Copia do script usado na rodada (o original rodou da pasta temporaria da sessao com o caminho do snapshot la')."""
import sys, os, importlib.util, random, dataclasses
D = '/home/user/MTG-Code/prismatic-bridge-wurbg'
os.chdir(D); sys.path.insert(0, D)
def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m
    spec.loader.exec_module(m); return m
old = load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'codigo', 'prismatic_bridge_goldfish_v1_antes.py'), 'pb_old')
new = load(D + '/prismatic_bridge_goldfish_v1.py', 'pb_new')
N = int(sys.argv[1]); lo = int(sys.argv[2]) if len(sys.argv) > 2 else 0
def norm(v):
    if isinstance(v, random.Random): return v.getstate()
    if dataclasses.is_dataclass(v) and not isinstance(v, type):
        return (type(v).__name__, tuple((f.name, norm(getattr(v, f.name))) for f in dataclasses.fields(v)))
    if isinstance(v, (list, tuple)): return tuple(norm(x) for x in v)
    if isinstance(v, dict): return tuple(sorted(((repr(k), norm(x)) for k, x in v.items())))
    if isinstance(v, (set, frozenset)): return tuple(sorted(repr(norm(x)) for x in v))
    return v
bad = 0; checked = 0; diffkeys = {}
for mode in ("std", "res"):
    for i in range(lo, lo + N):
        if mode == "std":
            a = old.simulate_one(3_000_000 + i, 10, False); b = new.simulate_one(3_000_000 + i, 10, False)
            diff = [k for k in set(a) | set(b) if norm(a.get(k)) != norm(b.get(k))]
        else:
            a = old.simulate_one_with_interaction(6_000_000 + i, 10, False); b = new.simulate_one_with_interaction(6_000_000 + i, 10, False)
            va, vb = vars(a), vars(b)
            diff = [k for k in va if k in vb and norm(va[k]) != norm(vb[k])]
        checked += 1
        if diff:
            bad += 1
            for k in diff: diffkeys[k] = diffkeys.get(k, 0) + 1
            if bad <= 3: print("DIFF", mode, i, diff[:6])
print("checked", checked, "diverge", bad, diffkeys)
