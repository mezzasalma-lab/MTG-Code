# Tam, the Possibility: política de terreno em T1–T2 (2026-12-11): A/B, regressão, bit-identidade e determinismo

Arquivo da Regra #8 (`CLAUDE.md`). **Status: @@STATUS@@** (números abaixo; o que NÃO foi coberto está em "Não coberto"). Origem: pergunta 2 do relatório do goldfish manual #7 (`../2026-12-11-goldfish-manual-7/LEIAME.md`: "corrigir a política de terreno T1–T2?") e a decisão dele, em 2026-12-11, registrada como **Regra 23** de `references/user-standing-rules.md`.

## O pedido (literal)
*"Quero que o terreno no T1 seja sempre tapped a não ser que não haja deste tipo (triomas, etc), no simulador. Se houver um terreno que entra desvirado e uma magia importante para o T1 (ex: Esper Sentinel, Authority of the consuls, etc), isso tb é prioridade. Caso contrario, sempre jogue um terreno virado no T1 para permitir jogar cartas melhores no T2 (especialmente geradores de mana, sejam criartuas, artefatos ou o que for!)."*

## O que foi implementado (`tam-the-possibility-wubrg/tam_goldfish_v1.py`, chaves; desligadas = `a62dc75`, bit a bit)
| chave (padrão) | o que faz |
|---|---|
| `T1_TAPPED_LAND_FIRST` (ligada) | No **T1**, jogar sempre o terreno que entra virado (triome, The World Tree) quando há um na mão; **exceção**: um terreno desvirado da mão que torna castável uma **magia importante** do T1 (prioridade). Sem terreno virado ou sem desvirado, cai no comportamento antigo. |
| `T1_IMPORTANT_SPELLS` | `{Esper Sentinel, Authority of the Consuls}`: os dois nomes que ele deu. **Nenhum dos dois está na lista do Tam** (`lista.md`: grep; oráculos no cache: `{W}`), então hoje a lista nunca dispara por nome; a chave existe para o caso de a lista mudar. |
| `T1_MANA_GENERATORS_IMPORTANT` (ligada) | **POLÍTICA MINHA, não dele:** os geradores de mana de MV ≤ 1 (tag `dork`/`rock`: Birds of Paradise, Noble Hierarch, Ignoble Hierarch, Sol Ring) contam como "magia importante do T1". Razão: ele quer o T2 forte "especialmente geradores de mana", e um gerador conjurado no T1 é exatamente o T2 forte. Variante `T1_sem_geradores` mede a leitura contrária. |
| `T1_ALL_ONE_DROPS_IMPORTANT` (desligada) | Sensibilidade: qualquer magia conjurável no T1 é importante. **Idêntica por construção** a `so_T2` (ver abaixo). |
| `UNTAPPED_ENABLING_PICK` (ligada) | **Conserto associado, não pedido literalmente:** em T1–T2, quando algum terreno desvirado da mão aumenta `count_castable`, jogar o de maior `land_play_score` entre os que aumentam. O código antigo (`tapped_first_pick`) devolvia `None` nesse caso e o *fallback* `max(land_play_score)` podia escolher o VIRADO (manual #7 T2: Spara's virado em vez de Undergrowth Stadium, e o Bloom Tender não saía; T1: Triome + Breeding Pool + Birds jogava o Triome). Sem ele, a regra do T1 não entrega o benefício que o pedido descreve ("permitir jogar cartas melhores no T2"). |

Contadores novos (não mexem em `m`, para a bit-identidade): `state.lpm[...]` (`t1_tapped_first_plays`, `t1_important_untapped_plays`, `enabling_untapped_plays`); `m["tapped_land_first_plays"]` e `m["tapped_land_skipped_for_play"]` continuam sendo incrementados com o mesmo significado. Contador global só da bit-identidade: `LAND_POLICY_CHANGES_ANYWHERE`. Métricas novas no `finalize`/`record_turn_metrics` (só leem): `tam_cast_by_T2`, `gens_T2..T6` (geradores em campo), `spells_T`, `spent_T`, `perms_T`.

@@RESULTADOS@@

## Arquivos
| arquivo | o que é | status |
|---|---|---|
| `dados/raw_ab_{2000,10000}{,_resiliencia}.json.xz` | bruto do A/B (variantes `antes`, `depois`, `so_T1`, `so_T2`, `T1_sem_geradores`, `T1_todos_1drops`) | usado |
| `resumos/ab_*.txt` | tabelas pareadas (função só do bruto: `driver.py sum`) | usado (`cmp`) |
| `resumos/variantes_diferem.txt` | fração de partidas idênticas entre cada par de variantes (Regra #10, item 4) | usado |
| `resumos/{smoke,regressao_20000,bitident_20000,determinismo,status,log_driver}.txt`, `resumos/bitident_chunk_*.txt` | saída de cada etapa da `rodar_tudo.sh` | usado |
| `resumos/auditorias/*.txt` | `audit_tam_terrenos`, `audit_compra_t1`, `audit_landfall_ordem` com o simulador alterado | usado |
| `resumos/testes_tam_todos.txt`, `resumos/testes_t_terreno_t1.txt` | suíte do Tam (275) e os 18 testes novos | usado |
| `resumos/achado_conversor_guloso.txt` | achado paralelo, **não corrigido** (ver "Achado fora do escopo") | informativo |
| `resumos/api/rulings_*.json` | rulings do Scryfall (Esper Sentinel 3, Authority of the Consuls 0) | usado |
| `codigo/tam_goldfish_v1_ANTES_a62dc75.py`, `codigo/tam_cartas.json` | o simulador como estava e o recorte de oráculo que ele lê | snapshot |
| `orquestracao/{abgen.py,driver.py,config.json,bitident_tam.py,rodar_tudo.sh,variantes_diferem.py,achado_conversor_guloso.py,verificar_reproducao.sh}` | harness (`driver.py`/`abgen.py` são os de 2026-11-11; `abgen` ganhou o indicador `tam_cast_by_T2`) | usado |
| `SHA256SUMS`, `descomprimir.sh` | somas e descompressão | ver abaixo |

Reproduz: `bash tam-the-possibility-wubrg/resultados-ab/2026-12-11-politica-terreno-t1/orquestracao/verificar_reproducao.sh` (refaz as 4 tabelas dos brutos e compara por `cmp`, refaz `variantes_diferem.txt`, testa os `.xz` e confere o `SHA256SUMS`). **Não re-executa** as simulações (A/B, regressão, bit-identidade, determinismo): são as saídas das execuções originais. @@REPRO@@

@@NAOCOBERTO@@
