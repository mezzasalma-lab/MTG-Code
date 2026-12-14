"""Bit-identidade da politica do T1 (Regra 23 estendida; CLAUDE.md Regras #1 e #10), no desenho do Tam/Mothman/Orchard:
(1) com a chave T1_TAPPED_LAND_FIRST DESLIGADA o simulador vivo == o snapshot (`../codigo/`), impressao digital do resultado INTEIRO, N sementes x 2 modos;
(2) com a chave LIGADA e `T1_POLICY_DIAG` (so' conta), toda partida em que a politica NUNCA escolheu diferente do snapshot (`T1_POLICY_CHANGES_ANYWHERE` nao subiu, contando as copias de ensaio a seco) e'
    IDENTICA a do snapshot, EXCETO os contadores legados `ignora_se_ligada` (a politica nova conta `tapped_land_first_plays_total`/`..._skipped_...` em mais situacoes sem mudar a jogada);
(3) o diagnostico nao tem efeito: chave ligada com DIAG == chave ligada sem DIAG, partida a partida.
Uso: PYTHONHASHSEED=0 python3 bitident_t1.py N [semente0] [config.json]   (codigo de saida != 0 se algo diverge; confere que ha > 0 partidas em cada grupo)"""
import json, os, sys
aqui = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, aqui)
import abgen as A
ARQ = os.path.abspath(os.path.join(aqui, ".."))
DECK = os.path.abspath(os.path.join(ARQ, "..", ".."))
cfg = json.load(open(sys.argv[3] if len(sys.argv) > 3 else os.path.join(aqui, "config.json")))
A.IGNORA |= set(cfg.get("ignora_profundo", []))
N = int(sys.argv[1]); S0 = int(sys.argv[2]) if len(sys.argv) > 2 else 5_000_000
IGN = tuple(cfg["ignora_campos"]); IGN2 = IGN + tuple(cfg.get("ignora_se_ligada", [])); TURNS = cfg["turns"]; EXTRA = tuple(cfg["extra"]) if cfg.get("extra") is not None else None
ANTES = A.carrega(os.path.join(ARQ, cfg["snapshot"]), "t1_antes", DECK)
NOVO = A.carrega(os.path.join(DECK, cfg["sim"]), "t1_novo", DECK)
bad = off_ok = sem_troca = com_troca = diag_ok = 0
for modo in ("padrao", "resiliencia"):
    for i in range(N):
        sd = S0 + i
        a = A.impressao(A.chama(ANTES, modo, sd, TURNS, EXTRA), IGN)
        for k in cfg["flags_off"]:
            setattr(NOVO, k, False)
        b = A.impressao(A.chama(NOVO, modo, sd, TURNS, EXTRA), IGN)
        if a != b:
            bad += 1; print("DIVERGE (chave desligada)", sd, modo); continue
        off_ok += 1
        for k in cfg["flags_off"]:
            setattr(NOVO, k, True)
        NOVO.T1_POLICY_DIAG = False
        c0 = A.impressao(A.chama(NOVO, modo, sd, TURNS, EXTRA), IGN)
        NOVO.T1_POLICY_DIAG = True; NOVO.T1_POLICY_CHANGES_ANYWHERE = 0
        res = A.chama(NOVO, modo, sd, TURNS, EXTRA)
        c = A.impressao(res, IGN); troca = NOVO.T1_POLICY_CHANGES_ANYWHERE
        NOVO.T1_POLICY_DIAG = False
        if c != c0:
            bad += 1; print("DIVERGE (o diagnostico muda o jogo)", sd, modo); continue
        diag_ok += 1
        if troca:
            com_troca += 1
        else:
            a2 = A.impressao(A.chama(ANTES, modo, sd, TURNS, EXTRA), IGN2)
            c2 = A.impressao(res, IGN2)
            if a2 != c2:
                bad += 1; print("DIVERGE (chave ligada, sem troca de decisao)", sd, modo)
            else:
                sem_troca += 1
print(f"N = {N} x 2 modos (sementes {S0}..{S0 + N - 1}): chave DESLIGADA identica ao snapshot em {off_ok} partidas; diagnostico sem efeito em {diag_ok}; chave LIGADA: {sem_troca} sem troca de decisao e identicas "
      f"(ignorando {list(cfg.get('ignora_se_ligada', []))}), {com_troca} com troca (podem diferir); divergencias: {bad}")
assert off_ok > 0 and sem_troca > 0 and com_troca > 0 and diag_ok > 0, "grupo vazio: verificacao vacua"
sys.exit(1 if bad else 0)
