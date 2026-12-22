"""Validacao FINAL (partes 1+2+3) do modelo das 14 candidatas de Empower Jace no simulador do Tam (2026-12-18; Regra #10 do CLAUDE.md). Lê config4.json (base com as 27 chaves booleanas)
e as candidatas de config.json (parte 1) + config2.json (parte 2) + config4.json (parte 3: Avatar of Burgeoning Echoes, Way of the Cryomancer). Etapas:
  smoke  -> importa o simulador vivo e o snapshot ANTES, confere biblioteca (99 cartas, 0 desconhecidas, 0 duplicadas nao basicas), roda 200 partidas por modo (lista atual e cada candidata no lugar do S1, mais o corpo inerte)
            e confere que o contador de uso de cada candidata e' > 0 (ao menos num dos 3 modos);
  bitid  -> N partidas (padrao e resiliencia) com a LISTA ATUAL: arquivo vivo com TODAS as chaves DESLIGADAS == snapshot ANTES, e com as chaves no PADRAO (ligadas) == snapshot ANTES; 3a leitura INFORMATIVA: FOOD_SACRIFICE_LIFE;
  reg    -> regressao (excecoes + invariantes genericas do abgen) com a lista atual (chaves ligadas e desligadas), com cada candidata no lugar do S1 (chaves ligadas) e combinacoes extras, 3 modos.
Impressao digital = o resultado INTEIRO (campo a campo), sementes 5_000_000+i. Uso: python3 valida_empower2.py [smoke|bitid|reg|tudo] [N_bitid] [N_reg] [sufixo_do_arquivo]"""
import collections, json, os, sys
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable] + sys.argv)
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A

ARQ = os.path.abspath(os.path.join(AQUI, ".."))
DECK = os.path.abspath(os.path.join(ARQ, "..", ".."))
CFG = json.load(open(os.path.join(AQUI, "config4.json")))
CFG1 = json.load(open(os.path.join(AQUI, "config.json")))
CFG2 = json.load(open(os.path.join(AQUI, "config2.json")))
SIM = os.path.join(DECK, CFG["sim"])
SNAP = os.path.join(ARQ, "codigo", "tam_goldfish_v1_ANTES.py")
TURNS = CFG["turns"]
S1, S2, S3 = CFG["slots"]["S1"], CFG["slots"]["S2"], CFG["slots"]["S3"]
CANDS = dict(CFG1["candidatas"]); CANDS.update(CFG2["candidatas"]); CANDS.update(CFG["candidatas"])
INERTE = "Controle inerte (harness)"
ON = {k: v for k, v in CFG["variantes"]["base"].items() if k != "SWAPS"}
OFF = {k: False for k in ON}
ETAPA = sys.argv[1] if len(sys.argv) > 1 else "tudo"
NBIT = int(sys.argv[2]) if len(sys.argv) > 2 else 20000
NREG = int(sys.argv[3]) if len(sys.argv) > 3 else 20000
SUF = sys.argv[4] if len(sys.argv) > 4 else ""
MODOS = {"padrao": ("padrao", {}), "resiliencia": ("resiliencia", {}), "playtester": ("resiliencia", {"OPP_PLAYTESTER": True, "OPP_CARD_MIX": True})}
CONTADORES = {"Mentor": ("mentor_triggers",), "Protege": ("protege_resolved",), "Machinations": ("machinations_resolved",), "JaceRS": ("jace_rs_plus1_islands", "jace_rs_minus3", "jace_rs_zero_activations"),
              "Oculus": ("etb_creature_empowers",), "Amphisbaena": ("etb_creature_empowers",), "Keeper": ("etb_creature_empowers",), "Proxy": ("etb_creature_empowers", "proxy_activations"),
              "TamRes": ("tamres_resolved", "tamres_counters"), "VFM": ("vfm_resolved", "vfm_mode_empower"), "Rewrite": ("rewrite_resolved", "rewrite_returns"), "Fatehold": ("fatehold_resolved",),
              "Avatar": ("avatar_landfall", "avatar_first_casts"), "Cryo": ("cryo_arms",)}
os.makedirs(os.path.join(ARQ, "resumos"), exist_ok=True)


def out(nome, txt):
    open(os.path.join(ARQ, "resumos", nome), "w").write(txt if txt.endswith("\n") else txt + "\n")
    print(txt, flush=True)


def swap(carta, slot=None, **chv):
    d = dict(ON)
    d.update(chv)
    d["SWAPS"] = (((slot or S1), carta),)
    return d


def smoke():
    linhas = []
    for rot, caminho in (("DEPOIS (arquivo vivo)", SIM), ("ANTES (snapshot)", SNAP)):
        m = A.carrega(caminho, "smoke_" + rot[:3], DECK)
        bl = list(m.BASE_LIBRARY)
        desc = [n for n in set(bl) if n not in m.CARD_DB]
        cnt = collections.Counter(bl)
        dup = sorted(n for n, k in cnt.items() if k > 1)
        linhas.append(f"{rot}: cartas na biblioteca={len(bl)} | distintas={len(cnt)} | desconhecidas (fora do CARD_DB)={desc} | duplicadas={dup} | candidatas na biblioteca={[c for c in CANDS.values() if c in bl]}")
        for modo, (fn, flm) in MODOS.items():
            exc = 0
            for k, v in flm.items():
                setattr(m, k, v)
            for sd in range(1_000_000, 1_000_200):
                try:
                    A.chama(m, fn, sd, TURNS)
                except Exception:
                    exc += 1
            linhas.append(f"   200 partidas modo {modo}: excecoes={exc}")
    casos = [(c, nome, {}) for c, nome in CANDS.items()] + [("Mentor", CANDS["Mentor"], {"FOOD_SACRIFICE_LIFE": True}), ("Machinations", CANDS["Machinations"], {"MACH_OPP_TURN": True}), ("INERTE", INERTE, {})]
    zero_uso = []
    for c, nome, chv in casos:
        m = A.carrega(SIM, "smoke_" + c, DECK)
        m.SWAPS = ((S1, nome),)
        for k, v in dict(ON, **chv).items():
            setattr(m, k, v)
        lib = m.current_library()
        cnt = collections.Counter(lib)
        linhas.append(f"VARIANTE {nome} no lugar de {S1} {chv or ''}: cartas={len(lib)} | distintas={len(cnt)} | presente={cnt.get(nome, 0)} | {S1} presente={cnt.get(S1, 0)} | desconhecidas={[n for n in cnt if n not in m.CARD_DB]}")
        total = collections.Counter()
        for modo, (fn, flm) in MODOS.items():
            for k, v in flm.items():
                setattr(m, k, v)
            exc = 0
            uso = collections.Counter(); jog = collections.Counter()
            for sd in range(1_000_000, 1_000_200):
                try:
                    s = A.chama(m, fn, sd, TURNS)
                except Exception:
                    exc += 1
                    continue
                for k in CONTADORES.get(c, ()) + (("food_sacrifices",) if chv.get("FOOD_SACRIFICE_LIFE") else ()) + (("machinations_cast_in_opp_turn",) if chv.get("MACH_OPP_TURN") else ()):
                    v = s.m.get(k, 0)
                    uso[k] += v
                    jog[k] += 1 if v else 0
                    total[k] += v
            linhas.append(f"   200 partidas, modo {modo}: excecoes={exc} | " + (" | ".join(f"{k}: soma={uso[k]} partidas>0={jog[k]}" for k in uso) or "(sem contador: corpo inerte)"))
        if c != "INERTE":
            vazios = [k for k in (CONTADORES.get(c, ()) + (("food_sacrifices",) if chv.get("FOOD_SACRIFICE_LIFE") else ()) + (("machinations_cast_in_opp_turn",) if chv.get("MACH_OPP_TURN") else ())) if total[k] == 0]
            if vazios:
                zero_uso.append((nome, vazios))
    linhas.append("contadores de uso com soma 0 nos 3 modos (esperado vazio, senao a verificacao e' vacua): " + (str(zero_uso) if zero_uso else "nenhum"))
    linhas.append("chaves no arquivo vivo: " + ", ".join(f"{k}={getattr(m, k, 'AUSENTE')}" for k in OFF))
    out("smoke_final%s.txt" % SUF, "\n".join(linhas))


def bitid():
    sha = open(os.path.join(ARQ, 'resumos', 'sha_antes.txt')).read().split()[0][:12] if os.path.exists(os.path.join(ARQ, 'resumos', 'sha_antes.txt')) else '?'
    linhas = [f"Bit-identidade FINAL (partes 1+2) com a LISTA ATUAL (nenhuma candidata na biblioteca): N={NBIT} por modo, sementes 5_000_000+i; impressao digital do resultado INTEIRO. ANTES = snapshot (sha256 {sha}); "
              f"OFF = arquivo vivo com {OFF}; ON = arquivo vivo com {ON}; FOOD = ON mais FOOD_SACRIFICE_LIFE=True (informativo)."]
    seeds = range(5_000_000, 5_000_000 + NBIT)
    for modo in ("padrao", "resiliencia"):
        fn, flm = MODOS[modo]
        a = A.serie_paralela(SNAP, "bi_antes_" + modo, DECK, flm, fn, seeds, TURNS, None, ())
        for rot, chv in (("OFF", OFF), ("ON", ON), ("FOOD (informativo)", dict(ON, FOOD_SACRIFICE_LIFE=True))):
            d = A.serie_paralela(SIM, "bi_" + rot[:4] + "_" + modo, DECK, dict(chv, **flm), fn, seeds, TURNS, None, ())
            dif = sum(1 for x, y in zip(a, d) if x[0] != y[0])
            veredito = ("BIT-IDENTICO" if dif == 0 else "DIVERGE") if "informativo" not in rot else "(informativo: so' dispara com Food + emblema da Dellian em campo; a chave fica DESLIGADA por padrao)"
            linhas.append(f"{modo}: {rot} x ANTES: N={NBIT} partidas diferentes={dif} -> {veredito}")
    out("bitident_final_%d%s.txt" % (NBIT, SUF), "\n".join(linhas))


def reg():
    linhas = [f"Regressao FINAL (partes 1+2): N={NREG} por configuracao/modo, sementes 5_000_000+i; excecoes + invariantes genericas (carta acima do baralho em alguma zona; contadores negativos)"]
    confs = [("lista_atual chaves_ON", dict(ON)), ("lista_atual chaves_OFF", dict(OFF))]
    for c, nome in CANDS.items():
        confs.append((f"{c} no lugar do S1 chaves_ON", swap(nome)))
    confs.append(("Machinations S1 MACH_OPP_TURN", swap(CANDS["Machinations"], MACH_OPP_TURN=True)))
    confs.append(("Mentor S1 FOOD_SACRIFICE_LIFE", swap(CANDS["Mentor"], FOOD_SACRIFICE_LIFE=True)))
    confs.append(("JaceRS no lugar do S3 chaves_ON", swap(CANDS["JaceRS"], slot=S3)))
    confs.append(("JaceRS S1 chaves_OFF", swap(CANDS["JaceRS"], **{k: False for k in ON})))
    confs.append(("Rewrite S2 chaves_ON", swap(CANDS["Rewrite"], slot=S2)))
    confs.append(("Proxy S3 chaves_ON", swap(CANDS["Proxy"], slot=S3)))
    confs.append(("VFM S2 chaves_ON", swap(CANDS["VFM"], slot=S2)))
    confs.append(("Oculus S1 chaves_OFF", swap(CANDS["Oculus"], **{k: False for k in ON})))
    confs.append(("Avatar S2 chaves_ON", swap(CANDS["Avatar"], slot=S2)))
    confs.append(("Avatar S3 terreno_primeiro", swap(CANDS["Avatar"], slot=S3, AVATAR_FIRST=False)))
    confs.append(("Avatar S1 chaves_OFF", swap(CANDS["Avatar"], **{k: False for k in ON})))
    confs.append(("Cryo S2 chaves_ON", swap(CANDS["Cryo"], slot=S2)))
    d_ = dict(ON); d_["SWAPS"] = ((S1, CANDS["Avatar"]), (S2, CANDS["Cryo"]), (S3, CANDS["Protege"]), ("Birds of Paradise", CANDS["Machinations"]))
    confs.append(("Avatar+Cryo+Protege+Machinations", d_))
    sel = os.environ.get("REG_SEL", "tudo")          # "lista" = so' as 2 primeiras configuracoes (lista atual, chaves ON/OFF); "cands" = as demais; "tudo" = todas
    if sel == "lista":
        confs = confs[:2]
    elif sel == "cands":
        confs = confs[2:]
    ms = os.environ.get("REG_MODOS", "padrao,resiliencia,playtester").split(",")
    linhas.append(f"(REG_SEL={sel}, REG_MODOS={ms}, {len(confs)} configuracoes)")
    for rot, fl in confs:
        for modo, (fn, flm) in ((k, v) for k, v in MODOS.items() if k in ms):
            r = A.regressao(SIM, f"reg_{rot[:6]}_{modo}", DECK, dict(fl, **flm), fn, NREG, 5_000_000, TURNS, None)
            linhas.append(f"{rot:40s} {modo:12s} partidas ok={r['partidas_ok']} | excecoes={sum(r['excecoes'].values())} {r['excecoes'] or ''} | carta acima do baralho={r['carta_acima_do_baralho']} | campos negativos={r['campos_negativos']}")
    out("regressao_final_%d%s.txt" % (NREG, SUF), "\n".join(linhas))


if ETAPA in ("smoke", "tudo"):
    smoke()
if ETAPA in ("bitid", "tudo"):
    bitid()
if ETAPA in ("reg", "tudo"):
    reg()
