"""Regra 23 estendida aos 19 simuladores restantes (pedido do usuario, 2026-12-14: "Sim, sempre"): quais cartas de cada lista contam como "magia importante do T1".
Decisao do usuario (2026-12-11): Esper Sentinel e Authority of the Consuls (so' os dois nomes). DECISAO MINHA, declarada (a mesma do Tam): os geradores de mana (permanente nao-terreno de MV <= 1
com habilidade de mana reutilizavel) tambem contam, porque o objetivo declarado e' o T2 forte "especialmente geradores de mana, sejam criaturas, artefatos ou o que for".
Le `<deck>/lista.md` e `scryfall-cache/oracle-cache.json`; escreve `resumos/geradores_t1.json` e `resumos/geradores_t1.txt`. So' le o oraculo do cache (nunca de memoria).
Uso: python3 -I gera_geradores_t1.py"""
import glob, json, os, re, sys
RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
cache = json.load(open(os.path.join(RAIZ, "scryfall-cache", "oracle-cache.json"), encoding="utf-8"))
NOMEADAS = ("Esper Sentinel", "Authority of the Consuls")
EXCL = re.compile(r"mudan|altera|game changers|links|notas|trocas|sugest|fora do|maybe|considera|sideboard|cortad|removid", re.I)


def frente(n): return n.split(" // ")[0]


CACHE_FRENTE = {}
for k in cache: CACHE_FRENTE.setdefault(frente(k).lower(), k)


def chave(n):
    if n in cache: return n
    return CACHE_FRENTE.get(frente(n).lower())


def parse(path):
    txt = open(path, encoding="utf-8").read()
    i = txt.lower().find("## comandante")
    cmd, main = [], []; sec = None; skip = False
    for l in txt[i:].split("\n"):
        if l.startswith("#"):
            sec = l.lstrip("# ").strip(); skip = bool(EXCL.search(sec)); continue
        m = re.match(r"^\s*(\d+)\s*x?\s+(.+?)\s*$", l)
        if not m or skip: continue
        (cmd if sec.lower().startswith("comandante") else main).append(m.group(2).strip())
    return cmd, main


def oraculo_frente(v):
    """Oraculo da FRENTE (a face que se conjura da mao); cartas de 2 faces usam `card_faces[0]` (o verso de Legion's Landing e' um terreno, nao um gerador conjuravel)."""
    if v.get("card_faces"): return v["card_faces"][0].get("oracle_text") or ""
    return v.get("oracle_text") or ""


def eh_gerador(v):
    """Permanente nao-terreno, MV <= 1, cuja FRENTE tem habilidade de mana reutilizavel que funciona no turno seguinte sem mais nada: custo ANTES dos dois pontos exatamente `{T}` (sem
    'Metalcraft', sem 'Tap N untapped Elves', sem sacrificar a propria carta), sem 'Activate only if' e sem 'Level up' (Joraga Treespeaker so' da' mana depois de pagar o nivel)."""
    tl = (v.get("type_line") or "").split(" // ")[0]
    if "Land" in tl or "Instant" in tl or "Sorcery" in tl: return None
    mv = v["card_faces"][0].get("mana_value") if v.get("card_faces") and v["card_faces"][0].get("mana_value") is not None else v.get("cmc")
    if (mv or 0) > 1: return None
    txt = oraculo_frente(v)
    if "Level up" in txt: return None
    for lin in txt.split("\n"):
        m = re.match(r"^([^:]+):\s*(.*)$", lin)
        if m and m.group(1).strip() == "{T}" and re.search(r"\bAdd\b", m.group(2)) and "Activate only if" not in m.group(2):
            return lin.strip()
    return None


saida = {}; linhas = []
for p in sorted(glob.glob(os.path.join(RAIZ, "*", "lista.md"))):
    d = os.path.basename(os.path.dirname(p))
    if not glob.glob(os.path.join(RAIZ, d, "*_goldfish_v1.py")): continue
    cmd, main = parse(p)
    ger, nom, sem = {}, [], []
    for n in cmd + main:
        k = chave(n)
        if not k: sem.append(n); continue
        if frente(n) in NOMEADAS: nom.append(n)
        g = eh_gerador(cache[k])
        if g: ger[n] = {"mv": cache[k].get("cmc"), "tipo": cache[k].get("type_line"), "linha": g}
    saida[d] = {"geradores": ger, "nomeadas_na_lista": nom, "nomes_fora_do_cache": sem}
    linhas.append(f"== {d}: {len(ger)} geradores MV<=1; nomeadas na lista={nom or 'nenhuma'}; fora do cache={sem or 'nenhum'}")
    for n, x in ger.items(): linhas.append(f"   {n} (MV {x['mv']:g}; {x['tipo']}) | {x['linha']}")
dest = os.path.join(RAIZ, "terreno-t1-todos-os-simuladores-2026-12-14", "resumos")
os.makedirs(dest, exist_ok=True)
json.dump(saida, open(os.path.join(dest, "geradores_t1.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
open(os.path.join(dest, "geradores_t1.txt"), "w", encoding="utf-8").write("\n".join(linhas) + "\n")
print("\n".join(linhas))
assert len(saida) == 20 and sum(len(x["geradores"]) for x in saida.values()) > 0, "vacuo"
