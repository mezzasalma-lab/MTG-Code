"""Ajudante de consulta ao Scryfall para a rodada de substitutos (2026-12-16).
POST /cards/collection em lotes de 75 via curl (Regra 13); nome nao encontrado e procurado por
flavor_name (Regra #2); o resultado entra no scryfall-cache/oracle-cache.json (Regras 14 e 15) so quando
`grava=True`. Uso como modulo: from scry import busca, grava_no_cache."""
import json, subprocess, time, urllib.parse, os

CACHE = "/home/user/MTG-Code/scryfall-cache/oracle-cache.json"


def _curl(args, corpo=None):
    cmd = ["curl", "-s", "-m", "60", "-w", "\n%{http_code}"] + args
    if corpo is not None:
        cmd += ["-H", "Content-Type: application/json", "-X", "POST", "--data", corpo]
    for i in range(3):
        r = subprocess.run(cmd, capture_output=True)
        b, _, cod = r.stdout.rpartition(b"\n")
        if cod == b"200":
            return json.loads(b)
        time.sleep(2 * (i + 1))
    raise RuntimeError(f"scryfall {args[-1][:80]} -> {cod!r} {b[:100]!r}")


def busca(nomes):
    """devolve (achadas {nome pedido: carta}, nao_achadas [nome])"""
    nomes = list(dict.fromkeys(nomes))
    achadas, falta = {}, []
    for i in range(0, len(nomes), 75):
        lote = nomes[i:i + 75]
        r = _curl(["https://api.scryfall.com/cards/collection"],
                  json.dumps({"identifiers": [{"name": n} for n in lote]}))
        por_nome = {}
        for c in r["data"]:
            por_nome[c["name"].lower()] = c
            for f in c.get("card_faces", []):
                por_nome.setdefault(f["name"].lower(), c)
        for n in lote:
            c = por_nome.get(n.lower())
            if c is None:
                falta.append(n)
            else:
                achadas[n] = c
        time.sleep(0.15)
    # Regra #2: antes de chamar de ausente, tenta flavor_name
    ainda = []
    for n in falta:
        q = urllib.parse.quote('"%s"' % n)
        try:
            r = _curl([f"https://api.scryfall.com/cards/search?q={q}&unique=cards"])
            hit = [c for c in r["data"] if (c.get("flavor_name") or "").lower() == n.lower()
                   or c["name"].lower() == n.lower()]
            if hit:
                achadas[n] = hit[0]
                continue
        except RuntimeError:
            pass
        ainda.append(n)
        time.sleep(0.15)
    return achadas, ainda


def _gc_vigentes():
    d = json.load(open("/home/user/MTG-Code/game-changers/lista-vigente.json"))
    return {x["nome"] if isinstance(x, dict) else x for x in d["cartas"]}


def entrada_cache(c):
    """mesmo formato (chaves, ordem) das entradas ja existentes no oracle-cache.json; a flag
    game_changer segue a lista oficial vigente da Wizards (Regra 24), nao o Scryfall."""
    faces = c.get("card_faces")
    txt = c.get("oracle_text")
    if not txt and faces:
        txt = "\n//\n".join(f.get("oracle_text", "") for f in faces)
    e = {k: c.get(k) for k in ("cmc", "collector_number", "color_identity", "colors", "keywords",
                              "legalities", "loyalty", "mana_cost", "name")}
    e["oracle_text"] = txt
    for k in ("power", "prices", "released_at", "scryfall_uri", "set", "toughness", "type_line"):
        e[k] = c.get(k)
    if faces:
        e["card_faces"] = [{k: f.get(k) for k in ("name", "mana_cost", "type_line", "oracle_text")} for f in faces]
    e["game_changer"] = c["name"] in _gc_vigentes()
    return e


def grava_no_cache(cartas):
    """cartas: dict nome->objeto Scryfall. Nao sobrescreve entrada existente com oracle_text."""
    cache = json.load(open(CACHE))
    novas = 0
    for n, c in cartas.items():
        chave = c["name"]
        if chave in cache and cache[chave].get("oracle_text"):
            continue
        cache[chave] = entrada_cache(c)
        novas += 1
    if novas:
        json.dump(cache, open(CACHE, "w"), ensure_ascii=False, indent=2)
    return novas
