"""A/B pareado da rodada "mais uma fonte de Empower Jace" no Tam (2026-12-18; pedido do usuario: "Acho que mais uma forma de Empower Jace vale a pena no deck, nao?"; ele NAO nomeou carta
nem slot). Cada variante troca UMA carta da lista por outra NA MESMA POSICAO (`SWAPS` + `SWAP_IN_PLACE`) com a mesma semente nas duas pontas; a base e' a lista atual. Nada e' trocado na lista
real: e' medicao. Modos: `padrao` (goldfish), `resiliencia` (3 oponentes simulados) e `playtester` (resiliencia + perfil calibrado: OPP_PLAYTESTER + OPP_CARD_MIX).

Uso:  python3 ab_empower.py <config.json> run <N> <seed0> <modo|todos> <grupo|variante> [...]   (retoma de onde parou: pula arquivo com sinal `.pronto_*`)
      python3 ab_empower.py <config.json> sum <N> <seed0> <modo>                               (refaz as tabelas SO' dos brutos arquivados; escreve resumos/<prefixo>_N<N>_<modo>.txt)
Saida: <pasta>/dados/<prefixo>_N<N>_s<seed0>_<modo>__<variante>.json.xz (formato colunas-v1 do abgen.py, UMA variante por arquivo) e o sinal `.pronto_<mesmo nome>` (nunca `pgrep -f`).
PYTHONHASHSEED=0 fixado por re-execucao. `config.json`: "prefixo", "destaque", "variantes" ({SWAPS:[[sai,entra]], <chave do sim>: valor}), "grupos", "base" (nome da variante base)."""
import json, os, sys, time
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable] + sys.argv)
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A

ARQ = os.path.abspath(os.path.join(AQUI, ".."))
DECK = os.path.abspath(os.path.join(ARQ, "..", ".."))
CFGP = sys.argv[1] if os.path.isabs(sys.argv[1]) else os.path.join(AQUI, sys.argv[1])
CFG = json.load(open(CFGP))
SIM = os.path.join(DECK, CFG.get("sim", "tam_goldfish_v1.py"))
TURNS = CFG["turns"]
PRE = CFG["prefixo"]
BASE = CFG.get("base", "base")
DADOS = os.path.join(ARQ, "dados")
RES = os.path.join(ARQ, "resumos")
os.makedirs(DADOS, exist_ok=True)
os.makedirs(RES, exist_ok=True)


def stem(N, seed0, modo, var):
    return f"{PRE}_N{N}_s{seed0}_{modo}__{var}"


def flags_de(modo, var):
    fl = dict(CFG["variantes"][var])
    fl["SWAPS"] = tuple(tuple(x) for x in fl.get("SWAPS", []))
    fl.update(CFG["modos"][modo]["flags"])
    return fl


def run(N, seed0, modos, specs):
    vs = []
    for s in specs:
        vs += CFG["grupos"][s] if s in CFG["grupos"] else [s]
    vs = list(dict.fromkeys(vs))
    for modo in modos:
        for v in vs:
            nome = stem(N, seed0, modo, v)
            if os.path.exists(os.path.join(DADOS, f".pronto_{nome}")):
                print("ja' pronto:", nome, flush=True)
                continue
            t0 = time.time()
            rs = A.serie_paralela(SIM, f"abe_{v}_{modo}", DECK, flags_de(modo, v), CFG["modos"][modo]["funcao"], range(seed0, seed0 + N), TURNS, None, tuple(CFG.get("ignora_campos", [])))
            A.salvar_raw(os.path.join(DADOS, nome), {v: rs})
            open(os.path.join(DADOS, f".pronto_{nome}"), "w").write("ok\n")
            print(f"{nome}: {time.time() - t0:.0f}s", flush=True)


def carrega(N, seed0, modo, v):
    p = os.path.join(DADOS, stem(N, seed0, modo, v))
    if not os.path.exists(p + ".json.xz") or not os.path.exists(os.path.join(DADOS, f".pronto_{stem(N, seed0, modo, v)}")):
        return None
    return A.carregar_raw(p)[v]


def soma(N, seed0, modo):
    base = carrega(N, seed0, modo, BASE)
    if base is None:
        raise SystemExit("falta a base")
    dest = CFG["destaque"]
    linhas = [f"A/B {PRE}: N={N} sementes {seed0}..{seed0 + N - 1}, {TURNS} turnos, modo {modo}; variante - base (mesma semente, troca na mesma posicao); IC95% = 1,96*dp(dif)/raiz(N). So' os indicadores listados (limitados); `*` = |dif| > IC."]
    pres = {}
    for v in CFG["variantes"]:
        if v == BASE:
            continue
        r = carrega(N, seed0, modo, v)
        if r is None:
            continue
        pres[v] = r
        linhas.append("")
        linhas.append(A.tabela_pareada(base, r, dest, limite=0, rotulo=f"[{v} - {BASE}]"))
        dj = sum(1 for (fa, x), (fb, y) in zip(base, r) if any(x[c] != y[c] for c in (set(x) & set(y)) if not c.startswith("m_") and c != "len_m"))
        linhas.append(f"  partidas que diferem em campo de JOGO (numericos comuns, sem m_*, sem len_m): {dj} ({100 * dj / len(r):.1f}%)")
    if len(pres) > 1 and CFG.get("compara_pares", True):
        vs = list(pres)
        linhas.append("")
        linhas.append("Variantes diferem entre si? (fracao de partidas com impressao digital IDENTICA, par a par; < 100% em todo par = nao e' vacuo)")
        for i, a in enumerate(vs):
            for b in vs[i + 1:]:
                ig = sum(1 for x, y in zip(pres[a], pres[b]) if x[0] == y[0])
                linhas.append(f"  {a} x {b}: {100 * ig / len(pres[a]):.1f}%")
        for a in vs:
            ig = sum(1 for x, y in zip(base, pres[a]) if x[0] == y[0])
            linhas.append(f"  {BASE} x {a}: {100 * ig / len(base):.1f}%")
    txt = "\n".join(linhas)
    open(os.path.join(RES, f"{PRE}_N{N}_{modo}.txt"), "w").write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    cmd = sys.argv[2]
    N, seed0 = int(sys.argv[3]), int(sys.argv[4])
    modo = sys.argv[5]
    modos = list(CFG["modos"]) if modo == "todos" else [modo]
    if cmd == "run":
        run(N, seed0, modos, sys.argv[6:])
    elif cmd == "sum":
        soma(N, seed0, modo)
