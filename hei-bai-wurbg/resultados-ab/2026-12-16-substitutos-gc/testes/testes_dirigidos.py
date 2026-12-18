"""Testes dirigidos da rodada de 2026-12-16 do Hei Bai (pedido "Qual GC eu tiro do Hei Bai e pelo que eu troco?"). Cada teste monta um estado MINIMO, chama a funcao real do simulador vivo e confere o efeito
declarado no oraculo; os que provam uma correcao tem CONTROLE DE CORTE (a mesma chamada com a chave desligada, ou sem a carta, tem de NAO produzir o efeito). Saida: uma linha por teste (OK/FALHA) e codigo
de saida != 0 se algum falhar. Uso (de qualquer pasta): python3 -I testes_dirigidos.py   -> a pasta do deck e' o cwd do simulador (le `lista.md` por caminho relativo)."""
import importlib.util, json, os, re, sys, traceback

AQUI = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
CACHE = os.path.abspath(os.path.join(DECK, "..", "scryfall-cache", "oracle-cache.json"))
os.chdir(DECK)
spec = importlib.util.spec_from_file_location("hb_t", os.path.join(DECK, "heibai_goldfish_v1.py"))
m = importlib.util.module_from_spec(spec)
sys.modules["hb_t"] = m
spec.loader.exec_module(m)
GS = m.GameState
CACHE_J = json.load(open(CACHE))

RESULTADOS = []


def teste(nome):
    def deco(fn):
        try:
            ok, det = fn()
        except Exception:
            ok, det = False, "EXCECAO: " + traceback.format_exc(limit=3).replace("\n", " | ")
        RESULTADOS.append((nome, ok, det))
        return fn
    return deco


class Chave:
    """Liga/desliga chaves do modulo durante um bloco e restaura."""
    def __init__(self, **kw):
        self.kw = kw

    def __enter__(self):
        self.old = {k: getattr(m, k) for k in self.kw}
        for k, v in self.kw.items():
            setattr(m, k, v)

    def __exit__(self, *a):
        for k, v in self.old.items():
            setattr(m, k, v)


def st(battlefield=(), hand=(), library=(), graveyard=(), turn=6, rng=None, **kw):
    s = GS(hand=list(hand), battlefield=list(battlefield), library=list(library), graveyard=list(graveyard), turn=turn, interaction_rng=rng)
    for k, v in kw.items():
        setattr(s, k, v)
    return s


TERRENOS = lambda n: ["Forest"] * n


class RngFixo:
    """RNG que sempre 'passa' o gate de probabilidade (random() = 0.0) e escolhe o primeiro elemento."""
    def random(self):
        return 0.0

    def choices(self, pop, weights=None, k=1):
        return [pop[0]]

    def choice(self, seq):
        return seq[0]


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# Motor: tokens, Seedborn Muse, protecao
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

@teste("TOKEN_BLINK_FIX: alvo de blink nunca e' ficha (com Purphoros em campo e uma Spirit Token na frente)")
def _():
    bf = ["Spirit Token", "Purphoros, God of the Forge", "Weaver of Harmony"]
    with Chave(TOKEN_BLINK_FIX=True):
        a = m.best_creature_to_reblink(st(bf))
    with Chave(TOKEN_BLINK_FIX=False):
        b = m.best_creature_to_reblink(st(bf))
    return (a not in m.TOKEN_NAMES and a is not None and b == "Spirit Token"), f"ligada -> {a}; CONTROLE desligada -> {b}"


@teste("TOKEN_BLINK_FIX: Skybind nunca exila ficha criatura pura (Monk/Spirit Token)")
def _():
    bf = ["Monk Token", "Purphoros, God of the Forge"]
    with Chave(TOKEN_BLINK_FIX=True):
        a = m.best_nonenchantment_permanent_to_reblink(st(bf))
    with Chave(TOKEN_BLINK_FIX=False):
        b = m.best_nonenchantment_permanent_to_reblink(st(bf))
    return (a is None and b == "Monk Token"), f"ligada -> {a}; CONTROLE desligada -> {b}"


def _muse_estado():
    s = st(TERRENOS(8) + ["Seedborn Muse", "Hei Bai, Forest Guardian", "Sanctum of Stone Fangs"], turn=6,
           commander_in_play=True, commander_cast_turn=3)
    s.creature_cast_turn["Seedborn Muse"] = 4
    s.mana_spent_this_turn = 8     # o meu turno gastou tudo
    return s


@teste("Seedborn Muse: janela de untap re-ativa a Hei Bai no turno do oponente (8 terrenos gastos no meu turno -> ativa de novo); fichas criadas = lendarios em campo")
def _():
    with Chave(MUSE_UNTAP_WINDOWS=True):
        s = _muse_estado()
        tokens0 = s.tokens_created_total
        stash = m.muse_untap(s)
        m.muse_window_abilities(s, stash)
        m.muse_restore(s, stash)
    criou = s.tokens_created_total - tokens0
    restaurado = s.mana_spent_this_turn == 8 and s.muse_windows_total == 1
    with Chave(MUSE_UNTAP_WINDOWS=False):
        c = _muse_estado()
        stash = m.muse_untap(c)
        m.muse_window_abilities(c, stash)
    return (criou == m.legendary_enchantment_count(_muse_estado()) and criou > 0 and restaurado and c.tokens_created_total == 0 and stash is None), \
        f"fichas na janela={criou} (esperado {m.legendary_enchantment_count(_muse_estado())}); estado do meu turno restaurado={restaurado}; CONTROLE chave desligada: janela={stash}, fichas={c.tokens_created_total}"


@teste("Seedborn Muse: sem o Muse em campo nao ha' janela (controle de corte); Hei Bai com doenca de invocacao nao ativa")
def _():
    s = _muse_estado()
    s.battlefield.remove("Seedborn Muse")
    with Chave(MUSE_UNTAP_WINDOWS=True):
        a = m.muse_untap(s)
        s2 = _muse_estado()
        s2.commander_cast_turn = s2.turn     # Hei Bai entrou neste turno: a habilidade com {T} so' vale a partir do proximo turno dela
        stash = m.muse_untap(s2)
        m.muse_window_abilities(s2, stash)
    return (a is None and s2.tokens_created_total == 0), f"sem Muse: janela={a}; Hei Bai conjurada no mesmo turno: fichas={s2.tokens_created_total}"


def _wipe_estado(hand):
    s = st(TERRENOS(8) + ["Hei Bai, Forest Guardian", "Weaver of Harmony", "The Spirit Oasis"], hand=hand, turn=6, rng=RngFixo(),
           commander_in_play=True, commander_cast_turn=3)
    return s


def _ph(s):
    s.battlefield.append("Sanctum of All")    # um motor da lista de remocao do oponente, para o 2o evento ter alvo
    return s


def _forca_wipe_criatura(s):
    """Forca o wipe de criatura: o gate de probabilidade passa e o tipo escolhido e' o primeiro disponivel (creature vem primeiro em `candidates`)."""
    return m.try_smart_opponent_wipe(s)


@teste("PROTECTION_POLICY: sem peca de protecao na mao o wipe de criaturas acontece (controle)")
def _():
    with Chave(PROTECTION_POLICY="free"):
        s = _wipe_estado([])
        r = _forca_wipe_criatura(s)
    return (r is not None and "Hei Bai, Forest Guardian" not in s.battlefield and "Weaver of Harmony" not in s.battlefield and s.protection_cards_cast_total == 0), f"alvos={r}; campo={s.battlefield[-3:]}"


@teste("PROTECTION_POLICY=free + Teferi's Protection na mao: o wipe e' anulado, a carta e' EXILADA (nao vai ao cemiterio), `phased_out_this_round` liga e o evento seguinte da rodada tambem fica sem efeito")
def _():
    with Chave(PROTECTION_POLICY="free"):
        s = _wipe_estado(["Teferi's Protection"])
        r = _forca_wipe_criatura(s)
        r2 = m.try_smart_opponent_removal(_ph(s))   # ver _ph abaixo: mesma partida, 2o evento na mesma rodada
    ok = (r is None and "Hei Bai, Forest Guardian" in s.battlefield and "Teferi's Protection" not in s.graveyard and s.phased_out_this_round
          and s.protection_events_nullified_total == 1 and r2 is None and s.phase_nullified_events_total == 1)
    return ok, f"wipe={r}; Teferi's no cemiterio={'Teferi' + chr(39) + 's Protection' in s.graveyard}; fase={s.phased_out_this_round}; anulados={s.protection_events_nullified_total}; 2o evento anulado por fase={s.phase_nullified_events_total}"


@teste("PROTECTION_POLICY=free + Heroic Intervention: o wipe RESOLVE mas os meus permanentes sobrevivem (indestrutiveis)? NAO: o modelo trata como 'anulado para mim' e marca o wipe para os oponentes (`wiped_this_round`)")
def _():
    with Chave(PROTECTION_POLICY="free"):
        s = _wipe_estado(["Heroic Intervention"])
        r = _forca_wipe_criatura(s)
    ok = r is None and "Hei Bai, Forest Guardian" in s.battlefield and "Heroic Intervention" in s.graveyard and s.wiped_this_round
    return ok, f"retorno={r}; Hei Bai em campo={'Hei Bai, Forest Guardian' in s.battlefield}; Heroic no cemiterio={'Heroic Intervention' in s.graveyard}; wiped_this_round={s.wiped_this_round}"


@teste("PROTECTION_POLICY=free + contramagica (Swan Song): o wipe nem resolve e `wiped_this_round` NAO liga (as criaturas dos oponentes ficam)")
def _():
    with Chave(PROTECTION_POLICY="free"):
        s = _wipe_estado(["Swan Song"])
        r = _forca_wipe_criatura(s)
    return (r is None and "Hei Bai, Forest Guardian" in s.battlefield and not s.wiped_this_round and "Swan Song" in s.graveyard), f"retorno={r}; wiped_this_round={s.wiped_this_round}"


@teste("PROTECTION_POLICY=off: a mesma mao com Teferi's Protection NAO responde (carta morta, comportamento antigo)")
def _():
    with Chave(PROTECTION_POLICY="off"):
        s = _wipe_estado(["Teferi's Protection"])
        r = _forca_wipe_criatura(s)
    return (r is not None and "Hei Bai, Forest Guardian" not in s.battlefield and "Teferi's Protection" in s.hand), f"alvos={r}; Teferi's ainda na mao={'Teferi' + chr(39) + 's Protection' in s.hand}"


@teste("PROTECTION_POLICY=leftover: sem mana sobrando a peca nao e' usada; com mana sobrando e' (o piso)")
def _():
    with Chave(PROTECTION_POLICY="leftover"):
        s = _wipe_estado(["Teferi's Protection"])
        s.mana_spent_this_turn = 8          # tudo gasto no meu turno
        r1 = _forca_wipe_criatura(s)
        s2 = _wipe_estado(["Teferi's Protection"])
        s2.mana_spent_this_turn = 5         # sobram 3 (custo 3)
        r2 = _forca_wipe_criatura(s2)
    return (r1 is not None and r2 is None and s2.phased_out_this_round), f"tudo gasto -> wipe={r1 is not None}; sobram 3 -> wipe={r2 is not None}, fase={s2.phased_out_this_round}"


@teste("PROTECTION_POLICY=reserve: `protection_reserve` segura o custo da peca mais barata so' no modo de resiliencia, apos T2 e com o comandante em campo")
def _():
    with Chave(PROTECTION_POLICY="reserve"):
        s = _wipe_estado(["Heroic Intervention", "Teferi's Protection"])
        a = m.protection_reserve(s)
        s.commander_in_play = False
        b = m.protection_reserve(s)
        s.commander_in_play = True
        s.turn = 2
        c = m.protection_reserve(s)
        s.turn = 6
        s.interaction_rng = None
        d = m.protection_reserve(s)
    return (a == 2 and b == 0 and c == 0 and d == 0), f"completo={a} (esperado 2); sem comandante={b}; T2={c}; goldfish padrao={d}"


@teste("`library_with_swap`: troca NA MESMA POSICAO, mantem 99 cartas e rejeita carta repetida / fora do CARD_DB / que nao esta na lista")
def _():
    base = m.BASE_LIBRARY
    lib = m.library_with_swap(("Aura Shards", "Cloudshift"))
    i = base.index("Aura Shards")
    erros = 0
    for par in (("Aura Shards", "Aura Shards"), ("Aura Shards", "Carta Que Nao Existe"), ("Cloudshift", "Soulherder")):
        try:
            m.library_with_swap(par)
        except AssertionError:
            erros += 1
    return (len(lib) == 99 and lib[i] == "Cloudshift" and lib.count("Aura Shards") == 0 and [x for j, x in enumerate(lib) if j != i] == [x for j, x in enumerate(base) if j != i] and erros == 3 and m.library_with_swap(None) is base), \
        f"tamanho={len(lib)}; posicao {i} = {lib[i]}; rejeicoes={erros}/3"


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# Candidatas, clausula por clausula
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

def _shrines(n):
    pool = ["The Spirit Oasis", "Northern Air Temple", "Sanctum of Stone Fangs", "Sanctum of Calm Waters", "Crescent Island Temple", "Kyoshi Island Plaza", "Southern Air Temple", "Honden of Life's Web"]
    return pool[:n]


@teste("Honden of Infinite Rage: upkeep = dano proxy igual ao numero de Shrines (3 Shrines + a Honden = 4); sem a Honden o dano e' 0 (controle)")
def _():
    s = st(["Honden of Infinite Rage"] + _shrines(3)[:2] + ["Sanctum of Stone Fangs"], turn=5)
    m.do_shrine_upkeep_triggers(s)
    c = st(["Sanctum of Stone Fangs"] + _shrines(2), turn=5)
    m.do_shrine_upkeep_triggers(c)
    return (s.proxy_damage_total == 4 and c.proxy_damage_total == 0), f"com a Honden: dano={s.proxy_damage_total} (Shrines={m.shrine_count(s)}); sem: {c.proxy_damage_total}"


@teste("Honden of Infinite Rage: Sanctum of All com 6+ Shrines dobra o gatilho (dano 2x)")
def _():
    sh = ["Honden of Infinite Rage", "Sanctum of All"] + _shrines(5)
    s = st(sh, turn=8)
    sc = m.shrine_count(s)
    d0 = s.proxy_damage_total
    m.do_shrine_upkeep_triggers(s)
    return (sc >= 6 and s.proxy_damage_total - d0 == 2 * sc), f"Shrines={sc}; dano={s.proxy_damage_total - d0} (esperado {2 * sc}; os outros upkeep da lista nao dao dano)"


@teste("Honden of Cleansing Fire: upkeep = 2 de vida por Shrine; Honden of Night's Reach: upkeep = 1 descarte do oponente por Shrine (contador)")
def _():
    s = st(["Honden of Cleansing Fire", "Honden of Night's Reach"] + _shrines(2), turn=5)
    m.do_shrine_upkeep_triggers(s)
    sc = m.shrine_count(s)
    c = st(_shrines(2), turn=5)
    m.do_shrine_upkeep_triggers(c)
    return (s.proxy_life_gained_total == 2 * sc and s.opp_discard_total == sc and c.proxy_life_gained_total == 0 and c.opp_discard_total == 0), \
        f"Shrines={sc}: vida={s.proxy_life_gained_total} (esperado {2 * sc}); descartes={s.opp_discard_total} (esperado {sc}); controle sem as Honden: {c.proxy_life_gained_total}/{c.opp_discard_total}"


@teste("Go-Shintai of Boundless Vigor: fim de turno paga {1} e poe 1 contador por Shrine; sem mana nao paga; Annie Joins Up dobra o gatilho e cada disparo paga o seu {1}")
def _():
    sh = ["Go-Shintai of Boundless Vigor", "The Spirit Oasis"]
    s = st(TERRENOS(3) + sh, turn=5)
    m.do_go_shintai_endstep(s)
    sc = m.shrine_count(s)
    z = st(TERRENOS(3) + sh, turn=5, mana_spent_this_turn=3)
    m.do_go_shintai_endstep(z)
    a = st(TERRENOS(3) + sh + ["Annie Joins Up"], turn=5)
    m.do_go_shintai_endstep(a)
    return (s.shrine_counters_total == sc and s.mana_spent_this_turn == 1 and z.shrine_counters_total == 0 and a.shrine_counters_total == 2 * sc and a.mana_spent_this_turn == 2), \
        f"normal: contadores={s.shrine_counters_total} (Shrines={sc}), mana={s.mana_spent_this_turn}; sem mana: {z.shrine_counters_total}; com Annie: {a.shrine_counters_total}, mana={a.mana_spent_this_turn}"


@teste("Go-Shintai of Boundless Vigor: e' Shrine, criatura lendaria (Annie) e conta para a Hei Bai (fichas por legendary enchantment)")
def _():
    s = st(["Go-Shintai of Boundless Vigor"], turn=5)
    return (m.is_shrine("Go-Shintai of Boundless Vigor") and m.is_creature_card("Go-Shintai of Boundless Vigor") and m.is_legendary_creature("Go-Shintai of Boundless Vigor")
            and m.legendary_enchantment_count(s) == 1), f"shrine={m.is_shrine('Go-Shintai of Boundless Vigor')}; legendaria={m.is_legendary_creature('Go-Shintai of Boundless Vigor')}; legendary_enchantment_count={m.legendary_enchantment_count(s)}"


@teste("Sanctum of Tranquil Light: custo = max(1, 6 - Shrines) (so' o generico cai; {W} fica); com 2 Shrines e 8 de mana: 2 ativacoes; com 6+ Shrines: custo 1")
def _():
    s = st(TERRENOS(8) + ["Sanctum of Tranquil Light", "The Spirit Oasis"], turn=5)          # 2 Shrines -> custo 4 -> 2 ativacoes com 8
    m.do_go_shintai_endstep(s)
    t = st(TERRENOS(3) + ["Sanctum of Tranquil Light"] + _shrines(7), turn=5)               # 8 Shrines -> custo 1 -> 3 ativacoes
    m.do_go_shintai_endstep(t)
    return (s.tranquil_taps_total == 2 and s.mana_spent_this_turn == 8 and t.tranquil_taps_total >= 3), f"2 Shrines/8 mana: ativacoes={s.tranquil_taps_total}, gasto={s.mana_spent_this_turn}; 8 Shrines/3 mana: ativacoes={t.tranquil_taps_total}"


@teste("Cloudshift: so' e' conjurada com alvo de valor (Go-Shintai of Life's Origin em campo); blink de criatura reentra e dispara o ETB; sem alvo fica na mao (controle)")
def _():
    s = st(TERRENOS(4) + ["Go-Shintai of Life's Origin"], hand=["Cloudshift"], turn=5, commander_in_play=True, commander_cast_turn=2)   # comandante ja' em campo: senao o main_phase gasta os 4 de mana nele primeiro
    s.creature_cast_turn["Go-Shintai of Life's Origin"] = 2
    t0 = s.tokens_created_total
    m.main_phase(s)
    c = st(TERRENOS(4), hand=["Cloudshift"], turn=5, commander_in_play=True, commander_cast_turn=2)
    m.main_phase(c)
    return (s.blinks_total >= 1 and s.tokens_created_total > t0 and "Cloudshift" in s.graveyard and "Cloudshift" in c.hand and c.blinks_total == 0), \
        f"com alvo: blinks={s.blinks_total}, fichas novas={s.tokens_created_total - t0}, Cloudshift no cemiterio={'Cloudshift' in s.graveyard}; sem alvo: na mao={'Cloudshift' in c.hand}"


@teste("Flicker of Fate: alcanca ENCANTAMENTO (Shrine The Spirit Oasis reentra e compra); Cloudshift (so' criatura) nao alcanca a mesma Shrine (controle)")
def _():
    s = st(TERRENOS(4) + ["The Spirit Oasis"], hand=["Flicker of Fate"], library=["Forest"] * 6, turn=5, commander_in_play=True, commander_cast_turn=2)
    m.main_phase(s)
    c = st(TERRENOS(4) + ["The Spirit Oasis"], hand=["Cloudshift"], library=["Forest"] * 6, turn=5, commander_in_play=True, commander_cast_turn=2)
    m.main_phase(c)
    return (s.blinks_total == 1 and s.cards_drawn_extra >= 1 and "Flicker of Fate" in s.graveyard and "Cloudshift" in c.hand and c.blinks_total == 0), \
        f"Flicker: blinks={s.blinks_total}, compras={s.cards_drawn_extra}; Cloudshift com so' Shrine: na mao={'Cloudshift' in c.hand}"


@teste("Soulherder: fim de turno exila OUTRA criatura e devolve (nao ela mesma); sem outra criatura de valor nao faz nada")
def _():
    s = st(["Soulherder", "Go-Shintai of Life's Origin"], turn=5)
    t0 = s.tokens_created_total
    m.do_endstep_blinks(s)
    c = st(["Soulherder"], turn=5)
    m.do_endstep_blinks(c)
    return (s.blinks_total == 1 and s.tokens_created_total > t0 and "Soulherder" in s.battlefield and c.blinks_total == 0), f"com outra: blinks={s.blinks_total}, fichas={s.tokens_created_total - t0}; so' ela: blinks={c.blinks_total}"


@teste("Eidolon of Blossoms: constellation compra 1 quando ela mesma entra, quando outro encantamento (carta) entra, quando uma Shrine Token entra e quando um encantamento reentra por blink; Elesh Norn dobra")
def _():
    lib = ["Forest"] * 30
    s = st(TERRENOS(20), hand=["Eidolon of Blossoms"], library=lib, turn=5)
    m.cast_card(s, "Eidolon of Blossoms", pay_cost=False)          # a propria Eidolon entra
    d_self = s.constellation_draws_total
    s.hand.append("The Spirit Oasis")
    m.cast_card(s, "The Spirit Oasis", pay_cost=False)             # outro encantamento (carta); a Oasis tambem compra pelo proprio ETB, o que nao e' constellation
    d_card = s.constellation_draws_total - d_self
    d1 = s.constellation_draws_total
    m.create_tokens(s, "Shrine Token", 1)                          # ficha encantamento
    d_tok = s.constellation_draws_total - d1
    d2 = s.constellation_draws_total
    m.blink_permanent(s, "The Spirit Oasis")                       # reentra: encantamento entrando
    d_blink = s.constellation_draws_total - d2
    e = st(TERRENOS(20) + ["Eidolon of Blossoms", "Elesh Norn, Mother of Machines"], library=lib, turn=5)
    m.create_tokens(e, "Shrine Token", 1)
    c = st(TERRENOS(20), library=lib, turn=5)                      # controle: sem a Eidolon
    m.create_tokens(c, "Shrine Token", 1)
    return (d_self == 1 and d_card == 1 and d_tok == 1 and d_blink == 1 and e.constellation_draws_total == 2 and c.constellation_draws_total == 0), \
        f"propria={d_self}, carta={d_card}, ficha={d_tok}, blink={d_blink}, com Elesh Norn={e.constellation_draws_total} (esperado 2), controle sem a carta={c.constellation_draws_total}"


@teste("Setessan Champion: constellation compra 1 quando um encantamento entra (NAO quando ela mesma entra: e' criatura nao-encantamento); controle sem a carta nao compra")
def _():
    lib = ["Forest"] * 10
    s = st(TERRENOS(10), hand=["Setessan Champion", "Northern Air Temple"], library=lib, turn=5)
    m.cast_card(s, "Setessan Champion", pay_cost=False)
    d0 = s.constellation_draws_total
    m.cast_card(s, "Northern Air Temple", pay_cost=False)
    d1 = s.constellation_draws_total - d0
    c = st(TERRENOS(10), hand=["Northern Air Temple"], library=lib, turn=5)
    m.cast_card(c, "Northern Air Temple", pay_cost=False)
    return (d0 == 0 and d1 == 1 and c.constellation_draws_total == 0), f"ao entrar ela: {d0} (esperado 0); ao entrar encantamento: {d1} (esperado 1); controle sem a carta: {c.constellation_draws_total}"


@teste("Skybind (carta da lista) dispara com Shrine Token e com Shrine reentrada por blink SO' com CONSTELLATION_ALL_ENTRIES (controle de corte: desligada nao dispara)")
def _():
    def conta(chave):
        with Chave(CONSTELLATION_ALL_ENTRIES=chave):
            s = st(TERRENOS(4) + ["Skybind", "Weaver of Harmony", "Birds of Paradise", "Purphoros, God of the Forge"], turn=5)
            m.create_tokens(s, "Shrine Token", 1)
            a = len(s.pending_end_step_returns)
            return a
    on, off = conta(True), conta(False)
    return (on == 1 and off == 0), f"ligada: exilios pendentes por ficha={on} (esperado 1); CONTROLE desligada={off} (esperado 0)"


@teste("Jukai Naturalist: reduz so' o generico (Shrine de MV4 com generico 3 cai 1; In Search of Greatness {G}{G} nao cai); com Herald + Naturalist cai 2; chave desligada = antigo max(0, mv-n)")
def _():
    with Chave(ENCH_REDUCTION_GENERIC_ONLY=True):
        base = st(["Jukai Naturalist"], turn=5)
        a = m.effective_cost(base, "Honden of Seeing Winds"), m.effective_cost(base, "In Search of Greatness"), m.effective_cost(base, "Sanctum of All")
        dois = st(["Jukai Naturalist", "Herald of the Pantheon"], turn=5)
        b = m.effective_cost(dois, "Honden of Seeing Winds"), m.effective_cost(dois, "Honden of Cleansing Fire"), m.effective_cost(dois, "In Search of Greatness")
        herald = st(["Herald of the Pantheon"], turn=5)
        c = m.effective_cost(herald, "Sterling Grove"), m.effective_cost(herald, "Skybind")   # Skybind {3}{W}{W} (cache): generico 3 -> 2, total 4
        nada = st([], turn=5)
        d = m.effective_cost(nada, "Honden of Seeing Winds")
    with Chave(ENCH_REDUCTION_GENERIC_ONLY=False):
        antigo = m.effective_cost(st(["Herald of the Pantheon"], turn=5), "Sterling Grove")
    ok = a == (4, 2, 5) and b == (3, 2, 2) and c == (2, 4) and d == 5 and antigo == 1
    return ok, f"so Naturalist: Honden of Seeing Winds {a[0]} (5-1=4), ISoG {a[1]} (2), Sanctum of All {a[2]} (5); Naturalist+Herald: {b} (esperado 3,2,2); so Herald: Sterling Grove {c[0]} (2, antes da correcao era {antigo}), Skybind {c[1]} (4: {{3}}{{W}}{{W}} perde 1 so' do generico); sem reducao: {d}"


@teste("Jukai Naturalist e' encantamento-criatura: a propria carta e' magia de encantamento (dispara o Argothian Enchantress ao ser conjurada)")
def _():
    s = st(TERRENOS(5) + ["Argothian Enchantress"], hand=["Jukai Naturalist"], library=["Forest"] * 5, turn=5)
    d0 = s.cards_drawn_extra
    m.cast_card(s, "Jukai Naturalist", pay_cost=False)
    return (s.cards_drawn_extra - d0 == 1 and m.is_enchantment_card("Jukai Naturalist") and m.is_creature_card("Jukai Naturalist")), f"compras do Enchantress={s.cards_drawn_extra - d0}"


@teste("Chromatic Lantern e Fellwar Stone: cada um soma +1 de mana (rochas); o controle (artefato em branco) soma 0")
def _():
    s = st(TERRENOS(2) + ["Chromatic Lantern", "Fellwar Stone"], turn=5)
    c = st(TERRENOS(2) + ["Control Blank Artifact"], turn=5)
    return (m.total_mana(s) == 4 and m.total_mana(c) == 2), f"com as duas rochas: {m.total_mana(s)} (esperado 4); controle: {m.total_mana(c)} (esperado 2)"


@teste("Rampant Growth: 1 terreno BASICO da biblioteca entra virado em campo; nada vai para a mao (controle: Cultivate poe 1 na mao)")
def _():
    lib = ["Plateau", "Forest", "Island", "Forest"]
    s = st(TERRENOS(2), hand=["Rampant Growth"], library=lib, turn=3)
    m.cast_card(s, "Rampant Growth", pay_cost=False)
    c = st(TERRENOS(2), hand=["Cultivate"], library=lib, turn=3)
    m.cast_card(c, "Cultivate", pay_cost=False)
    return (len(s.battlefield) == 3 and s.battlefield[-1] == "Forest" and s.tapped_lands_this_turn == 1 and s.hand == [] and len(c.hand) == 1 and s.library == ["Plateau", "Island", "Forest"]), \
        f"campo={s.battlefield}, virados={s.tapped_lands_this_turn}, mao={s.hand}, biblioteca={s.library}; controle Cultivate: mao={c.hand}"


@teste("Controles sinteticos: o artefato em branco nao tem efeito nenhum; o encantamento em branco dispara o pacote Enchantress (e Kitten blink) como qualquer encantamento")
def _():
    s = st(TERRENOS(6) + ["Argothian Enchantress"], hand=["Control Blank Artifact", "Control Blank Enchantment"], library=["Forest"] * 5, turn=5)
    m.cast_card(s, "Control Blank Artifact", pay_cost=False)
    d1 = s.cards_drawn_extra
    m.cast_card(s, "Control Blank Enchantment", pay_cost=False)
    d2 = s.cards_drawn_extra
    return (d1 == 0 and d2 == 1 and m.total_mana(s) == 6), f"artefato: compras={d1} (0); encantamento: compras={d2} (1); mana={m.total_mana(s)}"


@teste("Tabela `GENERIC_COST_ENCHANTMENTS` bate com o `mana_cost` do cache de oraculo de TODAS as magias de encantamento do CARD_DB (e cobre todas)")
def _():
    faltam, difere = [], []
    for n, c in m.CARD_DB.items():
        if c.ctype not in ("enchantment", "enchantment_creature") or "token" in c.tags:
            continue
        if n not in m.GENERIC_COST_ENCHANTMENTS:
            faltam.append(n)
            continue
        if n.startswith("Control Blank"):
            continue
        g = sum(int(t) for t in re.findall(r"\{(\d+)\}", CACHE_J[n]["mana_cost"] or ""))
        if g != m.GENERIC_COST_ENCHANTMENTS[n]:
            difere.append((n, g, m.GENERIC_COST_ENCHANTMENTS[n]))
    return (not faltam and not difere), f"faltam={faltam}; diferem={difere}; entradas={len(m.GENERIC_COST_ENCHANTMENTS)}"


@teste("CARD_DB das candidatas: MV, tipo e cor batem com o cache de oraculo (Scryfall)")
def _():
    erros = []
    tipo = {"Honden of Infinite Rage": "enchantment", "Honden of Cleansing Fire": "enchantment", "Honden of Night's Reach": "enchantment", "Go-Shintai of Boundless Vigor": "enchantment_creature",
            "Sanctum of Tranquil Light": "enchantment", "Cloudshift": "instant", "Flicker of Fate": "instant", "Soulherder": "creature", "Eidolon of Blossoms": "enchantment_creature",
            "Setessan Champion": "creature", "Jukai Naturalist": "enchantment_creature", "Chromatic Lantern": "artifact", "Fellwar Stone": "artifact", "Rampant Growth": "sorcery"}
    for n, t in tipo.items():
        e = CACHE_J[n]
        card = m.CARD_DB[n]
        if abs(e["cmc"] - card.mv) > 1e-9:
            erros.append((n, "mv", e["cmc"], card.mv))
        if card.ctype != t:
            erros.append((n, "ctype", t, card.ctype))
        esperado_cor = frozenset(e["colors"])
        if n in m.CARD_COLORS and m.CARD_COLORS[n] != esperado_cor:
            erros.append((n, "cor", sorted(esperado_cor), sorted(m.CARD_COLORS[n])))
        if "Legendary" in e["type_line"] and not m.is_legendary_creature(n) and "Creature" in e["type_line"]:
            erros.append((n, "lendaria"))
        if e.get("game_changer"):
            erros.append((n, "GAME CHANGER"))
    return not erros, f"erros={erros}; candidatas conferidas={len(tipo)}"


@teste("Nenhuma candidata esta na lista.md e toda candidata e' alcancavel por `swap` (CARD_DB) sem alterar a lista")
def _():
    base = set(m.BASE_LIBRARY)
    dentro = [c for c in m.CANDIDATAS if c in base]
    alc = []
    for c in m.CANDIDATAS:
        try:
            m.library_with_swap(("Aura Shards", c))
            alc.append(c)
        except AssertionError:
            pass
    return (not dentro and len(alc) == len(m.CANDIDATAS) and len(m.BASE_LIBRARY) == 99), f"candidatas na lista={dentro}; alcancaveis={len(alc)}/{len(m.CANDIDATAS)}"


@teste("Blanks de criatura (MV4 e MV5): entram em campo, disparam o Purphoros ('another creature enters': 2 de dano proxy) e NADA mais; a Control Blank Instant fica na mao (nunca conjurada) como a Teferi's em goldfish")
def _():
    s = st(TERRENOS(10) + ["Purphoros, God of the Forge"], hand=["Control Blank Creature 4", "Control Blank Creature 5"], library=["Forest"] * 6, turn=5, commander_in_play=True, commander_cast_turn=2)
    d0 = s.proxy_damage_total
    m.cast_card(s, "Control Blank Creature 4", pay_cost=False)
    m.cast_card(s, "Control Blank Creature 5", pay_cost=False)
    dano = s.proxy_damage_total - d0
    c = st(TERRENOS(10), hand=["Control Blank Instant"], library=["Forest"] * 6, turn=5, commander_in_play=True, commander_cast_turn=2)
    m.main_phase(c)
    nada = (s.cards_drawn_extra == 0 and s.blinks_total == 0 and s.tokens_created_total == 0 and s.proxy_drain_total == 0)
    return (dano == 4 and nada and "Control Blank Instant" in c.hand and c.interaction_spells_cast_total == 0), \
        f"dano Purphoros={dano} (esperado 4); sem outro efeito={nada}; instantanea em branco ainda na mao={'Control Blank Instant' in c.hand}"


@teste("Cada Game Changer da lista tem o controle do seu tipo e custo acessivel por `swap` (Aura Shards->enchantment MV3, Kitten->criatura MV4, Muse->criatura MV5, Teferi's->instantanea MV3)")
def _():
    pares = {"Aura Shards": "Control Blank Enchantment", "Displacer Kitten": "Control Blank Creature 4", "Seedborn Muse": "Control Blank Creature 5", "Teferi's Protection": "Control Blank Instant"}
    erros = []
    for sai, entra in pares.items():
        a, b = m.CARD_DB[sai], m.CARD_DB[entra]
        if (a.mv, a.ctype) != (b.mv, b.ctype):
            erros.append((sai, entra, (a.mv, a.ctype), (b.mv, b.ctype)))
        lib = m.library_with_swap((sai, entra))
        if lib.count(entra) != 1 or lib.count(sai) != 0 or len(lib) != 99:
            erros.append((sai, entra, "swap"))
    return not erros, f"erros={erros}"


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# Motor: a Shrine Token nao e' lendaria (classe (d) da Regra #10 do CLAUDE.md; achado de 2026-12-16 ao enumerar as fichas da lista)
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

@teste("SHRINE_TOKEN_NOT_LEGENDARY: a Shrine Token (nao lendaria) nao conta como 'legendary enchantment' do Hei Bai; Shrine impressa, Go-Shintai, Sythis e Annie Joins Up contam; chave desligada conta a ficha")
def _():
    bf = ["Honden of Life's Web", "Go-Shintai of Ancient Wars", "Sythis, Harvest's Hand", "Annie Joins Up", "Shrine Token", "Shrine Token"]
    with Chave(SHRINE_TOKEN_NOT_LEGENDARY=True):
        a = m.legendary_enchantment_count(st(bf))
    with Chave(SHRINE_TOKEN_NOT_LEGENDARY=False):
        b = m.legendary_enchantment_count(st(bf))
    return (a == 4 and b == 6), f"ligada -> {a} (esperado 4 = 2 Shrines impressas + Sythis + Annie); CONTROLE desligada -> {b} (esperado 6: as 2 fichas contavam)"


@teste("SHRINE_TOKEN_NOT_LEGENDARY: a Shrine Token CONTINUA contando como Shrine (shrine_count) e como encantamento (constelacao); so' a contagem de lendarios muda")
def _():
    bf = ["Honden of Life's Web", "Shrine Token", "Shrine Token"]
    with Chave(SHRINE_TOKEN_NOT_LEGENDARY=True):
        sh = m.shrine_count(st(bf))
        ench = m.is_enchantment_card("Shrine Token")
        leg = m.is_legendary_creature("Shrine Token")
    return (sh == 3 and ench and not leg), f"shrine_count={sh} (esperado 3); Shrine Token e' encantamento={ench}; e' criatura lendaria={leg} (esperado False)"


@teste("SHRINE_TOKEN_NOT_LEGENDARY: a habilidade ativada do Hei Bai cria 1 Spirit por encantamento lendario (so' impressos) e com a chave desligada cria 1 por ficha tambem")
def _():
    bf = [m.COMMANDER, "Honden of Life's Web", "Sanctum of All", "Shrine Token", "Shrine Token", "Shrine Token"] + TERRENOS(6)
    res = {}
    for ch in (True, False):
        s = st(bf, turn=6, commander_in_play=True, commander_cast_turn=3)
        with Chave(SHRINE_TOKEN_NOT_LEGENDARY=ch):
            antes = s.battlefield.count("Spirit Token")
            m.do_hei_bai_activated(s)
            res[ch] = s.battlefield.count("Spirit Token") - antes
    return (res[True] == 2 and res[False] == 5), f"ligada -> {res[True]} Spirits (esperado 2 = Honden of Life's Web + Sanctum of All); CONTROLE desligada -> {res[False]} (esperado 5: contava as 3 fichas)"


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# Motor: ficha que sai do campo deixa de existir (CR 111.7/111.8; achado de 2026-12-16: KeyError 'Shrine Token' no lote de finais, semente 7.004.573, Teferi's Protection -> Jukai Naturalist, resiliencia)
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

@teste("TOKEN_CEASES_TO_EXIST: put_into_graveyard NAO empilha ficha no cemiterio (conta em tokens_ceased_total); carta de verdade continua indo; chave desligada empilha a ficha")
def _():
    res = {}
    for ch in (True, False):
        s = st(battlefield=["Sythis, Harvest's Hand"])
        with Chave(TOKEN_CEASES_TO_EXIST=ch):
            for nome in ("Shrine Token", "Spirit Token", "Monk Token", "Sythis, Harvest's Hand"):
                m.put_into_graveyard(s, nome)
        res[ch] = (list(s.graveyard), s.tokens_ceased_total)
    ok = res[True] == (["Sythis, Harvest's Hand"], 3) and res[False] == (["Shrine Token", "Spirit Token", "Monk Token", "Sythis, Harvest's Hand"], 0)
    return ok, f"ligada -> {res[True]}; CONTROLE desligada -> {res[False]}"


@teste("TOKEN_CEASES_TO_EXIST: Shrine Token morta num wipe NAO volta ao campo pelo Go-Shintai of Life's Origin; com a chave desligada ela volta (controle) e o pool do Go-Shintai fica vazio")
def _():
    res = {}
    for ch in (True, False):
        bf = ["Go-Shintai of Life's Origin", "Shrine Token"] + TERRENOS(8)
        s = st(bf, turn=6)
        s.creature_cast_turn["Go-Shintai of Life's Origin"] = 1
        with Chave(TOKEN_CEASES_TO_EXIST=ch):
            m.remove_permanent(s, "Shrine Token")
            n0 = s.battlefield.count("Shrine Token")
            m.do_life_origin_reanimate(s)
        res[ch] = (n0, s.battlefield.count("Shrine Token"), s.life_origin_reanimates_total)
    ok = res[True] == (0, 0, 0) and res[False][1] >= 1 and res[False][2] == 1
    return ok, f"ligada -> (fichas antes, depois, reanimacoes) {res[True]}; CONTROLE desligada -> {res[False]} (a ficha 'voltava' do cemiterio)"


@teste("TOKEN_CEASES_TO_EXIST: Hall of Heliod's Generosity nao poe Shrine Token no topo da biblioteca (a ficha nao chega a ser comprada); chave desligada poe (controle)")
def _():
    res = {}
    for ch in (True, False):
        bf = ["Hall of Heliod's Generosity", "Shrine Token"] + TERRENOS(6)
        s = st(bf, library=["Forest", "Forest"], turn=6)
        with Chave(TOKEN_CEASES_TO_EXIST=ch):
            m.remove_permanent(s, "Shrine Token")
            m.do_hall_of_heliods_generosity(s)
        res[ch] = (s.library[0], len(s.library))
    ok = res[True] == ("Forest", 2) and res[False] == ("Shrine Token", 3)
    return ok, f"ligada -> topo/tamanho {res[True]}; CONTROLE desligada -> {res[False]}"


@teste("TOKEN_CEASES_TO_EXIST: a outra ficha que continua em CAMPO nao e' tocada e so' a ficha removida some (a chave so' impede a entrada no cemiterio; nao testa gatilho de morte, que nao muda)")
def _():
    s = st(["Spirit Token", "Shrine Token"])
    with Chave(TOKEN_CEASES_TO_EXIST=True):
        m.remove_permanent(s, "Spirit Token")
    ok = "Spirit Token" not in s.battlefield and "Shrine Token" in s.battlefield and s.graveyard == [] and s.tokens_ceased_total == 1
    return ok, f"campo={s.battlefield}; cemiterio={s.graveyard}; tokens_ceased_total={s.tokens_ceased_total}"


def main():
    falhas = 0
    for nome, ok, det in RESULTADOS:
        print(("OK     " if ok else "FALHA  ") + nome + "\n         " + det)
        falhas += (not ok)
    print(f"\n{len(RESULTADOS) - falhas}/{len(RESULTADOS)} testes passaram; falhas={falhas}")
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
