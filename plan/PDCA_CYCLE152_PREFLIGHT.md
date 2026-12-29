# PDCA Cycle 152 Preflight — 2026-12-29 12:54 EET
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only. MaFin-original edge NOT proven. Non-K diagnostic, K stays 48.

## CHECK question
Is there something better to do for original MaFin? Owner decisions still
pending (derivatives wiring / universe expansion = new K + epoch resets;
MaFin revert commit). Within measurement-as-is: planned risk (151) prices
the stop, but how far price must travel from the signal candle to the
planned entry — fill feasibility, timing-first — is nowhere on the CHECK
surface. A plan whose entry sits several ATR away is a different supply
than one at market, even at identical stop geometry. That is this cycle.

## Frozen definitions (declared before implementation)
- Actionable row: verdict in {WAIT, TACTICAL GO, GO} with numeric
  entry>0, numeric price>0, numeric atr14_15m>0. Others excluded,
  counted, never imputed.
- dist_pct_signed = (entry-price)/price*100 (sign = entry above/below
  signal price). dist_pct_abs = |dist_pct_signed|.
- dist_atr = |entry-price|/atr14_15m.
- entry_side: "pullback" when entry is on the favourable side awaiting
  a retrace (LONG entry<price, SHORT entry>price), "chase" when entry
  is beyond price in trade direction (LONG entry>price, SHORT
  entry<price), "at_price" when entry==price. Direction other than
  LONG/SHORT = side unknown, counted separately.
- Groups: overall, by verdict, by regime, by symbol, by direction;
  dist_atr bands <0.5 / 0.5-1 / 1-2 / >=2. Medians/min/max per group.
- Descriptive only: no alert, no gate/threshold/entry change, no K.
  Any entry-placement mechanism = new frozen K spec + forward test.

## Verification plan
- Selftest cases in journal_integrity.py (mixed + none).
- Pre-existing audit fields byte-identical on frozen 2227 rows
  (prefix md5 5c69bdf9...), new key only added.
- Full CHECK suite 14/14 via journal/check_runner.py, alerts read.
- Log PDCA_LOG + PDCA_LOOP + GEMINI changelog; push cycle files to
  moaazroushdy/million-dollar-trading-system via custom.github API.
  ai_forecast pushes ZERO (owner revert pending).
