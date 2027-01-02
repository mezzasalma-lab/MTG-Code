"""Estrutura da lista atual do Hei Bai por script (Regra 10 do usuario: curva e contagens ANTES de recomendar corte/troca; Regra #4, adendo, item 4: condicoes por script, nao de memoria).
Le `lista.md` e `scryfall-cache/oracle-cache.json` (oraculo ao vivo do cache). Uso: python3 -I estrutura_hei_bai.py > ../resumos/estrutura_deck_hei_bai.txt"""
import json, re, os, collections
REPO = "/home/user/MTG-Code"
DECK = os.path.join(REPO, "hei-bai-wurbg")
cache = json.load(open(os.path.join(REPO, "scryfall-cache/oracle-cache.json"), encoding="utf-8"))
cartas = []
secao = None
for ln in open(os.path.join(DECK, "lista.md"), encoding="utf-8"):
    ln = ln.rstrip("\n")
    if ln.startswith("## "):
        secao = ln[3:].strip(); continue
    m = re.match(r"^(\d+) (.+)$", ln)
    if m and secao:
        cartas += [(m.group(2).strip(), secao)] * int(m.group(1))
print("cartas na lista (com copias de basicos):", len(cartas))
def info(n):
    k = cache.get(n)
    if k is None:
        raise SystemExit("AUSENTE no cache: " + n)
    return k
def generico(mc):
    return sum(int(x) for x in re.findall(r"\{(\d+)\}", mc or ""))
naoterreno = [(n, s) for n, s in cartas if "Land" not in info(n)["type_line"].split("//")[0]]
print("nao-terrenos (faces frontais):", len(naoterreno))
curva = collections.Counter(int(info(n)["cmc"]) for n, s in naoterreno)
print("curva de MV (nao-terrenos):", dict(sorted(curva.items())))
def tipo(n): return info(n)["type_line"]
enc = [n for n, s in naoterreno if "Enchantment" in tipo(n).split("//")[0]]
print("encantamentos (inclui criatura-encantamento):", len(enc))
enc_g = [n for n in enc if generico(info(n).get("mana_cost") or "") >= 1]
print("  com custo generico >= 1 (o desconto de {1} da Jukai Naturalist/Herald of the Pantheon abate):", len(enc_g))
print("  com custo generico 0 (o desconto nao abate nada):", sorted(set(enc) - set(enc_g)))
leg = [n for n in enc if "Legendary" in tipo(n)]
print("encantamentos lendarios (+1 Spirit por ativacao do Hei Bai):", len(leg))
shr = [n for n in enc if "Shrine" in tipo(n)]
print("Shrines:", len(shr))
crit = [n for n, s in naoterreno if "Creature" in tipo(n).split("//")[0]]
print("criaturas (inclui criatura-encantamento/artefato):", len(crit))
nc = [n for n, s in naoterreno if "Creature" not in tipo(n).split("//")[0]]
print("nao-criaturas nao-terreno (gatilham o Displacer Kitten ao conjurar):", len(nc))
ramp = []
for n, s in naoterreno:
    o = (info(n).get("oracle_text") or "")
    if re.search(r"\{T\}: Add |Add \{|Add one mana|Add two mana|Add three mana", o) or re.search(r"[Ss]earch your library for [^.]*land card", o):
        ramp.append(n)
print("aceleracao de mana (regex 'Add {' / busca de terreno; triagem, nao leitura carta a carta):", len(ramp), sorted(ramp))
gcs = [n for n, s in cartas if info(n).get("game_changer")]
print("Game Changers (flag do cache = lista vigente da Wizards 2026-12-14):", sorted(set(gcs)))
print("Permanent Fast Mana entre eles:", sorted(set(n for n in gcs if info(n).get("game_changer_categoria") == "Permanent Fast Mana")))

# Sobrevivencia a um wipe de CRIATURAS (Regra #4: motor real do deck): encantamento que NAO e' criatura nao morre num Wrath/Toxic Deluge; encantamento-criatura (Go-Shintai, Eidolon...) e fichas de criatura morrem.
enc_nc = [n for n in enc if "Creature" not in tipo(n).split("//")[0]]
print("encantamentos que NAO sao criatura (sobrevivem a um wipe de criaturas):", len(enc_nc), "de", len(enc))
print("  Shrines que nao sao criatura:", len([n for n in shr if n in enc_nc]), "de", len(shr), "| Shrines-criatura:", sorted(n for n in shr if n not in enc_nc))
print("  lendarios que nao sao criatura:", len([n for n in leg if n in enc_nc]), "de", len(leg))
prot = ["Heroic Intervention", "Ephemerate", "Swan Song", "Arcane Denial", "Dovin's Veto", "An Offer You Can't Refuse", "Teferi's Protection"]
print("protecao/contramagica na lista:", [n for n in prot if any(n == c for c, s in naoterreno)])

# Interacao com permanente de OPONENTE por script (triagem por regex no oraculo; os acertos sao lidos a mao pelo relatorio): quem responde artefato/encantamento, quem responde criatura, quem anula wipe/remocao.
def acha(rx):
    r = re.compile(rx, re.I | re.S)
    return sorted(n for n, s in naoterreno if r.search(info(n).get("oracle_text") or ""))
print("responde ARTEFATO/ENCANTAMENTO/permanente nao-terreno (destroy|exile ... target ...):", acha(r"(destroy|exile|return)[^.]{0,60}target[^.]{0,60}(artifact|enchantment|nonland permanent|permanent)"))
print("responde criatura (destroy|exile target creature / damage):", acha(r"(destroy|exile)[^.]{0,40}target[^.]{0,40}creature"))
print("wipe (each creature / all creatures / destroy all / exile all):", acha(r"(destroy|exile|sacrifice) (all|each) |each creature|all creatures"))
print("contramagica (counter target ... spell):", acha(r"counter target"))
print("protecao (hexproof|indestructible|phase out|phases out|protection from):", acha(r"hexproof|indestructible|phase[sd]? out|protection from"))

# Triagem de Mass Land Denial e de turno extra (Bracket 1-3: sem MLD, no maximo 1 carta de turno extra): regex no oraculo das cartas NAO-terreno; os acertos (se houver) sao lidos a mao.
print("triagem MLD (destroy/exile/sacrifice ... lands; lands don't untap):", acha(r"(destroy|exile|sacrifice)[^.]{0,40}\blands?\b|lands? (don't|doesn't|do not|does not) untap|each player sacrifices"))
print("triagem turno extra ('extra turn' / 'additional turn'):", acha(r"extra turn|additional turn"))
