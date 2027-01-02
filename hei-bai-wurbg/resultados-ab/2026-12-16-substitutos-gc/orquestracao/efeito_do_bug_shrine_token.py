"""Efeito medido do bug da ficha Shrine contada como lendaria (classe (d)): a MESMA base e as MESMAS sementes (6.000.000..6.001.999, N=2.000) simuladas antes (simulador superado, lote v1) e depois da correcao (lote v2).
Pareado por semente; so' lê os brutos arquivados. Uso: python3 -I efeito_do_bug_shrine_token.py > ../resumos/efeito_do_bug_shrine_token.txt"""
import json, lzma, math, os, statistics
AQUI = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(AQUI, "..", "dados")
def carrega(p):
    d = json.load(lzma.open(p)); return d["variantes"]["base"]["campos"]
CAMPOS = [("tokens_created_total", "fichas criadas (sem teto)", None), ("tokc_T8", "fichas ate o T8 (teto 60)", None), ("tok10_T7", "P(fichas>=10 no T7) (pp)", 100),
          ("tok20_T8", "P(fichas>=20 no T8) (pp)", 100), ("tdw40_T8", "P(dano mesa>=40 no T8) (pp)", 100), ("tdw120_T8", "P(dano mesa>=120 no T8) (pp)", 100),
          ("tdwc_T8", "dano mesa ate o T8 (teto 300)", None), ("shc_T8", "Shrines no T8 (teto 12)", None)]
saida = ["Efeito do bug 'Shrine Token contada como lendaria' na base do Hei Bai (v1 = simulador antes da correcao; v2 = depois), N=2.000 pareado, sementes 6.000.000+; modo padrao e resiliencia.", ""]
for modo in ("padrao", "resiliencia"):
    v1 = carrega(os.path.join(D, "superado_triagem_v1_antes_da_correcao_do_shrine_token", f"ab_hb_N2000_s6000000_{modo}_depois__base.json.xz"))
    v2 = carrega(os.path.join(D, "superado_triagem_v2_antes_da_correcao_da_ficha_no_cemiterio", f"ab_hb_N2000_s6000000_{modo}_depois__base.json.xz"))   # v2 = simulador entre a chave SHRINE_TOKEN_NOT_LEGENDARY e a TOKEN_CEASES_TO_EXIST (lote superado, arquivado)
    saida.append(f"## modo {modo}")
    for campo, rot, esc in CAMPOS:
        if campo not in v1 or campo not in v2:
            saida.append(f"{rot:42s} (campo ausente: {campo})"); continue
        a, b = v1[campo], v2[campo]; assert len(a) == len(b) == 2000
        dif = [(y - x) * (esc or 1) for x, y in zip(a, b)]
        m = statistics.mean(dif); ic = 1.96 * statistics.pstdev(dif) / math.sqrt(len(dif))
        saida.append(f"{rot:42s} v1 {statistics.mean(a)*(esc or 1):10.3f}  v2 {statistics.mean(b)*(esc or 1):10.3f}  v2-v1 {m:+9.3f} ±{ic:.3f}{'*' if abs(m) > ic else ''}")
    ig = sum(1 for x, y in zip(v1["tokens_created_total"], v2["tokens_created_total"]) if x == y)
    saida.append(f"partidas com fichas criadas identicas entre v1 e v2: {ig} de 2000"); saida.append("")
print("\n".join(saida))
