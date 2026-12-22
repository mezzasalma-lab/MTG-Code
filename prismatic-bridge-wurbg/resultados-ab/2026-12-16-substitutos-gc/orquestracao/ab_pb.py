"""A/B pareado dos substitutos da Mana Drain no simulador da Prismatic Bridge (2026-12-16). Cada variante troca a Mana Drain pela candidata NA MESMA POSICAO da lista (`swap=("Mana Drain", X)`,
`apply_swaps` troca a linha), mesma semente nas duas pontas; a base e' a lista atual (com a Mana Drain). Os dois modos: `padrao` (goldfish; contramagica/protecao ficam INERTES, so' gastam mana
no main phase) e `resiliencia` (oponentes simulados: remocao, wipe, contramagica na Bridge, combate nos planeswalkers) -- o sinal das candidatas esta' na RESILIENCIA.

Uso:  python3 ab_pb.py run <N> <seed0> <modo|ambos> [variante ...]   (sem variantes = todas de VARIANTES; `seed0` e' somado as bases 3.000.000 (padrao) e 6.000.000 (resiliencia))
      python3 ab_pb.py lista
Saida: `../dados/ab_pb_N<N>_s<seed0>_<modo>_<variante>.json.xz` (colunas-v1 do `abgen.py`: UMA variante por arquivo, todos os campos numericos de cada partida) e o sinal
`../dados/.pronto_N<N>_s<seed0>_<modo>_<variante>`; ao fim `../dados/.tudo_N<N>_s<seed0>_<modo>` (arquivo de sinal, nunca `pgrep -f`).
Campos derivados limitados (so' eles decidem; contagem crua de uso e' so' uso): ult_ate_T6/T8/T10, bridge_ate_T4..T10, pw_alive_end, loyalty_end_cap, died."""
import os, re, sys, time
if os.environ.get("PYTHONHASHSEED") != "0":      # reprodutibilidade entre processos (mesma convencao do `driver.py` das outras rodadas)
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable] + sys.argv)
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A
from multiprocessing import Pool

ARQ = os.path.abspath(os.path.join(AQUI, ".."))
DECK = os.path.abspath(os.path.join(ARQ, "..", ".."))
SIM = os.path.join(DECK, "prismatic_bridge_goldfish_v1.py")
SAI = "Mana Drain"
TURNS = 10
MODOS = ("padrao", "resiliencia")
BASE_SEED = {"padrao": 3_000_000, "resiliencia": 6_000_000}

GRUPOS = {
    "contramagicas": ["Arcane Denial", "An Offer You Can't Refuse", "Negate", "Disallow", "Force of Negation", "Counterflux", "Pact of Negation"],
    "protecao (hexproof + indestrutivel)": ["Heroic Intervention"],
    "mana": ["Fellwar Stone"],
    "controle (carta morta: nunca conjuravel)": ["Control Dead Card"],
}
# sensibilidade: uma chave por vez (MINHAS politicas, declaradas)
SENSIBILIDADE = {
    "force_of_negation_sem_pitch": ("Force of Negation", {"FORCE_OF_NEGATION_PITCH": False}),
}
ZERO_BONUS = {"removal": 0, "wipe": 0, "counter": 0}


def slug(nome):
    return re.sub(r"[^a-z0-9]+", "_", nome.lower()).strip("_")


VARIANTES = {}
for g, nomes in GRUPOS.items():
    for n in nomes:
        VARIANTES[slug(n)] = (n, {})
for k, (n, fl) in SENSIBILIDADE.items():
    VARIANTES[k] = (n, fl)
VARIANTES["mana_drain_sem_bonus_de_mana"] = (None, {"ASSUMED_OPP_SPELL_MV": ZERO_BONUS})   # a base com a Mana Drain, mas sem o {C} do proximo main phase
VARIANTES["base"] = (None, {})


def _get(r, k, d=None):
    return r.get(k, d) if isinstance(r, dict) else getattr(r, k, d)


def extras(r):
    out = {}
    for campo, rot in (("first_ult_turn", "ult"), ("bridge_first_cast_turn", "bridge")):
        v = _get(r, campo)
        for T in (4, 6, 8, 10):
            out[f"{rot}_ate_T{T}"] = 1.0 if (v is not None and v <= T) else 0.0
    loy = _get(r, "loyalty")
    if loy is not None:
        out["pw_alive_end"] = float(len(loy))
        out["loyalty_end_cap"] = float(min(sum(loy.values()), 1000))
    else:
        out["pw_alive_end"] = float(_get(r, "planeswalkers_in_play_end", 0) or 0)
    out["died"] = 1.0 if _get(r, "died_turn") is not None else 0.0
    return out


def _job(args):
    nome, entra, flags, modo, seeds = args
    m = A.carrega(SIM, nome, DECK)
    for k, v in flags.items():
        if not hasattr(m, k):
            raise AttributeError(k)
        setattr(m, k, v)
    sw = (SAI, entra) if entra else None
    out = []
    for sd in seeds:
        r = m.simulate_one(sd, TURNS, False, swap=sw) if modo == "padrao" else m.simulate_one_with_interaction(sd, TURNS, False, swap=sw)
        num = A.numericos(r)
        num.update(extras(r))
        out.append((A.impressao(r), num))
    return out


def roda_variante(var, modo, N, seed0, proc=4):
    entra, flags = VARIANTES[var]
    seeds = list(range(BASE_SEED[modo] + seed0, BASE_SEED[modo] + seed0 + N))
    k = max(1, len(seeds) // (proc * 4))
    blocos = [seeds[i:i + k] for i in range(0, len(seeds), k)]
    args = [(f"abpb_{var}_{i}", entra, flags, modo, b) for i, b in enumerate(blocos)]
    with Pool(proc) as p:
        partes = p.map(_job, args)
    return [x for parte in partes for x in parte]


def caminho(N, seed0, modo, var):
    return os.path.join(ARQ, "dados", f"ab_pb_N{N}_s{seed0}_{modo}_{var}")


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "lista":
        for v, (n, fl) in VARIANTES.items():
            print(v, "->", n, fl)
        return
    assert sys.argv[1] == "run"
    N, seed0, modo = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    alvo = sys.argv[5:] or list(VARIANTES)
    modos = MODOS if modo == "ambos" else (modo,)
    ordem = ["base"] + [v for v in alvo if v != "base"]
    t0 = time.time()
    for md in modos:
        for v in ordem:
            if os.path.exists(caminho(N, seed0, md, v) + ".json.xz"):
                continue
            rs = roda_variante(v, md, N, seed0)
            A.salvar_raw(caminho(N, seed0, md, v), {v: rs})
            open(os.path.join(ARQ, "dados", f".pronto_N{N}_s{seed0}_{md}_{v}"), "w").write("ok\n")
            print(f"{time.time() - t0:7.0f}s  {md:11s} {v}", flush=True)
    open(os.path.join(ARQ, "dados", f".tudo_N{N}_s{seed0}_{modo}"), "w").write("ok\n")


if __name__ == "__main__":
    main()
