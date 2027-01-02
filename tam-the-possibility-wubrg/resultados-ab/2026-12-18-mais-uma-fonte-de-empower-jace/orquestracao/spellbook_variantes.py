"""Quantas variantes (combos) o Commander Spellbook conhece para cada carta (Regra #4, adendo, item 2: "0 combos novos" so' informa se a carta TEM variantes no Spellbook).
`count` da API e' sempre null (vacuo, inclusive para a Chain Veil); a prova e' a lista `results` nao vazia de GET /variants/?q=card:"<nome>"&limit=1. Controles positivos: The Chain Veil, Way of the Paradox.
Uso: python3 -I spellbook_variantes.py <saida.txt> "<nome1>|<nome2>|..." """
import sys, os, json, urllib.parse
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import csb_base as C
saida, nomes = sys.argv[1], [n for n in sys.argv[2].split("|") if n]
linhas = []
for n in nomes:
    d = C.http("https://backend.commanderspellbook.com/variants/?" + urllib.parse.urlencode({"q": f'card:"{n}"', "limit": 1}))
    tem = bool(d.get("results"))
    linhas.append(f"{n} => " + ("com variante(s)" + (f" (exemplo: {' + '.join(u['card']['name'] for u in d['results'][0]['uses'])})" if True else "") if tem else "NENHUMA variante"))
open(saida, "w", encoding="utf-8").write("\n".join(linhas) + "\n")
print("\n".join(linhas))
