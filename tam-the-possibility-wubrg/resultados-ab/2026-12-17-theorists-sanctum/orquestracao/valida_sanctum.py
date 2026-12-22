"""Validacao do modelo da Theorist's Sanctum no simulador do Tam (2026-12-17; Regra #10 do CLAUDE.md). Etapas:
  smoke  -> importa o simulador vivo e o snapshot ANTES, confere biblioteca (99 cartas, 0 desconhecidas, 0 duplicadas nao basicas) e roda 200 partidas por modo (lista atual E variante com a Sanctum no lugar do Baxter Building);
  bitid  -> N partidas (padrao e resiliencia) com a LISTA ATUAL (Sanctum fora): arquivo vivo com as 3 chaves SANCTUM_* DESLIGADAS == snapshot ANTES, e arquivo vivo com as 3 LIGADAS == snapshot ANTES
            (a carta nao esta na lista, entao o codigo novo nao pode mudar nenhuma partida; o codigo compartilhado tocado: `_DATA`, `land_enters_tapped`, `put_land_onto_battlefield`, `ACTIONS`);
  reg    -> regressao (excecoes + invariantes genericas do abgen) com a lista atual (chaves ligadas e desligadas) e com a Sanctum no lugar do Baxter (chaves ligadas e desligadas), dois modos + perfil playtester.
Impressao digital = o resultado INTEIRO (campo a campo), sementes 5_000_000+i. Uso: python3 valida_sanctum.py [smoke|bitid|reg|tudo] [N_bitid] [N_reg]"""
import collections, json, os, sys
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable] + sys.argv)
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A

ARQ = os.path.abspath(os.path.join(AQUI, ".."))
DECK = os.path.abspath(os.path.join(ARQ, "..", ".."))
CFG = json.load(open(os.path.join(AQUI, "config.json")))
SIM = os.path.join(DECK, CFG["sim"])
SNAP = os.path.join(ARQ, CFG["snapshot"])
TURNS = CFG["turns"]
OFF, ON = CFG["chaves_sanctum_desligadas"], CFG["chaves_sanctum_ligadas"]
SWAP = {"SWAPS": (("Baxter Building", "Theorist's Sanctum"),)}
ETAPA = sys.argv[1] if len(sys.argv) > 1 else "tudo"
NBIT = int(sys.argv[2]) if len(sys.argv) > 2 else 20000
NREG = int(sys.argv[3]) if len(sys.argv) > 3 else 20000
MODOS = {"padrao": ("padrao", {}), "resiliencia": ("resiliencia", {}), "playtester": ("resiliencia", {"OPP_PLAYTESTER": True, "OPP_CARD_MIX": True})}
os.makedirs(os.path.join(ARQ, "resumos"), exist_ok=True)


def out(nome, txt):
    open(os.path.join(ARQ, "resumos", nome), "w").write(txt if txt.endswith("\n") else txt + "\n")
    print(txt, flush=True)


def smoke():
    linhas = []
    for rot, caminho, fl in (("DEPOIS (arquivo vivo)", SIM, {}), ("ANTES (snapshot)", SNAP, {})):
        m = A.carrega(caminho, "smoke_" + rot[:3], DECK)
        bl = list(m.BASE_LIBRARY)
        desc = [n for n in set(bl) if n not in m.CARD_DB]
        cnt = collections.Counter(bl)
        dup = sorted(n for n, k in cnt.items() if k > 1)
        linhas.append(f"{rot}: cartas na biblioteca={len(bl)} | distintas={len(cnt)} | desconhecidas (fora do CARD_DB)={desc} | duplicadas={dup} | Sanctum na biblioteca={'Theorist' + chr(39) + 's Sanctum' in bl}")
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
    m = A.carrega(SIM, "smoke_swap", DECK)
    m.SWAPS = SWAP["SWAPS"]
    lib = m.current_library()
    cnt = collections.Counter(lib)
    linhas.append(f"VARIANTE Sanctum no lugar do Baxter: cartas={len(lib)} | distintas={len(cnt)} | Sanctum={cnt.get(chr(84) + 'heorist' + chr(39) + 's Sanctum', 0)} | Baxter={cnt.get('Baxter Building', 0)} | desconhecidas={[n for n in cnt if n not in m.CARD_DB]}")
    for modo, (fn, flm) in MODOS.items():
        for k, v in flm.items():
            setattr(m, k, v)
        exc = 0; ent = 0
        for sd in range(1_000_000, 1_000_200):
            try:
                s = A.chama(m, fn, sd, TURNS)
                ent += 1 if (s.m.get("sanctum_entered_tapped", 0) + s.m.get("sanctum_entered_untapped", 0)) else 0
            except Exception:
                exc += 1
        linhas.append(f"   200 partidas da variante, modo {modo}: excecoes={exc} | partidas com a Sanctum em campo={ent} (tem de ser > 0)")
    linhas.append("chaves da Sanctum no arquivo vivo: " + ", ".join(f"{k}={getattr(m, k, 'AUSENTE')}" for k in OFF))
    out("smoke.txt", "\n".join(linhas))


def bitid():
    linhas = [f"Bit-identidade com a LISTA ATUAL (Sanctum fora da biblioteca): N={NBIT} por modo, sementes 5_000_000+i; impressao digital do resultado INTEIRO. ANTES = snapshot (3910548); "
              f"OFF = arquivo vivo com {OFF}; ON = arquivo vivo com {ON}."]
    seeds = range(5_000_000, 5_000_000 + NBIT)
    for modo in ("padrao", "resiliencia"):
        fn, flm = MODOS[modo]
        a = A.serie_paralela(SNAP, "bi_antes_" + modo, DECK, flm, fn, seeds, TURNS, None, ())
        d_off = A.serie_paralela(SIM, "bi_off_" + modo, DECK, dict(OFF, **flm), fn, seeds, TURNS, None, ())
        d_on = A.serie_paralela(SIM, "bi_on_" + modo, DECK, dict(ON, **flm), fn, seeds, TURNS, None, ())
        for rot, d in (("OFF", d_off), ("ON", d_on)):
            dif = sum(1 for x, y in zip(a, d) if x[0] != y[0])
            linhas.append(f"{modo}: {rot} x ANTES: N={NBIT} partidas diferentes={dif} -> {'BIT-IDENTICO' if dif == 0 else 'DIVERGE'}")
    out("bitident_%d.txt" % NBIT, "\n".join(linhas))


def reg():
    linhas = [f"Regressao: N={NREG} por configuracao/modo, sementes 5_000_000+i; excecoes + invariantes genericas (carta acima do baralho em alguma zona; contadores negativos)"]
    confs = (("lista_atual chaves_ON", dict(ON)), ("lista_atual chaves_OFF", dict(OFF)), ("Sanctum_no_lugar_do_Baxter chaves_ON", dict(ON, **SWAP)), ("Sanctum_no_lugar_do_Baxter chaves_OFF", dict(OFF, **SWAP)))
    for rot, fl in confs:
        for modo, (fn, flm) in MODOS.items():
            r = A.regressao(SIM, f"reg_{rot[:6]}_{modo}", DECK, dict(fl, **flm), fn, NREG, 5_000_000, TURNS, None)
            linhas.append(f"{rot:40s} {modo:12s} partidas ok={r['partidas_ok']} | excecoes={sum(r['excecoes'].values())} {r['excecoes'] or ''} | carta acima do baralho={r['carta_acima_do_baralho']} | campos negativos={r['campos_negativos']}")
    out("regressao_%d.txt" % NREG, "\n".join(linhas))


if ETAPA in ("smoke", "tudo"):
    smoke()
if ETAPA in ("bitid", "tudo"):
    bitid()
if ETAPA in ("reg", "tudo"):
    reg()
