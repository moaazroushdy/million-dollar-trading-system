#!/usr/bin/env python3
"""PDCA v14 (Cycle 17, K=32): v11 identical + universe expansion w/ frozen DQ gate.
Spec PDCA_CYCLE17_PREFLIGHT.md frozen before execution. Reuses v11 sim functions
unchanged (candidates/run_portfolio/stats); only universe + DQ gate are new."""
import json, statistics as st, sys
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
sys.path.insert(0, str(Path(__file__).parent))
import pdca_v11_sim as v11

CACHE = v11.CACHE
OUT = v11.OUT
ORIG = v11.SYMS
BAR_MS = v11.BAR_MS

def dq(sym, btc_bars):
    bars, funding = v11.load_bars(sym)
    gaps = [bars[i+1][0]-bars[i][0] for i in range(len(bars)-1)]
    sane = sum(1 for b in bars if b[2] >= max(b[1], b[4]) >= min(b[1], b[4]) >= b[3] and b[3] > 0)
    d = dict(bars_4h=len(bars), coverage_vs_btc=round(len(bars)/btc_bars, 4),
             max_gap_days=round(max(gaps)/86400000, 2) if gaps else None,
             ohlc_sane_pct=round(100*sane/len(bars), 3) if bars else 0,
             funding_rows=len(funding),
             first_bar=datetime.fromtimestamp(bars[0][0]/1000, timezone.utc).isoformat() if bars else None,
             last_bar=datetime.fromtimestamp(bars[-1][0]/1000, timezone.utc).isoformat() if bars else None)
    # funding: identical treatment to v11 (where present); see preflight addendum
    d["pass"] = (d["bars_4h"] >= 4000 and d["coverage_vs_btc"] >= 0.90
                 and (d["max_gap_days"] or 999) <= 7 and d["ohlc_sane_pct"] >= 99.9)
    return d, bars, funding

def run(syms):
    all_cands, funnel = [], {}
    for sym in syms:
        bars, funding = v11.load_bars(sym)
        sig, cands = v11.candidates(sym, bars, funding)
        funnel[sym] = dict(bars_4h=len(bars), signals=sig, candidates=len(cands),
                           funding_rows=len(funding))
        all_cands += cands
    out = dict(funnel=funnel, total_candidates=len(all_cands), variants={})
    for mult in (1.0, 1.5, 2.0):
        trades, sk_c, sk_p, dis, halv = v11.run_portfolio(all_cands, mult)
        s = v11.stats(trades)
        s["dsr_k32"] = v11.dsr(trades, K=32)
        s.update(skipped_correlation=sk_c, skipped_pod_disabled=sk_p,
                 pod_disabled=dis, pod_halved=halv)
        per = {}
        for sym in syms:
            tt = [t for t in trades if t["symbol"] == sym]
            if tt: per[sym] = dict(trades=len(tt), total_r=round(sum(t["net_r"] for t in tt), 3))
        s["per_symbol"] = per
        weeks = Counter(datetime.fromtimestamp(t["entry_time"]/1000, timezone.utc).strftime("%G-W%V") for t in trades)
        s["weeks_with_trades"] = len(weeks)
        s["effective_sample_week"] = round(len(trades)**2/sum(v*v for v in weeks.values()), 2) if weeks else None
        out["variants"][str(mult)] = s
        if mult == 1.5:
            out["trades_1_5x"] = [{k: t[k] for k in
                ("symbol","direction","entry_time","exit_time","entry","stop","exit","reason","net_r","net_r_trade","weight","gross_r","friction_r","funding_r","bars_held")} for t in trades]
    return out

if __name__ == "__main__":
    # validity: v11 replay must reproduce exactly
    base = run(ORIG)
    b = base["variants"]["1.5"]
    print("v11 replay", b["trades"], b["e_r"], b["total_r"], flush=True)
    assert b["trades"] == 69 and abs(b["e_r"] - 0.4307) < 1e-3 and abs(b["total_r"] - 29.72) < 0.01, "VALIDITY FAIL"

    extra = sorted(p.name.replace("USDT-15m-history-bundle.json", "")
                   for p in CACHE.glob("*USDT-15m-history-bundle.json"))
    extra = [s for s in extra if s not in ORIG]
    btc_bars = len(v11.load_bars("BTC")[0])
    dq_all, included, excluded = {}, [], {}
    for sym in ORIG + extra:
        d, _, _ = dq(sym, btc_bars)
        dq_all[sym] = d
        print("DQ", sym, d, flush=True)
        if sym in ORIG:
            continue
        if d["pass"]: included.append(sym)
        else: excluded[sym] = d
    universe = ORIG + included
    print("universe", universe, "excluded", list(excluded), flush=True)
    res = run(universe)
    s = res["variants"]["1.5"]
    worst_cell = min((v["total_r"] for v in s["per_symbol"].values()), default=None)
    decision = dict(
        fills_ge_90=s["trades"] >= 90, e_ge_035=s["e_r"] >= 0.35,
        pf_ge_15=s["pf"] >= 1.5, payoff_ge_4=s["payoff"] >= 4,
        top3_gt_m005=s["top3_removal_e"] > -0.05,
        no_cell_lt_m5=(worst_cell is not None and worst_cell >= -5),
        maxdd_le_10=s["max_dd_r"] <= 10)
    result = dict(cycle=17, K=32, universe=universe, included_extra=included,
                  excluded_extra=list(excluded), dq=dq_all,
                  v11_replay=dict(trades=b["trades"], e_r=b["e_r"], total_r=b["total_r"]),
                  worst_cell_r=worst_cell, decision_checks=decision,
                  champion=all(decision.values()), **res)
    (OUT/"PDCA_V14_STAGE_A_RESULTS.json").write_text(json.dumps(result, indent=1))
    print(json.dumps({k: result[k] for k in ("universe","included_extra","excluded_extra","worst_cell_r","decision_checks","champion")}, indent=1))
    print(json.dumps(res["variants"], indent=1))
