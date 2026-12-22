"""ACHADO (2026-12-11), NAO corrigido: o solver de pagamento (`_plan`, tam_goldfish_v1.py) alimenta o conversor (Mossfire Valley `{1},{T}: Add {R}{G}`, filtros) com a unidade MENOS flexivel
(`min(cand, key=(piscina primeiro, menos cores))`), sem tentar as outras. Se a unidade escolhida e' a unica fonte de uma cor que a magia pede, o plano falha embora exista pagamento legal.
Caso: Breeding Pool ({T}: {G} ou {U}) + Mossfire Valley + Ignoble Hierarch ({T}: {B}, {R} ou {G}) -> Tam `{1}{G}{U}`.
  Pagamento legal: Ignoble paga o {1} do Mossfire -> {R}{G}; Breeding Pool -> {U}; {G} = o G do Mossfire, {U} = Breeding Pool, {1} = o R do Mossfire.
  O solver alimenta o Mossfire com o Breeding Pool (2 cores < 3 cores do Ignoble), perde o unico {U} e declara a Tam NAO conjuravel.
Uso: python3 -I achado_conversor_guloso.py   (le o simulador VIVO ../../../tam_goldfish_v1.py e os helpers de ../../../testes/harness.py)"""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
sys.path.insert(0, os.path.join(DECK, "testes"))
from harness import mk, T

CASOS = [
    # (campo, esperado pelas REGRAS, comentario)
    (["Breeding Pool", "Mossfire Valley", "Ignoble Hierarch"], True, "FALHA DO SOLVER esperada: Ignoble paga o {1} do Mossfire"),
    (["Breeding Pool", "Mossfire Valley", "Noble Hierarch"], True, "controle: Noble ({G}/{W}/{U}) tambem faz {U}, o plano guloso fecha"),
    (["Breeding Pool", "Mossfire Valley", "Birds of Paradise"], True, "controle: Birds faz qualquer cor"),
    (["Breeding Pool", "Mossfire Valley", "Sol Ring"], True, "controle: Sol Ring paga o {1}"),
    (["Breeding Pool", "Command Tower", "Ignoble Hierarch"], True, "controle de corte: sem o conversor, Ignoble + Pool + Tower fecha"),
    (["Breeding Pool", "Mossfire Valley", "Command Tower"], True, "controle: Tower paga o {1}"),
]
ruim = 0
print("Tam `{1}{G}{U}` conjuravel (campo, turno 2, todas as fontes desviradas e sem doenca de invocacao):")
for bf, esperado, nota in CASOS:
    st = mk(hand=[], bf=bf, turn=2, lib=["Command Tower"] * 40)
    got = T.can_cast_name(st, "Tam, the Possibility", "cz")
    marca = "ok " if got == esperado else "DIVERGE (simulador diz %s; as regras dizem %s)" % (got, esperado)
    if got != esperado:
        ruim += 1
    print(f"  {marca:<6} {bf}  | {nota}")
print(f"{ruim} divergencia(s) do solver contra as regras (esperado hoje: 1, o primeiro caso).")
