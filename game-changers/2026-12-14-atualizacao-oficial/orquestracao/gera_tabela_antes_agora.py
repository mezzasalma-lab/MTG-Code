"""Tabela 'Bracket antes x agora' dos decks que NAO sao precons (os 20 com simulador), pedido do usuario em 2026-12-16:
"Monte uma tabela com os decks que temos (exceto os preconstruidos) e o bracket de cada 1 como era antes e agora com a nova
situacao. Em uma terceira coluna coloque a(s) carta(s) responsaveis pela mudanca e o pq da mudanca."

Le (so' dados ja arquivados, nada de API): resumos/revisao_decks.json, resumos/lista_atual.json, dados/bracket_declarado.json.
Grava resumos/tabela_brackets_antes_agora.md.
As colunas 'Antes', 'Agora' e as listas de cartas saem dos dados; so' a frase do 'porque' e' escrita a mao (dicionario PORQUE) e
cada carta citada entre [colchetes] nela e' conferida por assercao contra os dados do deck.
Uso: python3 -I gera_tabela_antes_agora.py <raiz do repositorio>
"""
import json, os, re, sys

RAIZ = os.path.abspath(sys.argv[1])
P = os.path.join(RAIZ, "game-changers", "2026-12-14-atualizacao-oficial")
rev = json.load(open(os.path.join(P, "resumos", "revisao_decks.json"), encoding="utf-8"))
atual = json.load(open(os.path.join(P, "resumos", "lista_atual.json"), encoding="utf-8"))
decl = json.load(open(os.path.join(P, "dados", "bracket_declarado.json"), encoding="utf-8"))
assert len({n for n in atual["categoria_de"]}) == 59

ANTIGO = {1: "Exhibition", 2: "Core", 3: "Upgraded", 4: "Optimized", 5: "cEDH"}
NOVO = {1: "Exhibition", 2: "Battlecruiser", 3: "Clash", 4: "High-Power", 5: "Unlimited"}

# pasta -> nome de exibicao; sao exatamente os 20 decks que NAO sao precons (tem simulador no repositorio).
# A ordem ja e' a de apresentacao: MUDA, REVISAR, MANTEM, sem declaracao.
DECKS = {
    "hei-bai-wurbg": "Hei Bai", "prismatic-bridge-wurbg": "Prismatic Bridge", "tom-bombadil-wubrg": "Tom Bombadil",
    "toph-naya": "Toph", "ulalek-wurbg": "Ulalek", "ur-dragon-wurbg": "Ur-Dragon", "nekusar-grixis": "Nekusar",
    "azula-grixis": "Azula", "edgar-markov-mardu": "Edgar Markov", "megatron-tyrant-mardu": "Megatron",
    "rat-king-verminister": "Rat King", "tam-the-possibility-wubrg": "Tam", "thranduil-sultai": "Thranduil",
    "wise-mothman-sultai": "Wise Mothman",
    "beorn-fierce": "Beorn", "captain-storm-izzet": "Captain Storm", "kutzil-selesnya": "Kutzil",
    "maralen-sultai": "Maralen", "vihaan-goldwaker-mardu": "Vihaan", "ms-bumbleflower-bant": "Ms. Bumbleflower",
}
assert len(DECKS) == 20

PORQUE = {
    "hei-bai-wurbg": "O deck estava no teto exato do Bracket 3 (3 de 3 GC). [Displacer Kitten] entrou hoje na lista e é o 4º GC; o 3 admite até 3. "
                     "Os outros 3 não mudaram e não há Permanent Fast Mana. Para seguir no 3 teria de sair 1 dos 4 GC (decisão sua; qualquer troca passa antes pela análise da Regra #4).",
    "prismatic-bridge-wurbg": "Estava no teto do 3 (3 de 3). [Mana Drain] entrou hoje (Resource Advantage) e é o 4º GC. No 4 ficam liberados os 5 combos de 2 cartas do Spellbook. "
                              "A [Ichormoon Gauntlet] é 1 carta de turno extra próprio (via planeswalker), o que o 3 aceitaria sozinho. Sinal a ler à mão, não decidido: "
                              "[Liliana, Dreadhorde General] (o −9 deixa 1 terreno por oponente; o Spellbook a marca como mass land denial, que o 4 também não admite; "
                              "lida como 'sinal' por ser ultimate único e não repetível).",
    "tom-bombadil-wubrg": "A contagem não mudou (3 GC); a regra sim: [Serra's Sanctum] é Permanent Fast Mana, e o Bracket 3 não admite nenhum. "
                          "O 4 admite até 3 PFM (o deck tem 1) e libera o combo de 2 cartas.",
    "toph-naya": "[Mox Opal] entrou hoje e barra o 3 por dois motivos: é o 4º GC e é Permanent Fast Mana (o 3 admite até 3 GC e nenhum PFM). "
                 "O 4 libera os combos de 2 cartas da lista.",
    "ulalek-wurbg": "Os 3 GC cabem no número do 3, mas [Ancient Tomb] é Permanent Fast Mana ({T}: Add {C}{C}) e o Bracket 3 não admite nenhum. Não há combo de 2 cartas.",
    "ur-dragon-wurbg": "Os 3 GC cabem no número do 3, mas [Ancient Tomb] é Permanent Fast Mana ({T}: Add {C}{C}) e o Bracket 3 não admite nenhum. "
                       "O 4 libera os 2 combos de 2 cartas da lista.",
    "nekusar-grixis": "O High-Power (4) admite até 6 GC e até 3 PFM; o Optimized antigo não tinha teto. Eram 8 GC e hoje entraram 3 do deck: [Gemstone Caverns], "
                      "[Mana Drain] e [Mox Opal] (PFM: 2, dentro do limite de 3). Mesmo sem as 3 entradas seriam 8, acima de 6; o 5 não tem limite.",
    "azula-grixis": "Sem GC e sem fast mana. O que a regra nova muda é o combo: [Narset's Reversal] + [Reiterate] (magecraft infinito) é combo de 2 cartas, e "
                    "os Brackets 1–3 o barram se for intencional (a cláusula 'antes do turno 6' acabou). Se não for peça do plano, o 2 fica.",
    "edgar-markov-mardu": "Em 2026-08-21 o Bracket caiu de 4 para 3 com base na cláusula 'combo de 2 peças antes do turno 6' + simulação; essa cláusula acabou. "
                          "São 4 combos de 2 cartas, todos de laço de vida/perda de vida, ligando [Vito, Thorn of the Dusk Rose], [Exquisite Blood], "
                          "[Bloodthirsty Conqueror] e [Enduring Tenacity]. 3 GC, nenhum PFM.",
    "megatron-tyrant-mardu": "Sem GC (o B2 veio do seu pedido de tirar os 3). Sobra o combo de 2 cartas [Blightsteel Colossus] + [Chandra's Ignition] (cada oponente perde o jogo), "
                             "que os Brackets 1–3 barram se for intencional.",
    "rat-king-verminister": "Sem GC. O Bracket 2 foi decidido por você em 2026-10-28 com os 2 combos de 2 cartas já na lista e registrados, e a chance de montar o principal cedo era baixa "
                            "([Marrow-Gnawer] + [Thornbite Staff]: 0,13% até o T6 no simulador); a regra nova deixou de aceitar probabilidade/turno como justificativa. "
                            "O outro combo é [Ayara, First of Locthwain] + [Plague of Vermin].",
    "tam-the-possibility-wubrg": "[Displacer Kitten] entrou hoje: é o 1º GC e leva o piso de 'nenhum' para 3 (o 3 declarado era estimativa, não decisão). "
                                 "[Teferi, Temporal Archmage] + [The Chain Veil] é combo de 2 cartas; [Ichormoon Gauntlet] é 1 carta de turno extra (o 3 aceita no máximo 1).",
    "thranduil-sultai": "1 GC. O combo de 2 cartas [Devoted Druid] + [Tyvar, the Pummeler] (mana verde infinita) é o que a regra nova põe em questão; "
                        "o declarado era '3, tendendo a 3.5-4'.",
    "wise-mothman-sultai": "1 GC. Dois combos de 2 cartas: [Bloodchief Ascension] + [Mindcrank] e [Altar of Dementia] + [The Great Henge]. "
                           "O 3 declarado veio 'pela tabela da skill, texto oficial não relido na época'.",
    "beorn-fierce": "1 GC ([Natural Order]), sem PFM, sem combo de 2 cartas, sem turno extra. [Lumra, Bellow of the Woods] (candidata a mass land denial por regex) foi lida à mão: "
                    "devolve só terrenos do próprio cemitério.",
    "captain-storm-izzet": "Sem GC, sem PFM, sem combo de 2 cartas, sem turno extra: o 2 continua.",
    "kutzil-selesnya": "2 GC ([Field of the Dead], [Teferi's Protection]), sem PFM e sem combo de 2 cartas: cabe no 3.",
    "maralen-sultai": "3 GC, sem PFM. O 4 declarado já admite os 9 combos de 2 cartas ([Umbral Mantle] e [Staff of Domination] com [Priest of Titania], "
                      "[Elvish Archdruid], [Marwyn, the Nurturer], [Circle of Dreams Druid]; [Bloom Tender] + [Staff of Domination]); cabe no High-Power (até 6 GC).",
    "vihaan-goldwaker-mardu": "2 GC ([Smothering Tithe], [Teferi's Protection]), sem PFM e sem combo de 2 cartas: cabe no 3.",
    "ms-bumbleflower-bant": "Nenhum Bracket declarado nos documentos do deck. 3 GC ([Cyclonic Rift], [Rhystic Study], [Smothering Tithe]), sem PFM: piso 3 antes e agora. "
                            "2 combos de 2 cartas ([Heliod, Sun-Crowned] + [Walking Ballista]; [Devoted Druid] + [Swift Reconfiguration]); se forem pretendidos, o piso vira 4.",
}
assert set(PORQUE) == set(DECKS)


def cartas_do_deck(r):
    s = set(r["gc_novo"]) | set(r["gc_antigo"]) | set(r["turno_extra_cartas"]) | set(r["fast_mana_gc"])
    for combo in r["combos_2_cartas"]:
        s.update(combo.split(" + "))
    return s


# cartas citadas na frase que nao vem desses campos: conferidas contra o texto de lista.md do deck
def cartas_na_lista(pasta):
    txt = open(os.path.join(RAIZ, pasta, "lista.md"), encoding="utf-8").read()
    return {m.group(2).split(" // ")[0].strip() for m in re.finditer(r"^(?:[-*]\s*)?(\d+)x?\s+(.+?)\s*$", txt, re.M)}


linhas = []
conta = {"MUDA": 0, "REVISAR": 0, "MANTEM": 0, "SEM": 0}
for k, nome in DECKS.items():
    r = rev[k]
    ver, d = r["veredito"], r["declarado"]
    assert d == (decl[k]["bracket"]), k
    gc_a, gc_n, adic, pfm = r["gc_antigo"], r["gc_novo"], r["adicoes_hoje_no_deck"], r["fast_mana_gc"]
    permitidas = cartas_do_deck(r) | cartas_na_lista(k)
    for c in re.findall(r"\[([^\]]+)\]", PORQUE[k]):
        assert c in permitidas, (k, c)
    if d is None:
        assert r["piso_duro_antigo"] is not None
        antes = f"sem Bracket declarado (piso por GC: {r['piso_duro_antigo']})"
    else:
        antes = f"{d} — {ANTIGO[d]}" + (" (estimativa, não decisão)" if k == "tam-the-possibility-wubrg" else "")
    piso_n = r["piso_duro_novo"]
    if ver.startswith("MUDA"):
        conta["MUDA"] += 1
        assert piso_n is not None and d is not None and piso_n > d
        agora = f"**{piso_n} — {NOVO[piso_n]}** (sobe de {d})"
        assert set(adic) | set(pfm), k
    elif ver.startswith("REVISAR"):
        conta["REVISAR"] += 1
        base = max(d, piso_n or 0)
        agora = f"{base} — {NOVO[base]} se o combo for incidental; **4 — High-Power** se for pretendido"
        assert r["combos_2_cartas"], k
    elif ver.startswith("MANTEM"):
        conta["MANTEM"] += 1
        assert piso_n is None or piso_n <= d
        agora = f"{d} — {NOVO[d]} (mesmo número)"
    else:
        conta["SEM"] += 1
        assert d is None and piso_n == 3 and len(gc_n) == 3 and not pfm
        agora = f"piso {piso_n} — {NOVO[piso_n]} (3 GC, nenhum PFM); 4 se os combos forem pretendidos"
    partes = []
    if gc_n or gc_a:
        marc = [f"{c} ✚" if c in adic else c for c in gc_n]
        partes.append(f"GC {len(gc_a)} → {len(gc_n)}: " + (", ".join(marc) if marc else "—"))
    if pfm: partes.append("**PFM:** " + ", ".join(pfm))
    if r["combos_2_cartas"] and ver.startswith(("REVISAR", "SEM")):
        partes.append("combos de 2 cartas: " + "; ".join(r["combos_2_cartas"]))
    if r["turno_extra_cartas"]: partes.append("turno extra próprio: " + ", ".join(r["turno_extra_cartas"]))
    porque = PORQUE[k].replace("[", "").replace("]", "")
    cel = "<br>".join(partes + [f"**Porquê:** {porque}"])
    linhas.append(f"| **{nome}** | {antes} | {agora} | {cel} |")

assert conta == {"MUDA": 7, "REVISAR": 7, "MANTEM": 5, "SEM": 1}, conta
assert len(linhas) == 20

cab = """# Brackets dos 20 decks (sem os 27 precons): como era × como fica com as regras de 2026-12-14

Gerado por `orquestracao/gera_tabela_antes_agora.py` a partir de `resumos/revisao_decks.json`, `resumos/lista_atual.json` e `dados/bracket_declarado.json` (nada de API nesta etapa).
Fonte das regras: Wizards of the Coast, *Commander Brackets Beta Update – December 14, 2026* (texto em `dados/`; resumo em `game-changers/LISTA-VIGENTE.md`).

- **Antes** = o Bracket DECLARADO nos documentos do deck, na escala antiga (1 Exhibition, 2 Core, 3 Upgraded, 4 Optimized, 5 cEDH).
- **Agora** = o Bracket MÍNIMO que os critérios duros exigem contra a lista oficial de 59 Game Changers (GC), na escala nova (1 Exhibition, 2 Battlecruiser, 3 Clash, 4 High-Power, 5 Unlimited). **Nenhum Bracket declarado foi alterado em arquivo nenhum e nenhuma carta foi trocada: quem decide é você.**
- Critérios duros: 0 GC → 1 ou 2; 1–3 GC e **nenhum** Permanent Fast Mana (PFM) → 3; 4–6 GC ou qualquer PFM → mínimo 4 (e no 4 no máximo 3 PFM); mais de 6 GC ou mais de 3 PFM → 5. Combo de 2 cartas **pretendido** barra os Brackets 1–3 (a cláusula "antes do turno 6" acabou); isso é intenção e o script não decide, por isso aparece como "se for pretendido".
- Não há correspondência 1 para 1 entre as escalas: os antigos 4 e 5 viraram o novo 5, e o novo 4 foi recortado da parte alta do antigo 3. ✚ = entrou na lista de GC em 2026-12-14. PFM = Permanent Fast Mana (categoria oficial).

| Deck | Antes (declarado, escala antiga) | Agora (mínimo pelos critérios duros) | Carta(s) responsável(is) e porquê |
|---|---|---|---|
"""
rod = """
## O que NÃO está verificado aqui (Regra #7)

- **Intenção** (combo de 2 cartas pretendido, turno extra pretendido, "a experiência que o deck cria") não é calculável por script; aparece como sinal, nunca como veredito.
- Os combos são os que o Commander Spellbook lista para a lista atual de cada deck em 2026-12-14 (nomes resolvidos antes, controles positivo e de corte feitos naquela rodada); **a API não foi rodada de novo para esta tabela**. A bandeira de Bracket do próprio Spellbook ainda usava a lista antiga de 53 GC nesse dia.
- Turno extra e mass land denial são triagem por regex no oráculo com leitura à mão só dos acertos (`dados/turno_extra_lido_a_mao.json`, `dados/mld_lido_a_mao.json`).
- Conferências feitas para esta tabela (2026-12-16): `revisa_decks.py` reexecutado reproduz `resumos/revisao_decks.md` byte a byte; a contagem de GC dos 20 decks foi refeita por um 2º caminho (nomes das linhas de `lista.md` × flag `game_changer` do `scryfall-cache/oracle-cache.json`, 59 cartas): 0 divergências em 20 decks; as 67 cartas citadas têm oráculo no cache.
- Os 27 precons ficam fora da tabela (pedido) e continuam em `resumos/revisao_decks.md` (nenhum tem Bracket declarado).
"""
saida = os.path.join(P, "resumos", "tabela_brackets_antes_agora.md")
open(saida, "w", encoding="utf-8").write(cab + "\n".join(linhas) + "\n" + rod)
print("ok", saida, conta)
