"""Testes dirigidos da politica do T1 (Regra 23 estendida a este simulador em 2026-12-14; CLAUDE.md Regras #1 e #10) no Ulalek (`ulalek_goldfish_v1.py`).
Cada caso monta uma mao minima, poe `state.turn` no turno testado e chama `play_land` de verdade (nao a funcao de politica isolada). Cada caso roda COM a chave e SEM a chave
(controle de corte: a chave desligada tem de dar a jogada antiga). Saida: uma linha por teste, `OK`/`FALHA`; codigo de saida != 0 se algum falha.
Neste simulador o modelo de mana e' AGREGADO (sem pips; `battlefield` e' uma lista de nomes) e o unico terreno que entra virado e' a Ruins of Oran-Rief (`tapped_phantom_mana_this_turn`); nao ha' fetch
na lista. O mana medido pelo ensaio a seco e' `total_mana(sim)` depois do `play_land` forcado (Ruins = 0).
Uso: python3 -I testes_dirigidos.py   (de qualquer pasta)"""
import importlib.util, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
os.chdir(DECK)


def carrega(arq, nome):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(DECK, arq))
    m = importlib.util.module_from_spec(spec); sys.modules[nome] = m; spec.loader.exec_module(m)
    return m


M = carrega("ulalek_goldfish_v1.py", "ul_t1")
falhas = []; n_ok = 0
CHAVES = ("T1_TAPPED_LAND_FIRST", "T1_MANA_GENERATORS_IMPORTANT", "T1_ALL_ONE_DROPS_IMPORTANT", "T1_IMPORTANT_SPELLS")


def joga(hand, chave=True, turn=1, **flags):
    saved = {k: getattr(M, k) for k in CHAVES}
    M.T1_TAPPED_LAND_FIRST = chave
    for k, v in flags.items():
        setattr(M, k, v)
    try:
        s = M.GameState(hand=list(hand), library=[], mulligans=0)
        s.turn = turn
        M.play_land(s)
        return list(s.battlefield), s
    finally:
        for k, v in saved.items():
            setattr(M, k, v)


def confere(rot, obtido, esperado):
    global n_ok
    ok = obtido == esperado
    n_ok += ok
    if not ok:
        falhas.append(rot)
    print(f"{'OK    ' if ok else 'FALHA '} {rot} -> {obtido} (esperado {esperado})")


# 0) precondicoes
MAP = "Expedition Map"            # MV 1, {1}: nao e' gerador de mana e nao e' nome dado pelo usuario: 1-drop NAO importante
assert all(n in M.CARD_DB for n in ("Ruins of Oran-Rief", "Wastes", "Plateau", "Ancient Tomb", "Command Tower", MAP, "Sol Ring")) and "Sol Ring" in M.T1_MANA_GENERATORS
assert M.T1_TAPPED_LAND_FIRST is True, "a chave tem de vir ligada por padrao"
assert "Esper Sentinel" not in set(M.BASE_LIBRARY) and "Authority of the Consuls" not in set(M.BASE_LIBRARY), "os dois nomes do usuario nao estao na lista deste deck"

# A) terreno que entra virado (Ruins of Oran-Rief) x desvirado
confere("A1 [Wastes, Ruins of Oran-Rief, Expedition Map] chave LIGADA: 1-drop NAO importante, joga a Ruins (entra virada)", joga(["Wastes", "Ruins of Oran-Rief", MAP])[0], ["Ruins of Oran-Rief"])
confere("A1c mesma mao, chave DESLIGADA (controle de corte): a regra antiga joga o Wastes (libera MV 1)", joga(["Wastes", "Ruins of Oran-Rief", MAP], chave=False)[0], ["Wastes"])
confere("A1d mesma mao, T1_ALL_ONE_DROPS_IMPORTANT=True (sensibilidade): volta a jogar o Wastes = a regra antiga", joga(["Wastes", "Ruins of Oran-Rief", MAP], T1_ALL_ONE_DROPS_IMPORTANT=True)[0], ["Wastes"])
confere("A2 [Ruins of Oran-Rief, Wastes, Sol Ring]: gerador de mana e' importante, joga o Wastes", joga(["Ruins of Oran-Rief", "Wastes", "Sol Ring"])[0], ["Wastes"])
confere("A2c mesma mao, T1_MANA_GENERATORS_IMPORTANT=False (minha decisao desligada): joga a Ruins", joga(["Ruins of Oran-Rief", "Wastes", "Sol Ring"], T1_MANA_GENERATORS_IMPORTANT=False)[0], ["Ruins of Oran-Rief"])
confere("A3 [Ruins of Oran-Rief, Wastes] sem magia nenhuma: joga a Ruins", joga(["Ruins of Oran-Rief", "Wastes"])[0], ["Ruins of Oran-Rief"])
confere("A4 so' terrenos desvirados [Wastes, Plateau, Expedition Map]: o mesmo com e sem a chave", joga(["Wastes", "Plateau", MAP])[0] == joga(["Wastes", "Plateau", MAP], chave=False)[0], True)
confere("A5 [Wastes, Ruins of Oran-Rief, Expedition Map], T1_IMPORTANT_SPELLS={Expedition Map} (so' o MECANISMO do nome dado pelo usuario: Esper Sentinel/Authority nao estao na lista): joga o Wastes", joga(["Wastes", "Ruins of Oran-Rief", MAP], T1_IMPORTANT_SPELLS=frozenset({MAP}))[0], ["Wastes"])
confere("A5c mesma mao, T1_IMPORTANT_SPELLS padrao (controle de corte): joga a Ruins", joga(["Wastes", "Ruins of Oran-Rief", MAP])[0], ["Ruins of Oran-Rief"])
confere("A6 [Ancient Tomb, Ruins of Oran-Rief, Expedition Map]: Ancient Tomb (mana 2) tambem e' 'da' mana': 1-drop nao importante, joga a Ruins", joga(["Ancient Tomb", "Ruins of Oran-Rief", MAP])[0], ["Ruins of Oran-Rief"])
confere("A6c mesma mao, chave DESLIGADA: joga o Ancient Tomb", joga(["Ancient Tomb", "Ruins of Oran-Rief", MAP], chave=False)[0], ["Ancient Tomb"])
confere("A7 a Ruins marca o mana fantasma: depois de jogada no T1, `tapped_phantom_mana_this_turn` = 1 e `total_mana` = 0", (lambda s: (s.tapped_phantom_mana_this_turn, M.total_mana(s)))(joga(["Wastes", "Ruins of Oran-Rief", MAP])[1]), (1, 0))

# B) a lista nao tem fetch (terreno que se sacrifica SEM custo de mana para buscar terreno): nenhum ramo de fetch a testar (conferido pelo oraculo no `scryfall-cache`)
import json, re
cache = json.load(open(os.path.join(DECK, "..", "scryfall-cache", "oracle-cache.json"), encoding="utf-8"))
FETCH_RE = re.compile(r"(^|\n)(\{T\}, )?(Pay 1 life, )?Sacrifice (this land|~): Search your library", re.I)
fetches = [n for n in M.LAND_NAMES if FETCH_RE.search(cache.get(n, {}).get("oracle_text") or "")]
confere("B1 nenhum terreno da lista e' fetch (`Sacrifice ...: Search your library` sem custo de mana): a classificacao por mana medido nao tem caso a mais", fetches, [])
confere("B2 controle positivo da expressao: a Wooded Foothills (fetch real) casa", bool(FETCH_RE.search(cache["Wooded Foothills"]["oracle_text"])), True)
confere("B3 Urza's Cave ({3}, {T}, Sacrifice: busca terreno virado) NAO e' fetch de T1 (custa {3}) e nao casa; mesma excecao em Sanctum of Ugin", (bool(FETCH_RE.search(cache["Urza's Cave"]["oracle_text"])), bool(FETCH_RE.search(cache["Sanctum of Ugin"]["oracle_text"]))), (False, False))

# C) T2 nao muda
for hand in (["Wastes", "Ruins of Oran-Rief", MAP], ["Ruins of Oran-Rief", "Wastes", "Sol Ring"]):
    confere(f"C T2 {hand}: o T2 e' o mesmo com e sem a chave", joga(hand, turn=2)[0] == joga(hand, chave=False, turn=2)[0], True)

# D) diagnostico
M.T1_POLICY_DIAG = True; M.T1_POLICY_CHANGES_ANYWHERE = 0
confere("D1 DIAG ligado: a jogada e' a mesma (Ruins)", joga(["Wastes", "Ruins of Oran-Rief", MAP])[0], ["Ruins of Oran-Rief"])
confere("D2 DIAG: a escolha diferiu da antiga (A1) e foi contada", M.T1_POLICY_CHANGES_ANYWHERE, 1)
M.T1_POLICY_CHANGES_ANYWHERE = 0
joga(["Ruins of Oran-Rief", "Wastes", "Sol Ring"])
confere("D3 DIAG: A2 (igual a antiga) nao e' contada", M.T1_POLICY_CHANGES_ANYWHERE, 0)
M.T1_POLICY_DIAG = False

# E) o mana medido pelo ensaio: `total_mana(sim)` depois do `play_land` forcado; no T1 e' 0 antes do terreno
s = M.GameState(hand=["Wastes", "Ruins of Oran-Rief", "Ancient Tomb", "Command Tower", MAP], library=[], mulligans=0); s.turn = 1
confere("E1 T1, antes de jogar o terreno: total_mana == 0", M.total_mana(s), 0)
medidos = {n: M._tl_dry_run(s, n)[1] for n in ("Wastes", "Ruins of Oran-Rief", "Ancient Tomb", "Command Tower")}
confere("E2 o ensaio mede: Wastes 1, Ruins 0, Ancient Tomb 2, Command Tower 1", medidos, {"Wastes": 1, "Ruins of Oran-Rief": 0, "Ancient Tomb": 2, "Command Tower": 1})
confere("E3 o ensaio nao muta o estado real (mao, campo e fantasma intactos)", (list(s.hand), list(s.battlefield), s.tapped_phantom_mana_this_turn, s.lands_played_this_turn), (["Wastes", "Ruins of Oran-Rief", "Ancient Tomb", "Command Tower", MAP], [], 0, 0))

print(f"\n{n_ok} testes OK, {len(falhas)} falhas")
for f in falhas:
    print("  FALHA:", f)
sys.exit(1 if falhas else 0)
