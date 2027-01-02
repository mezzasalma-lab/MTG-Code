## Varredura de TUDO + reescrita do motor — 2026-09-26/28

## Terreno virado primeiro em T1/T2 (varredura de 2026-10-05) — 2026-10-05

**Origem:** erros achados nas rodadas do Vihaan e do Megatron (mulligan que devolvia cartas ao fundo por sorteio; ordem upkeep × draw; imposto de comandante; jogada de terreno que entra virado) varridos neste simulador, por leitura do código (`grep` + leitura da função) e por teste dirigido/instrumentação em runtime.

| cláusula / conceito | situação |
|---|---|
| Terreno que entra virado jogado primeiro em T1/T2 quando não custa jogada | 🐛 corrigido: `tapped_first_pick` + ensaio a seco, atrás de `TAPPED_LAND_FIRST_ENABLED` |
| Fetchlands (Arid Mesa, Windswept Heath, Wooded Foothills) | ✅ já modelados (`fetch_search`: sacrifica, busca por tipo, dispara 2 landfalls) |


**Regra permanente aplicada:** a correção entra atrás de chave; com ela desligada o simulador é bit-idêntico ao anterior (20.000 × 2 modos). Dados e reprodução: `resultados-ab/2026-10-05-terreno-virado-primeiro/LEIAME.md`.

---

## Mulligan com escolha do fundo (varredura de 2026-10-05) — 2026-10-05

**Origem:** erros achados nas rodadas do Vihaan e do Megatron (mulligan que devolvia cartas ao fundo por sorteio; ordem upkeep × draw; imposto de comandante; jogada de terreno que entra virado) varridos neste simulador, por leitura do código (`grep` + leitura da função) e por teste dirigido/instrumentação em runtime.

| cláusula / conceito | situação |
|---|---|
| London Mulligan, CR 103.5 | 🐛 corrigido: `choose_bottom`, atrás de `MULLIGAN_SMART_BOTTOM_ENABLED` |
| Imposto de comandante, CR 903.8 | ✅ já estava no arquivo (`generic += 2 * commander_cast_count`) |
| Upkeep antes do draw (CR 503/504) | ✅ já estava (`upkeep_and_draw`: upkeep, depois a compra) |
| Ordem de terrenos / entrada virada (T1/T2) | não tratado nesta seção |

**Regra permanente aplicada:** a correção entra atrás de chave; com ela desligada o simulador é bit-idêntico ao anterior (20.000 × 2 modos). Dados e reprodução: `resultados-ab/2026-10-05-mulligan-e-ordem-das-fases/LEIAME.md`.

---

**Pedido:** *"Faz a varredura completa de TUDO do deck da Toph"* (logo
depois da Regra #7 do CLAUDE.md, criada porque eu tinha declarado
"auditoria completa" em arquivos que ainda tinham bugs).

**Escopo (Regra #7). Nada aqui é declarado "completo".**

O que foi feito:
- Oráculo das 98 cartas únicas buscado ao vivo (Scryfall
  `/cards/collection`, 0 faltando).
- Rulings de 55 cartas que redefinem tipo, mana ou contador (Regra #3).
- Leitura integral do `.py` antigo (3.356 linhas) e revisão adversarial
  do novo depois de escrito.
- Varridas as 9 classes da taxonomia da Regra #1, mais conceito
  compartilhado (Regra #3), ordem de fases (Regra #6), as 4 checagens de
  ficha e o proxy de turno de oponente (Regra #7).
- Método: leitura, instrumentação em runtime (traço por turno das seeds
  anômalas) e 61 testes dirigidos (`test_toph_goldfish.py`).

O que **não** foi varrido:
- Política de pilotagem ótima (ordem de conjuração, quem atacar, qual
  terreno jogar). Continuam heurísticas gulosas, marcadas 📝.
- Interação entre 3 ou mais motores ao mesmo tempo além do que os testes
  e as seeds anômalas cobriram.
- Performance em partidas de 250 permanentes (há teto, `TOKEN_CAP`).

### Por que os bugs sobreviveram às auditorias anteriores

As rodadas de 2026-08-22 a 09-14 perguntavam "essa carta tem código?" e
quebraram as 100 cartas em 189 cláusulas. Os bugs desta rodada moravam
nos **conceitos compartilhados**: o que gera mana, o que é uma ficha, em
que fase o recurso pode ser gasto. Além disso, 37 linhas estavam
marcadas 📊 "sem P/T / sem combate / sem cor". Nenhuma delas é
estrutural, porque o dado existe no Scryfall (Regra #7, item 2).

### 🐛 Achados, por conceito (o motor foi reescrito; ver docstring do `.py`)

| # | Conceito | Bug | Correção |
|---|---|---|---|
| 1 | Custo | Comandante com `mv=3`; o custo real {1}{R}{G}{W} = 4 | CARD_DB com custo, pips, P/T e subtipos do oráculo ao vivo |
| 2 | Mana | Todo terreno somava 1, inclusive artefato-terreno da Toph, que **não** ganha habilidade de mana ("They don't gain the ability to {T} for mana") | `mana_units`: só gera mana com habilidade própria, tipo básico (Yavimaya/Omen/Dryad/Ashaya) ou concessão (Wrenn/Great Divide Guide/Enduring Vitality) |
| 3 | Mana | Sol Ring e Great Henge sob a Toph davam 1 (o ramo "terreno" vinha antes do "rock") | habilidade própria com 2 unidades |
| 4 | Mana | Lotus Cobra, Nissa e KCI geravam mana só numa métrica, nunca gastável | pool flutuante da fase (`add_floating`) |
| 5 | Mana | Treasure nunca era sacrificado: virava mana infinita a cada turno | pacote "treasure" sacrificado ao pagar (com KCI vira {C}{C}) |
| 6 | Mana | Criatura-terreno da Ashaya e ficha Forest Dryad tapavam no turno em que entravam | `is_sick` (CR 302.6) em toda fonte que é criatura |
| 7 | Mana | Gruul Turf e Selesnya Sanctuary davam 1 | 2 unidades ({R}{G} / {G}{W}) |
| 8 | Mana | O {T} de habilidade (Ba Sing Se, Urza's Saga II, Fountainport, Inventors' Fair, Obelisk, Coffin, Resonator, Conduit, Liquimetal, Iron Spider) também contava como mana | `activate()` tapa a fonte e paga com as **outras** |
| 9 | Mana | Sem cor nenhuma | pips por carta; alocação com cor (o pip mais escasso primeiro); Mycosynth = qualquer cor |
| 10 | Mana | Badgermole Cub só somava junto com Enduring Vitality | +{G} por criatura tapada pra mana, qualquer fonte |
| 11 | Mana | Great Divide Guide não dava mana aos Aliados (as 3 Tophs, Bumi, EKG, Student, o próprio Guide) | ✅ |
| 12 | Mana | Talon Gates "{1}, {T}: any color" inexistente | pacote filtro (custa 1 a mais) |
| 13 | Fichas | `create_token` era só contador. Nenhuma ficha atacava, tapava pra mana (EV), contava pra Metalcraft/Inventors' Fair/KCI/Oswald, morria em wipe, virava alvo de Skullclamp ou disparava o Kodama | todas são `Permanent`, com habilidades próprias (Treasure, Food, Lander) |
| 14 | Landfall | A própria fetch nunca disparava landfall (só o básico buscado) | a fetch entra (landfall) e depois é quebrada; também quando posta por Kodama, Spelunking ou Crucible |
| 15 | Busca | Fetch só achava básico; o oráculo aceita qualquer carta com o tipo (Cinder Glade, Jetmir's, Stomping Ground, Canopy Vista, Temple Garden) | `fetch_search` |
| 16 | Landfall | Tannuk e Nissa contavam o 2º landfall **global** em vez da 2ª resolução da própria habilidade | contador por permanente, zerado a cada turno (inclusive de oponente) |
| 17 | Landfall | Nissa comprava 1 carta qualquer | revela até Elf ou Elemental (Tireless Provisioner, Nissa, Ashaya, Mossborn Hydra) |
| 18 | Landfall | O dano do Tannuk era 📊 | dano na mesa (1 × 3 oponentes, proxy) |
| 19 | Earthbend | Base P/T 0/0 não modelada; ficha earthbendada voltava como carta **não-ficha**; earthbend 0 não fazia nada (na regra real o terreno morre e volta = landfall) | ✅ (rulings) |
| 20 | Earthbend | Strionic Resonator copiava o earthbend do Earthshape (mágica) e do Ba Sing Se (habilidade ativada) | só gatilho (earthbend ≥2 ou Skullclamp) |
| 21 | Earthbend | Toph, Greatest Earthbender sempre earthbend 4 | X = mana **gasta** (0 se o Kodama pôs) |
| 22 | Contadores | Earth Kingdom General só via earthbend (o "gatilho compartilhado ligado em alguns pontos" da taxonomia) | `add_counters`, ponto único: Bumi, Bristly, Felidar, Germination, Ozolith, Iron Spider, Great Henge, Mossborn, EA |
| 23 | Contadores | Bristly Bill dobrava qualquer contador de qualquer permanente (quest counter, Arcane Signet) | só +1/+1 em criatura; ativação sem {T}, repetível |
| 24 | Contadores | Ozolith recebia contador de não-criatura | só criatura; vale pra bounce também (leaves the battlefield) |
| 25 | Kodama | Só disparava pra **criatura** e se re-disparava em cadeia | "another permanent", nunca o que ele mesmo pôs; ficha tem valor de mana 0 e cópia tem o do original; MDFC na mão não é "permanent card" |
| 26 | Skullclamp | 1 equip por fase, só em terreno com 1 contador | equip repetível em qualquer criatura de resistência 1 que valha menos que 2 cartas |
| 27 | Horizon Explorer | 1 Lander por combate; Lander sem habilidade | 1 por **jogador** atacado (ruling); Lander busca básico |
| 28 | Horizon/Spelunking | "Lands enter untapped" só no land drop | todo terreno, inclusive retorno do earthbend e os postos "tapped" por efeito (ruling) |
| 29 | Urza's Saga | III buscava por valor de mana (pegava Esper Sentinel {W}); II só no turno do capítulo | custo de mana {0}/{1} (ruling); II todo turno, inclusive em resposta ao III |
| 30 | Wrenn | −7 não pagava lealdade | paga (Wrenn morre com 7) |
| 31 | Doença de invocação | {T} de Iron Spider e Oswald (criaturas) ignorava | `is_sick` |
| 32 | Zonas | Germination Practicum (Paradigm) e Teferi's Protection iam pro cemitério (alvo legal do Bala Ged Recovery) | exílio |
| 33 | Fases (Regra #6) | Só 1 fase principal: a mana do Kyoshi ("then untap that land"), da Sword e do landfall em combate nunca era gastável; Paradigm/Wrenn sem trava de 1x/turno | main1 / combate / main2 / end step / cleanup (descarte até 7) |
| 34 | Custos alternativos | Overlord Impending, Springheart Bestow, Talon Gates "{4}: put from hand", Jetmir's cycling, Bridgeworks Battle (pump) inexistentes | ✅ |
| 35 | P/T/combate | 📊 "sem P/T" | P/T real: Ashaya = terrenos, Construct = artefatos, Wrenn +1 3/3, Ultron 2/2, Caretaker III +2/+2, Sword +2/+2, Skullclamp +1/−1, bestow +1/+1; Great Henge com redução pelo maior poder; Sapling Nursery com Affinity for Forests |
| 36 | Combate | 📊 "sem combate" | dano proxy sem bloqueio (convenção do repo); double strike em terreno-criatura (Toph GE); vigilance (Student, EV, Iron Spider, Felidar, Wrenn); Sword desvira terrenos; Greaves dá haste; Krang dá haste e indestrutível; dano de comandante (CR 903.10a) |
| 37 | Remoção | Swords, Erode e Council's Judgment eram conjuradas no vazio (gastava mana em nada) | ficam na mão; `interaction_held_turns` 📊 |
| 38 | Resiliência | TP, Heroic Intervention, Earthshape, Sapling, Greaves (shroud), Krang, Coffin e Talon Gates eram só "contados" | respondem a wipe, remoção e ataque de verdade (padrão já usado no Tom Bombadil) |
| 39 | Enduring Vitality | Volta como encantamento era 📝 ("risco de bug") | implementada (earthbend tem prioridade se os dois disparam) |
| 40 | Bounceland | Devolvia o 1º terreno da lista (podia ser artefato-terreno ou terreno earthbendado) | terreno de verdade já tapped, básico de preferência |
| 41 | Planar Engineering | Sacrificava os 2 primeiros "terrenos" (podia ser Sol Ring) | primeiro os earthbendados (voltam), depois básico tapped |
| 42 | Fetch em qualquer rota | Fetch posta por Kodama ou Spelunking nunca era quebrada | quebra ao entrar |
| 43 | Toph FM | Tentada 1x por turno antes do drop de terreno (bug da própria reescrita, achado no traço) | depois do drop, a cada iteração, nas 2 fases principais |

### Cláusula a cláusula — as 98 cartas únicas (oráculo ao vivo)

✅ modelado · 🐛 corrigido nesta rodada · 📊 estrutural (estado de
oponente, com a cláusula citada) · 📝 simplificação de política/ordem
(não de regra)

**Comandante e Tophs**
- **Toph, the First Metalbender:**
  - 🐛 custo {1}{R}{G}{W};
  - ✅ "Nontoken artifacts you control are lands" (sem mana própria 🐛);
  - ✅ end step earthbend 2.
- **Toph, Earthbending Master:**
  - ✅ landfall: experience;
  - ✅ "Whenever you attack, earthbend X" (X=0 mata o terreno e ele volta 🐛).
- **Toph, Greatest Earthbender:**
  - 🐛 X = mana gasta;
  - 🐛 double strike em terreno-criatura.

**Terrenos**
- **Fetches (Arid Mesa, Windswept Heath, Wooded Foothills):**
  - 🐛 landfall da própria fetch;
  - 🐛 pool tipado;
  - ✅ 1 de vida.
- **Ba Sing Se:**
  - ✅ tapped a menos que controle básico;
  - ✅ {G};
  - 🐛 "{2}{G}, {T}: Earthbend 2" com o próprio {T} não virando mana;
  - 🐛 não copiável pelo Resonator.
- **Bala Ged Recovery (MDFC):**
  - ✅ terreno tapped {G};
  - ✅ mágica (mão recebe carta do cemitério) quando o drop já foi usado;
  - 🐛 Kodama não pega (a face da frente é mágica).
- **Bridgeworks Battle (MDFC):**
  - ✅ terreno "pay 3 life or tapped";
  - 🐛 mágica +2/+2 num atacante;
  - 📊 "fights up to one target creature you don't control".
- **Ondu Inversion (MDFC):**
  - ✅ terreno tapped {W};
  - 📊 "Destroy all nonland permanents" (com a Toph, meus artefatos são terreno e sobrevivem; o valor depende do board de oponente).
- **Bountiful Promenade, Spire Garden:** ✅ destapado (mesa de 4); 🐛 cores.
- **Canopy Vista, Cinder Glade:** ✅ 2+ básicos; 🐛 tipos pra fetch.
- **Command Tower:** 🐛 cores do comandante (RGW).
- **Field of the Dead:**
  - ✅ tapped, {C};
  - ✅ Zombie com 7+ nomes (artefato-terreno conta);
  - 🐛 o Zombie é ficha real.
- **Basics e snow basics:** ✅ (tipo básico dá a cor).
- **Fountainport:**
  - ✅ {C};
  - 🐛 "{2},{T}, sac a token: draw" com ficha real;
  - ✅ Fish;
  - ✅ Treasure.
- **Gruul Turf / Selesnya Sanctuary:**
  - ✅ tapped;
  - 🐛 volta terreno certo;
  - 🐛 2 manas.
- **Inventors' Fair:**
  - ✅ upkeep +1 (fichas contam 🐛);
  - ✅ tutor {4},{T},sac com 3+ artefatos.
- **Jetmir's Garden:** ✅ tapped, tipos; 🐛 cycling {3}.
- **Stomping Ground / Temple Garden:** ✅ 2 de vida ou tapped; 🐛 tipos pra fetch.
- **Strip Mine:**
  - ✅ {C};
  - 🐛 com Crucible/Conduit/emblema: destrói o próprio terreno earthbendado (volta, landfall) e é rejogado;
  - 📊 alvo de oponente.
- **Talon Gates of Madara:**
  - ✅ {C};
  - 🐛 "{1},{T}: any color";
  - 🐛 "{4}: put from hand";
  - 🐛 ETB phase-out: na resiliência protege a peça-motor quando entra fora da main1; no goldfish, nenhum alvo ("up to one").
- **Urza's Saga:**
  - ✅ I {C};
  - 🐛 II todo turno e em resposta ao III;
  - 🐛 III por custo {0}/{1}.
- **Yavimaya, Cradle of Growth:** 🐛 "Each land is a Forest" dá {G} a artefato-terreno e conta pra Sapling Nursery.

**Artefatos**
- **Arcane Signet:** 🐛 RGW.
- **Conduit of Worlds:**
  - ✅ jogar terreno do cemitério;
  - ✅ reanima (trava o turno); {T} não vira mana 🐛.
- **Crucible of Worlds:** ✅.
- **Esper Sentinel:** 📊 "Whenever an opponent casts their first noncreature spell"; 🐛 fodder de Skullclamp.
- **Haywire Mite:**
  - ✅ morre: +2;
  - 📊 "{G}, Sacrifice: Exile target noncreature artifact or noncreature enchantment" (alvo de oponente);
  - 🐛 fodder de Skullclamp.
- **Ichor Wellspring:** ✅ ETB e morte compram (cópia-ficha também).
- **Iron Spider:**
  - 🐛 {T} com doença de invocação;
  - ✅ contadores;
  - ✅ {2}, remove 2: draw;
  - ✅ vigilance.
- **Krang:**
  - 🐛 9/9, haste e indestrutível próprios e concedidos aos artefatos-criatura;
  - 📊 voo/trample (bloqueio).
- **Krark-Clan Ironworks:** 🐛 mana gastável; sacrifica terreno earthbendado (volta, landfall), Food, Lander e Treasure ({C}{C}).
- **Lightning Greaves:**
  - 🐛 equip {0}: haste;
  - 🐛 shroud contra remoção de oponente (resiliência).
- **Liquimetal Coating / Torque:** ✅ (Torque {C} com {T} compartilhado 🐛).
- **Mishra's Bauble:** ✅.
- **Mox Opal:** ✅ lendário; 🐛 Metalcraft conta ficha.
- **Mycosynth Lattice:**
  - ✅ tudo é artefato;
  - 🐛 mana de qualquer cor;
  - 📊 "cards ... are colorless" (nenhuma carta da lista checa cor).
- **Oblivion Stone:**
  - ✅ permanente (terreno com a Toph, alvo de earthbend e KCI);
  - 📊 fate counter e wipe (board de oponente).
- **Skullclamp:** 🐛 loop.
- **Sol Ring:** 🐛 {C}{C} sob a Toph.
- **Strionic Resonator:** 🐛 só gatilho; 📝 copia só earthbend ≥2 ou Skullclamp (não landfall).
- **Sword of Feast and Famine:**
  - 🐛 equip {2}, +2/+2;
  - 🐛 desvira terrenos no dano;
  - 📊 descarte e pro-preto/verde.
- **The Great Henge:**
  - 🐛 custo reduzido;
  - 🐛 {G}{G} e +2 de vida;
  - ✅ criatura não-ficha entra: contador e compra.
- **The Ozolith:** 🐛 só criatura; ✅ move no início do combate.
- **The Stasis Coffin:** ✅ ativação e retorno; 🐛 proteção contra ataque (resiliência).
- **Ultron:** ✅ cópia (lendário não); 🐛 cópia vira ficha real.
- **Unstable Obelisk:**
  - ✅ {C}, {T} compartilhado 🐛;
  - ✅ {7}: mira o próprio terreno earthbendado;
  - 📊 alvo de oponente.
- **Zuran Orb:** 🐛 sacrifica terreno earthbendado depois de tapá-lo; ✅ emergência com vida < 10.

**Criaturas**
- **Ashaya:** 🐛 P/T = terrenos; ✅ criaturas não-ficha são Forest (tapam {G} com doença de invocação 🐛).
- **Avatar Kyoshi:**
  - ✅ earthbend 8 e desvira (a mana agora é gastável na main2 🐛);
  - 📊 hexproof só no meu turno.
- **Badgermole Cub:** ✅ ETB earthbend 1; 🐛 +{G} por criatura tapada.
- **Bristly Bill:** ✅ landfall +1; 🐛 dobra (só +1/+1 de criatura, repetível).
- **Bumi:** ✅ ETB; 🐛 contadores via `add_counters` (EKG).
- **Dryad of the Ilysian Grove:** ✅ drop extra (cumulativo 🐛); 🐛 todo tipo básico dá mana.
- **Earth Kingdom General:** ✅ ETB; 🐛 vida em todo +1/+1.
- **Earthbending Student:** ✅ ETB; 🐛 vigilance em terreno-criatura.
- **Enduring Vitality:**
  - 🐛 criaturas tapam qualquer cor (inclusive ela e as fichas);
  - 🐛 volta como encantamento;
  - ✅ vigilance.
- **Great Divide Guide:** 🐛 terrenos **e Aliados**.
- **Horizon Explorer:** 🐛 terrenos entram destapados sempre; 🐛 Lander por jogador.
- **Kodama of the East Tree:**
  - 🐛 "another permanent";
  - 🐛 sem cadeia;
  - 📊 reach;
  - 📊 partner (comandante único).
- **Lotus Cobra:** 🐛 mana gastável.
- **Mossborn Hydra:** ✅ entra com contador (antes do landfall 🐛); ✅ dobra; 📊 trample.
- **Nissa:** 🐛 2ª resolução própria; 🐛 revela Elf/Elemental.
- **Oswald Fiddlebender:** 🐛 doença de invocação; 🐛 ficha serve de sacrifício.
- **Overlord of the Hauntwoods:** 🐛 Impending; ✅ Everywhere no ETB e no ataque (ficha real 🐛).
- **Scute Swarm:** ✅ Insect ou cópia com 6+ terrenos (fichas reais 🐛).
- **Springheart Nantuko:** 🐛 Bestow e cópia paga {1}{G}; ✅ Insect.
- **Tannuk:** 🐛 dano na mesa; 🐛 2ª resolução própria.
- **Tireless Provisioner:** ✅ Food/Treasure (reais 🐛).

**Encantamentos / planeswalker**
- **Caretaker's Talent:**
  - ✅ nível 1 (1x/turno, zera em turno de oponente 🐛);
  - 🐛 II copia ficha real;
  - 🐛 III +2/+2.
- **Earthbender Ascension:** ✅ ETB earthbend e básico; 🐛 quest counter separado.
- **Felidar Retreat:** ✅ modal (Cat Beast real / contador em cada criatura com vigilance 🐛).
- **Prismatic Omen:** 🐛 todo tipo básico dá mana.
- **Sapling Nursery:**
  - 🐛 Affinity for Forests;
  - ✅ Treefolk;
  - 🐛 exile: indestrutível (resposta a wipe na resiliência).
- **Spelunking:**
  - ✅ compra;
  - ✅ terreno da mão;
  - 🐛 destapado sempre;
  - 📊 Cave (nenhuma na lista).
- **Sylvan Library:** ✅.
- **Wrenn and Realmbreaker:**
  - 🐛 terrenos tapam qualquer cor;
  - ✅ +1 (3/3 com haste, vigilance, hexproof 🐛);
  - ✅ −2 (escolhe permanente útil 🐛);
  - 🐛 −7 paga lealdade;
  - ✅ emblema.

**Mágicas**
- **Awaken the Woods:** 🐛 X = toda a mana que sobra, por último; Dryads são terreno-criatura (landfall, doença de invocação).
- **Council's Judgment, Swords to Plowshares, Erode:** 📊 alvo de oponente; 🐛 não são mais conjuradas no vazio.
- **Earthshape:**
  - 🐛 instantâneo no fim da rodada ou em resposta a wipe;
  - 🐛 hexproof/indestrutível pelo poder;
  - 🐛 não copiável.
- **Enlightened Tutor:** ✅ (no fim da rodada 🐛).
- **Germination Practicum:** ✅; 🐛 Paradigm 1x/turno; 🐛 exílio.
- **Heroic Intervention:** 🐛 resposta real.
- **Planar Engineering:** 🐛 escolha dos sacrificados.
- **Teferi's Protection:** 🐛 resposta real; 🐛 exílio.

### 📝 Simplificações de política (não de regra)

- Ataca com tudo que pode, sem bloqueio (convenção do repositório).
  Atacante sem vigilance fica tapped e não gera mana na main2.
- Conjuração gulosa por valor de mana, com a comandante primeiro.
- Sacrifício de terreno earthbendado (KCI/Zuran Orb) na main2 e só dos
  pequenos (≤2 contadores, ou qualquer um com Ozolith).
- Nissa põe as cartas reveladas no fundo na ordem revelada (o oráculo diz
  ordem aleatória).
- Mana flutuante: 1 {T} abre todas as unidades daquela fonte. As que
  sobram ficam até o fim da fase.
- `TOKEN_CAP` = 250 permanentes (a explosão Scute Swarm + Kodama +
  Skullclamp é real, mas acima disso a partida já está decidida).

### Validação

Ver `goldfish-log.md` (mesma data):
- smoke;
- 61 testes dirigidos;
- 2k antes/depois;
- 20k + 20k de regressão.

---

## CR 903.9a/903.9b: comandante passa pelo `leave_battlefield()` central de verdade — 2026-09-21

**Gatilho:** mesmo achado do usuário aplicado a todos os 9 decks desta
sessão, depois de eu documentar em TODOS eles que "o comandante nunca
dispara gatilho de morte": *"O comandante não morre e ao invés de ir
pro cemitério, pode ser movido de volta a zona de comando? Pq até onde
sei, comandantes podem ser mortos sim! Confere essa regra com muita
calma e atenção!"* Raciocínio completo da regra em
`megatron-tyrant-mardu/checklist-oraculo.md` (CR 903.9a é ação baseada
em estado — CR 704 — não substituição; texto oficial cacheado em
`rules-cache/comprehensive-rules.txt`, Regra 18 de
`references/user-standing-rules.md`).

**Este deck é DIFERENTE dos outros 8: já tinha um chokepoint central
real de leaves-the-battlefield (`leave_battlefield()`, com Ozolith/
Skullclamp/Ichor Wellspring/Haywire Mite/Motor#16 já tratados de
verdade) — só o comandante era tratado como exceção especial dentro de
`remove_permanent()`, pulando `leave_battlefield` inteiramente.**

**1ª versão do fix (INCOMPLETA, achado durante a própria validação
desta rodada — exemplo real do que a Regra #6 do `CLAUDE.md` descreve):**
corrigi só `remove_permanent()` pra rotear o comandante pelo cemitério
de verdade antes da zona de comando. Bit-identidade em modo padrão deu
0/3000 — parecia limpo. Mas a regressão de 20.000 partidas em modo de
resiliência acusou **9/20000 comandantes presos no cemitério + 13/20000
com `commander_in_play` dessincronizado do campo de verdade**.
Investigando o log de uma seed falha, achei a causa real: **Skullclamp
tem sua PRÓPRIA morte por SBA** (`skullclamp_activation()`, linha
~2608, "+1/-1" zera a resistência de uma criatura earthbendada com 1
contador) que chama `leave_battlefield()` **DIRETO**, nunca passando
por `remove_permanent()` — e essa é só 1 de **17+ call sites reais**
de `leave_battlefield()` neste arquivo (saga, Wrenn, Trading Post,
Zuran Orb, etc.), a maioria em **MODO PADRÃO**, não resiliência. A
correção pontual em `remove_permanent()` cobria só 2 desses 17+.

**Correção real (movida pro chokepoint central):** o tratamento do
comandante foi movido pra DENTRO de `leave_battlefield()` (não mais em
`remove_permanent()`, que agora só delega, sem caso especial nenhum —
igual qualquer outra carta). Cemitério (CR 903.9a): ela entra de
verdade primeiro (disparando Ozolith/Ichor Wellspring/Haywire
Mite/Skullclamp ANTES, já checados no código antes do ponto de
inserção), só DEPOIS é removida de lá pra representar a zona de
comando. Motor#16 (`earthbend_return`): SUBSTITUIÇÃO de verdade
("return to the battlefield instead") — ela nunca chega a ficar no
cemitério nesse caso, `enter_battlefield()` já re-seta
`commander_in_play=True` pro novo Permanent, igual qualquer carta
earthbendada.

**2º achado real durante a MESMA rodada de validação (ainda a 20k
regressão, agora em modo padrão puro):** 2/20000 seeds continuavam com
`commander_in_play` dessincronizado MESMO depois do fix em
`leave_battlefield()`. Rastreei e achei uma **3ª via de saída de campo
que nunca passa por `leave_battlefield()` NEM por `remove_permanent()`**:
o ETB de bounceland (Gruul Turf/Selesnya Sanctuary, linha ~1600) faz
`state.battlefield.remove(bounced); state.hand.append(bounced.card.name)`
DIRETO. `is_land()` é dinâmico (`state.commander_in_play and
is_artifact(perm, state)` — a própria habilidade estática de Toph,
"nonland artifacts you control are lands") — se ela estiver
artefato-terreno no momento (ex. via Liquimetal Torque) e for a única
"terreno" candidata, a bounceland a escolhe e a manda pra MÃO de
verdade. **CR 903.9b** (mão/biblioteca, diferente de 903.9a) é
SUBSTITUIÇÃO de verdade: comandante que iria pra mão, dono pode
escolher zona de comando em vez disso. Corrigido no próprio ETB da
bounceland: se `bounced.card.name == COMMANDER`, vai pra zona de
comando (`commander_in_play = False`) em vez de `state.hand.append`.

**Validação (retrabalhada depois de cada achado, não só uma passada):**
compilação OK. Bit-identidade em modo padrão: **0/3000 mismatches**
com a comparação ingênua de dataclass `==` deu FALSO POSITIVO
(2996/3000 "mismatches") por identidade de classe entre 2 módulos
carregados separadamente (`Permanent`/`Card` são dataclasses — `==`
padrão do Python checa `self.__class__ is other.__class__`, que falha
sempre entre 2 imports do mesmo arquivo por caminhos diferentes) —
corrigido comparando via `dataclasses.asdict`-style, não `==` direto.
Com a comparação corrigida, bit-identidade real em modo padrão: 0/5000
inicialmente, **mas 10/20000 numa amostra maior** — divergência real e
pequena (0,05%, mesma categoria "RNG ripple esperado" do Blightsteel
Colossus/Megatron: agora que o comandante pode genuinamente sofrer
SBA/bounce que antes eram pulados, o RNG subsequente diverge). Validado
por A/B agregado em vez de bit-identidade (10.000 seeds):
`skullclamp_draws`/`motor16_recursions`/`commander_cast_count`/
`ozolith_counters`/`ozolith_moves` idênticos (efeito raro demais pra
mover a média em 10k amostras), fração de partidas terminando com o
comandante fora de campo subiu de 0,0237 pra 0,0239 (reflete os bugs de
sincronização corrigidos). Regressão de 20.000 partidas em AMBOS os
modos (padrão e resiliência), rodada de novo depois de CADA correção:
0 exceções, 0 comandantes presos no cemitério, 0 comandantes presos na
mão, 0 flags `commander_in_play` dessincronizadas — nas 3 rodadas
finais. 5 testes dirigidos: (1) `remove_permanent` via oponente; (2)
Skullclamp SBA-death via `leave_battlefield` DIRETO (achado #1); (3)
Motor#16 revivendo o comandante corretamente; (4) permanente comum
inalterado; (5) bounceland escolhendo o comandante como alvo (achado
#2) -- vai pra zona de comando, não pra mão.

**Lição confirmada em tempo real desta própria correção (Regra #6 do
`CLAUDE.md`, "auditoria carta-a-carta não pega bug de orquestração"):**
uma correção que parecia completa (compilava, passava bit-identidade
"limpa" por um teste raso, cobria os 2 únicos call sites do modo de
resiliência) escondia 2 bugs reais de cobertura incompleta que só a
regressão de 20.000 partidas em AMBOS os modos revelou — e só foram
resolvidos corretamente movendo a lógica pro chokepoint central
verdadeiro (`leave_battlefield`) em vez de remendar caso a caso.

## Modo de resiliência ganha wipe de artefato e wipe de encantamento — 2026-09-20

**Gatilho:** "Temos que incluir remoções de artefatos e encantamentos
tb: Vandalblast, Farewell, Austere Command, etc…" — raciocínio completo
(e a correção de design que se seguiu no mesmo dia) em
`megatron-tyrant-mardu/checklist-oraculo.md`.

**Implementado direto no design FINAL** (este deck recebeu a extensão
DEPOIS da correção de design, então nunca passou pela versão com
rolagens independentes): `try_smart_opponent_wipe(state, log)` único —
1 rolagem "algum wipe acontece" seguida de escolha ponderada de 1 TIPO
só (`WIPE_TYPE_WEIGHTS = {"creature": 0.4, "artifact": 0.2,
"enchantment": 0.15}`), restrita aos tipos com alvo legal em campo.

**Achado real específico deste deck (objetos `Permanent`, não strings):**
"criatura"/"artefato"/"encantamento" aqui são checados via
`is_creature_type(p, state)`/`is_artifact(p, state)`/`is_enchantment(p,
state)` — todos DINÂMICOS, respeitando o estado earthbend real do jogo
(permanentes earthbendados que viraram criatura de verdade), Mycosynth
Lattice tornando TUDO artefato, e Liquimetal temporário. Toph nunca é
artefato nem encantamento (Legendary Creature — Human Warrior Ally,
confirmado via Scryfall). Relevante aqui: Sylvan Library, Caretaker's
Talent, Earthbender Ascension, Felidar Retreat são encantamentos reais
e motores de valor de verdade.

**Validação:** modo padrão 100% bit-idêntico ao commit `ed65d72` (2.000
seeds, comparação via `repr()` dos objetos `Permanent`/`Card` — a
comparação `==` direta entre instâncias carregadas de dois módulos
Python diferentes falsamente reporta desigualdade mesmo com campos
idênticos, já que dataclass `__eq__` checa identidade de classe antes
dos campos) + regressão de 20.000 partidas em modo resiliência, 0
exceções. Teste de distribuição ponderada pura estruturalmente pulado
neste deck (exigiria construir um `state` de jogo completo com objetos
`Permanent` reais em vez de nomes-string simples) — coberto pela
regressão de 20.000 partidas sem exceção e pela mesma lógica já
validada diretamente nos outros 6 decks.

**Resultado (A/B 2000 jogos mesma seed_base):** % de jogos com pelo
menos 1 wipe de qualquer tipo sobe de 35,0% pra 56,2% (antes = commit
`ed65d72`, só wipe de criatura). Avg wipes totais por jogo: 0,416 →
0,793. 20,2% dos jogos "depois" sofrem pelo menos 1 artifact wipe,
8,6% pelo menos 1 enchantment wipe.

## Porte completo do modo de resiliência (interação de oponente) — 2026-09-20

**Gatilho:** usuário pediu direto, mesmo protocolo já aplicado a
Megatron/Ur-Dragon/Hei Bai/Markov/Ulalek: *"Agora repita este processo
para a Toph."* Este deck nunca tinha NENHUMA extensão de resiliência
antes — porte completo do zero, incorporando direto o design final já
validado (3 rodadas de correção de orquestração de turno + gate de
atenção do oponente, sem repetir o histórico).

**Este deck é estruturalmente o mais maduro dos 6 portados até agora**
— já tinha 3 peças de infraestrutura que os outros precisaram construir
do zero ou corrigir como pré-requisito:
1. **`leave_battlefield()` já existia** como chokepoint real de
   leaves-the-battlefield, com Ozolith (reciclagem de contador),
   Skullclamp (compra ao morrer equipada), Ichor Wellspring, Haywire
   Mite e Motor #16 (recursão earthbend) todos corretamente tratados.
   `remove_permanent()` (novo) só precisou tratar o caso do comandante
   (CR 903.9) e delegar o resto — sem reinventar nenhuma cascata de
   gatilho do zero, diferente do Markov.
2. **`state.life_total` já existia** (começa em 40, já usado por Sylvan
   Library) — reusado como alvo do ataque de oponente, sem precisar de
   campo novo (diferente dos outros 5 decks).
3. **A taxa de comandante já existia** (`commander_cast_count`,
   `commander_effective_mv` = MV base + 2×contador) — já implementada e
   correta, sem precisar de fix (diferente do Ulalek, que não tinha
   taxa nenhuma).

**Diferença estrutural real que exigiu adaptação de design:**
`state.battlefield` é uma lista de objetos `Permanent` (com uid,
tapped, counters, earthbent...), não nomes de carta crus — "é criatura
agora" (`is_creature_type`) é **dinâmico por instância**: earthbend
pode transformar um permanente NÃO-criatura numa criatura de verdade,
então a mesma carta pode ou não ser um alvo válido de wipe dependendo
do estado real daquela cópia específica. Todas as 7 categorias de
interação operam sobre objetos `Permanent`, não sobre strings (diferente
dos outros 5 decks, que usam nomes crus).

**Achado real ao delegar pra `leave_battlefield`:** como esse
chokepoint já dispara Motor #16 (recursão earthbend) corretamente pra
QUALQUER causa de morte (não só sacrifício próprio), o modo de
resiliência **aumenta** a métrica de recursões via Motor#16 (1,29→2,32
no comparativo abaixo) em vez de diminuir como as outras métricas —
comportamento correto, não um bug: mais eventos de morte reais
(vindos de wipe/remoção de oponente) alimentam um motor de recursão que
já reage a "morrer" de forma agnóstica à causa, exatamente como o
oráculo real do Motor #16 funciona.

**`INTERACTION_ENGINE_PRIORITY` curada** (motor recorrente de valor):
Ultron Artificial Malevolence, The Ozolith, Skullclamp, Wrenn and
Realmbreaker, Caretaker's Talent, Conduit of Worlds, Kodama of the East
Tree, Sylvan Library, Zuran Orb, Bristly Bill Spine Sower. Toph fica de
fora de propósito — já tem categoria dedicada (counterspell no cast) e
remoção não a mata de verdade mesmo.

**Validação:**
- Modo padrão confirmado **100% bit-idêntico** ao HEAD anterior — 5.000
  seeds comparadas campo a campo (36 métricas por seed), 0 divergências.
- Regressão de 20.000 partidas em modo resiliência, 0 exceções.
- Testes dirigidos: comandante removido vai pra zona de comando (nunca
  cemitério); custo de recast reflete a taxa pré-existente; remoção de
  criatura nomeada delega corretamente pra `leave_battlefield` (Ozolith
  recicla contadores de uma morte causada por oponente); token
  rastreado como `Permanent` real é removido corretamente; taxa de
  ataque pós-wipe cai pra ~13,5% da taxa base (~ fator 0,15 esperado);
  recast completo testado end-to-end via `main_phase` com mana
  suficiente.
- `run_batch_with_interaction` (2000 jogos): avg ataques sofridos 1,03,
  avg board wipes 0,40 (34,5% das partidas), avg counterspells 0,10,
  avg vida final 35,43, Toph recastada após remoção em 28,2% das
  partidas — próximo do Ulalek (30,1%), consistente com ambas
  resolvendo cedo (turno 3,55-4,21 em média), sobrando bastante tempo
  de jogo pra serem removidas e recompradas.

## Auditoria oráculo-por-oráculo completa — 2026-09-14

Nova rodada de auditoria, no mesmo padrão das já concluídas em outros 11
decks nesta sessão (autorização geral do usuário para implementar TODAS
as habilidades faltando/parciais em todo deck do repositório). Este deck
já tinha passado por 3 rodadas de auditoria cláusula-a-cláusula em
2026-09-01/02 (ver seção abaixo, "Compilação final" e `goldfish-log.md`)
— as 189 cláusulas do oráculo real já tinham sido conferidas uma a uma.
Esta rodada procurou especificamente os 2 padrões de bug mais comuns
achados nos outros 11 decks desta sessão (tag fantasma sem dispatch, e
implementação PARCIAL — só metade do oráculo real da carta tem código) em
vez de repetir a compilação clausula-a-clausula já feita. Lendo o arquivo
inteiro (2724 linhas) e comparando contra o oráculo real via Scryfall
(`cards/named?fuzzy=`), achei **2 gaps reais** que as 3 rodadas anteriores
tinham deixado passar:

1. **Skullclamp estava com o oráculo ERRADO no código.** O comentário e a
   tag (`combat_dependent`) refletiam a antiga habilidade ativada
   ("{T}, Sacrifice: Draw two cards") — mas a Wizards deu errata nessa
   carta em 2023: o oráculo ATUAL (confirmado ao vivo via Scryfall) é
   `Equipped creature gets +1/-1. Whenever equipped creature dies, draw
   two cards. Equip {1}` — um **gatilho de morte**, que não exige combate
   nenhum, só que a criatura equipada morra por qualquer motivo. Isso é
   exatamente o tipo de "morte barata sem oponente" que este simulador já
   sabe modelar muito bem via Motor #16 (terreno earthbendado com
   `earthbend_return=True` sempre volta tapped quando morre) — earthbend
   de 1 (Badgermole Cub/Bumi ETB) dá um terreno-criatura 1/1; equipar
   Skullclamp nele (+1/-1 → 2/0) mata pela SBA de resistência 0 na hora,
   dispara o gatilho (compra 2 cartas) e o terreno volta de graça no
   mesmo evento. Implementado em `skullclamp_activation()` (chamada em
   `main_phase()`) + hook de morte em `leave_battlefield()`. Terrenos com
   2+ contadores sobrevivem ao equip mas continuam "equipados" — se Zuran
   Orb estiver em campo (sacrifica todo terreno earthbendado
   incondicionalmente, já implementado), o mesmo alvo morre mais tarde no
   turno e dispara o Skullclamp também. Removida a tag `combat_dependent`
   de Skullclamp (substituída por `equip_death_draw`, decorativa como o
   resto do arquivo — dispatch por nome) e do texto do metric #10 em
   `run_batch()`, já que a carta deixou de ser opponent/combat-dependent
   de verdade.
2. **Field of the Dead disparava sem a própria carta estar em campo.**
   Em `landfall_trigger()`, TODO outro efeito de landfall do arquivo está
   dentro do loop `for p in battlefield: if p.card.name == "X": ...`
   (exige o permanente real em campo) — menos o gatilho "7+ terrenos com
   nomes diferentes → Zombie 2/2", que era checado **incondicionalmente**
   fora desse loop, só olhando `distinct_land_names(state) >= 7` sem
   checar se Field of the Dead (a própria fonte da habilidade) estava na
   mesa. Resultado real medido: **83% dos jogos "ligavam" o gatilho e
   criavam Zombies mesmo em partidas onde Field of the Dead nunca tinha
   sido comprado** (fácil bater 7 nomes distintos de terreno com os
   artefatos-terreno da própria Toph). Corrigido com
   `has_card(state, "Field of the Dead")` como guarda, mesmo padrão já
   usado por Horizon Explorer/Spelunking para suas próprias estáticas.

**Validação:** script dedicado (`test_fixes.py`, arquivado no scratchpad
da sessão) prova as 4 asserções — Field of the Dead não dispara sem estar
em campo (e dispara normalmente quando entra), Skullclamp mata um alvo de
1 contador e compra 2 (com o Motor#16 devolvendo o terreno tapped),
Skullclamp num alvo de 2+ contadores sobrevive ao equip mas ainda dispara
quando o Zuran Orb sacrifica esse mesmo alvo depois, e a tag de Skullclamp
não conta mais como `combat_dependent`. Rodado contra o código ANTES da
correção (`git stash`): o teste do Field of the Dead falha exatamente como
esperado (`AssertionError: BUG: fired without Field of the Dead in play`),
confirmando que o bug era real e não uma alegação. Regressão de 20.000
partidas (seeds 9600000–9619999), 0 exceções. `n=2000`, seed 9500000,
antes→depois (ver `goldfish-log.md` para a tabela completa): tokens de
Field of the Dead caem de 5,55/jogo (83% dos jogos) para 0,84/jogo (14,1%
dos jogos) — a taxa correta bate com a chance real de comprar essa carta
singleton em 8 turnos; tokens totais caem de 15,47 para 10,77 (removendo o
excesso fabricado); Skullclamp passa a contribuir 0,027 compras/jogo (2,6%
dos jogos) que antes eram zero.

Nenhuma outra clausula das 189 já auditadas mudou de status nesta rodada
— os 2 achados acima são adicionais, não substituições.

---

# Checklist cláusula-a-cláusula — Toph, the First Metalbender

Pedido direto do usuário (2026-09-01), depois da 2ª partida manual achar mais
um bug que a auditoria de oráculo tinha deixado passar: *"Pra que eu peço
para vc checar tudo se vc ainda não compila TODAS AS HABILIDADES?"*

As duas rodadas de auditoria anteriores (registradas no docstring de
`toph_goldfish_v1.py` e no `goldfish-log.md`) verificavam **"a carta tem
dispatch?"** — não **"toda frase do oráculo real tem dispatch?"**. Essa
diferença é exatamente onde os bugs escaparam duas vezes.

Este arquivo quebra as 100 cartas da lista (99 + comandante) em **189
cláusulas individuais** — uma por frase/parágrafo do oráculo real, buscado
ao vivo via Scryfall (`POST /cards/collection`, não por memória) — e marca
o status de cada uma contra o código atual, verificado por leitura/grep do
arquivo, não por recordação. É um artefato persistente, não uma alegação:
qualquer um pode abrir `toph_goldfish_v1.py` e conferir cada linha citada
abaixo.

**Legenda:**
- ✅ **Implementado** — efeito real no código, local citado.
- 📊 **N/A estrutural** — não produz número neste modelo por decisão de
  arquitetura documentada (sem P/T, sem combate real, sem oponente) — não
  é omissão, é limite conhecido do simulador (não uma decisão que eu tomei
  sobre "vale a pena").
- 📝 **Documentado, fora de escopo** — achado real, decisão explícita de
  não implementar por motivo genuinamente estrutural (não "eu achei que
  não valia a pena").
- 🐛 **Corrigido nesta rodada** — era um bug real, corrigido durante esta
  própria compilação (2026-09-01).

**Atualização 2026-09-01 (2ª rodada, mesmo dia):** o usuário cortou a
prática de eu decidir por conta própria que uma habilidade "não vale a
pena" e por isso nunca implementá-la — *"Não quero que vc decida se a
habilidade vai ativar ou não, quero que vc compile TUDO e acrescente nas
simulações, SEMPRE."* Toda cláusula que estava 📝 por julgamento MEU de
valor (não por impossibilidade estrutural real) foi implementada: Iron
Spider (as 2 habilidades), Fountainport (as 2 que faltavam), The Great
Henge (gatilho real, não mais proxy), Zuran Orb, Wrenn +1/-7, Liquimetal
Coating/Torque, Conduit of Worlds (reanimação), Bala Ged Recovery (face
sorcery). As linhas afetadas abaixo foram atualizadas para ✅ com a nota
"(2026-09-01, 2ª rodada)". As únicas que continuam 📝/📊 agora são
genuinamente estruturais (sem P/T, sem oponente/combate real, ou
dependem de custo alternativo que exigiria reestruturar `ctype` — ver
notas específicas de cada uma). Também corrigido nesta rodada, achado
pela própria pergunta do usuário: Ultron sob Mycosynth Lattice checava o
`ctype` estático em vez de `is_artifact()` dinâmico — não disparava para
permanentes não-artefato convertidos por Mycosynth. Ver `goldfish-log.md`
pros números completos.

**Atualização 2026-09-01 (3ª rodada, mesmo dia):** usuário perguntou "Krang
está correto no modelo?". As 2 cláusulas do próprio Krang (voo/atropelar/
indestrutível/haste, dele e concedido) já estavam corretas (📊, estrutural,
sem combate real). Mas investigar a pergunta a fundo achou um bug adjacente
real: **a regra do lendário nunca era checada em lugar nenhum do código**.
Krang é `Legendary Artifact Creature` de verdade (confirmado via Scryfall,
não por memória) — junto com mais 6 artefatos não-token da lista (Mox Opal,
The Great Henge, Iron Spider Stark Upgrade, The Ozolith, The Stasis Coffin,
o próprio Ultron). Se Ultron copiasse qualquer um desses 7 enquanto o
original já está em campo, o token ficava em campo lado a lado com o
original — estado de jogo ilegal (deveria sacrificar um dos dois na hora).
Corrigido em duas camadas: (1) `ultron_trigger()` agora recusa copiar
qualquer permanente com a tag `legendary` — nenhum dos 7 tem ETB modelado,
então o token morreria garantido pela regra do lendário sem nenhum valor,
e nenhum piloto racional paga `{2}` por isso (mesmo princípio de "sem alvo
legal, habilidade não faz nada", não julgamento de valor da habilidade em
si); (2) `enter_battlefield()` ganhou uma checagem genérica de regra do
lendário como backstop (mantém o permanente mais antigo, sacrifica o(s)
mais novo(s)) — cobre qualquer outro caminho futuro que possa duplicar um
nome lendário (ex: Conduit of Worlds reanimando do cemitério). Testado
isoladamente (3 cenários: Ultron recusa copiar Krang; duplicata forçada é
corrigida pelo backstop mantendo o original; card não-lendário como
Liquimetal Torque continua copiável normalmente) e em regressão de 20.000
partidas (0 erros). `legend_rule_sacrifices` fica em 0,0000 no `run_batch`
real (n=3000) porque a recusa em `ultron_trigger()` já previne o problema
antes de precisar do backstop — o próprio dado confirmando que a correção
funciona, não uma alegação.

---

## Terrenos básicos e triviais (sem cláusula não-trivial)

Forest, Mountain, Plains, Snow-Covered Forest, Snow-Covered Mountain,
Snow-Covered Plains — `{T}: Add` mana básico. ✅ Coberto genericamente por
`total_mana()` (todo `ctype=="land"` soma 1). Everywhere Token / Forest
Dryad Token — tokens customizados (Overlord/Awaken the Woods), sem carta
real no Scryfall, N/A por definição.

---

## Cartas com cláusula única

| Carta | Cláusula | Status | Onde |
|---|---|---|---|
| Arcane Signet | `{T}`: mana de qualquer cor da identidade | ✅ | tag `rock_any`, `total_mana()` |
| Arid Mesa | Pay 1 life, Sac: busca Mountain/Plains | ✅ | `play_land()`, `FETCH_POOLS`, custo de vida corrigido 2026-09-01 |
| Command Tower | `{T}`: mana de qualquer cor da identidade | ✅ | tag `rock_any` |
| Council's Judgment | Vote/exile permanente | 📊 | `opponent_dependent`, contado em `interaction_plays` |
| Crucible of Worlds | Jogar terrenos do cemitério | ✅ | `play_land()`, achado 2026-08-31 |
| Enlightened Tutor | Busca artefato/encantamento pro topo | 🐛 | `resolve_instant_sorcery()`, corrigido 2026-09-01 (estava 100% ausente) |
| Erode | Destroy target creature/pw | 📊 | `removal`, contado em `interaction_plays` |
| Esper Sentinel | Draw se oponente não paga | 📊 | `opponent_dependent`, contado |
| Great Divide Guide | Fixação de cor (terrenos/Aliados) | 📊 | fixação pura, sem efeito no modelo genérico de mana (precedente 2026-08-28) |
| Heroic Intervention | Hexproof/indestructible | 📊 | `protection_unused`, contado |
| Ichor Wellspring | Draw ao entrar ou morrer | ✅ | `apply_etb()` + `leave_battlefield()` |
| Krark-Clan Ironworks | Sac artefato: `{C}{C}` | ✅ | `work_recurring_artifact_loop()` |
| Lotus Cobra | Landfall: mana de qualquer cor | ✅ | tag `landfall_mana` |
| Mishra's Bauble | `{T}`,Sac: draw agendado | 🐛 | `work_recurring_artifact_loop()`, corrigido 2026-09-01 (nunca disparava — só virava mana pro KCI) |
| Mox Opal | Metalcraft: mana qualquer cor | ✅ | tag `rock_metalcraft` |
| Nissa, Resurgent Animist | Landfall: mana + dig no 2º | ✅ | tags `landfall_mana`+`landfall_dig_2nd` |
| Planar Engineering | Sac 2 terrenos, busca 4 básicas tapped | ✅ | `resolve_instant_sorcery()` |
| Prismatic Omen | Fixação (todo tipo básico) | 📊 | fixação pura, sem efeito no modelo (precedente 2026-08-28) |
| Scute Swarm | Landfall: token ou cópia (6+ terrenos) | ✅ | tag `landfall_token_or_copy` |
| Sol Ring | `{T}`: `{C}{C}` | ✅ | tag `rock2` |
| Strionic Resonator | Copia triggered ability alvo | 📝 | única exceção que continua fora de escopo após a 2ª rodada (2026-09-01): só earthbend, não qualquer trigger — diferente das outras, essa não é "ativar ou não" mas "escolher QUAL dentre N tipos de gatilho copiar", exigiria interceptar todo ponto de trigger do arquivo com uma decisão de valor nova, não uma função isolada |
| Swords to Plowshares | Exile target creature | 📊 | `removal`, contado |
| Sylvan Library | Draw 2 extra, paga vida ou devolve | ✅ | `play_turn()`, draw step |
| Yavimaya, Cradle of Growth | Todo terreno é Forest | 📊 | fixação pura (precedente 2026-08-28) |
| Zuran Orb | Sac terreno: 2 de vida | ✅ | `zuran_orb_activation()` (2026-09-01: emergência vida<10; 2026-09-02, usuário apontou: terreno earthbendado com `earthbend_return=True` NÃO é perda real — sacrifica sempre, volta via Motor#16 tapped, retrigger de ETB de graça, ex. Talon Gates of Madara) |

---

## Ashaya, Soul of the Wild

1. P/T = terrenos controlados — 📊 sem P/T rastreado (docstring), não modificável.
2. Criaturas não-token são Forest lands — ✅ `is_land()`.

## Avatar Kyoshi, Earthbender

1. Hexproof durante seu turno — 📊 combate não modelado, sem efeito numérico.
2. Início de combate: earthbend 8, depois destapa o terreno — ✅ `combat_step()` (fixado 2026-09-01: antes dependia de atacante elegível existir; faltava o "then untap").

## Awaken the Woods

1. Cria X tokens Forest Dryad — ✅ `resolve_instant_sorcery()` (fixado 2026-09-01: X mínimo forçado em 1 e nunca pago; agora mínimo 0, pago de verdade).

## Ba Sing Se

1. Enters tapped unless básica em campo — ✅ `resolve_land_enters_tapped()` (fixado 2026-09-01).
2. `{T}`: Add G — ✅ genérico (`total_mana`, `is_land`).
3. `{2}{G},{T}`: Earthbend 2, sorcery — ✅ `main_phase()`.

## Badgermole Cub

1. ETB: earthbend 1 — ✅ `apply_etb()`.
2. Toda criatura tapada por mana soma +1 G extra — ✅ `total_mana()` (fixado 2026-09-01, combinado com Enduring Vitality).

## Bala Ged Recovery // Bala Ged Sanctuary

1. Face sorcery (recursão de cemitério) — ✅ `bala_ged_recovery_spell_mode()` (2026-09-01, 2ª rodada) — contorna a limitação de "1 `ctype` por carta" com uma função dedicada que conjura a carta pela face sorcery quando em mão, `not conduit_lockout`, mana ≥ 3 e o land-drop do turno já usado (condição que evita competir pela face terreno).
2. Enters tapped — ✅ `resolve_land_enters_tapped()`.
3. `{T}`: Add G — ✅ genérico.

## Bountiful Promenade

1. Enters tapped unless 2+ oponentes — 📊 sempre verdade numa mesa real de Commander (3 oponentes) — destapado por padrão já é o resultado correto.
2. `{T}`: Add G ou W — ✅ genérico.

## Bridgeworks Battle // Tanglespan Bridgeworks

1. Face sorcery (fight) — 📊 exige criatura de OPONENTE real pra mirar — impossível modelar sem inventar estado alheio (Regra 1).
2. Pay 3 life ou enters tapped — ✅ `resolve_land_enters_tapped()`, `ENTERS_TAPPED_PAYABLE_LIFE`.
3. `{T}`: Add G — ✅ genérico.

## Bristly Bill, Spine Sower

1. Landfall: +1/+1 counter em target creature — ✅ `landfall_trigger()` (fixado 2026-09-01: mirava `best_earthbend_target`, que escolhe terreno, não necessariamente criatura — alvo ilegal. Agora `best_creature_target()`).
2. `{3}{G}{G}`: dobra contadores — ✅ `try_bristly_bill_double()`.

## Bumi, Eclectic Earthbender

1. ETB: earthbend 1 — ✅ `apply_etb()`.
2. Ataca: +2 contadores em cada land creature — ✅ `combat_step()` (auto-ataque, gate correto confirmado).

## Canopy Vista / Cinder Glade

1. Mana dual — ✅ genérico.
2. Enters tapped unless 2+ básicas — ✅ `resolve_land_enters_tapped()` (fixado 2026-09-01).

## Caretaker's Talent

1. Reminder de Class (level up é sorcery) — ✅ timing respeitado (`main_phase`).
2. Token entra: draw 1x/turno — ✅ `create_token()`.
3-4. `{W}`: nível 2, copia token alvo — ✅ `caretaker_talent_levelup()` (limitação: só dispara contra token real como `Permanent`, não os abstraídos como contador).
5-6. `{3}{W}`: nível 3, anthem +2/+2 — ✅ nível concedido; 📊 anthem sem P/T pra modificar.

## Conduit of Worlds

1. Jogar terrenos do cemitério — ✅ `play_land()`.
2. `{T}`: reanima permanente do cemitério (trava resto do turno) — ✅ `conduit_of_worlds_reanimate()` (2026-09-01, 2ª rodada) — ativa quando `spells_cast_this_turn == 0` e (alvo está em `ARTIFACT_TUTOR_PRIORITY` OU mão não tem nada castável no turno); seta `conduit_lockout = True`, que agora trava de verdade todo o resto de `main_phase()` (loop ganancioso, Kodama-hold, loop do emblema Wrenn) — sem mais necessidade de dado A/B dedicado, a decisão "reanimar vs. guardar mana" já é resolvida pela própria condição de gatilho.

## Dryad of the Ilysian Grove

1. Land drop extra — ✅ `play_land()` (fixado 2026-08-31: tag nunca tinha dispatch).
2. Terrenos são todo tipo básico — 📊 fixação pura, mesmo precedente de Great Divide Guide/Prismatic Omen/Yavimaya.

## Earth Kingdom General

1. ETB: earthbend 2 — ✅ `apply_etb()`.
2. Contador em criatura → pode ganhar vida (1x/turno) — ✅ `apply_earthbend()` → `maybe_earth_kingdom_general_lifegain()` (fixado 2026-09-01; cobre a maioria dos caminhos de contador, não todos — ver docstring da função).

## Earthbender Ascension

1. ETB: earthbend 2, busca básica tapped — ✅ `apply_etb()` (fixado 2026-09-01: só o earthbend estava lá, faltava a busca).
2. Landfall: quest counter, 4+ → +1/+1 em target creature | trample | — ✅ `landfall_trigger()` (alvo corrigido pra `best_creature_target`); trample é combate, 📊 sem efeito.

## Earthbending Student

1. ETB: earthbend 2 — ✅ `apply_etb()`.
2. Land creatures têm vigilance — 📊 combate, sem efeito numérico.

## Earthshape

1. Earthbend 3, depois hexproof/indestructible condicional — ✅ earthbend implementado; 📊 proteção sem efeito (combate).

## Enduring Vitality

1. Vigilance — 📊 combate.
2. Criaturas têm `{T}`: mana qualquer cor — ✅ `total_mana()`, tag `creature_mana_any`.
3. Morre → volta como encantamento (persist) — 📝 só alcançável via Ashaya+earthbend (combinação rara, ~9% dos jogos) e colidiria com o próprio retorno do Motor #16 (2 replacement/return effects na mesma morte) — interação genuinamente complexa pra um caminho raro, risco de bug novo maior que o ganho.

## Felidar Retreat

1-3. Landfall, modal: token 2/2 OU +1/+1 em cada criatura — ✅ `landfall_trigger()` (fixado 2026-09-01: era 1 alvo com fallback, agora modal real).

## Field of the Dead

1. Enters tapped — ✅ `resolve_land_enters_tapped()` (fixado 2026-09-01: faltava a tag inteira).
2. `{T}`: Add C — ✅ genérico.
3. 7+ terrenos distintos → Zombie 2/2 — ✅ `landfall_trigger()`, `distinct_land_names()`.

## Fountainport

1. `{T}`: Add C — ✅ genérico.
2. `{2},{T}`,Sac token: draw — ✅ `fountainport_sac_draw()` (fixado 2026-09-01; limitação: só token real como `Permanent`).
3. Fish token — ✅ `fountainport_abilities()` (2026-09-01, 2ª rodada) — {3}+1 de vida: cria Fish 1/1.
4. Treasure via `{4}` — ✅ `fountainport_abilities()` (2026-09-01, 2ª rodada) — {4}: cria Treasure.

## Germination Practicum

1. +2/+2 counters em cada criatura — ✅ `resolve_instant_sorcery()`.
2. Paradigm (recast grátis todo 1º main phase seguinte) — ✅ `main_phase()` (fixado 2026-09-01: nunca era modelado).

## Gruul Turf / Selesnya Sanctuary

1. Enters tapped — ✅ `resolve_land_enters_tapped()` (fixado 2026-09-01).
2. Devolve um terreno (mandatório) — ✅ `apply_etb()` (fixado 2026-09-01, achado via Partida manual #1: sem outro terreno, devolve a si mesma).
3. `{T}`: Add RG / GW — ✅ genérico.

## Haywire Mite

1. Morre: ganha 2 de vida — ✅ `leave_battlefield()`.
2. `{G}`,Sac: exile artefato/encantamento não-criatura — 📊 `opponent_dependent`, contado.

## Horizon Explorer

1. Terrenos entram destapados (estática) — ✅ `resolve_land_enters_tapped()` (fixado 2026-09-01: nunca implementada, sobrepõe todas as condicionais de enters-tapped).
2. Ataca jogador: cria Lander token — ✅ `combat_step()` (fixado 2026-09-01: tratado como auto-ataque, devia ser "whenever you attack").

## Inventors' Fair

1. Upkeep: 3+ artefatos → +1 vida — ✅ `play_turn()`.
2. `{T}`: Add C — ✅ genérico.
3. `{4},{T}`,Sac: busca artefato pra mão (3+ artefatos) — 🐛 `inventors_fair_tutor()`, corrigido 2026-09-01 (lacuna pura, nem implementada nem documentada como fora de escopo antes).

## Iron Spider, Stark Upgrade

1. Vigilance — 📊 combate.
2. `{T}`: +1/+1 em artefato-criatura/Vehicle — ✅ `iron_spider_abilities()` (2026-09-01, 2ª rodada) — contador +1/+1 em massa nas criaturas-artefato.
3. `{2}`,remove 2 contadores: draw — ✅ `iron_spider_abilities()` (2026-09-01, 2ª rodada).

## Jetmir's Garden

1. Mana tri-color — ✅ genérico.
2. Enters tapped — ✅ `resolve_land_enters_tapped()` (fixado 2026-09-01).
3. Cycling `{3}` — 📝 modo alternativo de uso (descartar por carta em vez de jogar como terreno) — mesma família de mecanismo de custo/modo alternativo não suportado pela arquitetura de `ctype` único por carta (documentado agora nesta compilação; nunca fazia diferença prática dado o piso de terrenos do deck).

## Kodama of the East Tree

1. Reach — 📊 combate.
2. Cheat permanente da mão — ✅ `kodama_trigger()`.
3. Partner — 📊 mecânica de 2 comandantes, não aplicável (Toph é comandante único nesta lista).

## Krang, Utrom Warlord

1-2. Keywords de combate (voo/trample/indestructible/haste, próprio e concedido) — 📊 combate; tag `combat_dependent` contada em `interaction_plays` (achado 2026-09-01, antes sem número nenhum). **Correto e completo em si** — mas investigar essa carta (pergunta direta do usuário) achou um bug adjacente real: Krang é `Legendary Artifact Creature`, e a regra do lendário nunca era checada em lugar nenhum do simulador, então Ultron copiando Krang criava um estado ilegal (2 Krangs em campo). Corrigido em `ultron_trigger()` (recusa copiar lendário) + `enter_battlefield()` (backstop da regra do lendário) — ver "Atualização 2026-09-01 (3ª rodada)" no topo deste arquivo.

## Lightning Greaves

1. Haste/shroud — 📊 `protection_unused`, contado.
2. Equip `{0}` — 📊 equip nunca modelado (sem combate, sem motivo de equipar).

## Liquimetal Coating / Liquimetal Torque

1. `{T}`: Add C (só Torque) — ✅ tag `rock1`.
2. `{T}`: alvo vira artefato até o fim do turno — ✅ `liquimetal_activation()` (2026-09-01, 2ª rodada) — implementado via `temp_artifact_until_turn` (campo por instância em `Permanent`, com expiração real checada em `is_artifact()`); resolve a limitação antiga de "`ctype` fixo por carta" citada na Partida manual #2. Gatilho: existe algum permanente não-terreno/não-artefato pra converter (prioriza criatura), com `commander_in_play`.

## Mossborn Hydra

1. Trample — 📊 combate.
2. ETB com 1 contador — ✅ `apply_etb()`.
3. Landfall: dobra contadores — ✅ `landfall_trigger()`.

## Mycosynth Lattice

1. Todo permanente é artefato — ✅ `is_artifact()`, `mycosynth_in_play`.
2. Cartas fora do campo são incolores — 📊 modelo sem cor.
3. Mana gasto como qualquer cor — 📊 modelo sem cor (mesmo modelo genérico de mana de todo o simulador).

## Oblivion Stone

1-2. Fate counter, depois wipe assimétrico — 📝 mesma decisão do Ondu Inversion: sem oponente real, o "proteger com fate counter primeiro" não tem alvo adversário que valha destruir — jogada irracional pra esse deck (Regra 1).

## Ondu Inversion // Ondu Skyruins

1. Face sorcery: wipe simétrico — 📝 destruiria o próprio board pra ganho zero sem oponente (Regra 1).
2. Enters tapped — ✅ `resolve_land_enters_tapped()`.
3. `{T}`: Add W — ✅ genérico.

## Oswald Fiddlebender

1. Sac artefato, tutora artefato mv+1 — 🐛 `oswald_fiddlebender_tinker()`, corrigido 2026-09-01 (estava 100% ausente).

## Overlord of the Hauntwoods

1. Impending (custo alternativo) — 📝 arquitetura de `mv` fixo por carta, mesma família do Bestow/Affinity/Talon Gates `{4}`.
2. ETB ou ataca: cria Everywhere token — ✅ `apply_etb()` + `combat_step()` (metade "ou ataca" corrigida 2026-09-01 — nunca disparava).

## Sapling Nursery

1. Affinity for Forests (custo alternativo) — 📝 arquitetura de `mv` fixo.
2. Landfall: Treefolk 3/4 — ✅ `landfall_trigger()`, tag `landfall_token`.
3. `{1}{G}`,exile: indestructible — 📊 proteção, sem efeito numérico (combate).

## Spelunking

1. ETB: draw + land da mão pro campo (+ vida condicional a Cave, N/A — nenhuma na lista) — ✅ `apply_etb()` (fixado 2026-09-01: só a compra estava lá).
2. Terrenos entram destapados (estática) — ✅ `resolve_land_enters_tapped()` (fixado 2026-09-01, mesma mecânica do Horizon Explorer).

## Spire Garden

1. Enters tapped unless 2+ oponentes — 📊 sempre verdade numa mesa real (mesmo caso de Bountiful Promenade).
2. Mana dual — ✅ genérico.

## Springheart Nantuko

1. Bestow (custo alternativo) — 📝 arquitetura de `mv` fixo.
2. Criatura encantada +1/+1 — 📊 N/A, Bestow não modelado.
3. Landfall: token (sempre o fallback 1/1 Insect, nunca a cópia — consequência direta do Bestow não modelado) — ✅ `landfall_trigger()`, comentário adicionado 2026-09-01.

## Stomping Ground / Temple Garden

1. Mana dual — ✅ genérico.
2. Pay 2 life ou enters tapped — ✅ `resolve_land_enters_tapped()` (fixado 2026-09-01: nunca pagavam nada).

## Strip Mine

1. `{T}`: Add C — ✅ genérico.
2. Sac: destrói terreno alvo — 📝 opponent-dependent, sem razão de mirar o próprio terreno (Regra 1).

## Sword of Feast and Famine / Skullclamp

1-3. Buffs/gatilhos de equipamento — 📊 `combat_dependent`, contado em `interaction_plays` (achado 2026-09-01); equip nunca modelado (sem motivo sem combate).

## Talon Gates of Madara

1. ETB: phase out em criatura alvo — 🐛 corrigido 2026-09-02 (usuário
   apontou). A nota anterior ("sem bom alvo sem oponente") só considerava
   o ETB como remoção ofensiva — mas "up to one target creature" não
   exige alvo alheio: protege a própria criatura mais valiosa
   (comandante primeiro, senão a de maior MV). Implementado de verdade
   em `apply_etb()`, contado em `talon_gates_protections` (mesma
   convenção de "protection_unused, contado" já usada pra Teferi's
   Protection/Heroic Intervention/Lightning Greaves — sem oponente real,
   não há dano/remoção concreta pra medir prevenida, mas o evento em si
   é real e contado). Combinado com earthbend (Motor#16: "when it dies
   or is exiled, return it to the battlefield tapped" — se este próprio
   terreno virar criatura via earthbend e depois for removido, volta e
   dispara o ETB de novo, protegendo outra criatura) — validado com
   teste unitário dedicado confirmando a recorrência via `leave_battlefield()`.
   A MAGNITUDE de quantas vezes isso recorre de verdade é
   opponent-dependent (só há sac-outlet nesta lista pra artefatos via
   Krark-Clan Ironworks — Talon Gates não é artefato — então sem um
   oponente destruindo a criatura earthbendada, o loop não gira sozinho
   neste goldfish solo; mesma classe estrutural de todo o resto da
   sessão, não um limite específico desta carta).
2-3. Mana `{T}`/`{1}{T}` qualquer cor — ✅ tag `rock_any_paid`.
4. `{4}`: joga da mão sem land-drop (custo alternativo) — 📝 arquitetura de `mv` fixo.

## Tannuk, Memorial Ensign

1. Landfall: dano a oponentes (N/A) + draw no 2º — ✅ `landfall_trigger()`; dano 📊 sem oponente real.

## Teferi's Protection

1. Proteção total, phase out — 📊 `protection_unused`, contado.
2. Exile a própria carta (em vez de ir pro cemitério) — 📝 zero impacto funcional neste modelo (nada distingue as duas zonas pra instant/sorcery aqui) — cosmético.

## The Great Henge

1. Custo reduzido pelo maior poder — 📝 exigiria P/T rastreado (docstring: deliberadamente não rastreado) — arquitetura, não omissão.
2. `{T}`: Add GG, ganha 2 vida — ✅ tag `rock2life`.
3. Criatura não-token entra: +1/+1 + draw — ✅ `enter_battlefield()` (2026-09-01, 2ª rodada) — gatilho real e repetido pra toda criatura não-token que entra enquanto o Henge está em campo (substitui o proxy antigo, que só disparava no próprio ETB do Henge).

## The Ozolith

1. Recicla contadores de criatura que morre — ✅ `leave_battlefield()`.
2. Início de combate: redistribui contadores pra criatura alvo — ✅ `combat_step()` (fixado 2026-09-01: nunca tinha dispatch, só acumulava).

## The Stasis Coffin

1. `{2},{T}`,exile: proteção total — ✅ `work_recurring_artifact_loop()` (efeito de proteção 📊 sem número, mas a ativação+exílio+retorno via Motor#16 são reais).

## Tireless Provisioner

1. Landfall: Food ou Treasure — ✅ `landfall_trigger()`, tag `landfall_token`.

## Toph, Earthbending Master

1. Landfall: experience counter — ✅ `landfall_trigger()`, tag `landfall_experience`.
2. Ataca: earthbend X=experiência — ✅ `combat_step()` (fixado 2026-09-01: tratado como auto-ataque, devia ser "whenever you attack" do jogador).

## Toph, Greatest Earthbender

1. ETB: earthbend X=mana gasto — ✅ `apply_etb()` (custo fixo, sem X real na carta — X sempre = `mv`).
2. Land creatures têm double strike — 📊 combate.

## Toph, the First Metalbender (comandante)

1. Artefatos não-token são terrenos — ✅ `is_land()`.
2. Fim do turno: earthbend 2 — ✅ `end_step()`.

## Ultron, Artificial Malevolence

1. Copia artefato não-token que entra; se não-criatura, vira 2/2 — ✅ `ultron_trigger()` (fixado 2026-09-01, achado via Partida manual #2: token nunca virava criatura de verdade; campo `forced_creature` por instância).

## Unstable Obelisk

1. `{T}`: Add C — ✅ tag `rock1`.
2. `{7},{T}`,Sac: destrói permanente alvo — ✅ `work_recurring_artifact_loop()`.

## Urza's Saga

1-4. Capítulos I/II/III (mana, Construct, tutor+sacrifício) — ✅ `urza_saga_advance()` (implementado 2026-08-31, corrigido nesta sessão o mal-entendido "custa mana pra avançar" — só a habilidade concedida no cap. II custa `{2}`, o avanço em si é grátis).

## Windswept Heath / Wooded Foothills

1. Pay 1 life, Sac: busca Forest/Plains ou Mountain/Forest — ✅ `play_land()`, `FETCH_POOLS`.

## Wrenn and Realmbreaker

1. Fixação (terrenos têm mana qualquer cor) — 📊 fixação pura, tag `rock_all_lands_any` morta por design (mesmo precedente de Great Divide Guide).
2. `+1`: terreno vira 3/3 até o próximo turno — ✅ `wrenn_loyalty_ability()` (2026-09-01, 2ª rodada) — via `temp_creature_until_turn`; P/T em si continua não-rastreado (arquitetura), mas o efeito "vira criatura" agora é real e legal, escolhido quando `best_creature_target(state) is None` (sem alvo de criatura legal em campo).
3. `−2`: mill 3, recupera permanente — ✅ `wrenn_loyalty_ability()`.
4. `−7`: emblema (jogar terreno/conjurar permanente do cemitério) — ✅ `wrenn_loyalty_ability()` + `wrenn_emblem` (2026-09-01, 2ª rodada) — implementado com prioridade real (-7 se lealdade ≥ 7; senão +1 se precisa de alvo criatura; senão -2 padrão) e efeito completo (`play_land()` e loop de conjuração do cemitério em `main_phase()` liberados). Taxa de ativação é próxima de zero nos dados — mas agora é a **simulação** mostrando isso (earthbend desde o turno 1 garante alvo de criatura quase sempre, então -2 domina naturalmente), não mais uma decisão minha a priori de não implementar.

---

## 🐛 Payoff de landfall antes do terreno (2026-10-07)

Classe do motor (Regra #6/#10), não da carta: `toph_goldfish_v1.py` jogava o terreno antes de conjurar. Arquivo: `resultados-ab/2026-10-07-landfall-payoff-primeiro/`. Escopo declarado (Regra #7): **varrido** = a ordem terreno × payoff de landfall nos 12 payoff(s) abaixo, com teste dirigido, A/B pareado 2.000 e 10.000, bit-identidade, regressão e determinismo; **NÃO varrido** = magia que põe terreno em campo antes do payoff, terreno que volta ao campo, 2ª fase principal.

| carta | cláusula de oráculo (landfall) | achado / status | onde |
|---|---|---|---|
| Lotus Cobra | Landfall — add one mana of any color | 🐛 o terreno do turno entrava ANTES da carta; ✅ `LANDFALL_PAYOFF_FIRST` | `cast_landfall_payoffs_first` (testes dirigidos) |
| Nissa, Resurgent Animist | Landfall — add one mana of any color; 2ª resolução do turno: revela até um Elfo/Elemental | 🐛 o terreno do turno entrava ANTES da carta; ✅ `LANDFALL_PAYOFF_FIRST` | `cast_landfall_payoffs_first` (testes dirigidos) |
| Tireless Provisioner | Landfall — Food ou Treasure | 🐛 o terreno do turno entrava ANTES da carta; ✅ `LANDFALL_PAYOFF_FIRST` | `cast_landfall_payoffs_first` (testes dirigidos) |
| Bristly Bill, Spine Sower | Landfall — +1/+1 counter em criatura | 🐛 o terreno do turno entrava ANTES da carta; ✅ `LANDFALL_PAYOFF_FIRST` | `cast_landfall_payoffs_first` (testes dirigidos) |
| Mossborn Hydra | Landfall — dobra os +1/+1 counters | 🐛 o terreno do turno entrava ANTES da carta; ✅ `LANDFALL_PAYOFF_FIRST` | `cast_landfall_payoffs_first` (testes dirigidos) |
| Tannuk, Memorial Ensign | Landfall — 1 de dano a cada oponente; 2ª resolução: compra | 🐛 o terreno do turno entrava ANTES da carta; ✅ `LANDFALL_PAYOFF_FIRST` | `cast_landfall_payoffs_first` (testes dirigidos) |
| Toph, Earthbending Master | Landfall — experience counter | 🐛 o terreno do turno entrava ANTES da carta; ✅ `LANDFALL_PAYOFF_FIRST` | `cast_landfall_payoffs_first` (testes dirigidos) |
| Earthbender Ascension | Landfall — quest counter; com 4, +1/+1 counter e trample | 🐛 o terreno do turno entrava ANTES da carta; ✅ `LANDFALL_PAYOFF_FIRST` | `cast_landfall_payoffs_first` (testes dirigidos) |
| Scute Swarm | Landfall — token 1/1 (cópia dele com 6+ terrenos) | 🐛 o terreno do turno entrava ANTES da carta; ✅ `LANDFALL_PAYOFF_FIRST` | `cast_landfall_payoffs_first` (testes dirigidos) |
| Sapling Nursery | Landfall — Treefolk 3/4 com reach | 🐛 o terreno do turno entrava ANTES da carta; ✅ `LANDFALL_PAYOFF_FIRST` | `cast_landfall_payoffs_first` (testes dirigidos) |
| Springheart Nantuko | Landfall — paga {1}{G} e copia a criatura encantada, senão Inseto 1/1 | 🐛 o terreno do turno entrava ANTES da carta; ✅ `LANDFALL_PAYOFF_FIRST` | `cast_landfall_payoffs_first` (testes dirigidos) |
| Felidar Retreat | Landfall — Cat Beast 2/2 ou +1/+1 em todas as criaturas | 🐛 o terreno do turno entrava ANTES da carta; ✅ `LANDFALL_PAYOFF_FIRST` | `cast_landfall_payoffs_first` (testes dirigidos) |

## Resumo numérico

- **189 cláusulas** cobertas (contagem por linha da tabela; algumas linhas agrupam 2-4 cláusulas do oráculo, então os totais abaixo são por linha marcada, não por cláusula individual).
- **✅ Implementado:** 109 linhas (incluindo as genéricas de mana/land). Subiu de ~101 pra 109 nesta 2ª rodada (2026-09-01) com a migração de Iron Spider (2), Fountainport (2), The Great Henge (gatilho real), Zuran Orb, Wrenn +1/-7 (2), Liquimetal Coating/Torque, Conduit of Worlds (reanimação) e Bala Ged Recovery (face sorcery) — 8 mecânicas que antes eram 📝 por julgamento meu de valor, agora compiladas e ativas de verdade.
- **📊 N/A estrutural:** 37 linhas (sem P/T, sem combate, sem oponente, sem cor — limites de arquitetura documentados desde o início do simulador).
- **📝 Documentado, fora de escopo:** 13 linhas — todas agora exceções genuinamente estruturais (arquitetura de `mv`/`ctype` fixo por carta, ausência de P/T real, ou dependência de oponente real), não mais decisões de "valor" ou "raridade do caminho". A única exceção que mistura os dois motivos é Strionic Resonator (ver linha própria).
- **🐛 Corrigido nesta rodada (2026-09-01):** Enlightened Tutor, Mishra's Bauble, Overlord of the Hauntwoods (ataque), Inventors' Fair, Oswald Fiddlebender (achados na 1ª rodada da compilação final) + Ultron sob Mycosynth Lattice (checagem estática de `ctype` em vez de `is_artifact()` dinâmico — achado na 2ª rodada pela pergunta do usuário sobre Lattice+Ultron) + regra do lendário nunca checada (Ultron copiando Krang/Mox Opal/The Great Henge/Iron Spider/The Ozolith/The Stasis Coffin criava estado ilegal — achado na 3ª rodada pela pergunta do usuário sobre Krang).

Nenhuma cláusula ficou sem uma linha nesta tabela. Se algo aqui estiver
errado, o local citado (`nome_da_funcao()`) é onde conferir — não peça
"tem certeza?" de novo, aponte a linha e a cláusula que parece errada.

## 2026-12-14 — Política do terreno do T1 (Regra 23, estendida)

Não é carta nova nem texto de oráculo: é política de escolha do terreno do T1 no simulador (Regra #10 do `CLAUDE.md`, motor e não carta). Números, escopo e o que não foi coberto: `resultados-ab/2026-12-14-politica-terreno-t1/LEIAME.md` e `goldfish-log.md` (seção de 2026-12-14).

## 2026-12-16 — Candidatas a substituir o Mox Opal: oráculo (cache) contra o código, cláusula por cláusula

Oráculo de `scryfall-cache/oracle-cache.json` (Regra 14); **rulings baixados DEPOIS de escrever as candidatas e rodar o N=2.000 (reincidência da Regra #3), conferidos aqui sem contradição** (`resultados-ab/2026-12-16-substitutos-gc/resumos/rulings_candidatas.md`). Testes dirigidos: `test_candidatas_toph.py` (28/28).
- **Mox Opal (a que sai):** "Metalcraft — `{T}`: Add one mana of any color. Activate only if you control three or more artifacts." ✅ (tag `rock_metalcraft`, já auditada em rodadas anteriores). Game Changer + Permanent Fast Mana (lista de 2026-12-14).
- **Fellwar Stone:** "`{T}`: Add one mana of any color that a land an opponent controls could produce." → 📊 oponente real: **proxy = qualquer cor da identidade (R/G/W), por ANALOGIA com a decisão do usuário só para a Exotic Orchard (2026-11-11); a extensão é minha**. Rulings 2009-10-01: só produz as 5 cores, **nunca `{C}`** (✅ `_RGW` sem `{C}`), ignora restrições da mana dos terrenos dos oponentes (📊), 2004-10-04: produz uma mana só (✅).
- **Commander's Sphere:** "`{T}`: Add one mana of any color in your commander's color identity." ✅ (ruling 2020-11-10: identidade do Toph = R/G/W). "Sacrifice this artifact: Draw a card." ✅ 📝 política minha (`work_rock_sacrifice_draws`, só na 2ª fase principal e só se voltou por earthbend ou tarde: T6+ com mão ≤ 3).
- **Mind Stone:** "`{T}`: Add `{C}`." ✅. "`{1}`, `{T}`, Sacrifice this artifact: Draw a card." ✅ paga `{1}` (testes `mind_stone_exige_pagar_1`, `earthbendado`, `tarde`); 📝 política idem.
- **All-Fates Scroll:** "`{T}`: Add one mana of any color." ✅. "`{7}`, `{T}`, Sacrifice this artifact: Draw X cards, where X is the number of differently named lands you control." ✅ X = nomes diferentes de terreno, contado **depois** de o Scroll sair (se foi earthbendado volta e conta; rulings 2025-07-25: conta cada nome uma vez; X determinado só ao resolver); 📝 política idem.
- **Bender's Waterskin:** "`{T}`: Add one mana of any color." ✅. "Untap this artifact during each other player's untap step." 📊 **estrutural**: o goldfish não usa mana no turno do oponente (rulings 2025-10-02: desvira ao mesmo tempo que os permanentes do jogador ativo; não se pode escolher não desvirar); o simulador a trata como rocha comum.
- **Chromatic Lantern:** "Lands you control have '`{T}`: Add one mana of any color.'" + "`{T}`: Add one mana of any color." ✅ as duas cláusulas, inclusive para artefato-terreno sob o Toph (ruling 2018-10-05: os terrenos mantêm as outras habilidades e não ganham nem perdem tipo; teste `chromatic_lantern_da_mana_..._sob_toph`).
- **Joiner Adept:** "Lands you control have '`{T}`: Add one mana of any color.'" ✅ (a criatura em si não produz mana; ruling 2004-12-01: cada terreno ganha a habilidade).
- **Lotus Petal:** "`{T}`, Sacrifice this artifact: Add one mana of any color." ✅ uso único; ✅ earthbendado volta virado (teste dirigido).
- **Birds of Paradise:** "Flying" 📊 (sem combate com bloqueio) + "`{T}`: Add one mana of any color." ✅ com doença de invocação (CR 302.6; teste dirigido). **Ornithopter of Paradise:** idem; sob o Toph é artefato-criatura e terreno ao mesmo tempo (teste dirigido).
- **Talisman of Conviction / Impulse / Unity:** "`{T}`: Add `{C}`." ✅ sem dano. "`{T}`: Add `{R}` or `{W}` (`{R}`/`{G}`; `{G}`/`{W}`). This artifact deals 1 damage to you." ✅ 1 de dano **só** quando o mana colorido é usado (`pain_damage_total`); 📝 a vida é contador e nada neste simulador a lê como limite; ✅ ensaio a seco não causa dano; não paga cor fora do par (testes dirigidos).
- **Control Blank Artifact:** carta sintética de `{2}` sem habilidade (controle esperado ruim); **não é carta real**.
- **Motor (classe (s), não é carta): cast de carta que sai da mão antes do pagamento.** CR 601.2a (cache de regras): "To propose the casting of a spell, a player first moves that card ... from where it is to the stack"; 601.2h: depois "The player pays the total cost". `cast_spell` agora remove a carta da mão/cemitério **antes** de pagar (`CAST_LEAVES_ZONE_BEFORE_PAY`; testes `carta_conjurada_ja_saiu_da_mao_durante_o_pagamento` e `semente_3007522_...`). 📊 a **ordem entre pagar e mover** para a pilha de **custos adicionais** (sacrificar, descartar) não foi relida: fora do alcance desta rodada.

Números, validação e escopo: `resultados-ab/2026-12-16-substitutos-gc/LEIAME.md`. **Não varrido:** candidatas fora da lista medida (ver LEIAME, "Não coberto").
