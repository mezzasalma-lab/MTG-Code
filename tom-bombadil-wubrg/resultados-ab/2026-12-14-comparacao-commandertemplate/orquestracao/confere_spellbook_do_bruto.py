"""Refaz, so' a partir das respostas CRUAS arquivadas (dados/*_raw.json.xz), os conjuntos de combos de dados/spellbook_comparacao.json e
dados/spellbook_adicoes.json e compara. Nao chama a API. Falha se algum grupo comparado for vazio (verificacao vazia e' vacua).
Uso (da raiz): python3 -I tom-bombadil-wubrg/resultados-ab/2026-12-14-comparacao-commandertemplate/orquestracao/confere_spellbook_do_bruto.py
"""
import json, lzma, os
PASTA = os.path.join(os.getcwd(), "tom-bombadil-wubrg", "resultados-ab", "2026-12-14-comparacao-commandertemplate")
key = lambda c: " + ".join(sorted(u["card"]["name"] for u in c["uses"]))
comb = lambda raw, rot: {key(c) for c in raw[rot]["resposta"]["results"]["included"]}
ra = json.load(lzma.open(os.path.join(PASTA, "dados", "spellbook_comparacao_raw.json.xz"), "rt"))
rb = json.load(lzma.open(os.path.join(PASTA, "dados", "spellbook_adicoes_raw.json.xz"), "rt"))
ja = json.load(open(os.path.join(PASTA, "dados", "spellbook_comparacao.json"), encoding="utf-8"))
jb = json.load(open(os.path.join(PASTA, "dados", "spellbook_adicoes.json"), encoding="utf-8"))
ok = 0
for rot in ("repo", "template"):
    do_bruto = comb(ra, f"find_{rot}"); do_json = set(ja["listas"][rot]["incluidos"])
    assert do_bruto == do_json and len(do_bruto) > 0, (rot, do_bruto ^ do_json); ok += 1
    # o corpo enviado tinha de ter 99 cartas + o comandante
    n = sum(q["quantity"] for q in ra[f"find_{rot}"]["entrada"]["main"]) + len(ra[f"find_{rot}"]["entrada"]["commanders"])
    assert n == 100, (rot, n); ok += 1
base = set(jb["base"]); assert base == comb(rb, "linha_de_base_repo") == set(ja["listas"]["repo"]["incluidos"]) and len(base) > 0; ok += 1
nadd = 0
for nome, d in jb["adicoes"].items():
    do_bruto = comb(rb, f"add_{nome}")
    assert do_bruto - base == set(d["novos"]) and base <= do_bruto, nome
    nadd += 1; ok += 1
assert nadd == 45, nadd
assert any(d["novos"] for d in jb["adicoes"].values()), "nenhuma adicao criou combo: suspeito"
print(f"confere_spellbook_do_bruto: {ok} conferencias ok ({nadd} adicoes)")
