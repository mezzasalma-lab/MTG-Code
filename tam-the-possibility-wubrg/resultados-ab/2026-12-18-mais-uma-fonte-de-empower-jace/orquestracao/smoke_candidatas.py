"""Fumaca das 4 candidatas de Empower Jace no simulador do Tam (2026-12-18): para cada candidata (e a combinacao de politicas MACH_OPP_TURN + FOOD_SACRIFICE_LIFE), poe a carta NO LUGAR de uma carta
da lista (SWAPS, SWAP_IN_PLACE), roda N partidas por modo e confere: 0 excecoes; a biblioteca tem 99 cartas, sem desconhecidas; o efeito da carta DISPARA em pelo menos uma partida (contador > 0: um smoke
que da' zero e' vacuo, CLAUDE.md Regra #10 item 4). Uso: python3 smoke_candidatas.py <simulador.py> [N]   (padrao: o arquivo vivo; N=300)."""
import collections, json, os, sys
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable] + sys.argv)
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A

ARQ = os.path.abspath(os.path.join(AQUI, ".."))
DECK = os.path.abspath(os.path.join(ARQ, "..", ".."))
SIM = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(DECK, "tam_goldfish_v1.py")
N = int(sys.argv[2]) if len(sys.argv) > 2 else 300
MODOS = {"padrao": ("padrao", {}), "resiliencia": ("resiliencia", {}), "playtester": ("resiliencia", {"OPP_PLAYTESTER": True, "OPP_CARD_MIX": True})}     # o 1o campo e' o `modo` de abgen.chama ("padrao" ou qualquer outro = interacao)
SLOT = "Oath of Teferi"       # carta da lista usada so' como lugar da troca (nao e' julgamento de valor; so' o smoke)
CASOS = [
    ("Way of the Mentor", {}, ["mentor_triggers", "empower_events"]),
    ("Way of the Mentor", {"FOOD_SACRIFICE_LIFE": True}, ["mentor_triggers", "food_sacrifices"]),
    ("Protege's Awakening", {}, ["protege_resolved"]),
    ("Jace's Machinations", {}, ["machinations_resolved"]),
    ("Jace's Machinations", {"MACH_OPP_TURN": True}, ["machinations_resolved", "machinations_cast_in_opp_turn"]),
    ("Jace, Reality Sculptor", {}, ["jace_rs_plus1_islands", "jace_rs_minus3"]),
]
linhas = [f"Fumaca: simulador={os.path.relpath(SIM, DECK) if SIM.startswith(DECK) else SIM}; N={N} partidas por caso/modo (sementes 1_000_000+i); a carta entra NO LUGAR de '{SLOT}' (SWAPS, SWAP_IN_PLACE)"]
m = A.carrega(SIM, "smoke_cand", DECK)
base_flags = {k: getattr(m, k) for k in ("MACH_OPP_TURN", "FOOD_SACRIFICE_LIFE", "OPP_PLAYTESTER", "OPP_CARD_MIX") if hasattr(m, k)}
for carta, flags, contadores in CASOS:
    for modo, (fn, flm) in MODOS.items():
        for k, v in base_flags.items():
            setattr(m, k, v)
        for k, v in dict(flags, **flm).items():
            setattr(m, k, v)
        m.SWAPS = ((SLOT, carta),)
        lib = m.current_library()
        cnt = collections.Counter(lib)
        desc = [n for n in cnt if n not in m.CARD_DB]
        exc = collections.Counter()
        tot = collections.Counter()
        com = collections.Counter()
        for i in range(N):
            try:
                s = A.chama(m, fn, 1_000_000 + i, 12)
            except Exception as e:
                exc[type(e).__name__ + ": " + str(e)[:60]] += 1
                continue
            sm = s[0].m if isinstance(s, tuple) else s.m
            for c in contadores:
                v = sm.get(c, 0)
                tot[c] += v
                com[c] += 1 if v > 0 else 0
        linhas.append(f"{carta:24s} {str(flags):32s} {modo:12s} cartas={len(lib)} (carta presente={cnt.get(carta, 0)}) desconhecidas={desc} excecoes={sum(exc.values())} {dict(exc) or ''} | "
                      + " | ".join(f"{c}: soma={tot[c]} partidas>0={com[c]}" for c in contadores))
m.SWAPS = ()
txt = "\n".join(linhas)
print(txt)
saida = os.path.join(ARQ, "resumos", "smoke_candidatas_%s.txt" % ("dev" if "scratchpad" in SIM else "vivo"))
os.makedirs(os.path.dirname(saida), exist_ok=True)
open(saida, "w").write(txt + "\n")
