"""Prepara a pasta de resultados da politica do T1 de UM deck, ANTES de aplicar o patch (o snapshot e' o simulador como esta' no commit `HEAD`).
Uso (da raiz do repositorio): python3 -I terreno-t1-todos-os-simuladores-2026-12-14/orquestracao/prepara_deck_t1.py <deck-dir> <sim.py> <turns> [extra_json]
Cria `<deck>/resultados-ab/2026-12-14-politica-terreno-t1/{codigo,dados,resumos,testes,orquestracao}`, o snapshot `codigo/<sim>_ANTES_<hash>.py` (de `git show HEAD:`; recusa se o arquivo tem alteracao nao commitada),
copia os scripts genericos e escreve `orquestracao/config.json` (os campos de destaque sao os que o simulador de fato devolve)."""
import json, os, shutil, subprocess, sys
deck, sim, turns = sys.argv[1], sys.argv[2], int(sys.argv[3])
extra = json.loads(sys.argv[4]) if len(sys.argv) > 4 else None
R = os.getcwd()
CROSS = os.path.join(R, "terreno-t1-todos-os-simuladores-2026-12-14", "orquestracao")
HB = os.path.join(R, "hei-bai-wurbg", "resultados-ab", "2026-12-14-politica-terreno-t1", "orquestracao")
D = os.path.join(R, deck, "resultados-ab", "2026-12-14-politica-terreno-t1")
rel = f"{deck}/{sim}"
st = subprocess.run(["git", "status", "--porcelain", "--", rel], capture_output=True, text=True, cwd=R).stdout.strip()
assert not st, f"{rel} tem alteracao nao commitada: {st}"
h = subprocess.run(["git", "log", "-1", "--format=%h", "--", rel], capture_output=True, text=True, cwd=R).stdout.strip()
assert h, "sem commit"
for sub in ("codigo", "dados", "resumos", "testes", "orquestracao"):
    os.makedirs(os.path.join(D, sub), exist_ok=True)
stem = sim[:-3]
snap = f"codigo/{stem}_ANTES_{h}.py"
open(os.path.join(D, snap), "wb").write(subprocess.run(["git", "show", f"HEAD:{rel}"], capture_output=True, cwd=R, check=True).stdout)
for f in ("abgen.py", "driver.py"):
    shutil.copy(os.path.join(HB, f), os.path.join(D, "orquestracao", f))
shutil.copy(os.path.join(CROSS, "bitident_t1.py"), os.path.join(D, "orquestracao", "bitident_t1.py"))
shutil.copy(os.path.join(CROSS, "rodar_tudo_t1.sh"), os.path.join(D, "orquestracao", "rodar_tudo.sh"))
shutil.copy(os.path.join(CROSS, "verificar_reproducao_t1.sh"), os.path.join(D, "orquestracao", "verificar_reproducao.sh"))
shutil.copy(os.path.join(CROSS, "descomprimir_t1.sh"), os.path.join(D, "descomprimir.sh"))
# campos de destaque: os que o simulador (snapshot) devolve
sys.path.insert(0, os.path.join(D, "orquestracao"))
import abgen as A
m = A.carrega(os.path.join(D, snap), "snap_prep", os.path.join(R, deck))
campos = set(A.numericos(A.chama(m, "padrao", 1_000_001, turns, tuple(extra) if extra else None)))
quer = [f"commander_cast_turn__ate_T{k}" for k in (2, 3, 4, 5, 6)] + ["commander_cast_turn__nunca"]
alt = [c for c in campos if c.startswith(("commander_cast_turn__", "bridge_cast_turn__", "ulalek_cast_turn__"))]
dest = [c for c in quer if c in campos] or sorted(alt)
dest += [c for c in ("tapped_land_first_plays_total", "tapped_land_skipped_for_play_total", "lands_played_total", "ramp_pieces_cast", "len_battlefield", "len_hand") if c in campos]
assert any("cast_turn" in c for c in dest), f"o simulador nao devolve indicador de turno do comandante: {sorted(campos)}"
cfg = {
    "flags_off": {"T1_TAPPED_LAND_FIRST": False},
    "flags_depois": {"T1_TAPPED_LAND_FIRST": True, "T1_MANA_GENERATORS_IMPORTANT": True, "T1_ALL_ONE_DROPS_IMPORTANT": False},
    "ignora_campos": [],
    "ignora_se_ligada": [c for c in ("tapped_land_first_plays_total", "tapped_land_skipped_for_play_total") if c in campos],
    "sensibilidade": {
        "T1_sem_geradores": {"T1_TAPPED_LAND_FIRST": True, "T1_MANA_GENERATORS_IMPORTANT": False, "T1_ALL_ONE_DROPS_IMPORTANT": False},
        "T1_todos_1drops": {"T1_TAPPED_LAND_FIRST": True, "T1_MANA_GENERATORS_IMPORTANT": True, "T1_ALL_ONE_DROPS_IMPORTANT": True},
    },
    "turns": turns, "extra": extra, "destaque": dest, "deck": deck, "sim": sim, "snapshot": snap,
}
json.dump(cfg, open(os.path.join(D, "orquestracao", "config.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(deck, "snapshot", snap, "| destaque", dest)
