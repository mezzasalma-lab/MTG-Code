"""OBSERVADOR SO' DE LEITURA (2026-12-27, rodada "Avatar of Burgeoning Echoes no Tam"): roda o MESMO simulador vivo, com as MESMAS chaves e sementes de uma variante da rodada anterior
(2026-12-18-mais-uma-fonte-de-empower-jace, `config5.json`), embrulhando `play_rounds`, `play_turn` e `main_phase` so' para LER o estado (nao muda nada do jogo) e registrar, por partida:
  visto  = 1o turno em que a carta (Avatar ou o corpo inerte) esta' fora da biblioteca (mao, campo, cemiterio ou exilio) ao fim de uma fase principal ou do turno;
  campo  = 1o turno em que a carta esta' no CAMPO ao fim de uma fase principal ou do turno (so' o estado real; os ensaios a seco rodam em copias profundas e sao ignorados por `state is real`);
  lf_T / terrenos_T = `m["avatar_landfall"]` (disparos do landfall) e `m["lands_entered_total"]` (terrenos que entraram) acumulados ao fim do turno T (T = 3..10).
PROVA DE QUE NAO MUDA O JOGO: o `fp` (impressao digital do estado final, abgen.impressao) de cada partida e' comparado com o `fp` ja' arquivado da mesma variante/semente na pasta de 2026-12-18;
tem de ser IGUAL em 100% das partidas (relatado em resumos/observador_confere_fp.txt).
Uso: python3 observa_avatar.py <modo: padrao|resiliencia> <variante> <N> <seed0>   -> dados/obs_N<N>_s<seed0>_<modo>__<variante>.json.xz + sinal .pronto_obs_..."""
import os, sys, json, lzma
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable] + sys.argv)
from multiprocessing import Pool
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import abgen as A
ARQ = os.path.abspath(os.path.join(AQUI, ".."))
DECK = os.path.abspath(os.path.join(ARQ, "..", ".."))
OLDARQ = os.path.join(ARQ, "..", "2026-12-18-mais-uma-fonte-de-empower-jace")
SIM = os.path.join(DECK, "tam_goldfish_v1.py")
TURNS = 12
CARTAS = {"Avatar": "Avatar of Burgeoning Echoes", "inerte": "Controle inerte (harness)"}


def _job(args):
    nome, flags, modo, seeds, carta = args
    m = A.carrega(SIM, nome, DECK)
    for k, v in flags.items():
        setattr(m, k, v)
    cur = {}
    o_pr, o_pt, o_mp = m.play_rounds, m.play_turn, m.main_phase

    def olha(state):
        if state is not cur.get("real"):
            return
        t = state.turn
        bf = any(p.card.name == carta for p in state.battlefield)
        fora = bf or carta in state.hand or carta in state.graveyard or carta in getattr(state, "exile", [])
        if fora and cur["visto"] is None:
            cur["visto"] = t
        if bf and cur["campo"] is None:
            cur["campo"] = t

    def pr(state, turns):
        cur["real"] = state
        return o_pr(state, turns)

    def pt(state):
        o_pt(state)
        olha(state)
        if state is cur.get("real") and 3 <= state.turn <= 10:
            cur["lf"][state.turn] = state.m.get("avatar_landfall", 0)
            cur["ter"][state.turn] = state.m.get("lands_entered_total", 0)

    def mp(state, *a, **k):
        r = o_mp(state, *a, **k)
        olha(state)
        return r

    m.play_rounds, m.play_turn, m.main_phase = pr, pt, mp
    fn = m.simulate_one if modo == "padrao" else m.simulate_one_with_interaction
    out = []
    for sd in seeds:
        cur.clear()
        cur.update({"real": None, "visto": None, "campo": None, "lf": {}, "ter": {}})
        r = fn(sd, TURNS)
        d = {"fp": A.impressao(r, ())[:12], "visto": cur["visto"], "campo": cur["campo"]}
        for T in range(3, 11):
            d[f"lf_T{T}"] = cur["lf"].get(T, max([v for k, v in cur["lf"].items() if k < T] or [0]))
            d[f"terrenos_T{T}"] = cur["ter"].get(T, max([v for k, v in cur["ter"].items() if k < T] or [0]))
        out.append(d)
    return out


if __name__ == "__main__":
    modo, var, N, seed0 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    c5 = json.load(open(os.path.join(OLDARQ, "orquestracao", "config5.json")))
    c_novo = json.load(open(os.path.join(AQUI, "config.json")))["variantes"]            # slots novos (S4-S8) desta rodada; S1-S3 e controles vem do config5.json da rodada anterior
    flags = dict(c_novo[var] if var in c_novo else c5["variantes"][var]); flags["SWAPS"] = tuple(tuple(x) for x in flags.get("SWAPS", []))
    carta = CARTAS["Avatar" if var.startswith("Avatar") else "inerte"]
    seeds = list(range(seed0, seed0 + N)); k = max(1, len(seeds) // 16)
    blocos = [seeds[i:i + k] for i in range(0, len(seeds), k)]
    with Pool(4) as p:
        partes = p.map(_job, [(f"obs_{var}_{modo}_{i}", flags, modo, b, carta) for i, b in enumerate(blocos)])
    rs = [x for parte in partes for x in parte]
    nome = f"obs_N{N}_s{seed0}_{modo}__{var}"
    os.makedirs(os.path.join(ARQ, "dados"), exist_ok=True)
    with lzma.open(os.path.join(ARQ, "dados", nome + ".json.xz"), "wt", preset=9) as f:
        f.write(json.dumps({"formato": "obs-v1", "variante": var, "modo": modo, "carta": carta, "N": N, "seed0": seed0, "partidas": rs}, separators=(",", ":")))
    open(os.path.join(ARQ, "dados", f".pronto_{nome}"), "w").write("ok\n")
    pasta = ARQ if var in c_novo else OLDARQ
    ref = A.carregar_raw(os.path.join(pasta, "dados", f"ab_N10000_s{seed0}_{modo}__{var}"))[var]      # o arquivado tem 10.000 partidas; compara as N primeiras (sementes seed0..seed0+N-1)
    iguais = sum(1 for a, b in zip(rs, ref) if a["fp"] == b[0])
    linha = f"{nome}: fp igual ao arquivado da variante em {iguais}/{len(rs)} partidas"
    print(linha, flush=True)
    open(os.path.join(ARQ, "resumos", "observador_confere_fp.txt"), "a").write(linha + "\n")
