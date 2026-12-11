"""Cada clausula operacional do relato do usuario (goldfish manual #7, 2026-12-11; 6 blocos T1..T6, foto da mao inicial, Mulligan (0), Interaction simulator On) e' uma afirmacao testavel sobre o simulador (CLAUDE.md Regra #6).
Respostas do usuario de 2026-12-11 em `resultados-ab/2026-12-11-goldfish-manual-7/dados/respostas_usuario_2026-12-11.txt`. Estes testes reproduzem as jogadas PELAS REGRAS (oraculo do cache do Scryfall), nao a leitura do usuario.
Quatro deles documentam DIVERGENCIAS entre o relato e as regras (o simulador esta certo nos quatro): T5 sem terreno jogado (esquecimento, resposta 1), as duas magias do exilio sem pagar (resposta 3), os 2 Servos esquecidos
(resposta 4) e os dois `+1` do Jace depois da Tam sair (a resposta 5 diz proliferate; o log so' fecha com o `empower Jace 2` do Way of the Pyromancer).
Os testes `M7 raw` leem o bruto (dados/goldfish_manual_7_bruto.json): nao dependem do simulador."""
import json, os
from harness import *


def P(name, **kw):
    return (name, kw)


def opp_all_colors(st):
    for o in st.opps:
        o.land_colors = ["W", "U", "B", "R", "G"]


def tapped_names(st):
    return sorted(p.card.name for p in st.battlefield if p.tapped)


_RAW = None


def raw_log():
    global _RAW
    if _RAW is None:
        caminho = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "resultados-ab", "2026-12-11-goldfish-manual-7", "dados", "goldfish_manual_7_bruto.json")
        _RAW = json.load(open(caminho, encoding="utf-8"))
    return _RAW


def raw_loy(blk, i):
    return blk[i]["counters"]["Loyalty"]["count"]


def raw_is_land(name):
    return name in T.CARD_DB and "land" in T.CARD_DB[name].types


PW5 = ("Garruk Wildspeaker", "Saheeli, Sublime Artificer", "Tamiyo, Field Researcher", "Jace Token", "Chandra, Legacy of Fire")

BF_T6 = ["Tam, the Possibility", P("Garruk Wildspeaker", loyalty=6), P("Saheeli, Sublime Artificer", loyalty=8), P("Tamiyo, Field Researcher", loyalty=8), "Beast3 Token", "Servo Token",
         "Undergrowth Stadium", "Spara's Headquarters", "Mossfire Valley", "Zagoth Triome", "Fellwar Stone", "Bloom Tender"]


def t6_ate_tam():
    """O T6 do usuario, nas regras, ate' a ativacao da Tam: Boseiju, Garruk -1, Tamiyo -7 (emblema), Orrery, Way of the Wildspeaker, Jace -3, Chandra (tudo da mao, de graca) e a Tam com X = 5."""
    st = mk(turn=6, hand=["Boseiju, Who Endures"], bf=BF_T6, lib=["Overflowing Basin", "Plaza of Heroes", "Way of the Wildspeaker", "Chandra, Legacy of Fire", "Sol Ring", "Command Tower", "Forest"] + ["Island"] * 30)
    opp_all_colors(st)
    T.play_land_phase(st)
    check(act(st, "Garruk Wildspeaker", "Garruk Wildspeaker", "-1"))
    st.hand = ["Chromatic Orrery"]
    check(act(st, "Tamiyo, Field Researcher", "Tamiyo, Field Researcher", "-7"))
    st.hand = ["Chromatic Orrery", "Way of the Wildspeaker"]
    check(T.cast_card(st, "Chromatic Orrery") and T.cast_card(st, "Way of the Wildspeaker"))
    check(act(st, "Jace Token", "Jace Token", "-3"))
    check(T.cast_card(st, "Chandra, Legacy of Fire"))
    check(T.act_tam_proliferate(st))
    return st


@test("Manual #7 T1: Spara's Headquarters ('This land enters tapped') entra virado; a compra do T1 completa 8 cartas (7 + 1)")
def _():
    st = mk(turn=1, hand=["Spara's Headquarters"])
    T.play_land_phase(st)
    p = perm(st, "Spara's Headquarters")
    check(p is not None and p.tapped, "entra virado")
    blk = raw_log()[0]
    check(sum(1 for e in blk if e["fromZone"] == "library" and e["toZone"] == "hand") == 8 and blk[8]["name"] == "Spara's Headquarters" and blk[8]["tapped"] and blk[8]["fromZone"] == "hand", "bruto: 8 compras e Spara's virado")


@test("Manual #7 T2 (correcao do usuario): Undergrowth Stadium ('enters tapped unless you have two or more opponents') entra DESVIRADO com 3 oponentes; com 1 oponente entraria virado (controle de corte)")
def _():
    st = mk(turn=2, hand=["Undergrowth Stadium"], opps=3)
    T.play_land_phase(st)
    check(perm(st, "Undergrowth Stadium") is not None and not perm(st, "Undergrowth Stadium").tapped, "3 oponentes: desvirado")
    st = mk(turn=2, hand=["Undergrowth Stadium"], opps=1)
    T.play_land_phase(st)
    check(perm(st, "Undergrowth Stadium").tapped, "1 oponente: virado (o controle)")
    blk = raw_log()[1]
    check(blk[2]["name"] == "Undergrowth Stadium" and blk[2]["toZone"] == "battlefield" and not blk[2]["tapped"] and blk[3]["tapped"], "bruto: entra desvirado e e' virado logo depois (pagou o Bloom Tender)")


@test("Manual #7 T2: Bloom Tender ({1}{G}) conjurado com Undergrowth Stadium ({G}) + Spara's Headquarters (os 2 terrenos virados no log)")
def _():
    st = mk(turn=2, hand=["Bloom Tender"], bf=["Undergrowth Stadium", "Spara's Headquarters"])
    opp_all_colors(st)
    check(T.can_cast_name(st, "Bloom Tender") and T.cast_card(st, "Bloom Tender") and perm(st, "Bloom Tender") is not None and tapped_names(st) == ["Spara's Headquarters", "Undergrowth Stadium"])
    st = mk(turn=2, hand=["Bloom Tender"], bf=["Undergrowth Stadium"])
    check(not T.can_cast_name(st, "Bloom Tender"), "controle: com 1 terreno nao conjura")


@test("Manual #7 T3: Tam ({1}{G}{U}, comandante) paga com Stadium + Spara's + Mossfire Valley ({1},{T}: {R}{G}: o filtro paga o generico); com so' 2 terrenos nao conjura (controle)")
def _():
    st = mk(turn=3, bf=["Undergrowth Stadium", "Spara's Headquarters", "Mossfire Valley"])
    opp_all_colors(st)
    check(T.can_cast_name(st, "Tam, the Possibility", "cz") and T.cast_card(st, "Tam, the Possibility", "cz") and perm(st, "Tam, the Possibility") is not None, "Tam conjurada")
    st = mk(turn=3, bf=["Undergrowth Stadium", "Spara's Headquarters"])
    opp_all_colors(st)
    check(not T.can_cast_name(st, "Tam, the Possibility", "cz"), "2 terrenos: nao conjura")


@test("Manual #7 T4: Zagoth Triome entra virado; Garruk ({2}{G}{G} - 1 pela Tam) entra com 3; `-1` cria um Beast 3/3 (L3 -> L2)")
def _():
    st = mk(turn=4, hand=["Zagoth Triome", "Garruk Wildspeaker"], bf=["Tam, the Possibility", "Undergrowth Stadium", "Spara's Headquarters", "Mossfire Valley", "Bloom Tender"])
    opp_all_colors(st)
    T.play_land_phase(st)
    check(perm(st, "Zagoth Triome").tapped, "Triome entra virado")
    check(T.can_cast_name(st, "Garruk Wildspeaker") and T.cast_card(st, "Garruk Wildspeaker") and loy(st, "Garruk Wildspeaker") == 3, "Garruk entra com 3")
    check(act(st, "Garruk Wildspeaker", "Garruk Wildspeaker", "-1") and loy(st, "Garruk Wildspeaker") == 2 and count(st, "Beast3 Token") == 1, "-1: L2 e 1 Beast 3/3")
    b = raw_log()[3]
    check(raw_loy(b, 8) == 3 and raw_loy(b, 9) == 2 and b[10]["name"] == "Beast" and b[10]["token"], "bruto: L3, L2, ficha Beast")


@test("Manual #7 T4: Fellwar Stone ({2}) paga so' com o Bloom Tender (Vivid: 1 por cor entre meus permanentes: G e U = 2) com todos os terrenos virados; sem o Tender (virado) nao conjura (controle)")
def _():
    bf = ["Tam, the Possibility", "Garruk Wildspeaker", "Beast3 Token", P("Undergrowth Stadium", tapped=True), P("Spara's Headquarters", tapped=True), P("Mossfire Valley", tapped=True), P("Zagoth Triome", tapped=True)]
    st = mk(turn=4, hand=["Fellwar Stone"], bf=bf + ["Bloom Tender"])
    opp_all_colors(st)
    check(T.can_cast_name(st, "Fellwar Stone") and T.cast_card(st, "Fellwar Stone") and "Bloom Tender" in tapped_names(st), "pago pelo Tender")
    st = mk(turn=4, hand=["Fellwar Stone"], bf=bf + [P("Bloom Tender", tapped=True)])
    check(not T.can_cast_name(st, "Fellwar Stone"), "controle: Tender virado, nada paga")


@test("Manual #7 T5 (resposta 1: ESQUECIMENTO; DIVERGENCIA DO RELATO): o Boseiju esta na mao desde o T3 e o T5 nao tem terreno jogado; o simulador jogaria o Boseiju (terreno na mao + jogada de terreno livre)")
def _():
    blk = raw_log()
    check(any(e["name"] == "Boseiju, Who Endures" and e["fromZone"] == "library" and e["toZone"] == "hand" for e in blk[2]), "Boseiju comprado no T3")
    check(not any(e["fromZone"] == "hand" and e["toZone"] == "battlefield" and raw_is_land(e["name"]) for e in blk[4]), "T5: nenhum terreno da mao entrou")
    check(any(e["name"] == "Boseiju, Who Endures" and e["fromZone"] == "hand" and e["toZone"] == "battlefield" for e in blk[5]), "Boseiju so' entra no T6")
    st = mk(turn=5, hand=["Boseiju, Who Endures"], bf=["Tam, the Possibility", "Undergrowth Stadium"])
    T.play_land_phase(st)
    check(perm(st, "Boseiju, Who Endures") is not None, "o simulador joga o terreno")


@test("Manual #7 T5: Saheeli ({1}{U/R}{U/R} - 1), Garruk `+1` (desvira 2 terrenos), Tamiyo ({1}{G}{W}{U} - 1), Tamiyo `+1` e a Tam com X = 3 (Garruk, Saheeli, Tamiyo): o mana FECHA e as lealdades finais batem com o log (8, 6, 8)")
def _():
    st = mk(turn=5, hand=["Saheeli, Sublime Artificer", "Tamiyo, Field Researcher"], bf=["Tam, the Possibility", P("Garruk Wildspeaker", loyalty=2), "Beast3 Token", "Undergrowth Stadium", "Spara's Headquarters", "Mossfire Valley", "Zagoth Triome",
                                                                                           "Fellwar Stone", "Bloom Tender"])
    opp_all_colors(st)
    check(T.cast_card(st, "Saheeli, Sublime Artificer") and loy(st, "Saheeli, Sublime Artificer") == 5)
    check(act(st, "Garruk Wildspeaker", "Garruk Wildspeaker", "+1") and loy(st, "Garruk Wildspeaker") == 3 and tapped_names(st) == [], "Garruk +1 desvira os 2 terrenos tocados")
    check(T.cast_card(st, "Tamiyo, Field Researcher") and loy(st, "Tamiyo, Field Researcher") == 4 and count(st, "Servo Token") == 1, "Tamiyo L4 e 1 Servo (Saheeli ja' em campo)")
    check(act(st, "Tamiyo, Field Researcher", "Tamiyo, Field Researcher", "+1") and loy(st, "Tamiyo, Field Researcher") == 5)
    check(T.pw_types(st) == 3 and T.act_tam_proliferate(st), "Tam X = 3")
    got = (loy(st, "Saheeli, Sublime Artificer"), loy(st, "Garruk Wildspeaker"), loy(st, "Tamiyo, Field Researcher"))
    b = raw_log()[4]
    fim = (raw_loy(b, 29), raw_loy(b, 28), raw_loy(b, 27))
    check(got == fim == (8, 6, 8), "simulador %s, bruto %s" % (got, fim))


@test("Manual #7 T6: Garruk `-1` (L6 -> L5, Beast 3/3) e Tamiyo `-7` (L8 -> L1): compra 3 (Overflowing Basin, Plaza of Heroes, Way of the Wildspeaker) e cria o emblema de conjurar da MAO sem pagar")
def _():
    st = mk(turn=6, bf=BF_T6, lib=["Overflowing Basin", "Plaza of Heroes", "Way of the Wildspeaker", "Sol Ring"] + ["Island"] * 30)
    check(act(st, "Garruk Wildspeaker", "Garruk Wildspeaker", "-1") and loy(st, "Garruk Wildspeaker") == 5 and count(st, "Beast3 Token") == 2)
    check(act(st, "Tamiyo, Field Researcher", "Tamiyo, Field Researcher", "-7") and loy(st, "Tamiyo, Field Researcher") == 1 and st.hand == ["Overflowing Basin", "Plaza of Heroes", "Way of the Wildspeaker"] and "tamiyo" in st.emblems)
    b = raw_log()[5]
    check([b[i]["name"] for i in (23, 24, 25)] == st.hand and raw_loy(b, 14) == 5 and raw_loy(b, 22) == 1 and b[26]["name"].endswith("Emblem"), "bruto: as mesmas 3 compras, L5, L1 e o emblema")


@test("Manual #7 T6: com o emblema, Chromatic Orrery, Way of the Wildspeaker e Chandra saem da MAO de graca (3 Servos da Saheeli, como no log); empower Jace 7 cria a ficha com 7 e o `-3` compra a Chandra (L7 -> L4)")
def _():
    st = t6_ate_tam()
    check(perm(st, "Chromatic Orrery") is not None and perm(st, "Way of the Wildspeaker") is not None and loy(st, "Chandra, Legacy of Fire") is not None)
    check(count(st, "Servo Token") == 1 + 3, "Servo ja' em campo + 3 (Orrery, Way, Chandra)")
    b = raw_log()[5]
    check(sum(1 for e in b if e["name"] == "Servo" and e["toZone"] == "battlefield") == 3, "bruto: 3 Servos no T6")
    check(b[30]["name"] == "Jace" and [raw_loy(b, i) for i in range(31, 41)] == [1, 2, 3, 4, 5, 6, 7, 6, 5, 4], "bruto: Jace 0 -> 7 (empower 7) -> 4 (-3)")
    check(any(e["name"] == "Chandra, Legacy of Fire" and e["fromZone"] == "library" and e["toZone"] == "hand" for e in b[41:42]), "a Chandra veio do -3 do Jace")


@test("Manual #7 T6: a Tam com X = 5 (Garruk, Saheeli, Tamiyo, Jace, Chandra) e' paga pelo Chromatic Orrery ({T}: {C}{C}{C}{C}{C}, gasto como qualquer cor) e vira; as 5 ondas dao as lealdades finais do log (10, 13, 6, 9, 8)")
def _():
    st = t6_ate_tam()
    got = tuple(loy(st, n) for n in PW5)
    b = raw_log()[5]
    fim = (raw_loy(b, 70), raw_loy(b, 71), raw_loy(b, 69), raw_loy(b, 68), raw_loy(b, 67))
    check(got == fim == (10, 13, 6, 9, 8), "simulador %s, bruto %s" % (got, fim))
    check(set(tapped_names(st)) == {"Chromatic Orrery", "Tam, the Possibility"}, "so' o Orrery e a Tam viraram (como no log: eventos 45 e 46)")
    check([e["name"] for e in b[45:47]] == ["Chromatic Orrery", "Tam, the Possibility"] and b[45]["tapped"] and b[46]["tapped"], "bruto: Orrery e Tam virados")


@test("Manual #7 T6: Chandra `0` nos 5 planeswalkers tira 1 contador de cada (9, 12, 5, 8, 7) e exila 5 cartas do topo que podem ser JOGADAS neste turno; o bruto tem os cinco `-1` e os cinco exilios")
def _():
    st = t6_ate_tam()
    old = T.chandra_zero_set
    T.chandra_zero_set = lambda s: T.pws(s)
    try:
        check(act(st, "Chandra, Legacy of Fire", "Chandra, Legacy of Fire", "0"))
    finally:
        T.chandra_zero_set = old
    got = tuple(loy(st, n) for n in PW5)
    b = raw_log()[5]
    fim = (raw_loy(b, 76), raw_loy(b, 74), raw_loy(b, 75), raw_loy(b, 73), raw_loy(b, 72))
    check(got == fim == (9, 12, 5, 8, 7) and len(st.impulse) == 5, "simulador %s, bruto %s, exilio %d" % (got, fim, len(st.impulse)))
    check([e["toZone"] for e in b[77:82]] == ["exile"] * 5 and all(e["fromZone"] == "library" for e in b[77:82]), "bruto: 5 library -> exile")
    check(not any(e["name"] in ("Wooded Foothills", "Verdant Catacombs", "The World Tree") and e["toZone"] == "battlefield" for e in b), "os 3 terrenos exilados nao foram jogados (jogada de terreno ja' usada no Boseiju)")


@test("Manual #7 T6 (resposta 3; DIVERGENCIA DO RELATO): o emblema so' vale pra magia da MAO; Way of the Pyromancer ({1}{R}) e Oath of Teferi ({3}{W}{U}) vindos do EXILIO pagam o custo normal (7 de mana). Com as fontes que ele tinha o simulador paga os dois")
def _():
    st = t6_ate_tam()
    old = T.chandra_zero_set
    T.chandra_zero_set = lambda s: T.pws(s)
    try:
        check(act(st, "Chandra, Legacy of Fire", "Chandra, Legacy of Fire", "0"))
    finally:
        T.chandra_zero_set = old
    st.impulse = ["Oath of Teferi", "Wooded Foothills", "Verdant Catacombs", "The World Tree", "Way of the Pyromancer"]
    check(T.cast_cost_option(st, "Chromatic Orrery", "hand") == (0, (), 0), "controle: da mao e' de graca")
    check(T.cast_cost_option(st, "Way of the Pyromancer", "impulse")[0] + len(T.cast_cost_option(st, "Way of the Pyromancer", "impulse")[1]) == 2, "Pyromancer do exilio: 2 de mana")
    check(T.cast_cost_option(st, "Oath of Teferi", "impulse")[0] + len(T.cast_cost_option(st, "Oath of Teferi", "impulse")[1]) == 5, "Oath do exilio: 5 de mana")
    antes = set(tapped_names(st))
    s0 = count(st, "Servo Token")
    check(T.cast_card(st, "Way of the Pyromancer", zone="impulse") and T.cast_card(st, "Oath of Teferi", zone="impulse"), "as duas se pagam com os terrenos, o Fellwar e o Bloom Tender")
    check(set(tapped_names(st)) - antes >= {"Bloom Tender"} and len(set(tapped_names(st)) - antes) >= 3, "o pagamento VIRA fontes: %s" % sorted(set(tapped_names(st)) - antes))
    check(count(st, "Servo Token") - s0 == 2, "a Saheeli da' 1 Servo por magia nao-criatura: +2 pelas duas magias do exilio")
    b = raw_log()[5]
    check(not any(e["tapped"] and e["name"] in ("Undergrowth Stadium", "Spara's Headquarters", "Mossfire Valley", "Zagoth Triome", "Boseiju, Who Endures", "Fellwar Stone", "Bloom Tender") for e in b[46:]),
          "bruto: nenhuma fonte de mana virou depois do evento 46 (o pagamento NAO esta no log)")
    fontes = ("Undergrowth Stadium", "Spara's Headquarters", "Mossfire Valley", "Zagoth Triome", "Boseiju, Who Endures", "Fellwar Stone", "Bloom Tender")
    # controle de corte: o log REGISTRA viradas dessas fontes nos outros turnos, entao a ausencia no T6 e' informativa
    por_turno = [sum(1 for e in blk if e["tapped"] and e["name"] in fontes) for blk in raw_log()]
    check(por_turno[1:5] == [2, 3, 5, 7] and por_turno[0] == 1 and por_turno[5] == 0, "viradas de fonte por turno no bruto (T1..T6): %s" % por_turno)
    ultimo = {}
    for e in b:
        if e["zone"] == "battlefield" and not e["token"] and e["name"] in fontes:
            ultimo[e["name"]] = e["tapped"]
    check(ultimo and not any(ultimo.values()), "estado final do bloco T6: todas as fontes desviradas %s" % ultimo)


@test("Manual #7 T6 (resposta 4: Servos esquecidos): 5 magias nao-criatura conjuradas com a Saheeli em campo (Orrery, Way of the Wildspeaker, Chandra, Pyromancer, Oath) e 3 Servos no log: faltam 2 = os das magias do exilio")
def _():
    b = raw_log()[5]
    magias = [e["name"] for e in b if e["fromZone"] in ("hand", "exile") and e["toZone"] == "battlefield" and not e["token"] and not raw_is_land(e["name"])]
    check(magias == ["Chromatic Orrery", "Way of the Wildspeaker", "Chandra, Legacy of Fire", "Way of the Pyromancer", "Oath of Teferi"], "magias: %s" % magias)
    check(all("creature" not in T.CARD_DB[n].types for n in magias), "todas nao-criatura")
    servos = [i for i, e in enumerate(b) if e["name"] == "Servo" and e["toZone"] == "battlefield"]
    check(servos == [28, 42, 44] and len(magias) - len(servos) == 2, "3 Servos no log (eventos %s): faltam 2" % servos)


@test("Manual #7 T6 (resposta 5; DIVERGENCIA DO RELATO): os `+1` do Jace (L8 -> L9 -> L10, eventos 85 e 86) vem DEPOIS de a Tam sair (84) e do ultimo proliferate (71); nao sao proliferate. O `empower Jace 2` do Pyromancer poe 2 contadores (L8 -> L10)")
def _():
    b = raw_log()[5]
    check(b[84]["name"] == "Tam, the Possibility" and b[84]["toZone"] == "exile" and [raw_loy(b, 73), raw_loy(b, 85), raw_loy(b, 86)] == [8, 9, 10], "bruto: Tam exilada no 84; Jace 8 -> 9 -> 10")
    ondas = [i for i in range(47, 72) if b[i].get("counters", {}).get("Loyalty")]
    check(len(ondas) == 25 and max(ondas) == 71, "as 5 ondas de proliferate (5 planeswalkers x 5) terminam no evento 71")
    mexidas = [i for i in range(72, 87) if b[i].get("counters", {}).get("Loyalty")]
    check(mexidas == [72, 73, 74, 75, 76, 85, 86], "depois do 71 so' mudam lealdade: os 5 `-1` da Chandra (72-76) e o Jace (85, 86): %s" % mexidas)
    st = t6_ate_tam()
    old = T.chandra_zero_set
    T.chandra_zero_set = lambda s: T.pws(s)
    try:
        act(st, "Chandra, Legacy of Fire", "Chandra, Legacy of Fire", "0")
    finally:
        T.chandra_zero_set = old
    st.impulse = ["Oath of Teferi", "Way of the Pyromancer"]
    check(loy(st, "Jace Token") == 8)
    check(T.cast_card(st, "Way of the Pyromancer", zone="impulse") and loy(st, "Jace Token") == 10, "empower Jace 2: L8 -> L10 (o mesmo L10 final do log)")


@test("Manual #7 T6 (limite do Oath): com o Oath of Teferi cada planeswalker ativa 2 vezes por turno; o Jace ja' ativou 1 (`-3`), entao cabe mais UMA ativacao: se os 2 `+1` do log fossem ativacoes do `[+1]: Add {R}`, seriam 3 (acima do limite)")
def _():
    st = t6_ate_tam()
    jace = perm(st, "Jace Token")
    check(T.pw_acts_used(st, jace) == 1 and T.acts_allowed(st) == 1, "sem o Oath: 1 por turno (ja' usou)")
    st.battlefield.append(T.mk_perm(st, "Oath of Teferi"))
    check(T.acts_allowed(st) == 2 and T.pw_acts_used(st, jace) == 1 and T.pw_can_activate(st, jace), "com o Oath: 2 por turno, o Jace ainda pode 1")
    jace.acts += 1
    check(not T.pw_can_activate(st, jace), "uma 2a ativacao fecha o limite; uma 3a nao e' possivel")


@test("Manual #7 T6 (resposta 6): o Oath of Teferi exila a Tam (ETB) e ela volta no INICIO do proximo end step (objeto novo, desvirada) mesmo depois de ter sido virada pela propria ativacao")
def _():
    st = t6_ate_tam()
    tam = perm(st, "Tam, the Possibility")
    check(tam.tapped, "a Tam foi virada pela ativacao")
    T.exile_for_delayed_return(st, tam)
    check(perm(st, "Tam, the Possibility") is None and "Tam, the Possibility" in st.delayed_return, "exilada, volta no end step")
    T.end_step(st)
    tam2 = perm(st, "Tam, the Possibility")
    check(tam2 is not None and not tam2.tapped, "voltou desvirada no end step")


@test("Manual #7 T5 (resposta 8): 'Interaction simulator (On)': so' aparece UMA carta de oponente no log (Archivist of Oghma, None -> opponentsCards, T5 evento 30); o log nao registra o que foi anulado/mortalha (resposta: 'so' o archivist'); nenhuma busca na biblioteca dele")
def _():
    log = raw_log()
    opp = [(bi + 1, i, e["name"]) for bi, blk in enumerate(log) for i, e in enumerate(blk) if e["toZone"] == "opponentsCards" or e["zone"] == "opponentsCards"]
    check(opp == [(5, 30, "Archivist of Oghma")], "so' o Archivist: %s" % opp)
    cache = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scryfall-cache", "oracle-cache.json"), encoding="utf-8"))
    ora = cache["Archivist of Oghma"]["oracle_text"]
    check("Whenever an opponent searches their library, you gain 1 life and draw a card" in ora, "oraculo do cache: " + ora)
    compras = [sum(1 for e in blk if e["fromZone"] == "library" and e["toZone"] == "hand") for blk in log]
    check(compras == [8, 1, 1, 1, 1, 5], "compras por turno %s: T1 7+1, T2-T5 1 por turno, T6 = 1 + 3 (Tamiyo -7) + Chandra (Jace -3); nenhuma carta a mais de busca" % compras)
    saidas = [(bi + 1, i, e["name"]) for bi, blk in enumerate(log) for i, e in enumerate(blk) if e["fromZone"] == "library" and e["toZone"] not in ("hand",)]
    check([s[2] for s in saidas] == ["Oath of Teferi", "Wooded Foothills", "Verdant Catacombs", "The World Tree", "Way of the Pyromancer"] and all(s[0] == 6 and 77 <= s[1] <= 81 for s in saidas),
          "as unicas cartas que saem do grimorio sem ir pra mao sao os 5 exilios da Chandra: %s" % saidas)
