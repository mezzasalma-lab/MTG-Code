"""Gera `config2.json` da 2a METADE do A/B da rodada "mais uma fonte de Empower Jace" no Tam (2026-12-18): 8 fontes extras (Mindseeker Oculus, Theorist's Proxy, Tam's Resistance, Vraska's Final Mercy,
Rewrite Regrets, Fatehold Charm, Arcane Amphisbaena, Keeper of the Quiet Hour). Uso: python3 -I gera_config2.py   (escreve config2.json ao lado).

Por que existe: a 1a metade (`config.json`, 4 candidatas) saiu de uma lista de candidatas que eu montei por popularidade no EDHREC; depois achei, varrendo o cache de oraculo por "empower Jace" e "Jace token",
13+ fontes que eu tinha deixado de fora, e a pergunta do usuario era "mais UMA forma de Empower Jace", ou seja, a melhor fonte, nao as 4 mais populares. Os mesmos 3 slots, o mesmo controle de corte (Birds) e o
mesmo corpo inerte; `base` e as 4 variantes `inerte_*` sao as MESMAS da 1a metade (mesmos arquivos de dados; o `run` pula o que ja existe). As 14 chaves novas estao listadas em TODAS as variantes (Regra #10, item 4):
a 1a metade nao as citava e herdava o padrao ligado do arquivo, o que nao muda nada para listas sem as cartas novas (confere-se por bit-identidade das variantes antigas).
Politicas MINHAS declaradas: slots S1..S3 e Birds (os mesmos), CARD_PRIORITY das 8, PROXY_MIN_PRIORITY, VFM_KILL_MIN_POWER, VFM_MIN_LIFE, valor de blink 8N+14, alvo do Rewrite Regrets, modo 1 da Fatehold nunca."""
import json, os

AQUI = os.path.dirname(os.path.abspath(__file__))
INERTE = "Controle inerte (harness)"
SLOTS = {"S1": "Teferi's Talent", "S2": "Kiora of Salt and Sand", "S3": "The Eternal Wanderer"}
CTRL = ("Birds", "Birds of Paradise")
CANDS = {"Oculus": "Mindseeker Oculus", "Proxy": "Theorist's Proxy", "TamRes": "Tam's Resistance", "VFM": "Vraska's Final Mercy", "Rewrite": "Rewrite Regrets", "Fatehold": "Fatehold Charm",
         "Amphisbaena": "Arcane Amphisbaena", "Keeper": "Keeper of the Quiet Hour"}
CHAVES = ["MENTOR_EMPOWER", "MENTOR_LIFEGAIN", "FOOD_SACRIFICE_LIFE", "PROTEGE_EMPOWER", "PROTEGE_DRAW", "MACH_EMPOWER", "MACH_OPP_TURN", "JACERS_PLUS1", "JACERS_MINUS3", "JACERS_ZERO",
          "ETB_CREATURE_EMPOWER", "PROXY_PROTECT", "TAMRES_EMPOWER", "TAMRES_COUNTER", "VFM_EMPOWER", "VFM_KILL_MODE", "REWRITE_EMPOWER", "REWRITE_RECURSION", "FATEHOLD_DRAW", "FATEHOLD_EMPOWER",
          "BLINK_ETB_CREATURES"]
PADRAO = dict(MENTOR_EMPOWER=True, MENTOR_LIFEGAIN=True, FOOD_SACRIFICE_LIFE=False, PROTEGE_EMPOWER=True, PROTEGE_DRAW=True, MACH_EMPOWER=True, MACH_OPP_TURN=False, JACERS_PLUS1=True, JACERS_MINUS3=True,
              JACERS_ZERO=True, ETB_CREATURE_EMPOWER=True, PROXY_PROTECT=True, TAMRES_EMPOWER=True, TAMRES_COUNTER=True, VFM_EMPOWER=True, VFM_KILL_MODE=True, REWRITE_EMPOWER=True, REWRITE_RECURSION=True,
              FATEHOLD_DRAW=True, FATEHOLD_EMPOWER=True, BLINK_ETB_CREATURES=True)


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
    "Oculus": [("sem_empower", dict(ETB_CREATURE_EMPOWER=False))],
    "Proxy": [("sem_empower", dict(ETB_CREATURE_EMPOWER=False)), ("sem_protecao", dict(PROXY_PROTECT=False))],
    "TamRes": [("sem_empower", dict(TAMRES_EMPOWER=False)), ("sem_contador", dict(TAMRES_COUNTER=False))],
    "VFM": [("sem_empower", dict(VFM_EMPOWER=False)), ("sem_modo_destruir", dict(VFM_KILL_MODE=False))],
    "Rewrite": [("sem_empower", dict(REWRITE_EMPOWER=False)), ("sem_reanimacao", dict(REWRITE_RECURSION=False))],
    "Fatehold": [("sem_empower", dict(FATEHOLD_EMPOWER=False)), ("sem_compra", dict(FATEHOLD_DRAW=False))],
    "Amphisbaena": [("sem_empower", dict(ETB_CREATURE_EMPOWER=False))],
    "Keeper": [("sem_empower", dict(ETB_CREATURE_EMPOWER=False))],
}
for c, lst in SENS.items():
    for nome, chv in lst:
        k = f"{c}_S1__{nome}"
        V[k] = var(S1, CANDS[c], **chv)
        G["sensibilidade"].append(k)
G["todas"] = ["base"] + G["controles"] + G["principal"] + G["sensibilidade"]
G["novas"] = [k for k in G["todas"] if k != "base" and not k.startswith("inerte_")]
assert len(set(json.dumps(v, sort_keys=True) for v in V.values())) == len(V), "variantes duplicadas"

# o resto vem da 1a metade (mesmos indicadores, mesmos modos): so' troca variantes, grupos e candidatas
CFG = json.load(open(os.path.join(AQUI, "config.json")))
CFG.update(variantes=V, grupos=G, candidatas=CANDS, slots=SLOTS)
for k in ("m_empower_events", "m_empower_loyalty", "m_jace_tokens_created"):
    assert k in CFG["destaque"]
json.dump(CFG, open(os.path.join(AQUI, "config2.json"), "w"), indent=1, ensure_ascii=False)
print(len(V), "variantes;", {g: len(x) for g, x in G.items()})
