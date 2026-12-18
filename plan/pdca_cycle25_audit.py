#!/usr/bin/env python3
"""Cycle 25 non-K parity audit: Stage B runner vs frozen v11 sim semantics.
Own reimplementation of ATR; reads cache JSON as data; fetches OKX public."""
import json, urllib.request, itertools, statistics as st
from pathlib import Path

CACHE = Path.home() / "workspace/ai-forecast-audit/repo/data/backtest_cache"
SYMS = ["ADA","AVAX","BCH","BTC","DOGE","DOT","ETH","LINK","LTC","NEAR","SOL","XRP"]
BAR_MS = 4*3600*1000

def load_4h(sym):
    d = json.loads((CACHE/f"{sym}USDT-15m-history-bundle.json").read_text())
    bars = {}
    for c in d["candles"]:
        k = c["time"]//BAR_MS
        b = bars.get(k)
        if b is None:
            bars[k] = [k*BAR_MS, c["open"], c["high"], c["low"], c["close"]]
        else:
            b[2] = max(b[2], c["high"]); b[3] = min(b[3], c["low"]); b[4] = c["close"]
    return [bars[k] for k in sorted(bars)]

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

def okx_bars(sym):
    url = f"https://www.okx.com/api/v5/market/candles?instId={sym}-USDT&bar=4H&limit=300"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.loads(r.read())
    rows = [[int(c[0]), float(c[1]), float(c[2]), float(c[3]), float(c[4]), c[8]=="1"]
            for c in d["data"]]
    return sorted(rows)

out = {}
# 1) ATR truncation: full-history vs runner's 300-bar window, every bar
worst = []
for sym in SYMS:
    bars = load_4h(sym)
    full = atr_wilder(bars)
    diffs = []
    for i in range(300, len(bars)):
        win = atr_wilder(bars[i-299:i+1])[-1]  # runner sees last 300 incl signal
        if full[i] and win:
            diffs.append(abs(win-full[i])/full[i])
    worst.append((sym, len(bars), max(diffs), st.mean(diffs)))
    print(sym, "bars", len(bars), "ATR rel diff max %.3e mean %.3e" % (max(diffs), st.mean(diffs)))
out["atr_truncation"] = [dict(sym=s, bars=n, max_rel=mx, mean_rel=mn) for s,n,mx,mn in worst]

# 2) OKX vs cache OHLC on overlapping bars
src = {}
for sym in SYMS:
    cache = {b[0]: b for b in load_4h(sym)}
    try:
        okx = okx_bars(sym)
    except Exception as e:
        src[sym] = dict(error=str(e)); print(sym, "OKX error", e); continue
    ov = [b for b in okx if b[0] in cache]
    if ov:
        rel = [abs(b[j]-cache[b[0]][j])/cache[b[0]][j] for b in ov for j in (1,2,3,4)]
        src[sym] = dict(overlap=len(ov), max_rel=max(rel), mean_rel=st.mean(rel),
                        cache_last=max(cache), okx_first=okx[0][0], okx_last=okx[-1][0])
    else:
        src[sym] = dict(overlap=0, cache_last=max(cache), okx_first=okx[0][0])
    print(sym, src[sym])
out["okx_vs_cache"] = src

# 3) same-bar ordering: sim stable sort over SYMS-grouped cands vs runner sorted()
out["syms_is_sorted"] = SYMS == sorted(SYMS)
print("SYMS sorted:", out["syms_is_sorted"])

# 4) latch ordering: brute-force search for exit sequences (pod-R) where
# chronological vs permuted processing differ in halve(>=15) trigger
def latch(seq, cum0=0.0, hw0=0.0):
    cum, hw, hit = cum0, hw0, False
    for x in seq:
        cum += x; hw = max(hw, cum)
        if hw-cum >= 15: hit = True
    return hit
found = None
vals = [x/2 for x in range(-40, 41, 2)]
for n in (3, 4):
    for seq in itertools.product(vals, repeat=n):
        base = latch(seq)
        if any(latch(p) != base for p in set(itertools.permutations(seq))):
            found = seq; break
    if found: break
out["latch_order_counterexample"] = found
print("latch counterexample:", found)

Path(__file__).with_name("PDCA_CYCLE25_RESULTS.json").write_text(json.dumps(out, indent=1))
print("written PDCA_CYCLE25_RESULTS.json")
