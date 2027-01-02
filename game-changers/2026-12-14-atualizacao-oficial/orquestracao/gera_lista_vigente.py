"""Gera a referencia VIGENTE de Game Changers + Brackets + banlist a partir dos dados arquivados (nada digitado a mao alem do texto dos Brackets, que cita o anuncio):
  game-changers/LISTA-VIGENTE.md           (canonica no repositorio; copia identica vai para a skill como references/game-changers-brackets.md)
  game-changers/lista-vigente.json
  game-changers/2026-12-14-atualizacao-oficial/resumos/banlist_commander_2026-12-14.txt
Entradas: resumos/lista_atual.json, resumos/lista_anterior_derivada.json, dados/scryfall/search_banned_commander_p1.json
Uso: python3 -I gera_lista_vigente.py <raiz do repositorio>
"""
import json, os, sys

RAIZ = os.path.abspath(sys.argv[1])
P = os.path.join(RAIZ, "game-changers", "2026-12-14-atualizacao-oficial")
atual = json.load(open(os.path.join(P, "resumos", "lista_atual.json"), encoding="utf-8"))
ant = json.load(open(os.path.join(P, "resumos", "lista_anterior_derivada.json"), encoding="utf-8"))
banidas = json.load(open(os.path.join(P, "dados", "scryfall", "search_banned_commander_p1.json"), encoding="utf-8"))
assert banidas["has_more"] is False and banidas["total_cards"] == len(banidas["data"])
DESBANIDAS = ["Griselbrand", "Sylvan Primordial"]
ban_scry = sorted(c["name"] for c in banidas["data"])
assert all(n in ban_scry for n in DESBANIDAS)
ban_vigente = [n for n in ban_scry if n not in DESBANIDAS]
os.makedirs(os.path.join(P, "resumos"), exist_ok=True)
open(os.path.join(P, "resumos", "banlist_commander_2026-12-14.txt"), "w", encoding="utf-8").write(
    f"Banlist de Commander em 2026-12-14\nScryfall `banned:commander` (dados/scryfall/search_banned_commander_p1.json): {len(ban_scry)} cartas\n"
    f"Menos as desbanidas hoje pela Wizards (Commander Banned and Restricted Announcement, 2026-12-14): {', '.join(DESBANIDAS)}\n= {len(ban_vigente)} cartas banidas (vigente)\n\n" + "\n".join(ban_vigente) + "\n")

# banlist antiga (digitada a mao na skill, copia exata de commander-rules.md linhas 31-82 antes desta atualizacao) x vigente
import re as _re
_old = []
for _l in open(os.path.join(P, "dados", "banlist_antiga_skill_digitada_a_mao.txt"), encoding="utf-8"):
    _m = _re.match(r"- (.+)$", _l.rstrip("\n"))
    if _m:
        _n = _re.sub(r" \(.*\)$", "", _m.group(1))
        _old += ["Mox Emerald", "Mox Jet", "Mox Pearl", "Mox Ruby", "Mox Sapphire"] if _n.startswith("Mox Emerald") else [_n]
_oldset = set(_old)
_vig = {n.split(" // ")[0] for n in ban_vigente}
_a = sorted(n for n in _oldset if n not in _vig)
_b = sorted(n for n in _vig if n not in _oldset)
open(os.path.join(P, "resumos", "banlist_antiga_vs_vigente.txt"), "w", encoding="utf-8").write(
    f"Banlist antiga digitada a mao na skill: {len(_oldset)} nomes\nBanlist vigente (Scryfall banned:commander menos Griselbrand e Sylvan Primordial): {len(_vig)} nomes\n\n"
    f"NA ANTIGA E NAO BANIDAS HOJE ({len(_a)}): " + "; ".join(_a) + "\n\n"
    f"BANIDAS HOJE E AUSENTES DA ANTIGA ({len(_b)}): " + "; ".join(_b) + "\n")
assert len(_a) == 13 and len(_b) == 47, (len(_a), len(_b))

CORES = ["White", "Blue", "Black", "Red", "Green", "Multicolor", "Colorless"]
CATS = ["Disruption", "Tutors", "Resource Advantage", "Permanent Fast Mana", "Combo Pieces"]
CAT_DEF = {"Disruption": "tornam difícil interagir com você ou difícil para os outros jogarem o jogo deles",
           "Tutors": "buscam uma ou mais cartas da biblioteca e aumentam a consistência",
           "Resource Advantage": "dão vantagem enorme de recursos, na hora ou acumulando com o tempo",
           "Permanent Fast Mana": "permanentes que aceleram quanto mana você tem",
           "Combo Pieces": "cartas cuja função principal é ser parte de um combo, geralmente levando a vantagem extrema ou ao fim do jogo"}
cor_de, cat_de = atual["cor_de"], atual["categoria_de"]
adicoes, remocoes = ant["adicoes_hoje"], ant["remocoes_hoje"]
n = lambda x: x.replace(" // Tergrid's Lantern", "")

md = []
md += ["# Game Changers e Brackets de Commander — vigentes desde 2026-12-14", "",
       "> **Fonte oficial:** Wizards of the Coast, *Commander Brackets Beta Update – December 14, 2026* (Gavin Verhey, Commander Format Panel),",
       "> https://magic.wizards.com/en/news/announcements/commander-brackets-beta-update-december-14-2026 ; infográfico:",
       "> https://media.wizards.com/2026/images/daily/Commander%20Brackets_12.14.2026_Hsdj38dhhD.pdf ; desbanimentos:",
       "> https://magic.wizards.com/en/news/announcements/commander-banned-and-restricted-december-14-2026.",
       "> Texto integral, HTML e PDF arquivados em `game-changers/2026-12-14-atualizacao-oficial/dados/`. **Em 2026-12-14 o Scryfall (`is:gamechanger`, `legalities.commander`) AINDA mostrava a lista e a banlist antigas, e a página do formato (`magic.wizards.com/en/formats/commander`) ainda usava os nomes antigos de Bracket (Core, Upgraded, Optimized) e nenhum dos novos**; o anúncio é a fonte.",
       "> Arquivo gerado por `game-changers/2026-12-14-atualizacao-oficial/orquestracao/gera_lista_vigente.py`. Próximos check-ins oficiais anunciados: **8 mar 2027, 21 jun 2027, 4 out 2027, 13 dez 2027** (Jeweled Lotus, Iona, Sundering Titan e Rhystic Study foram discutidos e não mudaram; Jeweled Lotus só volta à pauta em 4 out 2027).", "",
       "**Regra de uso (Regra 24 de `references/user-standing-rules.md`):** antes de dizer quantos Game Changers um deck tem, ou em que Bracket ele cabe, ler ESTE arquivo (ou o anúncio) e conferir carta a carta; nunca usar `is:gamechanger` do Scryfall nem a flag `game_changer` do Commander Spellbook sem conferir a data (ambos estavam na lista antiga de 53 cartas em 2026-12-14). No `scryfall-cache/oracle-cache.json` a flag `game_changer` já segue a lista oficial (campos `game_changer`, `game_changer_categoria`, `game_changer_fonte`).", "",
       "## Os 5 Brackets (nomes e limites novos)", "",
       "A escala **antiga** era 1 Exhibition, 2 Core, 3 Upgraded, 4 Optimized, 5 cEDH. Os antigos 4 e 5 foram **fundidos** no novo 5 e o novo 4 (High-Power) foi **recortado da parte alta do antigo 3**: não há correspondência 1 para 1 (um deck do antigo 4 com ≤ 6 Game Changers e ≤ 3 de fast mana cabe no novo 4).", "",
       "| Bracket | Nome | Tempo de preparação esperado | Game Changers | Turnos extras | Combos de 2 cartas | Mass land denial |",
       "|---|---|---|---|---|---|---|",
       "| 1 | **Exhibition** (antes igual) | ~9 turnos | nenhum | sem intenção de mais de um turno extra | nenhum | nenhum |",
       "| 2 | **Battlecruiser** (antes *Core*) | ~8 turnos | nenhum | sem intenção de mais de um turno extra | nenhum | nenhum |",
       "| 3 | **Clash** (antes *Upgraded*) | ~7 turnos | até 3, **nenhum de Permanent Fast Mana** | sem intenção de mais de um turno extra | **nenhum** (acabou a cláusula \"antes do turno 6\") | nenhum |",
       "| 4 | **High-Power** (novo; antes *Optimized*, redefinido) | ~5 turnos | até 6, **até 3 deles Permanent Fast Mana** | liberados | liberados | nenhum |",
       "| 5 | **Unlimited** (antigos 4 + 5; inclui cEDH, não se limita a ele) | rápido | sem restrições | sem restrições | sem restrições | sem restrições |", "",
       "### Como o anúncio manda ler (citações do texto oficial arquivado)", "",
       "- Os Brackets **não são uma lista de regras**: *\"descrições de expectativas para o jogador médio de cada bracket\"*; a decisão final é de julgamento e de conversa com a mesa. O texto de cada bracket vale *\"unless players agree otherwise\"*.",
       "- **Turnos extras:** a pergunta oficial é *\"Do you intend to take more than one additional turn?\"*. Heurística: **no máximo uma carta de turno extra por deck** nos Brackets 1–3 (um Time Warp pode; dois, ou um Time Warp com muito reaproveitamento de instants/sorceries, não). Turno extra que sai de interação que você não planejou é aceito.",
       "- **Combos de 2 cartas:** nos brackets que os barram, *\"the implication there is that you intended for those combos to happen\"*; combo possível só com cartas do oponente, efeito não intencional ou combo que você não percebeu **não é barrado**; a recomendação é trocar a carta ao descobrir e, se descobrir no jogo, não ganhar com ele nos Brackets 1–3. *\"Gone is the 'before turn six' phrasing.\"* Quem quer combo de 2 cartas sobe para o Bracket 4.",
       "- **Sol Ring** fica de fora da categoria Permanent Fast Mana de propósito: *\"Every Commander deck gets a Sol Ring.\"*",
       "- Griselbrand e Sylvan Primordial entram na lista ao serem desbanidos (*\"It is normal for a card to move to the Game Changers list after it is unbanned\"*).", "",
       "## Mudanças de 2026-12-14 na lista de Game Changers (53 → 59)", "",
       f"**Entraram (10):** {', '.join(adicoes)}.", "", f"**Saíram (4):** {', '.join(remocoes)}.", "",
       "**Desbanidas no formato:** Griselbrand e Sylvan Primordial (também entram na lista de Game Changers).", "",
       f"## A lista de {atual['total']} Game Changers por cor", ""]
for c in CORES:
    cs = [x for x in atual["cartas"] if cor_de[x] == c]
    md.append(f"- **{c} ({len(cs)}):** " + "; ".join(n(x) + (" ✚" if n(x) in adicoes else "") for x in cs))
md += ["", "(✚ = entrou em 2026-12-14.)", "", "## A lista por categoria (nova categorização oficial)", ""]
for ct in CATS:
    cs = [x for x in atual["cartas"] if cat_de[x] == ct]
    md.append(f"- **{ct} ({len(cs)})** — {CAT_DEF[ct]}: " + "; ".join(n(x) + (" ✚" if n(x) in adicoes else "") for x in cs))
md += ["", "A Wizards diz que a divisão não é perfeita (Tainted Pact é tutor e peça de combo; Teferi's Protection é só em parte disrupção). **A categoria que muda Bracket é a Permanent Fast Mana** (proibida no 3, até 3 no 4).", "",
       "## Como aplicar a um deck (ordem)", "",
       "1. **Critérios duros (contáveis, por script contra esta lista):** nº de Game Changers, nº de Permanent Fast Mana, mass land denial (ler à mão as candidatas), cartas de turno extra **em que o turno extra é MEU**.",
       "   - 0 GC → cabe no 1 ou 2; 1–3 GC sem fast mana → cabe no 3; 4–6 GC ou qualquer Permanent Fast Mana → mínimo 4 (e no 4 no máximo 3 de fast mana); mais de 6 GC ou mais de 3 fast mana → 5.",
       "2. **Sinais de intenção (não decidem sozinhos):** combo de 2 cartas (Commander Spellbook com a lista atual, nomes resolvidos antes, controle positivo e de corte), 2+ cartas de turno extra, a experiência que o deck cria. No Bracket 1–3 a presença do combo de 2 cartas **não pode mais ser justificada por probabilidade/turno** (Regra 7 do usuário continua valendo para medir a probabilidade, mas ela deixou de decidir o Bracket).",
       "3. **Declarar o Bracket só depois de ler o anúncio** e dizer o que o script não decide. Nunca mudar a lista de um deck por conta própria: Bracket que subiu é decisão do usuário (subir o declarado ou trocar a carta).", "",
       f"## Banlist de Commander em 2026-12-14 ({len(ban_vigente)} cartas)", "",
       f"Fonte: Scryfall `banned:commander` (83 cartas em 2026-12-14) **menos** Griselbrand e Sylvan Primordial (desbanidas hoje; o Scryfall ainda as mostrava `banned`). Lista completa em `game-changers/2026-12-14-atualizacao-oficial/resumos/banlist_commander_2026-12-14.txt`. A banlist antiga digitada à mão em `commander-rules.md` estava errada: 13 dos 47 nomes dela não são banidos (Biorhythm, Braids, Coalition Victory, Gaea's Cradle, Gifts Ungiven, Panoptic Mirror, Serra's Sanctum, Sylvan Primordial, entre outros) e 47 cartas banidas não estavam nela (Mana Crypt, Dockside Extortionist, Jeweled Lotus, Nadu, Shahrazad etc.); comparação completa em `game-changers/2026-12-14-atualizacao-oficial/resumos/banlist_antiga_vs_vigente.txt`. Para qualquer carta, conferir `legalities.commander` no cache/Scryfall e aplicar este overlay (Griselbrand e Sylvan Primordial: legais a partir de 2026-12-14).", "",
       ", ".join(ban_vigente) + ".", ""]
open(os.path.join(RAIZ, "game-changers", "LISTA-VIGENTE.md"), "w", encoding="utf-8").write("\n".join(md))
json.dump({"fonte": "Wizards of the Coast, Commander Brackets Beta Update, 2026-12-14", "data": "2026-12-14", "total": atual["total"],
           "cartas": [{"nome": n(x), "cor": cor_de[x], "categoria": cat_de[x], "entrou_em_2026_12_14": n(x) in adicoes} for x in atual["cartas"]],
           "removidas_em_2026_12_14": remocoes, "desbanidas_em_2026_12_14": DESBANIDAS,
           "brackets": {"1": {"nome": "Exhibition", "max_game_changers": 0, "max_fast_mana_gc": 0}, "2": {"nome": "Battlecruiser", "max_game_changers": 0, "max_fast_mana_gc": 0},
                        "3": {"nome": "Clash", "max_game_changers": 3, "max_fast_mana_gc": 0}, "4": {"nome": "High-Power", "max_game_changers": 6, "max_fast_mana_gc": 3},
                        "5": {"nome": "Unlimited", "max_game_changers": None, "max_fast_mana_gc": None}},
           "banidas_vigente": ban_vigente},
          open(os.path.join(RAIZ, "game-changers", "lista-vigente.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"LISTA-VIGENTE.md: {len(md)} blocos; banlist vigente: {len(ban_vigente)}")
