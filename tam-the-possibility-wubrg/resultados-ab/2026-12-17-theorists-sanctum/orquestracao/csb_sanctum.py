"""Commander Spellbook (Regra #4 + adendo, item 2) para "Theorist's Sanctum entra no Tam" (2026-12-17). Para cada corte candidato (a Sanctum entra NA POSICAO da carta cortada) e o controle de corte esperado ruim:
(1) resolve cada nome via GET /cards/?q= e REGISTRA se o Spellbook reconhece (a API ignora nome desconhecido, sem erro); (2) combos do deck exato (comandante + 99) e de cada variante; combos que SOMEM (custo da troca)
e que APARECEM (ganho); combos "quase" (a uma carta) que envolvem a Sanctum; (3) controle positivo (trocar duas cartas por Thassa's Oracle + Demonic Consultation: o combo tem de aparecer) e controle de corte
(cortar a The Chain Veil da lista: os combos com ela tem de SUMIR). Uso: python3 csb_sanctum.py <lista.md> <saida.json>"""
import json, os, sys, concurrent.futures as cf
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import csb_base as C
SANCTUM = "Theorist's Sanctum"
CORTES = ["Baxter Building", "Great Hall of the Citadel", "Starting Town", "Exotic Orchard", "Plaza of Heroes", "Flooded Grove", "Leyline Immersion", "Command Tower"]
if __name__ == "__main__":
    lista, out = sys.argv[1], sys.argv[2]
    main, side = C.parse(lista); assert len(main) == 99, len(main)
    nomes = sorted(set(main) | {C.CMD, SANCTUM, "Thassa's Oracle", "Demonic Consultation", "Mind Stone"})
    with cf.ThreadPoolExecutor(3) as ex: reconhece = dict(zip(nomes, ex.map(C.resolve, nomes)))
    nao = [n for n, r in reconhece.items() if r is None]
    print("nomes verificados:", len(nomes), "| NAO reconhecidos:", nao, "| Sanctum reconhecida como:", reconhece.get(SANCTUM), flush=True)
    binc, balm = C.resumo(C.query(main)); print("base:", len(binc), "combos incluidos,", len(balm), "quase", flush=True)
    for k, v in binc.items(): print("  COMBO base:", k, "|", v["produz"], "| bracket", v["bracket"], flush=True)
    def troca(cut):
        v = list(main); v[v.index(cut)] = SANCTUM          # mesma posicao
        inc, alm = C.resumo(C.query(v))
        return cut, {"n_combos": len(inc), "somem": sorted(k for k in binc if k not in inc), "aparecem": {k: inc[k] for k in inc if k not in binc},
                     "quase_novos_com_a_sanctum": sorted(k for k in alm if SANCTUM in k and k not in balm), "quase_que_viraram_combo": sorted(k for k in inc if k not in binc and k in balm)}
    res = {}
    with cf.ThreadPoolExecutor(3) as ex:
        for cut, r in ex.map(troca, CORTES):
            res[cut] = r; print(f"{cut:28s} -> Sanctum | combos {r['n_combos']} | somem {r['somem']} | aparecem {[(k, v['bracket']) for k, v in r['aparecem'].items()]} | quase novos c/ a Sanctum {len(r['quase_novos_com_a_sanctum'])}", flush=True)
    adic = list(main) + [SANCTUM]                        # a Sanctum como carta 100 (sem cortar nada; so' para ver o que ela cria)
    ainc, aalm = C.resumo(C.query(adic))
    pos = list(main); pos.remove("Sol Ring"); pos.remove("Arcane Signet"); pos += ["Thassa's Oracle", "Demonic Consultation"]
    pinc, _ = C.resumo(C.query(pos)); achou = any("Thassa's Oracle" in k and "Demonic Consultation" in k for k in pinc)
    cor = list(main); cor.remove("Sol Ring"); cor.remove("Arcane Signet"); cor += ["Thassa's Oracle", "Mind Stone"]
    cinc, _ = C.resumo(C.query(cor)); sumiu = not any("Thassa's Oracle" in k and "Demonic Consultation" in k for k in cinc)
    corte = list(main); corte[corte.index("The Chain Veil")] = "Mind Stone"
    tinc, _ = C.resumo(C.query(corte)); com_veil_base = sorted(k for k in binc if "The Chain Veil" in k); com_veil_corte = sorted(k for k in tinc if "The Chain Veil" in k)
    json.dump({"reconhece": reconhece, "nao_reconhecidos": nao, "sanctum_reconhecida_como": reconhece.get(SANCTUM), "base": {"incluidos": binc, "quase_n": len(balm)}, "trocas": res,
               "sanctum_como_carta_100": {"n_combos": len(ainc), "novos": {k: v for k, v in ainc.items() if k not in binc}, "quase_novos_com_a_sanctum": sorted(k for k in aalm if SANCTUM in k)},
               "controle_positivo_thassa_consultation": achou, "controle_de_corte_thassa_sem_consultation_sumiu": sumiu,
               "controle_de_corte_chain_veil": {"combos_com_veil_na_base": com_veil_base, "combos_com_veil_com_o_veil_cortado": com_veil_corte}}, open(out, "w"), ensure_ascii=False, indent=1)
    print("Sanctum como carta 100: combos", len(ainc), "novos", [(k, v["bracket"]) for k, v in ainc.items() if k not in binc], "| quase novos c/ a Sanctum:", sorted(k for k in aalm if SANCTUM in k)[:6])
    print("controle positivo (Thassa+Consultation aparece):", achou, "| controle de corte (sem a Consultation some):", sumiu)
    print("controle de corte Chain Veil: combos com o Veil na base", len(com_veil_base), "-> com o Veil cortado", len(com_veil_corte), "(tem de ser 0)")
