"""Commander Spellbook (Regra #4 + adendo, item 2) para "mais uma fonte de Empower Jace no Tam" (2026-12-18). Para cada candidata (entra NA POSICAO da carta cortada, em cada slot declarado) e para cada candidata
como 100a carta (sem cortar nada): (1) resolve cada nome via GET /cards/?q= e REGISTRA se o Spellbook reconhece (a API ignora nome desconhecido, sem erro); (2) combos do deck exato (comandante + 99) e de cada
variante: combos que SOMEM (custo da troca) e que APARECEM (ganho); combos "quase" (a uma carta) que envolvem a candidata; (3) controle positivo (trocar duas cartas por Thassa's Oracle + Demonic Consultation:
o combo tem de aparecer) e controle de corte (cortar a The Chain Veil: os combos com ela tem de SUMIR). Uso: python3 csb_empower.py <lista.md> <saida.json> "<slot1>|<slot2>|<slot3>" """
import json, os, sys, concurrent.futures as cf
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import csb_base as C
CANDIDATAS = ["Mindseeker Oculus", "Theorist's Proxy", "Tam's Resistance", "Vraska's Final Mercy", "Rewrite Regrets", "Fatehold Charm", "Arcane Amphisbaena", "Keeper of the Quiet Hour"]
if __name__ == "__main__":
    lista, out, slots = sys.argv[1], sys.argv[2], [s for s in sys.argv[3].split("|") if s]
    main, side = C.parse(lista); assert len(main) == 99, len(main)
    for s in slots:
        assert s in main, s
    nomes = sorted(set(main) | {C.CMD, "Thassa's Oracle", "Demonic Consultation", "Mind Stone"} | set(CANDIDATAS))
    with cf.ThreadPoolExecutor(3) as ex: reconhece = dict(zip(nomes, ex.map(C.resolve, nomes)))
    nao = [n for n, r in reconhece.items() if r is None]
    print("nomes verificados:", len(nomes), "| NAO reconhecidos:", nao, "| candidatas reconhecidas como:", {c: reconhece.get(c) for c in CANDIDATAS}, flush=True)
    binc, balm = C.resumo(C.query(main)); print("base:", len(binc), "combos incluidos,", len(balm), "quase", flush=True)
    for k, v in binc.items(): print("  COMBO base:", k, "|", v["produz"], "| bracket", v["bracket"], flush=True)
    def troca(par):
        cut, cand = par
        v = list(main); v[v.index(cut)] = cand          # mesma posicao
        inc, alm = C.resumo(C.query(v))
        return par, {"n_combos": len(inc), "somem": sorted(k for k in binc if k not in inc), "aparecem": {k: inc[k] for k in inc if k not in binc},
                     "quase_novos_com_a_candidata": sorted(k for k in alm if cand in k and k not in balm), "quase_que_viraram_combo": sorted(k for k in inc if k not in binc and k in balm)}
    pares = [(s, c) for s in slots for c in CANDIDATAS]
    res = {}
    with cf.ThreadPoolExecutor(3) as ex:
        for (cut, cand), r in ex.map(troca, pares):
            res[f"{cand} <- {cut}"] = r
            print(f"{cand:28s} no lugar de {cut:26s} | combos {r['n_combos']} | somem {r['somem']} | aparecem {[(k, v['bracket']) for k, v in r['aparecem'].items()]} | quase novos c/ a candidata {len(r['quase_novos_com_a_candidata'])}", flush=True)
    cem = {}
    for cand in CANDIDATAS:
        ainc, aalm = C.resumo(C.query(list(main) + [cand]))          # candidata como carta 100 (so' para ver o que ela cria)
        cem[cand] = {"n_combos": len(ainc), "novos": {k: v for k, v in ainc.items() if k not in binc}, "quase_novos_com_a_candidata": sorted(k for k in aalm if cand in k and k not in balm)}
        print(f"{cand:28s} como carta 100: combos {len(ainc)} | novos {[(k, v['bracket']) for k, v in cem[cand]['novos'].items()]} | quase novos c/ ela: {len(cem[cand]['quase_novos_com_a_candidata'])}", flush=True)
    pos = list(main); pos.remove("Sol Ring"); pos.remove("Arcane Signet"); pos += ["Thassa's Oracle", "Demonic Consultation"]
    pinc, _ = C.resumo(C.query(pos)); achou = any("Thassa's Oracle" in k and "Demonic Consultation" in k for k in pinc)
    cor = list(main); cor.remove("Sol Ring"); cor.remove("Arcane Signet"); cor += ["Thassa's Oracle", "Mind Stone"]
    cinc, _ = C.resumo(C.query(cor)); sumiu = not any("Thassa's Oracle" in k and "Demonic Consultation" in k for k in cinc)
    corte = list(main); corte[corte.index("The Chain Veil")] = "Mind Stone"
    tinc, _ = C.resumo(C.query(corte)); com_veil_base = sorted(k for k in binc if "The Chain Veil" in k); com_veil_corte = sorted(k for k in tinc if "The Chain Veil" in k)
    json.dump({"reconhece": reconhece, "nao_reconhecidos": nao, "slots": slots, "base": {"incluidos": binc, "quase_n": len(balm)}, "trocas": res, "candidata_como_carta_100": cem,
               "controle_positivo_thassa_consultation": achou, "controle_de_corte_thassa_sem_consultation_sumiu": sumiu,
               "controle_de_corte_chain_veil": {"combos_com_veil_na_base": com_veil_base, "combos_com_veil_com_o_veil_cortado": com_veil_corte}}, open(out, "w"), ensure_ascii=False, indent=1)
    print("controle positivo (Thassa+Consultation aparece):", achou, "| controle de corte (sem a Consultation some):", sumiu)
    print("controle de corte Chain Veil: combos com o Veil na base", len(com_veil_base), "-> com o Veil cortado", len(com_veil_corte), "(tem de ser 0)")
