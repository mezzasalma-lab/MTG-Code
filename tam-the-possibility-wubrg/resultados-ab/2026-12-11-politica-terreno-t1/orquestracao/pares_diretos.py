"""Comparacoes DIRETAS entre variantes do A/B principal (nao contra o `antes`): responde "o que cada chave/decisao acrescenta, sozinha, sobre a politica `depois`".
Funcao so' dos brutos arquivados (dados/raw_ab_*.json.xz); mesma tabela pareada (diferenca de medias com IC95%) do `driver.py sum`.
Pares (base -> variante):
  sem_fetch        -> depois            : o que a extensao `FETCH_TARGET_AS_LAND` acrescenta ao lote 1;
  so_T1            -> depois            : o que o `UNTAPPED_ENABLING_PICK` acrescenta quando a regra do T1 ja' esta ligada (o custo/beneficio a confirmar com o usuario);
  so_T2            -> depois            : o que a regra do T1 acrescenta quando a escolha-que-libera ja' esta ligada;
  T1_sem_geradores -> depois            : o efeito de contar os geradores de mana como "magia importante" do T1 (decisao MINHA);
  so_T2            -> T1_todos_1drops   : qualquer 1-drop como importante, sobre a escolha-que-libera sozinha.
Uso:  python3 -I pares_diretos.py      (de qualquer pasta)"""
import os, sys, glob, json
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A

DEST = ["commander_cast_turn__ate_T2", "commander_cast_turn__ate_T3", "commander_cast_turn__ate_T4", "mana_T3", "hand_T3", "pws_T3", "pws_T4", "pws_T6", "first_pw_by_T4", "cleared_T8", "cleared_T10"]
PARES = [("sem_fetch", "depois"), ("so_T1", "depois"), ("so_T2", "depois"), ("T1_sem_geradores", "depois"), ("so_T2", "T1_todos_1drops")]
n_pares = 0
for arq in sorted(glob.glob(os.path.join(AQUI, "..", "dados", "raw_ab_*.json.xz"))):
    base = arq[:-len(".json.xz")]
    res = A.carregar_raw(base)
    print(f"== {os.path.basename(base)}  (N={len(res['antes'])})")
    for a, b in PARES:
        if a not in res or b not in res:
            print(f"   (par {a} -> {b}: variante ausente neste lote)")
            continue
        iguais = sum(1 for x, y in zip(res[a], res[b]) if x[0] == y[0])
        print(f"   partidas identicas entre {a} e {b}: {iguais} de {len(res[a])}")
        print(A.tabela_pareada(res[a], res[b], DEST, rotulo=f"[{b} - {a}]", limite=0))
        n_pares += 1
    print()
print("pares comparados:", n_pares)
sys.exit(0 if n_pares > 0 else 1)
