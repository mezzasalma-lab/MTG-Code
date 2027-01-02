import os, sys, collections, statistics as st
os.environ["PYTHONHASHSEED"]="0"
AQUI="/home/user/MTG-Code/hei-bai-wurbg/resultados-ab/2026-12-16-substitutos-gc/orquestracao"
sys.path.insert(0, AQUI)
import abgen as A
DECK="/home/user/MTG-Code/hei-bai-wurbg"
m=A.carrega(DECK+"/heibai_goldfish_v1.py","pil",DECK)
import sys as _s
orig_pd, orig_dr = m.proxy_damage, m.proxy_drain
def pd(state,n):
    w = 3 if _s._getframe(1).f_code.co_name=="creature_enters_hook" else 1
    state.td_w = getattr(state,"td_w",0)+n*w
    return orig_pd(state,n)
def dr(state,n):
    state.td_w = getattr(state,"td_w",0)+n*3
    return orig_dr(state,n)
m.proxy_damage, m.proxy_drain = pd, dr
rec = collections.defaultdict(lambda: collections.defaultdict(list))
orig = m.play_turn
def play_turn(state,*a,**k):
    r=orig(state,*a,**k)
    t=state.turn
    if 3<=t<=8:
        rec[t]["sh"].append(m.shrine_count(state))
        rec[t]["tok"].append(state.tokens_created_total)
        rec[t]["draw"].append(state.cards_drawn_extra)
        rec[t]["tdw"].append(getattr(state,"td_w",0))
        rec[t]["old"].append(state.proxy_damage_total+state.proxy_drain_total)
    return r
m.play_turn=play_turn
def q(v,p): 
    v=sorted(v); return v[min(len(v)-1,int(p*len(v)))]
for modo in ("padrao","resiliencia"):
    rec.clear()
    for sd in range(9_000_000, 9_001_000):
        A.chama(m, modo, sd, 8)
    print("==",modo)
    for t in range(3,9):
        out=[]
        for c in ("sh","tok","draw","tdw","old"):
            v=rec[t][c]
            out.append(f"{c}: m={st.mean(v):6.1f} q25/50/75/90={q(v,.25)}/{q(v,.5)}/{q(v,.75)}/{q(v,.9)}")
        print(f"T{t} n={len(rec[t]['sh'])} "+" | ".join(out))
