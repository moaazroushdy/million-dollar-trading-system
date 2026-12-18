#!/usr/bin/env python3
"""PDCA v13 (Cycle 15, K=31): v11 + B-state 60/30 agreement filter.
Frozen spec PDCA_CYCLE15_PREFLIGHT.md, written before first run.
Zero lookahead, adverse-first intrabar, 1.5x friction + funding."""
import json, statistics as st
from pathlib import Path
from math import sqrt, e
from statistics import NormalDist
from collections import Counter
from datetime import datetime, timezone

CACHE = Path.home()/"workspace/ai-forecast-audit/repo/data/backtest_cache"
OUT = Path.home()/"workspace/million-dollar-system/plan"
SYMS = ["ADA","AVAX","BCH","BTC","DOGE","DOT","ETH","LINK","LTC","NEAR","SOL","XRP"]
BAR_MS = 4*3600*1000
K = 31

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

def candidates(sym, bars, funding, entry_ch, exit_ch):
    atr = atr_wilder(bars)
    hi = [b[2] for b in bars]; lo = [b[3] for b in bars]
    out = []; i = entry_ch; signals = 0
    while i < len(bars)-1:
        if atr[i] is None or atr[i] <= 0:
            i += 1; continue
        direction = 0
        if bars[i][4] > max(hi[i-entry_ch:i]): direction = 1
        elif bars[i][4] < min(lo[i-entry_ch:i]): direction = -1
        if not direction:
            i += 1; continue
        signals += 1
        entry_i = i+1
        entry = bars[entry_i][1]; N = atr[i]; R = 2*N
        stop = entry - direction*R
        exit_i = None; exit_px = None; reason = None
        j = entry_i
        while j < len(bars) and j < entry_i+270:
            b = bars[j]
            if direction == 1 and b[3] <= stop:
                exit_px = min(stop, b[1]) if b[1] < stop else stop
                reason = "STOP_GAP" if b[1] < stop else "STOP"; exit_i = j; break
            if direction == -1 and b[2] >= stop:
                exit_px = max(stop, b[1]) if b[1] > stop else stop
                reason = "STOP_GAP" if b[1] > stop else "STOP"; exit_i = j; break
            if j >= exit_ch:
                if direction == 1 and b[3] <= min(lo[j-exit_ch:j]):
                    exit_px = min(lo[j-exit_ch:j]); reason = "CHANNEL"; exit_i = j; break
                if direction == -1 and b[2] >= max(hi[j-exit_ch:j]):
                    exit_px = max(hi[j-exit_ch:j]); reason = "CHANNEL"; exit_i = j; break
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
                fund_r += -direction*fr/stop_pct
        out.append(dict(symbol=sym, direction=direction, entry_time=t0,
                        signal_time=t0-BAR_MS, exit_time=t1, entry=entry,
                        stop=stop, exit=exit_px, reason=reason,
                        gross_r=gross_r, stop_pct=stop_pct,
                        funding_r=fund_r, bars_held=exit_i-entry_i))
        i = exit_i+1
    return signals, out

def run_portfolio(cands, friction_mult):
    trades = []; skipped_conc = skipped_pod = 0
    cum = hw = 0.0; halved = False; disabled = False
    closed = []
    for c in sorted(cands, key=lambda x: x["entry_time"]):
        for et, nr, _d in sorted([x for x in closed if x[0] <= c["entry_time"]]):
            cum += nr; hw = max(hw, cum)
            if hw-cum >= 25.0: disabled = True
            elif hw-cum >= 15.0: halved = True
        closed = [x for x in closed if x[0] > c["entry_time"]]
        if disabled:
            skipped_pod += 1; continue
        if len(closed) >= 2 or any(x[2] == c["direction"] for x in closed):
            skipped_conc += 1; continue
        fric_r = (0.0011*friction_mult)/c["stop_pct"]
        net_r_trade = c["gross_r"] + c["funding_r"] - fric_r
        w = 0.5 if c["direction"] == 1 else 1.0
        if halved: w *= 0.5
        net_r = w * net_r_trade
        t = dict(c, net_r=net_r, net_r_trade=net_r_trade, weight=w,
                 friction_r=fric_r, risk_pct=w*0.25, equity_pct=net_r*0.25)
        trades.append(t); closed.append((c["exit_time"], net_r, c["direction"]))
    return trades, skipped_conc, skipped_pod, disabled, halved

def dsr(trades, K=K):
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
    weeks = Counter(datetime.fromtimestamp(t["entry_time"]/1000, timezone.utc).strftime("%G-W%V") for t in trades)
    return dict(
        trades=len(rs), win_pct=round(100*len(wins)/len(rs),1) if rs else None,
        total_r=round(sum(rs),3), e_r=round(st.mean(rs),4) if rs else None,
        pf=round(sum(wins)/abs(sum(losses)),3) if losses and sum(losses) else None,
        payoff=round(st.mean(wins)/abs(st.mean(losses)),3) if wins and losses else None,
        avg_win=round(st.mean(wins),3) if wins else None,
        avg_loss=round(st.mean(losses),3) if losses else None,
        max_dd_r=round(dd,3), dsr_k31=dsr(trades),
        top3_removal_e=round((sum(rs)-sum(top3))/(len(rs)-3),4) if len(rs)>3 else None,
        top3_r=[round(x,3) for x in top3],
        max_single_loss_equity_pct=round(abs(min(t["equity_pct"] for t in trades)),3) if trades else None,
        exits=dict(Counter(t["reason"] for t in trades)),
        long_trades=sum(1 for t in trades if t["direction"]==1),
        short_trades=sum(1 for t in trades if t["direction"]==-1),
        long_r=round(sum(t["net_r"] for t in trades if t["direction"]==1),3),
        short_r=round(sum(t["net_r"] for t in trades if t["direction"]==-1),3),
        weeks_with_trades=len(weeks),
        max_trades_one_week=max(weeks.values()) if weeks else 0,
        effective_sample_week=round(len(trades)**2/sum(v*v for v in weeks.values()),2) if weeks else None,
    )

if __name__ == "__main__":
    a_cands, b_by_sym, funnel = [], {}, {}
    for sym in SYMS:
        bars, funding = load_bars(sym)
        sig_a, ca = candidates(sym, bars, funding, 120, 60)
        sig_b, cb = candidates(sym, bars, funding, 60, 30)
        b_by_sym[sym] = cb
        a_cands += ca
        funnel[sym] = dict(bars_4h=len(bars), a_signals=sig_a, a_candidates=len(ca),
                           b_signals=sig_b, b_candidates=len(cb))
        print(sym, funnel[sym], flush=True)

    # Internal validity: unfiltered A must reproduce v11 exactly
    base_trades, base_skip, _, _, _ = run_portfolio(a_cands, 1.5)
    base = stats(base_trades)
    print("BASELINE v11 replay:", base["trades"], base["e_r"], base["total_r"],
          "candidates", len(a_cands), "skipped_cap", base_skip)
    assert len(a_cands) == 457 and base["trades"] == 69 and abs(base["e_r"] - 0.4307) < 0.001, \
        "baseline does not reproduce v11 - abort, v13 numbers invalid"

    # B-state agreement filter (frozen definition)
    kept, dropped = [], []
    for c in a_cands:
        agree = any(b["direction"] == c["direction"]
                    and b["signal_time"] <= c["signal_time"] < b["exit_time"]
                    for b in b_by_sym[c["symbol"]])
        (kept if agree else dropped).append(c)
    print(f"filter: kept {len(kept)} dropped {len(dropped)} of {len(a_cands)} A candidates")
    print("dropped by direction:", dict(Counter(c["direction"] for c in dropped)))
    print("kept by direction:", dict(Counter(c["direction"] for c in kept)))

    result = dict(k=K, funnel=funnel, a_candidates=len(a_cands),
                  kept=len(kept), dropped=len(dropped),
                  baseline_v11_replay=base, variants={})
    for mult in (1.0, 1.5, 2.0):
        trades, sk_c, sk_p, dis, halv = run_portfolio(kept, mult)
        s = stats(trades)
        s.update(skipped_correlation=sk_c, skipped_pod_disabled=sk_p,
                 pod_disabled=dis, pod_halved=halv)
        per = {}
        for sym in SYMS:
            tt = [t for t in trades if t["symbol"] == sym]
            if tt: per[sym] = dict(trades=len(tt), total_r=round(sum(t["net_r"] for t in tt),3))
        s["per_symbol"] = per
        result["variants"][str(mult)] = s
        if mult == 1.5:
            result["trades_1_5x"] = [{k: t[k] for k in
                ("symbol","direction","entry_time","exit_time","entry","stop","exit",
                 "reason","net_r","net_r_trade","weight","gross_r","friction_r",
                 "funding_r","bars_held")} for t in trades]
    (OUT/"PDCA_V13_STAGE_A_RESULTS.json").write_text(json.dumps(result, indent=1))
    print(json.dumps(result["variants"], indent=1))
