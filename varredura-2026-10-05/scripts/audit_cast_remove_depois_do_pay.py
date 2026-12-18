"""Classe (s) da Regra #10 do CLAUDE.md: a carta que esta sendo CONJURADA tem de sair da mao ANTES de o custo ser pago.

Regra do jogo (rules-cache/comprehensive-rules.txt):
  601.2a "To propose the casting of a spell, a player first moves that card (or a copy of that card) from where it is to the stack."
  601.2h "The player pays the total cost."
Entao nenhum gatilho de uma habilidade de mana usada no pagamento (sacrificar um artefato, landfall, ficha, 'put a card from your hand onto the battlefield')
alcanca a carta que ja esta na pilha. Um simulador que paga primeiro e so' depois faz `hand.remove(carta)` deixa essa janela aberta: o Lotus Petal sacrificado no
pagamento volta por earthbend, dispara o landfall do Kodama of the East Tree, que poe a PROPRIA carta que esta sendo conjurada em campo, e o `hand.remove`
seguinte quebra (ValueError, Toph, semente 3007522, 2026-12-16). Corrigido so' no Toph (chave CAST_LEAVES_ZONE_BEFORE_PAY).

O QUE ESTE SCRIPT E' (e nao e'): TRIAGEM ESTATICA por regex, nao executa nada e nao prova defeito. Lista, por funcao de conjuracao, a posicao da 1a chamada de pagamento e da 1a remocao da mao.
'REMOVE DEPOIS DO PAY' e' so' candidato: o defeito so' dispara se algum pagamento puder mexer na mao ou pôr a carta em campo; a leitura do corpo e' a mao e a prova e' um teste dirigido
(ver toph-naya/test_candidatas_toph.py::test_carta_conjurada_ja_saiu_da_mao_durante_o_pagamento).
Arquivos sem nenhuma funcao de conjuracao com as DUAS chamadas reconhecidas saem como 'NAO VARRIDO' (o regex nao os cobriu), para o escopo ficar declarado em vez de silencioso (Regra #7).

Uso (da raiz do repositorio ou de qualquer lugar): python3 -I varredura-2026-10-05/scripts/audit_cast_remove_depois_do_pay.py
"""
import glob, os, re

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
os.chdir(RAIZ)

NOME_FUNC = re.compile(r"\s*def (\w*cast\w*|resolve_permanent_spell|resolve_spell)\s*\(")
EXCLUI_FUNC = re.compile(r"\s*def (can_cast|_castable_now|on_cast\w*|on_spell_cast|\w*_unlocks_cast)\b")
PAY = re.compile(r"\bpay\w*\(|\bspend\w*\(|\buse_mana\(|\bconsume_mana\(")
REM = re.compile(r"\bhand\.(remove|pop)\(|remove_from_hand\(|\bhand\s*=\s*\[")

arquivos = sorted(
    p for p in glob.glob("*/*goldfish*v1*.py")
    if not p.endswith("_original.py") and "/test_" not in p
)

total_depois = 0
nao_varridos = []
for p in arquivos:
    src = open(p, encoding="utf-8").read().splitlines()
    achou_ambos = 0
    linhas = []
    for i, ln in enumerate(src):
        if not NOME_FUNC.match(ln) or EXCLUI_FUNC.match(ln):
            continue
        j = i + 1
        while j < len(src) and not re.match(r"(def |class )", src[j]):
            j += 1
        body = src[i:j]
        # `pay(..., dry=True)` e' so' conferencia de que da' pra pagar (nao gasta nada): nao conta como pagamento
        pay_i = next((k for k, l in enumerate(body) if PAY.search(l) and not re.search(r"dry\s*=\s*True", l)), None)
        rem_i = next((k for k, l in enumerate(body) if REM.search(l)), None)
        if pay_i is None or rem_i is None:
            ordem = "sem pay/remove na funcao"
        else:
            achou_ambos += 1
            ordem = "REMOVE DEPOIS DO PAY" if rem_i > pay_i else "remove antes do pay"
            if rem_i > pay_i:
                total_depois += 1
        linhas.append(f"{p:62s} L{i + 1:<5d} {ln.strip()[:46]:46s} {ordem}")
    for l in linhas:
        print(l)
    if achou_ambos == 0:
        nao_varridos.append(p)
        print(f"{p:62s} NAO VARRIDO: nenhuma funcao de conjuracao com pay E remove reconhecidos pelo regex ({len(linhas)} funcoes de nome 'cast' lidas)")

print()
print(f"arquivos lidos: {len(arquivos)} | funcoes 'REMOVE DEPOIS DO PAY': {total_depois} | arquivos NAO VARRIDOS: {len(nao_varridos)}")
for p in nao_varridos:
    print("  nao varrido:", p)
