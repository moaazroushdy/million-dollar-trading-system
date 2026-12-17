#!/usr/bin/env python3
"""PDCA v10 Turtle (v5 mechanism, slot-allocation ranking by breakout strength) sim — frozen spec PDCA_V10_PREFLIGHT.md.
Written before first run. Zero lookahead, adverse-first intrabar."""
import json, statistics as st
from pathlib import Path
from math import sqrt, e
from statistics import NormalDist
from collections import Counter, defaultdict
from datetime import datetime, timezone

CACHE = Path.home()/"workspace/ai-forecast-audit/repo/data/backtest_cache"
OUT = Path.home()/"workspace/million-dollar-system/plan"
SYMS = ["ADA","AVAX","BCH","BTC","DOGE","DOT","ETH","LINK","LTC","NEAR","SOL","XRP"]
BAR_MS = 4*3600*1000

def load_bars(sym):
    d = json.loads((CACHE/f"{sym}USDT-15m-history-bundle.json").read_text())
    bars = {}
    for c in d["candles"]:
        k = c["time"]//BAR_MS
        b = bars.get(k)
        if b is None:
            bars[k] = [k*BAR_MS, c["open"], c["high"], c["low"], c["close"]]
        else:
            b[2] = max(b[2], c["high"]); b[3] = min(b[3], c["low"]); b[4] = c["close"]
    funding = [(f["time"], f["funding_rate"]) for f in d.get("funding", [])]
    return [bars[k] for k in sorted(bars)], funding

def atr_wilder(bars, n=20):
    atr = [None]*len(bars); trs = []
    for i, b in enumerate(bars):
        pc = bars[i-1][4] if i else b[4]
        tr = max(b[2]-b[3], abs(b[2]-pc), abs(b[3]-pc))
        if i < n:
            trs.append(tr)
            if i == n-1: atr[i] = sum(trs)/n
        else:
            atr[i] = (atr[i-1]*(n-1)+tr)/n
    return atr

def candidates(sym, bars, funding):
    atr = atr_wilder(bars)
    hi = [b[2] for b in bars]; lo = [b[3] for b in bars]
    out = []; i = 120; signals = 0
    while i < len(bars)-1:
        if atr[i] is None or atr[i] <= 0:
            i += 1; continue
        direction = 0
        if bars[i][4] > max(hi[i-120:i]): direction = 1
        elif bars[i][4] < min(lo[i-120:i]): direction = -1
        if not direction:
            i += 1; continue
        signals += 1
        strength = ((bars[i][4]-max(hi[i-120:i]))/atr[i] if direction==1
                    else (min(lo[i-120:i])-bars[i][4])/atr[i])
        entry_i = i+1
        entry = bars[entry_i][1]; N = atr[i]; R = 2*N
        stop = entry - direction*R
        exit_i = None; exit_px = None; reason = None
        j = entry_i
        while j < len(bars) and j < entry_i+270:
            b = bars[j]
            # adverse-first: hard stop before channel exit
            if direction == 1 and b[3] <= stop:
                exit_px = min(stop, b[1]) if b[1] < stop else stop
                reason = "STOP_GAP" if b[1] < stop else "STOP"; exit_i = j; break
            if direction == -1 and b[2] >= stop:
                exit_px = max(stop, b[1]) if b[1] > stop else stop
                reason = "STOP_GAP" if b[1] > stop else "STOP"; exit_i = j; break
            if j >= 60:
                if direction == 1 and b[3] <= min(lo[j-60:j]):
                    exit_px = min(lo[j-60:j]); reason = "CHANNEL"; exit_i = j; break
                if direction == -1 and b[2] >= max(hi[j-60:j]):
                    exit_px = max(hi[j-60:j]); reason = "CHANNEL"; exit_i = j; break
            j += 1
        if exit_i is None:
            exit_i = min(entry_i+270, len(bars)-1)
            exit_px = bars[exit_i][4]
            reason = "TIME45D" if exit_i == entry_i+270 else "END_DATA"
        gross_r = direction*(exit_px-entry)/R
        stop_pct = R/entry
        fund_r = 0.0
        t0, t1 = bars[entry_i][0], bars[exit_i][0]
        for ft, fr in funding:
            if t0 <= ft <= t1:
                fund_r += -direction*fr/stop_pct  # long pays positive funding
        out.append(dict(symbol=sym, direction=direction, entry_time=t0,
                        exit_time=t1, entry=entry, stop=stop, exit=exit_px,
                        reason=reason, gross_r=gross_r, stop_pct=stop_pct,
                        funding_r=fund_r, bars_held=exit_i-entry_i, strength=strength))
        i = exit_i+1  # flat before next signal
    return signals, out

def run_portfolio(cands, friction_mult):
    # friction: 11bps round trip at 1x (fee4+slip1.5 /side), spec 1.5x=16.5bps
    trades = []; skipped_conc = skipped_pod = skipped_rank = 0
    cum = hw = 0.0; halved = False; disabled = False
    closed = []  # (exit_time, net_r, direction)
    # v10 ranking: within same entry_time bar, per direction strongest
    # breakout first (ties alphabetical); weaker same-bar same-direction
    # candidates skipped_ranking once slot taken by stronger same-bar rival
    ordered = sorted(cands, key=lambda x: (x["entry_time"], x["direction"],
                                           -x["strength"], x["symbol"]))
    bar_filled = {}  # (entry_time, direction) -> True
    for c in ordered:
        # settle closed trades before this entry for pod state
        for et, nr, _d in sorted([x for x in closed if x[0] <= c["entry_time"]]):
            cum += nr; hw = max(hw, cum)
            if hw-cum >= 25.0: disabled = True
            elif hw-cum >= 15.0: halved = True
        closed = [x for x in closed if x[0] > c["entry_time"]]
        if disabled:
            skipped_pod += 1; continue
        if bar_filled.get((c["entry_time"], c["direction"])):
            skipped_rank += 1; continue
        if len(closed) >= 2 or any(x[2] == c["direction"] for x in closed):
            skipped_conc += 1; continue
        fric_r = (0.0011*friction_mult)/c["stop_pct"]
        net_r = c["gross_r"] + c["funding_r"] - fric_r
        risk_pct = 0.125 if halved else 0.25
        t = dict(c, net_r=net_r, friction_r=fric_r, risk_pct=risk_pct,
                 equity_pct=net_r*risk_pct)
        trades.append(t); closed.append((c["exit_time"], net_r, c["direction"]))
        bar_filled[(c["entry_time"], c["direction"])] = True
    return trades, skipped_conc, skipped_pod, disabled, halved, skipped_rank

def dsr(trades, K=28):
    rs = [t["net_r"] for t in trades]; n = len(rs)
    if n < 3: return None
    m = st.mean(rs); sd = st.pstdev(rs)
    if sd == 0: return None
    sr = m/sd; skew = sum(((x-m)/sd)**3 for x in rs)/n
    kurt = sum(((x-m)/sd)**4 for x in rs)/n
    Nd = NormalDist(); g = 0.5772156649
    sr0 = ((1-g)*Nd.inv_cdf(1-1/K)+g*Nd.inv_cdf(1-1/(K*e)))/sqrt(n)
    denom = sqrt(max(1e-9, 1-skew*sr+((kurt-1)/4)*sr*sr))
    return round(Nd.cdf((sr-sr0)*sqrt(n-1)/denom), 4)

def stats(trades):
    rs = [t["net_r"] for t in trades]
    wins = [r for r in rs if r > 0]; losses = [r for r in rs if r <= 0]
    cum = hw = dd = 0.0
    for t in sorted(trades, key=lambda x: x["exit_time"]):
        cum += t["net_r"]; hw = max(hw, cum); dd = max(dd, hw-cum)
    top3 = sorted(rs, reverse=True)[:3]
    return dict(
        trades=len(rs), win_pct=round(100*len(wins)/len(rs),1) if rs else None,
        total_r=round(sum(rs),3), e_r=round(st.mean(rs),4) if rs else None,
        pf=round(sum(wins)/abs(sum(losses)),3) if losses and sum(losses) else None,
        payoff=round(st.mean(wins)/abs(st.mean(losses)),3) if wins and losses else None,
        avg_win=round(st.mean(wins),3) if wins else None,
        avg_loss=round(st.mean(losses),3) if losses else None,
        max_dd_r=round(dd,3), dsr_k28=dsr(trades),
        top3_removal_e=round((sum(rs)-sum(top3))/(len(rs)-3),4) if len(rs)>3 else None,
        max_single_loss_equity_pct=round(abs(min(t["equity_pct"] for t in trades)),3) if trades else None,
        exits=dict(Counter(t["reason"] for t in trades)),
        long_trades=sum(1 for t in trades if t["direction"]==1),
        short_trades=sum(1 for t in trades if t["direction"]==-1),
        long_r=round(sum(t["net_r"] for t in trades if t["direction"]==1),3),
        short_r=round(sum(t["net_r"] for t in trades if t["direction"]==-1),3),
    )

if __name__ == "__main__":
    all_cands = []; funnel = {}
    for sym in SYMS:
        bars, funding = load_bars(sym)
        sig, cands = candidates(sym, bars, funding)
        funnel[sym] = dict(bars_4h=len(bars), signals=sig, candidates=len(cands),
                           funding_rows=len(funding))
        all_cands += cands
        print(sym, funnel[sym], flush=True)
    result = dict(funnel=funnel, total_candidates=len(all_cands), variants={})
    for mult in (1.0, 1.5, 2.0):
        trades, sk_c, sk_p, dis, halv, sk_r = run_portfolio(all_cands, mult)
        s = stats(trades)
        s.update(skipped_correlation=sk_c, skipped_pod_disabled=sk_p, skipped_ranking=sk_r,
                 pod_disabled=dis, pod_halved=halv)
        per = {}
        for sym in SYMS:
            tt = [t for t in trades if t["symbol"]==sym]
            if tt: per[sym] = dict(trades=len(tt), total_r=round(sum(t["net_r"] for t in tt),3))
        s["per_symbol"] = per
        weeks = Counter(datetime.fromtimestamp(t["entry_time"]/1000, timezone.utc).strftime("%G-W%V") for t in trades)
        s["weeks_with_trades"] = len(weeks)
        s["max_trades_one_week"] = max(weeks.values()) if weeks else 0
        s["effective_sample_week"] = round(len(trades)**2/sum(v*v for v in weeks.values()),2) if weeks else None
        result["variants"][str(mult)] = s
        if mult == 1.5:
            result["trades_1_5x"] = [{k: t[k] for k in
                ("symbol","direction","entry_time","exit_time","entry","stop","exit","reason","net_r","gross_r","friction_r","funding_r","bars_held","strength")} for t in trades]
    (OUT/"PDCA_V10_STAGE_A_RESULTS.json").write_text(json.dumps(result, indent=1))
    print(json.dumps(result["variants"], indent=1))
