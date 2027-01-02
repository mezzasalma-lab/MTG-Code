"""Commander Spellbook: lista do commandertemplate x lista do repo (tom-bombadil-wubrg/lista.md), mesma data, mesmo codigo.
Segue o metodo da Regra #4 (adendo) do CLAUDE.md:
  * todo nome e' RESOLVIDO antes (GET /cards/?q=<nome>), porque a API ignora, sem erro, nome que nao reconhece;
  * controle positivo (lista + Basalt Monolith + Rings of Brighthearth: o combo deles TEM de aparecer);
  * controle de corte generico (lista + Basalt Monolith + Mind Stone: NAO pode aparecer);
  * controle de corte especifico de cada lista (tirar Clockspinning: o combo There and Back Again + Clockspinning TEM de sumir).
O codigo de http/resolve/comp/find/est e' o de game-changers/2026-12-14-atualizacao-oficial/orquestracao/csb_2026_12_14.py (copiado, para nao
executar o parse de argv dele na importacao).
Uso (da raiz do repositorio): python3 -I tom-bombadil-wubrg/resultados-ab/2026-12-14-comparacao-commandertemplate/orquestracao/spellbook_comparacao.py
Saida: dados/spellbook_comparacao.json (derivado), dados/spellbook_comparacao_raw.json.xz (respostas cruas) e resumos/spellbook_comparacao.txt.
"""
import collections, concurrent.futures as cf, json, lzma, os, re, sys, time, urllib.parse, urllib.request
os.environ.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt")
RAIZ = os.getcwd()
PASTA = os.path.join(RAIZ, "tom-bombadil-wubrg", "resultados-ab", "2026-12-14-comparacao-commandertemplate")
BASE = "https://backend.commanderspellbook.com"
DATA = "2026-12-14"


def http(url, data=None, tries=8):
    for t in range(tries):
        try:
            rq = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", "User-Agent": "MTG-Code-audit/1.0"})
            return json.load(urllib.request.urlopen(rq, timeout=240))
        except Exception:
            time.sleep(2 * (t + 1) ** 1.5)
    raise RuntimeError(url)


def resolve(n):
    try:
        d = http(BASE + "/cards/?" + urllib.parse.urlencode({"q": n, "limit": 10}))
    except RuntimeError:
        return "ERRO"
    nomes = [x["name"] for x in d["results"]]
    for x in nomes:
        if x.lower() == n.lower():
            return x
    for x in nomes:
        if x.split(" // ")[0].lower() == n.split(" // ")[0].lower():
            return x
    return None


def key(c): return " + ".join(sorted(u["card"]["name"] for u in c["uses"]))


def comp(main, commander):
    cnt = collections.Counter(main)
    return {"commanders": [{"card": commander}], "main": [{"card": c, "quantity": q} for c, q in cnt.items()]}


def pn(c): return [p["feature"]["name"] if "feature" in p else p.get("name", str(p)) for p in c.get("produces", [])]


RAW = {}


def find(body, rot):
    bruto = http(BASE + "/find-my-combos", json.dumps(body).encode())
    RAW[rot] = {"entrada": body, "resposta": bruto}
    r = bruto["results"]
    inc = {key(c): {"id": c.get("id"), "bracketTag": c.get("bracketTag"), "n_cartas": len(c["uses"]), "produz": pn(c), "prerequisitos": c.get("easyPrerequisites")} for c in r["included"]}
    alm = {key(c): {"id": c.get("id"), "bracketTag": c.get("bracketTag")} for c in r["almostIncluded"]}
    return inc, alm


def est(body, rot):
    e = http(BASE + "/estimate-bracket", json.dumps(body).encode())
    RAW[rot] = {"entrada": body, "resposta": e}
    return {"bracketTag": e["bracketTag"], "game_changers_flag_do_spellbook": [c["card"]["name"] for c in e["cards"] if c["gameChanger"]],
            "mass_land_denial": [c["card"]["name"] for c in e["cards"] if c["massLandDenial"]], "extra_turn": [c["card"]["name"] for c in e["cards"] if c["extraTurn"]],
            "combos": [{"combo": key(c["combo"]), "relevant": c["relevant"], "borderlineRelevant": c["borderlineRelevant"], "definitelyTwoCard": c["definitelyTwoCard"],
                        "arguablyTwoCard": c["arguablyTwoCard"], "speed": c["speed"], "lock": c["lock"], "tag": c["combo"].get("bracketTag")} for c in e["combos"]]}


def parse_repo():
    txt = open(os.path.join(RAIZ, "tom-bombadil-wubrg", "lista.md"), encoding="utf-8").read()
    i = txt.lower().find("## comandante")
    main = []; sec = None
    for l in txt[i:].split("\n"):
        if l.startswith("#"):
            sec = l.lstrip("# ").strip(); continue
        m = re.match(r"^\s*(\d+)\s*x?\s+(.+?)\s*$", l)
        if m and not sec.lower().startswith("comandante"):
            main += [m.group(2).strip()] * int(m.group(1))
    return main


if __name__ == "__main__":
    repo = parse_repo(); tpl = json.load(open(os.path.join(PASTA, "dados", "lista_commandertemplate_extraida.json"), encoding="utf-8"))["deck"]
    assert len(repo) == 99 and len(tpl) == 99, (len(repo), len(tpl))
    CMD = "Tom Bombadil"
    unicos = sorted(set(repo) | set(tpl) | {CMD, "Basalt Monolith", "Rings of Brighthearth", "Mind Stone"})
    res = {}
    arq_ant = os.path.join(RAIZ, "game-changers", "2026-12-14-atualizacao-oficial", "dados", "spellbook", "nomes_resolvidos.json")
    if os.path.exists(arq_ant):
        res.update({k: v for k, v in json.load(open(arq_ant, encoding="utf-8"))["reconhece"].items() if v != "ERRO"})
    herdados = sum(1 for n in unicos if n in res)
    for rodada in range(4):
        falta = [n for n in unicos if n not in res]
        if not falta: break
        print(f"resolucao rodada {rodada + 1}: {len(falta)} nomes", flush=True)
        with cf.ThreadPoolExecutor(3) as ex:
            for n, r in zip(falta, ex.map(resolve, falta)):
                if r != "ERRO": res[n] = r
    sem = [n for n in unicos if n not in res]
    assert not sem, f"{len(sem)} nomes sem resposta da API (rede): {sem[:10]}"
    nao = sorted(n for n in unicos if res.get(n) is None)
    print(f"nomes unicos: {len(unicos)} | herdados de rodada anterior: {herdados} | NAO reconhecidos: {len(nao)} {nao}", flush=True)
    assert not nao, f"nomes nao reconhecidos pelo Spellbook: {nao}"

    out = {"data": DATA, "nomes_resolvidos": {n: res[n] for n in unicos}, "nomes_nao_reconhecidos": nao, "listas": {}}
    for rot, lista in (("repo", repo), ("template", tpl)):
        body = comp(lista, CMD)
        inc, alm = find(body, f"find_{rot}"); e = est(body, f"estimate_{rot}")
        out["listas"][rot] = {"n_cartas_enviadas": sum(q["quantity"] for q in body["main"]) + 1, "incluidos": inc, "quase": alm, "estimate_bracket": e}
    # controles (aplicados a lista do template; o do repo ja' foi feito em 2026-12-14 pelo csb_2026_12_14.py, mas repito aqui com o mesmo codigo)
    ctl = {}
    for rot, lista in (("repo", repo), ("template", tpl)):
        pos, _ = find(comp(lista + ["Basalt Monolith", "Rings of Brighthearth"], CMD), f"controle_positivo_{rot}")
        cor, _ = find(comp(lista + ["Basalt Monolith", "Mind Stone"], CMD), f"controle_corte_generico_{rot}")
        sem_clock, _ = find(comp([c for c in lista if c != "Clockspinning"], CMD), f"controle_corte_sem_clockspinning_{rot}")
        ctl[rot] = {"positivo_basalt_rings_apareceu": any("Basalt Monolith" in k and "Rings of Brighthearth" in k for k in pos),
                    "corte_generico_basalt_mind_stone_ausente": not any("Basalt Monolith" in k and "Rings of Brighthearth" in k for k in cor),
                    "corte_clockspinning_tinha_o_combo_antes": any("Clockspinning" in k and "There and Back Again" in k for k in out["listas"][rot]["incluidos"]),
                    "corte_clockspinning_o_combo_sumiu": not any("Clockspinning" in k and "There and Back Again" in k for k in sem_clock)}
    out["controles"] = ctl
    for rot in ("repo", "template"):
        c = ctl[rot]
        assert c["positivo_basalt_rings_apareceu"] and c["corte_generico_basalt_mind_stone_ausente"], (rot, c)
        assert c["corte_clockspinning_tinha_o_combo_antes"] and c["corte_clockspinning_o_combo_sumiu"], (rot, c)
    json.dump(out, open(os.path.join(PASTA, "dados", "spellbook_comparacao.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with lzma.open(os.path.join(PASTA, "dados", "spellbook_comparacao_raw.json.xz"), "wt", preset=9) as fz:
        json.dump(dict(RAW), fz, ensure_ascii=False)

    L = []; P = L.append
    A = set(out["listas"]["repo"]["incluidos"]); B = set(out["listas"]["template"]["incluidos"])
    P(f"COMMANDER SPELLBOOK ({DATA}), comandante Tom Bombadil; nomes nao reconhecidos: {len(nao)}; controles: {json.dumps(ctl)}")
    for rot in ("repo", "template"):
        d = out["listas"][rot]
        P(f"\n== {rot}: {d['n_cartas_enviadas']} cartas enviadas | combos incluidos: {len(d['incluidos'])} | 'quase': {len(d['quase'])} | estimate-bracket (escala do Spellbook, pode estar na antiga): {d['estimate_bracket']['bracketTag']}")
        for k, v in sorted(d["incluidos"].items(), key=lambda kv: (kv[1]["n_cartas"], kv[0])):
            P(f"   [{v['n_cartas']} cartas, tag {v['bracketTag']}] {k} -> {', '.join(v['produz'][:6])}")
        eb = d["estimate_bracket"]
        P(f"   estimate-bracket: GC (flag do Spellbook): {eb['game_changers_flag_do_spellbook']} | MLD: {eb['mass_land_denial']} | turno extra: {eb['extra_turn']}")
        for c in eb["combos"]:
            P(f"   combo no estimate: {c['combo']} | relevant={c['relevant']} borderline={c['borderlineRelevant']} definitelyTwoCard={c['definitelyTwoCard']} arguablyTwoCard={c['arguablyTwoCard']} speed={c['speed']} lock={c['lock']} tag={c['tag']}")
    P(f"\nCOMBOS NOS DOIS: {sorted(A & B)}")
    P(f"SO NO REPO: {sorted(A - B)}")
    P(f"SO NO TEMPLATE: {sorted(B - A)}")
    open(os.path.join(PASTA, "resumos", "spellbook_comparacao.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
