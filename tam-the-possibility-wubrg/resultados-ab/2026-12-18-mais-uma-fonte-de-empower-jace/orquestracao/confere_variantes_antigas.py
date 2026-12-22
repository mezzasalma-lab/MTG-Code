"""Confere que um simulador ESTENDIDO reproduz, bit a bit, as variantes da 1a metade ja' arquivadas (mesma semente, mesmas chaves de `config.json`): so' assim os brutos da 1a e da 2a metade podem ser
combinados numa mesma tabela pareada (Regra #10: verificacao que nao compara nada e' vacua: o script imprime quantas partidas comparou e FALHA se comparou 0).
Uso: [CFG_FILE=config2.json] python3 -I confere_variantes_antigas.py <sim.py> <N> <modo> <variante> [<variante> ...]  (as N primeiras sementes de 1.000.000; N <= 2.000). Escreve uma linha por variante."""
import json, os, sys
if os.environ.get("PYTHONHASHSEED") != "0":            # como o ab_empower.py: os brutos foram gerados com PYTHONHASHSEED=0 (`python3 -I` ignora a variavel: re-executa)
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable] + sys.argv)
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A
ARQ = os.path.abspath(os.path.join(AQUI, ".."))
DECK = os.path.abspath(os.path.join(ARQ, "..", ".."))
sim, N, modo, vs = os.path.abspath(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4:]
CFG = json.load(open(os.path.join(AQUI, os.environ.get("CFG_FILE", "config.json"))))          # CFG_FILE=config2.json para as variantes da 2a metade, config4.json para a 3a
tot_ok = tot = 0
for v in vs:
    fl = dict(CFG["variantes"][v])
    fl["SWAPS"] = tuple(tuple(x) for x in fl.get("SWAPS", []))
    fl.update(CFG["modos"][modo]["flags"])
    arq = os.path.join(ARQ, "dados", f"ab_N2000_s1000000_{modo}__{v}")
    assert os.path.exists(arq + ".json.xz"), arq
    velho = A.carregar_raw(arq)[v][:N]
    novo = A.serie_paralela(sim, f"conf_{v}_{modo}", DECK, fl, CFG["modos"][modo]["funcao"], range(1000000, 1000000 + N), CFG["turns"], None, tuple(CFG.get("ignora_campos", [])))
    # o bruto guarda a impressao digital truncada (12 hex) e os numericos com a UNIAO dos campos de todas as partidas (campo ausente numa partida = 0.0): compara nesse formato
    def igual(a, b):
        (fa, xa), (fb, xb) = a, b
        return fb.startswith(fa) and all(xa.get(k, 0.0) == (xb.get(k) or 0.0) for k in set(xa) | set(xb))
    iguais = sum(1 for a, b in zip(velho, novo) if igual(a, b))
    tot_ok += iguais; tot += len(velho)
    print(f"{v:36s} {modo:12s} {iguais}/{len(velho)} partidas identicas (impressao digital e numericos)", flush=True)
assert tot > 0, "nada foi comparado"
print(f"TOTAL {tot_ok}/{tot}", "BIT-IDENTICO" if tot_ok == tot else "DIVERGE")
sys.exit(0 if tot_ok == tot else 1)
