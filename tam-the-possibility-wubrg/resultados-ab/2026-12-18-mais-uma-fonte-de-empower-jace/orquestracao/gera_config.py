"""Gera `config.json` do A/B principal da rodada "mais uma fonte de Empower Jace" no Tam (2026-12-18). Uso: python3 -I gera_config.py   (escreve config.json ao lado).

Escolhas MINHAS, declaradas (o usuario nao nomeou carta nem slot):
- 3 slots de corte (escolhidos depois da triagem `rank_triagem_N2000.md` por 3 criterios: (1) entre os mais baratos de tirar nos DOIS modos; (2) nao sao motor de proliferate nem peca de combo da
  `auditoria.md` do deck (Ichormoon Gauntlet, Flux Channeler, Chain Veil, Orrery, Tezzeret, Staff of Compleation, Dreamtide Whale, Patrolling Peacemaker, Ripples, Vraska ficam de fora); (3) o valor
  principal nao e' estado de OPONENTE que o simulador nao modela (Onakke Oathkeeper e Blasphemous Act ficam de fora: o simulador os subestima e escolhe-los como corte favoreceria a candidata):
  S1 = Teferi's Talent, S2 = Kiora of Salt and Sand, S3 = The Eternal Wanderer.
- Controle de corte do metodo: Birds of Paradise (um dos slots mais CAROS de tirar na triagem nos dois modos; a candidata ali tem de sair claramente pior).
- Controle de slot: o corpo inerte no mesmo slot (`Controle inerte (harness)`: encantamento incolor MV 99, so' do harness, fora do cache de oraculo) separa o valor do SLOT do valor do TEXTO.
- Cada variante lista TODAS as chaves (o padrao do arquivo e' LIGADO), para nao herdar o padrao por omissao (Regra #10 do CLAUDE.md, item 4).
"""
import json, os

AQUI = os.path.dirname(os.path.abspath(__file__))
INERTE = "Controle inerte (harness)"
SLOTS = {"S1": "Teferi's Talent", "S2": "Kiora of Salt and Sand", "S3": "The Eternal Wanderer"}
CTRL = ("Birds", "Birds of Paradise")
CANDS = {"Mentor": "Way of the Mentor", "Protege": "Protege's Awakening", "Machinations": "Jace's Machinations", "JaceRS": "Jace, Reality Sculptor"}
CHAVES = ["MENTOR_EMPOWER", "MENTOR_LIFEGAIN", "FOOD_SACRIFICE_LIFE", "PROTEGE_EMPOWER", "PROTEGE_DRAW", "MACH_EMPOWER", "MACH_OPP_TURN", "JACERS_PLUS1", "JACERS_MINUS3", "JACERS_ZERO"]
PADRAO = dict(MENTOR_EMPOWER=True, MENTOR_LIFEGAIN=True, FOOD_SACRIFICE_LIFE=False, PROTEGE_EMPOWER=True, PROTEGE_DRAW=True, MACH_EMPOWER=True, MACH_OPP_TURN=False, JACERS_PLUS1=True, JACERS_MINUS3=True, JACERS_ZERO=True)


def var(sai, entra, **chv):
    d = dict(PADRAO)
    d.update(chv)
    assert set(d) == set(CHAVES)
    d["SWAPS"] = [[sai, entra]]
    return d


V = {"base": dict(PADRAO, SWAPS=[])}
G = {"controles": [], "principal": [], "sensibilidade": []}
for s, nome in list(SLOTS.items()) + [CTRL]:
    k = f"inerte_{s}"
    V[k] = var(nome, INERTE)
    G["controles"].append(k)
for c, nome in CANDS.items():
    for s, slot in SLOTS.items():
        k = f"{c}_{s}"
        V[k] = var(slot, nome)
        G["principal"].append(k)
    # candidata no slot do controle de corte (Birds): tem de sair claramente pior que no slot barato
    k = f"{c}_Birds"
    V[k] = var(CTRL[1], nome)
    G["controles"].append(k)
# sensibilidade: sempre no slot S1 (o mais barato), uma clausula desligada de cada vez e a carta "so' texto zero"
S1 = SLOTS["S1"]
SENS = {
    "Mentor": [("sem_empower", dict(MENTOR_EMPOWER=False)), ("sem_vida", dict(MENTOR_LIFEGAIN=False)), ("zero", dict(MENTOR_EMPOWER=False, MENTOR_LIFEGAIN=False)), ("com_food", dict(FOOD_SACRIFICE_LIFE=True))],
    "Protege": [("sem_empower", dict(PROTEGE_EMPOWER=False)), ("sem_compra", dict(PROTEGE_DRAW=False)), ("zero", dict(PROTEGE_EMPOWER=False, PROTEGE_DRAW=False))],
    "Machinations": [("sem_empower", dict(MACH_EMPOWER=False)), ("turno_oponente", dict(MACH_OPP_TURN=True)), ("turno_oponente_sem_empower", dict(MACH_OPP_TURN=True, MACH_EMPOWER=False))],
    "JaceRS": [("sem_mais1", dict(JACERS_PLUS1=False)), ("sem_menos3", dict(JACERS_MINUS3=False)), ("sem_zero", dict(JACERS_ZERO=False)), ("zero", dict(JACERS_PLUS1=False, JACERS_MINUS3=False, JACERS_ZERO=False))],
}
for c, lst in SENS.items():
    for nome, chv in lst:
        k = f"{c}_S1__{nome}"
        V[k] = var(S1, CANDS[c], **chv)
        G["sensibilidade"].append(k)
G["todas"] = ["base"] + G["controles"] + G["principal"] + G["sensibilidade"]

DEST = ["commander_cast_turn__ate_T2", "commander_cast_turn__ate_T3", "commander_cast_turn__ate_T4", "commander_cast_turn__ate_T6", "first_pw_by_T4", "pws_T4", "pws_T6", "pws_T8", "pw_types_T6", "pw_types_T8",
        "first_tam_activation_by_T6", "first_tam_activation_by_T8", "first_ultimate_by_T8", "first_ultimate_by_T10", "mana_T4", "mana_T6", "hand_T4", "hand_T6", "cleared_T8", "cleared_T10", "first_elim_T8",
        "self_lost", "died_any", "first_empower_turn__ate_T2", "first_empower_turn__ate_T3", "first_empower_turn__ate_T4", "first_empower_turn__ate_T5", "first_empower_turn__ate_T6",
        "m_empower_events", "m_empower_loyalty", "m_jace_tokens_created"]
CFG = {"deck": "tam-the-possibility-wubrg", "sim": "tam_goldfish_v1.py", "turns": 12, "prefixo": "ab", "base": "base", "compara_pares": False,
       "modos": {"padrao": {"funcao": "padrao", "flags": {}}, "resiliencia": {"funcao": "resiliencia", "flags": {}},
                 "playtester": {"funcao": "resiliencia", "flags": {"OPP_PLAYTESTER": True, "OPP_CARD_MIX": True}}},
       "destaque": DEST, "variantes": V, "grupos": G, "slots": SLOTS, "candidatas": CANDS, "ignora_campos": []}
json.dump(CFG, open(os.path.join(AQUI, "config.json"), "w"), indent=1, ensure_ascii=False)
print(len(V), "variantes;", {g: len(x) for g, x in G.items()})
