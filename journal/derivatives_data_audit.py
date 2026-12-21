#!/usr/bin/env python3
"""Cycle 52 non-K POC audit: are OKX public derivatives feeds available
to replace MaFin bundle's empty OI/LS/taker/orderbook/liquidations and
synthetic basis? Read-only; no engine/bundle/journal change."""
import hashlib, json, sys, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path

J = Path(__file__).parent
BASE = "https://www.okx.com"
FEEDS = {
    "open_interest": "/api/v5/rubik/stat/contracts/open-interest-volume?ccy={ccy}&period=5m",
    "long_short_ratios": "/api/v5/rubik/stat/contracts/long-short-account-ratio?ccy={ccy}&period=5m",
    "taker_flow": "/api/v5/rubik/stat/taker-volume?ccy={ccy}&instType=CONTRACTS&period=5m",
    "order_book": "/api/v5/market/books?instId={ccy}-USDT-SWAP&sz=20",
    "liquidations": "/api/v5/public/liquidation-orders?instType=SWAP&uly={ccy}-USDT&state=filled&limit=20",
}

def get(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

def newest_age_h(rows, now_ms):
    ts = []
    for x in rows:
        v = x[0] if isinstance(x, list) else x.get("ts") or x.get("time")
        try: ts.append(int(v))
        except (TypeError, ValueError): pass
    if not ts: return None
    return round((now_ms - max(ts)) / 3600000, 3)

def feed_verdict(code, rows, age_h, snapshot=False):
    if code != "0" or not rows: return "UNAVAILABLE"
    if snapshot: return "AVAILABLE"
    return "AVAILABLE" if age_h is not None and age_h <= 2 else "STALE"

def basis_from_bundle(sym):
    p = Path(f"/home/hatch/workspace/ai-forecast-audit/repo/data/{sym}-15m-market-bundle.json")
    b = json.loads(p.read_text())
    spot = {c["time"]: c["close"] for c in b.get("spot_candles", [])}
    rows = [(c["time"], c["close"], spot[c["time"]]) for c in b["candles"] if c["time"] in spot]
    if not rows: return {"rows": 0, "verdict": "UNAVAILABLE"}
    rates = [(f - s) / s for _, f, s in rows]
    return {"rows": len(rows), "last_basis_rate": round(rates[-1], 6),
            "mean_abs_basis_rate": round(sum(abs(r) for r in rates) / len(rates), 6),
            "nonzero_share": round(sum(1 for r in rates if r != 0) / len(rates), 4),
            "verdict": "AVAILABLE" if len(rows) > 100 else "PARTIAL"}

def md5(p): return hashlib.md5(Path(p).read_bytes()).hexdigest()

def selftest():
    assert feed_verdict("0", [[1]], 0.5) == "AVAILABLE"
    assert feed_verdict("0", [[1]], 3.0) == "STALE"
    assert feed_verdict("50001", [[1]], 0.1) == "UNAVAILABLE"
    assert feed_verdict("0", [], None) == "UNAVAILABLE"
    assert feed_verdict("0", [{"bids": []}], None, snapshot=True) == "AVAILABLE"
    assert newest_age_h([[1000], [2000]], 2000 + 3600000) == 1.0
    print("SELFTEST 6/6")

def main():
    if "--selftest" in sys.argv: selftest(); return
    before = (md5(J / "signals.jsonl"), md5(J / "equity_100.json"))
    now_ms = int(time.time() * 1000)
    out = {"generated_utc": datetime.now(timezone.utc).isoformat(),
           "paper_unproven": True, "symbols": {}}
    for sym, ccy in [("BTCUSDT", "BTC"), ("ETHUSDT", "ETH")]:
        feeds = {}
        for name, tpl in FEEDS.items():
            try:
                d = get(tpl.format(ccy=ccy)); rows = d.get("data") or []
                # orderbook rows = [{asks,bids,ts}]; count levels
                if name == "liquidations" and rows:  # nested details[]
                    rows = [d for r in rows for d in r.get("details", [])]
                n = len(rows[0].get("bids", [])) + len(rows[0].get("asks", [])) if name == "order_book" and rows else len(rows)
                age = newest_age_h(rows, now_ms)
                feeds[name] = {"code": d.get("code"), "rows": n, "newest_age_h": age,
                               "verdict": feed_verdict(d.get("code"), rows, age, name == "order_book")}
            except Exception as e:
                feeds[name] = {"code": None, "rows": 0, "error": f"{type(e).__name__}: {e}"[:200],
                               "verdict": "UNAVAILABLE"}
        feeds["basis"] = basis_from_bundle(sym)
        out["symbols"][sym] = feeds
    avail = {s: sum(1 for f in v.values() if f["verdict"] == "AVAILABLE")
             for s, v in out["symbols"].items()}
    out["available_per_symbol"] = avail
    out["verdict"] = ("WIRING_FEASIBLE_OWNER_EPOCH_DECISION"
                      if all(v >= 4 for v in avail.values()) else "PARTIAL_OR_BLOCKED")
    assert before == (md5(J / "signals.jsonl"), md5(J / "equity_100.json")), "journal mutated!"
    (J / "DERIVATIVES_DATA_AUDIT.json").write_text(json.dumps(out, indent=2))
    ar = ["# تدقيق بيانات المشتقات — MaFin الأصلي (دورة 52، POC غير-K، ورقي/غير مثبت)"]
    for sym, feeds in out["symbols"].items():
        ar.append(f"- {sym}: " + "؛ ".join(
            f"{k}={v['verdict']} (rows {v['rows']}" +
            (f", age {v['newest_age_h']}h" if v.get("newest_age_h") is not None else "") + ")"
            for k, v in feeds.items()))
    ar.append(f"- المتاح: {avail} من 6 لكل عملة — الحكم: {out['verdict']}")
    ar.append("- التوصيل الفعلي يغيّر مجتمع المرشحين = K جديد + إعادة epoch (K40/K46/K48)، قرار مالك. MaFin-original edge NOT proven, paper only.")
    (J / "DERIVATIVES_DATA_AUDIT_AR.md").write_text("\n".join(ar) + "\n")
    print("DERIVATIVES_AUDIT", avail, out["verdict"])

if __name__ == "__main__":
    main()
