# Comparativo Vihaan: nossa lista × lista da Olívia (Commander at Home) — 2026-12-10

Pedido do usuário (2026-12-10): comparar a lista "Vihaan" da Olívia Gobert-Hicks (Commander at Home, Mana Pool) com a nossa, com pontos fortes e fracos de cada uma. **A conclusão está em [`COMPARATIVO.md`](COMPARATIVO.md).** Esta pasta guarda os dados que a sustentam (Regra #8).

> **Correção posterior (2026-12-10, avaliação de trocas):** o `COMPARATIVO.md` dizia que a Alibou causava dano pelos Constructs do Vihaan atacando; o ruling da Alibou e a vigilância que o Vihaan dá aos outlaws mostram o contrário. Corrigido no `COMPARATIVO.md` (seção 4); fonte em [`../2026-12-10-trocas-entre-listas/`](../2026-12-10-trocas-entre-listas/LEIAME.md).

## Como foi gerado

1. **Página da Mana Pool** baixada em 2026-12-10 (GET da URL pública da lista) → `dados/pagina.html.xz`. É SvelteKit renderizado no servidor, com os dados num bloco `<script>` de ~85 KB (objetos de carta apontados por variáveis `a`, `b`, ...). Foi lido **por regex em Python, sem executar JavaScript** (conteúdo não confiável). O resultado é `dados/olivia_cartas.json.xz` (87 entradas = 100 cartas: Vihaan + 99; campos `qtd, main, side, cmdr, nome, tipo, mv, flavor, oracle`). Nomes de capa UB (Regra #2): o campo `nome` é o nome real (ex.: Captain Lannery Storm = "Vaan, Aspiring Sky Pirate"; Ragavan = "Zidane Tribal").
2. **Oráculo:** as 27 cartas dela que faltavam no `scryfall-cache/oracle-cache.json` foram buscadas ao vivo (`POST /cards/collection`, `dados/req.json.xz` → `dados/resp.json.xz`) e gravadas no cache **no mesmo passo** (cache: 5.429 → 5.456 entradas, 0 alteradas, 0 removidas). Todo nome das duas listas está no cache. `dados/diff.json.xz`: `com` (28 em comum), `sn` (só nossas), `so` (só dela).
3. **Commander Spellbook** (`orquestracao/csb_comparativo.py`, reaproveita `spellbook-todos-os-decks-2026-10-28/orquestracao/csb_todos.py`): resolve os 152 nomes antes de consultar (a API ignora, sem erro, nome que não reconhece; **0 não reconhecidos**), roda `find-my-combos` e `estimate-bracket` nas duas listas e os 2 controles (positivo: lista + Basalt Monolith + Rings of Brighthearth tem de mostrar o combo; de corte: lista + Basalt Monolith + Mind Stone **não** pode). **Passaram nas duas listas.** Bruto: `dados/spellbook_comparativo_RAW.json.xz`; derivado: `dados/spellbook_comparativo.json.xz`.
4. **Métricas e triagens** (`orquestracao/metricas.py`, `categorias.py`, `pips.py`): leem só `scryfall-cache/oracle-cache.json`, `vihaan-goldwaker-mardu/lista.md` e `olivia_cartas.json`. Heurísticas por regex declaradas no cabeçalho de cada script; as listas que elas produzem são impressas para leitura à mão.

## Mapa arquivo → o que é

| arquivo | o que é | status | usado em |
|---|---|---|---|
| `dados/pagina.html.xz` | página crua da Mana Pool (258 KB) | usado | origem de `olivia_cartas.json` |
| `dados/olivia_cartas.json.xz` | a lista dela, lida da página | usado | todas as seções do `COMPARATIVO.md` |
| `dados/req.json.xz`, `dados/resp.json.xz` | pedido e resposta do Scryfall para as 27 cartas novas no cache | usado | oráculo citado |
| `dados/diff.json.xz` | em comum / só nossas / só dela | usado | seção 1 |
| `dados/spellbook_comparativo_RAW.json.xz` | respostas cruas da API do Spellbook | usado | seção 2 (combos, GC) |
| `dados/spellbook_comparativo.json.xz` | derivado do bruto (combos, "quase", `estimate-bracket`, controles) | usado | seção 2 |
| `resumos/metricas_saida.txt` | tipos, curva, fontes de cor, Treasure, outlaw, Assassin | usado | seção 2 |
| `resumos/categorias_saida.txt` | compra, remoção, varredura, recursão, proteção, tutor | usado | seção 2 |
| `resumos/pips_saida.txt` | pips e custos RR/WW/BB por cor | usado | seção 2 |
| `resumos/spellbook_resumo.txt` | resumo offline do derivado | usado | seção 2 |
| `orquestracao/*.py` | os 5 scripts | usado | — |

Nenhum lote superado ou inválido nesta pasta.

## Como reproduzir cada tabela

```
bash descomprimir.sh /tmp/comp          # cria /tmp/comp/olivia_cartas.json etc.
cd <raiz do repositório>
python3 -I vihaan-goldwaker-mardu/resultados-ab/2026-12-10-comparativo-olivia/orquestracao/metricas.py   . /tmp/comp/olivia_cartas.json   # = resumos/metricas_saida.txt
python3 -I .../orquestracao/categorias.py . /tmp/comp/olivia_cartas.json                                    # = resumos/categorias_saida.txt
python3 -I .../orquestracao/pips.py       . /tmp/comp/olivia_cartas.json                                    # = resumos/pips_saida.txt
python3 -I .../orquestracao/resume_spellbook.py /tmp/comp/spellbook_comparativo.json                        # = resumos/spellbook_resumo.txt
sha256sum -c SHA256SUMS
```
O `csb_comparativo.py` consulta a API ao vivo: **não é reprodutível offline** (a API muda); por isso o bruto está arquivado.

## Conferência de reprodutibilidade (feita antes de declarar arquivado)

Descomprimi os `.xz` em um diretório novo, re-executei os 4 scripts de resumo e comparei com `cmp`. Resultado em `resumos/conferencia.txt`.

## O que NÃO foi verificado (Regra #7)

- **Não simulei a lista dela**; nada do `COMPARATIVO.md` vem de simulador.
- **Preço não comparado.**
- **O parser da página da Mana Pool não foi arquivado como script** (rodou inline). Conferência feita por leitura: 87 entradas, 100 cartas, 0 nomes ausentes do cache. Um parser novo não foi escrito para refazer o `olivia_cartas.json` com `cmp`.
- **Spellbook:** tag `P` é do próprio Spellbook, **não** é o Bracket oficial; a lista dela **não foi auditada** (a nossa tem auditoria em `../../auditoria.md`). Não conferi se o nosso simulador executa os combos achados.
- Contagens por regex são triagem; a leitura à mão cobriu as cartas citadas no `COMPARATIVO.md`, não as 128 cartas.
- A lista na Mana Pool pode ter mudado depois de 2026-12-10.
