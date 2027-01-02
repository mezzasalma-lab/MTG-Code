"""Commander Spellbook antes/depois da troca Teferi's Protection -> Daydream (e as outras candidatas do mesmo slot) no Hei Bai (2026-12-17). Metodo da Regra #4 (adendo) do CLAUDE.md, o MESMO de
`2026-12-16-substitutos-gc/orquestracao/spellbook_hei_bai.py` (importado: `resolve`, `comp`, `find`, `parse_repo`, `troca`):
  * todo nome e' RESOLVIDO antes (GET /cards/?q=<nome>): a API ignora, sem erro, nome que nao reconhece; o resultado de cada nome fica no arquivo de dados;
  * base = lista atual (4 Game Changers); variante = a mesma lista com a Teferi's trocada pela candidata NA MESMA POSICAO; `so_corte` = lista sem a Teferi's (98 cartas);
  * controle positivo (lista + Basalt Monolith + Rings of Brighthearth: o combo TEM de aparecer), controle de corte (lista + so' Basalt Monolith: NAO pode aparecer) e controle generico
    (lista + Ghostly Prison + Propaganda: 0 combos novos);
  * alem dos combos COMPLETOS, guarda os "quase" (falta 1 carta) que passam a existir com a candidata: dizem o que ela ENTREGARIA se uma carta fosse adicionada (informacao, nao combo do deck).
Nenhuma carta e' trocada na lista real. Game Changers e Brackets vem de `game-changers/lista-vigente.json` (a flag do Spellbook estava na lista antiga em 2026-12-14, Regra 24).
Uso (da raiz do repositorio): PYTHONHASHSEED=0 python3 -I hei-bai-wurbg/resultados-ab/2026-12-17-daydream-no-lugar-da-teferis/orquestracao/spellbook_daydream.py
Saida: dados/spellbook_daydream.json, dados/spellbook_daydream_raw.json.xz (respostas cruas), resumos/spellbook_daydream.txt."""
import concurrent.futures as cf, json, lzma, os, sys
RAIZ = os.getcwd()
PASTA = os.path.join(RAIZ, "hei-bai-wurbg", "resultados-ab", "2026-12-17-daydream-no-lugar-da-teferis")
sys.path.insert(0, os.path.join(RAIZ, "hei-bai-wurbg", "resultados-ab", "2026-12-16-substitutos-gc", "orquestracao"))
import spellbook_hei_bai as S      # o corpo (`__main__`) nao roda no import; `RAIZ`/`PASTA` dele vem do cwd

CMD = S.CMD
CORTE = "Teferi's Protection"
CANDS = ["Daydream", "Cloudshift", "Flicker of Fate", "Jukai Naturalist", "Fellwar Stone", "Rampant Growth", "Eidolon of Blossoms", "Sanctum of Tranquil Light",
         "Honden of Infinite Rage", "Setessan Champion", "Go-Shintai of Boundless Vigor"]   # as 11 cartas reais do spec `teferis` do A/B (os 2 blanks sao sinteticos)

if __name__ == "__main__":
    lista = S.parse_repo()
    assert len(lista) == 99 and CORTE in lista, (len(lista), CORTE in lista)
    unicos = sorted(set(lista) | set(CANDS) | {CMD, "Basalt Monolith", "Rings of Brighthearth", "Ghostly Prison", "Propaganda"})
    res = {}
    arq_ant = os.path.join(RAIZ, "game-changers", "2026-12-14-atualizacao-oficial", "dados", "spellbook", "nomes_resolvidos.json")
    if os.path.exists(arq_ant):
        res.update({k: v for k, v in json.load(open(arq_ant, encoding="utf-8"))["reconhece"].items() if v != "ERRO"})
    herdados = sum(1 for n in unicos if n in res)
    for rodada in range(4):
        falta = [n for n in unicos if n not in res]
        if not falta:
            break
        print(f"resolucao rodada {rodada + 1}: {len(falta)} nomes", flush=True)
        with cf.ThreadPoolExecutor(3) as ex:
            for n, r in zip(falta, ex.map(S.resolve, falta)):
                if r != "ERRO":
                    res[n] = r
    sem = [n for n in unicos if n not in res]
    assert not sem, f"{len(sem)} nomes sem resposta da API (rede): {sem[:10]}"
    nao = sorted(n for n in unicos if res.get(n) is None)
    print(f"nomes unicos: {len(unicos)} | herdados: {herdados} | NAO reconhecidos: {len(nao)} {nao}", flush=True)
    assert len(unicos) > 100, len(unicos)
    assert "Daydream" not in nao, "a API do Spellbook NAO reconhece 'Daydream': qualquer 'nenhum combo novo' seria vacuo"
    print("Daydream resolvido como:", res["Daydream"], flush=True)

    base, base_quase = S.find(S.comp(lista, CMD), "base", lista)
    assert len(base_quase) > 0, "a linha de base nao achou nenhum combo 'quase' (vacuo: tinha 94 em 2026-12-16)"
    pos, _ = S.find(S.comp(lista + ["Basalt Monolith", "Rings of Brighthearth"], CMD), "controle_positivo", lista + ["Basalt Monolith", "Rings of Brighthearth"])
    assert any("Basalt Monolith" in k and "Rings of Brighthearth" in k for k in pos), "controle positivo falhou"
    cort, _ = S.find(S.comp(lista + ["Basalt Monolith"], CMD), "controle_corte_basalt_sem_rings", lista + ["Basalt Monolith"])
    assert not [k for k in cort if "Basalt Monolith" in k and "Rings of Brighthearth" in k], "controle de corte falhou"
    gen, _ = S.find(S.comp(lista + ["Ghostly Prison", "Propaganda"], CMD), "controle_corte_generico", lista + ["Ghostly Prison", "Propaganda"])
    assert not [k for k in gen if k not in base], "controle generico: combo novo inesperado"

    so_corte_inc, so_corte_qs = S.find(S.comp([c for c in lista if c != CORTE], CMD), "so_corte_teferis", [c for c in lista if c != CORTE])

    def um(n):
        if res.get(n) is None:
            return n, None
        nova = S.troca(lista, CORTE, n)
        return n, S.find(S.comp(nova, CMD), f"troca_{CORTE}__{n}", nova)

    with cf.ThreadPoolExecutor(3) as ex:
        trocas = list(ex.map(um, CANDS))

    out = {"data": "2026-12-17", "nomes_resolvidos": {n: res[n] for n in unicos}, "nao_reconhecidos": nao, "base": base, "base_quase_n": len(base_quase),
           "controle_positivo_ok": True, "controle_corte_ok": True, "controle_generico_ok": True, "so_corte": {}, "trocas": {}}
    L = [f"Commander Spellbook, 2026-12-17. Base = lista atual do Hei Bai (4 Game Changers): {len(base)} combos completos, {len(base_quase)} 'quase' (faltando 1 carta).",
         f"Nomes unicos resolvidos antes: {len(unicos)} (herdados do arquivo de 2026-12-14: {herdados}); NAO reconhecidos: {len(nao)} {nao}. Daydream resolvido como: {res['Daydream']!r}.", ""]
    mine = {k: v for k, v in base_quase.items() if CORTE in k.split(" + ")}
    L.append(f"== O que a {CORTE} faz nos combos 'quase' da base: {len(mine)}")
    for k, v in sorted(mine.items()):
        L.append(f"    [{v['bracketTag']}] {k}  (falta: {', '.join(v['falta'])}) -> {', '.join(v['produz'][:3])}")
    sumiram = sorted(set(base) - set(so_corte_inc))
    sumiram_q = sorted(set(base_quase) - set(so_corte_qs))
    out["so_corte"] = {"sumiram": sumiram, "sumiram_quase": sumiram_q, "novos": sorted(set(so_corte_inc) - set(base))}
    L += ["", f"== So' o corte ({CORTE} fora, 98 cartas): combos completos que somem = {sumiram or '-'}; 'quase' que somem = {len(sumiram_q)} ({'; '.join(sumiram_q) or '-'})", "",
          "== Trocas (Teferi's Protection -> candidata): combos completos NOVOS / que SUMIRAM; 'quase' NOVOS (o que a candidata entregaria se faltasse so' 1 carta)"]
    sem_mudanca = []
    for n, r in trocas:
        if r is None:
            L.append(f"{CORTE} -> {n}: NAO RECONHECIDO pelo Spellbook (resultado vacuo, nao usar)")
            out["trocas"][n] = None
            continue
        inc, qs = r
        novos = {k: v for k, v in inc.items() if k not in base}
        sum_ = sorted(set(base) - set(inc))
        quase_novos = {k: v for k, v in qs.items() if k not in base_quase}
        out["trocas"][n] = {"novos": novos, "sumiram": sum_, "quase_novos": quase_novos}
        if novos or sum_:
            L.append(f"{CORTE} -> {n}: NOVOS " + (" | ".join(f"[{v['n_cartas']} cartas, tag {v['bracketTag']}] {k}" for k, v in sorted(novos.items())) or "-") + " || SUMIRAM " + (" | ".join(sum_) or "-"))
        else:
            sem_mudanca.append(n)
        if quase_novos:
            L.append(f"    'quase' novos com {n} ({len(quase_novos)}): " + "; ".join(f"[{v['bracketTag']}] {k} (falta: {', '.join(v['falta'])})" for k, v in sorted(quase_novos.items())))
    L.append(f"\nsem nenhuma mudanca nos combos completos ({len(sem_mudanca)} de {len(trocas)}): " + "; ".join(sem_mudanca))
    L.append("\ncontroles: positivo ok (Basalt Monolith + Rings of Brighthearth aparece); corte ok (so' Basalt Monolith, sem o Rings: o combo nao aparece); generico ok (Ghostly Prison + Propaganda: 0 combos novos)")
    os.makedirs(os.path.join(PASTA, "dados"), exist_ok=True)
    json.dump(out, open(os.path.join(PASTA, "dados", "spellbook_daydream.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with lzma.open(os.path.join(PASTA, "dados", "spellbook_daydream_raw.json.xz"), "wt", preset=9) as fz:
        json.dump(dict(S.RAW), fz, ensure_ascii=False)
    open(os.path.join(PASTA, "resumos", "spellbook_daydream.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
