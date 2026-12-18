"""Aplica a atualizacao oficial de 2026-12-14 (Game Changers, Brackets, banlist) numa copia da skill mtg-commander.
Uso: python3 -I atualiza_skill.py <raiz do repositorio> <pasta da skill (a que tem SKILL.md e references/)>
Edita SKILL.md e references/commander-rules.md por substituicao exata (assert: o trecho antigo tem de existir uma vez)
e copia game-changers/LISTA-VIGENTE.md para references/game-changers-brackets.md.
A banlist inserida em commander-rules.md sai de game-changers/lista-vigente.json (nada digitado a mao).
Idempotente: se a marca 'game-changers-brackets.md' ja esta em SKILL.md, nao faz nada.
"""
import json, os, shutil, sys

RAIZ, SK = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
lv = json.load(open(os.path.join(RAIZ, "game-changers", "lista-vigente.json"), encoding="utf-8"))
skill_md = os.path.join(SK, "SKILL.md")
rules_md = os.path.join(SK, "references", "commander-rules.md")
s = open(skill_md, encoding="utf-8").read()
if "game-changers-brackets.md" in s:
    print("ja atualizada:", SK)
    sys.exit(0)


def troca(texto, velho, novo):
    assert texto.count(velho) == 1, ("trecho antigo nao unico/ausente", velho[:70], texto.count(velho))
    return texto.replace(velho, novo)


# ---------------- SKILL.md ----------------
s = troca(s, "- `references/commander-rules.md` para regras e restrições do formato, e `references/archetypes.md` para guia de archetypes e estratégias;\n",
          "- `references/commander-rules.md` para regras e restrições do formato, e `references/archetypes.md` para guia de archetypes e estratégias;\n"
          "- **`references/game-changers-brackets.md`** — a lista VIGENTE de Game Changers (59 cartas, desde 2026-12-14), os 5 Brackets novos (Exhibition, Battlecruiser, Clash, High-Power, Unlimited), a banlist vigente e o método para aplicar tudo a um deck (Regra 24 de `user-standing-rules.md`). **Ler antes de dizer quantos Game Changers um deck tem ou em que Bracket ele cabe**; o Scryfall (`is:gamechanger`) e a flag do Commander Spellbook estavam na lista antiga em 2026-12-14;\n")
s = troca(s, "(Regras #1–#9)", "(Regras #1–#10)")
s = troca(s, "- Qual o bracket/power level? (1-4 pelo sistema de Brackets do Commander RC, ou descrever o grupo)",
          "- Qual o bracket/power level? (1-5 pelo sistema oficial de Brackets vigente desde 2026-12-14: 1 Exhibition, 2 Battlecruiser, 3 Clash, 4 High-Power, 5 Unlimited; ou descrever o grupo)")
ini = s.index("## Sistema de Brackets (Commander Rules Committee, 2025)")
fim = s.index("O usuário informou que joga principalmente **Brackets 3 e 4**.") + len("O usuário informou que joga principalmente **Brackets 3 e 4**.")
novo_brackets = """## Sistema de Brackets (oficial, Commander Brackets Beta Update de 2026-12-14)

Fonte: Wizards of the Coast, https://magic.wizards.com/en/news/announcements/commander-brackets-beta-update-december-14-2026 (texto arquivado no repositório). Lista dos 59 Game Changers, categorias, banlist e método de aplicação: `references/game-changers-brackets.md`.

| Bracket | Nome | Preparação esperada | Game Changers | Turnos extras | Combos de 2 cartas | MLD |
|---|---|---|---|---|---|---|
| 1 | Exhibition | ~9 turnos | nenhum | sem intenção de mais de 1 | nenhum | nenhum |
| 2 | Battlecruiser | ~8 turnos | nenhum | sem intenção de mais de 1 | nenhum | nenhum |
| 3 | Clash | ~7 turnos | até 3, **nenhum de Permanent Fast Mana** | sem intenção de mais de 1 | nenhum (acabou o "antes do turno 6") | nenhum |
| 4 | High-Power | ~5 turnos | até 6, **até 3 de Permanent Fast Mana** | liberados | liberados | nenhum |
| 5 | Unlimited (antigos 4 + 5, inclui cEDH) | sem limite | sem restrições | sem restrições | sem restrições | sem restrições |

- **A escala antiga (1 Exhibition, 2 Core, 3 Upgraded, 4 Optimized, 5 cEDH) não vale mais** e os nomes dos decks do usuário nos arquivos do repositório estão na escala ANTIGA até ele decidir; não há correspondência 1 para 1 (os antigos 4 e 5 viraram o 5, e o novo 4 saiu da parte alta do antigo 3).
- Bracket é **descrição de expectativas, não lista de regras**; os critérios duros contáveis são Game Changers, Permanent Fast Mana e mass land denial. Turno extra: heurística de no máximo 1 carta de turno extra por deck nos Brackets 1–3. Combo de 2 cartas barrado = combo que o deck foi montado para fazer; combo acidental ou só com cartas do oponente não é barrado.
- **Nunca usar `is:gamechanger` do Scryfall nem a flag do Spellbook sem conferir a data**; a flag `game_changer` do `scryfall-cache/oracle-cache.json` segue a lista oficial.
- O usuário informou que joga principalmente decks que ele declarou nos Brackets 3 e 4 da escala antiga; no sistema novo, 4–6 Game Changers ou qualquer Permanent Fast Mana empurram o deck para o High-Power (4)."""
s = s[:ini] + novo_brackets + s[fim:]
s = troca(s, "- Banlist: consultar sempre `references/commander-rules.md#banlist` ou verificar via Scryfall `legalities.commander`",
          "- Banlist: consultar sempre a banlist vigente em `references/commander-rules.md#banlist` (gerada de `game-changers/lista-vigente.json`) e conferir `legalities.commander` no `scryfall-cache/oracle-cache.json`; Griselbrand e Sylvan Primordial foram desbanidas em 2026-12-14 (o Scryfall ainda as marcava `banned` naquele dia)")
open(skill_md, "w", encoding="utf-8").write(s)

# ---------------- commander-rules.md ----------------
r = open(rules_md, encoding="utf-8").read()
ini = r.index("## Banlist Commander (atualizado 2025)")
fim = r.index("---\n\n## Análise de Deck")
ban = lv["banidas_vigente"]
nova_ban = ("## Banlist Commander (vigente em 2026-12-14) {#banlist}\n\n"
            f"**{len(ban)} cartas banidas.** Fonte: Scryfall `banned:commander` (83 cartas em 2026-12-14) menos Griselbrand e Sylvan Primordial, desbanidas pela Wizards em 2026-12-14 "
            "(https://magic.wizards.com/en/news/announcements/commander-banned-and-restricted-december-14-2026). Esta lista é gerada de `game-changers/lista-vigente.json`; "
            "a versão digitada à mão que estava aqui antes tinha 13 nomes que não são banidos (Gaea's Cradle, Serra's Sanctum, Biorhythm, Coalition Victory, Panoptic Mirror, Gifts Ungiven, Braids...) "
            "e não tinha 47 banidos (Mana Crypt, Dockside Extortionist, Jeweled Lotus, Nadu...).\n\n"
            + "; ".join(ban) + ".\n\n"
            "> Sempre conferir `legalities.commander` no `scryfall-cache/oracle-cache.json` (ou no Scryfall) e aplicar este overlay: o Scryfall pode atrasar em relação ao anúncio. Iona, Sundering Titan, Jeweled Lotus e Rhystic Study foram discutidos em 2026-12-14 e não mudaram (Jeweled Lotus só volta à pauta em 4 out 2027). Próximas datas oficiais: 8 mar, 21 jun, 4 out e 13 dez de 2027.\n\n")
r = r[:ini] + nova_ban + r[fim:]
r = troca(r, """Mínimo recomendado por Bracket:
- Bracket 2: 8-10 peças de ramp, CMC médio do ramp até 3
- Bracket 3: 10-12 peças, incluindo rocks de 2 manas (Arcane Signet, Mind Stone)
- Bracket 4: 12+ peças, fast mana incluída (Mana Crypt, Chrome Mox, etc.)
""", """Mínimo recomendado por Bracket (nomes oficiais desde 2026-12-14; ver `references/game-changers-brackets.md`):
- Bracket 2 (Battlecruiser): 8-10 peças de ramp, CMC médio do ramp até 3
- Bracket 3 (Clash): 10-12 peças, incluindo rocks de 2 manas (Arcane Signet, Mind Stone); **nenhuma Permanent Fast Mana da lista de Game Changers**
- Bracket 4 (High-Power): 12+ peças; até 3 Permanent Fast Mana de Game Changer (Chrome Mox, Mana Vault, Mox Diamond etc.); Mana Crypt e Jeweled Lotus são BANIDAS
""")
r = troca(r, "- **Fast mana** (Bracket 4): Mana Crypt, Mana Vault, Chrome Mox, Mox Diamond",
          "- **Permanent Fast Mana** (categoria oficial de Game Changer; proibida no Bracket 3, até 3 no Bracket 4): " + ", ".join(
              c["nome"] for c in lv["cartas"] if c["categoria"] == "Permanent Fast Mana") + ". Sol Ring fica de fora de propósito (\"every Commander deck gets a Sol Ring\")")
r = troca(r, """- Para Bracket 3: combos de 3 peças são aceitáveis
- Para Bracket 4: combos de 2 peças são esperados
""", """- Brackets 1-3 (Exhibition, Battlecruiser, Clash): **nenhum combo de 2 cartas** que o deck foi montado para fazer; a cláusula "antes do turno 6" acabou em 2026-12-14, então probabilidade/turno não decide mais o Bracket (a Regra 7 do usuário segue valendo para medir a viabilidade)
- Bracket 4 (High-Power): combos de 2 peças e turnos extras liberados; Bracket 5 (Unlimited): sem restrições
""")
r = troca(r, "| Fast mana | Mana acceleration muito eficiente (Bracket 4) |",
          "| Fast mana | Mana acceleration muito eficiente; a categoria oficial \"Permanent Fast Mana\" dos Game Changers limita o Bracket 3 (nenhuma) e o 4 (até 3) |")
open(rules_md, "w", encoding="utf-8").write(r)

shutil.copyfile(os.path.join(RAIZ, "game-changers", "LISTA-VIGENTE.md"), os.path.join(SK, "references", "game-changers-brackets.md"))
print("atualizada:", SK)
