"""Bit-identidade da politica de terreno de T1-T2 do Tam (T1_TAPPED_LAND_FIRST + UNTAPPED_ENABLING_PICK + FETCH_TARGET_AS_LAND; CLAUDE.md Regras #1 e #10), no mesmo desenho de `2026-11-11-terreno-comandante/orquestracao/bitident_tam.py`:
(1) com as chaves novas DESLIGADAS o simulador vivo == o snapshot a62dc75 (`../codigo/`), impressao digital do resultado INTEIRO (so' os campos novos de `config.json::ignora_campos` ignorados), N sementes x 2 modos;
(2) com as chaves LIGADAS (`flags_depois`), toda partida em que a escolha do terreno NUNCA diferiu da de a62dc75 em estado nenhum (`LAND_POLICY_CHANGES_ANYWHERE == 0`: inclui copias de ensaio a seco que rodem `play_land_phase`) e' IDENTICA a do a62dc75; so' as que diferem podem divergir.
Uso: PYTHONHASHSEED=0 python3 bitident_tam.py N [semente0] [config.json]   (codigo de saida != 0 se algo diverge; confere que ha > 0 partidas em cada grupo)"""
import json, os, sys
aqui = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, aqui)
import abgen as A
ARQ = os.path.abspath(os.path.join(aqui, ".."))
DECK = os.path.abspath(os.path.join(ARQ, "..", ".."))
cfg = json.load(open(sys.argv[3] if len(sys.argv) > 3 else os.path.join(aqui, "config.json")))
N = int(sys.argv[1]); S0 = int(sys.argv[2]) if len(sys.argv) > 2 else 5_000_000
IGN = tuple(cfg["ignora_campos"]); TURNS = cfg["turns"]
IGN_ON = IGN + tuple(cfg.get("ignora_campos_on_extra", []))   # grupo "chaves ligadas, sem troca": alem dos campos novos, os 2 contadores LEGADOS de politica (tapped_land_first_plays / tapped_land_skipped_for_play) e o dicionario `m` que os contem; a mesma jogada pode ser contada em um ou no outro conforme a regra nova (achado do piloto: semente 5000055, mesmo terreno jogado, contadores trocados). Os demais `m_*` seguem comparados
OFF = cfg["flags_off"]; ON = cfg["flags_depois"]
ANTES = A.carrega(os.path.join(ARQ, cfg["snapshot"]), "tam_antes", DECK)
NOVO = A.carrega(os.path.join(DECK, cfg["sim"]), "tam_novo", DECK)
bad = off_ok = disparou = igual_sem_disparo = difere = 0
for modo in ("padrao", "resiliencia"):
    for i in range(N):
        sd = S0 + i
        ra = A.chama(ANTES, modo, sd, TURNS)
        a = A.impressao(ra, IGN)
        a_on = A.impressao(ra, IGN_ON)
        for k, v in OFF.items():
            setattr(NOVO, k, v)
        b = A.impressao(A.chama(NOVO, modo, sd, TURNS), IGN)
        if a != b:
            bad += 1; print("DIVERGE (chaves desligadas)", sd, modo); continue
        off_ok += 1
        for k, v in ON.items():
            setattr(NOVO, k, v)
        NOVO.LAND_POLICY_CHANGES_ANYWHERE = 0
        c = A.impressao(A.chama(NOVO, modo, sd, TURNS), IGN_ON)
        if NOVO.LAND_POLICY_CHANGES_ANYWHERE > 0:
            disparou += 1
            difere += int(a_on != c)               # controle positivo: das partidas com troca, quantas de fato mudam o resultado
        elif a_on != c:
            bad += 1; print("DIVERGE (chaves ligadas, sem troca)", sd, modo)
        else:
            igual_sem_disparo += 1
print(f"N = {N} x 2 modos (sementes {S0}..{S0 + N - 1}): chaves DESLIGADAS identicas ao a62dc75 em {off_ok} partidas; chaves LIGADAS: {igual_sem_disparo} sem troca e identicas, {disparou} com troca (podem diferir; {difere} diferem de fato); divergencias: {bad}")
assert off_ok > 0 and igual_sem_disparo > 0 and disparou > 0 and difere > 0, "grupo vazio: verificacao vacua"
sys.exit(1 if bad else 0)
