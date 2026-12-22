"""Monta a tabela comparativa entre decks da politica do terreno do T1 a partir dos LEIAME.md de cada deck (nenhum numero digitado a mao).
Le, de cada `<deck>/resultados-ab/2026-12-14-politica-terreno-t1/LEIAME.md`: o cabecalho da tabela 'Resultado', as linhas '10.000, padrao' e '10.000, resiliencia', e a
frase 'Partidas em que a politica escolheu diferente ... **X%**'. Uso (da raiz do repositorio): python3 -I terreno-t1-todos-os-simuladores-2026-12-14/orquestracao/resumo_cross_deck_t1.py > .../resumos/tabela_cross_deck.md
Falha (assert) se um deck nao tem a tabela, se as linhas nao tem o mesmo numero de colunas do cabecalho ou se nenhuma linha foi lida (verificacao vazia seria vacua)."""
import os, re, sys
DECKS = [("azula-grixis", "Azula"), ("beorn-fierce", "Beorn"), ("captain-storm-izzet", "Captain Storm"), ("edgar-markov-mardu", "Edgar Markov"), ("hei-bai-wurbg", "Hei Bai"),
         ("kutzil-selesnya", "Kutzil"), ("maralen-sultai", "Maralen"), ("megatron-tyrant-mardu", "Megatron"), ("ms-bumbleflower-bant", "Ms. Bumbleflower"), ("nekusar-grixis", "Nekusar"),
         ("prismatic-bridge-wurbg", "Prismatic Bridge"), ("rat-king-verminister", "Rat King"), ("thranduil-sultai", "Thranduil"), ("tom-bombadil-wubrg", "Tom Bombadil"),
         ("toph-naya", "Toph"), ("ulalek-wurbg", "Ulalek"), ("ur-dragon-wurbg", "Ur-Dragon"), ("vihaan-goldwaker-mardu", "Vihaan"), ("wise-mothman-sultai", "Wise Mothman")]
PASTA = "resultados-ab/2026-12-14-politica-terreno-t1/LEIAME.md"
def norm(s): return s.replace("ã", "a").replace("ê", "e").replace("é", "e")
linhas = []; ausentes = []
for d, nome in DECKS:
    p = os.path.join(d, PASTA)
    if not os.path.exists(p): ausentes.append(nome); continue
    t = open(p, encoding="utf-8").read().split("\n")
    ih = [i for i, l in enumerate(t) if l.startswith("| N, modo |")]
    assert len(ih) >= 1, f"{nome}: sem tabela 'Resultado'"
    cab = [c.strip() for c in t[ih[0]].strip("|").split("|")]
    pad = [l for l in t if l.startswith("| 10.000, padrão |")]; res = [l for l in t if l.startswith("| 10.000, resiliência |")]
    assert len(pad) == 1 and len(res) == 1, f"{nome}: linhas 10.000 padrao/resiliencia = {len(pad)}/{len(res)}"
    cel = lambda l: [c.strip() for c in l.strip("|").split("|")]
    assert len(cel(pad[0])) == len(cab) == len(cel(res[0])), f"{nome}: colunas {len(cel(pad[0]))} x cabecalho {len(cab)}"
    m = re.search(r"Partidas em que a política escolheu diferente.*?\*\*([\d,]+)%\*\*", "\n".join(t))
    assert m, f"{nome}: sem a % de partidas em que a politica difere"
    linhas.append((nome, cab, cel(pad[0]), cel(res[0]), m.group(1)))
assert linhas, "nenhum deck lido"
print("| deck | colunas da tabela do deck | padrão (N=10.000) | resiliência (N=10.000) | política difere (% das 40.000 execuções) |")
print("|---|---|---|---|---|")
for nome, cab, p, r, pct in linhas:
    print(f"| {nome} | {' / '.join(cab[2:])} | {' / '.join(p[1:])} | {' / '.join(r[1:])} | {pct}% |")
print(); print(f"decks lidos: {len(linhas)}; sem pasta/LEIAME ainda: {', '.join(ausentes) if ausentes else 'nenhum'}")
