#!/usr/bin/env python3
"""Automated PDCA CHECK status (cycle 27, non-K tooling).

Read-only over journals/state; writes only CHECK_STATUS.json/.md beside
itself (or --out-dir). Frozen thresholds: signals stale >45m, turtle
state stale >5h, v17-primary/v11-archived processed-bar parity, GO timing fields.
Paper only; gate verdict is arithmetic, never a profit claim.
"""
import argparse, json, sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

# Signal-time timing fields only (cycle 54): entry_delay_bars/mae_r/mfe_r
# are outcome fields journalled null at signal time by design — requiring
# them false-alerted on every schema-era GO (first: 2026-12-21T03:00Z).
TIMING_FIELDS = ["pivot_clearance_atr", "stop_atr"]


def parse_ts(s):
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None


def age_min(ts, now):
    return None if ts is None else round((now - ts).total_seconds() / 60, 1)


def load_json(p):
    try:
        return json.loads(Path(p).read_text())
    except Exception:
        return None


def build(root: Path, now: datetime) -> dict:
    alerts = []
    rows = []
    sig = root / "signals.jsonl"
    if sig.exists():
        for line in sig.read_text().splitlines():
            line = line.strip()
            if line:
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    alerts.append("signals.jsonl: unparsable line")
    verdicts = Counter(r.get("verdict", "?") for r in rows)
    last_ts = parse_ts(rows[-1].get("ts_utc")) if rows else None
    last_age = age_min(last_ts, now)
    if last_age is None or last_age > 45:
        alerts.append(f"signals stale: last verdict {last_age} min ago (>45)")

    go_rows = [r for r in rows if "GO" in str(r.get("verdict", ""))]
    # timing schema exists only where timing_flags is present (added
    # 2026-12-18T11:17Z); pre-schema GO rows are history, not alerts.
    go_missing = sum(1 for r in go_rows if r.get("timing_flags") is not None
                     and any(r.get(f) is None for f in TIMING_FIELDS))
    go_pre_schema = sum(1 for r in go_rows if r.get("timing_flags") is None)
    if go_missing:
        alerts.append(f"{go_missing}/{len(go_rows)} GO verdicts missing timing fields")

    eq = load_json(root / "equity_100.json") or {}
    # Cycle 40: stale-open visibility (display only, no alert — a legit
    # long open must not become a permanent false alarm, cf. cycle 39).
    # simulate() has no time exit, so OPEN/PENDING >24h (entry-validity
    # horizon) may never settle; count it so the decision is evidenced.
    equity_stale_open = sum(
        1 for t in eq.get("trades", [])
        if t.get("status") in ("OPEN", "PENDING_ENTRY")
        and (age_min(parse_ts(t.get("signal_ts_utc")), now) or 0) > 24 * 60)
    runners = {}
    for name, fn in [("v17_primary", "turtle_v17_state.json"),
                     ("v11_archived", "turtle_v11_state.json")]:
        st = load_json(root / fn)
        if st is None:
            alerts.append(f"{name}: state file missing/unparsable")
            runners[name] = None
            continue
        a = age_min(parse_ts(st.get("last_run_utc")), now)
        # Cycle 39: staleness alerts only for the primary. v11 is archived
        # (owner decision cycle 35) and never runs again, so its age grows
        # forever — alerting on it is a permanent false alarm that masks
        # real ones. Missing/unparsable v11 state still alerts above
        # (archived data loss), and its age is still reported below.
        if name == "v17_primary" and (a is None or a > 300):
            alerts.append(f"{name} stale: last run {a} min ago (>300)")
        runners[name] = {
            "closed_trades": st.get("closed_trades", 0),
            "open_positions": len(st.get("open_positions", [])),
            "cum_pod_r": st.get("cum_pod_r", 0.0),
            "last_run_age_min": a,
            "processed_signal_bars": st.get("processed_signal_bars", {}),
        }
    parity = None
    if runners.get("v17_primary") and runners.get("v11_archived"):
        parity = (runners["v17_primary"]["processed_signal_bars"]
                  == runners["v11_archived"]["processed_signal_bars"])
        # cadence differs (15m vs archived); mismatch alone is not a
        # defect — staleness alert above covers a stuck primary.

    # Cycle 43: surface post-fix journal-integrity regression on the
    # alerts surface. Cycle 41 declared post-fix lag p95 >10m a real
    # regression, but check_status never read JOURNAL_INTEGRITY.json, so
    # nothing alerted. CHECK order now runs journal_integrity BEFORE
    # check_status. Only the post_fix slice alerts (coverage <100% in
    # the 24h post-fix window, lag p95 >10m, file stale >180m, file
    # missing/incomplete); every rule self-clears as the window slides.
    # Legacy integrity alerts/current_alerts are NOT forwarded (cycle
    # 39/41: legacy pollution must not re-enter the alert surface).
    integ = load_json(root / "JOURNAL_INTEGRITY.json")
    post_fix = (integ or {}).get("post_fix")
    integrity_post_fix = None
    if not isinstance(post_fix, dict):
        alerts.append("journal integrity missing/incomplete: "
                      "JOURNAL_INTEGRITY.json post_fix absent "
                      "(run journal_integrity.py before check_status.py)")
    else:
        gen_age = age_min(parse_ts((integ or {}).get("generated_utc")), now)
        coverages = [v.get("coverage_pct") for v in
                     (post_fix.get("per_symbol") or {}).values()
                     if isinstance(v, dict)
                     and isinstance(v.get("coverage_pct"), (int, float))]
        min_cov = min(coverages) if coverages else None
        lag = post_fix.get("lag") or {}
        integrity_post_fix = {
            "generated_age_min": gen_age,
            "min_coverage_pct": min_cov,
            "lag_median_min": lag.get("median_min"),
            "lag_p95_min": lag.get("p95_min"),
            "lag_max_min": lag.get("max_min"),
            "legacy_high_lag_rows_in_24h":
                post_fix.get("legacy_high_lag_rows_in_24h"),
            "lag_alert_clears_after_utc":
                post_fix.get("lag_alert_clears_after_utc"),
        }
        if gen_age is None or gen_age > 180:
            alerts.append(f"journal integrity stale: generated {gen_age} "
                          f"min ago (>180)")
        if min_cov is None or min_cov < 100:
            alerts.append(f"journal integrity post-fix coverage "
                          f"{min_cov}% (<100, missing 15m slot in last "
                          f"24h post-fix window)")
        if not isinstance(lag.get("p95_min"), (int, float)) \
                or lag["p95_min"] > 10:
            alerts.append(f"journal integrity post-fix lag p95 "
                          f"{lag.get('p95_min')}m (>10, runner regression)")

    closed = (runners.get("v17_primary") or {}).get("closed_trades", 0)
    return {
        "generated_utc": now.isoformat(),
        "paper_unproven": True,
        "verdicts_total": len(rows),
        "verdicts": dict(verdicts),
        "last_signal_age_min": last_age,
        "go_verdicts": len(go_rows),
        "go_missing_timing": go_missing,
        "go_pre_timing_schema": go_pre_schema,
        "equity_usd": eq.get("balance_usd"),
        "equity_cumulative_pnl_usd": eq.get("cumulative_pnl_usd"),
        "equity_closed": eq.get("closed_trades"),
        "equity_open_or_pending": eq.get("open_or_pending"),
        "equity_stale_open_gt24h": equity_stale_open,
        "runners": {k: ({kk: vv for kk, vv in v.items()
                         if kk != "processed_signal_bars"} if v else None)
                    for k, v in runners.items()},
        "bar_parity_v17_v11archived": parity,
        "stage_b_primary": "v17",
        "stage_b_closed": closed,
        "stage_b_gate_target": 200,
        "stage_b_gate_distance": 200 - closed,
        "stage_b_gate_passed": False,  # needs E/DSR/PF/payoff too, n/a at n<200
        "integrity_post_fix": integrity_post_fix,
        "alerts": alerts,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(Path(__file__).parent))
    ap.add_argument("--out-dir", default=None)
    ap.add_argument("--now", default=None, help="ISO ts override (tests)")
    a = ap.parse_args()
    now = parse_ts(a.now) or datetime.now(timezone.utc)
    status = build(Path(a.root), now)
    out = Path(a.out_dir or a.root)
    out.mkdir(parents=True, exist_ok=True)
    (out / "CHECK_STATUS.json").write_text(json.dumps(status, indent=1))
    r = status["runners"]
    md = f"""# حالة فحص PDCA — CHECK (ورقي / غير مثبت)
- توليد: {status['generated_utc']}
- أحكام الجورنال: {status['verdicts_total']} {status['verdicts']} — آخر حكم من {status['last_signal_age_min']} دقيقة
- محفظة $100 الورقية: ${status['equity_usd']} (تراكمي ${status['equity_cumulative_pnl_usd']}، مغلق {status['equity_closed']}، مفتوح {status['equity_open_or_pending']}، منها قديمة >24h: {status['equity_stale_open_gt24h']})
- Stage B v17 (الأساسي بقرار المالك 2026-12-19): مغلق {status['stage_b_closed']}/200 — المسافة للبوابة {status['stage_b_gate_distance']} صفقة، البوابة لم تُجتز
- v11 (أرشيف مقارنة): مغلق {(r.get('v11_archived') or {}).get('closed_trades')}، مفتوح {(r.get('v11_archived') or {}).get('open_positions')} — تطابق شموع v17 مع v11: {status['bar_parity_v17_v11archived']}
- سلامة الجورنال بعد الإصلاح: تغطية {(status.get('integrity_post_fix') or {}).get('min_coverage_pct')}%، تأخير p95 ‏{(status.get('integrity_post_fix') or {}).get('lag_p95_min')} دقيقة (تنبيه لو التغطية <100% أو p95 >10)
- تنبيهات: {status['alerts'] if status['alerts'] else 'لا شيء'}
"""
    (out / "CHECK_STATUS_AR.md").write_text(md)
    print(json.dumps(status))
    return 0


if __name__ == "__main__":
    sys.exit(main())
