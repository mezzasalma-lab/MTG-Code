"""Commander Spellbook com a LISTA ATUAL de cada deck (2026-12-14), para a revisao dos decks apos a mudanca oficial de Game Changers/Brackets.
Adaptado de spellbook-todos-os-decks-2026-10-28/orquestracao/csb_todos.py (mesma logica; leia o cabecalho dele). Diferencas:
  * inclui TODOS os `<deck>/lista.md` (47), inclusive o rat-king-verminister;
  * reaproveita os nomes ja' resolvidos em 2026-10-28 (so' resolve o que faltar), e RESOLVE os novos antes de rodar (a API ignora, sem erro, nome que nao reconhece);
  * controle positivo (lista + Basalt Monolith + Rings of Brighthearth: o combo deles TEM de aparecer) e de corte (lista + Basalt Monolith + Mind Stone: NAO pode);
  * grava em game-changers/2026-12-14-atualizacao-oficial/dados/spellbook/ (derivado `<deck>.json` + cru `<deck>.raw.json.xz`).
Uso: python3 -I csb_2026_12_14.py <raiz do repositorio> [deck ...]   (sem decks = todos; retoma o que ja' estiver gravado)
"""
import collections, concurrent.futures as cf, glob, json, lzma, os, re, sys, time, urllib.parse, urllib.request
os.environ.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt")
RAIZ = os.path.abspath(sys.argv[1]); SO = sys.argv[2:]
DATA = "2026-12-14"
PASTA = os.path.join(RAIZ, "game-changers", "2026-12-14-atualizacao-oficial", "dados", "spellbook")
ANTIGO = os.path.join(RAIZ, "spellbook-todos-os-decks-2026-10-28", "dados", "nomes_resolvidos.json")
EXCL = re.compile(r"mudan|altera|game changers|links|notas|trocas|sugest|fora do|maybe|considera|sideboard|cortad|removid", re.I)
BASE = "https://backend.commanderspellbook.com"


def http(url, data=None, tries=8):
    for t in range(tries):
        try:
            rq = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", "User-Agent": "MTG-Code-audit/1.0"})
            return json.load(urllib.request.urlopen(rq, timeout=240))
        except Exception:
            time.sleep(2 * (t + 1) ** 1.5)
    raise RuntimeError(url)


def parse(path):
    """So' o que vem depois do 1o '## Comandante' (a prosa numerada do cabecalho nao e' carta)."""
    txt = open(path, encoding="utf-8").read()
    i = txt.lower().find("## comandante")
    cmd, main = [], []; sec = None; skip = False
    for l in txt[i:].split("\n"):
        if l.startswith("#"):
            sec = l.lstrip("# ").strip(); skip = bool(EXCL.search(sec)); continue
        m = re.match(r"^\s*(\d+)\s*x?\s+(.+?)\s*$", l)
        if not m or skip: continue
        n, name = int(m.group(1)), m.group(2).strip()
        (cmd if sec.lower().startswith("comandante") else main).append((name, n))
    return cmd, main


def resolve(n):
    try:
        d = http(BASE + "/cards/?" + urllib.parse.urlencode({"q": n, "limit": 10}))
    except RuntimeError:
        return "ERRO"
    nomes = [x["name"] for x in d["results"]]
    for x in nomes:
        if x.lower() == n.lower(): return x
    for x in nomes:
        if x.split(" // ")[0].lower() == n.split(" // ")[0].lower(): return x
    return None


def key(c): return " + ".join(sorted(u["card"]["name"] for u in c["uses"]))


def comp(deck_main, commander):
    cnt = collections.Counter()
    for name, n in deck_main: cnt[name] += n
    return {"commanders": [{"card": commander}], "main": [{"card": c, "quantity": q} for c, q in cnt.items()]}


def pn(c): return [p["feature"]["name"] if "feature" in p else p.get("name", str(p)) for p in c.get("produces", [])]


RAW = {}


def find(body, rot=None):
    bruto = http(BASE + "/find-my-combos", json.dumps(body).encode())
    if rot is not None: RAW[rot] = {"entrada": body, "resposta": bruto}
    r = bruto["results"]
    inc = {key(c): {"id": c.get("id"), "bracketTag": c.get("bracketTag"), "produz": pn(c), "usa": [u["card"]["name"] for u in c["uses"]], "prerequisitos": c.get("easyPrerequisites")} for c in r["included"]}
    alm = {key(c): {"id": c.get("id"), "bracketTag": c.get("bracketTag"), "produz": pn(c)[:3]} for c in r["almostIncluded"]}
    return inc, alm


def est(body, rot=None):
    e = http(BASE + "/estimate-bracket", json.dumps(body).encode())
    if rot is not None: RAW[rot] = {"entrada": body, "resposta": e}
    return {"bracketTag": e["bracketTag"], "game_changers": [c["card"]["name"] for c in e["cards"] if c["gameChanger"]], "banidas": [c["card"]["name"] for c in e["cards"] if c["banned"]],
            "mass_land_denial": [c["card"]["name"] for c in e["cards"] if c["massLandDenial"]], "extra_turn": [c["card"]["name"] for c in e["cards"] if c["extraTurn"]],
            "combos": [{"combo": key(c["combo"]), "relevant": c["relevant"], "borderlineRelevant": c["borderlineRelevant"], "definitelyTwoCard": c["definitelyTwoCard"], "arguablyTwoCard": c["arguablyTwoCard"],
                        "speed": c["speed"], "lock": c["lock"], "tag": c["combo"].get("bracketTag")} for c in e["combos"]]}


if __name__ == "__main__":
    os.makedirs(PASTA, exist_ok=True)
    decks = sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(RAIZ, "*", "lista.md")))
    if SO: decks = [d for d in decks if d in SO]
    listas = {d: parse(os.path.join(RAIZ, d, "lista.md")) for d in decks}
    unicos = sorted({n for cmd, main in listas.values() for n, _ in cmd + main} | {"Basalt Monolith", "Rings of Brighthearth", "Mind Stone"})
    res = {}
    if os.path.exists(ANTIGO): res.update({k: v for k, v in json.load(open(ANTIGO, encoding="utf-8"))["reconhece"].items() if v != "ERRO"})
    herdados = sum(1 for n in unicos if n in res)
    arq_res = os.path.join(PASTA, "nomes_resolvidos.json")
    if os.path.exists(arq_res): res.update({k: v for k, v in json.load(open(arq_res, encoding="utf-8"))["reconhece"].items() if v != "ERRO"})
    print(f"decks: {len(decks)} | nomes unicos: {len(unicos)} | ja' resolvidos (2026-10-28 ou rodada anterior desta): {sum(1 for n in unicos if n in res)} (herdados de 10-28: {herdados})", flush=True)
    for rodada in range(4):
        falta = [n for n in unicos if n not in res]
        if not falta: break
        print(f"  rodada de resolucao {rodada + 1}: {len(falta)} nomes", flush=True)
        with cf.ThreadPoolExecutor(3) as ex:
            for n, r in zip(falta, ex.map(resolve, falta)):
                if r != "ERRO": res[n] = r
        json.dump({"data": DATA, "reconhece": res}, open(arq_res, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sem = [n for n in unicos if n not in res]
    assert not sem, f"{len(sem)} nomes sem resposta da API (rede): {sem[:10]}"
    nao = sorted(n for n in unicos if res.get(n) is None)
    json.dump({"data": DATA, "reconhece": {n: res[n] for n in unicos}}, open(arq_res, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("nomes NAO reconhecidos pelo Spellbook (total):", len(nao), nao, flush=True)

    for d in decks:
        arq = os.path.join(PASTA, f"{d}.json")
        if os.path.exists(arq) and not SO:
            print(f"{d:42s} (ja' feito)", flush=True); continue
        cmd, main = listas[d]; total = sum(n for _, n in cmd) + sum(n for _, n in main)
        opcoes = []
        for i, (c, _) in enumerate(cmd):
            outros = [(x, 1) for j, (x, _) in enumerate(cmd) if j != i]
            body = comp(main + outros, c)
            inc, alm = find(body, f"find_opcao{i}"); e = est(body, f"estimate_opcao{i}")
            opcoes.append({"comandante": c, "incluidos": inc, "quase": alm, "estimate_bracket": e})
        mc = main + [(x, 1) for x, _ in cmd[1:]]
        pos = comp(mc + [("Basalt Monolith", 1), ("Rings of Brighthearth", 1)], cmd[0][0]); cor = comp(mc + [("Basalt Monolith", 1), ("Mind Stone", 1)], cmd[0][0])
        pinc, _ = find(pos, "find_controle_positivo"); cinc, _ = find(cor, "find_controle_de_corte")
        achou = any("Basalt Monolith" in k and "Rings of Brighthearth" in k for k in pinc); sumiu = not any("Basalt Monolith" in k and "Rings of Brighthearth" in k for k in cinc)
        nr = sorted({n for n, _ in cmd + main if res.get(n) is None})
        out = {"deck": d, "data": DATA, "total_cartas_parseadas": total, "nomes_nao_reconhecidos": nr, "opcoes_de_comandante": opcoes,
               "controle_positivo_basalt_rings_apareceu": achou, "controle_de_corte_sumiu": sumiu}
        json.dump(out, open(arq, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        with lzma.open(os.path.join(PASTA, f"{d}.raw.json.xz"), "wt", preset=9) as fz:
            json.dump(dict(RAW), fz, ensure_ascii=False)
        RAW.clear()
        print(f"{d:42s} total={total:3d} combos={[len(o['incluidos']) for o in opcoes]} est={[o['estimate_bracket']['bracketTag'] for o in opcoes]} nao_reconhecidos={len(nr)} controles={achou},{sumiu}", flush=True)
    print("FIM", flush=True)
    open(os.path.join(PASTA, "FIM.txt"), "w").write("ok\n")
