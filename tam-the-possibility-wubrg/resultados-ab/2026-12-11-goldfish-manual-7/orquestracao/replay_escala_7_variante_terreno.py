"""EXPLORATORIO (NAO e' correcao do simulador; nada foi alterado em tam_goldfish_v1.py): o mesmo replay de `replay_escala_7.py`, mas com a escolha do terreno trocada em MEMORIA (monkeypatch) por esta: se algum terreno
DESVIRADO da mao faz `count_castable` subir (a mesma checagem a seco de `tapped_first_pick`), joga o de maior `land_play_score` entre eles; senao, segue a politica atual. So' nos turnos 1-2, onde a politica atual de `tapped_first_pick` ja' roda (`TAPPED_LAND_FIRST_MAX_TURN = 2`; a constante NAO e' mexida). ACHADO DE PROCESSO: uma 1a versao estendia a checagem
ao T3 (constante em 3) e o replay PIOROU (6 planeswalkers do T6: mediana 3 em 12 de 12 ordens, contra 4-8 com a checagem so' em T1-T2); essa versao foi descartada e nao foi arquivada. Serve para dimensionar o achado (a politica atual ignora que outro terreno libera uma magia), nao para decidir a correcao: a correcao real exige a bateria da Regra #10
(chave, bit-identidade 20.000 x 2 modos, regressao, A/B pareado, teste dirigido).
Uso: python3 replay_escala_7_variante_terreno.py <N> <modo: padrao|resiliencia> <perfil: default|playtester> <atual|variante>"""
import os, sys, statistics as st
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import replay_manual_7 as R
import pws_por_turno as P
T = R.T
N = int(sys.argv[1]); MODO = sys.argv[2]; PERFIL = sys.argv[3]; VAR = sys.argv[4]
if PERFIL == "playtester":
    T.aplica_perfil("playtester")
if VAR == "variante":
    orig_pick = T.tapped_first_pick

    def libera(state, cands):
        base = T.count_castable(state)
        ok = []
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
                ok.append(c)
        return max(ok, key=lambda c: (T.land_play_score(state, c), c)) if ok else None

    def novo_pick(state, cands):
        alt = libera(state, cands)
        if alt is not None and not state.ghost:
            return alt
        return orig_pick(state, cands)
    T.tapped_first_pick = novo_pick
usu = {t: len(n) for t, n in P.contagem().items()}
TURNOS = R.TURNOS
res, tam = [], []
for i in range(N):
    s = R.estado(1_000_000 + i, resiliencia=(MODO == "resiliencia"))
    linha = {}
    for t in range(1, TURNOS + 1):
        T.play_turn(s)
        for o in list(s.opps):
            if not o.eliminated:
                T.opponent_turn(s, o)
        linha[t] = len(T.pws(s))
        if s.game_over:
            for u in range(t + 1, TURNOS + 1):
                linha[u] = linha[t]
            break
    res.append(linha)
    tam.append(s.commander_cast_turn)
q = lambda x, f: x[int(f * (len(x) - 1))]
print(f"EXPLORATORIO | replay do goldfish manual #7 | modo {MODO} | perfil {PERFIL} | politica do terreno: {VAR} | N={N}")
print("turno | planeswalkers: mediana [Q1-Q3] | usuario (log) | P(sim >= usuario)")
for t in range(1, TURNOS + 1):
    a = sorted(r[t] for r in res)
    pge = sum(1 for x in a if x >= usu[t]) / N
    print(f"  T{t:2d} | {st.median(a):4.1f} [{q(a, .25)}-{q(a, .75)}] | {usu[t]} | {100 * pge:5.1f}%")
t_ = [x for x in tam if x is not None]
print(f"Tam conjurada: mediana T{st.median(t_) if t_ else '-'} ({len(t_)}/{N} partidas); o usuario: T3")
