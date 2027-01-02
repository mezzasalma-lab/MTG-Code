# Backup versionado da skill `mtg-commander`

Cópia de segurança da skill **`mtg-commander`** (especialista em Commander/EDH, com as regras permanentes do usuário e o protocolo de avaliação de cartas/simuladores).
Criada em **2026-09-30**; atualizada em **2026-10-05** (Regra #10), em **2026-10-07** (ordem terreno × payoff de landfall) em **2026-10-22** (classes novas do Tam) em **2026-10-23** (gatilho de fase preso a `can_attack`) em **2026-11-05** (Tom #12) em **2026-11-11** (Mothman #3, terrenos de mana restrita, Tom #13) em **2026-11-12** (Exotic Orchard decidida e aplicada; Tom #13 entra na skill) em **2026-12-11** (Regra 22: hook que impõe a consulta às regras) e em **2026-12-14** (Regra 24: Game Changers e Brackets oficiais da Wizards, banlist corrigida). Regra de manutenção: Regra #9 do `CLAUDE.md` (raiz do repositório).

> **Este backup é a cópia durável.** A pasta viva da skill (`/root/.claude/skills/synced/<id>/mtg-commander/`) é sincronizada com a conta do usuário, mas
> **alterações feitas nela durante uma sessão não são gravadas na conta** e o próximo sync pode sobrescrevê-las. Para a skill da conta refletir a versão
> atualizada, é preciso reinstalá-la a partir daqui (abaixo).

## O que tem aqui

| caminho | o que é |
|---|---|
| `mtg-commander/SKILL.md` | a skill (frontmatter `name`/`description` + fluxo de trabalho, Scryfall, brackets, checklist de análise, tom) |
| `mtg-commander/references/archetypes.md`, `scryfall-api.md` | referências originais da skill (inalteradas) |
| `mtg-commander/references/commander-rules.md` | regras do formato; **a seção da banlist e as linhas de Bracket (ramp, combos, glossário) foram reescritas em 2026-12-14** (banlist agora gerada do Scryfall + desbanimentos oficiais) |
| `mtg-commander/references/game-changers-brackets.md` | **novo (2026-12-14):** lista VIGENTE de 59 Game Changers por cor e por categoria, os 5 Brackets novos, banlist vigente e método de aplicação (cópia idêntica de `game-changers/LISTA-VIGENTE.md`) |
| `mtg-commander/references/user-standing-rules.md` | **regras permanentes do usuário** (24 seções; cópia idêntica de `references/user-standing-rules.md` do repositório) |
| `mtg-commander/references/protocolo-de-avaliacao.md` | **novo:** protocolo de avaliação de cartas, simuladores, A/B e relatório (destilado das Regras #1–#10) e checklist de erros já cometidos |
| `mtg-commander/references/goldfish-sim-card-rules.md`, `pod-simulator-design.md` | lições de processo dos simuladores e design do motor de mesa (cópias idênticas de `references/` do repositório) |
| `mtg-commander/references/CLAUDE-repositorio.md` | texto integral das regras do repositório (cópia idêntica do `CLAUDE.md` da raiz, Regras #1–#10) |
| `mtg-commander.zip` | **pacote pronto para enviar à conta** (gerado do backup em 2026-10-05, já com a Regra #10; pasta `mtg-commander/` como raiz do zip) |
| `sincronizar-skill.sh` | mantém skill viva, backup e espelhos iguais (modos abaixo) |
| `SHA256SUMS` | hashes de todos os arquivos de `mtg-commander/` (`cd skills-backup && sha256sum -c SHA256SUMS`) |

## O que mudou nesta atualização (2026-09-30)

Estado anterior da skill (2026-09-26): `SKILL.md` + 3 referências. Agora:
- `SKILL.md`: passa a mandar ler as regras permanentes e o protocolo antes de responder; aponta o repositório `mezzasalma-lab/MTG-Code`, a regra de **citar sempre o caminho completo do arquivo com a
  pasta do deck** e o backup; o Modo A deixa de exigir perguntas que já têm resposta (o usuário odeia se repetir); o "Tom e abordagem" ganha as preferências aprendidas (português, veredito primeiro, sem
  elogios, traduzir números em linguagem comum, palavras proibidas sobre auditoria, arquivamento).
- Restauradas as referências que o repositório declarava como "cópia principal na skill" e que **não existiam** na pasta viva: `user-standing-rules.md` e `goldfish-sim-card-rules.md` (mais
  `pod-simulator-design.md`).
- Novos: `protocolo-de-avaliacao.md` e `CLAUDE-repositorio.md`.

## O que mudou na atualização de 2026-10-05 (Regra #10)

- `CLAUDE.md` (e o espelho `references/CLAUDE-repositorio.md`): **Regra #10** — classes de erro SISTÊMICAS do motor do simulador (mulligan, terreno virado primeiro, entrada de terreno contra o oráculo, fetch real,
  gatilho de "a land enters" em todo ponto de entrada, determinismo com `PYTHONHASHSEED`) são varridas por script em todo simulador novo ou alterado (`varredura-2026-10-05/scripts/`).
- `references/user-standing-rules.md`: nova seção 21 (espelha a Regra #10).
- `mtg-commander/references/protocolo-de-avaliacao.md`: nova §7 (varredura mecânica do motor) e 3 linhas no checklist de erros (agora §8).
- `mtg-commander/SKILL.md`: parágrafo "Simulador novo ou alterado" e uma linha em "Tom e abordagem".
- **Aviso (Regra #9):** a pasta viva da skill é sincronizada com a conta do usuário, mas alterações feitas nela durante uma sessão NÃO são gravadas na conta; este backup é a cópia durável e a skill da conta só reflete a mudança se for reinstalada a partir daqui.

## O que mudou na atualização de 2026-10-07 (ordem terreno × payoff de landfall)

- `CLAUDE.md` (e o espelho `references/CLAUDE-repositorio.md`): Regra #10 passa a listar `audit_landfall_ordem.py` (agora lê também a `lista.md` do deck e reconhece `main_phase(`; **0 candidatos**) e a classe "ordem terreno × payoff de landfall" com a
  chave `LANDFALL_PAYOFF_FIRST` nos 6 simuladores com payoff (Mothman, Toph, Beorn, Thranduil, Maralen, Prismatic Bridge) e o que NÃO cobre (magia que põe terreno em campo, terreno que volta ao campo).
- `references/user-standing-rules.md` §21, `references/goldfish-sim-card-rules.md` (nova seção "Payoff de landfall antes do terreno"), `mtg-commander/references/protocolo-de-avaliacao.md` §7 e `mtg-commander/SKILL.md`: mesma classe.
- A **pasta viva** da skill (`/root/.claude/skills/synced/<id>/mtg-commander/`) só tinha o `SKILL.md` (sem `references/`); foi **reposta inteira a partir deste backup** em 2026-10-07. Como sempre, isso **não grava nada na conta**: a skill da conta só reflete a mudança
  se `mtg-commander.zip` for enviado de novo (passo 2 abaixo, que só o usuário consegue fazer).

## O que mudou na atualização de 2026-10-20 (compra no 1º turno)

- `CLAUDE.md` (e o espelho `references/CLAUDE-repositorio.md`): Regra #10 passa a listar `audit_compra_t1.py` (por **execução**: a queda da biblioteca entre `turns=0` e `turns=1` ≥ 1 em toda partida; **20 de 20 COMPRA**) e a classe "compra do 1º turno" (Commander multijogador não pula; o Mothman era o único que pulava; chave `FIRST_TURN_SKIPS_DRAW`).
- `references/user-standing-rules.md` §21, `mtg-commander/references/protocolo-de-avaliacao.md` §7 e `mtg-commander/SKILL.md`: mesma classe. `mtg-commander.zip` e `SHA256SUMS` refeitos.
- **Cuidado ao rodar o script:** nesta sessão a pasta viva da skill (`/root/.claude/skills/synced/<id>/mtg-commander/`) só tinha um `SKILL.md` ANTIGO (sem `references/`, sem a Regra #10). `sincronizar-skill.sh --para-backup` teria **apagado** este backup e o substituído por essa cópia velha. Por isso a atualização foi feita **direto no backup** (edição dos arquivos + `sha256sum` + `--zip`), sem `--para-backup`. Antes de usar `--para-backup`, rode `--status` e confira que a skill viva é a mais nova; se não for, restaure primeiro a partir do backup (item 1 abaixo). Como sempre, nada disso é gravado na conta: a skill da conta só reflete a mudança se `mtg-commander.zip` for enviado de novo.

## O que mudou na atualização de 2026-10-22 (Tam: classes novas na Regra #10)

- `CLAUDE.md` (e o espelho `references/CLAUDE-repositorio.md`): Regra #10 passa a listar `audit_tam_terrenos.py` (as varreduras de terreno para o simulador do Tam; 0 falhas; `audit_compra_t1` reexecutado: 20 de 20 COMPRA), duas classes de erro novas (contador acumulado lido como flag: turnos extras da Ichormoon Gauntlet; **ordem de pagamento do mana**: Bloom Tender / Faeburrow Elder e unidade irmã de fonte já tocada), o aviso de que um script de varredura que não roda também é vácuo, e o que NÃO cobre (a ordem de pagamento nos outros simuladores com Bloom Tender; perfil de oponente calibrado só no Tam).
- `references/user-standing-rules.md` §21, `mtg-commander/references/protocolo-de-avaliacao.md` §7 e §8 (2 linhas novas no checklist de erros) e `mtg-commander/SKILL.md`: mesma classe. `mtg-commander.zip` e `SHA256SUMS` refeitos.
- **Como foi feito (Regra #9):** os espelhos (`CLAUDE.md`, `user-standing-rules.md`) foram copiados do repositório para cá; `protocolo-de-avaliacao.md`, `SKILL.md` e este README foram editados **direto no backup**. Eu **não** rodei `sincronizar-skill.sh --para-backup`: a pasta viva da skill nesta sessão é mais antiga que este backup e o comando a copiaria por cima dele. A pasta viva não foi atualizada nesta sessão e **nada foi gravado na skill da conta**; para a conta refletir, é preciso enviar `mtg-commander.zip` de novo (passo 2 abaixo, que só o usuário consegue fazer).

## O que mudou na atualização de 2026-10-23 (Beorn: gatilho de fase preso a `can_attack`)

- `CLAUDE.md` (e o espelho `references/CLAUDE-repositorio.md`): Regra #10 passa a listar `audit_inicio_de_combate.py` e a **terceira classe** de erro de motor (gatilho de fase nomeada preso a `can_attack`/doença de invocação: o gatilho da Beorn é "at the beginning of combat on your turn"), com o que NÃO cobre (outras fases; The Ozolith em 3 decks).
- `references/user-standing-rules.md` §21, `mtg-commander/references/protocolo-de-avaliacao.md` (§7 e uma linha nova no checklist de erros) e `mtg-commander/SKILL.md`: mesma classe. `mtg-commander.zip` e `SHA256SUMS` refeitos.
- **Como foi feito (Regra #9):** espelhos copiados do repositório; `protocolo-de-avaliacao.md`, `SKILL.md` e este README editados **direto no backup**; **não** rodei `sincronizar-skill.sh --para-backup` (a pasta viva da skill é mais antiga que o backup e o comando a copiaria por cima). A skill da conta **não** foi atualizada; só o usuário consegue reenviar `mtg-commander.zip`.

## O que mudou na atualização de 2026-10-28 (Rat King: Spellbook, rulings e classes novas na Regra #10)

- `CLAUDE.md` (e o espelho `references/CLAUDE-repositorio.md`): Regra #10 passa a listar `audit_etb_sem_efeito.py` (ETB/feitiço sem efeito e gatilho sem reação; controle positivo no Rat King), as classes (d)–(j) achadas no Rat King (tipo/cor conferido só nas cartas esquecendo as fichas, ETB fantasma, redução de custo abaixo da mana colorida e `pips_b=0` em magias, gatilho de conjuração 2×, fórmula "X" do ruling, custo "sacrifice" e `{T}` da própria fonte, sneak CR 702.190, combo do Spellbook que o simulador não executa), a lição de que **variante de A/B que não difere das outras é vácua**, e o que NÃO cobre (Spellbook: só 9 dos 47 decks têm registro; ETB fantasma nos outros 19 simuladores).
- `references/user-standing-rules.md` §21 e `mtg-commander/references/protocolo-de-avaliacao.md` (4 linhas novas no checklist de erros): mesma classe. `mtg-commander.zip` e `SHA256SUMS` refeitos.
- **Como foi feito (Regra #9):** espelhos copiados do repositório; `protocolo-de-avaliacao.md` e este README editados **direto no backup**; **não** rodei `sincronizar-skill.sh --para-backup` (a pasta viva da skill é mais antiga que o backup e o comando a copiaria por cima). A skill da conta **não** foi atualizada; só o usuário consegue reenviar `mtg-commander.zip`.

## O que mudou na atualização de 2026-10-28 (Rat King, rodada 4: Fell Mire, Black Market Connections, ensaio do terreno virado; Spellbook em todos os decks)

- `CLAUDE.md` (e o espelho `references/CLAUDE-repositorio.md`): Regra #10 ganha a classe (k) (**ensaio a seco que mede só o que sai da mão ignora o comandante**: Rat King, comandante até T2 87,2% → 97,9%; 13 simuladores com a mesma função, não medidos) e troca a frase sobre o Spellbook (rodado nos 46 decks em 2026-10-28; falta conferir se cada simulador executa os combos).
- `references/user-standing-rules.md` §21 (novo bullet do Rat King de 2026-10-28) e `mtg-commander/references/protocolo-de-avaliacao.md` (§7 e 4 linhas novas no checklist de erros) e `mtg-commander/SKILL.md`: mesma classe. `mtg-commander.zip` e `SHA256SUMS` refeitos.
- **Como foi feito (Regra #9):** espelhos copiados do repositório; `protocolo-de-avaliacao.md` e este README editados **direto no backup**; **não** rodei `sincronizar-skill.sh --para-backup` (a pasta viva da skill é mais antiga que o backup e o comando a copiaria por cima). A skill da conta **não** foi atualizada; só o usuário consegue reenviar `mtg-commander.zip`.

**Acréscimo do mesmo dia (rodada 5 do Rat King e goldfish #6 da Tam):** `references/user-standing-rules.md` §21 ganha mais um bullet (wipes no próprio campo, limite de perda líquida como política minha, gravar a saída de cada teste antes da verificação completa, pergunta aberta × confirmada no goldfish manual) e `mtg-commander/references/protocolo-de-avaliacao.md` §8, três linhas novas no checklist de erros. `CLAUDE.md` não mudou nesta rodada. Mesmo procedimento da Regra #9 (espelhos copiados do repositório, protocolo e README editados direto no backup, `--para-backup` não rodado); `mtg-commander.zip` e `SHA256SUMS` refeitos. A skill da conta **não** foi atualizada; só o usuário consegue reenviar `mtg-commander.zip`.

## O que mudou na atualização de 2026-10-29 (revisão de código do PR #1: turno extra do Tam #6)

- `references/user-standing-rules.md` §21 ganha o item (d) no bullet do Rat King/Tam #6 (**resposta do usuário que afirma o que ele NÃO fez se confere contra o bruto**: o turno extra do Oko foi jogado à mão e eu li o contrário) e um bullet novo da rodada 6 do Rat King (revisão de código: apontamento de revisor é hipótese; medir a correção; correção latente; `det_check.sh` de dentro da pasta dos scripts). `CLAUDE.md` (e o espelho `references/CLAUDE-repositorio.md`) ganha, na Regra #10, as classes (l) métrica líquida no ensaio a seco, (m) duas funções da mesma política com definições diferentes de "terreno" e (n) gatilho compartilhado fora de um ponto de morte, mais o exemplo do `det_check.sh` vácuo. `mtg-commander/references/protocolo-de-avaliacao.md` §8 ganha 3 linhas no checklist de erros. `goldfish-sim-card-rules.md` e `pod-simulator-design.md` não mudaram. `mtg-commander.zip` e `SHA256SUMS` refeitos.
- **Como foi feito (Regra #9):** `user-standing-rules.md` copiado do repositório; `protocolo-de-avaliacao.md` e este README editados **direto no backup**; **não** rodei `sincronizar-skill.sh --para-backup` (a pasta viva da skill é mais antiga que o backup e o comando a copiaria por cima). A skill da conta **não** foi atualizada; só o usuário consegue reenviar `mtg-commander.zip`.

## O que mudou na atualização de 2026-11-04 (confirmação do usuário no Tam #6)

- `references/user-standing-rules.md` §21, item (d) do bullet do Rat King/Tam #6: acrescenta que o usuário **confirmou em 2026-11-04** (*"No TAM #6 sim, foi jogado na mão sem mudar o turno"*) o que o bruto mostrava, e que a leitura errada era a minha. Só esse espelho mudou; `mtg-commander.zip` e `SHA256SUMS` refeitos.
- **Como foi feito (Regra #9):** espelho copiado do repositório; este README editado **direto no backup**; **não** rodei `sincronizar-skill.sh --para-backup`. A skill da conta **não** foi atualizada; só o usuário consegue reenviar `mtg-commander.zip`.

## O que mudou na atualização de 2026-11-05 (Tom Bombadil, goldfish manual #12)

- `references/user-standing-rules.md` §21: bullet novo (ficha que some não aparece no log e o `opponentsCards` sub-registra as fichas do oponente; consultar o `rules-cache` antes de baixar a CR; o engano "marcador de saber é gatilho de upkeep" voltou; tirar marcador no capítulo final só com efeito instantâneo; `commandTax` do log é contador manual; lembrete do gerador de interação; palpite de intenção se pergunta) e `mtg-commander/references/protocolo-de-avaliacao.md` §8 (4 linhas novas no checklist de erros). `mtg-commander.zip` e `SHA256SUMS` refeitos.
- **Como foi feito (Regra #9):** espelho copiado do repositório; `protocolo-de-avaliacao.md` e este README editados **direto no backup**; **não** rodei `sincronizar-skill.sh --para-backup` (a pasta viva da skill é mais antiga que o backup e o comando a copiaria por cima). A skill da conta **não** foi atualizada; só o usuário consegue reenviar `mtg-commander.zip`.

## O que mudou na atualização de 2026-11-11 (Mothman #3, Plaza of Heroes e demais terrenos, Tom #13)

- `CLAUDE.md` (e o espelho `references/CLAUDE-repositorio.md`): Regra #10 ganha as classes **(o)** escolha do terreno ignora o comandante (Plaza of Heroes; Mothman, Tam e Prismatic Bridge medidos), **(p)** mana contada em dobro / terreno fora da regra do `{T}` (Oakhollow Village do Bumbleflower) e **(q)** mana restrita achatada para 1 genérica (Eldrazi Temple/Shrine do Ulalek), mais o **escopo declarado** da revisão dos terrenos (o que NÃO foi lido).
- `references/user-standing-rules.md` §21: bullet novo (Mothman #3 e o pedido *"revisar e corrigir o Plaza e demais terrenos em todos os simuladores"*; Exotic Orchard com convenção inconsistente, decisão do usuário).
- `mtg-commander/references/protocolo-de-avaliacao.md`: 5 linhas novas no checklist de erros (§8).
- **2ª parte (mesmo dia):** as 5 validações fecharam (Mothman, Tam, Prismatic Bridge, Bumbleflower, Ulalek: regressão 20.000 × 2, bit-identidade 40.000/40.000 e determinismo sem divergência em todas) e os números finais entraram no `CLAUDE.md` e em `user-standing-rules.md` §21; `protocolo-de-avaliacao.md` ganhou a 6ª linha (invariante genérico que dispara com a chave desligada). **O Tom #13 NÃO está na skill** (só no repositório).
- **Como foi feito (Regra #9):** espelhos copiados do repositório direto para o backup; **não** rodei `sincronizar-skill.sh --para-backup` (a pasta viva da skill é MAIS ANTIGA que o backup: só tem `SKILL.md`, sem `references/`, e o comando a copiaria por cima do backup). `SHA256SUMS` e `mtg-commander.zip` refeitos do backup. **A skill da conta NÃO foi atualizada**; só o usuário consegue reenviar o zip.

## O que mudou na atualização de 2026-11-12 (Exotic Orchard decidida e aplicada; Tom #13 entra na skill)

- `CLAUDE.md` (e o espelho `references/CLAUDE-repositorio.md`): Regra #10, trecho da revisão dos terrenos: a **Exotic Orchard saiu de "pendente de decisão" para "DECIDIDA e CORRIGIDA"** (proxy = qualquer cor da identidade do comandante, chave `EXOTIC_ORCHARD_PROXY`; aplicada e validada em Azula, Bumbleflower, Tom e Ur-Dragon, com os números de cada um e bit-identidade 40.000/40.000 e 0 divergências nos 4), o **estado final dos 12 simuladores que têm a carta** (a lista antiga estava errada: citava o Edgar, que não tem a carta, e omitia o Vihaan) e a lição de método (o grupo "sem a mudança" da bit-identidade tem de cobrir TODO ponto de leitura; o texto gerado por script também se confere).
- `references/user-standing-rules.md` §21: o trecho da Exotic Orchard do bullet de 2026-11-11 foi reescrito com a decisão, e há um **bullet novo do Tom #13** (0 violações provadas pelo log; 2 fichas esquecidas confirmadas; a Boon dispara no capítulo final que DISPARA, não na Saga sacrificada; Goldberry tirando o marcador só vale com o capítulo III na pilha, CR 714.4/117.5/704.3, e a resposta do usuário não esclareceu a ordem; rulings lidas antes; a CR veio do `rules-cache`, nada foi baixado).
- `mtg-commander/references/protocolo-de-avaliacao.md`: 3 linhas novas no checklist de erros (§8): critério de bit-identidade por um só ponto de leitura, texto gerado por script sem ler, lista de simuladores citada de memória.
- **Como foi feito (Regra #9):** espelhos copiados do repositório direto para o backup (`cmp` igual nos 4); `protocolo-de-avaliacao.md` e este README editados **direto no backup**; **não** rodei `sincronizar-skill.sh --para-backup` (a pasta viva da skill é MAIS ANTIGA que o backup e o comando a copiaria por cima). `SHA256SUMS` e `mtg-commander.zip` refeitos do backup. **A skill da conta NÃO foi atualizada**; só o usuário consegue reenviar `mtg-commander.zip` (Customize → Skills → Upload a skill).

## O que mudou na atualização de 2026-12-11 (Regra 22: hook que impõe a consulta às regras)

- `references/user-standing-rules.md`: **seção 22 nova** (a consulta às regras passa a ser imposta por hook do Claude Code em `.claude/hooks/` do repositório; quando o hook negar, ler inteiro e repetir, nunca contornar; o hook garante consulta, não aplicação). Pedido do usuário, ao analisar o goldfish manual #7 da Tam: *"Quero o hook que obrigue a consultar as regras sempre sim!"*.
- `mtg-commander/references/protocolo-de-avaliacao.md` (§8): 1 linha nova no checklist de erros (analisei o log antes de ler as regras e dei o Undergrowth Stadium como terreno que entra virado).
- **O hook em si NÃO está neste backup**: ele mora em `.claude/settings.json` e `.claude/hooks/` do repositório (versionados por exceção no `.gitignore`; texto, custo, limites e testes em `.claude/hooks/LEIAME.md` e `TESTES-SAIDA.txt`). A skill só carrega a regra; reinstalar a skill não instala o hook.
- **Como foi feito (Regra #9):** `user-standing-rules.md` copiado do repositório direto para o backup (`cmp` igual); `protocolo-de-avaliacao.md` e este README editados **direto no backup**; **não** rodei `sincronizar-skill.sh --para-backup`: `--status` mostrou a pasta viva da skill MAIS ANTIGA que o backup (sincronizada em 2026-12-06; faltavam as 4 linhas do protocolo de 2026-11-12 e o `CLAUDE-repositorio.md` tinha 52.393 bytes contra 56.229 do repositório) e o comando a teria copiado por cima do backup. Rodei `--para-skill` (os 4 espelhos) e copiei o `protocolo-de-avaliacao.md` do backup para a pasta viva; o `SKILL.md` vivo só difere do backup na formatação do YAML da `description` (aspas numa linha contra `>` dobrado) e não foi tocado. `SHA256SUMS` (9 de 9 conferem) e `mtg-commander.zip` refeitos do backup. **A skill da conta NÃO foi atualizada** (alterações na pasta viva não são gravadas na conta e o próximo sync pode sobrescrevê-las); só o usuário consegue reenviar `mtg-commander.zip`.

## O que mudou na atualização de 2026-12-14 (Regra 24: Game Changers e Brackets oficiais)

- **Pedido do usuário:** *"Houve uma mudança oficial na lista de Game Changers na data de hoje em relação ao Commander. Procura essa lista atualizada no site da Wizards e atualiza na sua skill aí e nos bancos de dados todos, e precisa que se revise todos os decks para garantir que eles continuam nas mesmas categorias."*
- `mtg-commander/references/game-changers-brackets.md`: **arquivo novo**, gerado de `game-changers/LISTA-VIGENTE.md` (Game Changers 53 → 59; Brackets Exhibition, Battlecruiser, Clash, High-Power, Unlimited; banlist vigente de 81 cartas).
- `mtg-commander/SKILL.md`: a tabela "Sistema de Brackets (2025)" (que dava Mana Crypt e Dockside Extortionist, hoje banidas, como exemplo de Bracket 4) foi substituída pelo sistema oficial novo; o Modo A pergunta "1-5"; a lista de leituras obrigatórias ganhou o arquivo novo; a linha da banlist aponta para a banlist vigente.
- `mtg-commander/references/commander-rules.md`: **a banlist digitada à mão estava errada** (13 dos 47 nomes não são banidos: Gaea's Cradle, Serra's Sanctum, Biorhythm, Coalition Victory, Panoptic Mirror, Gifts Ungiven, Braids, Sylvan Primordial...; 47 cartas banidas faltavam: Mana Crypt, Dockside Extortionist, Jeweled Lotus, Nadu...). Passou a ser gerada de `game-changers/lista-vigente.json` (Scryfall `banned:commander` menos Griselbrand e Sylvan Primordial, desbanidas em 2026-12-14); Passo 4 (ramp por Bracket), Passo 7 (combos por Bracket) e glossário atualizados.
- `references/user-standing-rules.md`: **seção 24 nova** e nota de atualização na seção 7 (a cláusula "antes do turno 6" acabou; a probabilidade de montar o combo deixou de decidir o Bracket 1–3). `CLAUDE.md`: item 5 no adendo da Regra #4.
- **Como foi feito (Regra #9):** `SKILL.md`, `commander-rules.md` e `game-changers-brackets.md` editados por `game-changers/2026-12-14-atualizacao-oficial/orquestracao/atualiza_skill.py` aplicado nas DUAS cópias (pasta viva e backup; `cmp` igual nos 2 arquivos de `references/`; corpo do `SKILL.md` igual, só o frontmatter da `description` difere como antes); os 4 espelhos pelo `--para-skill` + cópia ao backup; **não** rodei `--para-backup`. `SHA256SUMS` (conferem) e `mtg-commander.zip` refeitos do backup. **A skill da conta NÃO foi atualizada** (alterações na pasta viva não são gravadas na conta e o próximo sync pode sobrescrevê-las); só o usuário consegue reenviar `mtg-commander.zip`.

## O que mudou na atualização de 2026-12-16 (classe (s) de motor, achada no Toph ao medir o substituto do Mox Opal)

- **Pedido do usuário:** *"Me ajude a achar um substituto pra Mana Drain na Prismatic Bridge, e pra Mox opal no Toph"* (e, na mesma rodada, o substituto do Ancient Tomb no Ur-Dragon). Nenhuma carta foi trocada e nenhum Bracket mudou.
- `CLAUDE.md` (espelho `references/CLAUDE-repositorio.md`): **Regra #10, classe (s)** nova: a carta que está sendo conjurada sai da mão DEPOIS do pagamento (CR 601.2a/601.2h); chave `CAST_LEAVES_ZONE_BEFORE_PAY` no Toph; **escopo declarado: só o Toph corrigido**, triagem estática marca 23 funções em 15 arquivos de outros simuladores e não varre 4 (nada executado nem corrigido).
- `references/user-standing-rules.md`: bullet novo na seção 21 (classe (s), o proxy da Fellwar Stone como extensão minha por analogia com a Exotic Orchard e a reincidência da Regra #3 nos rulings das candidatas).
- `varredura-2026-10-05/scripts/audit_cast_remove_depois_do_pay.py` (script novo, com controle positivo) e saída em `varredura-2026-10-05/resumos/audit_cast_remove_depois_do_pay_2026-12-16.txt`.
- **Como foi feito (Regra #9):** `--para-skill` (os 4 espelhos já estavam iguais na skill viva) e cópia dos 4 espelhos para `skills-backup/mtg-commander/references/`; `--para-backup` **não** foi rodado (a skill viva tem `SKILL.md` diferente do backup: não toquei). `SHA256SUMS` regenerado. **Alterações na skill viva NÃO são gravadas na conta do usuário e o próximo sync pode sobrescrevê-las: o backup do GitHub é a cópia durável.**

## O que mudou na atualização de 2026-12-17 (classe (t) de motor, achada no Hei Bai ao medir qual Game Changer cortar)

- **Pedido do usuário:** *"Qual GC eu tiro do Hei Bai e pelo que eu troco?"*. Nenhuma carta foi trocada e nenhum Bracket mudou.
- `CLAUDE.md` (espelho `references/CLAUDE-repositorio.md`): **Regra #10, classe (t)** nova: ficha tratada como carta numa zona que não é o campo (CR 111.7/111.8; chave `TOKEN_CEASES_TO_EXIST`; `KeyError: 'Shrine Token'`), mais as outras 6 chaves de motor da rodada (blink de ficha, janelas do Seedborn Muse, política de proteção no modo de resiliência, constelação em todo ponto de entrada, redução de `{1}` só no genérico, Shrine Token não lendária); **escopo declarado: só o Hei Bai corrigido, os outros 19 simuladores não foram examinados**.
- `references/user-standing-rules.md`: bullet novo na seção 21 (as 7 chaves, o limite do simulador no corte da Teferi's Protection, o artefato de convenção do corte da Aura Shards, a recomendação com confiança moderada).
- **Como foi feito (Regra #9):** `--para-skill` e cópia dos 4 espelhos para `skills-backup/mtg-commander/references/`; `--para-backup` **não** foi rodado (a skill viva tem `SKILL.md` diferente do backup: não toquei). `SHA256SUMS` regenerado e `mtg-commander.zip` refeito. **Alterações na skill viva NÃO são gravadas na conta do usuário e o próximo sync pode sobrescrevê-las: o backup do GitHub é a cópia durável.**

## O que mudou na atualização de 2026-12-17, 2ª (classe (u) de motor, achada no Hei Bai ao medir o Daydream no lugar da Teferi's Protection; Tam com a Theorist's Sanctum)

- **Pedidos do usuário:** *"E O QUE VC ACHA DE TROCAR TEFERI'S PROTECTION POR DAYDREAM?"* / *"sim, continua a avaliação do Daydream"* e *"E a adição de Theorist's Sanctum ao deck da Tam?"*. Nenhuma carta foi trocada e nenhum Bracket mudou.
- `CLAUDE.md` (espelho `references/CLAUDE-repositorio.md`): **Regra #10, classe (u)** nova: gatilho de entrada ligado só em alguns pontos de entrada (o ETB do Hei Bai, que busca Shrine, não disparava na reentrada por blink; CR 603.6a e 400.7; chave `COMMANDER_ETB_ON_BLINK`, mais 5 chaves de regra e 2 políticas minhas). **Escopo declarado: só o Hei Bai foi lido para (u); os outros 19 simuladores não.**
- `references/user-standing-rules.md`: bullet novo na seção 21 (Daydream: ganho robusto no simulador, valor vem do blink do comandante; o valor da Teferi's muda de sinal com a política de mana de proteção, que é minha; Tam/Sanctum: não é upgrade; **veredito da Sanctum provisório (N=2.000), a validação final do Tam ainda rodava**).
- **Como foi feito (Regra #9):** `--para-skill` e cópia dos 4 espelhos para `skills-backup/mtg-commander/references/`; `--para-backup` **não** foi rodado (a skill viva tem `SKILL.md` diferente do backup: só o formato YAML da `description`, não toquei). `SHA256SUMS` regenerado e `mtg-commander.zip` refeito. **Alterações na skill viva NÃO são gravadas na conta do usuário e o próximo sync pode sobrescrevê-las: o backup do GitHub é a cópia durável.** Se o veredito da Sanctum mudar com o N=10.000, este espelho é atualizado de novo.

## O que mudou na atualização de 2026-12-18 (Tam/Theorist's Sanctum fechada com N = 10.000; lição de método sobre N pequeno e asteriscos)

- **Pedido do usuário (2026-12-17):** *"E a adição de Theorist's Sanctum ao deck da Tam?"*; retomada em 2026-12-18 (*"Atingi meu limite de uso enquanto você trabalhava, mas ele já foi reiniciado. Por favor, continue de onde parou."*). Nenhuma carta foi trocada e nenhum Bracket mudou.
- `references/user-standing-rules.md`: o bullet da seção 21 foi **reescrito com o veredito final** (N = 10.000 padrão e resiliência, N = 2.000 também no `playtester`): a Sanctum não melhora a lista em nenhum dos 8 slots; custo por magnitude no comandante até o T2; **o veredito provisório de N = 2.000 ("neutra no Baxter e na Exotic Orchard") foi corrigido**; sem controle de terreno comum no 37º slot; Karn's Bastion não modelada; Spellbook não informativo.
- `references/goldfish-sim-card-rules.md`: entrada nova **"A/B de uma troca candidata: veredito provisório de N pequeno se corrige com N maior, e a contagem de asteriscos não ordena os slots"** (ordenar por magnitude nos indicadores-chave; o "slot mais barato" precisa de controle do mesmo slot com peça genérica; texto de carta ≈ 0 se mede por sensibilidade).
- `CLAUDE.md`: **sem alteração** (a rodada não achou classe nova de motor).
- **Como foi feito (Regra #9):** `--para-skill` e cópia dos 4 espelhos para `skills-backup/mtg-commander/references/`; `--para-backup` **não** foi rodado (a skill viva tem `SKILL.md` diferente do backup: só o formato YAML da `description`, não toquei). `SHA256SUMS` regenerado e `mtg-commander.zip` refeito. **Alterações na skill viva NÃO são gravadas na conta do usuário e o próximo sync pode sobrescrevê-las: o backup do GitHub é a cópia durável.**

## O que mudou na atualização de 2026-12-21 (Tam / mais uma fonte de Empower Jace: lição de método sobre calibrar a métrica)

- **Pedido do usuário:** *"Acho que mais uma forma de Empower Jace Vale a pena no deck, não?"* (sem carta nem slot). Nenhuma carta foi trocada e nenhum Bracket mudou.
- `references/goldfish-sim-card-rules.md`: entrada nova **"A/B de 'mais uma carta de X': calibrar a métrica com as cartas de X que JÁ estão na lista, antes de ler o número da carta nova"** (8 das 10 fontes de Empower Jace que o usuário já joga dão soma negativa contra o corpo inerte: a métrica `soma` mede tempo, não o valor do motor; veredito "o simulador não mostra ganho", nunca "a carta não vale a pena"; corpo inerte nos slots de corte também é positivo; métrica escolhida depois de ver o resultado é descrição, não teste; candidatas, slots e finalistas escolhidos por mim se declaram).
- `references/user-standing-rules.md` (§21): **bullet novo da rodada fechada em 2026-12-21** (veredito "o simulador não mostra ganho", calibração com as 10 fontes atuais, Spellbook com as 12 variantes do Avatar, defeitos de texto corrigidos no meio do caminho, validação do simulador e escopo declarado); `CLAUDE.md`: **sem alteração** (a rodada não achou classe nova de motor).
- **Como foi feito (Regra #9):** a pasta viva da skill (`/root/.claude/skills/synced/<id>/mtg-commander/`) **não existe neste contêiner** (o `sincronizar-skill.sh` responde "skill viva não encontrada"; a pasta `synced/<id>/` tem só as skills do aplicativo), então **não rodei `--para-skill` nem `--para-backup`**: copiei `references/goldfish-sim-card-rules.md` direto para `skills-backup/mtg-commander/references/`, regenerei `SHA256SUMS` e refiz `mtg-commander.zip`. Os outros 3 espelhos já estavam idênticos ao repositório (`cmp`); na etapa de fechamento copiei também `references/user-standing-rules.md` da mesma forma (`cmp` conferido: os 4 espelhos idênticos ao repositório depois da cópia). **A skill viva e a skill da conta NÃO foram atualizadas**: o backup do GitHub é a cópia durável; só o usuário consegue reenviar `mtg-commander.zip` à conta.

## O que mudou na atualização de 2026-12-27 (Tam / Avatar of Burgeoning Echoes)

- `references/user-standing-rules.md` (§21): **bullet novo da rodada fechada em 2026-12-27** (pedido *"Avalie a adição de um avatar of burgeoning echoes no deck da tam."*: veredito "o simulador não mostra ganho nem perda material" nos 8 slots medidos, 8 slots e métrica escolha minha, `[−10]` resolve em 1,1 a 1,8% das partidas, Spellbook 0 combos que somem ou aparecem, simulador não alterado, e o limite de que o simulador nunca pisca terreno de propósito para disparar o landfall). Nenhuma outra referência mudou (`CLAUDE.md`, `goldfish-sim-card-rules.md` e `pod-simulator-design.md` já estavam iguais).
- **Como foi feito (Regra #9):** o espelho do repositório foi copiado para `skills-backup/mtg-commander/references/` e conferido por `cmp` (4 espelhos iguais); `SHA256SUMS` e `mtg-commander.zip` regenerados. **A cópia viva da skill e a skill da conta do usuário NÃO foram atualizadas por esta rodada**: o backup do GitHub é a cópia durável.

## Como restaurar / reinstalar

1. **Claude Code (pasta de skills):** copie `skills-backup/mtg-commander/` inteira para `~/.claude/skills/mtg-commander/`.
2. **Skill da conta (app, claude.ai):** pré-requisito: Configurações → Capacidades → "Code execution and file creation" ligado. Depois: **Customize → Skills → "+" → "+ Create skill" → "Upload a skill"** e escolher
   `skills-backup/mtg-commander.zip`. O zip já está pronto (pasta `mtg-commander/` como raiz do zip, com `SKILL.md` dentro, como o app exige; `bash skills-backup/sincronizar-skill.sh --zip` o refaz a partir do backup).
   A documentação oficial não diz o que acontece ao enviar uma skill com o mesmo nome de uma que já existe: o jeito seguro é **excluir (ou desativar) a `mtg-commander` antiga antes de enviar** e conferir na lista.
   **Isso só o usuário consegue fazer: nenhuma ferramenta da sessão grava skills na conta.** Fontes: <https://support.claude.com/en/articles/12512198-how-to-create-custom-skills>,
   <https://support.claude.com/en/articles/12512180-use-skills-in-claude> e <https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview> (o texto desses artigos varia entre "Settings > Features" e "Customize > Skills").
3. Conferir: `cd skills-backup && sha256sum -c SHA256SUMS`.

## Como manter (script)

```
bash skills-backup/sincronizar-skill.sh --status        # o que difere (não altera nada)
bash skills-backup/sincronizar-skill.sh --para-skill    # repositório -> skill viva (só os espelhos)
bash skills-backup/sincronizar-skill.sh --para-backup   # skill viva -> skills-backup/ + SHA256SUMS
bash skills-backup/sincronizar-skill.sh --zip           # backup -> skills-backup/mtg-commander.zip (pacote pra enviar à conta)
```

Fluxo: alterou `CLAUDE.md` ou um espelho em `references/` → `--para-skill` → `--para-backup` → commitar tudo junto. Alterou a skill → `--para-backup` → commitar.
As cópias **não podem divergir** (`--status` mostra "igual" nas cinco linhas).
