# Anguished Unmaking no lugar da Requisition Raid — simulação no Vihaan (2026-12-10)

Arquivo de referência **permanente e auditável** (Regra #8 do `CLAUDE.md`). As conclusões e a tabela legível estão em `vihaan-goldwaker-mardu/goldfish-log.md` (seção "Anguished Unmaking no lugar da Requisition Raid", a mais nova, no topo) e em
`vihaan-goldwaker-mardu/checklist-oraculo.md`. **Esta pasta guarda os dados por trás delas.**

Pedido do usuário (2026-12-10), depois da avaliação de trocas entre as listas (`../2026-12-10-trocas-entre-listas/AVALIACAO.md`): *"FAÇA A SIMULAÇÃO COM O ANGUSIHED UNMAKING PRIMEIRO"*.
**Nenhuma lista foi alterada** (`lista.md` intacta; a carta entra só por `swap` posicional na biblioteca). **O simulador foi alterado em um ponto** (abaixo).

## Em 1 minuto

| Quero… | Faça |
|---|---|
| ver o que foi concluído | `../../goldfish-log.md` (a seção mais nova fica no topo) |
| ver a tabela pronta | `resumos/tabela_log.md` (a do log) e `resumos/ab_<lote>[_resiliencia].txt` (a completa, com todas as variantes) |
| refazer as 4 tabelas dos brutos | `bash orquestracao/verificar_reproducao.sh` (rápido; só lê os `.json.xz`, compara com `cmp`) |
| re-executar TUDO (simulações, testes, bit-identidade, regressão, mutação, determinismo) | `bash orquestracao/verificar_reproducao.sh --tudo` (**roda contra o simulador vivo: não o edite enquanto roda**) |
| abrir os brutos por partida em JSON | `bash descomprimir.sh` (cria `dados_json/`, ignorado pelo git) |
| conferir que nada foi alterado | `sha256sum -c SHA256SUMS` (nesta pasta) |

## O que foi alterado no simulador (1 chave)

Arquivo: `vihaan-goldwaker-mardu/vihaan_goldfish_v1.py`. Código anterior = commit `4fcf97c` (guardado em `codigo/vihaan_goldfish_v1_ANTES_4fcf97c.py`, idêntico ao `git show 4fcf97c:…` por `cmp` **antes** da edição); o novo é o do commit que adiciona esta pasta
(`git log -1 -- vihaan-goldwaker-mardu/resultados-ab/2026-12-10-anguished-unmaking`).

| o quê | chave | onde | o que faz |
|---|---|---|---|
| **custo real da Requisition Raid** (carta que JÁ está na lista) | `REQUISITION_RAID_SPREE_COST_ENABLED` (padrão **ligada**) | `spell_cost` | o oráculo tem **Spree** e o ruling de 2024-04-12 manda *"You must choose at least one of the listed modes and pay its associated additional cost"*: custo mínimo real = `{W}` + 1 modo de `{1}` = **2**; o simulador cobrava 1. O MV continua 1 (cascade/Lotho). Achado ao montar este A/B; o Kutzil já cobrava 2 desde 2026-09-13. Desligada, o arquivo é **bit-idêntico** ao `4fcf97c` (20.000 × 2 modos, `resumos/bitident_20000.txt`). |

**A Anguished Unmaking NÃO foi posta no simulador** (nem em `CARD_DB`): ela vive só no harness (`orquestracao/unm_common.py`, monkeypatch em módulo carregado por variante, como a Inevitable Defeat de 2026-10-03), porque a carta não está na lista.
Consequência: os números absolutos de qualquer rodada anterior foram medidos com a Raid custando 1; as comparações pareadas dentro de cada rodada continuam válidas, as linhas de base não foram refeitas.

## Como os dados foram gerados

- **Sementes:** `1_000_000 + i` (lote 2.000) e `3_000_000 + i` (lote 10.000), a mesma em todas as variantes (**pareado**); IC95% = 1,96·dp/√N da diferença pareada; 8 turnos; dois modos: padrão (`simulate_one`) e resiliência (`simulate_one_with_interaction`).
- **Variantes** (`orquestracao/unm_common.VARIANTES`; `swap` posicional = a carta entra na mesma posição da biblioteca):

| variante | o que é |
|---|---|
| `base` | o simulador de antes (Raid custando 1, sem cor) |
| `base_raid2` | só a chave nova ligada (Raid custa 2): isola o efeito da correção de custo |
| `base_cor`, `base_raid2_cor` | idem, com `{W}` da Raid conferido contra as fontes (`color_sources`/`pips_ok`, as da Mythos) |
| `unm_main` / `unm_main_cor` | Unmaking no lugar da Raid, conjurada na main phase como toda remoção do arquivo (mais barata primeiro); com/sem `{1}{W}{B}` conferido |
| `unm_held` / `unm_held_cor` | Unmaking como **instantânea**: nunca na main; no fim do meu turno, só com mana de terreno/rocha que **sobrou** (não gasta Treasure), como no fim do turno do oponente; turno separado para o Lotho/Rain of Riches; Magda ganha o Treasure próprio por esse crime |
| `blank_raid` | a Raid sai, entra carta morta (o que a Raid vale pro simulador) |
| `ctrl_sol_ring`, `ctrl_signet` | **controles**: cortar Sol Ring (tem que doer) e Arcane Signet (tem que atrasar o comandante) |

  Linhas principais: `unm_main_cor − base_raid2_cor` (convenção do arquivo) e `unm_held_cor − base_raid2_cor` (linha de instantânea); as duas contra a Raid **com o custo real** e **com a cor conferida dos dois lados**.
- **Modelagem da Unmaking** (`unm_common.py`, oráculo ao vivo de 2026-12-10): `Exile target nonland permanent` = 📊 estrutural (sem permanente de oponente no goldfish; conta como remoção em `removal_cast_total` e **comete crime**, lido pela Magda);
  `You lose 3 life` = `state.life -= 3`; ruling de 2024-04-12 (alvo ilegal ⇒ nada acontece, sem perda de vida) = 📊 (o proxy sempre tem alvo legal). Cor: `{1}{W}{B}` = W e B em fontes distintas (terreno que não entrou virado, Arcane Signet e Treasure desvirado contam como qualquer cor; **otimista**: ignora a mana já gasta no turno).
- **Formato dos brutos:** `dados/raw_ab_<lote>[_resiliencia].json.xz` = `{"formato":"colunas-v1","variantes":{nome:{"n":N,"campos":{campo:[valor por semente]}}}}` (`orquestracao/raw_io.py`). Campos: `win_turn`, `treasures`, `table_dmg`, `drain`, `combat`, `creature_deaths`, `bonus_mana`, `life_gained`, `life`, `recursion`,
  `cards_extra`, `cmd_turn`, `removal`, `tend`, `turns`, `unm_n/unm_t` (conjurações e 1º turno), `raid_n/raid_t`, `unm_mao/raid_mao`, `color_bloq`, `magda_crime/magda_opp`, `raid_ctr_n/raid_ctr_ub` (só leitura: teto do modo 3 da Raid), `fp` (impressão digital do estado final).

## Mapa: arquivo → o que é → código → status → tabela

| arquivo | o que é | código | status | resumo que o usa |
|---|---|---|---|---|
| `dados/raw_ab_2000.json.xz`, `raw_ab_2000_resiliencia.json.xz` | 11 variantes × 2.000 partidas, sementes 1.000.000+i | `unm_ab.py 2000` | usado (lote pequeno; mesmas conclusões) | `resumos/ab_2000[_resiliencia].txt` |
| `dados/raw_ab_10000.json.xz`, `raw_ab_10000_resiliencia.json.xz` | 11 variantes × 10.000 partidas, sementes 3.000.000+i | `unm_ab.py 10000` | **usado (tabela do log)** | `resumos/ab_10000[_resiliencia].txt`, `resumos/tabela_log.md` |
| `resumos/testes_dirigidos.txt` | 15 testes dirigidos (clausulas, custo, cor, janela da instantânea, premissa do Lotho/Rain com **controle positivo**) | `testes_dirigidos.py` | verificação | log: validação |
| `resumos/bitident_20000.txt` | harness base (chave desligada) × simulador do commit anterior, 20.000 × 2 modos, campos inteiros do `GameState` | `bitident.py` | verificação | log: validação |
| `resumos/regressao_20000.txt` | 14 configurações (7 × 2 modos) × 20.000 partidas: 0 exceções, 0 violações de invariante | `regressao.py` | verificação | log: validação |
| `resumos/controle_mutacao.txt` | 7 quebras propositais do harness: cada uma tem que disparar o invariante certo (prova que "0 violações" não é vácuo) | `controle_mutacao.py` | verificação | log: validação |
| `resumos/det_check.txt` | determinismo: 3 `PYTHONHASHSEED` × 1.500 sementes × 11 variantes × 2 modos, brutos idênticos | `det_check.sh` | verificação | log: validação |
| `resumos/audit_spree.txt` | varredura da classe "custo adicional obrigatório (Spree) não cobrado" nos 4 (deck, carta) que existem | `varredura-2026-10-05/scripts/audit_spree.py` | triagem (leitura à mão no log) | log: achado |
| `resumos/tabela_log.md` | a tabela do log, gerada só dos brutos | `tabela_log.py` | usado | `goldfish-log.md` |
| `dados/oraculo_rulings_ao_vivo.json`, `resumos/oraculo_ao_vivo.txt` | oráculo, legalidade e **rulings** crus da Unmaking e da Raid, lidos ao vivo no Scryfall em 2026-12-10 (a Unmaking já estava no cache; a Raid também; nenhuma carta nova entrou) | `oraculo_ao_vivo.py` | usado (clausulas do log/checklist); **não se reproduz offline** | `checklist-oraculo.md` |
| `codigo/vihaan_goldfish_v1_ANTES_4fcf97c.py` | o simulador antes da chave da Raid | — | referência da bit-identidade | — |
| `../2026-12-10-trocas-entre-listas/dados/trocas*.json.xz` | Commander Spellbook antes/depois (cenário `o_unmaking`: nossa − Requisition Raid + Anguished Unmaking: **4 → 4 combos, 0 novos**, controles positivo e de corte passaram) | `csb_trocas.py` da pasta irmã | usado, **não refeito** | log: combos |

## Comandos que reproduzem cada resumo (de dentro de `orquestracao/`)

| resumo | comando |
|---|---|
| `ab_<L>[_resiliencia].txt` | `UNM_MODO=<padrao\|resiliencia> python3 -I unm_ab.py <L> --sum` |
| `tabela_log.md` | `python3 -I tabela_log.py` |
| `testes_dirigidos.txt` | `python3 -I testes_dirigidos.py` |
| `bitident_20000.txt` | `python3 -I bitident.py 20000` |
| `regressao_20000.txt` | `python3 -I regressao.py 20000` |
| `controle_mutacao.txt` | `python3 -I controle_mutacao.py 2000` |
| `det_check.txt` | `bash det_check.sh` (**sem `-I`**: o `-I` ignora `PYTHONHASHSEED`) |
| `audit_spree.txt` | da raiz do repositório: `python3 -I varredura-2026-10-05/scripts/audit_spree.py .` |

## Verificações feitas ao arquivar (2026-12-10)

- **Reprodutibilidade:** as 4 tabelas do A/B saíram **byte a byte iguais** (`cmp`) refeitas só dos `.json.xz` (`verificar_reproducao.sh`). A tabela do log (`tabela_log.md`) foi gerada dos brutos. Recomputei à parte, em outro código (leitura direta do bruto), a diferença da linha principal
  (`unm_held_cor − base_raid2_cor`, vitória ≤T8, N=10.000, modo padrão): +0,33 ±0,19 pp, 63 partidas ganhas × 30 perdidas, igual à tabela.
- **Suíte do repositório:** `test_vihaan_goldfish.py` 31/31 (um teste novo, o do custo Spree).
- **Bit-identidade:** 20.000/20.000 nos dois modos (chave da Raid desligada × `4fcf97c`).
- **Regressão:** 0 exceções e 0 violações em 14 configurações × 20.000. **Dois defeitos achados no PRÓPRIO script de regressão e corrigidos antes de arquivar** (ambos falsos positivos do invariante, não do simulador): o comandante vem da zona de comando e não da biblioteca, e `impulse_lands` guarda tuplas `(nome, prazo)`, não nomes.
- **Controle de mutação:** 7/7 quebras detectadas.
- **Determinismo:** 3 `PYTHONHASHSEED` × 1.500 sementes × 2 modos, idêntico.
- **Não conferido byte a byte:** a resposta crua do Spellbook (está na pasta irmã, arquivada lá) e o oráculo/rulings lidos ao vivo (Raid reconsultada em 2026-12-10; Unmaking em `../2026-12-10-trocas-entre-listas/dados/rulings2.json.xz`).

## O que NÃO foi verificado (Regra #7: escopo declarado)

- **Valor contra oponente real:** exílio × destruir, responder a ameaça em instante, escolher entre artefato e encantamento, ruling de alvo ilegal: 📊 estrutural (o simulador não tem permanente de oponente). **A simulação não confirma nem refuta a troca; só mede o custo nos motores.**
- **A política `held` é um modelo meu** (mana de terreno/rocha que sobra no fim do turno). O simulador gasta mana de forma gananciosa, então quase nunca sobra (conjurada em 6,6% das partidas até T8 no modo padrão); a decisão real de segurar 3 de mana em vez de desenvolver não é modelada.
- **Cor otimista** (Treasure e Arcane Signet como qualquer cor, ignora mana já gasta) e aplicada só à Raid e à Unmaking; o resto do simulador continua sem cor.
- **Modo 3 da Raid** (+1/+1 em cada criatura minha) **não foi modelado**; foi medido o teto (≈1,7% do dano de combate do proxy no modo padrão), então não muda a conclusão. A auditoria de 2026-09-14 chamou isso de "estrutural": não era (a regra #7 item 2 vale).
- **Resiliência:** o ataque de oponente modelado poderia ser respondido com a Unmaking (exilar o atacante); não foi implementado.
- Outras 3 cartas Spree das listas (Kutzil, Nekusar, Mothman): só li a linha de registro do custo à mão; não auditei as demais cláusulas delas aqui.
- Outras candidatas da avaliação de trocas (Teysa Karlov, Teferi's Protection etc.): **não simuladas** nesta rodada.
