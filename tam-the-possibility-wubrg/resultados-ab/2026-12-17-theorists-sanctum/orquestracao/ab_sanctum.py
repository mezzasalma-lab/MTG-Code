"""A/B pareado "Theorist's Sanctum entra no Tam" (2026-12-17; pedido do usuario: "E a adicao de Theorist's Sanctum ao deck da Tam?"; o usuario NAO nomeou carta para sair).
Cada variante troca UMA carta da lista pela Sanctum NA MESMA POSICAO (`SWAPS` + `SWAP_IN_PLACE`, o sim ja' faz) com a mesma semente nas duas pontas; a base e' a lista atual (36 terrenos, Sanctum fora). Nada e' trocado na
lista real: e' medicao. Modos: `padrao` (goldfish), `resiliencia` (3 oponentes simulados) e `playtester` (resiliencia com o perfil calibrado nos 5 goldfish manuais do usuario: OPP_PLAYTESTER + OPP_CARD_MIX).

Uso:  python3 ab_sanctum.py run <N> <seed0> <modo|todos> <grupo|variante> [...]     (grupos/variantes em config.json; retoma de onde parou: pula arquivo existente)
      python3 ab_sanctum.py sum <N> <seed0> <modo>                                  (refaz as tabelas SO' dos brutos arquivados; escreve ../resumos/ab_N<N>_<modo>.txt)
Saida: ../dados/ab_N<N>_s<seed0>_<modo>__<variante>.json.xz (formato colunas-v1 do abgen.py, UMA variante por arquivo, todos os campos numericos de cada partida) e o sinal ../dados/.pronto_<mesmo nome>
(arquivo de sinal, nunca `pgrep -f`). PYTHONHASHSEED=0 fixado por re-execucao (reprodutibilidade entre processos)."""
import json, os, sys, time
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable] + sys.argv)
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A
import statistics as st

ARQ = os.path.abspath(os.path.join(AQUI, ".."))
DECK = os.path.abspath(os.path.join(ARQ, "..", ".."))
CFG = json.load(open(os.path.join(AQUI, "config.json")))
SIM = os.path.join(DECK, CFG["sim"])
TURNS = CFG["turns"]
DADOS = os.path.join(ARQ, "dados")
RES = os.path.join(ARQ, "resumos")
os.makedirs(DADOS, exist_ok=True)
os.makedirs(RES, exist_ok=True)


def stem(N, seed0, modo, var):
    return f"ab_N{N}_s{seed0}_{modo}__{var}"


def flags_de(modo, var):
    """Flags da variante + as do modo (perfil playtester). `SWAPS` vira tupla de tuplas."""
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
            funcao = CFG["modos"][modo]["funcao"]
            rs = A.serie_paralela(SIM, f"abs_{v}_{modo}", DECK, flags_de(modo, v), funcao, range(seed0, seed0 + N), TURNS, None, tuple(CFG["ignora_campos"]))
            A.salvar_raw(os.path.join(DADOS, nome), {v: rs})
            open(os.path.join(DADOS, f".pronto_{nome}"), "w").write("ok\n")
            print(f"{nome}: {time.time() - t0:.0f}s", flush=True)


def carrega(N, seed0, modo, v):
    p = os.path.join(DADOS, stem(N, seed0, modo, v))
    if not os.path.exists(p + ".json.xz") or not os.path.exists(os.path.join(DADOS, f".pronto_{stem(N, seed0, modo, v)}")):
        return None
    return A.carregar_raw(p)[v]


def soma(N, seed0, modo):
    base = carrega(N, seed0, modo, "base")
    if base is None:
        raise SystemExit("falta a base")
    dest = CFG["destaque"]
    linhas = [f"A/B Sanctum: N={N} sementes {seed0}..{seed0 + N - 1}, {TURNS} turnos, modo {modo}; variante - base (mesma semente, troca na mesma posicao); IC95% = 1,96*dp(dif)/raiz(N). So' os indicadores listados (limitados); `*` = |dif| > IC."]
    pres = {}
    for v in CFG["variantes"]:
        if v == "base":
            continue
        r = carrega(N, seed0, modo, v)
        if r is None:
            continue
        pres[v] = r
        linhas.append("")
        linhas.append(A.tabela_pareada(base, r, dest, limite=0, rotulo=f"[{v} - base]"))
        # condicional: so' as sementes em que a Sanctum chegou a entrar em campo (a carta e' 1 em 99: o incondicional dilui)
        # (corrigido em 2026-12-17: o filtro antigo lia `first_sanctum_turn__nunca`, coluna que e' 0.0 em TODA partida porque o atributo so' existe quando a marca dispara; pegava as 2.000 sementes. O contador real e' m_sanctum_entered_*)
        idx = [i for i, x in enumerate(r) if x[1].get("m_sanctum_entered_tapped", 0.0) + x[1].get("m_sanctum_entered_untapped", 0.0) > 0]
        dj = sum(1 for (fa, x), (fb, y) in zip(base, r) if any(x[c] != y[c] for c in (set(x) & set(y)) if not c.startswith("m_") and c != "len_m" and "sanctum" not in c))
        linhas.append(f"  partidas que diferem em campo de JOGO (numericos comuns, sem m_*, sem len_m, sem colunas sanctum): {dj} ({100 * dj / len(r):.1f}%); Sanctum entrou em campo em {len(idx)} ({100 * len(idx) / len(r):.1f}%)")
        if idx:
            b2 = [base[i] for i in idx]
            r2 = [r[i] for i in idx]
            dj2 = sum(1 for (fa, x), (fb, y) in zip(b2, r2) if any(x[c] != y[c] for c in (set(x) & set(y)) if not c.startswith("m_") and c != "len_m" and "sanctum" not in c))
            linhas.append(A.tabela_pareada(b2, r2, dest, limite=0, rotulo=f"[{v} - base] CONDICIONAL (so' as {len(idx)} sementes em que a Sanctum entrou em campo; {dj2} delas ({100 * dj2 / len(idx):.1f}%) diferem em campo de JOGO)"))
    if len(pres) > 1:
        vs = list(pres)
        linhas.append("")
        linhas.append("Variantes diferem entre si? (fracao de partidas com impressao digital IDENTICA, par a par; < 100% em todo par = nao e' vacuo)")
        for i, a in enumerate(vs):
            for b in vs[i + 1:]:
                ig = sum(1 for x, y in zip(pres[a], pres[b]) if x[0] == y[0])
                linhas.append(f"  {a} x {b}: {100 * ig / len(pres[a]):.1f}%")
        for a in vs:
            ig = sum(1 for x, y in zip(base, pres[a]) if x[0] == y[0])
            linhas.append(f"  base x {a}: {100 * ig / len(base):.1f}%")
    txt = "\n".join(linhas)
    open(os.path.join(RES, f"ab_N{N}_{modo}.txt"), "w").write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    cmd = sys.argv[1]
    N, seed0 = int(sys.argv[2]), int(sys.argv[3])
    modo = sys.argv[4]
    modos = list(CFG["modos"]) if modo == "todos" else [modo]
    if cmd == "run":
        run(N, seed0, modos, sys.argv[5:])
    elif cmd == "sum":
        soma(N, seed0, modo)
