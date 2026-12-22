"""Revisao dos 47 decks contra a lista de Game Changers e as regras de Bracket oficiais de 2026-12-14 (Wizards, 'Commander Brackets Beta Update').
Le: `<deck>/lista.md` ATUAL, scryfall-cache/oracle-cache.json (oraculo), resumos/lista_atual.json e lista_anterior_derivada.json,
    dados/spellbook/<deck>.json (Commander Spellbook de 2026-12-14, com a lista atual), dados/bracket_declarado.json (lido a mao) e,
    para comparar, o Spellbook de 2026-10-28 de cada deck (quando existe).
Grava: resumos/revisao_decks.json e resumos/revisao_decks.md (tabela e detalhes) e, com --por-deck, `<deck>/resultados-ab/2026-12-14-bracket/LEIAME.md`.

CRITERIOS DUROS (contaveis; texto oficial arquivado em dados/brackets-beta-update-2026-12-14.texto.txt):
  Bracket 1-2: 0 Game Changers; 3: ate 3 GC e NENHUM de Permanent Fast Mana; 4: ate 6 GC, ate 3 deles Permanent Fast Mana; 5: sem restricoes.
  Nenhum bracket admite mass land denial ate o 4. Turnos extras: 'Do you intend to take more than one additional turn?' (heuristica: no maximo 1 carta de turno extra por deck nos Brackets 1-3).
  Combos de 2 cartas: barrados nos Brackets 1-3 SEM a clausula 'antes do turno 6' (que acabou); a barra vale para combo que voce teve a intencao de ter.
CRITERIOS DE INTENCAO (NAO sao calculaveis por script): combo de 2 cartas intencional, turno extra intencional, 'a experiencia que o deck cria'. Sao listados como 'sinal', nunca como veredito.
Uso: python3 -I revisa_decks.py <raiz do repositorio> [--por-deck]
"""
import collections, glob, json, os, re, sys

RAIZ = os.path.abspath(sys.argv[1])
POR_DECK = "--por-deck" in sys.argv
P = os.path.join(RAIZ, "game-changers", "2026-12-14-atualizacao-oficial")
cache = json.load(open(os.path.join(RAIZ, "scryfall-cache", "oracle-cache.json"), encoding="utf-8"))
atual = json.load(open(os.path.join(P, "resumos", "lista_atual.json"), encoding="utf-8"))
anterior = json.load(open(os.path.join(P, "resumos", "lista_anterior_derivada.json"), encoding="utf-8"))
decl = json.load(open(os.path.join(P, "dados", "bracket_declarado.json"), encoding="utf-8"))
EXTRA_MAO = {k: v for k, v in json.load(open(os.path.join(P, "dados", "turno_extra_lido_a_mao.json"), encoding="utf-8")).items() if not k.startswith("_")}
MLD_MAO = {k: v for k, v in json.load(open(os.path.join(P, "dados", "mld_lido_a_mao.json"), encoding="utf-8")).items() if not k.startswith("_")}
res_nomes = json.load(open(os.path.join(P, "dados", "spellbook", "nomes_resolvidos.json"), encoding="utf-8"))["reconhece"]
EXCL = re.compile(r"mudan|altera|game changers|links|notas|trocas|sugest|fora do|maybe|considera|sideboard|cortad|removid", re.I)


def frente(n): return n.split(" // ")[0]


GC_NOVO = {frente(n): atual["categoria_de"][n] for n in atual["cartas"]}
GC_ANT = {frente(n) for n in anterior["cartas"]}
ADICOES = sorted(set(GC_NOVO) - GC_ANT)
REMOCOES = sorted(GC_ANT - set(GC_NOVO))
assert len(GC_NOVO) == 59 and len(GC_ANT) == 53 and len(ADICOES) == 10 and len(REMOCOES) == 4

CACHE_FRENTE = {}
for k in cache: CACHE_FRENTE.setdefault(frente(k).lower(), k)


def chave_cache(n):
    for cand in (n, res_nomes.get(n) or n):
        if cand in cache: return cand
        k = CACHE_FRENTE.get(frente(cand).lower())
        if k: return k
    return None


def parse(path):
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


RE_EXTRA = re.compile(r"\b(extra|additional) turns?\b", re.I)
RE_MLD = re.compile(r"(destroy|exile|sacrifice|sacrifices|return) (all|each|every|half of|x|\d+|two|three|four|five|six|seven)( nonbasic| basic| untapped| tapped| other)? lands?\b", re.I)


def oraculo(k):
    v = cache[k]; t = v.get("oracle_text") or ""
    if v.get("card_faces"): t += "\n" + "\n".join((f.get("oracle_text") or "") for f in v["card_faces"])
    return t


def piso_duro(gc, fm, mld):
    """Bracket minimo imposto pelos criterios contaveis (None = nenhum criterio duro alem de B1/B2)."""
    if mld or gc > 6 or fm > 3: return 5
    if gc > 3 or fm >= 1: return 4
    if gc >= 1: return 3
    return None


def piso_duro_antigo(gc):
    if gc > 3: return 4
    if gc >= 1: return 3
    return None


linhas, saida = [], {}
decks = sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(RAIZ, "*", "lista.md")))
assert len(decks) == 47
for d in decks:
    cmd, main = parse(os.path.join(RAIZ, d, "lista.md"))
    nomes = [n for n, _ in cmd + main]
    sem_cache = [n for n in nomes if chave_cache(n) is None]
    fr = {frente(res_nomes.get(n) or n) for n in nomes} | {frente(n) for n in nomes}
    gc_novo = sorted(n for n in fr if n in GC_NOVO)
    gc_ant = sorted(n for n in fr if n in GC_ANT)
    fm = [n for n in gc_novo if GC_NOVO[n] == "Permanent Fast Mana"]
    extra_cand = sorted({chave_cache(n) for n in nomes if chave_cache(n) and RE_EXTRA.search(oraculo(chave_cache(n)))})
    extra = [c for c in extra_cand if EXTRA_MAO.get(c, {}).get("decisao", "proprio") == "proprio"]      # so' as em que o turno extra e' MEU (desconhecida = propria, falha segura)
    extra_oponente = [c for c in extra_cand if EXTRA_MAO.get(c, {}).get("decisao") == "oponente"]
    mld_cand = sorted({chave_cache(n) for n in nomes if chave_cache(n) and RE_MLD.search(oraculo(chave_cache(n)))})
    sb = json.load(open(os.path.join(P, "dados", "spellbook", f"{d}.json"), encoding="utf-8"))
    assert sb["controle_positivo_basalt_rings_apareceu"] and sb["controle_de_corte_sumiu"] and not sb["nomes_nao_reconhecidos"], d
    combos2, sb_extra, sb_mld, sb_gc = {}, set(), set(), set()
    for o in sb["opcoes_de_comandante"]:
        for k, v in o["incluidos"].items():
            if len(v["usa"]) == 2: combos2[k] = {"produz": v["produz"], "tag": v["bracketTag"], "id": v["id"]}
        e = o["estimate_bracket"]; sb_extra |= set(e["extra_turn"]); sb_mld |= set(e["mass_land_denial"]); sb_gc |= {frente(x) for x in e["game_changers"]}
    antigo = os.path.join(RAIZ, d, "resultados-ab", "2026-10-28-spellbook", "dados", f"spellbook_{d}_2026-10-28.json")
    combos2_1028 = None
    if os.path.exists(antigo):
        a = json.load(open(antigo, encoding="utf-8")); combos2_1028 = sorted({k for o in a["opcoes_de_comandante"] for k, v in o["incluidos"].items() if len(v["usa"]) == 2})
    dec = decl.get(d, {"bracket": None, "fonte": "nenhuma declaracao encontrada (precon ou sem registro)"})
    D = dec["bracket"]
    cand_mld = sorted(set(mld_cand) | sb_mld)
    nao_lidas = [c for c in cand_mld if c not in MLD_MAO]          # candidata nova que ninguem leu: conta como MLD ate' ser lida (falha segura)
    mld_duro = nao_lidas
    mld_sinal = [c for c in cand_mld if MLD_MAO.get(c, {}).get("decisao") == "sinal"]
    pn, pa = piso_duro(len(gc_novo), len(fm), bool(mld_duro)), piso_duro_antigo(len(gc_ant))
    sinais = []
    if combos2: sinais.append(f"{len(combos2)} combo(s) de 2 cartas no Spellbook")
    if len(extra) >= 2: sinais.append(f"{len(extra)} cartas de turno extra (heuristica: max 1 nos Brackets 1-3)")
    if mld_sinal: sinais.append("sinal de mass land denial (nao entra no piso duro): " + ", ".join(mld_sinal))
    if nao_lidas: sinais.append("candidata(s) a MLD AINDA NAO LIDAS A MAO: " + ", ".join(nao_lidas))
    if D is None:
        v = "SEM DECLARACAO"
        if pn != pa: v += f" (piso duro mudou: {pa} -> {pn})"
    elif pn is not None and D < pn:
        v = f"MUDA (criterio duro): o deck declarado B{D} exige no minimo B{pn} pela regra nova"
    elif D <= 3 and combos2:
        v = "REVISAR (intencao): combo(s) de 2 cartas presente(s); B1-3 barram sem a clausula do turno 6"
    elif D <= 3 and len(extra) >= 2:
        v = "REVISAR (intencao): 2+ cartas de turno extra"
    else:
        v = "MANTEM"
    saida[d] = {"deck": d, "total_cartas": sum(n for _, n in cmd + main), "declarado": D, "fonte_declaracao": dec["fonte"], "gc_antigo": gc_ant, "gc_novo": gc_novo,
                "gc_novo_por_categoria": dict(collections.Counter(GC_NOVO[n] for n in gc_novo)), "fast_mana_gc": fm, "adicoes_hoje_no_deck": [n for n in gc_novo if n in ADICOES],
                "remocoes_hoje_no_deck": [n for n in gc_ant if n in REMOCOES], "turno_extra_cartas": extra, "turno_extra_do_oponente_nao_conta": extra_oponente, "turno_extra_spellbook": sorted(sb_extra), "mld_candidatas_regex": mld_cand,
                "mld_spellbook": sorted(sb_mld), "mld_lido_a_mao": {c: MLD_MAO[c]["decisao"] for c in cand_mld if c in MLD_MAO}, "mld_nao_lidas": nao_lidas, "combos_2_cartas": combos2, "combos_2_cartas_2026_10_28": combos2_1028, "gc_marcados_pelo_spellbook_hoje": sorted(sb_gc),
                "piso_duro_antigo": pa, "piso_duro_novo": pn, "sinais_de_intencao": sinais, "veredito": v, "cartas_sem_entrada_no_cache": sem_cache,
                "bracket_tag_spellbook": [o["estimate_bracket"]["bracketTag"] for o in sb["opcoes_de_comandante"]]}
json.dump(saida, open(os.path.join(P, "resumos", "revisao_decks.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------- relatorio legivel
md = ["# Revisao dos decks contra a lista de Game Changers e os Brackets de 2026-12-14", "",
      "Gerado por `orquestracao/revisa_decks.py` (ver cabecalho do script para os criterios e o que NAO e' calculavel). Escala **antiga** nos numeros declarados (1 Exhibition, 2 Core, 3 Upgraded, 4 Optimized, 5 cEDH); **nova**: 2 Battlecruiser, 3 Clash, 4 High-Power, 5 Unlimited.", "",
      "| deck | decl. | GC antigo | GC novo | fast mana GC | turnos extra (cartas) | MLD? | combos de 2 cartas (hoje / 10-28) | piso duro antigo → novo | veredito |", "|---|---|---|---|---|---|---|---|---|---|"]
for d, r in saida.items():
    c28 = "n/d" if r["combos_2_cartas_2026_10_28"] is None else str(len(r["combos_2_cartas_2026_10_28"]))
    md.append(f"| `{d}` | {r['declarado'] if r['declarado'] else '—'} | {len(r['gc_antigo'])} | {len(r['gc_novo'])} | {len(r['fast_mana_gc'])} | {len(r['turno_extra_cartas'])} | "
              f"{'ler' if r['mld_nao_lidas'] else ('sinal' if 'sinal' in r['mld_lido_a_mao'].values() else 'não')} | {len(r['combos_2_cartas'])} / {c28} | {r['piso_duro_antigo'] or '—'} → {r['piso_duro_novo'] or '—'} | {r['veredito']} |")
grupos = collections.defaultdict(list)
for d, r in saida.items(): grupos[r["veredito"].split(" (")[0].split(":")[0]].append(d)
md += ["", "## Contagem por veredito", ""] + [f"- **{k}**: {len(v)} — " + ", ".join(f"`{x}`" for x in v) for k, v in sorted(grupos.items())]
md += ["", "## Detalhe por deck (só decks com algo a registrar)", ""]
for d, r in saida.items():
    tem = r["gc_antigo"] or r["gc_novo"] or r["turno_extra_cartas"] or r["combos_2_cartas"] or r["mld_candidatas_regex"] or r["mld_spellbook"]
    if not tem: continue
    md.append(f"### `{d}` — declarado: {r['declarado'] or '—'} ({r['fonte_declaracao']})")
    md.append(f"- Game Changers pela lista ANTIGA ({len(r['gc_antigo'])}): {', '.join(r['gc_antigo']) or '—'}")
    md.append(f"- Game Changers pela lista NOVA ({len(r['gc_novo'])}): {', '.join(f'{n} [{GC_NOVO[n]}]' for n in r['gc_novo']) or '—'}")
    if r["adicoes_hoje_no_deck"]: md.append(f"- **Entraram na lista hoje e estão no deck:** {', '.join(r['adicoes_hoje_no_deck'])}")
    if r["remocoes_hoje_no_deck"]: md.append(f"- **Saíram da lista hoje e estão no deck:** {', '.join(r['remocoes_hoje_no_deck'])}")
    if r["fast_mana_gc"]: md.append(f"- Permanent Fast Mana (GC): {', '.join(r['fast_mana_gc'])}")
    if r["turno_extra_cartas"]: md.append(f"- Cartas com 'extra/additional turn' no oráculo (regex; ler à mão): {', '.join(r['turno_extra_cartas'])}")
    if r["mld_candidatas_regex"] or r["mld_spellbook"]: md.append(f"- Candidatas a mass land denial: regex {r['mld_candidatas_regex']}, Spellbook {r['mld_spellbook']}")
    for k, v in r["combos_2_cartas"].items():
        novo = "" if r["combos_2_cartas_2026_10_28"] is None else ("" if k in r["combos_2_cartas_2026_10_28"] else " **[novo desde 10-28]**")
        md.append(f"- Combo de 2 cartas: {k} → {', '.join(v['produz'][:4])} (tag Spellbook {v['tag']}){novo}")
    if r["combos_2_cartas_2026_10_28"] is not None:
        sumiram = [k for k in r["combos_2_cartas_2026_10_28"] if k not in r["combos_2_cartas"]]
        if sumiram: md.append(f"- Combos de 2 cartas de 10-28 que NÃO aparecem mais: {sumiram}")
    if r["cartas_sem_entrada_no_cache"]: md.append(f"- ATENÇÃO, sem entrada no cache: {r['cartas_sem_entrada_no_cache']}")
    md.append(f"- **Veredito:** {r['veredito']}")
    md.append("")
open(os.path.join(P, "resumos", "revisao_decks.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md[:62]))

if POR_DECK:
    for d, r in saida.items():
        pasta = os.path.join(RAIZ, d, "resultados-ab", "2026-12-14-bracket"); os.makedirs(pasta, exist_ok=True)
        t = [f"# {d}: revisão contra os Game Changers e Brackets de 2026-12-14", "",
             "Gerado por `game-changers/2026-12-14-atualizacao-oficial/orquestracao/revisa_decks.py` (critérios, limites e dados: `game-changers/2026-12-14-atualizacao-oficial/LEIAME.md`; relatório central: `resumos/revisao_decks.md`).", "",
             f"- **Bracket declarado hoje:** {r['declarado'] or 'nenhum'} — {r['fonte_declaracao']}",
             f"- **Game Changers (lista antiga → nova):** {len(r['gc_antigo'])} → {len(r['gc_novo'])}" + (f" ({', '.join(r['gc_novo'])})" if r["gc_novo"] else ""),
             f"- **Permanent Fast Mana entre eles:** {len(r['fast_mana_gc'])}" + (f" ({', '.join(r['fast_mana_gc'])})" if r["fast_mana_gc"] else ""),
             f"- **Cartas de turno extra (regex no oráculo):** {', '.join(r['turno_extra_cartas']) or 'nenhuma'}",
             f"- **Combos de 2 cartas no Commander Spellbook (lista atual, 2026-12-14):** {len(r['combos_2_cartas'])}" + (": " + "; ".join(r["combos_2_cartas"]) if r["combos_2_cartas"] else ""),
             f"- **Veredito:** {r['veredito']}", "",
             "O que o script NÃO decide: intenção (combo de 2 cartas, turno extra), a experiência que o deck cria e a comparação com a mesa. Nenhuma carta da lista foi alterada."]
        open(os.path.join(pasta, "LEIAME.md"), "w", encoding="utf-8").write("\n".join(t) + "\n")
    print("LEIAME por deck gravados:", len(saida))
