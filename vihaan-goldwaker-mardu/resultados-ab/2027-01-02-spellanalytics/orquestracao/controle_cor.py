#!/usr/bin/env python3
"""Controle positivo/negativo do diagnostico de cor: estado montado a mao; `pips_ok(color_sources(state), pips)` tem de dar False sem a cor e True com ela.
Uso: python3 -I controle_cor.py"""
import os, sys
HERE = os.path.abspath(os.path.dirname(__file__)); sys.path.insert(0, HERE)
import comparar_site as cs
cs.init("atual"); V = cs.W["V"]
pips = cs.W["PIPS"][V.COMMANDER]
print("pips do comandante lidos do cache:", pips)
def estado(bf):
    s = V.GameState(hand=[], library=[], mulligans=0); s.turn = 3; s.battlefield = list(bf); return s
casos = [
    ("3 Plains (so' W)", ["Plains", "Plains", "Plains"], False),
    ("Plains+Swamp+Mountain", ["Plains", "Swamp", "Mountain"], True),
    ("Command Tower + 2 Plains (1 fonte = 1 pip, condicao de Hall)", ["Command Tower", "Plains", "Plains"], False),
    ("Command Tower + Swamp + Plains", ["Command Tower", "Swamp", "Plains"], True),
    ("3 Swamp", ["Swamp", "Swamp", "Swamp"], False),
    ("Exotic Orchard + Plains + Swamp", ["Exotic Orchard", "Plains", "Swamp"], True),
]
ok = True
for nome, bf, esperado in casos:
    s = estado(bf); r = bool(V.pips_ok(V.color_sources(s), pips))
    print("%-62s pips_ok=%-5s esperado=%-5s %s" % (nome, r, esperado, "ok" if r == esperado else "FALHOU"))
    ok &= (r == esperado)
print("CONTROLE:", "passou" if ok else "FALHOU")
sys.exit(0 if ok else 1)
