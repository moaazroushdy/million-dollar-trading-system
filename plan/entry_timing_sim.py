#!/usr/bin/env python3
"""Entry-timing variants backtest. Zero lookahead: signal on closed bar i,
earliest entry bar i+1 open (or limit fill later). Adverse-first intrabar.
Data: OKX public 15m candles BTC/ETH (Binance geo-blocked on VM).
Frozen spec written before run: ENTRY_TIMING_PREFLIGHT.md"""
import json, urllib.request, statistics as st
from pathlib import Path
from collections import defaultdict

OUT = Path.home()/"workspace/million-dollar-system/plan"

def fetch(inst, pages=40):
    rows=[]; after=None
    for _ in range(pages):
        url=f"https://www.okx.com/api/v5/market/history-candles?instId={inst}&bar=15m&limit=300"
        if after: url+=f"&after={after}"
        req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"})
        d=json.loads(urllib.request.urlopen(req,timeout=30).read())
        data=d.get("data",[])
        if not data: break
        rows+=data; after=data[-1][0]
    bars={}
    for r in rows:
        if r[8]=="1":  # confirmed closed only
            bars[int(r[0])]=[int(r[0]),float(r[1]),float(r[2]),float(r[3]),float(r[4]),float(r[5])]
    return [bars[k] for k in sorted(bars)]

def atr(bars,n=14):
    out=[None]*len(bars); trs=[]
    for i,b in enumerate(bars):
        pc=bars[i-1][4] if i else b[4]
        tr=max(b[2]-b[3],abs(b[2]-pc),abs(b[3]-pc))
        if i<n:
            trs.append(tr)
            if i==n-1: out[i]=sum(trs)/n
        else: out[i]=(out[i-1]*(n-1)+tr)/n
    return out

def ema(vals,n):
    k=2/(n+1); out=[None]*len(vals); e=None
    for i,v in enumerate(vals):
        e=v if e is None else v*k+e*(1-k)
        if i>=n: out[i]=e
    return out

COST_R=0.05  # fees+slippage+funding allowance per trade, in R (declared)

def simulate(bars, entry_i, entry, direction, R):
    stop=entry-direction*R; target=entry+direction*2*R
    mae=0.0
    for j in range(entry_i, min(entry_i+96,len(bars))):
        b=bars[j]
        adverse = direction*(entry-b[3])/R if direction==1 else direction*(entry-b[2])/R
        mae=max(mae,adverse)
        hit_stop = b[3]<=stop if direction==1 else b[2]>=stop
        hit_tgt = b[2]>=target if direction==1 else b[3]<=target
        if hit_stop: return -1.0-COST_R, mae, j-entry_i  # adverse-first
        if hit_tgt: return 2.0-COST_R, mae, j-entry_i
    j=min(entry_i+96,len(bars)-1)
    return direction*(bars[j][4]-entry)/R-COST_R, mae, j-entry_i

def run(sym,bars):
    A=atr(bars); closes=[b[4] for b in bars]; E=ema(closes,192)  # ~48h trend
    hi=[b[2] for b in bars]; lo=[b[3] for b in bars]; vol=[b[5] for b in bars]
    res=defaultdict(list); mae=defaultdict(list); taken=defaultdict(int)
    i=220
    while i < len(bars)-100:
        pivot_hi=max(hi[i-20:i]); pivot_lo=min(lo[i-20:i])
        direction=0; pivot=None
        if bars[i][4]>pivot_hi: direction=1; pivot=pivot_hi
        elif bars[i][4]<pivot_lo: direction=-1; pivot=pivot_lo
        # Wyckoff spring/upthrust: wick beyond 20-bar extreme, close back inside
        spring=0
        if bars[i][3]<pivot_lo and bars[i][4]>pivot_lo: spring=1
        elif bars[i][2]>pivot_hi and bars[i][4]<pivot_hi: spring=-1
        if not direction and not spring:
            i+=1; continue
        a=A[i]
        if not a: i+=1; continue
        R=1.5*a
        if direction:
            # A immediate next open (current MaFin behaviour)
            r,m,_=simulate(bars,i+1,bars[i+1][1],direction,R); res['A_immediate'].append(r); mae['A_immediate'].append(m)
            # B Livermore pivot: only if close clears pivot by >=0.25 ATR (decisive)
            if direction*(bars[i][4]-pivot)>=0.25*a:
                r,m,_=simulate(bars,i+1,bars[i+1][1],direction,R); res['B_livermore_pivot'].append(r); mae['B_livermore_pivot'].append(m)
            # C retest limit at pivot within 8 bars (Raschke/Minervini pullback)
            for j in range(i+1,i+9):
                if (direction==1 and bars[j][3]<=pivot) or (direction==-1 and bars[j][2]>=pivot):
                    r,m,_=simulate(bars,j,pivot,direction,R); res['C_retest_limit'].append(r); mae['C_retest_limit'].append(m); break
            else: taken['C_retest_limit_missed']+=1
            # D VCP: ATR contracting (atr < 0.8*atr 20 bars ago) + tight 5-bar range
            if A[i-20] and a<0.8*A[i-20] and (max(hi[i-5:i])-min(lo[i-5:i]))<2.5*a:
                r,m,_=simulate(bars,i+1,bars[i+1][1],direction,R); res['D_vcp_contraction'].append(r); mae['D_vcp_contraction'].append(m)
            # E O'Neil follow-through: next bar closes further in direction, enter bar after
            if direction*(bars[i+1][4]-bars[i][4])>0:
                r,m,_=simulate(bars,i+2,bars[i+2][1],direction,R); res['E_followthrough'].append(r); mae['E_followthrough'].append(m)
            # F Jones/Druckenmiller HTF alignment: price on trend side of 48h EMA
            if E[i] and direction*(bars[i][4]-E[i])>0:
                r,m,_=simulate(bars,i+1,bars[i+1][1],direction,R); res['F_htf_aligned'].append(r); mae['F_htf_aligned'].append(m)
            # G order-flow proxy: breakout bar volume >1.5x 20-bar median + close in top/bottom third
            med=st.median(vol[i-20:i]); rng=bars[i][2]-bars[i][3]
            strong_close = rng>0 and ((bars[i][4]-bars[i][3])/rng>0.66 if direction==1 else (bars[i][2]-bars[i][4])/rng>0.66)
            if med>0 and vol[i]>1.5*med and strong_close:
                r,m,_=simulate(bars,i+1,bars[i+1][1],direction,R); res['G_volume_close'].append(r); mae['G_volume_close'].append(m)
            # H combo gate: HTF aligned + decisive pivot + follow-through
            if E[i] and direction*(bars[i][4]-E[i])>0 and direction*(bars[i][4]-pivot)>=0.25*a and direction*(bars[i+1][4]-bars[i][4])>0:
                r,m,_=simulate(bars,i+2,bars[i+2][1],direction,R); res['H_combo_gate'].append(r); mae['H_combo_gate'].append(m)
        if spring:
            r,m,_=simulate(bars,i+1,bars[i+1][1],spring,R); res['W_wyckoff_spring'].append(r); mae['W_wyckoff_spring'].append(m)
        i+=20  # non-overlapping signals per symbol (declared)
    out={}
    for k,v in res.items():
        wins=[x for x in v if x>0]; losses=[x for x in v if x<=0]
        out[k]={"n":len(v),"E_R":round(st.mean(v),3) if v else None,
                "win_pct":round(100*len(wins)/len(v),1) if v else None,
                "PF":round(sum(wins)/abs(sum(losses)),2) if losses and sum(losses)!=0 else None,
                "total_R":round(sum(v),1),"median_MAE_R":round(st.median(mae[k]),2) if mae[k] else None}
    out["_missed"]=dict(taken); out["_bars"]=len(bars)
    out["_range"]=[bars[0][0],bars[-1][0]]
    return out

if __name__=="__main__":
    allres={}
    for sym,inst in [("BTC","BTC-USDT-SWAP"),("ETH","ETH-USDT-SWAP")]:
        bars=fetch(inst); print(sym,len(bars))
        allres[sym]=run(sym,bars)
    # pooled
    pooled={}
    keys=set()
    for s in allres.values(): keys|= {k for k in s if not k.startswith("_")}
    for k in sorted(keys):
        n=sum(allres[s].get(k,{}).get("n",0) for s in allres)
        tot=sum(allres[s].get(k,{}).get("total_R",0) for s in allres)
        pooled[k]={"n":n,"E_R":round(tot/n,3) if n else None,"total_R":round(tot,1)}
    allres["POOLED"]=pooled
    (OUT/"ENTRY_TIMING_RESULTS.json").write_text(json.dumps(allres,indent=1))
    print(json.dumps(allres,indent=1))
