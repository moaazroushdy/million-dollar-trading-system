# PDCA Cycle 33 — Boundary alignment: kill the systematic 15m staleness (non-K, K=37)
2026-12-19 14:54 EET. Skills: btc-trading-masters + quant-strategy-audit +
thinking-project-pipeline. Frozen first: `PDCA_CYCLE33_PREFLIGHT.md`.
Evidence: `PDCA_CYCLE33_RESULTS.json`.

## CHECK
v17 shadow 0/0/0 parity OK; check_status 309 verdicts (302 STAND ASIDE,
2 TACTICAL GO pre-schema, 5 WAIT), alerts none, equity $97.78 (-$2.22,
2 closed, 0 open), Stage B v11 0/200 gate NOT passed. Timing n=2
unchanged. WAIT counterfactual moved: 3/5 closed (was 2), per-signal
+0.995R, episode-first +0.338R, 2 open, still one episode — not
evidence, gate unchanged. Integrity historical BTC 92.94% / ETH
88.82%, lag median 15.05m / p95 16.18m.
Cycle-32 catch-up live verdict: new slots >= 11:00Z are 7/7 BTC and
7/7 ETH with 0 backfilled rows — coverage fix works. Something
better? YES — but every post-fix row registers 15.04-16.08m after its
candle close. Dispatch lands ~1m before the boundary, the bundle
builder drops the forming candle, so the freshest verdict is always
one full candle stale and entry zones price off a 15m-old close.
Timing is metric #1; this outranked the queued integrity-window split.

## DO / ACT
`journal/run_pdca_15m.py`: pure `align_wait_seconds(now, period=900,
max_wait=240, settle=15)` — if the next 15m boundary is within 240s,
sleep until boundary+15s before building bundles so the just-closed
candle is included; otherwise proceed immediately (cycle-32 catch-up
covers skips). Decision printed every run; `PDCA_NO_ALIGN=1` disables
for manual runs. No verdict/gate/threshold change.
Verified: fixture exact 8/8 phases (60s before -> 75s wait; 240s ->
255s; 241s/300s before, on boundary, 10s after, mid-candle -> 0),
py_compile OK, signals.jsonl md5 unchanged
(c3577623e6beea60eb27840c7caa3b08, 309 rows). Not run live here to
avoid overlapping the 15m cron on shared bundle files.
Adopted. K=37, v11 champion, Stage B 0/200, paper only, no live
money, no signal selling. Lesson -> GEMINI_STUDIO_INSTRUCTIONS v3.2.
Judge live: registration_lag_min median of new slots < 5m with
new-slot coverage staying 100%. Next: verify aligned lag live; split
integrity alert historical vs last-24h/post-fix; owner v17 decision
still queued.
