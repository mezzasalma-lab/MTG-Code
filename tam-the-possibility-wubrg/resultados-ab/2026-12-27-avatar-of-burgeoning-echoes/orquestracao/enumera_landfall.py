"""Regra #4 adendo, item 4 (2026-12-27, rodada "Avatar of Burgeoning Echoes no Tam"): enumera POR SCRIPT, lendo `type_line` e `oracle_text` ao vivo do cache de oraculo
(`scryfall-cache/oracle-cache.json`), as cartas da lista do Tam (`lista.md`: comandante + 99) que ALIMENTAM o landfall do Avatar ("Whenever a land you control enters, empower Jace 2") e as que
MEXEM com o que o Avatar le: (A) terreno entra em campo por outro caminho que o land drop (busca, ramp, fetch, topo da biblioteca, retorno de blink); (B) land drop extra; (C) blink/retorno de
permanente (reentrada de terreno); (D) fonte de Empower Jace e de ficha de Jace; (E) o que escala com o numero de terrenos; (F) PWs que mexem na lealdade de outros (o `[-10]` exige 10); (G) criaturas
(o Avatar e' uma criatura 2/3: o que o remove ou que o usa). Tambem lista os terrenos da lista por arquetipo de entrada. So' LISTA candidatos: a leitura de cada um e' a mao (Regra #10).
Saida: resumos/enumera_landfall.txt"""
import json, os, re
AQUI = os.path.dirname(os.path.abspath(__file__)); ARQ = os.path.abspath(os.path.join(AQUI, ".."))
R = os.path.abspath(os.path.join(ARQ, "..", "..", ".."))
cache = json.load(open(os.path.join(R, "scryfall-cache", "oracle-cache.json"), encoding="utf-8"))
txt = open(os.path.join(R, "tam-the-possibility-wubrg", "lista.md"), encoding="utf-8").read()
sec = txt.split("## Deck (99)")[1].split("## Sideboard")[0] if "## Sideboard" in txt else txt.split("## Deck (99)")[1]
nomes = ["Tam, the Possibility"] + re.findall(r"^1 (.+)$", sec, re.M)
L = [f"Lista lida de lista.md: {len(nomes)} nomes (comandante + deck); todos no cache: {all(n in cache for n in nomes)}"]
def oc(n): return (cache[n].get("oracle_text") or "")
def tl(n): return cache[n].get("type_line") or ""
def eh_terreno(n): return "Land" in tl(n)
def sec_(titulo, f, so_nao_terreno=False):
    hit = [n for n in nomes if f(n) and not (so_nao_terreno and eh_terreno(n))]
    L.append(f"\n== {titulo}: {len(hit)}")
    for n in hit:
        L.append(f"   - {n} | {tl(n)} | {oc(n).replace(chr(10), ' / ')[:230]}")
    return hit
L.append("\n######## (A) terreno entra em campo por caminho que NAO e' o land drop (cada um dispara o landfall do Avatar)")
sec_("busca/poe terreno em campo (texto 'land' + 'onto the battlefield')", lambda n: bool(re.search(r"land[^.]*onto the battlefield|onto the battlefield[^.]*land|search your library for[^.]*(land|forest|island|swamp|mountain|plains)", oc(n), re.I)) and not re.search(r"^Sacrifice .*Search your library", oc(n)), so_nao_terreno=False)
fetch = sec_("fetch land (terreno que se sacrifica para buscar terreno: ELA entra e o terreno buscado entra = 2 disparos)", lambda n: eh_terreno(n) and bool(re.search(r"Sacrifice[^.]*Search your library for a[^.]*card, put it onto the battlefield", oc(n), re.I)))
sec_("'play lands from the top of your library' / 'additional land' (B: land drop extra ou do topo)", lambda n: bool(re.search(r"additional land|play lands from the top|lands? from the top of your library", oc(n), re.I)))
L.append("\n######## (C) reentrada / retorno de permanente (terreno que sai e volta dispara o landfall)")
sec_("blink / 'exile ... then return' / 'return ... to the battlefield' (qualquer permanente)", lambda n: bool(re.search(r"exile[^.]*then return[^.]*to the battlefield|return (it|that card|them|those cards|the exiled card|target)[^.]*to the battlefield|flicker", oc(n), re.I)))
sec_("bounce (devolve permanente a mao; terreno devolvido e rejogado = outro land drop, so' conta com land drop extra)", lambda n: bool(re.search(r"return (target|up to)[^.]*(permanent|land|creature)[^.]*to (its|their) owner'?s? hand", oc(n), re.I)), so_nao_terreno=False)
L.append("\n######## (D) Empower Jace e fichas de Jace")
sec_("'empower Jace' (as 10 fontes atuais; o Avatar seria a 11a)", lambda n: "empower jace" in oc(n).lower())
sec_("'Jace' no type_line (planeswalker Jace nao-token na lista)", lambda n: re.search(r"\bJace\b", tl(n)) is not None)
L.append("\n######## (E) escala com o numero de terrenos (o '[-10]' do Avatar e' 'um +1/+1 por terreno que voce controla')")
sec_("texto com 'for each land' / 'number of lands' / 'lands you control'", lambda n: bool(re.search(r"for each land|number of lands|lands you control|land you control", oc(n), re.I)))
L.append("\n######## (F) PWs: quem aumenta lealdade (o '[-10]' exige 10) e quem ativa PW mais de uma vez")
sec_("proliferate / 'loyalty counter' / 'activate loyalty abilities' no oraculo (nao terreno)", lambda n: bool(re.search(r"proliferate|loyalty counter|activate loyalty abilities|double the number of (\+1/\+1|loyalty)", oc(n), re.I)), so_nao_terreno=True)
pws = [n for n in nomes if "Planeswalker" in tl(n)]
L.append(f"\n== planeswalkers na lista (type_line): {len(pws)}")
L.append("   " + "; ".join(f"{n} ({cache[n].get('loyalty')})" for n in pws))
L.append("\n######## (G) criaturas (o Avatar e' criatura 2/3: o que mata, ataca ou usa criatura)")
cri = [n for n in nomes if "Creature" in tl(n) and not eh_terreno(n)]
L.append(f"== criaturas na lista (type_line, sem terreno): {len(cri)} -> {', '.join(cri)}")
sec_("cura/protege/reanima criatura ou cria fichas de criatura (o Avatar volta?)", lambda n: bool(re.search(r"return target creature card|return up to[^.]*creature card|create[^.]*creature token", oc(n), re.I)), so_nao_terreno=True)
L.append("\n######## Terrenos da lista (36 por contagem) por arquetipo de entrada (texto do oraculo, nao inferido pelo nome)")
terr = [n for n in nomes if eh_terreno(n)]
L.append(f"terrenos: {len(terr)}; fetches: {len(fetch)}; basicos: {sum(1 for n in terr if 'Basic' in tl(n))}")
arq = {"entra virado sempre": lambda n: bool(re.search(r"enters tapped\.", oc(n))) and not re.search(r"unless|you may pay", oc(n)),
       "shock (paga 2 de vida)": lambda n: bool(re.search(r"you may pay 2 life", oc(n))),
       "condicional (check/slow/fast/etc, 'unless')": lambda n: bool(re.search(r"enters tapped unless|enters tapped if", oc(n))),
       "outro": lambda n: True}
usados = set()
for k, f in arq.items():
    h = [n for n in terr if f(n) and n not in usados and n not in fetch]
    usados.update(h)
    L.append(f"   {k}: {len(h)} -> {', '.join(h)}")
L.append(f"   fetch: {len(fetch)} -> {', '.join(fetch)}")
s = "\n".join(L)
os.makedirs(os.path.join(ARQ, "resumos"), exist_ok=True)
open(os.path.join(ARQ, "resumos", "enumera_landfall.txt"), "w", encoding="utf-8").write(s + "\n")
print(s)
