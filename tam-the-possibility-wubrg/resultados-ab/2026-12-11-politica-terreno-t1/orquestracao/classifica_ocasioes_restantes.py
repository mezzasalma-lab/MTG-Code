"""Classifica as OCASIOES PERDIDAS que sobram da politica de terreno de T1-T2 (mesma definicao de `mede_terreno_libera_magia.py` do manual #7: em T1-T2, com a jogada de terreno livre, ha' na mao um terreno
DESVIRADO que aumenta `count_castable` e o terreno jogado ENTRA VIRADO). Para cada ocasiao: o turno, se o terreno virado veio da MAO ou foi uma FETCH cujo alvo entra virado, e se alguma das magias liberadas e'
"importante" pela regra do T1 (`t1_important_spell`: os 2 nomes dele + geradores de mana MV <= 1). Achado que originou a chave `FETCH_TARGET_AS_LAND`: com o simulador do LOTE 1, 108 das 138 ocasioes eram "fetch_para_virado".
Uso:  python3 -I classifica_ocasioes_restantes.py [N=2000] [caminho do simulador; padrao = o vivo]     (sementes 1..N, 3 turnos; so' le o estado, nao altera nada)"""
import importlib.util, os
import sys, collections
AQUI = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.abspath(os.path.join(AQUI, "..", "..", "..", "tam_goldfish_v1.py"))
sys.path.insert(0, os.path.dirname(SIM))
_spec = importlib.util.spec_from_file_location("tam_goldfish_v1", SIM)
T = importlib.util.module_from_spec(_spec); sys.modules["tam_goldfish_v1"] = T; _spec.loader.exec_module(T)
print("simulador:", SIM)
orig = T.play_land_phase
cont = collections.Counter(); amostra = collections.defaultdict(list)
cur = [0]
def wrap(state):
    ativa = (state.turn <= 2 and state.lands_played_this_turn == 0 and not state.ghost)
    info = None
    if ativa:
        cands = []
        for c in state.hand:
            if "land" in T.CARD_DB[c].types and c not in cands:
                cands.append(c)
        base = T.count_castable(state)
        libera = []
        for c in cands:
            if T.LANDS[c]["kind"] == "fetch" or T.land_enters_tapped(state, c):
                continue
            uid0 = state.next_uid
            tmp = T.mk_perm(state, c)
            state.battlefield.append(tmp)
            try:
                n = T.count_castable(state)
                nomes_libera = [x for x in dict.fromkeys(state.hand) if "land" not in T.CARD_DB[x].types and T.can_cast_name(state, x)]
            finally:
                state.battlefield.remove(tmp); state.next_uid = uid0
            if n > base:
                libera.append((c, nomes_libera))
        info = (state.turn, base, libera, set(id(p) for p in state.battlefield), list(state.hand))
    orig(state)
    if info:
        t, base, libera, antes, hand = info
        novos = [p for p in state.battlefield if id(p) not in antes and "land" in p.card.types]
        if novos and libera and novos[0].tapped:
            nome = novos[0].card.name
            veio_da_mao = nome in hand
            tipo = "terreno_virado_da_mao" if veio_da_mao else "fetch_para_virado"
            imp = any(T.t1_important_spell(n) for _, ls in libera for n in ls)
            chave = (f"T{t}", tipo, "importante" if imp else "nao_importante")
            cont[chave] += 1
            if len(amostra[chave]) < 3:
                amostra[chave].append((cur[0], nome, [c for c, _ in libera], hand))
T.play_land_phase = wrap
N = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
for seed in range(1, N + 1):
    cur[0] = seed
    T.simulate_one(seed, 3)
for k in sorted(cont):
    print(k, cont[k])
print("total", sum(cont.values()))
for k, v in sorted(amostra.items()):
    print(k)
    for a in v:
        print("   ", a)
