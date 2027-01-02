"""Varredura da Regra 15 (oraculo de TODA carta mencionada ou sugerida no cache) para a rodada de
substitutos de 2026-12-16. Uso: python3 -I regra15_varredura.py <pasta-do-deck> [--grava] [nome extra ...]

Nomes varridos (declarados aqui, Regra #7):
  1. toda linha de resumos/mercado_*.json com EDHREC >= 10% (geral ou bracket 3) ou Archidekt >= 4 listas de 40;
  2. toda carta Game Changer vigente que aparece no mercado (so' para citar que e' GC);
  3. toda candidata do A/B (saida de `ab_*.py lista`), inclusive o controle;
  4. os nomes extras da linha de comando (cartas citadas no relatorio);
  5. a lista atual do deck (lista.md): so' conta se faltar no cache.
Nao varre: as demais linhas do mercado (cartas que so' constam de uma lista de terceiros e nunca foram citadas).
Sem --grava so' relata; com --grava busca no Scryfall (curl, Regra 13; flavor_name pela Regra #2) e grava no
scryfall-cache/oracle-cache.json (Regras 14 e 15)."""
import glob
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scry  # noqa: E402

CACHE = scry.CACHE


def nomes_do_deck(deck):
    arq = os.path.join(deck, "resultados-ab", "2026-12-16-substitutos-gc")
    nomes = {}
    for f in glob.glob(os.path.join(arq, "resumos", "mercado_*.json")):
        d = json.load(open(f))
        linhas = d["linhas"] if "linhas" in d else d.get("candidatas", []) + d.get("gc_da_lista", [])   # Toph: "linhas"; Hei Bai: "candidatas" + "gc_da_lista"
        for ln in linhas:
            if ((ln.get("edhrec_pct") or 0) >= 10 or (ln.get("edhrec_b3_pct") or 0) >= 10
                    or (ln.get("archidekt_n") or 0) >= 4 or ln.get("game_changer_vigente") or ln.get("gc")):
                nomes[ln["nome"]] = "mercado"
    for ab in glob.glob(os.path.join(arq, "orquestracao", "ab_*.py")):
        saida = subprocess.run([sys.executable, "-I", ab, "lista"], capture_output=True, text=True,
                               cwd=os.path.dirname(ab)).stdout
        for ln in saida.splitlines():
            if " -> " in ln:
                alvo = ln.split(" -> ", 1)[1]
                alvo = re.sub(r"\s*\{.*\}\s*$", "", alvo).strip()
                if alvo and alvo != "None":
                    nomes[alvo] = "candidata do A/B"
    lista = os.path.join(deck, "lista.md")
    if os.path.exists(lista):
        for ln in open(lista, encoding="utf-8"):
            m = re.match(r"^\s*\d+x?\s+(.+?)\s*$", ln)
            if m and not ln.lstrip().startswith("#"):
                nomes.setdefault(m.group(1), "lista atual")
    return nomes


def main():
    deck = os.path.abspath(sys.argv[1])
    grava = "--grava" in sys.argv
    extras = [a for a in sys.argv[2:] if not a.startswith("--")]
    nomes = nomes_do_deck(deck)
    for n in extras:
        nomes.setdefault(n, "citada no relatorio")
    cache = json.load(open(CACHE))
    # chave do cache: nome completo; cartas de 2 faces tambem casam pela frente
    frente = {}
    for k in cache:
        frente.setdefault(k.split(" // ")[0].lower(), k)
    faltam, sem_texto, ok = [], [], 0
    for n in sorted(nomes):
        k = n if n in cache else frente.get(n.split(" // ")[0].lower())
        if k is None:
            faltam.append(n)
        elif not (cache[k].get("oracle_text") or "").strip():
            sem_texto.append(n)
        else:
            ok += 1
    print(f"deck {os.path.basename(deck)}: {len(nomes)} nomes varridos; no cache com oraculo: {ok}; "
          f"ausentes: {len(faltam)}; sem oraculo: {len(sem_texto)}")
    for n in faltam:
        print("  AUSENTE   ", n, f"[{nomes[n]}]")
    for n in sem_texto:
        print("  SEM TEXTO ", n, f"[{nomes[n]}]")
    if (faltam or sem_texto) and grava:
        achadas, nao = scry.busca(faltam + sem_texto)
        novas = scry.grava_no_cache(achadas)
        print(f"gravadas {novas} entradas novas; nao achadas no Scryfall (nem por flavor_name): {nao}")
    elif faltam or sem_texto:
        print("(sem --grava: nada foi gravado)")


if __name__ == "__main__":
    main()
