# Atualização oficial de 2026-12-14: Game Changers, Brackets e banlist de Commander

Pedido do usuário (2026-12-14): *"Houve uma mudança oficial na lista de Game Changers na data de hoje em relação ao Commander. Procura essa lista atualizada no site da Wizards e atualiza na sua skill aí e nos bancos de dados todos, e precisa que se revise todos os decks para garantir que eles continuam nas mesmas categorias."*

**Resultado em uma linha:** a lista passou de 53 para 59 Game Changers (entram 10, saem 4), os Brackets ganharam nomes e limites novos (o antigo 4 e o 5 viraram o 5; o novo 4 saiu da parte alta do antigo 3), Griselbrand e Sylvan Primordial foram desbanidas, e **7 dos 19 decks com Bracket declarado deixam de caber no Bracket que o usuário declarou pelo critério duro; 7 dependem de uma decisão de intenção; 5 continuam**. Nenhuma carta de nenhuma lista foi trocada e nenhum Bracket declarado foi alterado.

Lista, categorias, Brackets e banlist vigentes: [`../LISTA-VIGENTE.md`](../LISTA-VIGENTE.md) (e `../lista-vigente.json`). Regra permanente: Regra 24 de `references/user-standing-rules.md`.

## Fontes (todas arquivadas em `dados/`)

| o quê | URL | arquivo |
|---|---|---|
| Anúncio dos Brackets e da lista (Gavin Verhey, Commander Format Panel) | https://magic.wizards.com/en/news/announcements/commander-brackets-beta-update-december-14-2026 | `dados/brackets-beta-update-2026-12-14.html.xz` (HTML) e `.texto.txt` (texto) |
| Anúncio de banimentos | https://magic.wizards.com/en/news/announcements/commander-banned-and-restricted-december-14-2026 | `dados/banned-and-restricted-2026-12-14.html.xz` e `.texto.txt` |
| Infográfico (PDF oficial) | https://media.wizards.com/2026/images/daily/Commander%20Brackets_12.14.2026_Hsdj38dhhD.pdf | `dados/Commander_Brackets_12.14.2026.pdf` e `.pdftotext.txt` |
| Página do formato | https://magic.wizards.com/en/formats/commander | `dados/formato-commander-pagina-2026-12-14.html.xz` (ainda com os nomes antigos de Bracket) |
| Scryfall `is:gamechanger` (53 cartas = lista ANTIGA) | `api.scryfall.com/cards/search?q=is:gamechanger` | `dados/scryfall/search_is_gamechanger_p1.json` |
| Scryfall `banned:commander` (83 cartas, ainda com Griselbrand e Sylvan Primordial) | `api.scryfall.com/cards/search?q=banned:commander` | `dados/scryfall/search_banned_commander_p1.json` |
| Scryfall das duas desbanidas | `/cards/named?exact=` | `dados/scryfall/named_*.json` |
| Commander Spellbook com as listas ATUAIS (47 decks) | `backend.commanderspellbook.com/find-my-combos` | `dados/spellbook/` (bruto `.raw.json.xz`, parseado `.json`, `log_csb.txt`) |

**Scryfall e Spellbook atrasam:** em 2026-12-14 o `is:gamechanger` devolvia exatamente a lista anterior derivada (53 cartas; `resumos/scryfall_vs_oficial.txt`) e a flag de Game Changer do Spellbook de cada um dos 47 decks coincide com a lista antiga. **A fonte é o anúncio.**

## O que foi atualizado

| onde | o que mudou | como |
|---|---|---|
| `scryfall-cache/oracle-cache.json` | `game_changer` = True nas 59 e False nas outras 5.397 (antes: 0 True, 630 False, 4.826 ausentes); `game_changer_categoria` e `game_changer_fonte` nas 59; as 4 removidas com `game_changer_fonte` de remoção; Griselbrand e Sylvan Primordial `legalities.commander` = legal + `legalities_nota` | `orquestracao/aplica_no_cache.py` (registro: `resumos/cache_alteracoes.txt`) |
| `tom-bombadil-wubrg/scryfall_oracle.json` (único banco por deck com a flag) | conferido, **não precisou mudar** (3 Game Changers, todos na lista nova) | `orquestracao/confere_bancos.py` → `resumos/bancos_de_dados.txt` |
| `spellbook-todos-os-decks-2026-10-28/dados/resumo_todos.json` | **não alterado de propósito**: foto histórica de 2026-10-28 na lista antiga; a rodada nova está em `dados/spellbook/` | idem |
| skill `mtg-commander` (viva e backup `skills-backup/`) | `SKILL.md` (Brackets novos, Modo A 1–5), `references/commander-rules.md` (banlist regerada, ramp e combos por Bracket, glossário), `references/game-changers-brackets.md` (novo), `references/user-standing-rules.md` (Regra 24), `CLAUDE-repositorio.md` | `orquestracao/atualiza_skill.py` nas duas cópias + `sincronizar-skill.sh --para-skill` + cópia dos 4 espelhos para o backup; `skills-backup/README.md`, `SHA256SUMS` e `mtg-commander.zip` refeitos |
| `CLAUDE.md` | item 5 no adendo da Regra #4 | à mão |
| banlist da skill | **a versão digitada à mão estava errada**: 13 dos 47 nomes não são banidos e 47 banidos não estavam | `resumos/banlist_antiga_vs_vigente.txt` |
| `<deck>/auditoria.md` de 12 decks | **adendo** de 2026-12-14 (marca `<!-- bracket-2026-12-14 -->`; o histórico não foi reescrito, o Bracket declarado não foi alterado) | `orquestracao/anota_auditorias.py` → `resumos/anotacoes_auditoria.txt` |
| `<deck>/resultados-ab/2026-12-14-bracket/LEIAME.md` (47 decks) | fatos por script: Game Changers antigo → novo, Permanent Fast Mana, turnos extras, combos de 2 cartas, veredito | `orquestracao/revisa_decks.py --por-deck` |

Tom Bombadil e Megatron têm Bracket declarado mas **não têm `auditoria.md`**; ficam só com o LEIAME por deck.

## Resultado da revisão dos 47 decks (`resumos/revisao_decks.md`)

Critérios duros (contáveis): nº de Game Changers, Permanent Fast Mana, mass land denial lido à mão, turno extra próprio. **Intenção (combo de 2 cartas, turno extra) é sinal, não veredito.** Escala nos números declarados: a ANTIGA.

| veredito | decks |
|---|---|
| **MANTÊM** (5) | Beorn (3; 1 GC), Captain Storm (2; 0 GC), Kutzil (3; 2 GC), Maralen (4; 3 GC, 9 combos de 2 cartas, permitido no 4), Vihaan (3; 2 GC) |
| **MUDAM pelo critério duro** (7) | Hei Bai (3 → no mínimo 4: 4 GC, entrou Displacer Kitten), Prismatic Bridge (3 → 4: 4 GC, entrou Mana Drain; 5 combos de 2 cartas; 1 carta de turno extra), Tom Bombadil (3 → 4: Serra's Sanctum é Permanent Fast Mana), Toph (3 → 4: 4 GC, entrou Mox Opal), Ulalek (3 → 4: Ancient Tomb), Ur-Dragon (3 → 4: Ancient Tomb), Nekusar (4 → 5: 11 GC; Gemstone Caverns, Mox Opal e Mana Drain entraram) |
| **REVISAR (intenção)** (7) | Azula (B2; 1 combo), Edgar (B3; 4 combos), Megatron (B2; 1 combo), Rat King (B2; 2 combos), Tam (B3; 1 combo; Displacer Kitten entrou; 1 carta de turno extra), Thranduil (B3; 1 combo), Mothman (B3; 2 combos) |
| **SEM Bracket declarado** (28) | precons e Ms. Bumbleflower; nenhum muda o piso duro; 4 têm combo de 2 cartas (Edge of Eternities World Shaper 1, Lorwyn Blight Curse 2, Riders of Rohan 1, Bumbleflower 2) e Elven Council tem 1 carta de turno extra próprio |

Nos 7 "REVISAR" os combos já estavam na lista em 2026-10-28; o que mudou é o texto da regra (a cláusula "antes do turno 6" acabou). Em 6 `auditoria.md` aparecem "turno 6", "antes do turno", "hipergeom" ou "probabilidade" (grep sem distinção de maiúsculas: Edgar 9 ocorrências, Tam 5, Prismatic Bridge 4, Mothman 3, Ur-Dragon 2, Thranduil 2; Hei Bai, Ulalek e Toph 0). **O grep acha a menção, não prova que o Bracket dependeu dela**: só o Edgar registra que a cláusula decidiu (reversão de 4 para 3 em 2026-08-21), e o Tam e o Mothman registram que o texto oficial não tinha sido relido (fontes em `dados/bracket_declarado.json`). **Liliana, Dreadhorde General (−9) é sinal de mass land denial no Prismatic Bridge** (`dados/mld_lido_a_mao.json`): não entra no critério duro, é decisão do usuário. **Captain Storm tem 99 de 100 cartas na `lista.md`** (já documentado no próprio arquivo), então a contagem dele cobre 99 cartas.

## Mapa de arquivos

| arquivo | o que é | status |
|---|---|---|
| `dados/*.html.xz`, `.texto.txt`, `.pdf`, `.pdftotext.txt` | anúncios oficiais (HTML comprimido, texto, PDF) | usado |
| `dados/scryfall/*.json` | respostas do Scryfall de 2026-12-14 | usado |
| `dados/spellbook/` | Spellbook de 2026-12-14 com as listas atuais: 47 `.raw.json.xz` + 47 `.json` + `nomes_resolvidos.json` (2.540 nomes, 0 não reconhecidos; controle positivo e de corte passaram em 47 de 47) | usado |
| `dados/bracket_declarado.json` | Bracket declarado por deck, lido à mão com a fonte | usado |
| `dados/mld_lido_a_mao.json`, `dados/turno_extra_lido_a_mao.json` | leitura à mão dos acertos de regex (mass land denial, turno extra) | usado |
| `dados/banlist_antiga_skill_digitada_a_mao.txt` | cópia exata do trecho antigo de `commander-rules.md` | usado |
| `orquestracao/*.py`, `verificar_reproducao.sh` | todos os scripts desta rodada | usado |
| `resumos/*` | saída de cada script (ver "Como reproduzir") | usado |

## Como reproduzir cada tabela (a partir de `dados/`)

```
bash descomprimir.sh                                              # (re)cria os .html e .json brutos a partir dos .xz
python3 -I orquestracao/parse_lista.py .                           # resumos/lista_atual.json, lista_anterior_derivada.json, parse_conferencias.txt
python3 -I orquestracao/compara_scryfall.py . > resumos/scryfall_vs_oficial.txt
python3 -I orquestracao/gera_lista_vigente.py ../..                # ../LISTA-VIGENTE.md, ../lista-vigente.json, resumos/banlist_*.txt
python3 -I orquestracao/revisa_decks.py ../.. --por-deck           # resumos/revisao_decks.{json,md} e os 47 LEIAME por deck
python3 -I orquestracao/confere_bancos.py ../..                    # resumos/bancos_de_dados.txt
python3 -I orquestracao/confere_texto_html.py .                    # resumos/texto_vs_html.txt
bash orquestracao/verificar_reproducao.sh                          # refaz tudo acima e compara com cmp; resumos/verificacao_reproducao.txt
```

Não refeitos pela verificação: a coleta na rede (`orquestracao/csb_2026_12_14.py` e os `curl` do Scryfall, cujos brutos estão arquivados) e `aplica_no_cache.py` (já aplicado; a verificação confere só que `--dry` não acha nada a mudar). `revisa_decks.py` lê as `lista.md` ATUAIS dos decks: se um deck mudar depois, a tabela deixa de coincidir (ela vale para o estado de 2026-12-14).

## Verificação de reprodutibilidade

`resumos/verificacao_reproducao.txt`: **62 conferências ok, 0 divergências** (10 resumos + `LISTA-VIGENTE.md` + `lista-vigente.json` + 47 LEIAME por deck + cópia da skill + controle negativo do `cmp` + idempotência do cache), com código de saída de cada script checado e controle negativo (arquivo adulterado tem de diferir). `resumos/texto_vs_html.txt`: cada linha de cada `.texto.txt` está no texto do HTML (459 de 459 e 244 de 244; controles positivo e negativo). `SHA256SUMS` confere (`sha256sum -c SHA256SUMS`).

## O que foi verificado e o que NÃO foi (Regra #7)

**Verificado, com método:**
- a lista oficial (59 cartas) foi extraída do texto do anúncio por script e conferida de 4 jeitos: 59 únicas por cor e por categoria, contagens por cor 7/11/14/3/7/3/14 e por categoria 17/15/11/12/4, lista anterior derivada (59 − 10 + 4 = 53) idêntica ao `is:gamechanger` do Scryfall; o PDF oficial foi lido à parte;
- as 59 cartas estão no cache e as 5.456 entradas têm `game_changer` definido (`confere_bancos.py`);
- o Spellbook foi rodado com as listas atuais dos 47 decks, nomes resolvidos antes (0 não reconhecidos), controle positivo e controle de corte em 47 de 47 (regra de 2026-10-05);
- mass land denial: 9 acertos de regex lidos à mão (8 só afetam terrenos do próprio jogador ou o cemitério; 1, Liliana, Dreadhorde General −9, ficou como sinal); turno extra: 3 acertos lidos à mão (Emrakul, the Promised End dá o turno extra ao OPONENTE e não conta).

**NÃO verificado:**
- **intenção** (se o combo de 2 cartas ou o turno extra é pretendido) e **a experiência que o deck cria**: o texto oficial os põe acima da contagem, e nenhum script os decide;
- combos de 2 cartas que o Spellbook não lista; as tags de Bracket do Spellbook não são Brackets oficiais e não foram usadas como veredito;
- os simuladores não foram reexecutados (nenhuma carta mudou e nenhuma regra do motor mudou), então nenhum número de goldfish anterior foi afetado nem refeito;
- a regex de turno extra e de mass land denial é triagem; só os acertos foram lidos, **um deck cuja carta escape do regex não foi lido à mão**;
- a página do formato da Wizards não lista as cartas, então a lista de Game Changers dela não foi comparada; a página ainda trazia os nomes antigos dos Brackets;
- o Bracket "declarado" de Kutzil e Thranduil já era descrito pelo usuário como "tendendo a" um valor mais alto; o script usa o número declarado;
- decks sem `lista.md` de 100 cartas (Captain Storm, 99) têm a contagem sobre o que a lista traz;
- nenhuma carta nova foi proposta e nenhuma decisão de Bracket foi tomada por mim: **subir o Bracket declarado ou trocar cartas é do usuário.**

## Próximas datas oficiais

Check-ins de 2027 anunciados pela Wizards: **8 mar, 21 jun, 4 out e 13 dez**. Em cada um: baixar o anúncio, comparar com o Scryfall, rodar `parse_lista.py` + `aplica_no_cache.py` + `gera_lista_vigente.py` + `revisa_decks.py` + `atualiza_skill.py` (que hoje faz nada se a skill já foi atualizada: para uma rodada nova, regenerar `references/game-changers-brackets.md` com `cp` e reaplicar os trechos de `commander-rules.md` à mão) e arquivar em pasta nova.
