# Auditoria — Rat King, Verminister (Mono-Preto)

Auditoria feita via skill `mtg-commander`, dados em tempo real do Scryfall, usando o sistema oficial de Brackets/Game Changers corrigido.
Data: 2026-08-20

---

## 1. Validação formal

| Check | Resultado |
|---|---|
| Total de cartas | ✅ **100** (99 + comandante) — completo desde 2026-08-31, ver seção 13 |
| Singleton | ✅ respeitado — **Rat Colony (24 cópias)** é a exceção oficial, a própria carta diz "A deck can have any number of cards named Rat Colony" |
| Identidade de cor (mono-B) | ✅ nenhuma violação |
| Cartas banidas em Commander | ✅ nenhuma |
| Erros de grafia | 1 encontrado e corrigido (ver nota abaixo) |

**Comandante:** Rat King, Verminister — `{1}{B}` — Legendary Creature Rat Avatar.
Cria um Rat token e ganha um contador +1/+1 no fim do turno se um permanente seu saiu do campo de batalha nesse turno; pode sacrificar 3 Rats pra reanimar uma criatura E todas as cópias dela do cemitério.

---

## 2. Correção — Emeritus of Woe e Demonic Tutor são a MESMA carta

Eu errei isso na primeira versão desta auditoria. Concluí que `Emeritus of Woe` e `Demonic Tutor` eram duas cartas físicas distintas — mas você corrigiu: **"Demonic Tutor" aqui não é uma carta jogável separada, é o efeito de cópia do Emeritus of Woe via a habilidade "prepared"**.

Texto real da carta (conferido no Scryfall):
> **Emeritus of Woe** — Creature Vampire Warlock `{3}{B}` — "This creature enters prepared. (While it's prepared, you may cast a copy of its spell.)" / "At the beginning of your end step, if two or more creatures died this turn, this creature becomes prepared."
> **Demonic Tutor** (verso) — Sorcery `{1}{B}` — "Search your library for a card, put that card into your hand, then shuffle."

Ou seja: você não tem duas cartas na mão pra jogar — tem UM Emeritus of Woe em campo, que, quando "prepared" (2+ criaturas morreram no seu turno), permite conjurar uma CÓPIA do lado Demonic Tutor. É um efeito condicional acessório de uma única carta, não um tutor irrestrito adicional na lista.

**Correção aplicada:** removi a linha duplicada "Demonic Tutor" do `lista.md`. Isso deixa a lista em **99/100** — você optou por completar depois. Quando tiver a carta 100, é só me passar que eu atualizo lista, curva e o resto da auditoria.

---

## 3. Base de mana

- **Terrenos: 35** — levemente abaixo do ideal (36-38), mas compensado por um pacote de ramp mono-preto de altíssima qualidade (ver seção 5).
- **Cabal Coffers + Urborg, Tomb of Yawgmoth + Crypt Ghast** — o combo clássico mono-preto de "swamps geram mais mana". Com 24 Swamp básicos + Urborg transformando todo terreno em Swamp, Cabal Coffers pode gerar uma quantidade de mana absurda no mid/late game, e Crypt Ghast dobra a produção de todo Swamp que você tap.
- **Nykthos, Shrine to Nyx** — bom encaixe, o deck tem bastante pip preto pesado (Ayara `{B}{B}{B}`, Kindred Dominance `{5}{B}{B}`, vários `{B}{B}`).
- Mono-cor, então fixação não é problema — os terrenos não-básicos aqui são todos utilidade (Castle Locthwain draw, Crypt of Agadeem, Swarmyard proteção, Bojuka Bog graveyard hate, Three Tree City, Big Apple 3 a.m.).

---

## 4. Curva de mana

CMC médio (sem terrenos, sem comandante): **2.76** — dentro do ideal, puxado pra baixo pelas 24 cópias de Rat Colony em CMC 2.

| CMC | Destaques |
|---|---|
| 1 | Sol Ring, Skullclamp, Dark Ritual, Reanimate, Culling the Weak |
| 2 | Rat Colony x24, Deadly Dispute, Priest of Forgotten Gods |
| 3 | Lord Skitter, Karumonix, Ayara, Ninja Teen |
| 4 | Ashcoat, Species Specialist, Crypt Ghast, Deadly Rollick |
| 5 | Marrow-Gnawer, Gray Merchant, Syr Konrad, Thrumming Stone |
| 6-7 | Ratcatcher, Kindred Dominance, Plague of Vermin |

Curva agressiva e baixa — as 24 Rat Colony sozinhas garantem jogadas de 2 manas em praticamente qualquer mão.

---

## 5. Ramp — sólido e mono-preto de verdade

Sol Ring, Jet Medallion, Bontu's Monument (redução de custo pra criaturas pretas), Dark Ritual, Culling the Weak (ambos burst mana), Crypt Ghast, Cabal Coffers, Nykthos Shrine to Nyx.

Sem os mana dorks verdes clássicos (óbvio, mono-preto), mas o pacote Crypt Ghast/Cabal Coffers/Urborg é um dos ramps de mono-preto mais eficientes que existem no formato.

---

## 6. Card draw — 🟢 excelente, com Skullclamp fazendo o trabalho pesado

- **Skullclamp** — com Lord Skitter, Marrow-Gnawer, Piper of the Swarm e Plague of Vermin todos fazendo tokens de Rat 1/1, equipar Skullclamp num token e deixá-lo morrer (+1/-1 = 2/0) compra 2 cartas por token. Esse deck faz MUITOS tokens — Skullclamp aqui é um motor de draw quase sem fim.
- Deadly Dispute, Priest of Forgotten Gods, Ayara (sac: draw), Species Specialist, Black Market Connections, Ripples of Undeath, Secret Salvage.

Motor de draw muito bem conectado ao plano de sacrifício/tokens do deck, não é genérico.

---

## 7. Remoção — 7 efeitos, dentro do recomendado (atualizado 2026-08-31)

Withering Torment, Deadly Rollick (geralmente de graça com comandante em campo), Fell the Profane (também joga como terreno), Kindred Dominance (wipe assimétrico — mata tudo que não é do tipo escolhido, ótimo com o board cheio de Rats), Dictate of Erebos (edict a cada morte sua), Swarmyard Massacre (-1/-1 em massa pra tudo que não é Insect/Rat/Spider/Squirrel), **Damnation** (wipe total incondicional — cobre o buraco real de "resetar o board inteiro" que os dois wipes assimétricos acima não cobrem, já que os dois poupam os próprios Rats).

**7 efeitos**, dentro da faixa recomendada (8-10) — o Damnation (100ª carta, escolhido em 2026-08-31) fechou o gap mais citado desta seção: diferente de Toxic Deluge (cogitado primeiro, mas escala com a toughness do alvo — caro/arriscado contra uma ameaça grande de verdade), Damnation mata qualquer coisa por custo fixo `{2}{B}{B}`, sem depender do tamanho do alvo.

---

## 8. Win conditions

- **Skullclamp + geradores de token** — motor de draw que também é, indiretamente, vantagem de recursos suficiente pra vencer por atrito.
- **Gray Merchant of Asphodel** — drena igual à devoção ao preto, que costuma ser alta com tantas criaturas de pips pesados.
- **Marrow-Gnawer** — dá fear pra todos os Rats (evasão total) e pode gerar um exército instantâneo sacrificando um Rat.
- **Thrumming Stone + Rat Colony** — a peça mais explosiva do deck. Ripple 4 ao conjurar qualquer Rat Colony revela as 4 cartas do topo e permite conjurar de graça toda cópia adicional de Rat Colony revelada — com 24 cópias no deck, isso pode virar um "storm" de Rat Colonies numa única jogada, inflando um Rat Colony existente (que ganha +1/+0 por outro Rat controlado) para um tamanho absurdo.
- **Pacote de dreno/aristocrats** (Zulaport Cutthroat, Ayara, Priest of Forgotten Gods, Ninja Teen, Dictate of Erebos, Pitiless Plunderer) — dano incremental que se acumula partida afora.

---

## 9. Tutores

Nenhum tutor irrestrito de verdade na lista. O que existe é bem mais condicional do que eu tinha avaliado antes:
- **Emeritus of Woe** — só libera a cópia do Demonic Tutor quando "prepared" (precisa 2+ criaturas suas morrerem no turno) — sinergiza bem com o plano de sacrifício/aristocrats do deck, mas está longe de ser um tutor de mão livre.
- **Ratcatcher** (repetível, só Rat), **Karumonix** (uma vez, só Rat), **Secret Salvage** (busca todas as cópias de um nome específico — sinergiza direto com Rat Colony).

Isso é genuinamente "tutores raros" — dentro do que a regra oficial pede até pra Bracket 1-2, não só Bracket 3.

---

## 10. Sinergia com o tema Rat / aristocrats

Construção coesa: Lord Skitter, Marrow-Gnawer, Piper of the Swarm e Plague of Vermin geram Rats; Karumonix e Ratcatcher os buscam; Cover of Darkness e Marrow-Gnawer dão evasão; Skullclamp e o pacote de dreno convertem a morte deles em recurso; e as 24 Rat Colony + Thrumming Stone dão o teto de explosividade. O comandante amarra tudo: cada permanente seu que sai do campo gera um Rat extra e cresce o Rat King, então o próprio sacrifício constante do deck alimenta o comandante.

---

## 11. Contagem de Game Changers e Estimativa de Bracket — CORRIGIDA de novo

**Game Changers no deck: 0** (correção — a versão anterior contava Demonic Tutor por engano; ver seção 2).

> **Segunda correção nesta seção — a primeira versão errou de novo, dessa vez na lógica do bracket.** Eu tinha argumentado "Skullclamp/Sol Ring/Cabal Coffers são staples eficientes demais pra ser Bracket 2, então isso empurra pra Bracket 3 mesmo sem Game Changers". Isso está **errado** e reproduz um mito comum: **Bracket 2 não é "nível de precon" nem "sem staples boas"**. A Wizards removeu oficialmente essa associação na atualização de outubro/2025 (gráfico de Rachel Weeks, painel de Brackets), justamente porque precons têm níveis de poder muito variados. A diferença real entre Bracket 2 (Core) e Bracket 3 (Upgraded) é **exclusivamente**: contagem de Game Changers (0 vs. até 3) e ausência/presença de combo de 2 peças antes do turno 6, mass land denial, ou turnos extras encadeados. Um deck pode ter Sol Ring, Skullclamp, mana base ótima e sinergia bem fechada **e ainda ser Bracket 2**, contanto que não rode Game Changers nem essas estruturas proibidas.

Reavaliando com o critério certo:
- **Game Changers: 0** ✅ (critério de Bracket 2)
- **Combo de 2 peças antes do turno 6:** não há — Thrumming Stone + Rat Colony é uma sinergia forte de valor, mas depende de ter as duas peças em mão/campo simultaneamente e de já ter Rat Colonies suficientes reveladas; não é um combo de 2 cartas garantido e replicável cedo, é um teto de explosividade condicional
  > **[CORRIGIDO em 2026-10-25, ver seção 15]** Esta linha foi escrita sem consultar o Commander Spellbook. Ele acha **2 combos na lista** (Marrow-Gnawer + Thornbite Staff, infinito de 2 cartas; Ayara + Plague of Vermin). A frase continua verdadeira para Thrumming Stone + Rat Colony e para "antes do turno 6" no sentido de probabilidade, mas não para "não há combo de 2 peças".
- **Mass land denial:** não há
- **Turnos extras encadeados:** não há
- **Duração esperada:** o plano principal (tribal + aristocrats + Skullclamp) é de vitória **incremental e disruptível** — exatamente a descrição oficial de Bracket 2 ("vitórias incrementais, telegrafadas no tabuleiro, disruptíveis"), não uma vitória rápida e consistente turno 4-6 como se espera de Bracket 3+

**Conclusão corrigida: Bracket 2 (Core).** Você estava certo desde o início. Isso não é um rebaixamento nem um insulto ao deck — só reflete que ele não roda nenhuma Game Changer nem estrutura de combo/denial proibida, mesmo tendo staples de alta qualidade (que, pelo critério atual, não contam pra cima sozinhas).

---

## 12. Necropotence ou outra carta? — resposta direta

**Necropotence é Game Changer** (confirmado na lista oficial de 53). Adicioná-la tira o deck do Bracket 2 (que exige 0 Game Changers) e o coloca em Bracket 3 — dentro do teto (1 de 3), mas já não é mais "Core puro". Se a intenção é manter Bracket 2 como você mesmo definiu, **não adicione Necropotence** — troque por uma carta forte que não seja Game Changer. Se não tiver problema em virar Bracket 3 (ainda bem confortável, só 1 de 3 GC), Necropotence é uma inclusão excelente pra esse deck (skip do draw step de qualquer forma combina bem com Ratcatcher/Karumonix que já filtram a mão, e o motor de vida do deck via Gray Merchant/dreno ajuda a pagar o custo de vida dela).

### Sugestões verificadas no EDHREC que preservam Bracket 2 (nenhuma é Game Changer)

Cruzei as cartas mais recomendadas pra esse comandante no EDHREC contra a sua lista atual e contra a lista oficial de Game Changers — essas são reais gaps, não estão na sua lista, e não mudam o bracket:

**Remoção pontual (prioridade — é o gap real da seção 7):**
- **Go for the Throat** (`{1}{B}`, instant, destrói criatura não-artefato) — recomendação de alto uso no EDHREC pra esse comandante
- **Infernal Grasp** (`{1}{B}`, instant, destrói qualquer criatura, perde 2 de vida) — mesma faixa
- **Damnation** (`{2}{B}{B}`, wipe total "limpo") — cobre o buraco de "wipe simétrico de verdade" que Kindred Dominance/Swarmyard Massacre não cobrem (os dois são assimétricos, poupam seus próprios Rats — ótimo quando você está na frente, ruim se você precisar resetar o board inteiro)
- **Toxic Deluge** (`{1}{B}`, wipe escalável pagando vida) — alternativa mais barata e flexível ao Damnation

**Card draw incremental (menor prioridade, o deck já tem Skullclamp fazendo esse trabalho):**
- **Phyrexian Arena**, **Sign in Blood**, **Night's Whisper** — draw eficiente clássico mono-preto, nenhum é Game Changer

**Terreno de utilidade:**
- **Cavern of Souls** — protege suas criaturas Rat de contramágica (torna a mágica incontável), útil já que o deck depende de resolver ameaças-chave como Marrow-Gnawer/Karumonix

### Sugestões finais (prioridade)

1. **Escolher uma resposta pontual da lista acima** (Go for the Throat ou Infernal Grasp) pra cobrir o gap de remoção sem sair do Bracket 2.
2. **Adicionar Damnation ou Toxic Deluge** como wipe simétrico de verdade — hoje os dois wipes do deck poupam seus Rats, o que é ótimo ofensivamente mas deixa o deck sem resposta se PRECISAR resetar tudo.
3. **Considerar +1-2 terrenos** (35→36-37).
4. Sobre Necropotence: sua chamada — dentro do Bracket 2 como está hoje, ou aceitar subir pra Bracket 3 (ainda bem dentro do teto) e ganhar um dos motores de card advantage mais fortes do formato.

---

## 13. Atualização — simulador de goldfish construído + 2 erros de grafia corrigidos (2026-08-31)

Simulador completo criado (`ratking_goldfish_v1.py`, ver `goldfish-log.md`
pro relatório oficial). Durante o Passo 0 (varredura de oráculo real via
Scryfall de todas as 53 cartas únicas), 2 erros de grafia adicionais
foram encontrados em `lista.md` e corrigidos (mesmo padrão do erro já
achado antes nesta lista pra Emeritus of Woe/Demonic Tutor):

- `Priest of the Forgotten Gods` → `Priest of Forgotten Gods` (nome real
  não tem "the").
- `Fell the Profane` → `Fell the Profane // Fell Mire` (MDFC verdadeira,
  o nome sem o verso não é o nome completo real da carta).

Na época desta correção a lista continuava em 99/100 (ver seção 14 —
completada depois).

## 14. Lista completada — Damnation como 100ª carta (2026-08-31)

O usuário mandou 3 versões diferentes da lista pra comparação (uma
reproduzia o mesmo erro de contar Emeritus of Woe e Demonic Tutor como 2
cartas — já corrigido antes nesta auditoria; outra trocava Emeritus of
Woe pelo Demonic Tutor avulso de verdade, `cmm` 150, que **é Game
Changer** confirmado via API — mais 5 trocas adicionais). O usuário
confirmou manter Emeritus of Woe // Demonic Tutor como está e não aplicar
as outras 5 trocas.

**100ª carta escolhida: Damnation** (`{2}{B}{B}`, "Destroy all creatures.
They can't be regenerated.", confirmado `game_changer: false` via API).
Sugeri Toxic Deluge primeiro (mais barato, escalável); o usuário
contrapôs corretamente que Toxic Deluge exige pagar vida igual à
toughness do alvo — caro/arriscado contra uma ameaça grande de verdade —
enquanto Damnation mata qualquer coisa por custo fixo, sem escalar com o
tamanho do alvo. Escolha final: Damnation, cobrindo o gap de "wipe
simétrico de verdade" já citado na seção 12.

**Bracket confirmado: continua 2 (Core)** — Damnation não é Game Changer,
nenhum critério de reclassificação foi acionado.

`lista.md` agora tem 100/100 cartas reais.

## 15. Commander Spellbook rodado pela primeira vez neste deck: 2 combos na lista (2026-10-25)

Arquivo: `resultados-ab/2026-10-25-rodada3-spellbook-rulings-e-correcoes/` (`resumos/spellbook.txt`, `dados/spellbook_rat_king_2026-10-25.json`). Procedimento da Regra #4/adendo e da regra 7 de `user-standing-rules.md`: 57 nomes resolvidos antes (**0 não reconhecidos**), controle positivo (Basalt Monolith + Rings of Brighthearth aparece; Necropotence é marcada Game Changer no `estimate-bracket`) e controle de corte (sem o Rings o combo some) passaram.

| combo | peças | resultado | tag | pré-requisito |
|---|---|---|---|---|
| 2178-3126 | **Marrow-Gnawer + Thornbite Staff** | fichas, ETB, LTB e gatilhos de sacrifício infinitos | R (Ruthless) | Staff preso ao Marrow; "um Rat adicional". Mana total: Marrow 5 + Staff 2 + Equip 4 |
| 884-5035 | **Ayara + Plague of Vermin** | quase infinitas fichas, ETB e vida | O (Oddball) | {6}{B}; "você tem mais vida que os oponentes" (paga tudo menos 1) |

**A consequência escondida na lista:** o Thornbite Staff entrou no deck como "equipamento genérico", e a nota do simulador dizia que o auto-attach em Shaman "nunca dispara nesta lista" (conferido só pelo `type_line` das cartas). O Mercenary de Black Market Connections tem changeling e é Shaman. Marrow-Gnawer ({T}, sacrifique um Rat: X fichas) com o "untap quando uma criatura morre" do Staff é o loop inteiro.

**"Quase" (uma carta de distância, informativo; não são sugestões de troca):** Mirkwood Bats + Plague of Vermin ("each opponent loses the game"), Hell's Caretaker + Thornbite Staff, Avatar of Woe / Visara the Dreadful / Endbringer + Thornbite Staff (locks), Pitiless Plunderer + Spawnsire of Ulamog, e Rat Colony + Secret Salvage + Syr Konrad + uma carta que exila cemitério (Tormod's Crypt, Surgical Extraction, Tormod's Cryptkeeper). Lista completa e tags em `resumos/spellbook.txt`.

**Quando sai (regra 7 de `user-standing-rules.md`):** forma fechada, 99 cartas, compra do T1, sem tutor: as duas peças entre as primeiras 7+N cartas = T6 1,61%, T8 2,16%, T10 2,80%, T12 3,53%. No simulador (20.000 partidas, padrão, 12 turnos, agora executando os dois combos): **combo executado até T6 0,12% (Marrow + Staff) e 0,29% (Ayara + Plague), T8 1,43% e 1,14%, T10 4,25% e 4,99%, T12 6,75% e 12,62%**; qualquer um dos dois: T6 0,41%, T8 2,51%, T10 8,53%, T12 17,56%. O deck tem tutores que alcançam as peças (Emeritus // Demonic Tutor, Ratcatcher e Karumonix para o Marrow-Gnawer), mas nenhum busca as duas juntas.

**Bracket (decidido por você em 2026-10-28: Bracket 2; ver o fim desta seção):** o `estimate-bracket` do Spellbook devolve `bracketTag = R` para a lista, com Marrow + Staff marcado `relevant`, `definitelyTwoCard`, `speed` 5. Os números acima dizem que é um evento de cauda até o T6, mas a seção 11 acima afirmava que não havia combo de 2 peças, e há. **Não consultei nesta rodada o texto oficial atual do critério de Bracket**, então não afirmo em que Bracket o deck cai; o `references/commander-rules.md` do repositório só traz a regra genérica (Bracket 3: combos de 3 peças aceitáveis; Bracket 4: de 2 peças esperados). Opções que existem (você escolhe): manter o Bracket 2 declarado sabendo do combo e da cauda; ou tratar o deck como Bracket 3.

**DECISÃO REGISTRADA em 2026-10-28:** o usuário respondeu **"Bracket 2"** à pergunta "mantém o Bracket 2 declarado sabendo do combo Marrow + Staff, ou passa a tratar como Bracket 3?". Fica **Bracket 2**. Registro o que sustenta a decisão e o que NÃO foi verificado:
- Os dois combos são evento de cauda no simulador, e a rodada 4 não os mexeu: até T6, com 10.000 partidas × 8 turnos, Marrow + Staff **0,13%** (antes 0,12%), Ayara + Plague **0,23%** (antes 0,22%), qualquer um **0,36%** (antes 0,34%); modo resiliência 0,17% (antes 0,15%) (`resultados-ab/2026-10-28-fell-mire-e-black-market-connections/resumos/combos_antes_depois.txt`).
- O `estimate-bracket` do Spellbook (2026-10-25) segue devolvendo `R` para a lista, com Marrow + Staff `relevant`/`definitelyTwoCard`/`speed` 5. **Eu não li o texto oficial atual do critério de Bracket** (nem na rodada 3 nem agora), então o Bracket 2 é **a sua decisão**, não uma conclusão minha de que o texto oficial o aceita.
- A rodada 4 não alterou a lista.

**Simulador:** antes desta rodada ele não executava nenhum dos dois combos (o Staff era inerte; a ficha de Rat não disparava Ayara); a seção "Rodada 3" do `goldfish-log.md` tem as 21 correções e os números.

## Links

- EDHREC: https://edhrec.com/commanders/rat-king-verminister
- Tribo Rat: https://edhrec.com/tribes/rat
- Moxfield (criar/comparar): https://moxfield.com/decks/new
<!-- bracket-2026-12-14 -->

---

## Adendo de 2026-12-14: Game Changers e Brackets oficiais novos

> **O Bracket declarado acima NÃO foi alterado e nenhuma carta da lista foi trocada.** Este adendo só registra o que o anúncio da Wizards de 2026-12-14 muda para este deck; a decisão (subir o Bracket declarado ou trocar cartas) é do usuário.

- **Bracket declarado (escala antiga, Core):** 2, fonte: decisao do usuario em 2026-10-28 ('Bracket 2'), user-standing-rules.md §21.
- **Game Changers (lista antiga → nova):** 0 → 0 (nenhum).
- **Permanent Fast Mana entre os Game Changers:** nenhuma.
- **Cartas de turno extra próprias (regex no oráculo, leitura à mão dos acertos):** nenhuma.
- **Combos de 2 cartas no Commander Spellbook (lista de hoje, nomes resolvidos, controles positivo e de corte passaram):** 2: Ayara, First of Locthwain + Plague of Vermin; Marrow-Gnawer + Thornbite Staff.

- **O critério duro não muda** (Game Changers e Permanent Fast Mana cabem no Bracket declarado), mas **a cláusula "antes do turno 6" do Bracket 3 acabou**: o texto novo diz que os Brackets 1–3 não têm combo de 2 cartas que o deck foi montado para fazer (combo acidental ou só com cartas do oponente não é barrado, e a recomendação é trocar a carta ao descobrir).
- **Intenção é decisão sua:** esses combos fazem parte do plano do deck (então o deck é Bracket 4 pelo texto) ou são acidentais (então o texto não os barra)? Nenhuma carta foi trocada.

Detalhes e fatos por script: `rat-king-verminister/resultados-ab/2026-12-14-bracket/LEIAME.md`; regra, lista e banlist vigentes: `game-changers/LISTA-VIGENTE.md`; arquivo da rodada: `game-changers/2026-12-14-atualizacao-oficial/LEIAME.md`.
**Não verificado:** intenção (combo e turno extra), a experiência que o deck cria na mesa, combos de 2 cartas além dos que o Spellbook lista; os simuladores não foram reexecutados (nenhuma carta mudou).
