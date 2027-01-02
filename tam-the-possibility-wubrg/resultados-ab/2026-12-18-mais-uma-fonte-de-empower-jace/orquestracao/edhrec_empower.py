"""Inclusao no EDHREC (pagina do comandante Tam, baixada em 2026-12-17; o mesmo arquivo da rodada da Theorist's Sanctum, copiado para esta pasta) das fontes de Empower Jace da lista atual e das candidatas.
Uso: python3 -I edhrec_empower.py  -> grava `resumos/edhrec_empower_2026-12-17.txt`. Carta que nao aparece na pagina esta' abaixo do corte de exibicao (nao se sabe o valor)."""
import json, lzma, os
AQUI = os.path.dirname(os.path.abspath(__file__)); ARQ = os.path.abspath(os.path.join(AQUI, ".."))
d = json.load(lzma.open(os.path.join(ARQ, "dados", "edhrec_tam_commander_2026-12-17.json.xz")))
cv = {}
for lst in d["container"]["json_dict"]["cardlists"]:
    for c in lst["cardviews"]:
        cv.setdefault(c["name"], c)
tot = max(c["potential_decks"] for c in cv.values())
NA_LISTA = ["Way of the Paradox", "Way of the Pyromancer", "Way of the Mind Sculptor", "Way of the Warlord", "Way of the Necromancer", "Way of the Deathbringer", "Way of the Healer", "Way of the Wildspeaker", "Sanctum Lurker", "Overwrite the Multiverse"]
CAND = ["Jace, Reality Sculptor", "Way of the Mentor", "Jace's Machinations", "Avatar of Burgeoning Echoes", "Countersculpt", "Way of the Cryomancer", "Protege's Awakening"]
L = [f"EDHREC, pagina do comandante Tam, the Possibility (json.edhrec.com/pages/commanders/tam-the-possibility.json), baixada em 2026-12-17: {tot} decks; {len(cv)} cartas listadas (as de baixa inclusao nao aparecem)."]
for t, nomes in (("Fontes de Empower Jace JA' na lista (10)", NA_LISTA), ("Candidatas", CAND)):
    L.append(t + ":")
    for n in nomes:
        c = cv.get(n)
        L.append(f"  {n:28s} " + (f"{c['num_decks']:6d} decks = {100 * c['num_decks'] / c['potential_decks']:5.1f}% | sinergia {c['synergy']:+.2f}" if c else "NAO LISTADA na pagina (abaixo do corte de exibicao)"))
outros = sorted(n for n in cv if ("Way of the" in n or "Jace" in n) and n not in NA_LISTA and n not in CAND)
L.append("Outras cartas listadas com 'Way of the' ou 'Jace' no nome (para nao deixar candidata de fora): " + (", ".join(f"{n} ({100 * cv[n]['num_decks'] / cv[n]['potential_decks']:.1f}%)" for n in outros) or "nenhuma"))
open(os.path.join(ARQ, "resumos", "edhrec_empower_2026-12-17.txt"), "w").write("\n".join(L) + "\n")
print("\n".join(L))
