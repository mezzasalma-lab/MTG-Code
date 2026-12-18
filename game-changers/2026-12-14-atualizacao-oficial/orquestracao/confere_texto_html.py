"""Confere que cada `.texto.txt` arquivado e' fiel ao `.html` do mesmo anuncio: tira as tags do HTML (html.parser, descarta script/style),
reduz tudo a letras e digitos (ignora espaco/pontuacao/links), e conta quantas linhas nao vazias do `.texto.txt` aparecem no texto do HTML. Saida em resumos/texto_vs_html.txt.
Uso: python3 -I confere_texto_html.py <pasta da rodada>    (os HTML podem estar em .html ou .html.xz)
"""
import html, lzma, os, re, sys
from html.parser import HTMLParser
P = os.path.abspath(sys.argv[1]); D = os.path.join(P, "dados")
class T(HTMLParser):
    def __init__(s): super().__init__(convert_charrefs=True); s.o = []; s.skip = 0
    def handle_starttag(s, t, a):
        if t in ("script", "style", "noscript"): s.skip += 1
    def handle_endtag(s, t):
        if t in ("script", "style", "noscript") and s.skip: s.skip -= 1
    def handle_data(s, d):
        if not s.skip: s.o.append(d)
def norm(x):
    x = html.unescape(x).replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace(" ", " ").replace("–", "-").replace("—", "-")
    return re.sub(r"[^a-z0-9]+", "", x.lower())   # so letras e digitos: ignora espaco, pontuacao e quebras em volta de links/markup
out = []
for nome in ("brackets-beta-update-2026-12-14", "banned-and-restricted-2026-12-14"):
    caminho = os.path.join(D, nome + ".html")
    raw = open(caminho, "rb").read() if os.path.exists(caminho) else lzma.open(caminho + ".xz").read()
    t = T(); t.feed(raw.decode("utf-8", "replace")); corpo = norm(" ".join(t.o))
    linhas = [norm(l) for l in open(os.path.join(D, nome + ".texto.txt"), encoding="utf-8") if norm(l)]
    ach = [l for l in linhas if l in corpo]
    faltam = [l for l in linhas if l not in corpo]
    # controles: um nome que tem de estar no HTML (positivo) e uma linha adulterada que NAO pode estar (negativo)
    assert norm("Gemstone Caverns") in corpo or nome.startswith("banned"), "controle positivo falhou"
    assert linhas and norm(linhas[len(linhas) // 2] + " adulterada xyzzy") not in corpo, "controle negativo falhou"
    out.append(f"{nome}: {len(ach)} de {len(linhas)} linhas do .texto.txt encontradas no texto do HTML" + (f"; nao encontradas ({len(faltam)}): " + " | ".join(x[:80] for x in faltam[:12]) if faltam else ""))
open(os.path.join(P, "resumos", "texto_vs_html.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print("\n".join(out))
