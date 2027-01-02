"""Confere, SO' no bruto (dados/goldfish_manual_7_bruto.json), cada fato em que se apoia uma duvida enviada ao usuario. Nao interpreta regras."""
import json, os
AQUI = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(AQUI, "..", "dados", "goldfish_manual_7_bruto.json")))
def ev(t): return B[t-1]
print("== (a) terrenos hand→battlefield por turno; Boseiju (QvKMrP) na mao desde quando")
for t in range(1, 7):
    lands = [e["name"] for e in ev(t) if e["fromZone"] == "hand" and e["toZone"] == "battlefield"
             and e["name"] in ("Spara's Headquarters","Undergrowth Stadium","Mossfire Valley","Zagoth Triome","Boseiju, Who Endures")]
    print(f"T{t}: {lands}")
print("Boseiju library→hand:", [(t, i) for t in range(1,7) for i,e in enumerate(ev(t)) if e["id"].startswith("QvKMrP") and e["toZone"]=="hand"])
print("== (b) fichas-copia (tokenCopy) em todo o log")
for t in range(1, 7):
    for i, e in enumerate(ev(t)):
        if e.get("tokenCopy"): print(f"T{t} ev{i}: {e['name']} id={e['id']} counters={e['counters']} {e['fromZone']}→{e['toZone']}")
ids = {e["id"] for t in range(1,7) for e in ev(t) if e.get("tokenCopy")}
print("eventos posteriores dessas 6 ids (alem da entrada):", sum(1 for t in range(1,7) for e in ev(t) if e["id"] in ids) - len(ids))
print("== (c) eventos com tapped=True no T6 (indice, carta)")
print([(i, e["name"]) for i, e in enumerate(ev(6)) if e["tapped"]])
print("== (d) Servos criados no T6 e magias conjuradas (hand/exile→battlefield de nao-terreno, nao-ficha) no T6")
print("Servos T6:", [i for i, e in enumerate(ev(6)) if e["name"] == "Servo" and e["toZone"] == "battlefield"])
land_names = {"Boseiju, Who Endures","Wooded Foothills","Verdant Catacombs","The World Tree"}
print("entradas no campo vindas de hand/exile no T6:", [(i, e["name"], e["fromZone"]) for i, e in enumerate(ev(6))
      if e["toZone"] == "battlefield" and e["fromZone"] in ("hand", "exile") and e["name"] not in land_names])
print("== (e) Jace T6: indice e lealdade, em ordem")
print([(i, e["counters"]["Loyalty"]["count"]) for i, e in enumerate(ev(6)) if e["name"] == "Jace" and e.get("counters")])
print("== (f) T6: carta que sai do campo / exilios")
print([(i, e["name"], e["fromZone"], e["toZone"]) for i, e in enumerate(ev(6)) if e["toZone"] in ("exile","opponentsCards","graveyard") or e["fromZone"] == "battlefield"])
print("== (g) opponentsCards em todo o log")
print([(t, i, e["name"]) for t in range(1,7) for i, e in enumerate(ev(t)) if e["toZone"] == "opponentsCards"])
