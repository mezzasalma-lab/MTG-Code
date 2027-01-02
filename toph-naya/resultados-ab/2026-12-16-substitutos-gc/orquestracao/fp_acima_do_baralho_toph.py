import sys, collections
sys.path.insert(0, ".")
import abgen
m = abgen.carrega("/home/user/MTG-Code/toph-naya/toph_goldfish_v1.py", "tophfp", "/home/user/MTG-Code/toph-naya")
base = collections.Counter(getattr(m, "BASE_LIBRARY", []) or [])
nm_cnt = collections.Counter(); tok_cnt = collections.Counter(); total = 0; viol = 0
for sd in range(5000000, 5000300):
    r = abgen.chama(m, "padrao", sd, 8, None)
    est = r[0] if isinstance(r, tuple) else r
    z = abgen._zonas(est)
    over = [nm for nm, c in z.items() if nm in base and base[nm] >= 1 and nm not in ("Forest","Island","Swamp","Mountain","Plains") and c > base[nm]]
    total += 1
    if over:
        viol += 1
        for nm in over: nm_cnt[nm] += 1
        toks = collections.Counter(p.card.name for p in getattr(est, "battlefield", []) if getattr(p, "is_token", False) and p.card.name in over)
        for nm in over: tok_cnt[nm] += 1 if toks.get(nm) else 0
print("jogos", total, "violacoes", viol)
print("por carta (jogos):", nm_cnt.most_common(8))
print("dessas, jogos com cópia is_token=True em campo com o mesmo nome:", [(nm, tok_cnt[nm], n) for nm, n in nm_cnt.most_common(8)])
