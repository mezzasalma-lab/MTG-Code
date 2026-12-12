"""A/B SUPLEMENTAR da politica de terreno T1-T2 do Tam: o desenvolvimento ate o T2-T6 (geradores de mana em campo, magias conjuradas, mana gasto, permanentes nao-terreno).
Existe porque o `antes` do A/B principal e' o SNAPSHOT a62dc75, que NAO tem as metricas novas (`gens_T*`, `spells_T*`, `spent_T*`, `perms_T*`, `tam_cast_by_T2`): `tabela_pareada` as omite (interseccao de campos). Aqui o
baseline e' o arquivo VIVO com as duas chaves DESLIGADAS (`chaves_off`), que a bit-identidade (resumos/bitident_20000.txt) prova ser identico ao a62dc75 partida a partida e que carrega as metricas novas.
Variantes: chaves_off | depois (as tres ligadas) | sem_fetch (so' FETCH_TARGET_AS_LAND desligada = o lote 1) | so_T1 (so' T1_TAPPED_LAND_FIRST) | so_T2 (so' UNTAPPED_ENABLING_PICK) | T1_sem_geradores (geradores NAO sao "importantes" no T1).
Uso:  python3 ab_t2.py run   -> roda e grava dados/raw_t2_{N}{,_resiliencia}.json.xz e resumos/ab_t2_{N}{,_resiliencia}.txt   (N=10000 padrao, sementes 3_000_000+i; N=10000 resiliencia)
      python3 ab_t2.py sum   -> refaz as tabelas SO' dos brutos arquivados (e' o que `verificar_reproducao.sh` compara por cmp)"""
import json, os, sys
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable] + sys.argv)
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A
cfg = json.load(open(os.path.join(AQUI, "config.json")))
ARQ = os.path.abspath(os.path.join(AQUI, ".."))
OUTDIR = os.path.abspath(os.environ.get("DRIVER_OUT") or ARQ)
DECK = os.path.abspath(os.path.join(ARQ, "..", ".."))
SIM = os.path.join(DECK, cfg["sim"])
TURNS = cfg.get("turns", 8)
EXTRA = tuple(cfg["extra"]) if cfg.get("extra") is not None else None
IGNORA = tuple(cfg.get("ignora_campos", []))
MODOS = ("padrao", "resiliencia")
N, SEED0 = 10000, 3_000_000
TODAS = {"T1_TAPPED_LAND_FIRST", "UNTAPPED_ENABLING_PICK", "FETCH_TARGET_AS_LAND", "T1_MANA_GENERATORS_IMPORTANT", "T1_ALL_ONE_DROPS_IMPORTANT"}
VARIANTES = {
    "chaves_off":       dict(T1_TAPPED_LAND_FIRST=False, UNTAPPED_ENABLING_PICK=False, FETCH_TARGET_AS_LAND=False, T1_MANA_GENERATORS_IMPORTANT=True, T1_ALL_ONE_DROPS_IMPORTANT=False),
    "depois":           dict(T1_TAPPED_LAND_FIRST=True,  UNTAPPED_ENABLING_PICK=True,  FETCH_TARGET_AS_LAND=True,  T1_MANA_GENERATORS_IMPORTANT=True, T1_ALL_ONE_DROPS_IMPORTANT=False),
    "sem_fetch":        dict(T1_TAPPED_LAND_FIRST=True,  UNTAPPED_ENABLING_PICK=True,  FETCH_TARGET_AS_LAND=False, T1_MANA_GENERATORS_IMPORTANT=True, T1_ALL_ONE_DROPS_IMPORTANT=False),
    "so_T1":            dict(T1_TAPPED_LAND_FIRST=True,  UNTAPPED_ENABLING_PICK=False, FETCH_TARGET_AS_LAND=True,  T1_MANA_GENERATORS_IMPORTANT=True, T1_ALL_ONE_DROPS_IMPORTANT=False),
    "so_T2":            dict(T1_TAPPED_LAND_FIRST=False, UNTAPPED_ENABLING_PICK=True,  FETCH_TARGET_AS_LAND=True,  T1_MANA_GENERATORS_IMPORTANT=True, T1_ALL_ONE_DROPS_IMPORTANT=False),
    "T1_sem_geradores": dict(T1_TAPPED_LAND_FIRST=True,  UNTAPPED_ENABLING_PICK=True,  FETCH_TARGET_AS_LAND=True,  T1_MANA_GENERATORS_IMPORTANT=False, T1_ALL_ONE_DROPS_IMPORTANT=False),
}
assert all(set(v) == TODAS for v in VARIANTES.values())
DEST = ["tam_cast_by_T2", "commander_cast_turn__ate_T2", "tam_cast_by_T3", "tam_cast_by_T4",
        "gens_T2", "gens_T3", "gens_T4", "spells_T2", "spells_T3", "spells_T4", "spent_T2", "spent_T3", "spent_T4", "perms_T2", "perms_T3", "perms_T4",
        "mana_T3", "mana_T4", "pws_T3", "pws_T4", "hand_T3", "cleared_T8", "cleared_T10"]


def tabelas(res, modo):
    sufixo = "" if modo == "padrao" else "_resiliencia"
    partes = [f"LOTE SUPLEMENTAR N={N} sementes {SEED0}..{SEED0 + N - 1}, {TURNS} turnos, modo {modo}; baseline = arquivo vivo com as chaves desligadas (== a62dc75, bit-identidade)"]
    for nome in res:
        if nome == "chaves_off":
            continue
        partes.append(A.tabela_pareada(res["chaves_off"], res[nome], DEST, rotulo=f"[{nome} - chaves_off]", limite=6))
    return sufixo, "\n\n".join(partes)


def grava(nome, txt):
    os.makedirs(os.path.join(OUTDIR, "resumos"), exist_ok=True)
    open(os.path.join(OUTDIR, "resumos", nome), "w").write(txt if txt.endswith("\n") else txt + "\n")
    print(txt)


if __name__ == "__main__":
    etapa = sys.argv[1] if len(sys.argv) > 1 else "run"
    os.makedirs(os.path.join(OUTDIR, "dados"), exist_ok=True)
    for modo in MODOS:
        suf = "" if modo == "padrao" else "_resiliencia"
        base = os.path.join(OUTDIR if etapa == "run" else ARQ, "dados", f"raw_t2_{N}{suf}")
        if etapa == "run":
            seeds = range(SEED0, SEED0 + N)
            res = {nome: A.serie_paralela(SIM, f"t2_{nome}_{modo}", DECK, fl, modo, seeds, TURNS, EXTRA, IGNORA) for nome, fl in VARIANTES.items()}
            A.salvar_raw(base, res)
        else:
            res = A.carregar_raw(base)
        sufixo, txt = tabelas(res, modo)
        grava(f"ab_t2_{N}{sufixo}.txt", txt)
