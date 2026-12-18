#!/usr/bin/env python3
"""PDCA Cycle 24 — v19 = v11 + pod DD sizing halve@5R/disable@7.5R (K=37),
frozen PDCA_CYCLE24_PREFLIGHT.md. Validity: 15/25 must reproduce
69/+27.918/E+0.4046 exactly or run is void. Sizing only."""
import json, statistics as st, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import pdca_v11_sim as v11
import pdca_v17_sim as v17mod
from pdca_v18_sim import thirds
OUT = Path(__file__).parent

def run_portfolio(cands, friction_mult, halve_at, disable_at):
    trades=[]; skipped_conc=skipped_pod=0
    cum=hw=0.0; halved=False; disabled=False; closed=[]
    halved_entries=0
    for c in sorted(cands, key=lambda x: x["entry_time"]):
        for et,nr,_d in sorted([x for x in closed if x[0]<=c["entry_time"]]):
            cum+=nr; hw=max(hw,cum)
            if hw-cum>=disable_at: disabled=True
            elif hw-cum>=halve_at: halved=True
        closed=[x for x in closed if x[0]>c["entry_time"]]
        if disabled:
            skipped_pod+=1; continue
        if len(closed)>=2 or any(x[2]==c["direction"] for x in closed):
            skipped_conc+=1; continue
        fric_r=(0.0011*friction_mult)/c["stop_pct"]
        net_r_trade=c["gross_r"]+c["funding_r"]-fric_r
        w=0.5 if c["direction"]==1 else 1.0
        if halved: w*=0.5; halved_entries+=1
        net_r=w*net_r_trade
        t=dict(c, net_r=net_r, net_r_trade=net_r_trade, weight=w,
               friction_r=fric_r, risk_pct=w*0.25, equity_pct=net_r*0.25,
               halved_at_entry=halved)
        trades.append(t); closed.append((c["exit_time"],net_r,c["direction"]))
    return trades,skipped_conc,skipped_pod,disabled,halved,halved_entries

def run(cands, halve_at, disable_at):
    out={}
    for mult in (1.0,1.5,2.0):
        trades,sk_c,sk_p,dis,halv,he=run_portfolio(cands,mult,halve_at,disable_at)
        s=v11.stats(trades); s["dsr_k37"]=v11.dsr(trades,K=37)
        s.update(skipped_correlation=sk_c,skipped_pod_disabled=sk_p,
                 pod_disabled=dis,pod_halved=halv,halved_entries=he,
                 timing=v17mod.timing(trades))
        out[str(mult)]=s
        if mult==1.5: out["trades_1_5x"]=trades
    return out

def main():
    cands=[]
    for sym in v11.SYMS:
        bars,_=v11.load_bars(sym)
        cands+=v17mod.candidates(sym,bars,v17mod.hybrid_funding(sym),60)
    print("candidates",len(cands),flush=True)
    base=run(cands,15.0,25.0); b=base["1.5"]
    print("validity 15/25:",b["trades"],b["e_r"],b["total_r"],flush=True)
    assert b["trades"]==69 and abs(b["total_r"]-27.918)<0.01, b
    v19=run(cands,5.0,7.5); s=v19["1.5"]
    print(json.dumps(s,indent=1),flush=True)
    bt,vt=base["trades_1_5x"],v19["trades_1_5x"]
    t_start=min(t["entry_time"] for t in bt+vt); t_end=max(t["exit_time"] for t in bt+vt)
    th_b,th_v=thirds(bt,t_start,t_end),thirds(vt,t_start,t_end)
    print("thirds v11:",th_b); print("thirds v19:",th_v)
    first_mid=round(th_v[0]["total_r"]+th_v[1]["total_r"],3)
    checks=dict(e_ge_0_4046=s["e_r"]>=0.4046,total_ge_27_918=s["total_r"]>=27.918,
        pf_ge_1_5=(s["pf"] or 0)>=1.5,payoff_ge_4=(s["payoff"] or 0)>=4.0,
        maxdd_le_6_709=s["max_dd_r"]<=6.709,top3_ge_m0_169=s["top3_removal_e"]>=-0.169,
        fills_ge_40=s["trades"]>=40,first_mid_thirds_gt_4_721=first_mid>4.721)
    result=dict(cycle=24,k=37,variant="v19 = v11 + pod halve@5R/disable@7.5R DD sizing",
        validity_15_25=dict(trades=b["trades"],e_r=b["e_r"],total_r=b["total_r"],thirds=th_b),
        v19={k:v for k,v in v19.items() if k!="trades_1_5x"},
        v19_thirds=th_v,v19_first_mid_thirds_r=first_mid,
        checks=checks,adopted_screen=all(checks.values()))
    (OUT/"PDCA_V19_STAGE_A_RESULTS.json").write_text(json.dumps(result,indent=1))
    print("CHECKS",checks,"SCREEN PASS" if all(checks.values()) else "REJECTED",flush=True)

if __name__=="__main__":
    main()
