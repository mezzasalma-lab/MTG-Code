"""Gera `config4.json` da 3a PARTE do A/B da rodada "mais uma fonte de Empower Jace" no Tam (2026-12-18): Avatar of Burgeoning Echoes (landfall: empower Jace 2 em todo terreno que entra; [-10] concedido)
e Way of the Cryomancer (ETB empower Jace 5; [-3] concedido: copia da proxima instant/sorcery). Por que existe: os dois nao tinham comportamento no simulador (so' constavam do `tam_candidatas.json`) e o
EDHREC mostra o Avatar (18,0%) e o Cryomancer (13,0%) entre as 4 cartas mais jogadas de Empower Jace; a dominancia por classe (Ways, ETBs) NAO cobre o landfall, que repete a cada turno.
Mesmos slots S1..S3, mesmo controle de corte (Birds) e mesmo corpo inerte das partes 1 e 2 (`base` e `inerte_*` sao os MESMOS arquivos de dados). As 27 chaves (21 + 6 novas) estao listadas em TODAS as variantes
(Regra #10, item 4). Politicas MINHAS: CARD_PRIORITY (Avatar 60, Cryomancer 52), AVATAR_FIRST (ensaio a seco: comandante, planeswalkers, mana gasta), quando ativar o [-10] (score 44, so' fase 1, so' com atacante
pronto) e o [-3] (score 50, so' com magia que vale copiar ja' conjuravel e lealdade >= 4), AVATAR_MINUS10_IS_ULT. Uso: python3 -I gera_config4.py (escreve config4.json ao lado)."""
import json, os

AQUI = os.path.dirname(os.path.abspath(__file__))
INERTE = "Controle inerte (harness)"
SLOTS = {"S1": "Teferi's Talent", "S2": "Kiora of Salt and Sand", "S3": "The Eternal Wanderer"}
CTRL = ("Birds", "Birds of Paradise")
CANDS = {"Avatar": "Avatar of Burgeoning Echoes", "Cryo": "Way of the Cryomancer"}
CHAVES = ["MENTOR_EMPOWER", "MENTOR_LIFEGAIN", "FOOD_SACRIFICE_LIFE", "PROTEGE_EMPOWER", "PROTEGE_DRAW", "MACH_EMPOWER", "MACH_OPP_TURN", "JACERS_PLUS1", "JACERS_MINUS3", "JACERS_ZERO",
          "ETB_CREATURE_EMPOWER", "PROXY_PROTECT", "TAMRES_EMPOWER", "TAMRES_COUNTER", "VFM_EMPOWER", "VFM_KILL_MODE", "REWRITE_EMPOWER", "REWRITE_RECURSION", "FATEHOLD_DRAW", "FATEHOLD_EMPOWER",
          "BLINK_ETB_CREATURES", "AVATAR_LANDFALL", "AVATAR_MINUS10", "AVATAR_MINUS10_IS_ULT", "AVATAR_FIRST", "CRYO_ETB", "CRYO_COPY"]
PADRAO = dict(MENTOR_EMPOWER=True, MENTOR_LIFEGAIN=True, FOOD_SACRIFICE_LIFE=False, PROTEGE_EMPOWER=True, PROTEGE_DRAW=True, MACH_EMPOWER=True, MACH_OPP_TURN=False, JACERS_PLUS1=True, JACERS_MINUS3=True,
              JACERS_ZERO=True, ETB_CREATURE_EMPOWER=True, PROXY_PROTECT=True, TAMRES_EMPOWER=True, TAMRES_COUNTER=True, VFM_EMPOWER=True, VFM_KILL_MODE=True, REWRITE_EMPOWER=True, REWRITE_RECURSION=True,
              FATEHOLD_DRAW=True, FATEHOLD_EMPOWER=True, BLINK_ETB_CREATURES=True, AVATAR_LANDFALL=True, AVATAR_MINUS10=True, AVATAR_MINUS10_IS_ULT=True, AVATAR_FIRST=True, CRYO_ETB=True, CRYO_COPY=True)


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
    k = f"{c}_Birds"
    V[k] = var(CTRL[1], nome)
    G["controles"].append(k)
S1 = SLOTS["S1"]
SENS = {
    "Avatar": [("sem_landfall", dict(AVATAR_LANDFALL=False)), ("sem_menos10", dict(AVATAR_MINUS10=False)), ("terreno_primeiro", dict(AVATAR_FIRST=False)),
               ("menos10_nao_ult", dict(AVATAR_MINUS10_IS_ULT=False))],
    "Cryo": [("sem_empower", dict(CRYO_ETB=False)), ("sem_copia", dict(CRYO_COPY=False))],
}
for c, lst in SENS.items():
    for nome, chv in lst:
        k = f"{c}_S1__{nome}"
        V[k] = var(S1, CANDS[c], **chv)
        G["sensibilidade"].append(k)
G["todas"] = ["base"] + G["controles"] + G["principal"] + G["sensibilidade"]
G["novas"] = [k for k in G["todas"] if k != "base" and not k.startswith("inerte_")]
assert len(set(json.dumps(v, sort_keys=True) for v in V.values())) == len(V), "variantes duplicadas"

CFG = json.load(open(os.path.join(AQUI, "config.json")))
CFG.update(variantes=V, grupos=G, candidatas=CANDS, slots=SLOTS)
CFG["destaque"] = CFG["destaque"] + ["m_avatar_landfall", "m_avatar_first_casts", "m_avatar_first_rejected", "m_avatar_m10_resolved", "m_cryo_arms", "m_cryo_copies"]
json.dump(CFG, open(os.path.join(AQUI, "config4.json"), "w"), indent=1, ensure_ascii=False)
print(len(V), "variantes;", {g: len(x) for g, x in G.items()})
