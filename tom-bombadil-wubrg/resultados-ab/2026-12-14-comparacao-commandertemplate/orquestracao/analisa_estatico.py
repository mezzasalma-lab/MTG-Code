"""Comparacao estatica: lista do commandertemplate ("Ho, Tom Bombadillo!") x tom-bombadil-wubrg/lista.md.
Tudo e' lido do cache de oraculo do repositorio (scryfall-cache/oracle-cache.json) e da lista vigente de Game Changers
(game-changers/lista-vigente.json); nada de memoria.
Uso (da raiz do repositorio): python3 -I tom-bombadil-wubrg/resultados-ab/2026-12-14-comparacao-commandertemplate/orquestracao/analisa_estatico.py
Saida: resumos/estatico.json e resumos/estatico.txt (a mesma coisa em texto).
"""
import collections, json, os, re, sys

RAIZ = os.getcwd()
PASTA = os.path.join(RAIZ, "tom-bombadil-wubrg", "resultados-ab", "2026-12-14-comparacao-commandertemplate")
cache = json.load(open(os.path.join(RAIZ, "scryfall-cache", "oracle-cache.json"), encoding="utf-8"))
gc = json.load(open(os.path.join(RAIZ, "game-changers", "lista-vigente.json"), encoding="utf-8"))
GC = {c["nome"]: c["categoria"] for c in gc["cartas"]}
assert len(GC) == 59, len(GC)
tpl = json.load(open(os.path.join(PASTA, "dados", "lista_commandertemplate_extraida.json"), encoding="utf-8"))
assert len(tpl["deck"]) == 99 and len(tpl["maybe"]) == 62, (len(tpl["deck"]), len(tpl["maybe"]))

# indice do cache por nome completo e por nome da frente
idx = {}
for k, v in cache.items():
    idx[k] = k
    idx.setdefault(k.split(" // ")[0], k)


def get(n):
    k = idx.get(n) or idx.get(n.split(" // ")[0])
    assert k, f"sem entrada no cache: {n}"
    v = cache[k]
    assert v.get("oracle_text"), f"oracle_text vazio: {k}"
    return k, v


def parse_repo():
    txt = open(os.path.join(RAIZ, "tom-bombadil-wubrg", "lista.md"), encoding="utf-8").read()
    i = txt.lower().find("## comandante")
    cmd, main = [], []
    sec = None
    for l in txt[i:].split("\n"):
        if l.startswith("#"):
            sec = l.lstrip("# ").strip(); continue
        m = re.match(r"^\s*(\d+)\s*x?\s+(.+?)\s*$", l)
        if not m:
            continue
        n, name = int(m.group(1)), m.group(2).strip()
        (cmd if sec.lower().startswith("comandante") else main).extend([name] * n)
    return cmd, main


repo_cmd, repo_main = parse_repo()
assert repo_cmd == ["Tom Bombadil"], repo_cmd
assert len(repo_main) == 99, len(repo_main)
tpl_main = tpl["deck"]

TIPOS = ["Land", "Creature", "Enchantment", "Artifact", "Instant", "Sorcery", "Planeswalker", "Saga"]
TURNO_EXTRA = re.compile(r"extra turn|additional turn", re.I)
MLD = re.compile(r"destroy (all|each) (land|nonbasic land)|(land|lands) .{0,40}(don't untap|doesn't untap|can't untap)|each player sacrifices .{0,20}land|destroy target land|exile target land|(destroy|exile|sacrifice) .{0,12}(land)", re.I)


def descreve(lista):
    out = {"cartas": []}
    ct = collections.Counter(); mvs = []; gcs = []; pfm = []; extra = []; mld = []
    for n in lista:
        k, v = get(n)
        tl = v.get("type_line", "")
        is_land = "Land" in tl.split("—")[0]
        for t in TIPOS:
            if (t == "Saga" and "Saga" in tl) or (t != "Saga" and t in tl.split("—")[0]):
                ct[t] += 1
        # MDFC cujo 1o face nao e' terreno conta como magia aqui; terreno so' se a frente for terreno
        mv = v.get("cmc", v.get("mv"))
        if not is_land and mv is not None:
            mvs.append(mv)
        gname = k if k in GC else (k.split(" // ")[0] if k.split(" // ")[0] in GC else None)
        if gname:
            gcs.append(gname)
            if GC[gname] == "Permanent Fast Mana":
                pfm.append(gname)
        if TURNO_EXTRA.search(v["oracle_text"]):
            extra.append(k)
        if MLD.search(v["oracle_text"]) and not is_land:
            mld.append(k)
        out["cartas"].append({"nome": n, "chave_cache": k, "type_line": tl, "mv": mv, "gc": gname, "gc_categoria": GC.get(gname) if gname else None})
    out["tipos"] = dict(ct)
    out["n_nao_terreno"] = len(mvs)
    out["mv_medio_nao_terreno"] = round(sum(mvs) / len(mvs), 3) if mvs else None
    out["game_changers"] = gcs
    out["permanent_fast_mana"] = pfm
    out["regex_turno_extra"] = extra
    out["regex_mass_land_denial_triagem"] = mld
    return out


R = descreve(repo_main)
T = descreve(tpl_main)

fr = lambda x: x.split(" // ")[0]
rset = {fr(n) for n in repo_main}; tset = {fr(n) for n in tpl_main}
assert len(rset) == 99 and len(tset) == 99, (len(rset), len(tset))
comum = sorted(rset & tset); so_repo = sorted(rset - tset); so_tpl = sorted(tset - rset)
assert len(comum) + len(so_repo) == 99 and len(comum) + len(so_tpl) == 99

# o JSON de comparacao ja arquivado precisa bater com o que calculo agora (checagem contra vacuidade)
arq = json.load(open(os.path.join(PASTA, "dados", "diff_por_nome_frente.json"), encoding="utf-8"))
assert sorted(arq["only_repo"]) == so_repo, "diff arquivado diverge (so repo)"
assert sorted(arq["only_tpl"]) == so_tpl, "diff arquivado diverge (so template)"

# cartas que o template tem no maybeboard e que estao na lista do repo (para saber o que o dono do template considerou e cortou)
maybe_fr = [fr(n) for n in tpl["maybe"]]
maybe_no_repo = sorted(n for n in maybe_fr if n in rset)

res = {"repo": R, "template": T, "comum": comum, "so_repo": so_repo, "so_template": so_tpl, "maybe_template_que_estao_no_repo": maybe_no_repo,
       "contagens": {"comum": len(comum), "so_repo": len(so_repo), "so_template": len(so_tpl)}}
os.makedirs(os.path.join(PASTA, "resumos"), exist_ok=True)
json.dump(res, open(os.path.join(PASTA, "resumos", "estatico.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

L = []
P = L.append
P("COMPARACAO ESTATICA (cache de oraculo + lista-vigente de Game Changers de 2026-12-14)")
P(f"em comum (nome da frente, sem comandante): {len(comum)} | so no repo: {len(so_repo)} | so no template: {len(so_tpl)}")
for rot, D in (("REPO tom-bombadil-wubrg/lista.md", R), ("TEMPLATE commandertemplate", T)):
    P(f"\n== {rot} (99 cartas fora o comandante)")
    P("tipos (uma carta pode contar em mais de um): " + ", ".join(f"{t} {D['tipos'].get(t, 0)}" for t in TIPOS))
    P(f"nao-terrenos: {D['n_nao_terreno']} | MV medio dos nao-terrenos: {D['mv_medio_nao_terreno']}")
    P(f"Game Changers (lista vigente): {len(D['game_changers'])} -> {D['game_changers']}")
    P(f"Permanent Fast Mana entre eles: {len(D['permanent_fast_mana'])} -> {D['permanent_fast_mana']}")
    P(f"regex turno extra (triagem): {D['regex_turno_extra']}")
    P(f"regex mass land denial (triagem, ler a mao): {D['regex_mass_land_denial_triagem']}")
P("\nSO NO REPO (" + str(len(so_repo)) + "): " + "; ".join(so_repo))
P("\nSO NO TEMPLATE (" + str(len(so_tpl)) + "): " + "; ".join(so_tpl))
P("\nmaybeboard do template que ESTA na lista do repo: " + "; ".join(maybe_no_repo))
open(os.path.join(PASTA, "resumos", "estatico.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
