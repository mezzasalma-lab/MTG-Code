"""Harness da Anguished Unmaking no simulador do Vihaan (2026-12-10), SEM editar `vihaan_goldfish_v1.py`: a carta e as variantes entram por monkeypatch num modulo carregado so' pra
cada variante (o simulador le 'lista.md' da pasta atual no import, entao o carregador faz chdir pro deck).

Oraculo (Scryfall ao vivo, 2026-12-10; `scryfall-cache/oracle-cache.json`): Anguished Unmaking {1}{W}{B}, Instant. "Exile target nonland permanent. You lose 3 life."
Ruling 2024-04-12: se o alvo e' ilegal na resolucao, nada acontece e voce nao perde os 3 de vida.
Requisition Raid {W}, Sorcery, Spree (cada modo custa {1} a mais e voce PRECISA escolher ao menos um): destruir artefato alvo / destruir encantamento alvo / +1/+1 em cada criatura que
um jogador alvo controla. Ruling 2024-04-12: "You must choose at least one of the listed modes and pay its associated additional cost" => custo MINIMO real {W}+{1} = 2 de mana (o
simulador cobra 1: `add("Requisition Raid", 1, ...)`, "modelado como remocao generica de custo base sem escolher modo", checklist-oraculo.md).

Modelagem da Anguished Unmaking (convencao das outras remocoes do arquivo, Regra #1 / "metrica proxy"):
  * tag `removal` (cast_card conta `removal_cast_total`); o EXILIO e' 📊 (sem permanente de oponente no goldfish): "Exile target nonland permanent";
  * alvo = permanente de oponente => comete crime (`commits_crime_this_turn`; Magda: Treasure virado, 1x por turno);
  * "You lose 3 life" => `state.life -= 3` (o simulador nao tem condicao de derrota por vida; so' lida como metrica);
  * custo {1}{W}{B}: MV 3; a cor so' e' conferida na variante `cor` (o simulador nao tem cor por magia; `color_sources`/`pips_ok` da Mythos).
Politica de CONJURACAO (a unica coisa que o goldfish consegue ver do "e' instantanea"):
  * `main` (convencao do arquivo pra TODA remocao): conjurada na main phase, a mais barata primeiro, como a Raid e as demais;
  * `held` (linha real de instantanea): NUNCA na main phase; no fim do meu turno (depois do end step), so' com mana de TERRENO/ROCHA que sobrou (nao gasta Treasure), como se fosse
    no fim do turno do oponente; a conjuracao e' tratada como um turno separado (contagem de magias do turno zerada pro Lotho; `treasure_spent_this_turn` zerado pra Rain of Riches) e a
    Magda ganha um Treasure proprio por esse crime (o gatilho dela e' 1x POR TURNO e o turno do oponente e' outro turno).
`raid2`: liga a chave do simulador `REQUISITION_RAID_SPREE_COST_ENABLED` (13a rodada): a Requisition Raid passa a custar 2 (o minimo real, 1 modo obrigatorio); o MV continua 1 (cascade/Lotho leem MV).
Toda variante SEM `raid2` DESLIGA a chave: e' o simulador de antes (commit 4fcf97c), a base do A/B."""
import hashlib
import importlib.util
import os
import sys

DECK = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SIM = os.path.join(DECK, "vihaan_goldfish_v1.py")
ANTES = os.path.join(HERE, "codigo", "vihaan_goldfish_v1_ANTES_4fcf97c.py")   # o simulador ANTES da chave da Raid (copia do commit 4fcf97c; cmp com `git show` conferido)
UNM, RAID, BLANK = "Anguished Unmaking", "Requisition Raid", "Blank Card"
SWAP = (RAID, UNM)

# Variantes: swap = troca posicional (sai, entra); policy = main|held; cor = confere cor; raid2 = Raid custa 2
VARIANTES = {
    "base":           dict(swap=None),
    "base_raid2":     dict(swap=None, raid2=True),
    "base_cor":       dict(swap=None, cor=True),
    "base_raid2_cor": dict(swap=None, raid2=True, cor=True),
    "unm_main":       dict(swap=SWAP, policy="main"),
    "unm_held":       dict(swap=SWAP, policy="held"),
    "unm_main_cor":   dict(swap=SWAP, policy="main", cor=True),
    "unm_held_cor":   dict(swap=SWAP, policy="held", cor=True),
    "blank_raid":     dict(swap=(RAID, BLANK)),
    "ctrl_sol_ring":  dict(swap=("Sol Ring", BLANK)),
    "ctrl_signet":    dict(swap=("Arcane Signet", BLANK)),
}


def carrega(nome, caminho=None):
    os.chdir(DECK)
    spec = importlib.util.spec_from_file_location(nome, caminho or SIM)
    m = importlib.util.module_from_spec(spec)
    sys.modules[nome] = m
    spec.loader.exec_module(m)
    return m


def monta(nome_modulo, cfg):
    """Carrega um modulo novo e aplica a configuracao `cfg`. Devolve (V, REC): REC e' o dicionario de leituras por partida (zerado por `zera`)."""
    V = carrega(nome_modulo)
    V.add(UNM, 3, "instant", {"removal", "anguished_unmaking"})
    V.add(BLANK, 99, "instant", set())
    V.LAND_NAMES = {n for n, c in V.CARD_DB.items() if c.ctype == "land"}
    policy, cor, raid2 = cfg.get("policy", "main"), cfg.get("cor", False), cfg.get("raid2", False)
    V.REQUISITION_RAID_SPREE_COST_ENABLED = raid2   # a chave da 13a rodada: so' as variantes `raid2` a ligam (o padrao do repositorio agora e' ligada)
    REC = {}

    def zera():
        REC.clear()
        REC.update(unm_n=0, unm_t=0, raid_n=0, raid_t=0, color_bloq=0, magda_crime=0, magda_opp=0, janela=False, bloq_turnos=set(), raid_ctr_n=0, raid_ctr_ub=0)
    zera()

    orig_res, orig_cc, orig_cast, orig_ct, orig_pt = V.resolve_instant_sorcery, V.can_cast, V.cast_card, V.create_treasures, V.play_turn

    def res(state, name):
        orig_res(state, name)
        if name == UNM:
            state.commits_crime_this_turn = True      # alvo e' permanente de oponente
            state.life -= 3                           # "You lose 3 life."
    V.resolve_instant_sorcery = res

    def pips(name):
        return ["W", "B"] if name == UNM else ["W"] if name == RAID else None

    def cc(state, name):
        if name == UNM and policy == "held" and name in state.hand and not REC["janela"]:
            return False                              # instantanea: so' no "fim do turno do oponente" (janela), nunca na main phase
        if cor and pips(name) and remaining_ok(state, name) and not V.pips_ok(V.color_sources(state), pips(name)):
            REC["bloq_turnos"].add(state.turn)        # o custo cabia e a COR travou
            return False
        return orig_cc(state, name)

    def remaining_ok(state, name):
        return V.remaining_mana(state) >= V.spell_cost(state, name)
    V.can_cast = cc

    def cast(state, name, from_zone="hand"):
        if name in (UNM, RAID):
            k = "unm" if name == UNM else "raid"
            REC[k + "_n"] += 1
            REC[k + "_t"] = REC[k + "_t"] or state.turn
            if name == RAID:
                # SO' LEITURA (nao muda o jogo): teto do modo 3 da Raid ("+1/+1 counter on each creature target player controls", mirando eu mesmo). Criaturas que receberiam o contador agora
                # (nomeadas + Constructs + fichas + Dragoes; os Treasures animados voltam a ser artefato no fim do turno) x turnos que restam ate o T8, supondo que todas sobrevivem e atacam.
                n_cre = sum(1 for n in state.battlefield if V.is_creature_card(n)) + state.constructs + state.other_tokens + state.dragons
                REC["raid_ctr_n"] = n_cre
                REC["raid_ctr_ub"] = n_cre * max(0, 8 - state.turn)
        return orig_cast(state, name, from_zone)
    V.cast_card = cast

    def ct(state, n, source="", **kw):
        if source.startswith("Magda (crime"):
            REC["magda_opp" if "oponente" in source else "magda_crime"] += n
        return orig_ct(state, n, source, **kw)
    V.create_treasures = ct

    def janela_unmaking(state):
        """Fim do turno, mana de terreno/rocha que sobrou (nunca Treasure): conjura a Unmaking da mao, como instantanea no turno do oponente."""
        if UNM not in state.hand:
            return
        custo = V.spell_cost(state, UNM)
        cap = V.lands_in_play(state) + V.rocks_mana(state)
        sobra = cap - min(state.mana_spent_this_turn, cap)
        if sobra < custo:
            return
        if cor and not V.pips_ok(V.color_sources(state), ["W", "B"]):
            REC["bloq_turnos"].add(state.turn)
            return
        salvo = (state.spells_cast_this_turn, state.treasure_spent_this_turn, state.commits_crime_this_turn)
        state.spells_cast_this_turn, state.treasure_spent_this_turn = 0, False   # outro turno: o 2o-spell do Lotho e a cascade da Rain of Riches nao carregam do meu turno
        REC["janela"] = True
        try:
            V.cast_card(state, UNM)
        finally:
            REC["janela"] = False
        state.spells_cast_this_turn, state.treasure_spent_this_turn, state.commits_crime_this_turn = salvo
        if "Magda, the Hoardmaster" in state.battlefield:   # o crime foi no turno do oponente: o 1x-por-turno da Magda e' outro
            V.create_treasures(state, 1, source="Magda (crime, turno do oponente)")

    def pt(state, is_first_turn, on_play):
        orig_pt(state, is_first_turn, on_play)
        if policy == "held":
            janela_unmaking(state)
    V.play_turn = pt
    V._janela_unmaking = janela_unmaking
    return V, REC, zera


NOVOS = {"interaction_rng"}   # o objeto random.Random tem repr com endereco: fora da impressao (o resto do estado do modo de resiliencia continua dentro)


def impressao(state, norm=False):
    """Impressao digital do estado final. `norm`: 'Anguished Unmaking'/'Blank Card' lidos como 'Requisition Raid' (compara partidas COM e SEM a troca)."""
    partes = []
    for k in sorted(vars(state)):
        if k in NOVOS:
            continue
        v = getattr(state, k)
        if isinstance(v, set):
            v = sorted(v)
        partes.append(f"{k}={v!r}")
    texto = "|".join(partes)
    if norm:
        texto = texto.replace(UNM, RAID).replace(BLANK, RAID)
    return hashlib.sha1(texto.encode()).hexdigest()
