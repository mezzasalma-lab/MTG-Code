# Tom Bombadil: lista do commandertemplate ("Ho, Tom Bombadillo!") x `tom-bombadil-wubrg/lista.md` (2026-12-14)

Pedido do usuário (2026-12-14): *"Depois compare essa lista a seguir: https://commandertemplate.com/decks/a147f318-6445-4cc6-8b3e-ea78b918260d Com o meu Tom Bombadão!"*

**Nenhuma carta nem Bracket do deck do usuário foi alterado.** Esta pasta só compara e mede.

## Veredito (o que os dados desta pasta sustentam)

1. **São duas construções diferentes do mesmo comandante.** Das 99 cartas fora o comandante, **54 são iguais** (por nome da frente), **45 só no deck do usuário** e **45 só no do template**. O deck do usuário é montado em volta dos motores M1–M8 de `construcao.md` (acelerar, repetir/manter, mover marcador, copiar gatilho, payoff do capítulo final, enchantress, recursão de Saga). **O template não tem** Power Conduit e Hex Parasite (M3), Resourceful Defense e Nexus Mentality (M4), Strionic Resonator (M5), Historian's Boon e Femeref Enchantress (M6), Starfield of Nyx e Resurgent Belief (M8); **tem de M2 o mesmo nível** (Satsuki, Karn's Bastion, Clockspinning, Barbara Wright e mais Clash of the Eikons, Sigurd e Patrolling Peacemaker, mas sem Flux Channeler e Ripples of Potential). Em troca ele tem cópia de encantamento/Saga (Terra, Yenna, City of Death, The Apprentice's Folly), proteção/contramágica e mais Sagas de valor/dano.
2. **Game Changers, pela lista OFICIAL de 2026-12-14 (59 cartas, `game-changers/lista-vigente.json`):** usuário **3** (Teferi's Protection, Enlightened Tutor, Serra's Sanctum; **1 é Permanent Fast Mana**), template **0**. A flag do Spellbook dá o mesmo (os três e nenhum).
3. **Combos (Commander Spellbook, mesma data, nomes resolvidos antes, 0 não reconhecidos, controles passaram nas duas listas):** usuário **1** (Clockspinning + There and Back Again, 2 cartas); template **6**: o mesmo + **3 de 2 cartas, todos com a Terra** (Terra + Estrid's Invocation, Terra + The Apprentice's Folly, Terra + Yenna) + 2 de 3 cartas (Barbara Wright + Three Blind Mice + Yenna; Clash of the Eikons + Summon: Esper Valigarmanda + Terra). **Nenhum combo do usuário falta no template; os 5 extras só existem por causa de Terra, Yenna, The Apprentice's Folly, Three Blind Mice, Clash of the Eikons e Summon: Esper Valigarmanda, que o deck do usuário não tem.**
4. **O "Bracket 3" que o site mostra é a fórmula do próprio site** (`power` 4,23, `formulaVersion` 9, `gameChangers: []`), não um veredito da Wizards, e **eu não verifiquei como ela trata combo de 2 cartas**. Pelo texto oficial de hoje, o Bracket 3 (Clash) barra combo de 2 cartas *pretendido*; a descrição do autor diz *"Finishes with either Bahamut or a saga-based infinite combo"*, o que indica intenção. Quem decide é o usuário/a mesa; os dados são estes.
5. **Se o usuário adicionar ao seu deck UMA carta só do template** (45 testadas, Spellbook), apenas duas criam combo novo: **Terra** (cria Terra + Estrid's Invocation, 2 cartas, porque a Estrid's Invocation já está na lista dele) e **Summon: Esper Valigarmanda** (3 cartas, com Replenish + Resourceful Defense, que já estão). As outras 43 não criam nenhum, e a adição nunca fez sumir o combo que já existia.

## Números (cache de oráculo + lista vigente; `resumos/estatico.txt`)

| | usuário | template |
|---|---:|---:|
| Terrenos (a frente é terreno; MDFC com frente de magia conta como magia) | 36 | 38 |
| Cartas Saga (inclui Urza's Saga e as "Summon:") | 25 | 29 |
| Encantamentos | 39 | 37 |
| Criaturas | 22 | 22 |
| MV médio dos não-terrenos | 3,349 (63 cartas) | 3,164 (61 cartas) |
| Game Changers (lista de 2026-12-14) | 3 | 0 |
| Permanent Fast Mana | 1 (Serra's Sanctum) | 0 |
| Turno extra / mass land denial (flags do Spellbook) | nenhum / nenhum | nenhum / nenhum |

Triagem por regex (`resumos/estatico.txt`) acusou "mass land denial" em 5 cartas do usuário e 2 do template; **li à mão: nenhuma é** (casa "nonland permanent"; a The Coming of Galactus destrói 1 terreno por ataque, não em massa; o Spellbook também não marca nenhuma).

## Motores M1–M8 do usuário × as duas listas (conjuntos montados à mão a partir de `construcao.md` e dos oráculos; presença conferida por script)

| Motor | só no usuário | nos dois | só no template |
|---|---|---|---|
| M2 acelerar/pôr marcador | Flux Channeler, Ripples of Potential | Satsuki, Karn's Bastion, Clockspinning, Barbara Wright | Clash of the Eikons, Sigurd, Patrolling Peacemaker |
| M3 repetir capítulo / manter a Saga | Power Conduit, Hex Parasite | O'aka, Scholar of New Horizons, Clockspinning, Goldberry | Clash of the Eikons |
| M4 mover marcador | Resourceful Defense, Nexus Mentality | Nesting Grounds, Goldberry | — |
| M5 copiar gatilho/Saga | Strionic Resonator | Weaver of Harmony, Estrid's Invocation | Yenna, Terra, City of Death |
| M6 payoff do capítulo final | Historian's Boon, Femeref Enchantress | Narci | — |
| M7 enchantress | Enchantress's Presence, Eidolon of Blossoms, Serra's Sanctum | Sythis, Setessan Champion, Sanctum Weaver | Jukai Naturalist |
| M8 recursão de Saga | Resurgent Belief, Starfield of Nyx | Replenish, Hall of Heliod's Generosity | Yuna, Hope of Spira |

Fora dos motores, só no template: proteção/contramágica (Heroic Intervention, Bombadil's Song, Lightning Greaves, Swan Song, Strix Serenade, Muddle the Mixture), Sterling Grove, as 5 fetches de cores opostas (Arid Mesa, Bloodstained Mire, Marsh Flats, Polluted Delta, Scalding Tarn) + Steam Vents + Sacred Foundry, Boseiju, Yavimaya, Path of Ancestry, Monumental Henge; só no usuário: Swords to Plowshares, Teferi's Protection, Enlightened Tutor, Leyline Binding, Arcane Signet, Farseek, Fertile Ground, Faeburrow Elder, Enduring Vitality, Prismatic Omen, 4 terrenos de mana extra (Mana Confluence, City of Brass, The World Tree, Serra's Sanctum) e as Sagas Binding the Old Gods, Battle at the Helvault, Elspeth Conquers Death, The Eldest Reborn, The Creation of Avacyn, The Coming of Galactus, In the Darkness Bind Them, Song of Eärendil, The First Iroan Games, Summon: Knights of Round / Primal Odin / Yojimbo.

**Sterling Grove, que o template tem:** o shroud dele ("Other enchantments you control have shroud") bloqueia o alvo **do próprio dono**, como `construcao.md` (seção 4) já registrava para o deck do usuário. Varredura por script no template: **8 peças miram encantamento/Saga que o dono controla** (Terra, Clash of the Eikons, Clockspinning, Goldberry, Satsuki, Nesting Grounds, Yenna, Sigurd); com o Grove em campo, nenhuma pode usá-lo nas Sagas. O Grove só serve como tutor sacrificado na hora ({1}, sacrifica).

**Tutores que alcançam as peças dos combos novos (lido à mão no oráculo):** Terra é carta lendária e criatura: Search for Glory, War of the Last Alliance (criatura lendária) e The Cruelty of Gix (qualquer carta) a buscam; Estrid's Invocation e The Apprentice's Folly são encantamentos: Sterling Grove os busca; Yenna é lendária: Search for Glory e War of the Last Alliance. Muddle the Mixture (transmute, MV 2) não alcança nenhuma (Terra MV 3, Estrid's MV 3, Yenna MV 4, Folly MV 4).

**Probabilidade de ter as peças (sem tutor, sem mana/timing; `resumos/prob_combos.txt`; premissas: 99 cartas na biblioteca, mão de 7 sem mulligan, compra no 1º turno, cartas vistas = 7 + T):** par específico de 2 cartas **1,13% (T4), 1,61% (T6), 2,16% (T8), 2,80% (T10)**; Terra + (Estrid's | Folly | Yenna) **3,09% (T4), 4,30% (T6), 5,66% (T8), 7,17% (T10)**. Timing: o Trance da Terra custa `{4}{R}{G}` + `{T}` (a Terra tem de estar em campo desde o início do turno) e é só em sorcery speed; a Terra custa `{1}{R}{G}` (MV 3) e o flip custa 6 depois disso, então o flip só acontece a partir do turno seguinte ao da conjuração.

## Escopo: o que NÃO foi feito (Regra #7)

- **Simulador não rodado na lista do template.** O `tom_goldfish_v1.py` não implementa as 45 cartas só do template (Regra #1 do `CLAUDE.md`: toda habilidade de toda carta); rodar com carta sem implementação daria resultado vácuo. Nenhum A/B foi medido. Se o usuário quiser medir candidatas (Clash of the Eikons, Sigurd, Jukai Naturalist, Yuna, City of Death), é implementar as cartas e rodar o A/B pareado por posição.
- **Rulings das cartas só do template NÃO foram lidos** (Regra #3 do `CLAUDE.md`); só o oráculo. Qualquer decisão de incluir/cortar tem de começar por eles.
- A divisão em motores é **à mão**; a probabilidade usa as premissas acima e **não** conta o tutor nem o mana.
- A análise do site (`dados/site_powerAnalysis.json`, `dados/site_roles_e_notas.json`) é dado de terceiro, arquivado como veio; não é fonte de regras.
- Os nomes da página do site foram comparados **pela frente** (MDFC/Sagas "Summon:" e "// ").
- Regra #2 (`flavor_name`): os 162 nomes (99 + comandante + 62 do maybeboard) foram buscados por nome exato no Scryfall e todos voltaram; nenhuma carta foi marcada como ausente, então a checagem de `flavor_name` não foi acionada.
- Regra 15: o oráculo de **43 cartas** (18 do mainboard e 25 do maybeboard do template que não estavam no cache) entrou em `scryfall-cache/oracle-cache.json` no mesmo passo, no mesmo commit (5.456 → 5.499 entradas; só adições).

## Arquivos

| arquivo | o que é |
|---|---|
| `dados/lista_commandertemplate_extraida.json` | `deck` (99), `maybe` (62), `ld` (100 nomes do JSON-LD) extraídos da página |
| `dados/diff_por_nome_frente.json` | comparação por nome da frente (`only_repo`, `only_tpl`, `common`) |
| `dados/pagina_commandertemplate.html.xz`, `..._flight.txt.xz` | a página como veio (UA de navegador; sem UA ela devolve só o shell de 3 KB) e os blocos `self.__next_f` decodificados |
| `dados/site_powerAnalysis.json`, `dados/site_roles_e_notas.json` | análise e papéis do site (terceiro) |
| `dados/oraculo_scryfall_resposta_bruta*.json` | respostas do Scryfall `cards/collection` (43 cartas; as 6 MDFC pela frente) |
| `dados/spellbook_comparacao.json` + `..._raw.json.xz` | combos das duas listas + 6 controles (positivo, corte genérico, corte do Clockspinning, em cada lista) |
| `dados/spellbook_adicoes.json` + `..._raw.json.xz` | combos novos de cada adição hipotética (45) + linha de base |
| `resumos/estatico.{txt,json}`, `resumos/spellbook_comparacao.txt`, `resumos/spellbook_adicoes.txt`, `resumos/prob_combos.txt` | saídas dos scripts |
| `orquestracao/` | `busca_oraculo.py`, `analisa_estatico.py`, `spellbook_comparacao.py`, `spellbook_adicoes.py`, `prob_combos.py`, `confere_spellbook_do_bruto.py`, `verificar_reproducao.sh` |

Reproduzir (da raiz do repositório): `bash tom-bombadil-wubrg/resultados-ab/2026-12-14-comparacao-commandertemplate/orquestracao/verificar_reproducao.sh` (refaz estático e probabilidade com `cmp`, refaz os conjuntos de combos só das respostas cruas, e confere o `SHA256SUMS`; a coleta em si precisa de rede e **não** é refeita por ele).
