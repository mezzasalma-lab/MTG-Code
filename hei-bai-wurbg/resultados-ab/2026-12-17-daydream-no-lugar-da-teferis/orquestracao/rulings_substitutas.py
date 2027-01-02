"""Baixa os RULINGS (Scryfall `rulings_uri`) de cada candidata desta rodada e os guarda em `../dados/rulings_substitutas.json` + `../resumos/rulings_substitutas.md` (Regra #3 do CLAUDE.md:
ler a ruling, nao so' o oraculo). Uso: python3 -I rulings_candidatas.py "Nome 1" "Nome 2" ...  (sem argumentos = as candidatas de `VARIANTES` do `ab_*.py` da pasta, sem os controles)."""
import json, os, sys, time, urllib.parse
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from scry import _curl
nomes = sys.argv[1:]
if not nomes:
    import glob, importlib
    mod = [os.path.basename(p)[:-3] for p in glob.glob(os.path.join(AQUI, "ab_p*.py")) + glob.glob(os.path.join(AQUI, "ab_toph.py"))][0]
    M = importlib.import_module(mod)
    nomes = sorted({e for e, fl in M.VARIANTES.values() if e and not e.startswith("Control")})
out, md = {}, []
for n in nomes:
    c = _curl(["https://api.scryfall.com/cards/named?exact=" + urllib.parse.quote(n)])
    r = _curl([c["rulings_uri"]])["data"]
    out[n] = [{"data": x["published_at"], "fonte": x["source"], "texto": x["comment"]} for x in r]
    md.append(f"## {n} ({len(r)} rulings)\n")
    md += [f"- {x['published_at']}: {x['comment']}" for x in r] or ["- (nenhum ruling)"]
    md.append("")
    time.sleep(0.15)
json.dump(out, open(os.path.join(AQUI, "..", "dados", "rulings_substitutas.json"), "w"), ensure_ascii=False, indent=1)
open(os.path.join(AQUI, "..", "resumos", "rulings_substitutas.md"), "w").write("\n".join(md) + "\n")
print({k: len(v) for k, v in out.items()})
