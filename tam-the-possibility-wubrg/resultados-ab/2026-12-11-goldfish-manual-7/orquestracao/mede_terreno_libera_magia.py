"""Medicao DESCRITIVA do achado do goldfish manual #7 (2026-12-11): a politica do terreno nao olha se outro terreno da mao libera uma magia (so' a Tam, COMMANDER_ENABLING_LAND).
Instrumenta `play_land_phase` SEM mudar a decisao (so' le: ensaio a seco com `next_uid` restaurado, como `tapped_first_pick`) e conta, nos turnos 1-2, as vezes em que o terreno jogado entra VIRADO enquanto um terreno
DESVIRADO da mao faria `count_castable` subir. Nao mede o custo da jogada perdida (isso exigiria um A/B com a politica corrigida, que NAO foi feita).
Uso: python3 mede_terreno_libera_magia.py <N> <padrao|resiliencia>
Quantas partidas do simulador do Tam jogam, nos turnos 1-2, um terreno que entra VIRADO quando outro terreno da mao (desvirado) liberaria uma magia que o virado nao libera (nao conta a Tam: essa ja' tem a politica COMMANDER_ENABLING_LAND)."""
import sys, os, collections
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "..")))
import tam_goldfish_v1 as T
N = int(sys.argv[1]) if len(sys.argv) > 1 else 500
MODO = sys.argv[2] if len(sys.argv) > 2 else "padrao"
orig = T.play_land_phase
cont = collections.Counter(); ocasioes = []; seed_atual = [0]; partidas = set()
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
            finally:
                state.battlefield.remove(tmp)
                state.next_uid = uid0
            if n > base:
                libera.append(c)
        info = (state.turn, base, libera, set(id(p) for p in state.battlefield))
    orig(state)
    if info:
        t, base, libera, antes = info
        novos = [p for p in state.battlefield if id(p) not in antes and "land" in p.card.types]
        if novos:
            cont["turnos_com_terreno_jogado"] += 1
            if libera and novos[0].tapped:
                cont["perdidos"] += 1; cont[f"perdidos_T{t}"] += 1
                ocasioes.append((state.turn, novos[0].card.name, libera)); partidas.add(seed_atual[0])
T.play_land_phase = wrap
for seed in range(1, N + 1):
    seed_atual[0] = seed
    if MODO == "padrao":
        T.simulate_one(seed, 3)
    else:
        T.simulate_one_with_interaction(seed, 3)
print("N", N, MODO, dict(cont))
print(f"partidas com ao menos 1 ocasiao perdida (T1-T2): {len(partidas)} de {N} ({100 * len(partidas) / N:.1f}%)")
for o in ocasioes[:8]:
    print(o)
