"""Gera config3.json: CALIBRACAO "quanto vale UMA fonte de Empower Jace que o deck JA' tem" (2026-12-18). Cada variante `sem_<fonte>` troca uma das 10 fontes atuais (8 "Way of the...", Overwrite the Multiverse,
Sanctum Lurker; lista de `resumos/enumera_condicoes.txt`) pelo corpo inerte do harness, NA MESMA POSICAO, mesma semente. Serve de escala: se tirar uma fonte existente custa ~0, a 11a tambem vale ~0.
Uso: python3 gera_config3.py  (escreve config3.json ao lado)"""
import json, os
AQUI = os.path.dirname(os.path.abspath(__file__))
c = json.load(open(os.path.join(AQUI, "config.json")))
FONTES = ["Way of the Paradox", "Way of the Pyromancer", "Way of the Mind Sculptor", "Overwrite the Multiverse", "Way of the Warlord", "Way of the Necromancer", "Way of the Deathbringer", "Way of the Healer", "Way of the Wildspeaker", "Sanctum Lurker"]
INERTE = "Controle inerte (harness)"
var = {"base": {"SWAPS": []}}
for f in FONTES:
    var["sem_" + f.replace(" ", "_")] = {"SWAPS": [[f, INERTE]]}
assert len(var) == 11
out = {k: c[k] for k in ("deck", "sim", "turns", "base", "compara_pares", "modos", "destaque", "ignora_campos") if k in c}
out["prefixo"] = "cal"
out["variantes"] = var
out["grupos"] = {"todas": list(var)}
json.dump(out, open(os.path.join(AQUI, "config3.json"), "w"), ensure_ascii=False, indent=1)
print("config3.json:", len(var), "variantes")
