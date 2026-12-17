# ANDAMENTO — rodada "Teferi's Protection → Daydream" (Hei Bai), 2026-12-17

**Esta pasta é um instantâneo de trabalho em andamento, NÃO uma conclusão.** O `LEIAME.md`
definitivo (mapa arquivo → o que é → commit → status, comandos que reproduzem cada tabela,
`SHA256SUMS`, `cmp` de reprodutibilidade) só é escrito no commit que entregar o veredito (Regra #8).

## Estado no momento deste instantâneo

- **Pergunta do usuário:** *"E O QUE VC ACHA DE TROCAR TEFERI'S PROTECTION POR DAYDREAM?"* (nenhuma carta foi trocada em `lista.md`; nenhum Bracket mudou).
- **Feito:** oráculo e 7 rulings da Daydream (`dados/scryfall/`), enumeração de P/T e contadores (`resumos/enumera_pt_contadores.txt`), Commander Spellbook antes/depois com controles (`resumos/spellbook_daydream.txt`: 0 combos completos novos ou perdidos nas 11 trocas), 7 chaves novas de motor no `heibai_goldfish_v1.py` (padrão ligada; desligadas == snapshot em N=2.000 e N=20.000 × 2 modos, ANTES da otimização de velocidade `SHRINE_NAMES`), 43 testes dirigidos (`resumos/testes_dirigidos.txt`, também antes da otimização).
- **Em execução:** lote principal do A/B (N=10.000, sementes 7.100.000, `padrao` e `resiliencia`, motores `depois` e `motor_1216`) e, encadeado, o lote de sensibilidades. Os `.json.xz` de `dados/ab_hb_N10000_*` são os que já terminaram (conferidos com `xz -t`); faltam os demais.
- **NÃO feito ainda:** tabelas do A/B, modo de resiliência, sensibilidades, bit-identidade 20.000 × 2 e testes dirigidos reexecutados no arquivo FINAL do simulador, regressão 20.000 × 2, determinismo (3 `PYTHONHASHSEED`), mercado EDHREC/Archidekt (`orquestracao/mercado_daydream.py` escrito, não executado), documentação (`checklist-oraculo.md`, `goldfish-log.md`, `CLAUDE.md` classe (u)), sincronização da skill.
- **Números parciais (padrão, N=10.000) NÃO são conclusão:** a Teferi's é carta morta no modo padrão (o controle "blank instant" dá exatamente 0,00 contra a base), então o ganho da Daydream nesse modo compara contra um slot vazio; só a resiliência e as sensibilidades de política de mana dizem se o corte vale.
- Arquivos `superado_piloto_*`: piloto de N=2.000 (sementes 7.090.000), superado pelo lote principal; mantido e marcado, não apagado.
