"""Roda SO' os testes dirigidos da politica de terreno T1-T2 (`testes/t_terreno_t1.py`) e imprime UMA linha por teste (OK ou FALHOU + nome), mais a contagem.
Existe porque a contagem sozinha de `rodar_testes.py` nao pega a troca de um teste que falha por um que passa (achado da revisao de 2026-10-29). Esta saida (`resumos/testes_terreno_t1_lista.txt`) muda se um teste for trocado, renomeado ou passar a falhar.
Uso (de qualquer pasta): PYTHONHASHSEED=0 python3 -I lista_testes_terreno_t1.py"""
import os, sys, importlib
AQUI = os.path.dirname(os.path.abspath(__file__))
TESTES = os.path.abspath(os.path.join(AQUI, "..", "..", "..", "testes"))
sys.path.insert(0, TESTES)
import harness
antes = len(harness.TESTS)
importlib.import_module("t_terreno_t1")
novos = harness.TESTS[antes:]
ok = bad = 0
for nome, fn in novos:
    try:
        fn()
        ok += 1
        print("OK     " + nome)
    except Exception as e:                                   # Fail ou qualquer excecao
        bad += 1
        print("FALHOU " + nome + " -> " + str(e)[:200])
print(f"{ok} passaram, {bad} falharam, {ok + bad} testes da politica de terreno T1-T2")
sys.exit(1 if bad or ok == 0 else 0)                          # ok == 0 seria vacuo
