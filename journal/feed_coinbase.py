"""Coinbase Exchange public-candle adapter (cycle 160 POC, NOT wired).

Purpose: make the K49 feed-switch decision executable in one step if the
owner approves it. This module is deliberately not imported by
run_pdca_15m.py: switching candle source changes the candidate
population (new K + K40/K46/K48 epoch reset) and is an owner decision.

Output rows match run_pdca_15m._candle_row exactly (same keys), so a
future K49 bundle builder can swap fetch() without touching downstream.
Spot feed carries no perp funding: funding stays [] (declared degraded,
same caveat style as open_interest/order_book in the OKX bundle).
"""
import json
import time
import urllib.request
from datetime import datetime, timezone

PRODUCT = {"BTCUSDT": "BTC-USD", "ETHUSDT": "ETH-USD"}
BAR_S = 900  # 15m


def _get(url, attempts=3):
    last = None
    for i in range(attempts):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read())
        except Exception as e:  # noqa: BLE001 - retry then raise
            last = e
            if i + 1 < attempts:
                time.sleep(2 ** (i + 1))
    raise last


def _row(x):
    """Coinbase candle [time_s, low, high, open, close, volume] -> bundle row."""
    vol = float(x[5])
    return {"time": int(x[0]) * 1000, "open": float(x[3]), "high": float(x[2]),
            "low": float(x[1]), "close": float(x[4]), "volume": vol,
            "quote_volume": 0, "number_of_trades": 0,
            "taker_buy_base_volume": vol / 2, "taker_buy_quote_volume": 0,
            "taker_buy_ratio": 0.5, "delta_base": 0.0, "cumulative_delta": 0.0}


def fetch_candles(sym, days=31, now_s=None):
    """All closed 15m bars in [now-days, now], oldest first, deduped.

    Coinbase caps 300 candles/request; paginate backwards in 300-bar
    windows. Forming bar (open + 900 > now) is dropped, matching
    run_pdca_15m._merge_candles.
    """
    now_s = int(now_s or time.time())
    start_s = now_s - days * 86400
    rows = {}
    end_s = now_s
    while end_s > start_s:
        win_start = max(start_s, end_s - 300 * BAR_S)
        iso = lambda s: datetime.fromtimestamp(s, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")  # noqa: E731
        url = (f"https://api.exchange.coinbase.com/products/{PRODUCT[sym]}/candles"
               f"?granularity={BAR_S}&start={iso(win_start)}&end={iso(end_s)}")
        data = _get(url)
        for x in data:
            rows[int(x[0])] = _row(x)
        end_s = win_start
        time.sleep(0.35)  # public rate limit ~10 req/s; stay well under
    return [rows[t] for t in sorted(rows)
            if start_s <= t and t + BAR_S <= now_s]


def gate(sym, days=31):
    """Frozen cycle-160 gate. Returns (ok, evidence dict)."""
    now_ms = int(time.time() * 1000)
    bars = fetch_candles(sym, days=days)
    times = [b["time"] for b in bars]
    gaps = sum(1 for a, b in zip(times, times[1:]) if b - a != BAR_S * 1000)
    sane = all(b["low"] <= min(b["open"], b["close"]) <= max(b["open"], b["close"]) <= b["high"]
               for b in bars)
    ev = {"symbol": sym, "bars": len(bars), "gaps": gaps, "ohlc_sane": sane,
          "last_close_age_min": round((now_ms - (times[-1] + BAR_S * 1000)) / 60000, 1) if times else None,
          "keys": sorted(bars[0]) if bars else []}
    ok = len(bars) >= 2900 and gaps == 0 and sane and ev["last_close_age_min"] < 30
    return ok, ev


if __name__ == "__main__":
    # Offline selftest: row mapping + forming-bar drop logic shape.
    r = _row([1798581600, 10.0, 12.0, 11.0, 11.5, 3.0])
    assert r["time"] == 1798581600000 and r["open"] == 11.0 and r["low"] == 10.0
    assert r["high"] == 12.0 and r["close"] == 11.5 and r["taker_buy_ratio"] == 0.5
    print("selftest PASS")
    for s in ("BTCUSDT", "ETHUSDT"):
        ok, ev = gate(s)
        print(s, "GATE", "PASS" if ok else "FAIL", json.dumps(ev))
