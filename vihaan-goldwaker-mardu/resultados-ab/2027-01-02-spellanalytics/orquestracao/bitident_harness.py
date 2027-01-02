#!/usr/bin/env python3
"""Prova que os ganchos de `comparar_site.py` nao mudam o jogo: para N sementes, compara o resultado do harness (modulo com `main_phase`/`cast_card` embrulhados)
com `simulate_one`/`simulate_one_with_interaction` do arquivo NAO embrulhado (modulo recarregado do zero), contador a contador.
Uso: python3 -I bitident_harness.py <variante> <N> [turnos]"""
import importlib.util, os, sys
HERE = os.path.abspath(os.path.dirname(__file__))
sys.path.insert(0, HERE)
import comparar_site as cs

variante, N = sys.argv[1], int(sys.argv[2]); turnos = int(sys.argv[3]) if len(sys.argv) > 3 else 12
cs.init(variante)                               # modulo EMBRULHADO, em cs.W["V"]
limpo = cs.carrega(variante)                    # outro modulo, sem ganchos (recarregado do arquivo)
assert cs.W["V"] is not limpo and limpo.main_phase is not cs.W["V"].main_phase
def fp(s):
    return (s.mulligans, s.commander_cast_turn, s.revel_condition_met_turn, s.removal_cast_total, s.cards_drawn_extra, s.treasures_created_total, len(s.battlefield), len(s.hand), len(s.library))
for modo in ("std", "resil"):
    dif = vazio = 0
    for i in range(N):
        seed = 6000000 + i
        g = cs.joga((seed, modo, turnos))
        s = limpo.simulate_one(seed, turns=turnos) if modo == "std" else limpo.simulate_one_with_interaction(seed, turns=turnos)
        assert g["turnos"], "harness sem turnos"
        a = (g["mull"], g["cmd_cast"], g["revel"], g["removal_sim"], g["extra_draw"], g["treasures_created"])
        b = fp(s)[:6]
        dif += (a != b)
    print("%s %s N=%d turnos=%d: partidas diferentes entre harness e arquivo limpo = %d" % (variante, modo, N, turnos, dif))
