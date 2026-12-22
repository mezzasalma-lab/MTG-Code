"""Extrai a lista de Game Changers (por cor e por categoria) do TEXTO do anúncio oficial da Wizards
de 2026-12-14 ("Commander Brackets Beta Update – December 14, 2026") e deriva a lista ANTERIOR
(= nova − adições + remoções, ambas citadas no próprio artigo).
Só lê arquivos locais (dados/brackets-beta-update-2026-12-14.texto.txt). Uso:
    python3 -I parse_lista.py <pasta 2026-12-14-atualizacao-oficial>
Saída: resumos/lista_atual.json, resumos/lista_anterior_derivada.json, resumos/parse_conferencias.txt
"""
import json, os, sys

PASTA = os.path.abspath(sys.argv[1])
txt = open(os.path.join(PASTA, "dados", "brackets-beta-update-2026-12-14.texto.txt"), encoding="utf-8").read()

CORES = ["White", "Blue", "Black", "Red", "Green", "Multicolor", "Colorless"]
CATS = ["Disruption", "Tutors", "Resource Advantage", "Permanent Fast Mana", "Combo Pieces"]

# --- lista por cor: começa em "Select a symbol to see a card list." ---
i0 = txt.index("Select a symbol to see a card list.")
i1 = txt.index("So, what was that about categorization?")
por_cor, atual = {}, None
for l in txt[i0:i1].split("\n")[1:]:
    l = l.strip()
    if l in CORES:
        atual = l
        por_cor[atual] = []
    elif atual and l:
        por_cor[atual].append(l)

# --- categorias: depois da linha dos botões até "These are the five categories" ---
j0 = txt.index("Click on a category below to see which cards fall into that list.")
j0 = txt.index("\n", j0) + 1          # pula a linha seguinte (botões, separados por NBSP)
j0 = txt.index("\n", j0) + 1
j1 = txt.index("These are the five categories we divided everything into.")
por_cat, atual = {}, None
for l in txt[j0:j1].split("\n"):
    l = l.strip()
    if l in CATS:
        atual = l
        por_cat[atual] = []
    elif atual and l:
        por_cat[atual].append(l)

todas_cor = [c for k in CORES for c in por_cor[k]]
todas_cat = [c for k in CATS for c in por_cat[k]]
conf = []
conf.append(f"cartas por cor: {len(todas_cor)} (únicas {len(set(todas_cor))}); " + ", ".join(f"{k} {len(por_cor[k])}" for k in CORES))
conf.append(f"cartas por categoria: {len(todas_cat)} (únicas {len(set(todas_cat))}); " + ", ".join(f"{k} {len(por_cat[k])}" for k in CATS))
assert len(todas_cor) == len(set(todas_cor)) > 0, "duplicata/vazio na lista por cor"
assert len(todas_cat) == len(set(todas_cat)) > 0, "duplicata/vazio na lista por categoria"
assert set(todas_cor) == set(todas_cat), ("cor x categoria divergem", set(todas_cor) ^ set(todas_cat))
conf.append("OK: o conjunto por cor == o conjunto por categoria (cada carta em exatamente 1 categoria)")

# --- adições e remoções citadas no artigo (nomes conferidos contra o texto) ---
ADICOES = ["Griselbrand", "Sylvan Primordial", "Entomb", "Demonic Consultation", "Tainted Pact", "Displacer Kitten",
           "Mana Drain", "Mox Opal", "Mox Amber", "Gemstone Caverns"]
REMOCOES = ["Biorhythm", "Coalition Victory", "Consecrated Sphinx", "Panoptic Mirror"]
for a in ADICOES:
    assert a in todas_cor, ("adição fora da lista nova", a)
for r in REMOCOES:
    assert r not in todas_cor, ("remoção ainda na lista nova", r)
for nome in ADICOES + REMOCOES:
    assert nome in txt, ("nome não está no texto do artigo", nome)
anterior = sorted((set(todas_cor) - set(ADICOES)) | set(REMOCOES))
conf.append(f"lista anterior derivada = nova ({len(todas_cor)}) − {len(ADICOES)} adições + {len(REMOCOES)} remoções = {len(anterior)} cartas")
conf.append("terceiros (NÃO oficial) falavam em 53 cartas antes de hoje: " + ("bate" if len(anterior) == 53 else f"NÃO bate ({len(anterior)})"))

os.makedirs(os.path.join(PASTA, "resumos"), exist_ok=True)
json.dump({"fonte": "https://magic.wizards.com/en/news/announcements/commander-brackets-beta-update-december-14-2026",
           "data": "2026-12-14", "total": len(todas_cor), "por_cor": por_cor, "por_categoria": por_cat,
           "cartas": sorted(todas_cor),
           "categoria_de": {c: k for k in CATS for c in por_cat[k]},
           "cor_de": {c: k for k in CORES for c in por_cor[k]}},
          open(os.path.join(PASTA, "resumos", "lista_atual.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
json.dump({"derivada_de": "lista_atual.json − adições + remoções do artigo de 2026-12-14", "adicoes_hoje": ADICOES, "remocoes_hoje": REMOCOES,
           "total": len(anterior), "cartas": anterior},
          open(os.path.join(PASTA, "resumos", "lista_anterior_derivada.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(os.path.join(PASTA, "resumos", "parse_conferencias.txt"), "w", encoding="utf-8").write("\n".join(conf) + "\n")
print("\n".join(conf))
