"""Commander Spellbook antes/depois de cada troca Mana Drain -> candidata na Prismatic Bridge (2026-12-16). Metodo da Regra #4 (adendo) do CLAUDE.md:
  * todo nome e' RESOLVIDO antes (GET /cards/?q=<nome>), porque a API ignora, sem erro, nome que nao reconhece; o resultado vai para o arquivo de dados;
  * linha de base = lista atual (com a Mana Drain); cada variante = a mesma lista com a Mana Drain trocada pela candidata;
  * controle positivo da API: lista + Basalt Monolith + Rings of Brighthearth (o combo deles TEM de aparecer);
  * controle de corte especifico: tirar a The Chain Veil da lista TEM de fazer sumir os combos dela (Teferi, Temporal Archmage / Teferi, Who Slows the Sunset + The Chain Veil);
  * controle de corte generico: lista + Ghostly Prison + Sphere of Safety (duas cartas brancas sem relacao) NAO pode criar combo novo.
  A carta "Control Dead Card" e' um controle SINTETICO do simulador (nao existe): fica de fora do Spellbook.
O codigo de http/resolve/comp/find e' o de toph-naya/resultados-ab/2026-12-16-substitutos-gc/orquestracao/spellbook_substitutos_toph.py (copiado e adaptado).
A flag `gameChanger` do Spellbook estava na lista ANTIGA em 2026-12-14 (Regra 24): aqui so' o conjunto de combos e' usado; Game Changers e Brackets vem de `game-changers/lista-vigente.json`.
Uso (da raiz do repositorio): PYTHONHASHSEED=0 python3 prismatic-bridge-wurbg/resultados-ab/2026-12-16-substitutos-gc/orquestracao/spellbook_substitutos_pb.py
Saida: dados/spellbook_substitutos_pb.json (derivado), dados/spellbook_substitutos_pb_raw.json.xz (respostas cruas), resumos/spellbook_substitutos_pb.txt."""
import collections, concurrent.futures as cf, json, lzma, os, re, sys, time, urllib.parse, urllib.request
os.environ.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt")
RAIZ = os.getcwd()
PASTA = os.path.join(RAIZ, "prismatic-bridge-wurbg", "resultados-ab", "2026-12-16-substitutos-gc")
BASE = "https://backend.commanderspellbook.com"
DATA = "2026-12-16"
CMD = "Esika, God of the Tree // The Prismatic Bridge"
SAI = "Mana Drain"
sys.path.insert(0, os.path.join(PASTA, "orquestracao"))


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
    inc = {key(c): {"id": c.get("id"), "bracketTag": c.get("bracketTag"), "n_cartas": len(c["uses"]), "produz": pn(c)} for c in r["included"]}
    return inc


def parse_repo():
    """Lista atual = a do simulador (`build_decklist`); conferida contra a `lista.md` (mesmo conjunto de nomes)."""
    sys.path.insert(0, os.path.join(RAIZ, "prismatic-bridge-wurbg"))
    os.chdir(os.path.join(RAIZ, "prismatic-bridge-wurbg"))
    import prismatic_bridge_goldfish_v1 as pb
    main = pb.parse_decklist(pb.build_decklist(False))
    txt = open(os.path.join(RAIZ, "prismatic-bridge-wurbg", "lista.md"), encoding="utf-8").read()
    md = sorted(m.group(1).strip() for l in txt.split("\n") for m in [re.match(r"^1 (.+?)\s*$", l)] if m and m.group(1).strip() != CMD)
    assert md == sorted(main), (set(md) ^ set(main))
    os.chdir(RAIZ)
    return main


def troca(lista, entra):
    out = list(lista)
    out[out.index(SAI)] = entra     # mesma posicao (irrelevante para o Spellbook, mas igual ao A/B)
    return out


if __name__ == "__main__":
    import ab_pb as U      # so' para ler VARIANTES; o corpo do A/B roda sob __main__
    lista = parse_repo()
    assert len(lista) == 99 and SAI in lista, (len(lista), SAI in lista)
    cand = sorted({n for v, (n, _) in U.VARIANTES.items() if n and n != "Control Dead Card"})
    unicos = sorted(set(lista) | set(cand) | {CMD, "Basalt Monolith", "Rings of Brighthearth", "Ghostly Prison", "Sphere of Safety"})
    res = {}
    arq_ant = os.path.join(RAIZ, "game-changers", "2026-12-14-atualizacao-oficial", "dados", "spellbook", "nomes_resolvidos.json")
    if os.path.exists(arq_ant):
        res.update({k: v for k, v in json.load(open(arq_ant, encoding="utf-8"))["reconhece"].items() if v != "ERRO"})
    herdados = sum(1 for n in unicos if n in res)
    for rodada in range(4):
        falta = [n for n in unicos if n not in res]
        if not falta:
            break
        print(f"resolucao rodada {rodada + 1}: {len(falta)} nomes", flush=True)
        with cf.ThreadPoolExecutor(3) as ex:
            for n, r in zip(falta, ex.map(resolve, falta)):
                if r != "ERRO":
                    res[n] = r
    sem = [n for n in unicos if n not in res]
    assert not sem, f"{len(sem)} nomes sem resposta da API (rede): {sem[:10]}"
    nao = sorted(n for n in unicos if res.get(n) is None)
    print(f"nomes unicos: {len(unicos)} | herdados: {herdados} | NAO reconhecidos: {len(nao)} {nao}", flush=True)
    assert len(unicos) > 100, len(unicos)
    # nomes nao reconhecidos nao entram no "depois" (a API os ignoraria: resultado vacuo); ficam listados
    base = find(comp(lista, CMD), "base")
    assert len(base) > 0, "a linha de base nao achou nenhum combo (vacuo)"
    pos = find(comp(lista + ["Basalt Monolith", "Rings of Brighthearth"], CMD), "controle_positivo")
    assert any("Basalt Monolith" in k and "Rings of Brighthearth" in k for k in pos), "controle positivo falhou"
    loop3 = [k for k in base if "The Chain Veil" in k]
    assert loop3, "os combos da The Chain Veil nao estao na linha de base (controle)"
    cort = find(comp([c for c in lista if c != "The Chain Veil"], CMD), "controle_corte_chain_veil")
    assert not [k for k in cort if "The Chain Veil" in k], "controle de corte falhou (The Chain Veil ainda em combo)"
    gen = find(comp(lista + ["Ghostly Prison", "Sphere of Safety"], CMD), "controle_corte_generico")
    assert not [k for k in gen if k not in base], "controle de corte generico: combo novo inesperado"

    def um(n):
        if res.get(n) is None:
            return n, None
        return n, find(comp(troca(lista, n), CMD), f"troca_{n}")
    with cf.ThreadPoolExecutor(3) as ex:
        trocas = list(ex.map(um, cand))
    out = {"data": DATA, "nomes_resolvidos": {n: res[n] for n in unicos}, "nao_reconhecidos": nao, "base": base, "controle_positivo_ok": True, "controle_corte_ok": True, "controle_generico_ok": True, "trocas": {}}
    L = [f"Commander Spellbook, {DATA}. Base = lista atual da Prismatic Bridge (Mana Drain inclusa): {len(base)} combos.",
         *[f"  base: [{v['n_cartas']} cartas, tag {v['bracketTag']}] {k}" for k, v in sorted(base.items())], ""]
    for n, inc in trocas:
        if inc is None:
            L.append(f"{n}: NAO RECONHECIDO pelo Spellbook (resultado vacuo, nao usar)")
            out["trocas"][n] = None
            continue
        novos = {k: v for k, v in inc.items() if k not in base}
        sumiram = sorted(set(base) - set(inc))
        out["trocas"][n] = {"novos": novos, "sumiram": sumiram}
        if novos or sumiram:
            L.append(f"{n}: NOVOS " + (" | ".join(f"[{v['n_cartas']} cartas, tag {v['bracketTag']}] {k}" for k, v in sorted(novos.items())) or "-") + " || SUMIRAM " + (" | ".join(sumiram) or "-"))
    sem_mudanca = [n for n, inc in trocas if inc is not None and set(inc) == set(base)]
    L.append(f"\nsem nenhuma mudanca nos combos ({len(sem_mudanca)}): " + "; ".join(sem_mudanca))
    L.append(f"\ncontroles: positivo ok (Basalt Monolith + Rings of Brighthearth aparece); corte ok (sem The Chain Veil os combos dela somem: {loop3}); generico ok (Ghostly Prison + Sphere of Safety: 0 combos novos)")
    json.dump(out, open(os.path.join(PASTA, "dados", "spellbook_substitutos_pb.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with lzma.open(os.path.join(PASTA, "dados", "spellbook_substitutos_pb_raw.json.xz"), "wt", preset=9) as fz:
        json.dump(dict(RAW), fz, ensure_ascii=False)
    open(os.path.join(PASTA, "resumos", "spellbook_substitutos_pb.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
