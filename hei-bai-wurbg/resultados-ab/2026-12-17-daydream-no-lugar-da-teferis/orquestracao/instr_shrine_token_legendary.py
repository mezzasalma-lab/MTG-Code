"""Instrumentacao SO' LEITURA: quantas ativacoes da habilidade do Hei Bai usam um `legendary_enchantment_count` que inclui Shrine Token (ficha nao lendaria)."""
import os, sys
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"; os.execv(sys.executable, [sys.executable] + sys.argv)
sys.path.insert(0, "/home/user/MTG-Code/hei-bai-wurbg/resultados-ab/2026-12-16-substitutos-gc/orquestracao")
import abgen as A
DECK = "/home/user/MTG-Code/hei-bai-wurbg"
m = A.carrega(DECK + "/heibai_goldfish_v1.py", "instr_slt", DECK)
cont = {"ativ": 0, "ativ_com_token": 0, "excesso_tokens_spirit": 0, "partidas_com_shrine_token": 0}
orig_create = m.create_tokens
orig_act = m.do_hei_bai_activated
def act(state):
    antes = state.tokens_created_total
    n_leg = m.legendary_enchantment_count(state)
    n_tok = sum(1 for x in state.battlefield if x == "Shrine Token")
    r = orig_act(state)
    if state.tokens_created_total > antes:
        cont["ativ"] += 1
        if n_tok:
            cont["ativ_com_token"] += 1
            cont["excesso_tokens_spirit"] += n_tok
    return r
m.do_hei_bai_activated = act
N = int(sys.argv[1]); modo = sys.argv[2]
com_token = 0
for sd in range(6_000_000, 6_000_000 + N):
    r = A.chama(m, modo, sd, 8, None)
    st = r[0] if isinstance(r, tuple) else r
    if getattr(st, "tokens_created_total", 0) and any(x == "Shrine Token" for x in getattr(st, "battlefield", [])):
        com_token += 1
cont["partidas_com_shrine_token_no_fim"] = com_token
print(modo, N, cont)
