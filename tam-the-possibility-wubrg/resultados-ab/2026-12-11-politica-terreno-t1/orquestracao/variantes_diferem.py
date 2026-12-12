"""Regra #10, item 4: variante de A/B que nao difere das outras e' vacua. Para cada bruto arquivado (dados/raw_ab_*.json.xz), imprime a fracao de partidas
com impressao digital IDENTICA entre cada par de variantes (antes, depois e as 4 de sensibilidade). Funcao so' do bruto arquivado.
Uso:  python3 -I variantes_diferem.py            (de qualquer pasta; le ../dados/raw_ab_*.json.xz)
Sai com codigo != 0 se alguma variante for 100% identica a outra (verificacao vacua), EXCETO o par declarado em EQUIVALENTES_DECLARADAS, ou se algum par tiver 0 partidas comparadas.

EQUIVALENTES_DECLARADAS: `T1_todos_1drops` (T1_TAPPED_LAND_FIRST ligada, T1_ALL_ONE_DROPS_IMPORTANT ligada = "qualquer magia conjuravel no T1 e' importante") era IGUAL, POR CONSTRUCAO, a `so_T2` (so' UNTAPPED_ENABLING_PICK)
**no LOTE 1** (sem `FETCH_TARGET_AS_LAND`): com qualquer magia importante, a regra do T1 escolhe o terreno desvirado que libera magia, que e' exatamente o que a escolha-que-libera faz. Foi achada como variante vacua so' DEPOIS
de rodar (2.000: 100,00% identicas) e ficou declarada em vez de apagada. **No LOTE 2 o par DEIXA de ser identico** (a regra do T1 passa a tratar a fetch cujo alvo entra virado como terreno virado; a escolha-que-libera so'
a protege quando ela libera magia): a declaracao abaixo continua so' porque o mesmo arquivo verifica os brutos do lote 1 (`dados/lote1_sem_fetch/`) e a saida arquivada dele tem a marca "<IGUAL, declarada>".
O par que mede de verdade "geradores importantes ou nao" e' depois x T1_sem_geradores; "Oath of Nissa conta?" e' depois x so_T2 / T1_todos_1drops."""
import os, sys, glob
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import abgen as A

EQUIVALENTES_DECLARADAS = {frozenset(("so_T2", "T1_todos_1drops"))}
ruim = 0
declaradas = 0
for arq in sorted(glob.glob(os.path.join(AQUI, "..", "dados", "raw_ab_*.json.xz"))):
    base = arq[:-len(".json.xz")]
    res = A.carregar_raw(base)
    nomes = list(res)
    n = len(res[nomes[0]])
    print(f"== {os.path.basename(base)}  (N={n}; variantes: {', '.join(nomes)})")
    print("   fracao de partidas com resultado IDENTICO entre o par (impressao digital de abgen.impressao):")
    print("   %-18s" % "" + "".join("%-18s" % x for x in nomes))
    for a in nomes:
        linha = "   %-18s" % a
        for b in nomes:
            if len(res[a]) != len(res[b]) or n == 0:
                print("   ERRO: tamanhos diferentes ou vazio")
                ruim += 1
                continue
            iguais = sum(1 for x, y in zip(res[a], res[b]) if x[0] == y[0])
            linha += "%-18s" % f"{100 * iguais / n:6.2f}%"
            if a != b and iguais == n:
                if frozenset((a, b)) in EQUIVALENTES_DECLARADAS:
                    declaradas += 1
                    linha += "<IGUAL, declarada>"
                else:
                    ruim += 1
                    linha += "<VACUA>"
        print(linha)
    print()
print("RESULTADO:", (f"OK (nenhum par 100% identico fora do declarado; {declaradas // 2} par declarado(s) contado(s) nas 2 direcoes)" if ruim == 0 else f"{ruim} problema(s) (par 100% identico = variante vacua)"))
sys.exit(0 if ruim == 0 else 1)
