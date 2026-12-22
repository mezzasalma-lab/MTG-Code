"""Controle de mutacao da regressao: quebra o harness DE PROPOSITO (copia mutada de `unm_common.py`) e confirma que o invariante correspondente de `regressao.py` DISPARA (> 0 violacoes).
Sem isto, "0 violacoes" poderia ser um invariante que nunca olha nada. Cada mutacao e' (descricao, trecho original, trecho mutado, configuracao, invariante esperado).
Uso: python3 -I controle_mutacao.py [N]"""
import importlib.util
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 600
SRC = open(os.path.join(AQUI, "unm_common.py"), encoding="utf-8").read()
MUTACOES = [
    ("a Unmaking tira 2 de vida em vez de 3", "state.life -= 3 ", "state.life -= 2 ", "unm_main", "vida_3"),
    ("a Unmaking nao comete crime", "state.commits_crime_this_turn = True      # alvo", "pass      # alvo", "unm_main", "crime"),
    ("a politica `held` deixa a Unmaking sair na main phase", 'if name == UNM and policy == "held" and name in state.hand and not REC["janela"]:', 'if False:', "unm_held", "held_fora_da_janela"),
    ("a cor nao e' conferida na janela nem no can_cast", "if cor and pips(name) and remaining_ok(state, name) and not V.pips_ok(V.color_sources(state), pips(name)):", "if False:", "unm_main_cor", "cor_unm"),
    ("a janela gasta mana de Treasure (cap sem teto de terreno/rocha)", "sobra = cap - min(state.mana_spent_this_turn, cap)", "sobra = 99", "unm_held", "janela_sem_mana_de_terreno"),
    ("a janela nao zera a contagem de magias", "state.spells_cast_this_turn, state.treasure_spent_this_turn = 0, False   # outro turno", "pass   # outro turno", "unm_held", "janela_nao_zerou"),
    ("a chave da Raid fica DESLIGADA na variante raid2 (Raid custa 1)", "V.REQUISITION_RAID_SPREE_COST_ENABLED = raid2 ", "V.REQUISITION_RAID_SPREE_COST_ENABLED = False ", "base_raid2", "raid2_sem_mana"),
]
falhou = 0
for desc, a, b, conf, esperado in MUTACOES:
    assert SRC.count(a) == 1, (desc, SRC.count(a))
    nome = "unm_common"
    mod_src = SRC.replace(a, b)
    spec = importlib.util.spec_from_loader(nome, loader=None)
    mod = importlib.util.module_from_spec(spec)
    mod.__file__ = os.path.join(AQUI, "unm_common.py")
    exec(compile(mod_src, "unm_common_MUTADO.py", "exec"), mod.__dict__)
    sys.modules[nome] = mod
    sys.modules.pop("regressao", None)
    sys.argv = ["regressao.py", str(N)]
    import regressao as R
    R.N = N
    viol = {}
    for modo in ("padrao", "resiliencia"):
        _, _, v, _ = R.job((conf, modo))
        for k, x in v.items():
            viol[k] = viol.get(k, 0) + x
    ok = viol.get(esperado, 0) > 0
    falhou += 0 if ok else 1
    print("%-5s mutacao: %-62s | invariante esperado `%s`: %d violacoes (config %s, N=%d x 2 modos)" % ("OK" if ok else "FALHA", desc, esperado, viol.get(esperado, 0), conf, N))
sys.exit(1 if falhou else 0)
