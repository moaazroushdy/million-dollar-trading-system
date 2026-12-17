#!/usr/bin/env python3
"""PDCA v8 download via Binance Vision bulk archives (monthly + daily tail).
Same window as existing 12: 2024-11-29T06:15Z..2026-12-15T06:00Z, 15m spot proxy."""
import json, time, urllib.request, pathlib, datetime, zipfile, io, csv
SYMS = ["TRX","APT","ARB","OP","INJ","SUI","SEI","TIA","FIL","ATOM","UNI","ETC"]
START = int(datetime.datetime(2024,11,29,6,15,tzinfo=datetime.timezone.utc).timestamp()*1000)
END = int(datetime.datetime(2026,12,15,6,0,tzinfo=datetime.timezone.utc).timestamp()*1000)
EXPECTED = (END-START)//900000 + 1
def fetch(url):
    for a in range(6):
        try:
            req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=60) as r: return r.read()
        except Exception as e:
            print("retry", url.split("/")[-1], e, flush=True); time.sleep(10+a*10)
    return None
months = []
y,m = 2024,11
while (y,m) <= (2026,11):
    months.append(f"{y}-{m:02d}"); m += 1
    if m > 12: m = 1; y += 1
days = [f"2026-12-{d:02d}" for d in range(1,16)]
outdir = pathlib.Path.home()/"workspace/ai-forecast-audit/repo/data/backtest_cache"
report = {}
for s in SYMS:
    sym = s+"USDT"; rows = {}
    urls = [f"https://data.binance.vision/data/spot/monthly/klines/{sym}/15m/{sym}-15m-{mo}.zip" for mo in months]
    urls += [f"https://data.binance.vision/data/spot/daily/klines/{sym}/15m/{sym}-15m-{d}.zip" for d in days]
    missing_files = 0
    for u in urls:
        blob = fetch(u)
        if blob is None: missing_files += 1; continue
        z = zipfile.ZipFile(io.BytesIO(blob))
        for name in z.namelist():
            for row in csv.reader(io.TextIOWrapper(z.open(name))):
                if not row or not row[0].isdigit(): continue
                t = int(row[0])
                if t > 10**15: t //= 1000  # microsecond timestamps in newer archives
                if START <= t <= END: rows[t] = row
        time.sleep(0.3)
    out = []; cvd = 0.0
    for t in sorted(rows):
        x = rows[t]; vol = float(x[5]); buy = float(x[9]); delta = 2*buy-vol; cvd += delta
        out.append({"time":t,"open":float(x[1]),"high":float(x[2]),"low":float(x[3]),"close":float(x[4]),
                    "volume":vol,"quote_volume":float(x[7]),"number_of_trades":int(float(x[8])),
                    "taker_buy_base_volume":buy,"taker_buy_quote_volume":float(x[10]),
                    "taker_buy_ratio":buy/max(vol,1e-12),"delta_base":delta,"cumulative_delta":cvd})
    times = [c["time"] for c in out]
    gaps = sum(1 for a,b in zip(times,times[1:]) if b-a != 900000)
    completeness = len(out)/EXPECTED
    ok = completeness >= 0.99
    report[s] = dict(candles=len(out), expected=int(EXPECTED), completeness=round(completeness,5),
                     gaps=gaps, missing_files=missing_files, pass_gate=ok)
    bundle = {"metadata":{"symbol":sym,"exchange":"Binance Vision spot bulk archives (perp proxy)",
              "market":"SPOT_PROXY","primary_timeframe":"15m","timezone":"UTC",
              "generated_at":int(time.time()*1000),"history_days":746,"pdca_v8_universe_expansion":True},
              "candles":out,"spot_candles":out,"funding":[],"open_interest":[],"long_short_ratios":[],
              "taker_flow":[],"basis":[],"order_book":[],"liquidations":[]}
    (outdir/f"{sym}-15m-history-bundle.json").write_text(json.dumps(bundle))
    print(s, report[s], flush=True)
pathlib.Path.home().joinpath("workspace/million-dollar-system/plan/PDCA_V8_DATA_QUALITY.json").write_text(json.dumps(report,indent=1))
print("DOWNLOAD_DONE")
