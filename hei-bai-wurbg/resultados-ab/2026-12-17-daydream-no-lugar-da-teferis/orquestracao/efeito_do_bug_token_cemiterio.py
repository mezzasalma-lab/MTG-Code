"""Efeito medido do bug 'ficha vai ao cemiterio como se fosse carta' (CR 111.7/111.8; chave TOKEN_CEASES_TO_EXIST): a MESMA base e as MESMAS sementes (6.000.000..6.001.999, N=2.000), simuladas com a chave
ligada (`depois`) e desligada (`sem_token_cemiterio`, comportamento antigo) no simulador vivo, pareado por semente. Confere tambem que a variante `sem_token_cemiterio` do simulador vivo e' IDENTICA, campo a campo,
ao lote `depois` do simulador superado v2 (sha256 59823ec4...; arquivado em dados/superado_triagem_v2_...), porque a chave desligada tem de reproduzir o v2 exatamente.
So' le os brutos arquivados. Uso: python3 -I efeito_do_bug_token_cemiterio.py > ../resumos/efeito_do_bug_token_cemiterio.txt"""
import json, lzma, math, os, statistics
AQUI = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(AQUI, "..", "dados")
V2 = os.path.join(D, "superado_triagem_v2_antes_da_correcao_da_ficha_no_cemiterio")
def carrega(p):
    return json.load(lzma.open(p))["variantes"]["base"]["campos"]
CAMPOS = [("tokens_ceased_total", "fichas que iriam ao cemiterio (contador)", None), ("len_graveyard", "cartas no cemiterio no fim", None),
          ("life_origin_reanimates_total", "reanimacoes do Go-Shintai of Life's Origin", None), ("heliods_generosity_returns_total", "retornos do Hall of Heliod's Generosity", None),
          ("replenish_returns_total", "retornos da Replenish", None), ("smart_graveyard_wipes_total", "exilio de cemiterio pelo oponente", None), ("smart_graveyard_snipes_total", "exilio de 1 carta do cemiterio", None),
          ("tokens_created_total", "fichas criadas (sem teto)", None), ("tokc_T8", "fichas ate o T8 (teto 60)", None), ("tok10_T7", "P(fichas>=10 no T7) (pp)", 100), ("tok20_T8", "P(fichas>=20 no T8) (pp)", 100),
          ("shc_T8", "Shrines no T8 (teto 12)", None), ("drawc_T8", "compra extra ate o T8 (teto 30)", None), ("tdw40_T8", "P(dano mesa>=40 no T8) (pp)", 100), ("tdw120_T8", "P(dano mesa>=120 no T8) (pp)", 100),
          ("tdwc_T8", "dano mesa ate o T8 (teto 300)", None), ("commander_cast_turn__ate_T3", "comandante ate o T3 (pp)", 100), ("commander_cast_turn__ate_T5", "comandante ate o T5 (pp)", 100)]
saida = ["Efeito do bug 'ficha vai ao cemiterio como carta' (CR 111.7) na base do Hei Bai: chave ligada (`depois`) menos desligada (`sem_token_cemiterio`), N=2.000 pareado, sementes 6.000.000+.", ""]
for modo in ("padrao", "resiliencia"):
    on = carrega(os.path.join(D, f"ab_hb_N2000_s6000000_{modo}_depois__base.json.xz"))
    off = carrega(os.path.join(D, f"ab_hb_N2000_s6000000_{modo}_sem_token_cemiterio__base.json.xz"))
    v2 = carrega(os.path.join(V2, f"ab_hb_N2000_s6000000_{modo}_depois__base.json.xz"))
    saida.append(f"## modo {modo}")
    comuns = sorted(set(off) & set(v2))
    difs = [c for c in comuns if off[c] != v2[c]]
    saida.append(f"controle: variante `sem_token_cemiterio` (simulador vivo, chave desligada) == lote `depois` do v2 superado em {len(comuns) - len(difs)} de {len(comuns)} campos comuns (campos novos do vivo: {sorted(set(off) - set(v2))}); campos que diferem: {difs}")
    for campo, rot, esc in CAMPOS:
        if campo not in on or campo not in off:
            saida.append(f"{rot:46s} (campo ausente: {campo})"); continue
        a, b = off[campo], on[campo]; assert len(a) == len(b) == 2000
        dif = [(y - x) * (esc or 1) for x, y in zip(a, b)]
        m = statistics.mean(dif); ic = 1.96 * statistics.pstdev(dif) / math.sqrt(len(dif))
        saida.append(f"{rot:46s} desligada {statistics.mean(a)*(esc or 1):10.3f}  ligada {statistics.mean(b)*(esc or 1):10.3f}  ligada-desligada {m:+9.3f} ±{ic:.3f}{'*' if abs(m) > ic else ''}")
    ig = sum(1 for x, y in zip(off["tokens_created_total"], on["tokens_created_total"]) if x == y)
    saida.append(f"partidas com fichas criadas identicas (chave ligada x desligada): {ig} de 2000")
    com = sum(1 for x in on["tokens_ceased_total"] if x > 0)
    saida.append(f"partidas em que alguma ficha iria ao cemiterio (chave ligada): {com} de 2000 ({100*com/2000:.1f}%)"); saida.append("")
print("\n".join(saida))
