"""Commander Spellbook para a avaliacao de TROCAS entre a nossa lista e a da Olivia (2026-12-10).
Reaproveita csb_todos.py (resolve, comp, find, est). RESOLVE todo nome antes (a API ignora, sem erro, nome nao reconhecido) e roda os 2 controles
(positivo: lista + Basalt Monolith + Rings of Brighthearth mostra o combo; de corte: lista + Basalt Monolith + Mind Stone NAO mostra).
Uso: python3 -I csb_trocas.py <raiz> <olivia_cartas.json> <saida.json> <cenarios.json>
cenarios.json: {"rotulo": {"base": "nossa"|"olivia", "mais": [...nomes], "menos": [...nomes], "controles": true|false}}"""
import json, os, re, sys
RAIZ = os.path.abspath(sys.argv[1]); OLI = sys.argv[2]; SAIDA = sys.argv[3]; CEN = json.load(open(sys.argv[4], encoding="utf-8"))
sys.argv = ["csb_todos.py", RAIZ]
sys.path.insert(0, os.path.join(RAIZ, "spellbook-todos-os-decks-2026-10-28", "orquestracao"))
import csb_todos as C
CMD = "Vihaan, Goldwaker"
_, main_n = C.parse(os.path.join(RAIZ, "vihaan-goldwaker-mardu", "lista.md"))
oli = json.load(open(OLI, encoding="utf-8"))
main_o = [(c["nome"], c["main"]) for c in oli if not c["cmdr"]]
BASE = {"nossa": main_n, "olivia": main_o}
cache = json.load(open(f"{RAIZ}/scryfall-cache/oracle-cache.json", encoding="utf-8"))
def e_terreno(n): return "Land" in (cache[n]["type_line"] or "").split(" // ")[0]
nomes = set(n for n, _ in main_n + main_o) | {CMD, "Basalt Monolith", "Rings of Brighthearth", "Mind Stone"}
for v in CEN.values(): nomes |= set(v.get("mais", [])) | set(v.get("menos", []))
nomes = sorted(nomes)
assert all(n in cache for n in nomes if n not in ("Basalt Monolith", "Rings of Brighthearth", "Mind Stone")), [n for n in nomes if n not in cache]
res = {}
for rodada in range(4):
    falta = [n for n in nomes if n not in res]
    if not falta: break
    for n in falta:
        r = C.resolve(n)
        if r != "ERRO": res[n] = r
assert all(n in res for n in nomes), [n for n in nomes if n not in res]
nao = sorted(n for n, r in res.items() if r is None)
print("nomes a resolver:", len(nomes), "| NAO reconhecidos:", nao, flush=True)
assert not nao, nao
def lista(c):
    main = [(n, q) for n, q in BASE[c["base"]] if n not in set(c.get("menos", []))]
    ja = {n for n, _ in main}
    main += [(n, 1) for n in c.get("mais", []) if n not in ja]
    return main
out = {"data": "2026-12-10", "reconhece": res, "nao_reconhecidos": nao, "cenarios": {}}
for rot, c in CEN.items():
    main = lista(c); body = C.comp(main, CMD)
    inc, alm = C.find(body, f"find_{rot}"); e = C.est(body, f"estimate_{rot}")
    r = {"base": c["base"], "mais": c.get("mais", []), "menos": c.get("menos", []), "n_cartas": sum(q for _, q in main),
         "incluidos": inc, "quase": alm, "estimate_bracket": e}
    if c.get("controles", True):
        pos = C.comp(main + [("Basalt Monolith", 1), ("Rings of Brighthearth", 1)], CMD); cor = C.comp(main + [("Basalt Monolith", 1), ("Mind Stone", 1)], CMD)
        pinc, _ = C.find(pos, f"find_{rot}_cpos"); cinc, _ = C.find(cor, f"find_{rot}_ccorte")
        r["controle_positivo_apareceu"] = any("Basalt Monolith" in k and "Rings of Brighthearth" in k for k in pinc)
        r["controle_de_corte_sumiu"] = not any("Basalt Monolith" in k and "Rings of Brighthearth" in k for k in cinc)
    out["cenarios"][rot] = r
    print(f"== {rot}: cartas={r['n_cartas']} combos={len(inc)} quase={len(alm)} tag={e['bracketTag']} GC={e['game_changers']} "
          f"ctrl+={r.get('controle_positivo_apareceu')} ctrl-corte={r.get('controle_de_corte_sumiu')}", flush=True)
    json.dump(out, open(SAIDA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(C.RAW, open(SAIDA.replace(".json", "_RAW.json"), "w", encoding="utf-8"), ensure_ascii=False)
