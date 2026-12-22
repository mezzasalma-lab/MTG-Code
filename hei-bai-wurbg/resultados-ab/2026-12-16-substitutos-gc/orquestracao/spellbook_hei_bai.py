"""Commander Spellbook antes/depois de cada troca (Game Changer -> candidata) no Hei Bai (2026-12-16). Metodo da Regra #4 (adendo) do CLAUDE.md:
  * todo nome e' RESOLVIDO antes (GET /cards/?q=<nome>), porque a API ignora, sem erro, nome que nao reconhece; o resultado vai para o arquivo de dados;
  * linha de base = lista atual (com os 4 Game Changers); cada variante = a mesma lista com o Game Changer trocado pela candidata NA MESMA POSICAO (o Spellbook nao liga para a ordem; fica igual ao A/B);
  * `so_corte:<carta>` = a lista sem a carta (98 cartas): o que SOME dos combos incluidos e dos "quase";
  * controle positivo da API: lista + Basalt Monolith + Rings of Brighthearth (o combo deles TEM de aparecer);
  * controle de corte: lista + so' Basalt Monolith (sem o Rings) NAO pode ter o combo deles (tirar uma peca de combo conhecido o faz sumir);
  * controle de corte generico: lista + Ghostly Prison + Propaganda (duas cartas brancas sem relacao com o deck) NAO pode criar combo novo.
  As cartas "Control Blank ..." sao controles SINTETICOS do simulador (nao existem): ficam de fora do Spellbook.
O codigo de http/resolve/comp/find e' o de toph-naya/resultados-ab/2026-12-16-substitutos-gc/orquestracao/spellbook_substitutos_toph.py (copiado e adaptado; `find` agora guarda tambem os "quase").
A flag `gameChanger` do Spellbook estava na lista ANTIGA em 2026-12-14 (Regra 24): aqui so' o conjunto de combos e' usado; Game Changers e Brackets vem de `game-changers/lista-vigente.json`.
Uso (da raiz do repositorio): PYTHONHASHSEED=0 python3 -I hei-bai-wurbg/resultados-ab/2026-12-16-substitutos-gc/orquestracao/spellbook_hei_bai.py
Saida: dados/spellbook_hei_bai.json (derivado), dados/spellbook_hei_bai_raw.json.xz (respostas cruas), resumos/spellbook_hei_bai.txt."""
import collections, concurrent.futures as cf, json, lzma, os, re, sys, time, urllib.parse, urllib.request
os.environ.setdefault("SSL_CERT_FILE", "/root/.ccr/ca-bundle.crt")
RAIZ = os.getcwd()
PASTA = os.path.join(RAIZ, "hei-bai-wurbg", "resultados-ab", "2026-12-16-substitutos-gc")
BASE = "https://backend.commanderspellbook.com"
DATA = "2026-12-16"
CMD = "Hei Bai, Forest Guardian"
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


def find(body, rot, lista):
    bruto = http(BASE + "/find-my-combos", json.dumps(body).encode())
    RAW[rot] = {"entrada": body, "resposta": bruto}
    r = bruto["results"]
    inc = {key(c): {"id": c.get("id"), "bracketTag": c.get("bracketTag"), "n_cartas": len(c["uses"]), "produz": pn(c)} for c in r["included"]}
    nomes = set(lista) | {CMD}
    quase = {}
    for c in r["almostIncluded"]:
        usos = [u["card"]["name"] for u in c["uses"]]
        quase[key(c)] = {"id": c.get("id"), "bracketTag": c.get("bracketTag"), "falta": sorted(u for u in usos if u not in nomes), "produz": pn(c)}
    return inc, quase


def parse_repo():
    txt = open(os.path.join(RAIZ, "hei-bai-wurbg", "lista.md"), encoding="utf-8").read()
    main, secao = [], ""
    for l in txt.split("\n"):
        if l.startswith("## "):
            secao = l[3:].strip()
            continue
        m = re.match(r"^\s*(\d+)\s*x?\s+(.+?)\s*$", l)
        if m and secao != "Comandante":
            main += [m.group(2).strip()] * int(m.group(1))
    return main


def troca(lista, sai, entra):
    out = list(lista)
    out[out.index(sai)] = entra
    return out


if __name__ == "__main__":
    import ab_hei_bai as U      # so' para ler CORTES/CANDIDATAS; o corpo do A/B roda sob __main__
    lista = parse_repo()
    assert len(lista) == 99 and all(c in lista for c in U.CORTES), (len(lista), [c for c in U.CORTES if c not in lista])
    cand = list(U.CANDIDATAS)           # as 14 reais; os blanks sao sinteticos
    unicos = sorted(set(lista) | set(cand) | {CMD, "Basalt Monolith", "Rings of Brighthearth", "Ghostly Prison", "Propaganda"})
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
    # nome nao reconhecido nao entra no "depois" (a API o ignoraria: resultado vacuo); fica listado
    base, base_quase = find(comp(lista, CMD), "base", lista)
    assert len(base_quase) > 0, "a linha de base nao achou nenhum combo 'quase' (vacuo: o deck tinha 94 em 2026-10-28)"
    pos, _ = find(comp(lista + ["Basalt Monolith", "Rings of Brighthearth"], CMD), "controle_positivo", lista + ["Basalt Monolith", "Rings of Brighthearth"])
    assert any("Basalt Monolith" in k and "Rings of Brighthearth" in k for k in pos), "controle positivo falhou"
    cort, _ = find(comp(lista + ["Basalt Monolith"], CMD), "controle_corte_basalt_sem_rings", lista + ["Basalt Monolith"])
    assert not [k for k in cort if "Basalt Monolith" in k and "Rings of Brighthearth" in k], "controle de corte falhou (combo aparece sem o Rings)"
    gen, _ = find(comp(lista + ["Ghostly Prison", "Propaganda"], CMD), "controle_corte_generico", lista + ["Ghostly Prison", "Propaganda"])
    assert not [k for k in gen if k not in base], "controle de corte generico: combo novo inesperado"

    def um(par):
        sai, n = par
        if res.get(n) is None:
            return par, None
        return par, find(comp(troca(lista, sai, n), CMD), f"troca_{sai}__{n}", troca(lista, sai, n))

    pares = [(s, n) for s in U.CORTES for n in cand]
    with cf.ThreadPoolExecutor(3) as ex:
        trocas = list(ex.map(um, pares))
    so_corte = {}
    for s in U.CORTES:
        so_corte[s] = find(comp([c for c in lista if c != s], CMD), f"so_corte_{s}", [c for c in lista if c != s])

    out = {"data": DATA, "nomes_resolvidos": {n: res[n] for n in unicos}, "nao_reconhecidos": nao, "base": base, "base_quase_n": len(base_quase), "controle_positivo_ok": True, "controle_corte_ok": True,
           "controle_generico_ok": True, "trocas": {}, "so_corte": {}, "quase_por_game_changer": {}}
    L = [f"Commander Spellbook, {DATA}. Base = lista atual do Hei Bai (4 Game Changers inclusos): {len(base)} combos completos, {len(base_quase)} 'quase' (faltando 1 carta).",
         *[f"  base: [{v['n_cartas']} cartas, tag {v['bracketTag']}] {k}" for k, v in sorted(base.items())], ""]
    L.append("== O que cada Game Changer faz nos combos 'quase' da base (cartas que faltam entre parenteses)")
    for s in U.CORTES:
        mine = {k: v for k, v in base_quase.items() if s in k.split(" + ")}
        out["quase_por_game_changer"][s] = {k: v for k, v in sorted(mine.items())}
        L.append(f"{s}: {len(mine)} combos 'quase'")
        for k, v in sorted(mine.items())[:25]:
            L.append(f"    [{v['bracketTag']}] {k}  (falta: {', '.join(v['falta'])}) -> {', '.join(v['produz'][:3])}")
    L.append("")
    L.append("== So' o corte (lista sem a carta): combos completos que somem")
    for s, (inc, qs) in so_corte.items():
        sumiram = sorted(set(base) - set(inc))
        sumiram_quase = sorted(set(base_quase) - set(qs))
        out["so_corte"][s] = {"sumiram": sumiram, "sumiram_quase": len(sumiram_quase), "novos": sorted(set(inc) - set(base))}
        L.append(f"{s}: combos completos que somem = {sumiram or '-'}; 'quase' que somem = {len(sumiram_quase)}")
    L.append("")
    L.append("== Trocas (corte -> candidata): combos completos NOVOS / que SUMIRAM")
    sem_mudanca = []
    for (s, n), r in trocas:
        if r is None:
            L.append(f"{s} -> {n}: NAO RECONHECIDO pelo Spellbook (resultado vacuo, nao usar)")
            out["trocas"][f"{s} -> {n}"] = None
            continue
        inc, qs = r
        novos = {k: v for k, v in inc.items() if k not in base}
        sumiram = sorted(set(base) - set(inc))
        out["trocas"][f"{s} -> {n}"] = {"novos": novos, "sumiram": sumiram}
        if novos or sumiram:
            L.append(f"{s} -> {n}: NOVOS " + (" | ".join(f"[{v['n_cartas']} cartas, tag {v['bracketTag']}] {k}" for k, v in sorted(novos.items())) or "-") + " || SUMIRAM " + (" | ".join(sumiram) or "-"))
        else:
            sem_mudanca.append(f"{s} -> {n}")
    L.append(f"\nsem nenhuma mudanca nos combos completos ({len(sem_mudanca)} de {len(trocas)}): " + "; ".join(sem_mudanca))
    L.append("\ncontroles: positivo ok (Basalt Monolith + Rings of Brighthearth aparece); corte ok (so' Basalt Monolith, sem o Rings: o combo nao aparece); generico ok (Ghostly Prison + Propaganda: 0 combos novos)")
    json.dump(out, open(os.path.join(PASTA, "dados", "spellbook_hei_bai.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with lzma.open(os.path.join(PASTA, "dados", "spellbook_hei_bai_raw.json.xz"), "wt", preset=9) as fz:
        json.dump(dict(RAW), fz, ensure_ascii=False)
    open(os.path.join(PASTA, "resumos", "spellbook_hei_bai.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
