"""Gera o LEIAME.md da rodada "mais uma fonte de Empower Jace" (Tam, 2026-12-18 a 2026-12-21).
As tabelas do LEIAME saem COPIADAS dos resumos (funcao so' dos brutos arquivados); os numeros digitados no texto do veredito sao CONFERIDOS por `conf()` contra esses mesmos resumos
(se um numero digitado nao aparece no arquivo citado, o script para). A secao de validacao le os resumos de validacao que existem na pasta.
Uso: python3 -I gera_leiame.py  (grava ../LEIAME.md)"""
import os, re, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
ARQ = os.path.abspath(os.path.join(AQUI, ".."))
RES = os.path.join(ARQ, "resumos")


def le(nome):
    return open(os.path.join(RES, nome), encoding="utf-8").read()


FALHAS = []


def conf(arquivo, *trechos):
    """Confere que cada trecho (numero digitado no texto) aparece no resumo `arquivo`."""
    t = le(arquivo)
    for x in trechos:
        if x not in t:
            FALHAS.append(f"{arquivo}: '{x}' NAO aparece")


def bloco(arquivo, titulo, n_linhas):
    """Copia a tabela (cabecalho + n_linhas) que vem depois da linha que comeca com `titulo` (sem a linha de titulo)."""
    linhas = le(arquivo).split("\n")
    i = next(k for k, l in enumerate(linhas) if l.startswith(titulo))
    j = next(k for k in range(i + 1, len(linhas)) if linhas[k].startswith("|"))
    return "\n".join(linhas[j:j + 2 + n_linhas])


def tabela_secao(arquivo, modo, n_linhas):
    """Primeira tabela de uma secao `## Modo <modo>` (a de 5 candidatas) em candidata_vs_inerte / valor_empower."""
    linhas = le(arquivo).split("\n")
    i = next(k for k, l in enumerate(linhas) if l.strip() == f"## Modo {modo}")
    j = next(k for k in range(i + 1, len(linhas)) if linhas[k].startswith("|"))
    return "\n".join(linhas[j:j + 2 + n_linhas])


def existe(nome):
    return os.path.exists(os.path.join(RES, nome))


def linhas_de(nome, n=999):
    return le(nome).strip().split("\n")[:n] if existe(nome) else ["(arquivo ainda nao gerado)"]


# ---- conferencias dos numeros digitados no veredito --------------------------------------------------------------------------------------------------------------------------------------
conf("candidata_vs_inerte_N10000.md", "+0.49±0.47*", "+0.19±0.20", "-0.92±0.34*", "-1.14±0.30*", "-1.47±0.30*",     # padrao, media 3 slots
     "+0.05±0.27", "+0.03±0.13", "-0.01±0.18", "-0.72±0.19*", "-0.79±0.23*")                                      # resiliencia
conf("valor_empower_N10000.md", "+1.09±0.50*", "+0.45±0.32*", "+0.13±0.13", "+0.44±0.31*", "+0.26±0.18*", "+0.08±0.11", "+0.441±0.036*")
conf("tabela_candidatas_N10000_padrao.md", "26.820", "+5.47±0.45*", "+4.39±0.41*", "+1.44±0.26*", "+0.73±0.18*", "+0.05±0.07", "-4.96±0.64*", "-6.22±0.70*", "-4.07±0.75*", "-5.65±0.69*", "+1.22±0.29*", "+2.20±0.41*", "+1.84±0.51*")
conf("tabela_calibracao_N2000.md", "+1.75±1.35*", "+0.35±1.16", "-3.60±1.28*")
conf("hipergeometrica.txt", "3.71", "2.99")
conf("variantes_diferem_jogo_N10000.txt", "2183/10000", "3661/10000", "894/10000", "2512/10000")
conf("x_da_tam_N10000.md", "-0.010±0.010", "+0.033±0.008", "+0.105±0.038", "+0.245±0.086")
conf("edhrec_empower_2026-12-17.txt", "36.2%", "27.4%", "18.0%", "13.0%", "11413")
# numeros digitados depois (X da Tam, S1 da TamRes, playtester, calibracao, EDHREC das fontes atuais)
conf("x_da_tam_N10000.md", "-0.033±0.007", "-0.005±0.005", "-0.008±0.006", "-0.139±0.045", "+0.053±0.034", "-0.045±0.029", "-0.252±0.129", "+0.215±0.098")
conf("candidata_vs_inerte_N10000.md", "| TamRes | -0.16±0.13* | -0.36±0.21* | +0.32±0.45 | +0.63±0.34* | +0.058±0.009* | +5.43±0.45*")   # S1 padrao: comandante<=T3 -0.16, ficha<=T4 +5.43
conf("candidata_vs_inerte_N2000.md", "+0.13±0.88", "+0.13±0.44", "-0.33±0.72")
conf("tabela_calibracao_N2000.md", "-0.60±0.50*")
conf("valor_empower_N10000.md", "+0.126±0.014*", "+0.441±0.036*")                                                   # Rewrite 0.126 e TamRes 0.441 eventos de Empower por partida (padrao)
conf("edhrec_empower_2026-12-17.txt", "1269 decks =  11.1%", "8495 decks =  74.4%")
if FALHAS:
    print("FALHA NA CONFERENCIA DOS NUMEROS DIGITADOS:", *FALHAS, sep="\n  ")
    sys.exit(1)

T_PADRAO = tabela_secao("candidata_vs_inerte_N10000.md", "padrao", 5)
T_RES = tabela_secao("candidata_vs_inerte_N10000.md", "resiliencia", 5)
V_PADRAO = tabela_secao("valor_empower_N10000.md", "padrao", 3)
V_RES = tabela_secao("valor_empower_N10000.md", "resiliencia", 3)
X_TUDO = le("x_da_tam_N10000.md")
VALIDACAO = open(os.path.join(AQUI, "leiame_validacao.md"), encoding="utf-8").read() if os.path.exists(os.path.join(AQUI, "leiame_validacao.md")) else "(secao de validacao ainda nao preenchida)\n"

TEXTO = open(os.path.join(AQUI, "leiame_modelo.md"), encoding="utf-8").read()
TEXTO = (TEXTO.replace("{{T_PADRAO}}", T_PADRAO).replace("{{T_RES}}", T_RES).replace("{{V_PADRAO}}", V_PADRAO).replace("{{V_RES}}", V_RES)
         .replace("{{VALIDACAO}}", VALIDACAO).replace("{{X_DA_TAM}}", X_TUDO.strip().replace("# X da Tam e proliferates", "**X da Tam e proliferates", 1).replace("(N = 10000, sementes 3000000..3009999); função só dos brutos arquivados", "(N = 10000, sementes 3000000..3009999); função só dos brutos arquivados**", 1)))
restos = re.findall(r"\{\{[A-Z_]+\}\}", TEXTO)
if restos:
    print("MARCADORES NAO SUBSTITUIDOS:", restos); sys.exit(1)
open(os.path.join(ARQ, "LEIAME.md"), "w", encoding="utf-8").write(TEXTO)
print("LEIAME.md gerado,", len(TEXTO.split("\n")), "linhas")
