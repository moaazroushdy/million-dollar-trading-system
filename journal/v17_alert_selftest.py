#!/usr/bin/env python3
"""Cycle 38: exercise v17 ENTRY/EXIT/alert branches on synthetic bars.

Monkeypatches runner paths to a temp dir; real state/journal untouched
(md5-verified by caller). funding_r stubbed: funding parity proven
cycle 35, and its fetch default-arg binds the original function.
Paper only. Exit 0 = all frozen acceptance checks pass."""
import contextlib, hashlib, io, json, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import turtle_v17_paper as m

REAL = [m.STATE_F, m.JOURNAL_F]
md5 = lambda p: hashlib.md5(p.read_bytes()).hexdigest() if p.exists() else None
before = [md5(p) for p in REAL]

BAR = m.BAR_MS
T0 = 1797638400000  # fixed synthetic epoch ms, 4H-aligned


def bars(n_flat=130, breakout=True, stop_hit=False):
    """Flat 100 (h101/l99), optional last-closed long breakout c=102,
    forming o=102.5. stop_hit appends a closed bar plunging to l=90."""
    closed = [dict(t=T0 + i * BAR, o=100.0, h=101.0, l=99.0, c=100.0)
              for i in range(n_flat)]
    if breakout:
        closed.append(dict(t=T0 + n_flat * BAR, o=100.0, h=102.5,
                           l=99.5, c=102.0))
    forming_t = closed[-1]["t"] + BAR
    if stop_hit:
        closed.append(dict(t=forming_t, o=102.0, h=102.2, l=90.0, c=91.0))
        forming_t += BAR
    forming = dict(t=forming_t, o=102.5 if not stop_hit else 91.0,
                   h=103.0, l=102.0, c=102.8)
    return closed, forming


checks = []
def chk(name, ok, detail=""):
    checks.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'} {name} {detail}")


with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    m.BASE, m.STATE_F, m.JOURNAL_F = td, td / "state.json", td / "j.jsonl"
    m.SYMS = ["BTC", "LTC"]
    m.funding_r = lambda *a, **k: (0.0, 0, None)
    feed = {"BTC": bars(), "LTC": bars()}
    m.fetch_bars = lambda sym: feed[sym]

    def run():
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = m.main()
        return rc, buf.getvalue()

    # 1) simultaneous long breakouts -> 1 ENTRY + 1 cap-direction shadow
    rc, out = run()
    st = json.loads(m.STATE_F.read_text())
    j = [json.loads(x) for x in m.JOURNAL_F.read_text().splitlines()]
    chk("entry_rc0", rc == 0)
    chk("one_open", len(st["open_positions"]) == 1,
        f"open={len(st['open_positions'])}")
    chk("one_shadow_cap_direction",
        len(st["shadow_positions"]) == 1
        and any(r.get("action") == "SKIP_CAP_DIRECTION" for r in j))
    chk("entry_alert_arabic", "دخلة PAPER v17" in out)
    pos = st["open_positions"][0]
    chk("weight_long_half", pos["weight"] == 0.5, f"w={pos['weight']}")
    chk("stop_entry_minus_2N",
        abs(pos["stop"] - (pos["entry"] - 2 * pos["N"])) < 1e-9,
        f"entry={pos['entry']} stop={pos['stop']:.4f} N={pos['N']:.4f}")
    chk("journal_entry_record",
        any(r.get("action") == "ENTRY" and r.get("paper") for r in j))

    # 2) idempotent rerun, same bars
    j_before = m.JOURNAL_F.read_text()
    rc, out = run()
    chk("idempotent_no_alert", "دخلة" not in out and "خروج" not in out)
    chk("idempotent_journal_unchanged", m.JOURNAL_F.read_text() == j_before)

    # 3) stop hit next bar -> exit alert + closed trade, negative pod-R
    feed = {"BTC": bars(stop_hit=True), "LTC": bars(stop_hit=True)}
    rc, out = run()
    st = json.loads(m.STATE_F.read_text())
    j = [json.loads(x) for x in m.JOURNAL_F.read_text().splitlines()]
    exits = [r for r in j if r.get("type") == "exit"]
    chk("exit_alert_arabic", "خروج PAPER v17" in out)
    chk("closed_one", st["closed_trades"] == 1 and not st["open_positions"])
    chk("exit_reason_stop", exits and exits[0]["reason"] in ("STOP", "STOP_GAP"),
        f"reason={exits[0]['reason'] if exits else None}")
    chk("cum_pod_r_negative", st["cum_pod_r"] < 0,
        f"cum_pod_r={st['cum_pod_r']}")
    chk("exit_record_complete", exits and all(
        k in exits[0] for k in ("gross_r", "friction_r", "funding_r",
                                "net_trade_r", "pod_r", "equity_pct",
                                "bars_held")))
    # expected: gross -1R (fill at stop, o=102 > stop), pod = 0.5*net
    if exits:
        chk("gross_r_minus1", abs(exits[0]["gross_r"] + 1.0) < 1e-6,
            f"gross_r={exits[0]['gross_r']}")

chk("real_state_journal_untouched", [md5(p) for p in REAL] == before)
failed = [c for c in checks if not c[1]]
print(f"SELFTEST {len(checks) - len(failed)}/{len(checks)} PASS")
sys.exit(1 if failed else 0)
