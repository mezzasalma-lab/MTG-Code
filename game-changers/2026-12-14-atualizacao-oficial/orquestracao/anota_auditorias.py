"""Acrescenta um ADENDO (nao reescreve o historico) em `<deck>/auditoria.md` dos decks que tem Bracket declarado e veredito diferente de MANTEM.
Fatos vem de resumos/revisao_decks.json (gerado por revisa_decks.py). Idempotente: a marca `<!-- bracket-2026-12-14 -->` impede repetir.
Nao altera lista.md nem o Bracket declarado. Decks sem auditoria.md (Tom Bombadil, Megatron) so tem o LEIAME em resultados-ab/2026-12-14-bracket/.
Uso: python3 -I anota_auditorias.py <raiz do repositorio>
"""
import json, os, sys

RAIZ = os.path.abspath(sys.argv[1])
P = os.path.join(RAIZ, "game-changers", "2026-12-14-atualizacao-oficial")
rev = json.load(open(os.path.join(P, "resumos", "revisao_decks.json"), encoding="utf-8"))
MARCA = "<!-- bracket-2026-12-14 -->"
NOMES = {1: "Exhibition", 2: "Battlecruiser", 3: "Clash", 4: "High-Power", 5: "Unlimited"}
ANTIGOS = {1: "Exhibition", 2: "Core", 3: "Upgraded", 4: "Optimized", 5: "cEDH"}
feitos, sem_auditoria = [], []
for deck, v in rev.items():
    if v["declarado"] is None or v["veredito"].startswith("MANTEM"):
        continue
    arq = os.path.join(RAIZ, deck, "auditoria.md")
    if not os.path.exists(arq):
        sem_auditoria.append(deck)
        continue
    txt = open(arq, encoding="utf-8").read()
    if MARCA in txt:
        feitos.append((deck, "ja anotado"))
        continue
    d = v["declarado"]
    gcn, gca, fm = v["gc_novo"], v["gc_antigo"], v["fast_mana_gc"]
    L = [MARCA, "", "---", "", "## Adendo de 2026-12-14: Game Changers e Brackets oficiais novos", "",
         "> **O Bracket declarado acima NÃO foi alterado e nenhuma carta da lista foi trocada.** Este adendo só registra o que o anúncio da Wizards de 2026-12-14 muda para este deck; a decisão (subir o Bracket declarado ou trocar cartas) é do usuário.", "",
         f"- **Bracket declarado (escala antiga, {ANTIGOS.get(d, d)}):** {d}, fonte: {v['fonte_declaracao']}.",
         f"- **Game Changers (lista antiga → nova):** {len(gca)} → {len(gcn)} ({', '.join(gcn) or 'nenhum'}).",
         ]
    if v["adicoes_hoje_no_deck"]:
        L.append(f"- **Entraram hoje na lista e estão neste deck:** {', '.join(v['adicoes_hoje_no_deck'])}.")
    if v["remocoes_hoje_no_deck"]:
        L.append(f"- **Saíram hoje da lista e estão neste deck:** {', '.join(v['remocoes_hoje_no_deck'])}.")
    L.append(f"- **Permanent Fast Mana entre os Game Changers:** {', '.join(fm) if fm else 'nenhuma'}.")
    L.append(f"- **Cartas de turno extra próprias (regex no oráculo, leitura à mão dos acertos):** {', '.join(v['turno_extra_cartas']) if v['turno_extra_cartas'] else 'nenhuma'}.")
    cb = v["combos_2_cartas"]
    L.append(f"- **Combos de 2 cartas no Commander Spellbook (lista de hoje, nomes resolvidos, controles positivo e de corte passaram):** {len(cb)}" + (": " + "; ".join(cb) if cb else "") + ".")
    if v.get("mld_lido_a_mao") and "sinal" in v["mld_lido_a_mao"].values():
        L.append("- **Sinal de mass land denial:** " + ", ".join(c for c, x in v["mld_lido_a_mao"].items() if x == "sinal") + " (ver `game-changers/2026-12-14-atualizacao-oficial/dados/mld_lido_a_mao.json`).")
    L.append("")
    if v["veredito"].startswith("MUDA"):
        motivos = []
        if d <= 3 and fm:
            motivos.append(f"o texto do Bracket 3 (Clash) não admite Permanent Fast Mana de Game Changer e o deck tem {len(fm)} ({', '.join(fm)})")
        if d <= 3 and len(gcn) > 3:
            motivos.append(f"o Bracket 3 admite até 3 Game Changers e o deck tem {len(gcn)}")
        if d == 4 and len(gcn) > 6:
            motivos.append(f"o Bracket 4 (High-Power) admite até 6 Game Changers e o deck tem {len(gcn)}; os antigos 4 e 5 viraram o Bracket 5 (Unlimited)")
        if d == 4 and len(fm) > 3:
            motivos.append(f"o Bracket 4 admite até 3 Permanent Fast Mana e o deck tem {len(fm)}")
        alvo = v["piso_duro_novo"]
        L.append(f"- **Pelo critério duro, o deck exige no mínimo o Bracket {alvo} ({NOMES[alvo]}):** " + "; ".join(motivos) + ".")
        L.append(f"- **Duas saídas, as duas suas:** declarar o deck como Bracket {alvo} ({NOMES[alvo]}) ou trocar as cartas que passam do limite. Nenhuma troca foi feita; a Regra #4 do repositório exige a análise completa (motores, combos, Spellbook antes/depois) antes de qualquer sugestão de corte.")
    else:
        L.append("- **O critério duro não muda** (Game Changers e Permanent Fast Mana cabem no Bracket declarado), mas **a cláusula \"antes do turno 6\" do Bracket 3 acabou**: o texto novo diz que os Brackets 1–3 não têm combo de 2 cartas que o deck foi montado para fazer (combo acidental ou só com cartas do oponente não é barrado, e a recomendação é trocar a carta ao descobrir).")
        if "clausula" in v["fonte_declaracao"].lower() or "turno" in v["fonte_declaracao"].lower():
            L.append("- **O Bracket declarado se apoiou na cláusula antiga** (ver a fonte acima); com o texto novo a probabilidade/turno de montar o combo deixa de decidir.")
        if "texto oficial nao relido" in v["fonte_declaracao"] or "estimativa" in v["fonte_declaracao"].lower():
            L.append("- **O Bracket declarado era estimativa e o texto oficial não tinha sido relido na época**; o texto de hoje está arquivado em `game-changers/2026-12-14-atualizacao-oficial/dados/`.")
        L.append("- **Intenção é decisão sua:** esses combos fazem parte do plano do deck (então o deck é Bracket 4 pelo texto) ou são acidentais (então o texto não os barra)? Nenhuma carta foi trocada.")
    L += ["", "Detalhes e fatos por script: `" + deck + "/resultados-ab/2026-12-14-bracket/LEIAME.md`; regra, lista e banlist vigentes: `game-changers/LISTA-VIGENTE.md`; arquivo da rodada: `game-changers/2026-12-14-atualizacao-oficial/LEIAME.md`.",
          "**Não verificado:** intenção (combo e turno extra), a experiência que o deck cria na mesa, combos de 2 cartas além dos que o Spellbook lista; os simuladores não foram reexecutados (nenhuma carta mudou).", ""]
    if not txt.endswith("\n"):
        txt += "\n"
    open(arq, "w", encoding="utf-8").write(txt + "\n".join(L))
    feitos.append((deck, "anotado"))
saida = ["Anotacoes em auditoria.md (adendo 2026-12-14):"] + [f"  {d}: {s}" for d, s in feitos] + ["Sem auditoria.md (so LEIAME em resultados-ab/2026-12-14-bracket/): " + ", ".join(sem_auditoria)]
if any(st == "anotado" for _, st in feitos):  # so grava o registro na rodada que de fato anotou (reexecucao nao o sobrescreve)
    open(os.path.join(P, "resumos", "anotacoes_auditoria.txt"), "w", encoding="utf-8").write("\n".join(saida) + "\n")
print("\n".join(saida))
