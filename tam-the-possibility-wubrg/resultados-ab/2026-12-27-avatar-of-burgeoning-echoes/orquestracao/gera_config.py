"""Gera `config.json` da rodada "Avatar of Burgeoning Echoes no Tam" (2026-12-27; pedido do usuario: "Avalie a adicao de um avatar of burgeoning echoes no deck da tam."; ele NAO nomeou a carta
que sairia). Reaproveita as chaves de simulador da rodada anterior (`config5.json` da pasta 2026-12-18-mais-uma-fonte-de-empower-jace; Avatar_S1) e so' troca o SWAPS. Os slots S1-S3 (Teferi's Talent,
Kiora of Salt and Sand, The Eternal Wanderer), a base e o corpo inerte desses 3 slots JA' foram rodados la' (mesmas sementes 3.000.000..3.009.999, mesmo simulador `ca62de8d2e83977d`) e NAO sao refeitos.
Slots NOVOS (S4-S8): escolhidos por DADO, nao por opiniao: as 5 cartas nao-terreno da lista de menor inclusao no EDHREC (pagina do Tam, 11.413 decks, 2026-12-17) que NAO sao peca de combo do Spellbook
(o Chromatic Orrery, 5,1%, e' peca do combo Orrery + Tezzeret + Chain Veil e fica de fora) e que o EDHREC lista (as 8 sem valor listado ficam de fora): Liliana's Talent 6,5%, Patrolling Peacemaker 9,7%,
Way of the Deathbringer 11,1%, Promise of Loyalty 11,2%, Way of the Warlord 12,2%. A ESCOLHA do criterio e' minha; o usuario nao nomeou carta.
Uso: python3 -I gera_config.py  -> grava config.json (nesta pasta)."""
import json, os
AQUI = os.path.dirname(os.path.abspath(__file__))
OLD = os.path.join(AQUI, "..", "..", "2026-12-18-mais-uma-fonte-de-empower-jace", "orquestracao", "config5.json")
c5 = json.load(open(OLD))
flags = dict(c5["variantes"]["Avatar_S1"]); flags.pop("SWAPS")
SLOTS = {"S4": "Liliana's Talent", "S5": "Patrolling Peacemaker", "S6": "Way of the Deathbringer", "S7": "Promise of Loyalty", "S8": "Way of the Warlord"}
INERTE = "Controle inerte (harness)"
AV = "Avatar of Burgeoning Echoes"
var = {}
for s, cut in SLOTS.items():
    var[f"Avatar_{s}"] = dict(flags, SWAPS=[[cut, AV]])
    var[f"inerte_{s}"] = dict(flags, SWAPS=[[cut, INERTE]])
cfg = {"deck": c5["deck"], "sim": c5["sim"], "turns": c5["turns"], "base": "base", "compara_pares": False, "destaque": c5["destaque"], "ignora_campos": [], "slots": SLOTS, "prefixo": "ab",
       "modos": c5["modos"], "variantes": var, "grupos": {"novos": list(var)}}
json.dump(cfg, open(os.path.join(AQUI, "config.json"), "w"), ensure_ascii=False, indent=1)
print(len(var), "variantes:", list(var))
