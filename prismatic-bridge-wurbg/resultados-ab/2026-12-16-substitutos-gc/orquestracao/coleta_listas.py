#!/usr/bin/env python3
"""Coleta de listas publicas de um comandante (EDHREC + Archidekt) para a rodada de
substitutos de 2026-12-16. Uso:

    python3 -I coleta_listas.py <pasta-de-saida> "<nome no Archidekt>" <slug EDHREC> [N_decks]

Grava em <pasta-de-saida>:
  edhrec_<slug>.json.xz, edhrec_<slug>_bracket-3.json.xz, edhrec_average_<slug>.json.xz  (resposta bruta)
  archidekt_indice.json     (as paginas de busca usadas: id, nome, data, views, bracket declarado)
  archidekt_listas.json     (por deck: id, nome, atualizado, views, edhBracket, cartas incluidas no deck)
A lista do Archidekt guarda so nome/quantidade/categoria de cada carta (nao a resposta inteira com
precos e imagens, ~320 KB por deck); cartas em categorias com includedInDeck=False (Maybeboard etc.)
ficam de fora e sao contadas em `fora_do_deck`.
Falha (exit 2) se nao coletar nada: verificacao que da vazio e vacua.
"""
import json, lzma, subprocess, sys, time, os, urllib.parse

OUT, NOME, SLUG = sys.argv[1], sys.argv[2], sys.argv[3]
NDECKS = int(sys.argv[4]) if len(sys.argv) > 4 else 40
DESDE = "2025-06-01"     # so decks atualizados depois disto (meta atual)
os.makedirs(OUT, exist_ok=True)


def curl(url, tentativas=3):
    for i in range(tentativas):
        r = subprocess.run(["curl", "-s", "-m", "60", "-w", "\n%{http_code}", url], capture_output=True)
        corpo, _, cod = r.stdout.rpartition(b"\n")
        if cod == b"200":
            return corpo
        time.sleep(2 * (i + 1))
    raise RuntimeError(f"falhou {url}: {cod!r} {corpo[:120]!r}")


def salva_xz(nome, bytes_):
    with lzma.open(os.path.join(OUT, nome + ".xz"), "wb", preset=9) as f:
        f.write(bytes_)


# ---- EDHREC
for rotulo, caminho in (("", f"pages/commanders/{SLUG}.json"),
                        ("_bracket-3", f"pages/commanders/{SLUG}/bracket-3.json"),
                        ("_average", f"pages/average-decks/{SLUG}.json")):
    b = curl("https://json.edhrec.com/" + caminho)
    json.loads(b)  # valida
    salva_xz(f"edhrec_{SLUG}{rotulo}.json", b)
    time.sleep(0.5)
print("EDHREC ok")

# ---- Archidekt: busca por comandante, mais vistos primeiro, paginas ate juntar NDECKS recentes
indice, escolhidos = [], []
pagina = 1
while len(escolhidos) < NDECKS and pagina <= 12:
    url = ("https://archidekt.com/api/decks/v3/?commanderName=" + urllib.parse.quote(NOME)
           + f"&orderBy=-viewCount&pageSize=50&page={pagina}")
    d = json.loads(curl(url))
    indice.append({"url": url, "n": len(d["results"]), "count": d.get("count")})
    for r in d["results"]:
        if (r.get("deckFormat") == 3 and r.get("size", 0) >= 99 and not r.get("private")
                and r["updatedAt"][:10] >= DESDE and not r.get("theorycrafted")):
            escolhidos.append({k: r[k] for k in ("id", "name", "updatedAt", "createdAt", "viewCount", "edhBracket", "size")})
    if not d.get("next"):
        break
    pagina += 1
    time.sleep(0.5)
escolhidos = escolhidos[:NDECKS]
json.dump({"busca": indice, "escolhidos": escolhidos}, open(os.path.join(OUT, "archidekt_indice.json"), "w"), indent=1)
print("decks escolhidos:", len(escolhidos))

listas = []
for e in escolhidos:
    try:
        d = json.loads(curl(f"https://archidekt.com/api/decks/{e['id']}/"))
    except Exception as ex:
        print("pulou", e["id"], ex)
        continue
    fora = {c["name"] for c in d.get("categories", []) if c.get("includedInDeck") is False}
    cartas, fora_n = [], 0
    for c in d["cards"]:
        cats = c.get("categories") or []
        nome = c["card"]["oracleCard"]["name"]
        if cats and all(x in fora for x in cats):
            fora_n += 1
            continue
        cartas.append({"n": nome, "q": c["quantity"], "cat": cats})
    listas.append({**e, "cartas": cartas, "fora_do_deck": fora_n})
    time.sleep(0.4)
json.dump(listas, open(os.path.join(OUT, "archidekt_listas.json"), "w"))
print("listas gravadas:", len(listas), "| cartas por deck (mediana):",
      sorted(len(x["cartas"]) for x in listas)[len(listas) // 2] if listas else 0)
if not listas:
    sys.exit(2)
