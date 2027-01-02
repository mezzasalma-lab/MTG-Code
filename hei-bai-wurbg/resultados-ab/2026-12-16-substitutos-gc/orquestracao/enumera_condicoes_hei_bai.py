"""Regra #4 (adendo, item 4) e Regra #10 (d): enumera POR SCRIPT, lendo `type_line` e `oracle_text` do cache, quem satisfaz as condicoes de que dependem os 4 Game Changers cortaveis do Hei Bai e as
candidatas a substituta, INCLUINDO as fichas que a lista cria (nao so' as cartas impressas) e Changeling/Kindred. Nunca de memoria.
Condicoes: Shrine (Hondens, Go-Shintai of Boundless Vigor, Sanctum of Tranquil Light, Sanctum of All); encantamento lendario (habilidade ativada do Hei Bai); encantamento (Aura Shards como alvo, constelacao,
Herald, Jukai); criatura que entra (Aura Shards, Purphoros); magia nao-criatura (Displacer Kitten); alvo de blink com ETB (Kitten, Cloudshift, Flicker, Soulherder); habilidade com {T} ou de mana (Seedborn Muse
desvira na etapa de desvirar dos outros); protecao/contramagica ja' na lista (Teferi's Protection); outras cartas que "phase out" ou dao protecao.
Uso: python3 -I enumera_condicoes_hei_bai.py   (de qualquer pasta). Saida: `../resumos/condicoes_hei_bai.txt`."""
import json, os, re
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", "..", ".."))
DECK = os.path.join(RAIZ, "hei-bai-wurbg")
cache = json.load(open(os.path.join(RAIZ, "scryfall-cache", "oracle-cache.json"), encoding="utf-8"))
SAIDA = os.path.join(AQUI, "..", "resumos", "condicoes_hei_bai.txt")
out = []


def p(*a):
    s = " ".join(str(x) for x in a)
    out.append(s)
    print(s)


def card(n):
    return cache.get(n) or next((v for k, v in cache.items() if k.startswith(n + " // ")), None)


lista = open(os.path.join(DECK, "lista.md"), encoding="utf-8").read()
linhas_l = [re.match(r"^(\d+)\s+(\S.*)$", l) for l in lista.splitlines()]
linhas_l = [m for m in linhas_l if m]
nomes = [m.group(2).strip() for m in linhas_l]           # nomes unicos (basicos uma vez)
total = sum(int(m.group(1)) for m in linhas_l)
faltam = [n for n in nomes if card(n) is None]
p(f"{len(nomes)} linhas de carta ({total} cartas contando as copias de basicos) na lista.md do Hei Bai; sem entrada no cache: {faltam if faltam else 'nenhuma'}")
assert total == 100 and not faltam, (total, faltam)
CAND = ["Honden of Infinite Rage", "Honden of Cleansing Fire", "Honden of Night's Reach", "Go-Shintai of Boundless Vigor", "Sanctum of Tranquil Light", "Cloudshift", "Flicker of Fate", "Soulherder",
        "Eidolon of Blossoms", "Setessan Champion", "Jukai Naturalist", "Chromatic Lantern", "Fellwar Stone", "Rampant Growth"]
CORTAVEIS = ["Aura Shards", "Displacer Kitten", "Seedborn Muse", "Teferi's Protection"]
for n in CAND + CORTAVEIS:
    assert card(n) is not None, n


def tl(n):
    return card(n)["type_line"]


def ot(n):
    return card(n).get("oracle_text") or ""


def mostra(rot, hits, comp=None):
    p(f"\n{rot}: {len(hits)}")
    for n in hits:
        p(f"   {n}" + (f"  [{comp(n)}]" if comp else ""))


# --- tipos ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------
shr = [n for n in nomes if "Shrine" in tl(n)]
mostra("Shrines na lista (type_line)", shr, tl)
shr_c = [n for n in CAND if "Shrine" in tl(n)]
mostra("Shrines entre as candidatas (type_line)", shr_c, tl)
mostra("Shrines que sao encantamentos lendarios na lista (contam pra habilidade ativada do Hei Bai)", [n for n in shr if "Legendary" in tl(n) and "Enchantment" in tl(n)])
mostra("Shrines entre as candidatas que sao encantamentos lendarios (contam tambem)", [n for n in shr_c if "Legendary" in tl(n) and "Enchantment" in tl(n)])
leg_ench = [n for n in nomes if "Legendary" in tl(n) and "Enchantment" in tl(n)]
mostra("TODO encantamento lendario na lista (type_line)", leg_ench, tl)
ench = [n for n in nomes if "Enchantment" in tl(n)]
mostra("Encantamentos na lista (alvos de Aura Shards, gatilho da constelacao e da Enchantress; inclui criaturas encantamento)", ench, tl)
mostra("Criaturas na lista (Aura Shards e Purphoros disparam quando entram; alvo de blink)", [n for n in nomes if "Creature" in tl(n)], tl)
nao_cr = [n for n in nomes if "Land" not in tl(n) and "Creature" not in tl(n)]
mostra("Magias nao-criatura (nao-terreno) na lista (cada uma conjurada dispara o Displacer Kitten)", nao_cr, tl)
# Changeling/Kindred: contam em toda zona
chg = [n for n in nomes if re.search(r"(?i)changeling|kindred", tl(n) + " " + ot(n))]
mostra("Changeling/Kindred na lista", chg, tl)

# --- fichas que a lista cria ---------------------------------------------------------------------------------------------------------------------------------------------------------
fich = []
for n in nomes:
    for m in re.finditer(r"(?i)creates?\b[^.]*?token[^.]*\.?", ot(n)):
        fich.append((n, m.group(0).strip().replace("\n", " ")))
p(f"\nCartas da lista que criam ficha (oraculo): {len({n for n, _ in fich})}")
for n, t in fich:
    p(f"   {n}: {t[:150]}")
p("\nTipos de ficha que a lista cria (extraidos do texto: 'create ... <tipo> ... token'):")
tipos = {}
for n, t in fich:
    m = re.search(r"(?i)(\d+/\d+|X/X)?\s*([A-Za-z ]*?)\s*(creature|artifact|enchantment)?\s*tokens?", t)
    tipos.setdefault(re.sub(r"\s+", " ", t[:90]), []).append(n)
for k, v in tipos.items():
    p(f"   {k}  <- {v}")
# a ficha de Shrine: alguma carta da lista cria Shrine em ficha?
mostra("Cartas da lista que criam ficha de Shrine/encantamento (alimentariam Hondens/Boundless/Tranquil)", [n for n in nomes if re.search(r"(?i)create[^.]*\b(shrine|enchantment)\b[^.]*token", ot(n))])
mostra("Cartas da lista que criam ficha de criatura (Aura Shards/Purphoros/constelacao-de-criatura disparam)", [n for n in nomes if re.search(r"(?i)create[^.]*creature[^.]*token|create[^.]*\d/\d[^.]*token", ot(n))])

# --- Seedborn Muse -----------------------------------------------------------------------------------------------------------------------------------------------------------------------
tap = [n for n in nomes if re.search(r"\{T\}", ot(n)) and "Land" not in tl(n)]
mostra("Permanentes NAO-terreno com habilidade que paga {T} (o Muse desvira no turno de CADA oponente: janelas extras so' para o que se usa a velocidade de instantaneo)", tap, lambda n: tl(n))
tap_inst = [n for n in tap if not re.search(r"(?i)activate (only )?(this ability )?(only )?as a sorcery|only as a sorcery", ot(n))]
mostra("... dessas, sem 'activate only as a sorcery' no oraculo (instant speed)", tap_inst)
mostra("Terrenos com habilidade que paga {T} alem do mana (utilidade)", [n for n in nomes if "Land" in tl(n) and re.search(r"\{T\}[^:\n]*:", ot(n)) and not re.search(r"(?i)^\{T\}: Add", ot(n).split("\n")[0])][:40])
mostra("Permanentes da lista com 'doesn't untap' / 'don't untap' (o Muse desvirar e' irrelevante pra elas)", [n for n in nomes if re.search(r"(?i)doesn.t untap|don.t untap", ot(n))])
mostra("Cartas que desvirar (untap) permanentes alem do Muse", [n for n in nomes if re.search(r"(?i)\buntap\b", ot(n)) and n != "Seedborn Muse"], lambda n: ot(n).split("\n")[0][:90])

# --- Displacer Kitten -------------------------------------------------------------------------------------------------------------------------------------------------------------------
etb = [n for n in nomes if re.search(r"(?i)\bwhen(ever)?\b[^.]*enters", ot(n)) and "Land" not in tl(n)]
mostra("Permanentes nao-terreno com gatilho de entrada (alvos do Kitten/Cloudshift/Flicker/Soulherder)", etb, lambda n: tl(n))
mostra("Cartas da lista que ja' fazem blink/flicker", [n for n in nomes if re.search(r"(?i)exile[^.]*(then )?return[^.]*to the battlefield|blink|flicker", ot(n))], lambda n: ot(n)[:100].replace("\n", " "))
mostra("Cartas da lista com 'noncreature spell' (gatilho de conjuracao, alem do Kitten)", [n for n in nomes if re.search(r"(?i)noncreature spell", ot(n))])
mostra("Cartas da lista com gatilho de conjurar encantamento ('you cast an enchantment spell')", [n for n in nomes if re.search(r"(?i)cast an enchantment spell|enchantment spell", ot(n))])

# --- Teferi's Protection ---------------------------------------------------------------------------------------------------------------------------------------------------------------
mostra("Cartas da lista com protecao/phase out/indestrutivel/hexproof/contramagica (o que o Teferi's Protection duplica)", [n for n in nomes if re.search(r"(?i)phase out|phases out|hexproof|indestructible|counter target|protection from|can.t be countered|shroud", ot(n))],
       lambda n: ot(n)[:90].replace("\n", " "))
mostra("Removals/wipes na lista", [n for n in nomes if re.search(r"(?i)destroy all|exile all|each creature|destroy target|exile target", ot(n))], lambda n: ot(n)[:80].replace("\n", " "))

# --- Aura Shards ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------
mostra("Cartas da lista com 'whenever a creature you control enters' (outros motores de ETB de criatura; Aura Shards e' um deles)", [n for n in nomes if re.search(r"(?i)whenever (a|another) (nontoken )?creature[^.]*enters", ot(n))], lambda n: ot(n)[:90].replace("\n", " "))

# --- candidatas --------------------------------------------------------------------------------------------------------------------------------------------------------------------------
p("\nCandidatas: tipo, MV, Game Changer (flag do cache, que segue a Wizards de 2026-12-14), oraculo")
for n in CAND:
    c = card(n)
    p(f"  {n:32s} {c['type_line']:48s} MV{c['cmc']:.0f} GC={c.get('game_changer')} | {ot(n)[:140].replace(chr(10), ' / ')}")
p("\nCortaveis:")
for n in CORTAVEIS:
    c = card(n)
    p(f"  {n:32s} {c['type_line']:48s} MV{c['cmc']:.0f} GC={c.get('game_changer')} cat={c.get('game_changer_categoria')}")
gcs = [n for n in nomes if card(n).get("game_changer")]
p(f"\nGame Changers na lista do Hei Bai (flag do cache, lista vigente da Wizards): {len(gcs)} -> {gcs}")
assert set(gcs) == set(CORTAVEIS), gcs
p("Candidatas que sao Game Changer:", [n for n in CAND if card(n).get("game_changer")] or "nenhuma")
os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
open(SAIDA, "w", encoding="utf-8").write("\n".join(out) + "\n")
