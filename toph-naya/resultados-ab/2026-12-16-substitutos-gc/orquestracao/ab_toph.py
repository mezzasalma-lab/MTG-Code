"""A/B pareado dos substitutos do Mox Opal no simulador da Toph (2026-12-16). Cada variante troca o Mox Opal pela candidata NA MESMA POSICAO da lista (`library_with_swap`), mesma semente
nas duas pontas; a base e' a lista atual (com o Mox Opal). Os dois modos do simulador: `padrao` (goldfish) e `resiliencia` (oponentes simulados).

Uso:  python3 ab_toph.py run <N> <seed0> <modo|ambos> [variante ...]   (sem variantes = todas de VARIANTES)
      python3 ab_toph.py lista                                          (imprime as variantes)
      python3 ab_toph.py instr <N>                                      (confere que a instrumentacao e' so' leitura: mesmo resultado com e sem o embrulho)
Saida: `../dados/ab_toph_N<N>_s<seed0>_<modo>_<variante>.json.xz` (formato colunas-v1 do `abgen.py`: UMA variante por arquivo, todos os campos numericos de cada partida) e um sinal
`../dados/.pronto_N<N>_s<seed0>_<modo>_<variante>` (arquivo de sinal, nunca `pgrep -f`).

Instrumentacao (so' leitura): `play_turn` e' embrulhado para gravar, no FIM de cada turno 3..6, o mana PERMANENTE que o jogador teria no turno seguinte (todo permanente desvirado e sem
doenca de invocacao, sem Treasure e sem Lotus Petal, que sao de uso unico) em `perm_mana_T<t>`, e nos turnos 4..8 os indicadores limitados `td40_T<t>`/`td120_T<t>` (dano total proxy da mesa >= 40 / >= 120;
40 = uma vida de oponente, 120 = a mesa de 3). Dano proxy cru e contagens de uso nao decidem (Regra do A/B de carta: media sem teto e' dominada pelas partidas em loop)."""
import json, os, re, sys, time
if os.environ.get("PYTHONHASHSEED") != "0":      # reprodutibilidade entre processos (mesma convencao do `driver.py` das outras rodadas)
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable] + sys.argv)
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A
from multiprocessing import Pool

ARQ = os.path.abspath(os.path.join(AQUI, ".."))
DECK = os.path.abspath(os.path.join(ARQ, "..", ".."))
SIM = os.path.join(DECK, "toph_goldfish_v1.py")
SAI = "Mox Opal"
TURNS = 8
MODOS = ("padrao", "resiliencia")

GRUPOS = {
    "rochas de mana": ["Chromatic Lantern", "Fellwar Stone", "Mind Stone", "Commander's Sphere", "All-Fates Scroll", "Bender's Waterskin", "Lotus Petal"],
    "Talismans (1 de dano na cor)": ["Talisman of Impulse", "Talisman of Unity", "Talisman of Conviction"],
    "criaturas de mana / concessao": ["Birds of Paradise", "Ornithopter of Paradise", "Joiner Adept"],
    "controle (artefato de {2} sem habilidade, esperado ruim)": ["Control Blank Artifact"],
}
# sensibilidade: a politica de sacrificio para comprar (MINHA, declarada) desligada, uma carta por vez
SENSIBILIDADE = {
    "Mind Stone_sem_sac": ("Mind Stone", {"ROCK_SAC_DRAW": False}),
    "Commander's Sphere_sem_sac": ("Commander's Sphere", {"ROCK_SAC_DRAW": False}),
    "All-Fates Scroll_sem_sac": ("All-Fates Scroll", {"ROCK_SAC_DRAW": False}),
}


def slug(nome):
    return re.sub(r"[^a-z0-9]+", "_", nome.lower()).strip("_")


VARIANTES = {}
for g, nomes in GRUPOS.items():
    for n in nomes:
        VARIANTES[slug(n)] = (n, {})
for k, (n, fl) in SENSIBILIDADE.items():
    VARIANTES[slug(k)] = (n, fl)
VARIANTES["base"] = (None, {})


def instrumenta(m):
    orig = m.play_turn

    def play_turn(state, *a, **k):
        r = orig(state, *a, **k)
        t = state.turn
        if t in (3, 4, 5, 6):
            real = state.turn
            presos = []
            cache = (state.names_key, state.names_cache, state.attach_cache, state.any_phased)   # `_names` recalcula o cache de nomes se a chave mudou: preservar para a leitura nao mexer no jogo
            try:
                state.turn = real + 1             # no turno seguinte quem entrou agora ja' nao esta' doente
                for p in m.bf(state):
                    if p.card.name in ("Treasure", "Lotus Petal"):
                        continue
                    presos.append((p, p.tapped, p.temp_artifact_until_turn, p.temp_creature_until_turn))   # `is_artifact`/`is_creature_type` ZERAM o efeito temporario ao ler com turno maior
                    p.tapped = False
                tot = sum(len(m.mana_units(p, state)) for p, _, _, _ in presos)
            finally:
                state.turn = real
                for p, tp, ta, tc in presos:
                    p.tapped = tp
                    p.temp_artifact_until_turn = ta
                    p.temp_creature_until_turn = tc
                state.names_key, state.names_cache, state.attach_cache, state.any_phased = cache
            setattr(state, f"perm_mana_T{t}", tot)
        if t in (4, 5, 6, 7, 8):
            setattr(state, f"td40_T{t}", state.table_damage_total >= 40)
            setattr(state, f"td120_T{t}", state.table_damage_total >= 120)
        return r
    m.play_turn = play_turn


def _job(args):
    nome, entra, flags, modo, seeds, instr = args
    m = A.carrega(SIM, nome, DECK)
    for k, v in flags.items():
        if not hasattr(m, k):
            raise AttributeError(k)
        setattr(m, k, v)
    if instr:
        instrumenta(m)
    extra = ((SAI, entra),) if entra else None
    out = []
    for sd in seeds:
        r = A.chama(m, modo, sd, TURNS, extra)
        out.append((A.impressao(r, IGN), A.numericos(r)))
    return out


IGN = tuple([f"perm_mana_T{t}" for t in (3, 4, 5, 6)] + [f"td{x}_T{t}" for x in (40, 120) for t in (4, 5, 6, 7, 8)])


def roda_variante(var, modo, N, seed0, proc=4, instr=True):
    entra, flags = VARIANTES[var]
    seeds = list(range(seed0, seed0 + N))
    k = max(1, len(seeds) // (proc * 4))
    blocos = [seeds[i:i + k] for i in range(0, len(seeds), k)]
    args = [(f"abt_{var}_{i}", entra, flags, modo, b, instr) for i, b in enumerate(blocos)]
    with Pool(proc) as p:
        partes = p.map(_job, args)
    return [x for parte in partes for x in parte]


def caminho(N, seed0, modo, var):
    return os.path.join(ARQ, "dados", f"ab_toph_N{N}_s{seed0}_{modo}_{var}")


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "lista":
        for v, (n, fl) in VARIANTES.items():
            print(v, "->", n, fl)
        return
    if len(sys.argv) > 1 and sys.argv[1] == "instr":
        N = int(sys.argv[2])
        for modo in MODOS:
            for var in ("base", "mind_stone", "chromatic_lantern"):
                a = [x[0] for x in roda_variante(var, modo, N, 0, instr=False)]
                b = [x[0] for x in roda_variante(var, modo, N, 0, instr=True)]
                print(f"instrumentacao so' leitura: {modo:11s} {var:18s} N={N}: {sum(x == y for x, y in zip(a, b))}/{N} identicas")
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
