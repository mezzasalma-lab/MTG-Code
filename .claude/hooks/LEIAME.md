# Hook de consulta obrigatória às regras permanentes

Criado em 2026-12-11 (Regra 22 de `references/user-standing-rules.md`).

## Por que existe

Cobranças literais do usuário, na análise do goldfish manual #7 da Tam:

- *"Não é para vc analisar o que eu mando sem ler as regras e segui-las!"*
- *"Do que adianta nós criarmos regras se vc não as segue?"*
- Ao ser oferecido o hook: *"Quero o hook que obrigue a consultar as regras sempre sim!"*

A Regra 11 já mandava ler `references/user-standing-rules.md` antes de agir. Escrever a regra
não bastou (o mesmo erro voltou), então a consulta passou a ser imposta pela harness do Claude Code,
não pela minha disciplina.

## O que ele faz (3 eventos, um script: `rules_gate.py`)

| Evento | Subcomando | Efeito |
|---|---|---|
| `UserPromptSubmit` | `prompt` | Injeta no contexto um lembrete e o **índice** das regras (22 do `user-standing-rules.md` + 10 do `CLAUDE.md` em 2026-12-11; extraído dos arquivos na hora, nunca de cópia), com os caminhos e o número de linhas. |
| `PreToolUse` (todas as ferramentas) | `pre` | **Nega** a ferramenta até que `references/user-standing-rules.md` tenha sido lido **inteiro** com a ferramenta `Read` na janela atual. Se o turno mexe em simulador, exige também `references/goldfish-sim-card-rules.md`. |
| `Stop` | `stop` | **Bloqueia o fim do turno** (até 2 vezes) se as regras não foram lidas inteiras na janela atual. Pega o turno que só responde texto, sem usar ferramenta. |

### O que conta como "lido inteiro"

- Resultado de `Read` sem erro, cujas linhas devolvidas (`toolUseResult.file.startLine` + `numLines`)
  cobrem `1..totalLines` **contíguas desde a linha 1**. Dois Reads em partes (1-400 e 401-847) valem.
- **Não contam:** trecho avulso, `grep`, `cat` por Bash, `Read` de outro arquivo com o mesmo nome fora de
  `references/`, `Read` ainda sem resultado, `Read` com erro.

### Janela ("quando a leitura expira")

- Padrão `per_turn`: desde o **último prompt real do usuário** ou a **última compactação de contexto**, o que vier depois.
  Compactar apaga as regras do contexto, então a leitura anterior deixa de valer (acontece no meio de um turno também).
- Alternativa `per_context`: só a compactação zera (mais barato; a Regra 11 pede por turno, por isso não é o padrão).
- Não são prompts: `<task-notification>`, comandos de barra, `[Request interrupted`, feedback de Stop hook,
  conteúdo de skill, resumo de compactação, mensagens do meio do turno (`queued_command`).

### Trabalho de simulador (exige também `goldfish-sim-card-rules.md`)

`Edit`/`Write`/`NotebookEdit` de `.py` cujo caminho contenha `goldfish`, `/testes/`, `/abgen`, `/orquestracao/` ou
`varredura-*/scripts/`; ou `Bash` com `python`/`python3` rodando `goldfish|abgen|rodar_testes|t_manual|det_check|audit_`.
É heurística de caminho/nome: editar o log `.md` do deck **não** é trabalho de simulador.

### Escotilhas e tetos (para nunca travar a sessão)

- `Read` dos dois arquivos de regras e `Read`/`Edit`/`Write` de qualquer caminho com `/.claude/` nunca são negados.
- Subagentes (`agent_id`) ficam fora do escopo.
- Teto de **12 negativas** de PreToolUse e de **2 bloqueios** de Stop por turno: depois disso libera
  (`systemMessage` visível) e registra `CAP-fail-open`.
- **Falha aberta e visível:** erro interno, transcript ilegível ou sem `transcript_path` liberam a ferramenta
  e, fora do PreToolUse, mostram `systemMessage` "Hook de regras (...) falhou e liberou". Transcript que existe
  mas sem nenhuma entrada reconhecida também é erro (hook vácuo é pior que hook ausente).

## Configuração, custo e como desligar

- Modo: arquivo `.claude/hooks/rules-gate.mode` com `per_turn` | `per_context` | `off`, ou a variável
  `MTG_RULES_HOOK_MODE` (a variável vence o arquivo). Ou `/hooks` no Claude Code para ver, editar ou desligar.
- Registro de cada decisão: `.claude/hooks/.state/events.log` (gitignorado): `hora<TAB>evento<TAB>sessão<TAB>decisão<TAB>detalhe`.
- **Custo (estimativa por bytes, não medida em tokens):** `user-standing-rules.md` ≈ 20 mil tokens e
  `goldfish-sim-card-rules.md` ≈ 13 mil por leitura inteira, mais ≈ 1,5 mil do índice injetado. Em `per_turn`, isso
  é pago **a cada prompt** (e de novo depois de cada compactação), então a janela de contexto enche mais rápido
  e compacta mais vezes. `per_context` corta esse custo; não é o padrão porque a Regra 11 pede consulta por turno.
- Os arquivos de regras crescem; o custo cresce junto.

## O que o hook garante e o que NÃO garante (Regra #7: escopo declarado)

**Garante:** que o arquivo foi **lido inteiro** na janela atual antes de qualquer ferramenta e antes de encerrar o turno.

**NÃO garante:**

- **Aplicação.** Ler não é seguir. O hook força a consulta; que eu aplique as regras ao pedido continua sendo
  disciplina (o índice injetado e o texto do bloqueio só lembram disso).
- **Turno só de texto:** é pego só pelo `Stop`, **depois** de a resposta estar escrita (o bloqueio manda reler e reavaliar).
- **Subagentes** não são checados.
- **Leitura via `cat`/`grep`/trecho** não vale, mas também não há como o hook saber se li com atenção.
- Outras consultas obrigatórias **não são impostas**: oráculo no `scryfall-cache` (Regras 14/15), `rules-cache`
  (Regra 18), documentação do deck (Regra #4), arquivar resultados (Regra #8), perguntar dúvidas antes de compilar goldfish manual.
- A detecção de "trabalho de simulador" é por nome/caminho; um simulador fora desses nomes não aciona a leitura do
  arquivo de regras de simulador.
- Depois do teto (12/2) o hook libera, de propósito.

## Verificação feita (2026-12-11) e o que ficou de fora

Saída arquivada em `TESTES-SAIDA.txt`.

- **Bateria `test_rules_gate.py`:** 56 testes com transcripts sintéticos no formato real do Claude Code + 4 contra o
  transcript real desta sessão (60/60). Cada caso positivo tem controle negativo (leitura parcial, buraco no início,
  `is_error`, leitura pendente, `cat` por Bash, outro caminho com o mesmo nome, leitura de turno anterior, compactação
  nos dois modos, mensagem meta/interrupção/`task-notification` que não abre turno, subagente, modo `off`,
  transcript ausente ou lixo, tetos de 12 e 2).
- **Teste de mutação `teste_mutacao.py`:** 16 quebras do hook; a bateria falhou em todas (controle sem mutação 56/56;
  cada mutação aplicada exatamente 1×). Sem isso a bateria poderia ser vácua.
- **A harness disparou o hook ao vivo, `PreToolUse`:** linhas de `events.log` com o `session_id` real da sessão
  (os testes usam outro id e outra pasta de estado): `allow`, `DENY` (sonda que tocava `goldfish` sem as regras do simulador lidas),
  `allow` de novo depois da leitura.
- Achado de manutenção (2026-12-11): depois de uma 2ª compactação a bateria deu 59/60 porque o bloco REAL
  recortava o transcript "4 linhas depois do último Read" e a harness tinha separado os dois Reads em linhas distantes;
  o hook estava certo (liberou ao vivo), o teste foi trocado para casar `tool_use_id` e voltou a 60/60.

**Não verificado até a data do commit:** `UserPromptSubmit` e `Stop` disparados pela harness (só o `PreToolUse` foi
observado no `events.log`); o formato de resposta deles foi conferido só contra a documentação das ferramentas e os testes.
Conferir `grep -E '\sprompt\s|\sstop\s' .claude/hooks/.state/events.log` depois do próximo prompt e do fim do próximo turno.
Compactação no meio de um turno forçando releitura: coberta por teste sintético e pelo transcript real, não provocada ao vivo de propósito.

## Como alterar com segurança

1. Mudou `rules_gate.py`? Rode `python3 -I .claude/hooks/test_rules_gate.py` (56 testes; passe o caminho de um transcript real
   como argumento ou em `MTG_REAL_TRANSCRIPT` para os 4 testes REAL, 60 no total) **e** `python3 -I .claude/hooks/teste_mutacao.py`
   (tem de dar "todas as mutações foram pegas"). Teste novo sem mutação que o derrube também é suspeito.
2. Hook novo ou alterado: reabrir `/hooks` (ou iniciar nova sessão) se a harness não recarregar; confirmar uma linha nova no `events.log`.
3. `.gitignore` deixa versionados `.claude/settings.json` e `.claude/hooks/` e ignora `.claude/hooks/.state/` e o resto de `.claude/`
   (por exemplo `settings.local.json`). Antes disso `.claude/` inteiro era ignorado e o hook não iria para o GitHub.
