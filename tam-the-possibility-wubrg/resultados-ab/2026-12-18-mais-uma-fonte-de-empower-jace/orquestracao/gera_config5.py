"""Gera config5.json: lote de N=10.000 dos FINALISTAS da rodada "mais uma fonte de Empower Jace" no Tam (2026-12-18). Finalistas (escolha MINHA, declarada): Rewrite Regrets e Tam's Resistance (maiores
por MAGNITUDE na triagem de N=2.000: ~0 contra o corpo inerte), Avatar of Burgeoning Echoes (o unico motor repetivel: landfall -> empower), Jace Reality Sculptor e Way of the Mentor (as duas mais jogadas
no EDHREC do Tam, 36,2% e 27,4%, e as piores do N=2.000). Cada um nos 3 slots de corte (S1 Teferi's Talent, S2 Kiora of Salt and Sand, S3 The Eternal Wanderer), mais o controle de corte (Birds of Paradise) para
3 deles, o corpo inerte nos 4 slots, a base e 4 sensibilidades (a clausula de Empower Jace desligada, ou o landfall do Avatar desligado). Modos: padrao e resiliencia (o playtester fica em N=2.000).
As chaves do simulador que a variante nao cita sao completadas com as da base de config4.json (conjunto completo de chaves: variante que nao lista todas herda o padrao do arquivo, ligado)."""
import json, os
AQUI = os.path.dirname(os.path.abspath(__file__))
C = {n: json.load(open(os.path.join(AQUI, n))) for n in ("config.json", "config2.json", "config4.json")}
FULL = dict(C["config4.json"]["variantes"]["base"])
ORIGEM = {}
for n in ("config4.json", "config2.json", "config.json"):      # config4 tem as chaves da parte 3; a ordem so' importa para nomes repetidos (base, inerte_*), identicos nas partes
    for v, d in C[n]["variantes"].items():
        ORIGEM.setdefault(v, (n, d))
cands = ["Rewrite", "TamRes", "Avatar", "JaceRS", "Mentor"]
nomes = ["base", "inerte_S1", "inerte_S2", "inerte_S3", "inerte_Birds"] + [f"{c}_{s}" for c in cands for s in ("S1", "S2", "S3")] + [f"{c}_Birds" for c in ("TamRes", "Avatar", "JaceRS")] \
        + ["Mentor_S1__sem_empower", "TamRes_S1__sem_empower", "Rewrite_S1__sem_empower", "Avatar_S1__sem_landfall"]
var = {}
for v in nomes:
    n, d = ORIGEM[v]
    f = dict(FULL)
    f.update(d)
    var[v] = f
base4 = C["config4.json"]
cfg = {k: base4[k] for k in ("deck", "sim", "turns", "base", "compara_pares", "destaque", "ignora_campos", "slots")}
cfg["prefixo"] = "ab"
cfg["modos"] = {m: base4["modos"][m] for m in ("padrao", "resiliencia")}
cfg["variantes"] = var
cfg["grupos"] = {"todas": nomes}
cfg["candidatas"] = {"Rewrite": "Rewrite Regrets", "TamRes": "Tam's Resistance", "Avatar": "Avatar of Burgeoning Echoes", "JaceRS": "Jace, Reality Sculptor", "Mentor": "Way of the Mentor"}
json.dump(cfg, open(os.path.join(AQUI, "config5.json"), "w"), indent=1, ensure_ascii=False)
print(len(nomes), "variantes;", [v for v in nomes if ORIGEM[v][0] != "config4.json"][:3], "...")
