"""Uso real da Theorist's Sanctum no simulador (so' dos brutos arquivados): em quantas partidas ela entra, entra virada ou desvirada (behold com a ficha de Jace) e quantas vezes o `{2}{U},{T}: Empower Jace 2` e' ativado.
Uso:  python3 -I uso_sanctum.py <N> <seed0> [modo ...]   -> grava `resumos/uso_sanctum_N<N>.txt`. Colunas `m_*` somem do bruto quando nenhuma partida as gera; ausente = 0."""
import json, lzma, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
ARQ = os.path.abspath(os.path.join(AQUI, ".."))
CFG = json.load(open(os.path.join(AQUI, "config.json")))
N, S0 = int(sys.argv[1]), int(sys.argv[2])
MODOS = sys.argv[3:] or list(CFG["modos"])
VARS = [v for g in ("principal", "sensibilidade") for v in CFG["grupos"][g] if v != "base"]
L = [f"Uso da Theorist's Sanctum (N={N}, sementes {S0}..{S0 + N - 1}): partidas em que ela entrou em campo; entrada virada x desvirada (behold com a ficha de Jace); partidas com >= 1 `Empower Jace 2` e total de ativacoes."]
for modo in MODOS:
    L += ["", f"== modo {modo}", "%-32s %8s %10s %10s %12s %10s" % ("variante", "entrou", "virada", "desvirada", "c/ empower", "empowers")]
    for v in VARS:
        p = os.path.join(DADOS := os.path.join(ARQ, "dados"), f"ab_N{N}_s{S0}_{modo}__{v}.json.xz")
        if not os.path.exists(os.path.join(DADOS, f".pronto_ab_N{N}_s{S0}_{modo}__{v}")):
            continue
        d = json.load(lzma.open(p))["variantes"][v]["campos"]
        n = len(d["first_sanctum_turn__nunca"])
        zt, zu, em = (d.get(k, [0.0] * n) for k in ("m_sanctum_entered_tapped", "m_sanctum_entered_untapped", "m_sanctum_empowers"))
        ent = sum(1 for i in range(n) if zt[i] + zu[i] > 0)
        L.append("%-32s %8s %10s %10s %12s %10s" % (v, f"{ent} ({100 * ent / n:.1f}%)", f"{sum(zt):.0f}", f"{sum(zu):.0f}", f"{sum(1 for x in em if x > 0)}", f"{sum(em):.0f}"))
t = "\n".join(L)
open(os.path.join(ARQ, "resumos", f"uso_sanctum_N{N}.txt"), "w", encoding="utf-8").write(t + "\n")
print(t)
