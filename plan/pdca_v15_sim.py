#!/usr/bin/env python3
"""PDCA v15 (Cycle 18, K=33): v11 identical + cap max3/2-per-direction, weights x2/3.
Spec PDCA_CYCLE18_PREFLIGHT.md frozen before execution. Reuses v11 candidates/stats;
portfolio loop copied with cap/scale parameters only. Validity: cap2/1 scale1 = v11 exact."""
import json, statistics as st, sys
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
sys.path.insert(0, str(Path(__file__).parent))
import pdca_v11_sim as v11

OUT = v11.OUT

def run_portfolio_cap(cands, friction_mult, max_total, max_per_dir, scale):
    trades = []; skipped_conc = skipped_pod = 0
    cum = hw = 0.0; halved = False; disabled = False
    closed = []
    for c in sorted(cands, key=lambda x: x["entry_time"]):
        for et, nr, _d in sorted([x for x in closed if x[0] <= c["entry_time"]]):
            cum += nr; hw = max(hw, cum)
            if hw - cum >= 25.0: disabled = True
            elif hw - cum >= 15.0: halved = True
        closed = [x for x in closed if x[0] > c["entry_time"]]
        if disabled:
            skipped_pod += 1; continue
        if len(closed) >= max_total or sum(1 for x in closed if x[2] == c["direction"]) >= max_per_dir:
            skipped_conc += 1; continue
        fric_r = (0.0011 * friction_mult) / c["stop_pct"]
        net_r_trade = c["gross_r"] + c["funding_r"] - fric_r
        w = (0.5 if c["direction"] == 1 else 1.0) * scale
        if halved: w *= 0.5
        net_r = w * net_r_trade
        t = dict(c, net_r=net_r, net_r_trade=net_r_trade, weight=w,
                 friction_r=fric_r, risk_pct=w * 0.25, equity_pct=net_r * 0.25)
        trades.append(t); closed.append((c["exit_time"], net_r, c["direction"]))
    return trades, skipped_conc, skipped_pod, disabled, halved

def summarize(all_cands, max_total, max_per_dir, scale, K):
    out = {}
    for mult in (1.0, 1.5, 2.0):
        trades, sk_c, sk_p, dis, halv = run_portfolio_cap(all_cands, mult, max_total, max_per_dir, scale)
        s = v11.stats(trades)
        rs = [t["net_r"] for t in trades]
        sd = st.pstdev(rs) if len(rs) > 1 else None
        s["sd"] = round(sd, 4) if sd else None
        s["se"] = round(sd / len(rs) ** 0.5, 4) if sd else None
        s["e_over_se"] = round(st.mean(rs) / (sd / len(rs) ** 0.5), 3) if sd else None
        s[f"dsr_k{K}"] = v11.dsr(trades, K=K)
        s.update(skipped_correlation=sk_c, skipped_pod_disabled=sk_p, pod_disabled=dis, pod_halved=halv)
        per = {}
        for sym in v11.SYMS:
            tt = [t for t in trades if t["symbol"] == sym]
            if tt: per[sym] = dict(trades=len(tt), total_r=round(sum(t["net_r"] for t in tt), 3))
        s["per_symbol"] = per
        weeks = Counter(datetime.fromtimestamp(t["entry_time"] / 1000, timezone.utc).strftime("%G-W%V") for t in trades)
        s["weeks_with_trades"] = len(weeks)
        s["effective_sample_week"] = round(len(trades) ** 2 / sum(v * v for v in weeks.values()), 2) if weeks else None
        ordered = sorted(trades, key=lambda x: x["entry_time"])
        n = len(ordered); thirds = []
        for a, b in ((0, n // 3), (n // 3, 2 * n // 3), (2 * n // 3, n)):
            seg = [t["net_r"] for t in ordered[a:b]]
            thirds.append(round(st.mean(seg), 4) if seg else None)
        s["thirds_e"] = thirds
        out[str(mult)] = s
        if mult == 1.5:
            out["trades_1_5x"] = [{k: t[k] for k in
                ("symbol", "direction", "entry_time", "exit_time", "entry", "stop", "exit", "reason",
                 "net_r", "net_r_trade", "weight", "gross_r", "friction_r", "funding_r", "bars_held")} for t in trades]
    return out

if __name__ == "__main__":
    all_cands, funnel = [], {}
    for sym in v11.SYMS:
        bars, funding = v11.load_bars(sym)
        sig, cands = v11.candidates(sym, bars, funding)
        funnel[sym] = dict(bars_4h=len(bars), signals=sig, candidates=len(cands), funding_rows=len(funding))
        all_cands += cands
    print("candidates", len(all_cands), flush=True)
    base = summarize(all_cands, 2, 1, 1.0, 33)
    b = base["1.5"]
    print("v11 replay", b["trades"], b["e_r"], b["total_r"], b["e_over_se"], b["effective_sample_week"], flush=True)
    assert b["trades"] == 69 and abs(b["e_r"] - 0.4307) < 1e-3 and abs(b["total_r"] - 29.72) < 0.01, "VALIDITY FAIL"
    res = summarize(all_cands, 3, 2, 2 / 3, 33)
    s = res["1.5"]
    worst_cell = min((v["total_r"] for v in s["per_symbol"].values()), default=None)
    decision = dict(
        fills_ge_90=s["trades"] >= 90, total_ge_2972=s["total_r"] >= 29.72,
        e_over_se_ge_106=s["e_over_se"] >= 1.06, eff_sample_ge_50=s["effective_sample_week"] >= 50,
        pf_ge_15=s["pf"] >= 1.5, payoff_ge_4=s["payoff"] >= 4,
        maxdd_le_8=s["max_dd_r"] <= 8.0, top3_gt_m010=s["top3_removal_e"] > -0.10,
        no_cell_lt_m5=(worst_cell is not None and worst_cell >= -5))
    result = dict(cycle=18, K=33, mechanism="cap max3/2-per-dir, weights x2/3",
                  funnel=funnel, total_candidates=len(all_cands),
                  v11_replay={k: b[k] for k in ("trades", "e_r", "total_r", "e_over_se", "effective_sample_week")},
                  worst_cell_r=worst_cell, decision_checks=decision,
                  champion=all(decision.values()), variants={k: res[k] for k in ("1.0", "1.5", "2.0")},
                  trades_1_5x=res["trades_1_5x"])
    (OUT / "PDCA_V15_STAGE_A_RESULTS.json").write_text(json.dumps(result, indent=1))
    print(json.dumps({k: result[k] for k in ("worst_cell_r", "decision_checks", "champion")}, indent=1))
    print(json.dumps(result["variants"], indent=1))
