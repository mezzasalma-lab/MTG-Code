"""Ulalek: o invariante 'carta acima do baralho' do ANTES coincide com copias-ficha? 300 partidas (sementes 1..300, padrao) do SNAPSHOT.
Para cada partida: ha carta acima da contagem da lista? e `spell_token_copies_total` (tokens-copia de permanentes) > 0?  Tabela 2x2.
So' mostra correlacao por partida; NAO prova que cada carta acima da contagem seja uma copia (isso exigiria rastrear o objeto). Uso (da raiz): python3 -I <este arquivo>"""
import collections, json, os, sys
R = os.getcwd(); deck = "ulalek-wurbg"
D = os.path.join(R, deck, "resultados-ab", "2026-12-14-politica-terreno-t1")
sys.path.insert(0, os.path.join(D, "orquestracao"))
import abgen as A
cfg = json.load(open(os.path.join(D, "orquestracao", "config.json"), encoding="utf-8"))
m = A.carrega(os.path.join(D, cfg["snapshot"]), "snap_corr", os.path.join(R, deck))
base = collections.Counter(m.BASE_LIBRARY); assert base
extra = tuple(cfg["extra"]) if cfg.get("extra") is not None else None
tab = collections.Counter(); n = 0
for sd in range(1, 301):
    r = A.chama(m, "padrao", sd, cfg["turns"], extra); est = r[0] if isinstance(r, tuple) else r
    z = A._zonas(est); n += 1
    acima = any(nm in base and nm not in ("Forest", "Island", "Swamp", "Mountain", "Plains") and c > base[nm] for nm, c in z.items())
    copia = est.spell_token_copies_total > 0 or est.ulalek_copies_total > 0 or est.echoes_spell_copies_total > 0
    tab[(acima, copia)] += 1
print(f"{n} partidas do snapshot ANTES (sementes 1..{n}, {cfg['turns']} turnos, padrao)")
print("(carta acima da contagem, alguma copia de feitico/ficha-copia no estado) -> partidas")
for k in sorted(tab): print(" ", k, tab[k])
assert n == 300 and sum(tab.values()) == n
