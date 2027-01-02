"""A/B pareado Anguished Unmaking x Requisition Raid no simulador do Vihaan (2026-12-10). Mesma semente em todas as variantes (pareado); troca POSICIONAL (`swap`) do simulador; IC95% = 1,96*dp/sqrt(N) da
diferenca pareada. Variantes e o que isolam: ver `unm_common.VARIANTES` e o LEIAME.
Uso: [UNM_MODO=resiliencia] python3 unm_ab.py LOTE [--sum]     LOTE = 2000 (sementes 1_000_000+i) | 10000 (sementes 3_000_000+i)
Sem --sum roda as simulacoes e grava `dados/raw_ab_<LOTE>[_resiliencia].json.xz`; com --sum so' le o arquivo e imprime a tabela (reproduz o resumo salvo)."""
import math
import os
import statistics as st
import sys
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unm_common as C
from raw_io import salvar_raw, carregar_raw

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
LOTE = int(ARGS[0]) if ARGS else 2000
SEED0 = {2000: 1_000_000, 10000: 3_000_000}.get(LOTE, 3_000_000)
SEEDS = list(range(SEED0, SEED0 + LOTE))
MODO = os.environ.get("UNM_MODO", "padrao")
RAW = os.environ.get("UNM_RAW") or os.path.join(C.HERE, "dados", "raw_ab_%d%s" % (LOTE, "" if MODO == "padrao" else "_" + MODO))
TURNS = 8
NOMES = list(C.VARIANTES)

# (variante, base, rotulo). As duas primeiras linhas isolam o efeito de a Raid custar 2 (o minimo real) em vez de 1.
PARES = [
    ("base_raid2", "base", "so' a Raid custando 2 (correcao de custo; nenhuma carta nova)"),
    ("unm_main", "base", "Unmaking no lugar da Raid, conjurada na main (convencao), Raid custando 1 como hoje"),
    ("unm_main", "base_raid2", "idem, contra a Raid com o custo real (2)"),
    ("unm_held", "base", "Unmaking como instantanea (so' mana de terreno/rocha que sobra no fim do turno), Raid custando 1"),
    ("unm_held", "base_raid2", "idem, contra a Raid com o custo real (2)"),
    ("unm_main_cor", "base_cor", "Unmaking main com {1}{W}{B} conferido x Raid {W} conferido (custo 1)"),
    ("unm_main_cor", "base_raid2_cor", "idem, Raid com o custo real (2)  <== linha de convencao"),
    ("unm_held_cor", "base_cor", "Unmaking instantanea com cor x Raid {W} com cor (custo 1)"),
    ("unm_held_cor", "base_raid2_cor", "idem, Raid com o custo real (2)  <== linha principal (tudo corrigido)"),
    ("blank_raid", "base", "referencia: a Raid sai e entra carta morta (o que a Raid vale pro simulador)"),
    ("ctrl_sol_ring", "base", "CONTROLE: cortar Sol Ring (tem que doer)"),
    ("ctrl_signet", "base", "CONTROLE: cortar Arcane Signet (tem que atrasar o comandante)"),
]


def run_variant(nome):
    cfg = C.VARIANTES[nome]
    V, REC, zera = C.monta("unm_%d_%s" % (os.getpid(), nome), cfg)
    fn = V.simulate_one if MODO == "padrao" else V.simulate_one_with_interaction
    out = []
    for sd in SEEDS:
        zera()
        rec5 = {}
        s = fn(sd, TURNS, cfg.get("swap"))
        out.append({"win_turn": s.win_turn, "treasures": s.treasures_created_total, "table_dmg": s.table_damage_total, "drain": s.drain_damage_total,
                    "combat": s.combat_damage_proxy_total, "creature_deaths": s.creature_deaths_total, "bonus_mana": s.bonus_mana_generated_total,
                    "life_gained": s.life_gained_total, "life": s.life, "recursion": s.recursion_events_total, "cards_extra": s.cards_drawn_extra,
                    "cmd_turn": s.commander_cast_turn or 0, "removal": s.removal_cast_total, "tend": s.treasures, "turns": s.turn,
                    "unm_n": REC["unm_n"], "unm_t": REC["unm_t"], "raid_n": REC["raid_n"], "raid_t": REC["raid_t"],
                    "unm_mao": int(C.UNM in s.hand or REC["unm_n"] > 0), "raid_mao": int(C.RAID in s.hand or REC["raid_n"] > 0),
                    "color_bloq": len(REC["bloq_turnos"]), "magda_crime": REC["magda_crime"], "magda_opp": REC["magda_opp"], "raid_ctr_n": REC["raid_ctr_n"], "raid_ctr_ub": REC["raid_ctr_ub"],
                    "fp": C.impressao(s, norm=True)[:12]})
    return nome, out


def vec(rs):
    f = lambda k: [float(r[k]) for r in rs]
    return {"win8": [1.0 if (r["win_turn"] and r["win_turn"] <= TURNS) else 0.0 for r in rs],
            "cmd3": [1.0 if 0 < r["cmd_turn"] <= 3 else 0.0 for r in rs], "cmd4": [1.0 if 0 < r["cmd_turn"] <= 4 else 0.0 for r in rs],
            "treas": f("treasures"), "table": f("table_dmg"), "combat": f("combat"), "drain": f("drain"), "deaths": f("creature_deaths"),
            "bmana": f("bonus_mana"), "rec": f("recursion"), "life": f("life"), "removal": f("removal"), "tend": f("tend")}


def ci(a, b):
    d = [y - x for x, y in zip(a, b)]
    return st.mean(d), (1.96 * st.stdev(d) / math.sqrt(len(d)) if len(set(d)) > 1 else 0.0)


def tabela(bruto):
    res = {k: vec(v) for k, v in bruto.items()}
    n = len(bruto["base"])
    print("LOTE N=%d sementes %d..%d, %d turnos, %s" % (n, SEED0, SEED0 + n - 1, TURNS,
          "modo padrao (goldfish)" if MODO == "padrao" else "modo resiliencia (oponente esperto, simulate_one_with_interaction)"))
    b = res["base"]
    print("base: win<=T8 %.1f%% | comandante <=T3 %.1f%% <=T4 %.1f%% | Treasures criados %.2f (estoque no fim %.2f) | dano mesa %.2f combate %.2f drain %.2f | mortes %.2f | vida final %.2f | remocoes conjuradas %.3f" % (
        100 * st.mean(b["win8"]), 100 * st.mean(b["cmd3"]), 100 * st.mean(b["cmd4"]), st.mean(b["treas"]), st.mean(b["tend"]), st.mean(b["table"]), st.mean(b["combat"]),
        st.mean(b["drain"]), st.mean(b["deaths"]), st.mean(b["life"]), st.mean(b["removal"])))
    cols = ("win8", "cmd3", "cmd4", "treas", "tend", "table", "combat", "drain", "deaths", "bmana", "life", "removal")
    cab = ("win<=8 pp", "cmd<=3 pp", "cmd<=4 pp", "Treasures", "estoque fim", "dano mesa", "combate", "drain", "mortes", "mana bonus", "vida final", "remocoes")
    print("\nDiferenca (variante - base), pareada por semente, IC95%:")
    print("%-34s " % "variante (base)" + " ".join("%-13s" % c for c in cab))
    for nome, base, rot in PARES:
        linha = []
        for c in cols:
            m, h = ci(res[base][c], res[nome][c])
            fat = 100 if c in ("win8", "cmd3", "cmd4") else 1
            linha.append("%+6.2f±%-5.2f" % (fat * m, fat * h))
        print("%-34s " % ("%s (%s)" % (nome, base)) + " ".join("%-13s" % x for x in linha))
        print("    ^ " + rot)
    print("\nLeituras por variante (medias sobre as %d partidas):" % n)
    print("%-16s %-11s %-11s %-12s %-12s %-12s %-12s %-12s %-11s %-11s" % ("variante", "jogos iguais", "Unm na mao", "Unm conj.", "1o cast Unm", "Raid na mao", "Raid conj.", "1o cast Raid", "cor travou", "Magda crime"))
    for nome in NOMES:
        rs, ra = bruto[nome], bruto["base"]
        iguais = sum(1 for x, y in zip(ra, rs) if x["fp"] == y["fp"])
        m = lambda k: st.mean([r[k] for r in rs])
        cu = [r["unm_t"] for r in rs if r["unm_t"]]
        cr = [r["raid_t"] for r in rs if r["raid_t"]]
        print("%-16s %5.1f%%      %-11.4f %-11.4f %-12s %-12.4f %-12.4f %-12s %-11.4f %-11.4f" % (
            nome, 100 * iguais / n, m("unm_mao"), sum(1 for r in rs if r["unm_n"]) / n, ("%.2f" % st.mean(cu)) if cu else "-", m("raid_mao"),
            sum(1 for r in rs if r["raid_n"]) / n, ("%.2f" % st.mean(cr)) if cr else "-", m("color_bloq"), m("magda_crime")))
    print("\nDisponibilidade por turno (fracao das %d partidas em que a carta JA' foi conjurada ate' o fim do turno; o goldfish so' conjura com mana sobrando, entao isto mede QUANDO ha' espaco, nao quando ha' alvo):" % n)
    print("%-16s " % "variante" + " ".join("%-8s" % ("<=T%d" % t) for t in range(3, 9)))
    for nome, chave in (("base_raid2_cor", "raid_t"), ("base_cor", "raid_t"), ("unm_main_cor", "unm_t"), ("unm_held_cor", "unm_t")):
        print("%-16s " % nome + " ".join("%-8s" % ("%.1f%%" % (100 * sum(1 for r in bruto[nome] if 0 < r[chave] <= t) / n)) for t in range(3, 9)))
    print("\nTeto do modo 3 da Raid (+1/+1 em cada criatura minha; so' leitura): por partida, soma de (criaturas que recebem o contador x turnos restantes ate' o T8), TODAS sobrevivendo e atacando:")
    for nome in ("base", "base_raid2", "base_raid2_cor"):
        rs = bruto[nome]
        casts = [r for r in rs if r["raid_t"]]
        print("  %-16s media por partida %.3f pontos de combate (de %.2f de combate no total: %.2f%%) | quando a Raid e' conjurada: %.2f criaturas, %.2f pontos" % (
            nome, st.mean([r["raid_ctr_ub"] for r in rs]), st.mean([r["combat"] for r in rs]), 100 * st.mean([r["raid_ctr_ub"] for r in rs]) / st.mean([r["combat"] for r in rs]),
            st.mean([r["raid_ctr_n"] for r in casts]) if casts else 0.0, st.mean([r["raid_ctr_ub"] for r in casts]) if casts else 0.0))
    print("\nMagda: Treasures por crime no turno do oponente (so' a janela da instantanea): " + ", ".join(
        "%s %.4f" % (k, st.mean([r["magda_opp"] for r in bruto[k]])) for k in ("unm_held", "unm_held_cor")))
    print("(jogos iguais = impressao digital do estado final identica a da base, com 'Anguished Unmaking'/'Blank Card' lidos como 'Requisition Raid'; mede em quantas partidas a troca mudou ALGUMA coisa)")


if __name__ == "__main__":
    if "--sum" in sys.argv:
        bruto = carregar_raw(RAW)
    else:
        with Pool(4) as p:
            bruto = dict(p.map(run_variant, NOMES))
        salvar_raw(RAW, bruto)
    tabela(bruto)
