"""Causa do invariante generico 'carta acima do baralho' do `abgen.regressao` NUM deck: roda 300 partidas (sementes 1..300, modo padrao) do SNAPSHOT (o simulador ANTES da politica do T1) e lista as cartas cuja contagem nas zonas
passa da contagem na lista (copias-ficha, retorno de copia, etc.). Prova que o invariante dispara sem a politica; NAO prova que todo disparo e' copia: so' mostra quais cartas aparecem.
Uso (da raiz do repositorio): python3 -I terreno-t1-todos-os-simuladores-2026-12-14/orquestracao/causa_acima_do_baralho.py <deck-dir>   (saida em stdout; guardar em `resumos/causa_acima_do_baralho.txt`)"""
import collections, json, os, sys
deck = sys.argv[1]
R = os.getcwd()
D = os.path.join(R, deck, "resultados-ab", "2026-12-14-politica-terreno-t1")
sys.path.insert(0, os.path.join(D, "orquestracao"))
import abgen as A
cfg = json.load(open(os.path.join(D, "orquestracao", "config.json"), encoding="utf-8"))
m = A.carrega(os.path.join(D, cfg["snapshot"]), "snap_causa", os.path.join(R, deck))
base = collections.Counter(getattr(m, "BASE_LIBRARY", []) or [])
assert base, "sem BASE_LIBRARY: o invariante nao se aplica a este simulador"
extra = tuple(cfg["extra"]) if cfg.get("extra") is not None else None
causas = collections.Counter(); n = com = 0
for sd in range(1, 301):
    r = A.chama(m, "padrao", sd, cfg["turns"], extra)
    est = r[0] if isinstance(r, tuple) else r
    z = A._zonas(est); n += 1
    exc = [nm for nm, c in z.items() if nm in base and base[nm] >= 1 and nm not in ("Forest", "Island", "Swamp", "Mountain", "Plains") and c > base[nm]]
    com += bool(exc)
    for nm in exc:
        causas[(nm, base[nm], z[nm])] += 1
print(f"{deck}: simulador ANTES ({cfg['snapshot']}), {n} partidas (sementes 1..{n}, {cfg['turns']} turnos, modo padrao): {com} com alguma carta acima da contagem da lista ({100 * com / n:.1f}%)")
print("(carta, contagem na lista, contagem nas zonas) mais frequentes:", causas.most_common(12))
assert n > 0
