"""A/B pareado "Daydream no lugar da Teferi's Protection" no Hei Bai (2026-12-17, pedido do usuario: "E O QUE VC ACHA DE TROCAR TEFERI'S PROTECTION POR DAYDREAM?"). Evolucao do harness de 2026-12-16
(`../2026-12-16-substitutos-gc/orquestracao/ab_hei_bai.py`): mesma instrumentacao e mesmos 19 indicadores limitados; agora com as 14 chaves de motor (7 de 2026-12-16 + 7 novas de 2026-12-17) e o spec `teferis`.
Cada variante troca UMA carta da lista pela candidata NA MESMA POSICAO (`library_with_swap`), mesma semente nas duas pontas; a base e' a lista atual. Dois modos: `padrao` (goldfish) e `resiliencia` (3 oponentes
simulados). Nada e' trocado na lista real: e' medicao.

Uso:  python3 ab_hei_bai.py lista
      python3 ab_hei_bai.py run <N> <seed0> <modo|ambos> <conjunto_de_chaves> [spec ...]
      python3 ab_hei_bai.py instr <N>        (confere que a instrumentacao e' so' leitura: mesmo resultado com e sem o embrulho)
  conjunto_de_chaves: `depois` (as 14 chaves de motor ligadas = padrao do arquivo), `motor_1216` (so' as 7 de 2026-12-16 ligadas = comportamento do snapshot HEAD a44b5d9) ou uma das sensibilidades de CONJUNTOS_DE_CHAVES.
  spec: `base` | `teferis` (Teferi's Protection -> Daydream, os 3 controles de slot e as candidatas de 2026-12-16 re-medidas no motor corrigido) | `controles` (cada corte -> o blank do mesmo tipo/custo) | `matriz` (4 cortes x todas as candidatas e controles) | `par:<corte>:<candidata>` (slugs de `lista`) | `finalistas:<corte>:<cand1>,<cand2>,...`
Saida: `../dados/ab_hb_N<N>_s<seed0>_<modo>_<chaves>__<variante>.json.xz` (formato colunas-v1 do `abgen.py`, UMA variante por arquivo, todos os campos numericos de cada partida) e sinal
`../dados/.pronto_...` (arquivo de sinal, nunca `pgrep -f`). Retoma de onde parou (pula arquivo existente).

Instrumentacao (SO' LEITURA, conferida por `instr`): `play_turn` e' embrulhado para gravar no FIM de cada turno os indicadores LIMITADOS (0/1 ou com teto; a media sem teto e' dominada pelas partidas em loop, Regra do A/B):
  Shrines em campo (sh3_T5, sh4_T6, sh6_T7, sh6_T8 = Shrines >= limiar no fim do turno; 6 e' o limiar da Sanctum of All), fichas criadas (tok5_T6, tok10_T7, tok20_T8), compra extra (draw4_T6, draw9_T7, draw10_T8) e
  DANO DE MESA PESADO (tdw): "each opponent" conta N x NUM_OPPONENTS (Purphoros 2, Northern Air Temple e Sanctum of Stone Fangs = drain), alvo unico (Go-Shintai of Ancient Wars, Honden of Infinite Rage) conta N;
  tdw40_T6/T7/T8 e tdw120_T8 (40 = a vida de um oponente, 120 = a mesa de 3). Os limiares sairam de um PILOTO na lista atual com sementes 9.000.000..9.000.999 (fora das usadas aqui; ver `resumos/piloto_limiares.txt`):
  sao os quartis medianos/superiores da base, escolhidos ANTES de ver qualquer variante. O contador antigo `proxy_damage_total + proxy_drain_total` (que conta "each opponent" como 1) segue nos brutos, so' para comparar com os logs.
  Comandante em campo ate' T2..T6 vem do proprio `abgen.numericos` (`commander_cast_turn__ate_T*`)."""
import json, os, re, sys, time
if os.environ.get("PYTHONHASHSEED") != "0":      # reprodutibilidade entre processos (mesma convencao do `driver.py` das outras rodadas)
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable] + sys.argv)
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A
from multiprocessing import Pool

ARQ = os.path.abspath(os.path.join(AQUI, ".."))
DECK = os.path.abspath(os.path.join(ARQ, "..", ".."))
SIM = os.path.join(DECK, "heibai_goldfish_v1.py")
TURNS = 8
MODOS = ("padrao", "resiliencia")

CORTES = ["Aura Shards", "Displacer Kitten", "Seedborn Muse", "Teferi's Protection"]
BLANK_DO_CORTE = {"Aura Shards": "Control Blank Enchantment", "Displacer Kitten": "Control Blank Creature 4",
                  "Seedborn Muse": "Control Blank Creature 5", "Teferi's Protection": "Control Blank Instant"}
CANDIDATAS = ["Honden of Infinite Rage", "Honden of Cleansing Fire", "Honden of Night's Reach", "Go-Shintai of Boundless Vigor", "Sanctum of Tranquil Light", "Cloudshift", "Flicker of Fate",
              "Soulherder", "Eidolon of Blossoms", "Setessan Champion", "Jukai Naturalist", "Chromatic Lantern", "Fellwar Stone", "Rampant Growth", "Daydream"]
BLANKS = ["Control Blank Artifact", "Control Blank Enchantment", "Control Blank Creature 4", "Control Blank Creature 5", "Control Blank Instant", "Control Blank Sorcery"]
# Spec `teferis` (2026-12-17): a carta pedida (Daydream), os 2 controles de slot (instantanea sem texto = a Teferi's sem o texto; feitico sem texto = o Daydream sem o texto) e as candidatas de 2026-12-16 que
# ficaram no topo para este slot, RE-MEDIDAS no motor corrigido (o blink da Hei Bai muda o valor de toda carta de blink; a rodada anterior foi medida sem isso).
TEFERIS = ["Daydream", "Control Blank Sorcery", "Control Blank Instant", "Cloudshift", "Flicker of Fate", "Jukai Naturalist", "Fellwar Stone", "Rampant Growth", "Eidolon of Blossoms",
           "Sanctum of Tranquil Light", "Honden of Infinite Rage", "Setessan Champion", "Go-Shintai of Boundless Vigor"]

CHAVES_1216 = {"TOKEN_BLINK_FIX": True, "MUSE_UNTAP_WINDOWS": True, "MUSE_WINDOW_TIMING": "end", "PROTECTION_POLICY": "reserve",
               "CONSTELLATION_ALL_ENTRIES": True, "ENCH_REDUCTION_GENERIC_ONLY": True, "SHRINE_TOKEN_NOT_LEGENDARY": True,
               "TOKEN_CEASES_TO_EXIST": True}     # as 7 chaves de 2026-12-16 (padrao do snapshot a44b5d9)
NOVAS_ON = {"COMMANDER_ETB_ON_BLINK": True, "BLINK_NEW_OBJECT_SICK": True, "BLINK_PREFERS_COMMANDER": "safe", "BLINK_PASS2": True,
            "BLINK_TARGET_AT_CAST": True, "BLINK_X_NO_TOKENS": True, "REBOUND_TRIGGERS_KITTEN": True}
NOVAS_OFF = {"COMMANDER_ETB_ON_BLINK": False, "BLINK_NEW_OBJECT_SICK": False, "BLINK_PREFERS_COMMANDER": "off", "BLINK_PASS2": False,
             "BLINK_TARGET_AT_CAST": False, "BLINK_X_NO_TOKENS": False, "REBOUND_TRIGGERS_KITTEN": False}
CHAVES_DEPOIS = dict(CHAVES_1216, **NOVAS_ON)
CHAVES_ANTIGO = dict(CHAVES_1216, **NOVAS_OFF)    # = comportamento do snapshot HEAD (a44b5d9); nome `motor_1216` abaixo


def _com(base, **kw):
    d = dict(base)
    d.update(kw)
    return d


# Cada conjunto lista as chaves TODAS (o padrao do arquivo e' ligado: um dict que omite uma chave a herdaria ligada e a variante seria igual a `depois`; Regra #10, item 4).
CONJUNTOS_DE_CHAVES = {
    "depois": CHAVES_DEPOIS,
    "motor_1216": CHAVES_ANTIGO,                                   # as 7 novas desligadas == snapshot a44b5d9 (bit a bit, `driver.py bitid`)
    # --- sensibilidades das 7 chaves NOVAS, uma por vez DESLIGADA (as outras 13 ligadas)
    "sem_cmd_etb": _com(CHAVES_DEPOIS, COMMANDER_ETB_ON_BLINK=False),
    "sem_new_object_sick": _com(CHAVES_DEPOIS, BLINK_NEW_OBJECT_SICK=False),
    "sem_pass2": _com(CHAVES_DEPOIS, BLINK_PASS2=False),
    "sem_target_at_cast": _com(CHAVES_DEPOIS, BLINK_TARGET_AT_CAST=False),
    "sem_x_no_tokens": _com(CHAVES_DEPOIS, BLINK_X_NO_TOKENS=False),
    "sem_rebound_kitten": _com(CHAVES_DEPOIS, REBOUND_TRIGGERS_KITTEN=False),
    # --- politica de alvo do blink (ESCOLHA MINHA): "safe" e' o padrao; "always" = teto (exila antes de ativar); "off" = nunca mira a Hei Bai
    "blink_always": _com(CHAVES_DEPOIS, BLINK_PREFERS_COMMANDER="always"),
    "blink_off": _com(CHAVES_DEPOIS, BLINK_PREFERS_COMMANDER="off"),
    # --- politica de mana de protecao (ESCOLHA MINHA; mexe no valor da Teferi's Protection): as 4 do padrao com as 7 chaves novas ligadas
    "prot_off": _com(CHAVES_DEPOIS, PROTECTION_POLICY="off"),
    "prot_leftover": _com(CHAVES_DEPOIS, PROTECTION_POLICY="leftover"),
    "prot_free": _com(CHAVES_DEPOIS, PROTECTION_POLICY="free"),
    # --- as chaves de 2026-12-16 (mantidas para a regressao, nao para decisao)
    "sem_muse": _com(CHAVES_DEPOIS, MUSE_UNTAP_WINDOWS=False),
    "muse_inicio": _com(CHAVES_DEPOIS, MUSE_WINDOW_TIMING="start"),
}


def slug(nome):
    return re.sub(r"[^a-z0-9]+", "_", nome.lower()).strip("_")


NOME_DO_SLUG = {slug(n): n for n in CORTES + CANDIDATAS + BLANKS}


def var_id(corte, cand):
    return "base" if corte is None else f"{slug(corte)}__{slug(cand)}"


def expande(specs):
    """Lista de (corte, candidata) na ordem; (None, None) = base. Sempre comeca pela base."""
    out = [(None, None)]
    for s in specs:
        if s == "base":
            continue
        if s == "matriz":
            out += [(c, k) for c in CORTES for k in CANDIDATAS + BLANKS]
        elif s == "teferis":
            out += [("Teferi's Protection", k) for k in TEFERIS]
        elif s == "controles":
            out += [(c, BLANK_DO_CORTE[c]) for c in CORTES]
        elif s.startswith("par:"):
            _, c, k = s.split(":")
            out.append((NOME_DO_SLUG[c], NOME_DO_SLUG[k]))
        elif s.startswith("finalistas:"):
            _, c, ks = s.split(":")
            out += [(NOME_DO_SLUG[c], NOME_DO_SLUG[k]) for k in ks.split(",")]
        else:
            raise SystemExit(f"spec desconhecida: {s}")
    vistos, res = set(), []
    for x in out:
        if x not in vistos:
            vistos.add(x)
            res.append(x)
    return res


# (nome, grandeza, turno, limiar)
LIMIARES = [("sh3_T5", "sh", 5, 3), ("sh4_T6", "sh", 6, 4), ("sh6_T7", "sh", 7, 6), ("sh6_T8", "sh", 8, 6),
            ("tok5_T6", "tok", 6, 5), ("tok10_T7", "tok", 7, 10), ("tok20_T8", "tok", 8, 20),
            ("draw4_T6", "draw", 6, 4), ("draw9_T7", "draw", 7, 9), ("draw10_T8", "draw", 8, 10),
            ("tdw40_T6", "tdw", 6, 40), ("tdw40_T7", "tdw", 7, 40), ("tdw40_T8", "tdw", 8, 40), ("tdw120_T8", "tdw", 8, 120)]
LIMITADAS = [("shc_T6", "sh", 6, 12), ("shc_T8", "sh", 8, 12), ("tokc_T8", "tok", 8, 60), ("drawc_T8", "draw", 8, 30), ("tdwc_T8", "tdw", 8, 300)]
IGN = tuple(["td_w"] + [x[0] for x in LIMIARES] + [x[0] for x in LIMITADAS])


def instrumenta(m):
    opp = m.NUM_OPPONENTS
    orig_pd, orig_dr = m.proxy_damage, m.proxy_drain

    def pd(state, n):
        w = opp if sys._getframe(1).f_code.co_name == "creature_enters_hook" else 1     # Purphoros: "2 damage to EACH opponent"; os outros chamadores de proxy_damage sao alvo unico
        state.td_w = getattr(state, "td_w", 0) + n * w
        return orig_pd(state, n)

    def dr(state, n):
        state.td_w = getattr(state, "td_w", 0) + n * opp                                  # todo proxy_drain da lista e' "each opponent loses" (Northern Air Temple, Sanctum of Stone Fangs)
        return orig_dr(state, n)

    m.proxy_damage, m.proxy_drain = pd, dr
    orig = m.play_turn

    def play_turn(state, *a, **k):
        r = orig(state, *a, **k)
        t = state.turn
        val = {"sh": m.shrine_count(state), "tok": state.tokens_created_total, "draw": state.cards_drawn_extra, "tdw": getattr(state, "td_w", 0)}
        for nome, g, turno, lim in LIMIARES:
            if t == turno:
                setattr(state, nome, val[g] >= lim)
        for nome, g, turno, teto in LIMITADAS:
            if t == turno:
                setattr(state, nome, min(val[g], teto))
        return r

    m.play_turn = play_turn


def _job(args):
    nome, corte, cand, flags, modo, seeds, instr = args
    m = A.carrega(SIM, nome, DECK)
    for k, v in flags.items():
        if not hasattr(m, k):
            raise AttributeError(k)
        setattr(m, k, v)
    if instr:
        instrumenta(m)
    extra = ((corte, cand),) if corte else None
    out = []
    for sd in seeds:
        r = A.chama(m, modo, sd, TURNS, extra)
        out.append((A.impressao(r, IGN), A.numericos(r)))
    return out


def roda_variante(chaves, corte, cand, modo, N, seed0, proc=4, instr=True):
    flags = CONJUNTOS_DE_CHAVES[chaves]
    seeds = list(range(seed0, seed0 + N))
    k = max(1, len(seeds) // (proc * 4))
    blocos = [seeds[i:i + k] for i in range(0, len(seeds), k)]
    args = [(f"abhb_{slug(chaves)}_{var_id(corte, cand)}_{i}", corte, cand, flags, modo, b, instr) for i, b in enumerate(blocos)]
    with Pool(proc) as p:
        partes = p.map(_job, args)
    return [x for parte in partes for x in parte]


def caminho(N, seed0, modo, chaves, corte, cand):
    return os.path.join(ARQ, "dados", f"ab_hb_N{N}_s{seed0}_{modo}_{chaves}__{var_id(corte, cand)}")


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "lista":
        print("cortes:", {slug(c): c for c in CORTES})
        print("candidatas:", {slug(c): c for c in CANDIDATAS})
        print("blanks:", {slug(c): c for c in BLANKS})
        print("controle do corte:", {slug(c): slug(b) for c, b in BLANK_DO_CORTE.items()})
        print("conjuntos de chaves:")
        for k, v in CONJUNTOS_DE_CHAVES.items():
            print("  ", k, v)
        print("matriz:", len(expande(["matriz"])), "variantes (incl. base) por modo")
        return
    if len(sys.argv) > 1 and sys.argv[1] == "instr":
        N = int(sys.argv[2])
        for modo in MODOS:
            for corte, cand in ((None, None), ("Aura Shards", "Eidolon of Blossoms"), ("Seedborn Muse", "Honden of Infinite Rage"), ("Teferi's Protection", "Daydream"), ("Teferi's Protection", "Cloudshift")):
                a = [x[0] for x in roda_variante("depois", corte, cand, modo, N, 0, instr=False)]
                b = [x[0] for x in roda_variante("depois", corte, cand, modo, N, 0, instr=True)]
                print(f"instrumentacao so' leitura: {modo:11s} {var_id(corte, cand):45s} N={N}: {sum(x == y for x, y in zip(a, b))}/{N} identicas", flush=True)
        return
    assert sys.argv[1] == "run"
    N, seed0, modo, chaves = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]
    assert chaves in CONJUNTOS_DE_CHAVES, chaves
    pares = expande(sys.argv[6:])
    modos = MODOS if modo == "ambos" else (modo,)
    t0 = time.time()
    for md in modos:
        for corte, cand in pares:
            cam = caminho(N, seed0, md, chaves, corte, cand)
            if os.path.exists(cam + ".json.xz"):
                continue
            rs = roda_variante(chaves, corte, cand, md, N, seed0)
            A.salvar_raw(cam, {var_id(corte, cand): rs})
            open(os.path.join(ARQ, "dados", f".pronto_N{N}_s{seed0}_{md}_{chaves}__{var_id(corte, cand)}"), "w").write("ok\n")
            print(f"{time.time() - t0:7.0f}s  {md:11s} {chaves} {var_id(corte, cand)}", flush=True)
    open(os.path.join(ARQ, "dados", f".tudo_N{N}_s{seed0}_{modo}_{chaves}"), "w").write("ok\n")


if __name__ == "__main__":
    main()
