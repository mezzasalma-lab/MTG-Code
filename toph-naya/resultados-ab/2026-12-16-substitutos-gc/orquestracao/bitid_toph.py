import sys, os, importlib.util, random
os.chdir('/home/user/MTG-Code/toph-naya')
sys.path.insert(0, '/home/user/MTG-Code/toph-naya')
def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m
    spec.loader.exec_module(m); return m
old = load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'codigo', 'toph_goldfish_v1_antes.py'), 'toph_old')
new = load('/home/user/MTG-Code/toph-naya/toph_goldfish_v1.py', 'toph_new')
N = int(sys.argv[1]); lo = int(sys.argv[2]) if len(sys.argv) > 2 else 0
import dataclasses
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
    for seed in range(lo, lo + N):
        if mode == "std":
            (a, la), (b, lb) = old.simulate_one(seed, turns=8), new.simulate_one(seed, turns=8)
        else:
            (a, la), (b, lb) = old.simulate_one_with_interaction(seed, 8, None), new.simulate_one_with_interaction(seed, 8, None)
        va, vb = vars(a), vars(b)
        diff = [k for k in va if k in vb and norm(va[k]) != norm(vb[k])]
        if la != lb: diff.append("<log>")
        checked += 1
        if diff:
            bad += 1
            for k in diff: diffkeys[k] = diffkeys.get(k, 0) + 1
            if bad <= 3: print("DIFF", mode, seed, diff[:6])
print("checked", checked, "diverge", bad, diffkeys)
