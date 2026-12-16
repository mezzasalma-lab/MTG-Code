"""Triagem ESTATICA (nao executa nada): em cada simulador, a funcao de conjuracao tira a carta da mao ANTES ou DEPOIS de pagar o custo? CR 601.2a: a carta vai para a pilha antes do pagamento,
entao um gatilho de uma habilidade de mana (sacrificar um artefato, landfall, ficha, 'put a card from your hand onto the battlefield') nao pode alcancar a carta que esta sendo conjurada.
Achado em 2026-12-16 no Toph (semente 3007522 com Lotus Petal: ValueError em `state.hand.remove`). Regex por nome de funcao/linha; so' lista candidatos, a leitura do corpo e' a mao.
Uso: python3 -I varre_remove_depois_do_pay.py   (da raiz do repositorio; sai a lista)"""
import glob, os, re
RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
os.chdir(RAIZ)
for p in sorted(glob.glob("*/*_goldfish_v1.py")):
    src = open(p, encoding="utf-8").read().splitlines()
    for i, ln in enumerate(src):
        if re.match(r"\s*def (cast_spell|cast_card|cast_from_hand|cast|resolve_cast|cast_with_mode)\b", ln):
            j = i + 1
            while j < len(src) and not re.match(r"(def |class )", src[j]):
                j += 1
            body = src[i:j]
            pay_i = next((k for k, l in enumerate(body) if re.search(r"\bpay\w*\(|spend_mana\(|pay_cost\(", l)), None)
            rem_i = next((k for k, l in enumerate(body) if re.search(r"hand\.(remove|pop)\(|remove_from_hand\(", l)), None)
            ordem = "sem pay/remove na funcao" if pay_i is None or rem_i is None else ("REMOVE DEPOIS DO PAY" if rem_i > pay_i else "remove antes do pay")
            print(f"{p:55s} L{i + 1:<5d} {ln.strip()[:50]:50s} {ordem}")
