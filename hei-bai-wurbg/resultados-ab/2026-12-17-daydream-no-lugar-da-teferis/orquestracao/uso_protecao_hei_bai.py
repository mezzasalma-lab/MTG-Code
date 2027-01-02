#!/usr/bin/env python3 -I
"""Uso das respostas de protecao no modo resiliencia (N=10.000, sementes 7.000.000+i),
lido SO dos brutos arquivados em dados/. Mostra, para a lista atual (base) e para o corte da
Teferi's Protection (teferi_s_protection__control_blank_instant), nas 4 politicas de protecao,
quantas partidas tiveram ao menos 1 protecao conjurada e as medias dos contadores de leitura.
Saida: resumos/uso_protecao_hei_bai.txt"""
import lzma, json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(AQUI, '..', 'dados')
CAMPOS = ['protection_cards_cast_total', 'protection_events_nullified_total',
          'smart_wipes_total', 'smart_enchantment_wipes_total', 'wiped_this_round']
def carrega(modo, chaves, var):
    f = os.path.join(D, f'ab_hb_N10000_s7000000_{modo}_{chaves}__{var}.json.xz')
    d = json.load(lzma.open(f))
    return d['variantes'][var]['campos'], d['variantes'][var]['n']
def media(v):
    return sum(v) / len(v)
print('Uso de protecao, N=10.000 por linha (sementes 7.000.000+i), lido so dos brutos')
print('linha = modo / politica / variante; "jogos>=1" = partidas com ao menos 1 protecao conjurada\n')
for modo in ('resiliencia', 'padrao'):
    for chaves in ('prot_off', 'depois', 'prot_leftover', 'prot_free'):
        for var in ('base', 'teferi_s_protection__control_blank_instant'):
            try:
                c, n = carrega(modo, chaves, var)
            except FileNotFoundError:
                continue
            v = c['protection_cards_cast_total']
            ge1 = sum(1 for x in v if x >= 1)
            partes = [f'{k}={media(c[k]):.4f}' for k in CAMPOS if k in c]
            print(f'{modo:11s} {chaves:14s} {var[:42]:42s} n={n} jogos>={1}: {ge1} ({100*ge1/n:.2f}%)  ' + '  '.join(partes))
