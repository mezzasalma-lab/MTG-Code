"""Gera `../resumos/rulings_daydream.md` SO' dos JSON do Scryfall guardados em `../dados/scryfall/` (a tabela ruling -> codigo -> teste e' a unica parte escrita a mao, abaixo, e esta' sob revisao a cada rodada).
Regra #3 do CLAUDE.md: os rulings foram lidos ANTES de a rodada de A/B comecar (o simulador foi escrito com eles; esta tabela confere cada um contra o codigo e contra um teste dirigido).
Uso: python3 -I gera_rulings_daydream.py"""
import json, os
AQUI = os.path.dirname(os.path.abspath(__file__))
ARQ = os.path.abspath(os.path.join(AQUI, ".."))
S = os.path.join(ARQ, "dados", "scryfall")
c = json.load(open(os.path.join(S, "daydream.json"), encoding="utf-8"))
r = json.load(open(os.path.join(S, "rulings.json"), encoding="utf-8"))
h = json.load(open(os.path.join(S, "heibai.json"), encoding="utf-8"))
hr = json.load(open(os.path.join(S, "heibai_rulings.json"), encoding="utf-8"))
assert r["data"] and not r["has_more"] and len(r["data"]) == 7, "rulings do Daydream: esperado 7, sem pagina seguinte"
# ruling (1..7) -> (como o simulador trata, teste dirigido de `testes/t_daydream.py`)
MAPA = {
    1: ("`cast_card(..., from_graveyard=True)` exila a carta ao sair da pilha, resolva ou nao (`FLASHBACK_COSTS`; a copia que volta ao cemiterio nao existe depois do flashback)", "teste 5 (flashback exila; nunca volta ao cemiterio)"),
    2: ("o simulador so' usa o flashback de um Daydream que JA' foi conjurado antes (a carta so' chega ao cemiterio por conjuracao); o caso 'foi ao cemiterio sem ser conjurado' (descarte) nao e' modelado como linha propria", "NAO testado: declarado em `LEIAME.md` (escopo)"),
    3: ("custo alternativo {2}{W} no lugar de {W}; a carta e' exilada em vez de ir para o cemiterio", "teste 5"),
    4: ("flashback so' na fase principal, em velocidade de feitico (o loop do `main_phase` so' o oferece la')", "teste 6 (so' depois de esgotadas as magias da mao)"),
    5: ("MV do Daydream continua 1 (`CARD_DB`: `add(\"Daydream\", 1, ...)`); o custo pago e' 3; gatilhos que leem o MV da magia leem 1", "teste 5 (custo 3) e checagem de `mv` no `CARD_DB`"),
    6: ("o flashback pode ser conjurado no mesmo turno em que o Daydream foi ao cemiterio; o simulador conjura o flashback depois de esgotar a mao no mesmo `_cast_loop` do turno", "teste 6"),
    7: ("objeto novo (CR 400.7): Auras caem, contadores somem, `creature_cast_turn` = turno atual (doenca de invocacao CR 302.6), o ETB do comandante repete; **o contador +1/+1 e' so' CONTADO (`daydream_counters_total`), P/T nao e' modelado**", "testes 1, 3, 3b (ETB repetido; doenca de invocacao do comandante e do Birds of Paradise)"),
}
L = [f"# Rulings do Daydream e do Hei Bai (2026-12-17) conferidos contra o codigo",
     "", f"Fonte: Scryfall, baixado ao vivo em 2026-12-17 (`dados/scryfall/*.json`; `oracle_id` {c['oracle_id']}). O texto do cache (`scryfall-cache/oracle-cache.json`) e o ao vivo sao identicos para o Daydream.", "",
     f"## Daydream — {c['mana_cost']} {c['type_line']} ({c['set'].upper()} #{c['collector_number']}, {c['rarity']}, {c['released_at']})", "", "```", c["oracle_text"], "```", "",
     "## Rulings (7, todos de 2026-03-20; `has_more` = false)", "", "| # | data | fonte | ruling (literal) | como o simulador trata | teste |", "|---|---|---|---|---|---|"]
for i, x in enumerate(r["data"], 1):
    cod, teste = MAPA[i]
    L.append(f"| {i} | {x['published_at']} | {x['source']} | {x['comment'].replace('|', '/')} | {cod} | {teste} |")
L += ["", f"## Hei Bai, Forest Guardian — {h['mana_cost']} {h['type_line']}", "", "```", h["oracle_text"], "```", "",
      f"Rulings do Hei Bai no Scryfall: **{len(hr['data'])}** (`has_more` = {hr['has_more']}). Sem ruling, valem so' as regras: a reentrada por blink e' um objeto novo (CR 400.7) e o \"When Hei Bai enters\" dispara de novo (CR 603.6a, lido em `rules-cache/comprehensive-rules.txt`).", ""]
open(os.path.join(ARQ, "resumos", "rulings_daydream.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("escrito resumos/rulings_daydream.md", len(L), "linhas")
