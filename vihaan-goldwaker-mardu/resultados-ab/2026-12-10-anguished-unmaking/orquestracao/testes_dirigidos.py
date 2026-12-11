"""Testes dirigidos do harness da Anguished Unmaking (CLAUDE.md, Regra #1: cada clausula tem que DISPARAR de verdade, nao so' existir). Estados montados a mao.
Rodar: python3 -I testes_dirigidos.py    (executor proprio, sem pytest). Saida: uma linha por teste + total; codigo de saida 1 se algum falhar."""
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unm_common as C

_n = [0]


def novo(cfg):
    _n[0] += 1
    V, REC, zera = C.monta("unm_td_%d" % _n[0], cfg)
    return V, REC


def estado(V, turn=5, mao=(), campo=()):
    s = V.GameState(library=["Mountain"] * 40)
    s.turn = turn
    s.commander_in_play = True   # senao a main phase conjura o Vihaan ({R}{W}{B}) primeiro e come a mana do teste
    s.hand = list(mao)
    for n in campo:
        s.battlefield.append(n)
        if V.is_creature_card(n):
            s.creature_cast_turn[n] = 0
    return s


def t_oraculo_no_cache():
    import json
    c = json.load(open(os.path.join(C.DECK, "..", "scryfall-cache", "oracle-cache.json"), encoding="utf-8"))
    u = next(v for k, v in c.items() if k.lower() == "anguished unmaking")
    assert u["mana_cost"] == "{1}{W}{B}" and u["type_line"] == "Instant", u
    assert u["oracle_text"] == "Exile target nonland permanent. You lose 3 life.", u["oracle_text"]
    r = next(v for k, v in c.items() if k.lower() == "requisition raid")
    assert r["mana_cost"] == "{W}" and "Spree" in r["oracle_text"] and r["oracle_text"].count("+ {1}") == 3, r["oracle_text"]


def t_cadb():
    V, _ = novo({})
    cd = V.CARD_DB[C.UNM]
    assert cd.mv == 3 and cd.ctype == "instant" and "removal" in cd.tags
    assert C.UNM not in V.BASE_LIBRARY and C.RAID in V.BASE_LIBRARY   # so' entra por swap, a lista nao muda


def t_main_resolve_perde_3_crime_remocao():
    V, REC = novo(dict(policy="main"))
    s = estado(V, mao=[C.UNM], campo=["Plains", "Swamp", "Mountain"])
    V.main_phase(s)
    assert C.UNM not in s.hand and C.UNM in s.graveyard
    assert s.removal_cast_total == 1, s.removal_cast_total
    assert s.life == 37, s.life                      # "You lose 3 life."
    assert s.commits_crime_this_turn is True         # alvo e' permanente de oponente
    assert s.mana_spent_this_turn == 3 and REC["unm_n"] == 1 and REC["unm_t"] == 5
    assert s.spells_cast_this_turn == 1


def t_main_nao_conjura_com_2_de_mana():
    V, _ = novo(dict(policy="main"))
    s = estado(V, mao=[C.UNM], campo=["Plains", "Swamp"])
    V.main_phase(s)
    assert C.UNM in s.hand and s.life == 40


def t_held_nao_conjura_na_main_conjura_na_janela():
    V, REC = novo(dict(policy="held"))
    s = estado(V, mao=[C.UNM], campo=["Plains", "Swamp", "Mountain"])
    V.main_phase(s)
    assert C.UNM in s.hand and s.life == 40 and s.mana_spent_this_turn == 0, "a instantanea nao pode sair na main phase"
    V._janela_unmaking(s)
    assert C.UNM in s.graveyard and s.life == 37 and s.removal_cast_total == 1 and REC["unm_n"] == 1


def t_held_so_gasta_mana_de_terreno_e_rocha():
    V, REC = novo(dict(policy="held"))
    s = estado(V, mao=[C.UNM], campo=["Plains", "Swamp"])      # 2 terrenos
    s.treasures = 6                                             # muito Treasure, mas Treasure nao paga a janela
    V._janela_unmaking(s)
    assert C.UNM in s.hand and s.treasures == 6 and REC["unm_n"] == 0
    s2 = estado(V, mao=[C.UNM], campo=["Plains", "Swamp", "Sol Ring"])   # 2 terrenos + Sol Ring = 4 >= 3
    s2.treasures = 6
    V._janela_unmaking(s2)
    assert C.UNM in s2.graveyard and s2.treasures == 6, "Sol Ring+terrenos pagam; Treasure fica intacto"
    s3 = estado(V, mao=[C.UNM], campo=["Plains", "Swamp", "Mountain"])
    s3.mana_spent_this_turn = 1                                 # ja' gastei 1 dos 3: sobram 2 < 3
    V._janela_unmaking(s3)
    assert C.UNM in s3.hand


def t_held_janela_e_outro_turno_lotho_e_rain():
    V, REC = novo(dict(policy="held"))
    s = estado(V, mao=[C.UNM], campo=["Plains", "Swamp", "Mountain", "Lotho, Corrupt Shirriff", "Rain of Riches"])
    s.spells_cast_this_turn = 1                       # ja' conjurei 1 magia no MEU turno: a Unmaking seria a "2a" se contasse junto
    s.treasure_spent_this_turn = True                 # e usei Treasure: a cascade da Rain of Riches ja' foi
    t0, life0 = s.treasures_created_total, s.life
    import copy
    ctl = copy.deepcopy(s)             # CONTROLE POSITIVO da premissa: conjurar direto, sem a janela, DISPARA o Lotho (-1 de vida + Treasure) e a cascade da Rain of Riches
    V.cast_card(ctl, C.UNM)
    assert ctl.life == life0 - 3 - 1 and ctl.treasures_created_total > t0 and ctl.cascades_triggered == 1, (ctl.life, ctl.treasures_created_total, ctl.cascades_triggered)
    V._janela_unmaking(s)
    assert s.life == life0 - 3, "so' os 3 da Unmaking (o Lotho nao pode disparar: no turno do oponente e' a 1a magia)"
    assert s.treasures_created_total == t0, "nenhum Treasure do Lotho"
    assert s.spells_cast_this_turn == 1 and s.treasure_spent_this_turn is True, "estado do meu turno restaurado"
    assert s.cascades_triggered == 0


def t_held_magda_treasure_proprio():
    V, REC = novo(dict(policy="held"))
    s = estado(V, mao=[C.UNM], campo=["Plains", "Swamp", "Mountain", "Magda, the Hoardmaster"])
    s.commits_crime_this_turn = True                  # ja' cometi crime no meu turno (e a Magda ja' disparou): 1x POR TURNO
    t0 = s.treasures_created_total
    V._janela_unmaking(s)
    assert s.treasures_created_total == t0 + 1 and REC["magda_opp"] == 1, "o crime do turno do oponente e' outro turno da Magda"
    assert s.commits_crime_this_turn is True
    s2 = estado(V, mao=[C.UNM], campo=["Plains", "Swamp", "Mountain"])   # sem Magda: nada
    V._janela_unmaking(s2)
    assert s2.treasures_created_total == 0


def t_cor_unmaking_precisa_W_e_B():
    V, REC = novo(dict(policy="main", cor=True))
    sem_b = estado(V, mao=[C.UNM], campo=["Plains", "Plains", "Mountain"])
    assert not V.can_cast(sem_b, C.UNM) and 5 in REC["bloq_turnos"]
    sem_w = estado(V, mao=[C.UNM], campo=["Swamp", "Swamp", "Mountain"])
    assert not V.can_cast(sem_w, C.UNM)
    ok = estado(V, mao=[C.UNM], campo=["Plains", "Swamp", "Mountain"])
    assert V.can_cast(ok, C.UNM)
    duas_em_uma = estado(V, mao=[C.UNM], campo=["Caves of Koilos", "Mountain", "Mountain"])   # W/B numa fonte so': nao paga os dois pips
    assert not V.can_cast(duas_em_uma, C.UNM)
    tesouro = estado(V, mao=[C.UNM], campo=["Plains", "Mountain"])
    tesouro.treasures = 1                              # Treasure = qualquer cor: paga o {B}
    assert V.can_cast(tesouro, C.UNM)
    virado = estado(V, mao=[C.UNM], campo=["Plains", "Swamp", "Mountain"])
    virado.tapped_lands_this_turn = {"Swamp"}          # entrou virado neste turno: nao paga
    assert not V.can_cast(virado, C.UNM)


def t_cor_raid_so_W():
    V, _ = novo(dict(policy="main", cor=True))
    assert not V.can_cast(estado(V, mao=[C.RAID], campo=["Mountain", "Swamp"]), C.RAID)
    assert V.can_cast(estado(V, mao=[C.RAID], campo=["Plains", "Swamp"]), C.RAID)


def t_chave_da_raid_ligada_por_padrao_no_repositorio():
    V = C.carrega("unm_padrao")
    assert V.REQUISITION_RAID_SPREE_COST_ENABLED is True
    s = estado(V, mao=[C.RAID], campo=["Plains"])
    assert not V.can_cast(s, C.RAID), "o simulador vivo ja' cobra o custo real"


def t_raid_custo_real_2():
    V0, _ = novo({})
    V2, _ = novo(dict(raid2=True))
    um = lambda V: estado(V, mao=[C.RAID], campo=["Plains"])
    assert V0.can_cast(um(V0), C.RAID), "hoje o simulador cobra 1"
    assert not V2.can_cast(um(V2), C.RAID), "custo real: {W}+1 modo obrigatorio de {1} = 2"
    dois = estado(V2, mao=[C.RAID], campo=["Plains", "Swamp"])
    assert V2.can_cast(dois, C.RAID) and V2.CARD_DB[C.RAID].mv == 1   # o MV continua 1 (cascade/Lotho)
    V2.main_phase(dois)
    assert C.RAID in dois.graveyard and dois.mana_spent_this_turn == 2 and dois.life == 40


def t_base_sem_patch_e_igual_ao_modulo_anterior():
    """Com cfg vazio (chave da Raid desligada) o harness e' transparente: 300 partidas x 2 modos identicas ao simulador do commit anterior, sem patch nenhum."""
    cru = C.carrega("unm_cru", C.ANTES)   # o simulador do commit anterior (sem a chave da Raid), cru
    V, REC, zera = C.monta("unm_td_base", {})
    for modo in ("padrao", "resil"):
        f_cru = cru.simulate_one if modo == "padrao" else cru.simulate_one_with_interaction
        f_h = V.simulate_one if modo == "padrao" else V.simulate_one_with_interaction
        for sd in range(5_000_000, 5_000_300):
            zera()
            assert C.impressao(f_cru(sd, 8)) == C.impressao(f_h(sd, 8)), (modo, sd)


def t_unmaking_entra_na_biblioteca_pelo_swap():
    V, _ = novo({})
    lib = V.library_with_swap(C.SWAP)
    assert C.UNM in lib and C.RAID not in lib and len(lib) == len(V.BASE_LIBRARY)
    i = V.BASE_LIBRARY.index(C.RAID)
    assert lib[i] == C.UNM, "troca posicional"


def t_unmaking_chega_ao_campo_de_verdade():
    """Partidas completas com a troca: a carta e' comprada e conjurada em algumas (senao o A/B mede o vacuo)."""
    for pol in ("main", "held"):
        V, REC, zera = C.monta("unm_td_jogo_" + pol, dict(swap=C.SWAP, policy=pol))
        cast = vistas = 0
        for sd in range(1_000_000, 1_000_600):
            zera()
            s = V.simulate_one(sd, 8, C.SWAP)
            vistas += int(C.UNM in s.hand or REC["unm_n"] > 0)
            cast += int(REC["unm_n"] > 0)
            assert REC["unm_n"] <= 1 and (REC["unm_n"] == 0 or C.UNM in s.graveyard)
        assert vistas > 30 and cast > 10, (pol, vistas, cast)


TESTES = [v for k, v in sorted(globals().items()) if k.startswith("t_")]

if __name__ == "__main__":
    falhas = 0
    for t in TESTES:
        try:
            t()
            print("OK   ", t.__name__)
        except Exception:
            falhas += 1
            print("FALHA", t.__name__)
            traceback.print_exc()
    print("%d testes, %d falhas" % (len(TESTES), falhas))
    sys.exit(1 if falhas else 0)
