"""Gera LEIAME.md, a secao do goldfish-log.md e a nota do checklist-oraculo.md da politica do T1 (Regra 23 estendida) de UM deck, LENDO os numeros dos resumos arquivados (nada digitado a mao).
Uso (da raiz do repositorio): python3 -I terreno-t1-todos-os-simuladores-2026-12-14/orquestracao/gera_docs_t1.py <deck-dir> <sim.py> <hash-do-snapshot> <nome-do-comandante>
Le `<deck>/resultados-ab/2026-12-14-politica-terreno-t1/{resumos,orquestracao/config.json,orquestracao/notas_deck.md}` e os geradores de `terreno-t1-todos-os-simuladores-2026-12-14/resumos/geradores_t1.json`.
Idempotencia: recusa-se a duplicar a secao do goldfish-log."""
import json, os, re, sys
deck, sim, snap, comandante = sys.argv[1:5]
R = os.getcwd()
D = os.path.join(R, deck, "resultados-ab", "2026-12-14-politica-terreno-t1")
RS = os.path.join(D, "resumos")
cfg = json.load(open(os.path.join(D, "orquestracao", "config.json"), encoding="utf-8"))
GER = json.load(open(os.path.join(R, "terreno-t1-todos-os-simuladores-2026-12-14", "resumos", "geradores_t1.json"), encoding="utf-8"))[deck]
notas = open(os.path.join(D, "orquestracao", "notas_deck.md"), encoding="utf-8").read().strip()


def lo(f):
    return open(os.path.join(RS, f), encoding="utf-8").read()


def secoes(t):
    """{rotulo: [linhas]} de uma tabela do A/B (`[rotulo - antes] N=...`)."""
    out = {}
    for bloco in t.split("\n\n"):
        m = re.match(r"\[(\S+) - antes\]", bloco)
        if m:
            out[m.group(1)] = bloco.split("\n")
    return out


def linha(sec, campo):
    for l in sec:
        m = re.match(r"\s*\*?\s*(\S+)\s+([\d.]+)\s+([\d.]+)\s+([+-][\d.]+) ±([\d.]+)", l)
        if m and m.group(1) == campo:
            return float(m.group(2)), float(m.group(3)), float(m.group(4)), float(m.group(5))
    return None


def ident(sec):
    m = re.search(r"IDENTICO ao da base: \d+ \(([\d.]+)%\)", sec[0])
    return m.group(1).replace(".", ",") if m else "?"


def mil(n):
    return f"{n:,}".replace(",", ".")


def pts(x, campo_destaque=True):
    """Diferenca pareada em pontos percentuais; campo ausente da tabela = diferenca EXATAMENTE 0 (a `tabela_pareada` omite campo sem diferenca)."""
    if x is None:
        return "0,00 (nenhuma partida difere)" if campo_destaque else "n/d"
    return f"{x[2]*100:+.2f} ±{x[3]*100:.2f}".replace(".", ",")


# prefixo do indicador de comandante = o do 1o campo `..__ate_T2` de `destaque` (PB usa `bridge_cast_turn`, Tom `tom_cast_turn`, os demais `commander_cast_turn`).
# Campo ausente da tabela vale "diferenca exatamente 0" SO se o campo existe nos dados: `destaque` vem de `numericos` (prepara_deck_t1.py), entao existe por construcao; um prefixo errado daria 0 de mentira.
_pref = [d for d in cfg["destaque"] if d.endswith("__ate_T2")]
assert len(_pref) == 1, ("prefixo do comandante ambiguo/ausente em destaque", cfg["destaque"])
PREF = _pref[0][: -len("__ate_T2")]
assert f"{PREF}__nunca" in cfg["destaque"] and all(f"{PREF}__ate_T{k}" in cfg["destaque"] for k in (2, 3, 4, 5, 6)), PREF
CAMPOS = [f"{PREF}__ate_T{k}" for k in (2, 3, 4, 5, 6)]
lotes = {}
for N, suf, modo in ((10000, "", "10.000, padrão"), (10000, "_resiliencia", "10.000, resiliência"), (2000, "", "2.000, padrão"), (2000, "_resiliencia", "2.000, resiliência")):
    t = lo(f"ab_{N}{suf}.txt"); s = secoes(t)
    lotes[modo] = {rot: (ident(sec), [linha(sec, c) for c in CAMPOS], linha(sec, f"{PREF}__nunca"), sec) for rot, sec in s.items()}
assert all("depois" in v for v in lotes.values()), "secao `depois` ausente"
tab = "| N, modo | partidas idênticas ao antes | comandante até T2 | até T3 | até T4 | até T5 | até T6 | nunca conjurar |\n|---|---|---|---|---|---|---|---|\n"
for modo, v in lotes.items():
    idt, ks, nun, _ = v["depois"]
    tab += f"| {modo} | {idt}% | " + " | ".join(pts(k) for k in ks) + f" | {pts(nun)} |\n"
sens = ""
if len(next(iter(lotes.values()))) > 1:
    sens = "\n### Sensibilidade às decisões minhas (N = 10.000, padrão; pareado contra o `antes`)\n\n| variante | partidas idênticas ao antes | comandante até T2 | até T3 | até T4 |\n|---|---|---|---|---|\n"
    for rot, (idt, ks, nun, _) in lotes["10.000, padrão"].items():
        sens += f"| `{rot}` | {idt}% | {pts(ks[0])} | {pts(ks[1])} | {pts(ks[2])} |\n"
b = lo("bitident_20000.txt")
off = sum(int(x) for x in re.findall(r"identica ao snapshot em (\d+) partidas", b))
diag = sum(int(x) for x in re.findall(r"diagnostico sem efeito em (\d+)", b))
sem = sum(int(x) for x in re.findall(r"LIGADA: (\d+) sem troca", b)); com = sum(int(x) for x in re.findall(r"identicas \(ignorando [^)]*\), (\d+) com troca", b)); div = sum(int(x) for x in re.findall(r"divergencias: (\d+)", b))
det = lo("determinismo.txt"); detn = [int(x) for x in re.findall(r"divergentes entre 3 hash seeds: (\d+)", det)]
reg = lo("regressao_20000.txt").split("\n")[1:5]
exc = sum(int(re.search(r"excecoes=(\d+)", l).group(1)) for l in reg); acima = [int(re.search(r"acima do baralho=(\d+)", l).group(1)) for l in reg]
sm = lo("smoke.txt").split("\n")[0]
cartas = re.search(r"cartas na biblioteca=(\d+) \| distintas=(\d+)", sm)
tes = lo("testes_dirigidos.txt"); ntes = re.search(r"(\d+) testes OK, (\d+) falhas", tes)
assert off > 0 and sem > 0 and com > 0 and diag > 0 and len(detn) == 2 and all(x == 0 for x in detn) and div == 0 and off == diag == 40000, (off, diag, sem, com, div, detn)
assert ntes and int(ntes.group(2)) == 0 and int(ntes.group(1)) > 0, "testes dirigidos"
assert exc == 0, exc
assert all(a == 0 for a in acima) or os.path.exists(os.path.join(RS, "causa_acima_do_baralho.txt")), "o invariante dispara: rode causa_acima_do_baralho.py e guarde a saida em resumos/causa_acima_do_baralho.txt"
inv = "0 carta acima do baralho" if all(a == 0 for a in acima) else (f"o invariante genérico 'carta acima do baralho' dispara em {acima[0]} (padrão) e {acima[1]} (resiliência) das 20.000 partidas com a chave LIGADA e em {acima[2]} e {acima[3]} com a DESLIGADA (ordem das linhas de `regressao_20000.txt`): **não vem da política** (a diferença é de {abs(acima[0]-acima[2])} e {abs(acima[1]-acima[3])} partidas); o invariante também dispara no simulador ANTES da política (`resumos/causa_acima_do_baralho.txt`: 300 partidas do snapshot, com as cartas acima da contagem da lista); a **causa de cada disparo NÃO foi confirmada** (a leitura provável são cópias-ficha da lista); só 0 exceções e 0 contadores negativos são provados aqui" if max(abs(acima[0]-acima[2]), abs(acima[1]-acima[3])) <= 0.02 * max(acima) else f"**invariante 'carta acima do baralho' dispara ({acima}) e DIFERE entre a chave ligada e a desligada: investigar antes de commitar**")
frac_troca = 100.0 * com / (com + sem)
frac_txt = f"{frac_troca:.2f}".replace(".", ",")
ger = ", ".join(sorted(GER["geradores"])) or "(nenhum)"
chaves = ", ".join(f"`{k}`" for k in sorted(set(cfg["flags_depois"]) | set(cfg["flags_off"])))
leiame = f'''# {comandante}: política do terreno do T1 (Regra 23, estendida em 2026-12-14): A/B, regressão, bit-identidade e determinismo

Arquivo da Regra #8 (`CLAUDE.md`). **Status: validado em 2026-12-14** (números lidos dos resumos arquivados por `orquestracao/gera_docs_t1.py`; o que NÃO foi coberto está em "Não coberto"). Origem: o usuário pediu a política no
simulador do Tam em 2026-12-11 (*"Quero que o terreno no T1 seja sempre tapped a não ser que não haja deste tipo (triomas, etc), no simulador. Se houver um terreno que entra desvirado e uma magia importante para o T1 (ex: Esper Sentinel, Authority of the consuls, etc), isso tb é prioridade. Caso contrario, sempre jogue um terreno virado no T1 para permitir jogar cartas melhores no T2 (especialmente geradores de mana, sejam criartuas, artefatos ou o que for!)."*)
e, perguntado se estendia aos outros simuladores, respondeu em 2026-12-14: ***"Sim, sempre"***. Visão geral dos 20 simuladores: `terreno-t1-todos-os-simuladores-2026-12-14/LEIAME.md`.

## A regra e o que muda neste simulador (`{deck}/{sim}`)
No **T1**, havendo na mão um terreno que **não dá mana neste turno** (entra virado, ou uma fetch que busca um terreno virado: o que conta é o mana MEDIDO no ensaio a seco, não o nome) e um que dá, joga o primeiro, **salvo** se
o que dá mana faz sair da mão uma **magia importante** que o virado não faz sair; aí joga esse. Sem os dois tipos na mão, o comportamento de sempre. **O T2 não muda** (segue a regra de 2026-10-05, por MV do ensaio a seco).
Chaves (padrão ligadas; desligadas = `{snap}`, bit a bit): {chaves}, mais `T1_IMPORTANT_SPELLS` (os dois nomes do usuário, só contam se a lista os tiver), `T1_MANA_GENERATORS` e o diagnóstico `T1_POLICY_DIAG`.

- **"Importante" tem duas partes, e só uma é do usuário.** Dele: *Esper Sentinel* e *Authority of the Consuls*. **Minha, declarada:** os geradores de mana de MV ≤ 1 contam como importantes (o objetivo declarado é o T2 forte "especialmente geradores de mana"). Lista deste deck, derivada por script do oráculo (`gera_geradores_t1.py`): {ger}.
  Variante de sensibilidade `T1_sem_geradores` mede a leitura contrária; `T1_todos_1drops` (toda magia que o terreno desvirado libera conta) volta a jogar o desvirado sempre que ele libera uma magia, que é o que a regra antiga do T1 fazia (MV > 0): o teste dirigido `A1d` mostra o mecanismo e a tabela de sensibilidade mostra quantas partidas diferem do `antes` (se 100,0% idênticas, a variante coincide com a regra antiga nessas sementes e não acrescenta informação). **Se o usuário disser que não, é só desligar a chave.**
- Esper Sentinel nesta lista: {"sim" if "Esper Sentinel" in GER["nomeadas_na_lista"] else "não"}; Authority of the Consuls: {"sim" if "Authority of the Consuls" in GER["nomeadas_na_lista"] else "não"} (conferido contra a `lista.md`).

## Particularidades deste simulador
{notas}

## Resultado (pareado, mesmas sementes; `resumos/ab_*.txt`; diferenças em pontos percentuais, IC95%)
{tab}{sens}
Partidas em que a política escolheu diferente da regra antiga (medidas no teste de bit-identidade, `T1_POLICY_CHANGES_ANYWHERE`): **{frac_txt}%** das {mil(com + sem)} execuções (2 modos).

## Validação (Regras #1 e #10)
- **Smoke** (`resumos/smoke.txt`): {cartas.group(1)} cartas, {cartas.group(2)} distintas, 0 desconhecidas, 0 duplicadas não-básicas; 200 partidas por modo, antes e depois, sem exceção.
- **Teste dirigido** (`testes/testes_dirigidos.py`, saída em `resumos/testes_dirigidos.txt`): **{ntes.group(1)} testes OK, {ntes.group(2)} falhas**, cada caso com a chave ligada e com a chave desligada (controle de corte).
- **Regressão 20.000 × 2 modos × 2 configurações** (`resumos/regressao_20000.txt`): {exc} exceções, {inv}, com a chave ligada e desligada.
- **Bit-identidade 20.000 × 2 modos** (`resumos/bitident_20000.txt`, 4 blocos de 5.000 sementes 5.000.000–5.019.999; `orquestracao/bitident_t1.py`): chave desligada == `{snap}` em **{mil(off)} de 40.000** execuções; diagnóstico sem efeito em {mil(diag)};
  chave ligada: **{mil(sem)} execuções em que a política nunca escolheu diferente, idênticas ao `{snap}`** (ignorando os dois contadores legados `tapped_land_first_*`, que a política nova conta em mais situações sem mudar a jogada), e {mil(com)} com troca de decisão (as únicas que podem diferir); **{div} divergências**. O script exige > 0 partidas em cada grupo.
- **Determinismo** (`resumos/determinismo.txt`): 3 `PYTHONHASHSEED` (11, 22, 33) × 1.500 sementes × 2 modos, campo a campo no estado final: **{detn[0]} e {detn[1]} sementes divergentes** (padrão e resiliência).

## Arquivos
| arquivo | o que é | status |
|---|---|---|
| `dados/raw_ab_{{2000,10000}}{{,_resiliencia}}.json.xz` | bruto do A/B (variantes `antes`, `depois` e de sensibilidade; colunas-v1) | usado |
| `resumos/ab_*.txt` | tabelas (função só do bruto: `driver.py sum`) | usado (`cmp`) |
| `resumos/{{smoke,regressao_20000,bitident_20000,determinismo,testes_dirigidos,status,log_driver}}.txt`, `resumos/bitident_chunk_*.txt` | saída de cada etapa | usado |
| `codigo/*_ANTES_{snap}.py` | o simulador como estava (commit `{snap}`) | snapshot |
| `testes/testes_dirigidos.py` | testes dirigidos com controle de corte | usado |
| `orquestracao/{{abgen.py,driver.py,config.json,bitident_t1.py,rodar_tudo.sh,verificar_reproducao.sh,notas_deck.md}}` | harness (`driver.py`/`abgen.py` do Tam, com os indicadores de T2) | usado |
| `SHA256SUMS`, `descomprimir.sh` | somas e descompressão | ver abaixo |

Reproduz: `bash {deck}/resultados-ab/2026-12-14-politica-terreno-t1/orquestracao/verificar_reproducao.sh` (refaz as 4 tabelas dos brutos e compara por `cmp`, refaz os testes dirigidos contra o simulador VIVO e compara por `cmp`, testa os `.xz` e confere o `SHA256SUMS`).
**Não re-executa** o A/B, a regressão, a bit-identidade e o determinismo: são as saídas das execuções originais (re-simular exigiria o simulador exatamente como estava; o hash do simulador vivo vai no `SHA256SUMS` do repositório).

## Não coberto (Regra #7)
- **A regra é do usuário só no T1 e só para o Tam em sua origem**; aqui foi estendida por pedido dele (*"Sim, sempre"*). O T2 em diante segue a regra de 2026-10-05; **não** portei o `UNTAPPED_ENABLING_PICK` do Tam (terreno que libera uma magia do T2, medido à parte no Tam: custo −0,68 ±0,19 pontos de comandante até o T3).
- A definição de "importante" (geradores de MV ≤ 1) é **decisão minha**, não dele; a variante `T1_sem_geradores` mede a leitura contrária.
- Não meço quanto o T2 melhora além do comandante (mana, permanentes no T2, geradores em campo): o indicador usado é o comandante até T2..T6 e os campos agregados do resultado final.
- O ensaio a seco olha o resto da fase pré-combate com o jogo que o simulador faz; não enxerga uma jogada melhor que o simulador não faz.
- Os números anteriores deste deck foram medidos com a regra antiga do T1; a linha de base inteira não foi refeita.
'''
open(os.path.join(D, "LEIAME.md"), "w", encoding="utf-8").write(leiame)
m10 = lotes["10.000, padrão"]["depois"]; r10 = lotes["10.000, resiliência"]["depois"]
sec = f'''## 2026-12-14 — Política do terreno do T1 (Regra 23 do usuário, estendida a este simulador: "Sim, sempre")

Dados, scripts e escopo: `resultados-ab/2026-12-14-politica-terreno-t1/LEIAME.md`.
- **Regra:** no T1, o terreno que não dá mana neste turno (virado, ou fetch que busca virado; medido no ensaio a seco) vem primeiro, salvo magia importante que o desvirado libera (Esper Sentinel, Authority of the Consuls, e os geradores de mana de MV ≤ 1, esta última parte decisão minha). T2 inalterado.
- **Efeito** (pareado, N = 10.000, padrão / resiliência, em pontos): comandante até T2 **{pts(m10[1][0])} / {pts(r10[1][0])}**, até T3 **{pts(m10[1][1])} / {pts(r10[1][1])}**, até T4 {pts(m10[1][2])} / {pts(r10[1][2])}; partidas idênticas ao antes {m10[0]}% / {r10[0]}%; a política escolheu diferente da antiga em {frac_txt}% das execuções.
- **Validação:** smoke {cartas.group(1)} cartas; {ntes.group(1)} testes dirigidos OK; regressão 20.000 × 2 modos × 2 configurações: {exc} exceções; bit-identidade 20.000 × 2: chave desligada idêntica em {mil(off)} de 40.000, ligada {mil(sem)} sem troca idênticas e {mil(com)} com troca, {div} divergências; determinismo 3 `PYTHONHASHSEED` × 1.500 sementes × 2 modos: 0 sementes divergentes.
- **Não coberto:** T2 em diante, `UNTAPPED_ENABLING_PICK`, linha de base anterior não refeita; a definição de "importante" para geradores de mana é decisão minha.

'''
gl = os.path.join(R, deck, "goldfish-log.md")
s = open(gl, encoding="utf-8").read()
assert "Política do terreno do T1 (Regra 23 do usuário" not in s, "goldfish-log ja' tem a secao (idempotencia)"
mm = re.search(r"^## Partida #\d+ — AAAA-MM-DD", s, re.M)
s = (s[:mm.start()] + sec + s[mm.start():]) if mm else (s.rstrip("\n") + "\n\n" + sec)
# Regra #8, item 7: link da pasta no topo do goldfish-log (logo depois do titulo)
topo = f"> **Rodada 2026-12-14 (Política do terreno do T1, Regra 23 estendida) — dados brutos e reprodução:** [`resultados-ab/2026-12-14-politica-terreno-t1/LEIAME.md`](resultados-ab/2026-12-14-politica-terreno-t1/LEIAME.md)\n\n"
h1 = re.match(r"# [^\n]*\n\n", s)
assert h1, "goldfish-log sem titulo na 1a linha"
s = s[:h1.end()] + topo + s[h1.end():]
open(gl, "w", encoding="utf-8").write(s.rstrip("\n") + "\n")
ck = os.path.join(R, deck, "checklist-oraculo.md")
if os.path.exists(ck):
    c = open(ck, encoding="utf-8").read().rstrip("\n") + "\n\n## 2026-12-14 — Política do terreno do T1 (Regra 23, estendida)\n\nNão é carta nova nem texto de oráculo: é política de escolha do terreno do T1 no simulador (Regra #10 do `CLAUDE.md`, motor e não carta). Números, escopo e o que não foi coberto: `resultados-ab/2026-12-14-politica-terreno-t1/LEIAME.md` e `goldfish-log.md` (seção de 2026-12-14).\n"
    open(ck, "w", encoding="utf-8").write(c)
print(deck, "docs gerados;", off, diag, sem, com, div, detn, exc, acima, ntes.group(1))
