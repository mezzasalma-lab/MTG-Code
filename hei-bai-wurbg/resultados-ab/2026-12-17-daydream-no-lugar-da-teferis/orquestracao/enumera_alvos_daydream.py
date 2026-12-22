#!/usr/bin/env python3
"""Alvos do Daydream na lista ATUAL do Hei Bai (Regra #4, adendo, item 4): enumera POR SCRIPT, lendo `type_line` e `oracle_text` do `scryfall-cache/oracle-cache.json` (nunca de memoria),
as criaturas da lista, quais tem gatilho de ENTRADA ("When/Whenever ... enters"), quais tem Changeling, e quais outras cartas da lista PUNEM/PREMIAM o retorno por blink (Aura Shards: "whenever a creature
you control enters"; constelacao: "whenever an enchantment enters"; Seedborn Muse etc). O Daydream mira "target creature you control" (so' criatura; permanente nao-criatura nao e' alvo).
Uso: python3 -I enumera_alvos_daydream.py > ../resumos/enumera_alvos_daydream.txt"""
import json, os, re
R = "/home/user/MTG-Code"
cache = json.load(open(os.path.join(R, "scryfall-cache", "oracle-cache.json")))
lista = [m.group(1).strip() for l in open(os.path.join(R, "hei-bai-wurbg", "lista.md")) for m in [re.match(r"^1 (.+?)\s*$", l)] if m]
print(f"Lista atual: {len(lista)} linhas (comandante incluso se listado); cache: {len(cache)} cartas\n")
falta = [n for n in lista if n not in cache or not (cache[n].get('oracle_text') or '').strip()]
print("Cartas sem oraculo no cache:", falta or "nenhuma", "\n")
crit = [n for n in lista if 'Creature' in (cache[n].get('type_line') or '')]
print(f"Criaturas na lista (type_line contem Creature): {len(crit)}")
etb = []
for n in crit:
    t = cache[n].get('oracle_text') or ''
    tl = cache[n].get('type_line') or ''
    flag = []
    if re.search(r"\b(When|Whenever)\b[^.\n]*\benters\b", t) or re.search(r"enters.*?,", t.split('\n')[0] if t else ''):
        flag.append("ETB")
    if 'Changeling' in t or 'Changeling' in tl:
        flag.append("Changeling")
    if re.search(r"\bwhenever\b[^.\n]*\bcreature\b[^.\n]*\benters\b", t, re.I):
        flag.append("payoff-de-entrada-de-criatura")
    print(f"  {n:34s} {cache[n].get('mana_cost') or '':16s} {tl:38s} {','.join(flag)}")
    if "ETB" in flag:
        etb.append(n)
print(f"\nCriaturas com gatilho de entrada (regex sobre o oraculo; triagem, leitura a mao abaixo): {len(etb)}")
for n in etb:
    print(f"--- {n}\n{cache[n]['oracle_text']}\n")
print("Cartas NAO-criatura com 'whenever a creature ... enters' ou 'whenever ... enchantment ... enters' (premiam a REENTRADA por blink):")
for n in lista:
    t = cache[n].get('oracle_text') or ''
    if 'Creature' in (cache[n].get('type_line') or ''):
        continue
    if re.search(r"\b(Whenever|When)\b[^.\n]*\b(creature|enchantment|permanent|Shrine)\b[^.\n]*\benters\b", t, re.I):
        print(f"  {n}: {t.splitlines()[0][:170]}")
