"""Inclusao no EDHREC (pagina do comandante Tam, baixada em 2026-12-17; mesmo arquivo de `edhrec_empower.py`) das 24 candidatas citadas na rodada "mais uma fonte de Empower Jace" (as 12 medidas e as 12 NAO medidas),
ordenadas por inclusao. Carta que nao aparece na pagina esta' abaixo do corte de exibicao (nao se sabe o valor; NAO e' o mesmo que 0%). Sinal de mercado, nao prova (Regra #5).
Uso: python3 -I edhrec_empower2.py  -> grava `resumos/edhrec_empower2_2026-12-17.txt`."""
import json, lzma, os
AQUI = os.path.dirname(os.path.abspath(__file__)); ARQ = os.path.abspath(os.path.join(AQUI, ".."))
d = json.load(lzma.open(os.path.join(ARQ, "dados", "edhrec_tam_commander_2026-12-17.json.xz")))
cv = {}
for lst in d["container"]["json_dict"]["cardlists"]:
    for c in lst["cardviews"]:
        cv.setdefault(c["name"], c)
tot = max(c["potential_decks"] for c in cv.values())
MEDIDAS = ["Way of the Mentor", "Protege's Awakening", "Jace's Machinations", "Jace, Reality Sculptor", "Mindseeker Oculus", "Theorist's Proxy", "Tam's Resistance", "Vraska's Final Mercy", "Rewrite Regrets", "Fatehold Charm", "Arcane Amphisbaena", "Keeper of the Quiet Hour"]
NAO = ["Avatar of Burgeoning Echoes", "Way of the Cryomancer", "Countersculpt", "Academic Ascent", "Campus Crier", "Hexhaven Battalion", "Inspired Tethermage", "No Admittance", "Plan for All Outcomes", "Repurposed Enforcer", "Solve for Disappointment", "Violent Echoes"]
L = [f"EDHREC, pagina do comandante Tam, the Possibility (json.edhrec.com/pages/commanders/tam-the-possibility.json), baixada em 2026-12-17: {tot} decks; {len(cv)} cartas listadas (as de baixa inclusao nao aparecem)."]
for t, nomes in (("12 candidatas MEDIDAS no simulador", MEDIDAS), ("12 candidatas NAO medidas", NAO)):
    L.append(t + ":")
    for n in sorted(nomes, key=lambda n: -(cv[n]["num_decks"] if n in cv else -1)):
        c = cv.get(n)
        L.append(f"  {n:28s} " + (f"{c['num_decks']:6d} decks = {100 * c['num_decks'] / c['potential_decks']:5.1f}% | sinergia {c['synergy']:+.2f}" if c else "NAO LISTADA na pagina (abaixo do corte de exibicao; valor desconhecido)"))
s = "\n".join(L)
open(os.path.join(ARQ, "resumos", "edhrec_empower2_2026-12-17.txt"), "w", encoding="utf-8").write(s + "\n")
print(s)
