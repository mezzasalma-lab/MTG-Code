"""Testes dirigidos da rodada 2026-12-17 (Daydream no lugar da Teferi's Protection) no simulador do Hei Bai.
Cada teste monta um ESTADO MINIMO, chama a funcao real do simulador e confere o efeito; todo teste tem um CONTROLE DE CORTE (a chave da correcao desligada tem de reproduzir o comportamento antigo).
Um teste que nunca falha nao prova nada (Regra #10, item 4): por isso cada bloco imprime o valor medido nos dois lados e o veredito so' passa se os DOIS lados forem os esperados.
Uso: python3 -I t_daydream.py   (grava ../resumos/testes_dirigidos.txt; sai com codigo 1 se algum teste falhar)"""
import os, sys, contextlib
os.environ.setdefault("PYTHONHASHSEED", "0")
QUI = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.abspath(os.path.join(QUI, "..", "..", ".."))
sys.path.insert(0, DECK)
os.chdir(DECK)
import heibai_goldfish_v1 as hb

LINHAS, FALHAS = [], []


def chk(rotulo, cond, detalhe=""):
    LINHAS.append(("OK   " if cond else "FALHA") + f" {rotulo}" + (f"  [{detalhe}]" if detalhe else ""))
    if not cond:
        FALHAS.append(rotulo)


@contextlib.contextmanager
def chaves(**kw):
    ant = {k: getattr(hb, k) for k in kw}
    for k, v in kw.items():
        setattr(hb, k, v)
    try:
        yield
    finally:
        for k, v in ant.items():
            setattr(hb, k, v)


C = hb.COMMANDER
ON = dict(COMMANDER_ETB_ON_BLINK=True, BLINK_NEW_OBJECT_SICK=True, BLINK_PREFERS_COMMANDER="safe", BLINK_PASS2=True, BLINK_TARGET_AT_CAST=True, BLINK_X_NO_TOKENS=True, REBOUND_TRIGGERS_KITTEN=True)
OFF = dict(COMMANDER_ETB_ON_BLINK=False, BLINK_NEW_OBJECT_SICK=False, BLINK_PREFERS_COMMANDER="off", BLINK_PASS2=False, BLINK_TARGET_AT_CAST=False, BLINK_X_NO_TOKENS=False, REBOUND_TRIGGERS_KITTEN=False)
SHR = "Honden of Night's Reach"   # Shrine sem ETB proprio: so' entra em campo
SHR2 = "Honden of Cleansing Fire"


def estado(turn=6, campo=(), mao=(), lib=(), cem=(), lands=0, entered=None, cast_turn=2):
    s = hb.GameState(turn=turn)
    s.battlefield = list(campo) + ["Forest"] * lands
    s.hand = list(mao)
    s.library = list(lib)
    s.graveyard = list(cem)
    if C in s.battlefield:
        s.commander_in_play = True
        s.commander_cast_turn = cast_turn
        s.commander_entered_turn = entered if entered is not None else cast_turn
    return s


# ------------------------------------------------------------------------------------------------------------------------------ 1. a reentrada por blink repete o ETB do comandante
for rot, kw, esperado in (("chave ligada", ON, True), ("CONTROLE: COMMANDER_ETB_ON_BLINK desligada", OFF, False)):
    with chaves(**kw):
        s = estado(campo=[C], lib=["Forest", "Island", SHR, "Swamp"])
        hb.blink_permanent(s, C, source="teste")
        achou = SHR in s.battlefield
        chk(f"1. blink do comandante poe uma Shrine em campo ({rot})", achou == esperado,
            f"campo={s.battlefield} biblioteca={s.library} etb_total={s.commander_etb_shrines_total} etb_blink={s.commander_blink_etb_shrines_total}")
        if esperado:
            chk("1b. cartas reveladas que nao eram Shrine voltam a biblioteca (nenhuma some)", sorted(s.library) == sorted(["Forest", "Island", "Swamp"]), str(s.library))
            chk("1c. contadores de leitura: 1 ETB total, 1 vindo de blink", (s.commander_etb_shrines_total, s.commander_blink_etb_shrines_total) == (1, 1))

# 2. Elesh Norn dobra o ETB do comandante que reentra (CR 603.2d via `resolve_times`); sem ela, 1 Shrine
for rot, campo, esp in (("com Elesh Norn", [C, "Elesh Norn, Mother of Machines"], 2), ("CONTROLE: sem Elesh Norn", [C], 1)):
    with chaves(**ON):
        s = estado(campo=campo, lib=[SHR, SHR2, "Forest", "Island"])
        hb.blink_permanent(s, C, source="teste")
        n = sum(1 for x in s.battlefield if hb.is_shrine(x))
        chk(f"2. blink do comandante {rot}: {esp} Shrine(s) em campo", n == esp, f"campo={s.battlefield}")

# 3. objeto novo: o comandante que reentra neste turno nao ativa `{T}` neste turno (CR 400.7 + 302.6)
for rot, kw, tokens_esperados in (("chave ligada", ON, False), ("CONTROLE: BLINK_NEW_OBJECT_SICK desligada", dict(ON, BLINK_NEW_OBJECT_SICK=False), True)):
    with chaves(**kw):
        s = estado(campo=[C, SHR], lands=8, lib=["Forest"])
        hb.blink_permanent(s, C, source="teste")
        antes = s.tokens_created_total
        hb.do_hei_bai_activated(s)
        ativou = s.tokens_created_total > antes
        chk(f"3. Hei Bai que acabou de reentrar ativa a habilidade `{{T}}` no mesmo turno? ({rot})", ativou == tokens_esperados, f"tokens criados pela ativacao={s.tokens_created_total - antes}")

# 3b. e a sickness vale tambem para o dork que reentra (Birds of Paradise: o `{T}` mana so' a partir do turno seguinte)
for rot, kw, esp in (("chave ligada", ON, 0), ("CONTROLE: desligada", OFF, 1)):
    with chaves(**kw):
        s = estado(campo=["Birds of Paradise"], turn=5)
        s.creature_cast_turn["Birds of Paradise"] = 2
        hb.blink_permanent(s, "Birds of Paradise", source="teste")
        chk(f"3b. mana do Birds of Paradise que acabou de reentrar ({rot}): {esp}", hb.dork_mana(s) == esp, f"dork_mana={hb.dork_mana(s)}")

# ------------------------------------------------------------------------------------------------------------------------------ 4. politica "safe": ativa primeiro, depois exila (pass 2)
def turno_com_daydream(politica, pass2=True):
    with chaves(**dict(ON, BLINK_PREFERS_COMMANDER=politica, BLINK_PASS2=pass2)):
        s = estado(turn=6, campo=[C, SHR], mao=["Daydream"], lands=8, lib=[SHR2, "Forest", "Island", "Swamp"], entered=2)
        hb.main_phase(s)
        return s


s_safe = turno_com_daydream("safe")
s_alw = turno_com_daydream("always")
s_off = turno_com_daydream("off")
s_nop2 = turno_com_daydream("safe", pass2=False)
chk("4a. 'safe': a Hei Bai ativou (criou Spirits) E depois o Daydream a exilou (1 blink do comandante)",
    s_safe.tokens_created_total > 0 and s_safe.commander_blinks_total == 1 and s_safe.daydream_casts_total == 1,
    f"tokens={s_safe.tokens_created_total} blinks_cmd={s_safe.commander_blinks_total} daydream={s_safe.daydream_casts_total} campo={s_safe.battlefield}")
chk("4b. 'safe': o Daydream foi ao cemiterio (conjurado, nao exilado: so' o flashback exila)", "Daydream" in s_safe.graveyard and "Daydream" not in s_safe.hand, f"cem={s_safe.graveyard}")
chk("4c. 'safe': o blink pos-ativacao trouxe uma Shrine nova pelo ETB", s_safe.commander_blink_etb_shrines_total >= 1, f"etb_blink={s_safe.commander_blink_etb_shrines_total}")
chk("4d. CONTROLE 'always': exila ANTES de ativar e perde a ativacao do turno (menos Spirits que 'safe')",
    s_alw.tokens_created_total < s_safe.tokens_created_total and s_alw.commander_blinks_total >= 1,
    f"tokens always={s_alw.tokens_created_total} safe={s_safe.tokens_created_total}")
chk("4e. CONTROLE 'off': o Daydream nunca mira a Hei Bai (sem alvo de valor: fica na mao)", s_off.commander_blinks_total == 0 and "Daydream" in s_off.hand,
    f"blinks_cmd={s_off.commander_blinks_total} mao={s_off.hand}")
chk("4f. CONTROLE BLINK_PASS2 desligada: 'safe' sem a 2a passagem nunca conjura o Daydream neste turno (ativa e fica com o Daydream na mao)",
    s_nop2.commander_blinks_total == 0 and "Daydream" in s_nop2.hand and s_nop2.tokens_created_total > 0, f"blinks_cmd={s_nop2.commander_blinks_total} mao={s_nop2.hand}")

# 5. flashback: custa {2}{W}, vai a pilha antes de pagar, e e' EXILADO ao sair da pilha (nunca volta ao cemiterio)
with chaves(**ON):
    s = estado(turn=6, campo=[C, SHR], cem=["Daydream"], lands=6, lib=[SHR2, "Forest"], entered=6)   # entered=6: nao pode ativar -> 'safe' deixa mirar
    antes = s.mana_spent_this_turn
    hb.cast_card(s, "Daydream", from_graveyard=True)
    chk("5a. flashback do Daydream: sai do cemiterio e NAO volta (exilado)", "Daydream" not in s.graveyard and "Daydream" not in s.hand, f"cem={s.graveyard}")
    chk("5b. flashback custa 3 (`{2}{W}`)", s.mana_spent_this_turn - antes == 3, f"gasto={s.mana_spent_this_turn - antes}")
    chk("5c. contadores: 1 cast, 1 flashback, 1 contador +1/+1 posto", (s.daydream_casts_total, s.daydream_flashbacks_total, s.daydream_counters_total) == (1, 1, 1))
    chk("5d. o flashback blinkou a Hei Bai (ETB repetido: Shrine nova)", s.commander_blink_etb_shrines_total == 1, f"campo={s.battlefield}")
with chaves(**ON):
    s = estado(turn=6, campo=[C, SHR], mao=["Daydream"], lands=6, lib=[SHR2, "Forest"], entered=6)
    hb.cast_card(s, "Daydream")
    chk("5e. CONTROLE: conjuracao normal (da mao) vai ao cemiterio, onde o flashback a encontra", "Daydream" in s.graveyard and s.daydream_flashbacks_total == 0, f"cem={s.graveyard}")

# 6. flashback so' depois de esgotadas as magias da mao, e so' com alvo de valor
with chaves(**ON):
    s = estado(turn=6, campo=[C, SHR], cem=["Daydream"], mao=["Sanctum Weaver"], lands=8, lib=[SHR2, "Forest"], entered=2)
    hb.main_phase(s)
    chk("6a. com carta de desenvolvimento na mao e mana de sobra, o Sanctum Weaver e' conjurado antes do flashback", "Sanctum Weaver" in s.battlefield, f"campo={s.battlefield}")
with chaves(**ON):
    s = estado(turn=6, campo=[SHR], cem=["Daydream"], lands=8, lib=[SHR2])   # nenhuma criatura em campo: sem alvo
    hb.main_phase(s)
    chk("6b. sem criatura-alvo o flashback nao e' conjurado (carta continua no cemiterio)", "Daydream" in s.graveyard and s.daydream_flashbacks_total == 0, f"cem={s.graveyard}")

# 7. ficha nao e' alvo util do Daydream (CR 111.7: ficha exilada deixa de existir)
with chaves(**ON):
    s = estado(turn=6, campo=["Spirit Token", "Shrine Token"], mao=["Daydream"], lands=4)
    chk("7. so' fichas em campo: Daydream sem alvo (nao conjurado)", hb._blink_instant_has_target(s, "Daydream") is False and hb.best_creature_to_reblink(s) is None)

# 8. Displacer Kitten: dispara a cada magia nao-criatura (cast E flashback do Daydream = 2 gatilhos) e nunca mira o mesmo permanente que a magia
class Rec:
    def __init__(self):
        self.seq = []
        self.orig = hb.blink_permanent

    def __enter__(self):
        def w(state, name, source=""):
            self.seq.append((name, source))
            return self.orig(state, name, source)
        hb.blink_permanent = w
        return self

    def __exit__(self, *a):
        hb.blink_permanent = self.orig


with chaves(**ON), Rec() as r:
    s = estado(turn=6, campo=[C, "Displacer Kitten", SHR, "Go-Shintai of Life's Origin"], mao=["Daydream"], lands=6, lib=[SHR2, "Forest", "Island"], entered=6)
    hb.cast_card(s, "Daydream")
    srcs = [x[1] for x in r.seq]
    alvos = [x[0] for x in r.seq]
    chk("8a. Kitten e Daydream blinkam cada um UM permanente (2 blinks)", len(r.seq) == 2 and "Displacer Kitten" in srcs and "Daydream" in srcs, str(r.seq))
    chk("8b. e NUNCA o mesmo permanente (BLINK_TARGET_AT_CAST)", len(set(alvos)) == len(alvos), str(r.seq))
with chaves(**ON), Rec() as r:
    s = estado(turn=6, campo=[C, "Displacer Kitten"], mao=["Daydream"], lands=6, lib=[SHR2, "Honden of Seeing Winds", "Forest", "Island"], entered=6)   # so' a Hei Bai e o Kitten: o unico alvo do Daydream e' a propria Hei Bai
    hb.cast_card(s, "Daydream")
    chk("8c. so' a Hei Bai como alvo: o Kitten nao mira o alvo ja' escolhido da magia (1 blink, o do Daydream)", [x[1] for x in r.seq] == ["Daydream"], str(r.seq))
with chaves(**dict(ON, BLINK_TARGET_AT_CAST=False)), Rec() as r:
    s = estado(turn=6, campo=[C, "Displacer Kitten"], mao=["Daydream"], lands=6, lib=[SHR2, "Honden of Seeing Winds", "Forest", "Island"], entered=6)
    hb.cast_card(s, "Daydream")
    chk("8d. CONTROLE BLINK_TARGET_AT_CAST desligada: Kitten e Daydream blinkam a MESMA Hei Bai (a magia nao 'perde' o alvo: erro do motor antigo)",
        [x[1] for x in r.seq] == ["Displacer Kitten", "Daydream"] and r.seq[0][0] == r.seq[1][0], str(r.seq))
with chaves(**ON), Rec() as r:
    s = estado(turn=6, campo=[C, "Displacer Kitten", "The Spirit Oasis"], cem=["Daydream"], lands=6, lib=[SHR2, "Honden of Seeing Winds", "Forest", "Island"], entered=6)
    hb.cast_card(s, "Daydream", from_graveyard=True)
    chk("8e. o FLASHBACK tambem dispara o Kitten (e' conjurar)", "Displacer Kitten" in [x[1] for x in r.seq], str(r.seq))

# 9. Ephemerate: o rebound conjura a carta (CR 702.88a) e dispara o Kitten; a Hei Bai que entra no upkeep nao pode ativar no mesmo turno
for rot, kw, esp in (("chave ligada", ON, 2), ("CONTROLE: REBOUND_TRIGGERS_KITTEN desligada", OFF, 1)):
    with chaves(**kw):
        s = estado(turn=6, campo=[C, "Displacer Kitten", "The Spirit Oasis", "Go-Shintai of Life's Origin"], lands=6, lib=[SHR2, "Forest", "Island"], entered=2)
        s.ephemerate_rebound_pending = True
        b0 = s.blinks_total
        hb.do_ephemerate(s)
        chk(f"9. rebound da Ephemerate com o Kitten em campo ({rot}): {esp} blinks no upkeep", s.blinks_total - b0 == esp, f"blinks={s.blinks_total - b0}")

# 10. Waterbender's Restoration: com Purphoros em campo exila `X` criaturas, mas ficha exilada deixa de existir (nao volta no end step)
for rot, kw, esp in (("chave ligada", ON, False), ("CONTROLE: BLINK_X_NO_TOKENS desligada", dict(ON, BLINK_X_NO_TOKENS=False), True)):
    with chaves(**kw):
        s = estado(turn=6, campo=["Purphoros, God of the Forge", "Spirit Token", "Go-Shintai of Life's Origin"], mao=["Waterbender's Restoration"], lands=6)
        hb.resolve_instant_sorcery(s, "Waterbender's Restoration")
        chk(f"10. Waterbender's com Purphoros ({rot}): a ficha vai para a fila de retorno? {esp}", ("Spirit Token" in s.pending_end_step_returns) == esp, f"fila={s.pending_end_step_returns}")

# 11. Waterbender's: o comandante volta no end step como objeto novo (ETB repetido) e a politica 'safe' nao o exila quando ele ainda pode ativar
with chaves(**ON):
    s = estado(turn=6, campo=["Purphoros, God of the Forge", C, SHR], lands=8, lib=[SHR2, "Forest"], entered=2)
    hb.resolve_instant_sorcery(s, "Waterbender's Restoration")
    chk("11a. 'safe' + Hei Bai pronta para ativar: Waterbender's nao a exila", C in s.battlefield and C not in s.pending_end_step_returns, f"fila={s.pending_end_step_returns}")
with chaves(**ON):
    s = estado(turn=6, campo=["Purphoros, God of the Forge", C, SHR], lands=8, lib=[SHR2, "Forest"], entered=6)   # entrou neste turno: nao pode ativar
    hb.resolve_instant_sorcery(s, "Waterbender's Restoration")
    chk("11b. Hei Bai que nao pode ativar neste turno: Waterbender's a exila e ela volta no end step", C in s.pending_end_step_returns, f"fila={s.pending_end_step_returns}")
    hb.end_step(s)
    chk("11c. no end step ela reentra (ETB repetido: Shrine nova)", C in s.battlefield and s.commander_blink_etb_shrines_total >= 1, f"campo={s.battlefield}")

# 12. Skybind: alvo e' 'nonenchantment permanent'; o comandante e' alvo legal (criatura pura) e volta no end step
with chaves(**ON):
    s = estado(turn=6, campo=[C, SHR], lands=4, lib=[SHR2], entered=6)
    alvo = hb.best_nonenchantment_permanent_to_reblink(s)
    chk("12a. Skybind: a Hei Bai e' o alvo escolhido quando nao pode ativar neste turno", alvo == C, str(alvo))
with chaves(**ON):
    s = estado(turn=6, campo=[C, SHR], lands=8, lib=[SHR2], entered=2)
    chk("12b. Skybind: a Hei Bai NAO e' alvo enquanto pode ativar ('safe')", hb.best_nonenchantment_permanent_to_reblink(s) is None)
with chaves(**OFF):
    s = estado(turn=6, campo=[C, SHR], lands=4, lib=[SHR2], entered=6)
    chk("12c. CONTROLE: com as chaves desligadas o comportamento antigo (sem alvo)", hb.best_nonenchantment_permanent_to_reblink(s) is None)

# 13. Control Blank Sorcery: segurada na mao (nunca conjurada), e o Daydream NAO e' tag 'interaction'
with chaves(**ON):
    s = estado(turn=6, campo=[C], mao=["Control Blank Sorcery"], lands=6, entered=2)
    hb.main_phase(s)
    chk("13a. Control Blank Sorcery nunca e' conjurada (controle de slot): 0 de mana gasto no turno", s.mana_spent_this_turn == 0, f"gasto={s.mana_spent_this_turn}")
    chk("13b. Control Blank Sorcery continua na mao", "Control Blank Sorcery" in s.hand, str(s.hand))
    chk("13c. Daydream: MV 1, feitico (sorcery), tag de blink + flashback de 3", hb.CARD_DB["Daydream"].mv == 1 and hb.CARD_DB["Daydream"].ctype == "sorcery" and hb.FLASHBACK_COSTS["Daydream"] == 3)

# 14. morte do comandante / ficha no cemiterio nao regrediram (chaves de 2026-12-16 continuam ligadas) -- so' presenca
chk("14. as 7 chaves de 2026-12-16 continuam ligadas por padrao", all(getattr(hb, k) for k in ("TOKEN_BLINK_FIX", "MUSE_UNTAP_WINDOWS", "CONSTELLATION_ALL_ENTRIES", "ENCH_REDUCTION_GENERIC_ONLY", "SHRINE_TOKEN_NOT_LEGENDARY", "TOKEN_CEASES_TO_EXIST")) and hb.PROTECTION_POLICY == "reserve")

saida = "\n".join(LINHAS) + f"\n\nTestes: {len(LINHAS)} | falhas: {len(FALHAS)} {FALHAS if FALHAS else ''}\n"
open(os.path.join(QUI, "..", "resumos", "testes_dirigidos.txt"), "w").write(saida)
print(saida)
sys.exit(1 if FALHAS else 0)
