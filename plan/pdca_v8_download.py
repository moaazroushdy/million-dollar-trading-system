#!/usr/bin/env python3
"""PDCA v8 universe expansion download — same window as existing 12 bundles.
Window: 2024-11-29T06:15Z .. 2026-12-15T06:00Z (746d), 15m, Binance Vision spot proxy."""
import json, time, urllib.request, pathlib, datetime
SYMS = ["TRX","APT","ARB","OP","INJ","SUI","SEI","TIA","FIL","ATOM","UNI","ETC"]
START = int(datetime.datetime(2024,11,29,6,15,tzinfo=datetime.timezone.utc).timestamp()*1000)
END = int(datetime.datetime(2026,12,15,6,0,tzinfo=datetime.timezone.utc).timestamp()*1000)
EXPECTED = (END-START)//900000 + 1
def get(url):
    for a in range(12):
        try:
            req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r: return json.loads(r.read())
        except Exception as e:
            print("retry", e, flush=True); time.sleep(60)
    raise RuntimeError(url)
outdir = pathlib.Path.home()/"workspace/ai-forecast-audit/repo/data/backtest_cache"
report = {}
for s in SYMS:
    sym = s+"USDT"; p = outdir/f"{sym}-15m-history-bundle.json"
    rows = []; cur = START
    while cur <= END:
        d = get(f"https://data-api.binance.vision/api/v3/klines?symbol={sym}&interval=15m&limit=1000&startTime={cur}&endTime={END}")
        if not d: break
        rows.extend(d); cur = int(d[-1][0])+900000; time.sleep(1.0)
        if len(d) < 1000: break
    out = []; cvd = 0.0
    for x in rows:
        t = int(x[0])
        if t < START or t > END: continue
        vol = float(x[5]); buy = float(x[9]); delta = 2*buy-vol; cvd += delta
        out.append({"time":t,"open":float(x[1]),"high":float(x[2]),"low":float(x[3]),"close":float(x[4]),
                    "volume":vol,"quote_volume":float(x[7]),"number_of_trades":int(x[8]),
                    "taker_buy_base_volume":buy,"taker_buy_quote_volume":float(x[10]),
                    "taker_buy_ratio":buy/max(vol,1e-12),"delta_base":delta,"cumulative_delta":cvd})
    times = [c["time"] for c in out]
    gaps = sum(1 for a,b in zip(times,times[1:]) if b-a != 900000)
    dupes = len(times)-len(set(times))
    completeness = len(out)/EXPECTED
    ok = completeness >= 0.99 and dupes == 0
    report[s] = dict(candles=len(out), expected=int(EXPECTED), completeness=round(completeness,5),
                     gaps=gaps, dupes=dupes, pass_gate=ok,
                     first=out[0]["time"] if out else None, last=out[-1]["time"] if out else None)
    bundle = {"metadata":{"symbol":sym,"exchange":"Binance Vision spot (perp proxy; Binance fapi geo-blocked, OKX rate-limited)",
              "market":"SPOT_PROXY","primary_timeframe":"15m","timezone":"UTC",
              "generated_at":int(time.time()*1000),"history_days":746,"pdca_v8_universe_expansion":True},
              "candles":out,"spot_candles":out,"funding":[],"open_interest":[],"long_short_ratios":[],
              "taker_flow":[],"basis":[],"order_book":[],"liquidations":[]}
    p.write_text(json.dumps(bundle))
    print(s, report[s], flush=True)
pathlib.Path.home().joinpath("workspace/million-dollar-system/plan/PDCA_V8_DATA_QUALITY.json").write_text(json.dumps(report,indent=1))
print("DOWNLOAD_DONE", json.dumps(report))
