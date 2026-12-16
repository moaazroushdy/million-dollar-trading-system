"""Bull Pod v1 Stage A exit simulation — FROZEN rules written before results seen.
Candidates: optimizer records, verdict GO/TACTICAL GO, LONG, regime BULL_TREND, jayce_bias bullish.
Entry: limit at entry_mid, fill if low<=entry within wait_expiry_bars (engine field, min 4) after cutoff.
R = entry-stop. Exit (15m bars, max 96=24h):
 - hard stop: low<=stop -> exit min(stop, open) [gap-through modeled]
 - scratch: before +1R reached, trade <= entry-0.35R -> exit that level (or open if gap)
 - trail: after MFE>=2R, trail = max_high-1R; low<=trail -> exit min(trail, open)
 - time stop 24h close. No fixed TP (payoff uncapped by design).
Costs: round-trip friction bps (fee+slip)*2 on notional -> R via stop width; funding from bundle where available (long pays positive rate).
Portfolio: non-overlap per symbol; BTC+ETH concurrent allowed (2x0.25%=0.5% < 1% cap);
pod stops on cumulative R from high-water: -5R halve risk (equity% only), -7.5R disable (stop).
"""
import json, math, statistics as st
from pathlib import Path
BASE = Path("/home/hatch/workspace/ai-forecast-audit")

def load_candles(sym):
    b = json.loads((BASE/f"repo/data/backtest_cache/{sym}-15m-history-bundle.json").read_text())
    candles = sorted(b["candles"], key=lambda c: int(c["time"]))
    funding = sorted(b.get("funding") or [], key=lambda f: int(f["time"]))
    return candles, funding

def simulate(records, candles_by, funding_by, fee_bps, slip_bps):
    cands = [r for r in records if r["verdict"] in ("GO","TACTICAL GO") and r["direction"]=="LONG"
             and r["regime_bucket"]=="BULL_TREND" and r.get("jayce_bias")=="bullish"
             and r.get("entry_mid") and r.get("stop_price") and r["entry_mid"]>r["stop_price"]]
    cands.sort(key=lambda r: r["cutoff_ms"])
    trades, busy_until, disabled = [], {}, False
    cum_r = peak_r = 0.0; risk_mult = 1.0; pod_events = []
    for r in cands:
        if disabled: break
        sym = r["symbol"]; candles = candles_by[sym]
        if r["cutoff_ms"] < busy_until.get(sym, 0): continue
        entry, stop = float(r["entry_mid"]), float(r["stop_price"]); R = entry-stop
        i0 = next((i for i,c in enumerate(candles) if int(c["time"])>r["cutoff_ms"]), None)
        if i0 is None: continue
        wait = max(4, int(r.get("wait_expiry_bars") or 4))
        fill_i = None
        for i in range(i0, min(i0+wait, len(candles))):
            if float(candles[i]["low"]) <= entry: fill_i = i; break
        if fill_i is None: continue
        # if stop already breached in fill bar before entry assumed, skip (ambiguous)
        exit_price = exit_i = None; reason = None; max_high = entry; reached_1r = False; trail = None
        for i in range(fill_i, min(fill_i+96, len(candles))):
            c = candles[i]; o,h,l,cl = (float(c[k]) for k in ("open","high","low","close"))
            if i > fill_i and o <= stop:
                exit_price, exit_i, reason = o, i, "GAP_STOP"; break
            if l <= stop:
                exit_price, exit_i, reason = stop, i, "STOP"; break
            max_high = max(max_high, h)
            if max_high >= entry + R: reached_1r = True
            if not reached_1r and l <= entry - 0.35*R:
                exit_price, exit_i, reason = min(entry-0.35*R, o) if i>fill_i else entry-0.35*R, i, "SCRATCH"; break
            if max_high >= entry + 2*R:
                trail = max(trail or 0, max_high - R)
                if l <= trail:
                    exit_price, exit_i, reason = min(trail, o) if i>fill_i else trail, i, "TRAIL"; break
        if exit_price is None:
            exit_i = min(fill_i+96, len(candles)-1); exit_price = float(candles[exit_i]["close"]); reason = "TIME24H"
        gross_r = (exit_price-entry)/R
        stop_width_pct = R/entry*100
        friction_r = ((fee_bps+slip_bps)*2/100) / stop_width_pct  # bps->% round trip / stop%
        # funding: long pays positive rate on notional; R_pod notional = equity*0.25%/stop_width
        f_cost_r = 0.0; f_n = 0
        t_fill, t_exit = int(candles[fill_i]["time"]), int(candles[exit_i]["time"])
        for f in funding_by[sym]:
            if t_fill < int(f["time"]) <= t_exit:
                f_cost_r += float(f["funding_rate"])*100/stop_width_pct; f_n += 1
        net_r = gross_r - friction_r - f_cost_r
        trades.append({"symbol":sym,"cutoff_utc":r["cutoff_utc"],"entry":entry,"stop":stop,
            "exit":exit_price,"reason":reason,"gross_r":round(gross_r,4),"friction_r":round(friction_r,4),
            "funding_r":round(f_cost_r,4),"funding_n":f_n,"net_r":round(net_r,4),
            "stop_width_pct":round(stop_width_pct,3),"hold_bars":exit_i-fill_i,
            "risk_mult":risk_mult,"equity_pct":round(net_r*0.25*risk_mult,4),
            "rr_planned_engine":r.get("rr_planned")})
        busy_until[sym] = t_exit
        cum_r += net_r; peak_r = max(peak_r, cum_r); dd = peak_r-cum_r
        if dd >= 7.5:
            disabled = True; pod_events.append(f"DISABLE at trade {len(trades)} dd={dd:.2f}R")
        elif dd >= 5 and risk_mult == 1.0:
            risk_mult = 0.5; pod_events.append(f"HALVE at trade {len(trades)} dd={dd:.2f}R")
    return cands, trades, pod_events

def stats(trades):
    if not trades: return {"n":0}
    rs = [t["net_r"] for t in trades]; wins=[x for x in rs if x>0]; losses=[x for x in rs if x<0]
    cum=peak=dd=0
    for x in rs: cum+=x; peak=max(peak,cum); dd=max(dd,peak-cum)
    sd = st.pstdev(rs) if len(rs)>1 else 0
    return {"n":len(rs),"win_pct":round(100*len(wins)/len(rs),1),"total_r":round(sum(rs),2),
      "E_r":round(st.mean(rs),4),"pf":round(sum(wins)/-sum(losses),2) if losses else None,
      "avg_win_r":round(st.mean(wins),3) if wins else None,"avg_loss_r":round(st.mean(losses),3) if losses else None,
      "payoff":round(st.mean(wins)/-st.mean(losses),2) if wins and losses else None,
      "max_dd_r":round(dd,2),"sd_r":round(sd,3),"sr_per_trade":round(st.mean(rs)/sd,4) if sd else None,
      "worst_r":round(min(rs),3),"best_r":round(max(rs),3),
      "max_single_loss_equity_pct":round(max(-t["equity_pct"] for t in trades),3),
      "reasons":{k:sum(1 for t in trades if t["reason"]==k) for k in sorted({t["reason"] for t in trades})}}

def dsr(trades, K):
    # Bailey-Lopez de Prado DSR, per-trade Sharpe, skew/kurtosis adjusted
    rs=[t["net_r"] for t in trades]; n=len(rs)
    if n<3: return None
    m=st.mean(rs); sd=st.pstdev(rs)
    if sd==0: return None
    sr=m/sd; skew=sum(((x-m)/sd)**3 for x in rs)/n; kurt=sum(((x-m)/sd)**4 for x in rs)/n
    from math import sqrt, log, e
    from statistics import NormalDist
    N=NormalDist(); gamma=0.5772156649
    sr0=0.0 if K<=1 else (1-gamma)*N.inv_cdf(1-1/K)+gamma*N.inv_cdf(1-1/(K*e))
    sr0/=sqrt(n)
    denom=sqrt(max(1e-9,1-skew*sr+((kurt-1)/4)*sr*sr))
    return round(N.cdf((sr-sr0)*sqrt(n-1)/denom),4)

if __name__ == "__main__":
    records=[]
    for tag in ["bullpod_btc","bullpod_eth"]:
        records += json.loads((BASE/f"phase2_records_{tag}_opt.json").read_text())
    candles_by={}; funding_by={}
    for sym in ["BTCUSDT","ETHUSDT"]:
        candles_by[sym], funding_by[sym] = load_candles(sym)
        print(sym,"candles",len(candles_by[sym]),"funding rows",len(funding_by[sym]),
              "funding range", (funding_by[sym][0]["time"],funding_by[sym][-1]["time"]) if funding_by[sym] else None)
    out={}
    for label,fee,slip in [("1.0x",4.0,1.5),("1.5x",6.0,2.25),("2.0x",8.0,3.0)]:
        cands,trades,events = simulate(records,candles_by,funding_by,fee,slip)
        out[label]={"candidates":len(cands),"stats":stats(trades),"pod_events":events,
                    "by_symbol":{s:stats([t for t in trades if t["symbol"]==s]) for s in ["BTCUSDT","ETHUSDT"]}}
        if label=="1.5x":
            out["trades_1p5x"]=trades
            srt=sorted(trades,key=lambda t:-t["net_r"])
            out["top3_removed"]=stats(srt[3:])
            for K in [1,5,10,20,50]:
                out[f"DSR_K{K}"]=dsr(trades,K)
    print(json.dumps({k:v for k,v in out.items() if k!="trades_1p5x"},indent=2))
    json.dump(out, open(BASE/"bullpod_stage_a_results.json","w"), indent=2)
