# Trocas entre as listas do Vihaan — nossa × Olívia (2026-12-10)

Pedido do usuário (2026-12-10): *"Sim, avalie o que cada lista poderia emprestar da outra"*, depois do comparativo em [`../2026-12-10-comparativo-olivia/`](../2026-12-10-comparativo-olivia/COMPARATIVO.md). **A conclusão está em [`AVALIACAO.md`](AVALIACAO.md).** Esta pasta guarda os dados que a sustentam (Regra #8). Nenhuma lista foi alterada.

## Como foi gerado (ordem do protocolo: Regras #3, #4 + adendo, #5, `user-standing-rules.md` §7)

1. **Oráculo** de todas as cartas citadas: `scryfall-cache/oracle-cache.json` (já tinha as 82 cartas exclusivas das duas listas; Scryfall ao vivo, ver `../2026-12-10-comparativo-olivia/LEIAME.md`).
2. **Rulings antes de concluir** (Regra #3): `orquestracao/rulings.py` baixa `rulings_uri` de cada carta. `dados/rulings.json.xz` (Maskwood Nexus, Teysa Karlov, Alibou, Layla Hassan, Vihaan) e `dados/rulings2.json.xz` (Alchemist's Talent, Great Train Heist, Anguished Unmaking, Mirkwood Bats [0 rulings], Gleaming Splendor, Smothering Tithe, Queen Marchesa, Sephiroth).
3. **Documentação do deck** lida antes de listar os motores: `auditoria.md` §3–§11, `goldfish-log.md` (Kingpin, Inevitable Defeat, Dictate, Mythos, wipes) e `references/user-standing-rules.md` §7.
4. **Enumeração por script** (`orquestracao/motores.py` → `resumos/motores_saida.txt`): matriz de motores por carta (regex sobre o oráculo; as listas são impressas para leitura à mão) e enumerações das condições das candidatas (gatilhos de morte para a Teysa, cria/sacrifica ficha para o Bats, outlaw para a Maskwood, históricas para a Layla).
5. **Commander Spellbook antes/depois** (`orquestracao/csb_trocas.py`, reaproveita `spellbook-todos-os-decks-2026-10-28/orquestracao/csb_todos.py`): resolve os 152 nomes antes (a API ignora nome que não reconhece; **0 não reconhecidos**), roda `find-my-combos` e `estimate-bracket` por cenário e os **2 controles** (positivo e de corte). Cenários em `dados/cen_*.json.xz`.
   - **lote 1** (`trocas.json`, 19 cenários): trocas candidatas, adições sem corte e o controle de corte (nossa − Smothering Tithe: 4 → 1 combos). **Superado nos cortes** dos cenários `h_splendor` (cortava a Smuggler's Share, que combina com a Splendor), `h_xorn`, `h_bats` e `h_quatro`; mantido e marcado, as cartas que entram são as mesmas.
   - **lote 2** (`trocas2.json`): cortes finais da lista dela (`h_splendor2`, `h_xorn2`, `h_bats2`, `h_splendor_xorn`, `h_quatro2`) e as duas **uniões** de 140 cartas **com controles** (`U_nossa+soDela`, `U_olivia+soNossa`).
   - `uniao.json` (primeira rodada das uniões, **sem** controles): superada pelas do lote 2; o resultado foi o mesmo.
6. **Probabilidade** de cada combo (`orquestracao/hipergeo.py`, §7 das regras do usuário): N = 7 + T cartas, 99 no baralho, sem tutor; inclusão-exclusão exata e Monte Carlo de 400 mil com semente fixa.
7. **Simulador:** só como apoio, e só a tabela já arquivada do `goldfish-log.md` (Inevitable Defeat no lugar de Requisition Raid). Nenhuma candidata está no simulador (`grep` de Teysa em `vihaan_goldfish_v1.py` = 0), então nenhum A/B foi rodado **nesta pasta**. *(Depois, na mesma sessão, a Anguished Unmaking foi simulada: `../2026-12-10-anguished-unmaking/`.)*

## Mapa arquivo → o que é

| arquivo | o que é | status | usado em |
|---|---|---|---|
| `dados/rulings.json.xz`, `dados/rulings2.json.xz` | rulings cruas do Scryfall (data, texto) | usado | seções 3 e 4 |
| `dados/cen_trocas.json.xz` | cenários do lote 1 (entra/sai/base) | usado | tabela da seção 5 |
| `dados/cen_trocas2.json.xz` | cenários do lote 2 + uniões com controles | usado | tabela da seção 5 |
| `dados/cen_uniao.json.xz` | cenários das uniões **sem** controles | superado | — |
| `dados/trocas.json.xz`, `dados/trocas_RAW.json.xz` | derivado e bruto da API, lote 1 | usado (cortes superados em 4 cenários) | seção 5 |
| `dados/trocas2.json.xz`, `dados/trocas2_RAW.json.xz` | derivado e bruto da API, lote 2 | usado | seção 5 |
| `dados/uniao.json.xz`, `dados/uniao_RAW.json.xz` | derivado e bruto das uniões sem controles | superado | — |
| `resumos/motores_saida.txt` | matriz de motores e enumerações | usado | seções 3 e 4 |
| `resumos/hipergeo_saida.txt` | probabilidades dos combos | usado | seção 2 |
| `resumos/trocas_resumo.txt`, `resumos/tabela_spellbook.md` | resumo offline e tabela `antes/depois` | usado | seção 5 |
| `resumos/log_lote1.txt`, `log_lote2.txt`, `log_uniao_sem_controles.txt` | saída de cada execução do `csb_trocas.py` | usado | — |
| `resumos/conferencia.txt` | `cmp` das tabelas regeradas dos `.xz` | usado | — |
| `orquestracao/*.py` | `rulings.py`, `motores.py`, `csb_trocas.py`, `hipergeo.py`, `resumo_trocas.py`, `tabela_spellbook.py` | usado | — |

## Como reproduzir

```
bash descomprimir.sh /tmp/t        # descomprime esta pasta e a lista/base do Spellbook da pasta irmã
cd <raiz do repositório>; O=vihaan-goldwaker-mardu/resultados-ab/2026-12-10-trocas-entre-listas/orquestracao
python3 -I $O/motores.py . /tmp/t/olivia_cartas.json                                                   # = resumos/motores_saida.txt
python3 -I $O/hipergeo.py                                                                              # = resumos/hipergeo_saida.txt
python3 -I $O/resumo_trocas.py /tmp/t/spellbook_comparativo.json /tmp/t/trocas.json /tmp/t/trocas2.json /tmp/t/uniao.json   # = resumos/trocas_resumo.txt
python3 -I $O/tabela_spellbook.py /tmp/t/spellbook_comparativo.json /tmp/t/trocas.json /tmp/t/trocas2.json                  # = resumos/tabela_spellbook.md
sha256sum -c SHA256SUMS
```
`csb_trocas.py` e `rulings.py` consultam as APIs **ao vivo** e não se reproduzem offline; por isso o bruto está arquivado.

## Conferência de reprodutibilidade (antes de declarar arquivado)

Descomprimi tudo em um diretório novo, refiz as 4 saídas de resumo e comparei com `cmp` (`resumos/conferencia.txt`): **todas idênticas**, e os 11 `.xz` descomprimem idênticos aos originais. Um erro foi achado e corrigido nesta conferência: o cabeçalho de `resumo_trocas.py` imprimia o caminho do arquivo, então a saída dependia de onde ele rodava (agora imprime só o nome).

## O que NÃO foi verificado (Regra #7)

- **Nada foi simulado nesta pasta**; as candidatas não estão no simulador (Regra #1 exige implementar todas as cláusulas antes de um A/B). A Anguished Unmaking foi simulada depois, em `../2026-12-10-anguished-unmaking/`; as demais, não.
- **Cortes propostos por oráculo e motores**, não por auditoria das 99 cartas; a matriz de motores é heurística por regex.
- Valor contra oponente real, cor no simulador, preço, Bracket oficial da lista dela: não verificados.
- As APIs não foram reconsultadas depois do arquivamento.
