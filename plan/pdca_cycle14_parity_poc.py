#!/usr/bin/env python3
"""Cycle 14 parity POC: sim candidate semantics vs runner every-bar semantics.
Same cache, same costs/sizing/cap. K unchanged (audit, not a hypothesis)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path.home()/"workspace/million-dollar-system/plan"))
import pdca_v11_sim as sim

# ---- A: sim path ----
all_cands = []; data = {}
for sym in sim.SYMS:
    bars, funding = sim.load_bars(sym)
    data[sym] = (bars, funding)
    _, cands = sim.candidates(sym, bars, funding)
    all_cands += cands
trades_a, sk_c, sk_p, _, _ = sim.run_portfolio(all_cands, 1.5)
stats_a = sim.stats(trades_a)

# ---- B: runner-style bar-by-bar ----
# Align symbols on bar time; each symbol independent index pointer.
# Runner order per run: exits first, then entries from last closed bar.
# Replay: at each bar t (signal bar), first settle exits of open positions
# whose exit bar <= t (exit computed at entry, adverse-first, as sim),
# then evaluate breakout signals at t for symbols not open, cap-checked
# against currently open, fill at t+1 open.
def hypothetical_exit(sym, bars, funding, i, direction):
    """Identical exit math to sim.candidates for a signal at bar i."""
    atr = data[sym][2][i]
    entry_i = i + 1
    entry = bars[entry_i][1]; R = 2 * atr; stop = entry - direction * R
    hi = data[sym][3]; lo = data[sym][4]
    exit_i = exit_px = reason = None
    j = entry_i
    while j < len(bars) and j < entry_i + 270:
        b = bars[j]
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
        exit_i = min(entry_i + 270, len(bars) - 1)
        exit_px = bars[exit_i][4]
        reason = "TIME45D" if exit_i == entry_i + 270 else "END_DATA"
    gross_r = direction * (exit_px - entry) / R
    stop_pct = R / entry
    fund_r = sum(-direction * fr / stop_pct for ft, fr in funding
                 if bars[entry_i][0] <= ft <= bars[exit_i][0])
    return dict(symbol=sym, direction=direction, entry_time=bars[entry_i][0],
                exit_time=bars[exit_i][0], entry=entry, stop=stop,
                exit=exit_px, reason=reason, gross_r=gross_r,
                stop_pct=stop_pct, funding_r=fund_r,
                bars_held=exit_i - entry_i)

for sym in sim.SYMS:
    bars, funding = data[sym]
    data[sym] = (bars, funding, sim.atr_wilder(bars),
                 [b[2] for b in bars], [b[3] for b in bars])

# timeline: all bar times
times = sorted({b[0] for sym in sim.SYMS for b in data[sym][0]})
idx = {sym: {b[0]: i for i, b in enumerate(data[sym][0])} for sym in sim.SYMS}

open_pos = []   # dicts with exit_time, direction, symbol, net pod_r precomputed
trades_b = []
cum = hw = 0.0; halved = disabled = False
signals_b = skipped_cap_b = 0
for t in times:
    # exits first: settle positions exiting at or before this signal bar
    still = []
    for p in open_pos:
        if p["exit_time"] <= t:
            cum += p["net_r"]; hw = max(hw, cum)
            if hw - cum >= 25: disabled = True
            elif hw - cum >= 15: halved = True
            trades_b.append(p)
        else:
            still.append(p)
    open_pos = still
    # entries: breakout on bar t, fill next bar open
    for sym in sorted(sim.SYMS):  # runner sorts signals by symbol
        bars, funding, atr, hi, lo = data[sym]
        i = idx[sym].get(t)
        if i is None or i < 120 or i >= len(bars) - 1:
            continue
        if atr[i] is None or atr[i] <= 0:
            continue
        d = 0
        if bars[i][4] > max(hi[i-120:i]): d = 1
        elif bars[i][4] < min(lo[i-120:i]): d = -1
        if not d:
            continue
        signals_b += 1
        if disabled or len(open_pos) >= 2 or \
           any(p["direction"] == d for p in open_pos) or \
           any(p["symbol"] == sym for p in open_pos):
            skipped_cap_b += 1
            continue
        c = hypothetical_exit(sym, bars, funding, i, d)
        fric_r = 0.00165 / c["stop_pct"]
        net_trade = c["gross_r"] + c["funding_r"] - fric_r
        w = 0.5 if d == 1 else 1.0
        if halved: w *= 0.5
        c.update(net_r=w * net_trade, net_r_trade=net_trade, weight=w,
                 friction_r=fric_r, risk_pct=w * 0.25,
                 equity_pct=w * net_trade * 0.25)
        open_pos.append(c)
trades_b += open_pos
stats_b = sim.stats(trades_b)

key = lambda t: (t["symbol"], t["entry_time"])
set_a = {key(t) for t in trades_a}; set_b = {key(t) for t in trades_b}
only_b = [t for t in trades_b if key(t) not in set_a]
only_a = [t for t in trades_a if key(t) not in set_b]
out = dict(
    sim=dict(fills=stats_a["trades"], e_r=stats_a["e_r"],
             total_r=stats_a["total_r"], pf=stats_a["pf"],
             max_dd=stats_a["max_dd_r"], candidates=len(all_cands),
             skipped_cap=sk_c),
    runner_style=dict(fills=stats_b["trades"], e_r=stats_b["e_r"],
                      total_r=stats_b["total_r"], pf=stats_b["pf"],
                      max_dd=stats_b["max_dd_r"], signals=signals_b,
                      skipped_cap=skipped_cap_b),
    overlap=len(set_a & set_b),
    runner_only_fills=len(only_b),
    runner_only_pod_r=round(sum(t["net_r"] for t in only_b), 3),
    sim_only_fills=len(only_a),
    sim_only_pod_r=round(sum(t["net_r"] for t in only_a), 3),
    e_diff=round(stats_b["e_r"] - stats_a["e_r"], 4),
    runner_only_detail=[dict(symbol=t["symbol"], direction=t["direction"],
                             entry_time=t["entry_time"],
                             net_r=round(t["net_r"], 3), reason=t["reason"])
                        for t in sorted(only_b, key=lambda x: x["entry_time"])],
)
print(json.dumps(out, indent=1))
Path.home().joinpath(
    "workspace/million-dollar-system/plan/PDCA_CYCLE14_PARITY_RESULTS.json"
).write_text(json.dumps(out, indent=1))
