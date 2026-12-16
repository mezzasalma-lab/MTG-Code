"""A/B pareado dos substitutos do Ancient Tomb no simulador do Ur-Dragon (2026-12-16). Cada variante troca o Ancient Tomb pela candidata NA MESMA POSICAO da lista (`library_with_swap`), mesma
semente nas duas pontas; a base e' a lista atual (com o Ancient Tomb). Os dois modos do simulador: `padrao` (goldfish) e `resiliencia` (oponentes simulados).

Uso:  python3 ab_ur.py run <N> <seed0> <modo|ambos> [variante ...]   (sem variantes = todas de VARIANTES)
      python3 ab_ur.py lista                                          (imprime as variantes)
Saida: `../dados/ab_ur_N<N>_s<seed0>_<modo>_<variante>.json.xz` (formato colunas-v1 do `abgen.py`: UMA variante por arquivo, todos os campos numericos de cada partida) e um sinal
`../dados/.pronto_N<N>_s<seed0>_<modo>_<variante>` (arquivo de sinal, nunca `pgrep -f`).

Instrumentacao (so' leitura): `play_turn` e' embrulhado para gravar, no FIM de cada turno 3..6, o mana permanente (terrenos + rochas + criaturas de mana prontas, sem Treasure e sem o pool de um
turno) em `base_mana_T<t>`. A bit-identidade do resultado com e sem o embrulho esta' conferida em `bitident_instrumentacao.py`."""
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
SIM = os.path.join(DECK, "urdragon_goldfish_v1.py")
SAI = "Ancient Tomb"
TURNS = 8
MODOS = ("padrao", "resiliencia")

# (nome da variante) -> (carta que entra, {chave: valor} do simulador). Chaves so' nas variantes de sensibilidade do Maelstrom.
GRUPOS = {
    "duais originais": ["Volcanic Island", "Badlands", "Plateau", "Scrubland", "Tundra", "Underground Sea"],
    "triomes (entram viradas, ciclo {3})": ["Savai Triome", "Indatha Triome", "Raugrin Triome", "Spara's Headquarters", "Xander's Lounge"],
    "tri-lands (entram viradas)": ["Frontier Bivouac", "Opulent Palace", "Mystic Monastery", "Jungle Shrine"],
    "dual multiplayer": ["Spire Garden"],
    "fetches": ["Verdant Catacombs", "Scalding Tarn", "Polluted Delta", "Flooded Strand", "Evolving Wilds"],
    "terrenos de Dragao": ["Maelstrom of the Spirit Dragon", "Unclaimed Territory", "Temple of the Dragon Queen", "Crucible of the Spirit Dragon"],
    "fixers e utilidade": ["Reflecting Pool", "The World Tree", "City of Brass", "Forbidden Orchard", "Boseiju, Who Endures", "Reliquary Tower", "Island"],
    "rochas": ["Chromatic Lantern", "Fellwar Stone", "Mox Jasper", "Dragonstorm Globe", "Carnelian Orb of Dragonkind", "Jade Orb of Dragonkind", "Lapis Orb of Dragonkind", "Commander's Sphere"],
    "controle (esperado ruim)": ["Wastes"],
}
SENSIBILIDADE = {
    "Maelstrom_semcombo": ("Maelstrom of the Spirit Dragon", {"MAELSTROM_COMBO_AWARE": False}),
    "Maelstrom_min4": ("Maelstrom of the Spirit Dragon", {"MAELSTROM_MIN_LANDS": 4}),
    "Maelstrom_min6": ("Maelstrom of the Spirit Dragon", {"MAELSTROM_MIN_LANDS": 6}),
    "Maelstrom_sem_tutor": ("Maelstrom of the Spirit Dragon", {"MAELSTROM_TUTOR": False}),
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
        if state.turn in (3, 4, 5, 6):
            setattr(state, f"base_mana_T{state.turn}", m.total_mana(state, include_stock=False) - state.bonus_mana_pool)
        return r
    m.play_turn = play_turn


def _job(args):
    nome, entra, flags, modo, seeds = args
    m = A.carrega(SIM, nome, DECK)
    for k, v in flags.items():
        if not hasattr(m, k):
            raise AttributeError(k)
        setattr(m, k, v)
    instrumenta(m)
    extra = ((SAI, entra),) if entra else None
    out = []
    for sd in seeds:
        r = A.chama(m, modo, sd, TURNS, extra)
        out.append((A.impressao(r), A.numericos(r)))
    return out


def roda_variante(var, modo, N, seed0, proc=4):
    entra, flags = VARIANTES[var]
    seeds = list(range(seed0, seed0 + N))
    k = max(1, len(seeds) // (proc * 4))
    blocos = [seeds[i:i + k] for i in range(0, len(seeds), k)]
    args = [(f"ab_{var}_{i}", entra, flags, modo, b) for i, b in enumerate(blocos)]
    with Pool(proc) as p:
        partes = p.map(_job, args)
    return [x for parte in partes for x in parte]


def caminho(N, seed0, modo, var):
    return os.path.join(ARQ, "dados", f"ab_ur_N{N}_s{seed0}_{modo}_{var}")


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "lista":
        for v, (n, fl) in VARIANTES.items():
            print(v, "->", n, fl)
        return
    assert sys.argv[1] == "run"
    N, seed0, modo = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    alvo = sys.argv[5:] or list(VARIANTES)
    modos = MODOS if modo == "ambos" else (modo,)
    # a base de cada modo sempre roda primeiro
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
