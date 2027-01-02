"""Commander Spellbook: para CADA carta que so' o template tem (45), o que muda nos combos se ela fosse ADICIONADA a lista do repo
(consulta hipotetica; nenhuma lista foi alterada). Mesmo codigo e mesmos nomes resolvidos de spellbook_comparacao.py.
Controle: a linha de base (lista do repo sem adicao) tem de dar o mesmo conjunto de combos de spellbook_comparacao.json; adicionar Basalt Monolith +
Rings of Brighthearth tem de fazer o combo deles aparecer (controle positivo da API nesta mesma execucao).
Uso (da raiz): python3 -I tom-bombadil-wubrg/resultados-ab/2026-12-14-comparacao-commandertemplate/orquestracao/spellbook_adicoes.py
Saida: dados/spellbook_adicoes.json, dados/spellbook_adicoes_raw.json.xz, resumos/spellbook_adicoes.txt
"""
import concurrent.futures as cf, json, lzma, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spellbook_comparacao as sc   # so' define funcoes; o corpo roda sob __main__

RAIZ = os.getcwd()
PASTA = sc.PASTA
base = json.load(open(os.path.join(PASTA, "dados", "spellbook_comparacao.json"), encoding="utf-8"))
est = json.load(open(os.path.join(PASTA, "resumos", "estatico.json"), encoding="utf-8"))
res = base["nomes_resolvidos"]
repo = sc.parse_repo()
CMD = "Tom Bombadil"
tpl = json.load(open(os.path.join(PASTA, "dados", "lista_commandertemplate_extraida.json"), encoding="utf-8"))["deck"]
fr = lambda x: x.split(" // ")[0]
# nome completo (como o template escreve) das cartas so' do template
so_tpl = [n for n in tpl if fr(n) in set(est["so_template"])]
assert len(so_tpl) == 45, len(so_tpl)
ok = [n for n in so_tpl if res.get(n)]
assert len(ok) == 45, [n for n in so_tpl if not res.get(n)]
base_combos = set(base["listas"]["repo"]["incluidos"])


def um(n):
    inc, _ = sc.find(sc.comp(repo + [n], CMD), f"add_{n}")
    return n, inc


with cf.ThreadPoolExecutor(3) as ex:
    out = list(ex.map(um, so_tpl))
# controle positivo e de linha de base desta execucao
pos, _ = sc.find(sc.comp(repo + ["Basalt Monolith", "Rings of Brighthearth"], CMD), "controle_positivo_adicoes")
assert any("Basalt Monolith" in k and "Rings of Brighthearth" in k for k in pos), "controle positivo falhou"
b0, _ = sc.find(sc.comp(repo, CMD), "linha_de_base_repo")
assert set(b0) == base_combos, (sorted(b0), sorted(base_combos))
L = ["ADICAO HIPOTETICA de cada carta so' do template a lista do repo (Commander Spellbook, 2026-12-14); linha de base = " + str(sorted(base_combos))]
res_json = {}
for n, inc in out:
    novos = {k: v for k, v in inc.items() if k not in base_combos}
    sumiram = sorted(base_combos - set(inc))
    assert not sumiram, (n, sumiram)   # adicionar uma carta nunca pode fazer sumir combo
    res_json[n] = {"novos": novos}
    if novos:
        L.append(f"{n}: " + " | ".join(f"[{v['n_cartas']} cartas, tag {v['bracketTag']}] {k}" for k, v in sorted(novos.items())))
semcombo = [n for n, inc in out if set(inc) == base_combos]
L.append(f"\nsem combo novo ({len(semcombo)}): " + "; ".join(semcombo))
assert len(semcombo) + sum(1 for n in res_json if res_json[n]["novos"]) == 45
json.dump({"data": sc.DATA, "base": sorted(base_combos), "adicoes": res_json}, open(os.path.join(PASTA, "dados", "spellbook_adicoes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
with lzma.open(os.path.join(PASTA, "dados", "spellbook_adicoes_raw.json.xz"), "wt", preset=9) as fz:
    json.dump(dict(sc.RAW), fz, ensure_ascii=False)
open(os.path.join(PASTA, "resumos", "spellbook_adicoes.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
