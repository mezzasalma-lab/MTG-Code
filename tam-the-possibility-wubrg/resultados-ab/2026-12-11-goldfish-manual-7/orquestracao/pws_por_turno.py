"""Planeswalkers em campo no FIM de cada turno do goldfish manual #7, SO' do bruto (dados/goldfish_manual_7_bruto.json), por INTERVALO de presenca de cada permanente (id do playtester):
entra num evento `* -> battlefield` (da mao, da zona de comando ou de lugar nenhum), sai num evento `battlefield -> <outra zona>`. Ficha de Jace = nome "Jace" com token=True.
As 6 fichas-copia de Garruk do T6 (eventos 8 a 13, `tokenCopy`, sem contadores, nunca mais citadas) FICAM DE FORA: o usuario disse que foi misclick num menu e que apagou as fichas (resposta 2;
`dados/respostas_usuario_2026-12-11.txt`). Com `--com-copias-garruk` elas contam (so' para mostrar a diferenca; nao e' o jogo dele).
Este script e' ESPECIFICO deste log (a Tam, exilada pelo Oath no T6 evento 84, nao e' planeswalker; nada aqui e' da carta de outros turnos).
Uso: python3 pws_por_turno.py [--com-copias-garruk]"""
import json, os, sys, collections
AQUI = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
sys.path.insert(0, DECK)
import tam_goldfish_v1 as T

log = json.load(open(os.path.join(AQUI, "..", "dados", "goldfish_manual_7_bruto.json")))
COM_COPIAS = "--com-copias-garruk" in sys.argv


def eh_pw(e):
    n = e["name"]
    if e.get("tokenCopy") and not COM_COPIAS:
        return False
    return (e.get("token") and n == "Jace") or (n in T.CARD_DB and "planeswalker" in T.CARD_DB[n].types)


def contagem():
    """turno -> lista ordenada dos nomes em campo no fim do bloco."""
    entrou, saiu = {}, {}
    for t, blk in enumerate(log, 1):
        for e in blk:
            if not eh_pw(e):
                continue
            i, fz, tz = e["id"], e["fromZone"], e["toZone"]
            if tz == "battlefield" and fz != "battlefield" and i not in entrou:
                entrou[i] = (t, e["name"])
            elif fz == "battlefield" and tz != "battlefield" and i in entrou:
                saiu[i] = t
    out = {}
    for t in range(1, len(log) + 1):
        out[t] = sorted(nome for i, (ent, nome) in entrou.items() if ent <= t and (i not in saiu or t < saiu[i]))
    return out


if __name__ == "__main__":
    c = contagem()
    print("turno | planeswalkers em campo no fim do turno (so' do bruto" + ("; COM as 6 copias de Garruk do T6" if COM_COPIAS else "; sem as 6 copias de Garruk do T6 (misclick, resposta 2)") + ")")
    for t, nomes in c.items():
        print(f"T{t:2d} | {len(nomes)} | {', '.join(nomes)}")
