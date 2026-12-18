"""Commander Spellbook para o COMPARATIVO Vihaan (nossa lista x lista da Olivia / Commander at Home), 2026-12-10.
Reaproveita as funcoes de `spellbook-todos-os-decks-2026-10-28/orquestracao/csb_todos.py` (resolve, find, est, comp, key) e o mesmo desenho:
RESOLVE cada nome (a API ignora, sem erro, nome que nao reconhece), roda find-my-combos e estimate-bracket, e os 2 controles
(positivo: lista + Basalt Monolith + Rings of Brighthearth tem de mostrar o combo; de corte: lista + Basalt Monolith + Mind Stone NAO pode).
Uso: python3 -I csb_comparativo.py <raiz do repo> <olivia_cartas.json> <saida.json>"""
import json, os, sys
RAIZ = os.path.abspath(sys.argv[1]); OLI = sys.argv[2]; SAIDA = sys.argv[3]
sys.argv = ["csb_todos.py", RAIZ]
sys.path.insert(0, os.path.join(RAIZ, "spellbook-todos-os-decks-2026-10-28", "orquestracao"))
import csb_todos as C

CMD = "Vihaan, Goldwaker"
cmd_n, main_n = C.parse(os.path.join(RAIZ, "vihaan-goldwaker-mardu", "lista.md"))
oli = json.load(open(OLI, encoding="utf-8"))
main_o = [(c["nome"], c["main"]) for c in oli if not c["cmdr"]]
assert [n for n, _ in cmd_n] == [CMD], cmd_n
assert sum(q for _, q in main_n) == 99 and sum(q for _, q in main_o) == 99, (sum(q for _, q in main_n), sum(q for _, q in main_o))

nomes = sorted({n for n, _ in cmd_n + main_n + main_o} | {CMD, "Basalt Monolith", "Rings of Brighthearth", "Mind Stone"})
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

def roda(rotulo, main):
    body = C.comp(main, CMD)
    inc, alm = C.find(body, f"find_{rotulo}"); e = C.est(body, f"estimate_{rotulo}")
    pos = C.comp(main + [("Basalt Monolith", 1), ("Rings of Brighthearth", 1)], CMD); cor = C.comp(main + [("Basalt Monolith", 1), ("Mind Stone", 1)], CMD)
    pinc, _ = C.find(pos, f"find_{rotulo}_controle_positivo"); cinc, _ = C.find(cor, f"find_{rotulo}_controle_de_corte")
    achou = any("Basalt Monolith" in k and "Rings of Brighthearth" in k for k in pinc)
    sumiu = not any("Basalt Monolith" in k and "Rings of Brighthearth" in k for k in cinc)
    return {"rotulo": rotulo, "n_nomes_nao_reconhecidos": sum(1 for n, _ in main if res.get(n) is None), "incluidos": inc, "quase": alm, "estimate_bracket": e,
            "controle_positivo_apareceu": achou, "controle_de_corte_sumiu": sumiu}

out = {"data": "2026-12-10", "reconhece": res, "nao_reconhecidos": nao,
       "nossa": roda("nossa", main_n), "olivia": roda("olivia", main_o)}
json.dump(out, open(SAIDA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(C.RAW, open(SAIDA.replace(".json", "_RAW.json"), "w", encoding="utf-8"), ensure_ascii=False)
for k in ("nossa", "olivia"):
    o = out[k]
    print(f"== {k}: combos={len(o['incluidos'])} quase={len(o['quase'])} bracket={o['estimate_bracket']['bracketTag']} GC={o['estimate_bracket']['game_changers']} "
          f"controle+={o['controle_positivo_apareceu']} controle-corte={o['controle_de_corte_sumiu']} nao_reconhecidos={o['n_nomes_nao_reconhecidos']}")
    for kk, v in o["incluidos"].items():
        print("   ", v["bracketTag"], "|", kk, "->", "; ".join(v["produz"]))
