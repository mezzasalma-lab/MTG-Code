"""Regra #4 (adendo, item 4) / Regra #7: enumera POR SCRIPT, lendo `oracle_text` e `type_line` do cache, quais cartas da lista atual do Hei Bai (e das candidatas do slot da Teferi's) LEEM poder, resistencia
ou contadores +1/+1, e quais PRODUZEM contador +1/+1 ou mudam P/T. Serve de base para a declaracao de escopo do Daydream ("with a +1/+1 counter on it"): o simulador NAO modela P/T nem contador +1/+1
(sem combate, sem oponente que bloqueia), so' conta `daydream_counters_total`. Se alguma carta da lista lesse P/T de um jeito que o simulador rastreia, isso seria funcao a implementar (Regra #1/#7), nao 📊.
Uso: python3 -I enumera_pt_contadores.py   (de qualquer pasta). Saida: `../resumos/enumera_pt_contadores.txt`."""
import json, os, re
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", "..", ".."))
DECK = os.path.join(RAIZ, "hei-bai-wurbg")
cache = json.load(open(os.path.join(RAIZ, "scryfall-cache", "oracle-cache.json"), encoding="utf-8"))
SAIDA = os.path.join(AQUI, "..", "resumos", "enumera_pt_contadores.txt")
CANDIDATAS = ["Daydream", "Cloudshift", "Flicker of Fate", "Jukai Naturalist", "Fellwar Stone", "Rampant Growth", "Eidolon of Blossoms", "Sanctum of Tranquil Light", "Honden of Infinite Rage",
              "Setessan Champion", "Go-Shintai of Boundless Vigor"]
out = []


def p(*a):
    s = " ".join(str(x) for x in a)
    out.append(s)
    print(s)


def card(n):
    return cache.get(n) or next((v for k, v in cache.items() if k.startswith(n + " // ")), None)


lista = open(os.path.join(DECK, "lista.md"), encoding="utf-8").read()
ms = [re.match(r"^(\d+)\s+(\S.*)$", l) for l in lista.splitlines()]
nomes = [m.group(2).strip() for m in ms if m]
RE_LE = re.compile(r"(power|toughness|\+1/\+1 counter|-1/-1 counter|[+-]\d+/[+-]\d+|greater than|damage)", re.I)
RE_PRODUZ = re.compile(r"(\+1/\+1 counter|[+-]\d+/[+-]\d+|proliferate|double the number of|counters? on)", re.I)
RE_CRIATURA_VIVA = re.compile(r"\b(can't block|can't be blocked|blocks?|blocked|attack(s|ing)?|combat damage)\b", re.I)
p(f"Enumeracao de cartas que leem/produzem poder, resistencia ou contadores +1/+1 (cache `scryfall-cache/oracle-cache.json`; lista atual: {len(nomes)} nomes unicos)")
nf = [n for n in nomes if not card(n)]
assert not nf, f"cartas fora do cache: {nf}"
p("")
for rotulo, grupo in (("LISTA ATUAL", nomes), ("CANDIDATAS do slot da Teferi's (fora da lista)", CANDIDATAS)):
    p(f"== {rotulo}")
    achados = 0
    for n in grupo:
        c = card(n)
        t = (c.get("oracle_text") or "")
        if not c.get("oracle_text") and c.get("card_faces"):
            t = "\n".join(f.get("oracle_text") or "" for f in c["card_faces"])
        le, pr, cb = RE_LE.findall(t), RE_PRODUZ.findall(t), RE_CRIATURA_VIVA.findall(t)
        if le or pr:
            achados += 1
            trechos = [l.strip() for l in t.splitlines() if RE_LE.search(l) or RE_PRODUZ.search(l)]
            p(f"- {n} [{c.get('type_line')}]" + (" (PT impresso " + f"{c.get('power')}/{c.get('toughness')})" if c.get("power") not in (None, "") else ""))
            for tr in trechos:
                p("    " + tr[:220])
    p(f"   total com alguma ocorrencia: {achados} de {len(grupo)}")
    p("")
os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
open(SAIDA, "w", encoding="utf-8").write("\n".join(out) + "\n")
