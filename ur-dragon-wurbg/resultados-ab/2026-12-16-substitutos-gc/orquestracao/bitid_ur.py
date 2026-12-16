"""Bit-identidade (Regra #10): lista atual no simulador novo == snapshot anterior. Uso: python3 -I bitid_ur.py <N> [lo]   (imprime `checked X diverge Y {campos}`)."""
import sys, os, importlib.util, copy
os.chdir('/home/user/MTG-Code/ur-dragon-wurbg')
sys.path.insert(0, '/home/user/MTG-Code/ur-dragon-wurbg')
def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name]=m
    spec.loader.exec_module(m); return m
# (caminho ajustado depois da execucao: rodou com a copia do scratchpad, identica por sha256 ao snapshot arquivado em ../codigo/; a logica de comparacao nao mudou)
old = load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'codigo', 'urdragon_goldfish_v1_antes.py'), 'ur_old')
new = load('/home/user/MTG-Code/ur-dragon-wurbg/urdragon_goldfish_v1.py', 'ur_new')
N = int(sys.argv[1]); lo = int(sys.argv[2]) if len(sys.argv)>2 else 0
def view(st):
    d = {}
    for k, v in vars(st).items():
        d[k] = v
    return d
bad = 0; checked = 0; diffkeys = {}
for mode in ("std", "res"):
    for seed in range(lo, lo+N):
        if mode == "std":
            a = old.simulate_one(seed, turns=8); b = new.simulate_one(seed, turns=8)
        else:
            a = old.simulate_one_with_interaction(seed, 8, None) if hasattr(old,'simulate_one_with_interaction') else None
            b = new.simulate_one_with_interaction(seed, 8, None)
        import random
        def norm(v):
            return v.getstate() if isinstance(v, random.Random) else v
        va, vb = vars(a), vars(b)
        diff = [k for k in va if k in vb and norm(va[k]) != norm(vb[k])]
        checked += 1
        if diff:
            bad += 1
            for k in diff: diffkeys[k] = diffkeys.get(k,0)+1
            if bad <= 3: print("DIFF", mode, seed, diff[:6])
print("checked", checked, "diverge", bad, diffkeys)
