# BTC Methods Playbook

Exact rules per method. All parameters are starting hypotheses to backtest, not verified optimal values. Label them that way.

## 1. Risk engine
- size = equity × risk% / stop_distance; risk% 0.5–1%; stop = entry ∓ N×ATR(14), N 1.5–3 (test)
- Daily cap 2–3%, weekly 5–6%, max concurrent risk 3%
- Liquidation price ≥2× stop distance beyond stop
- Failure: moving stops, adding to losers, leverage creep

## 2. Trend following (Donchian/MA)
- Regime: above 200d MA long bias, below flat/short
- Entry: close above 20d/55d high (Turtle S1/S2); exit close below 10d/20d low or ~3×ATR trail
- Expect 30–45% win rate, large winners, long losing streaks; chop is failure mode
- Verified (High): among longest-documented systematic futures edges. BTC params: Assumption (Medium)

## 3. Pullback swing (Raschke)
- Daily uptrend context; pullback to 20 EMA / prior breakout, momentum reset (RSI(2)/stoch oversold), reversal candle confirm
- Stop below pullback low; target prior high or 2–3R; hold 1–5 days
- Failure: trend change disguised as pullback; require daily trend filter

## 4. Volatility-contraction breakout (Minervini/Livermore)
- ATR + Bollinger bandwidth multi-week lows near resistance, volume dries up
- Entry breakout of range high on above-average volume; stop below range low / 1.5×ATR; trail after 2R
- Failure: false breakouts news/weekend; close-based confirmation

## 5. Macro + liquidity overlay (Druckenmiller/Jones)
- Policy-rate path, DXY, real yields, ETF flows, stablecoin supply, equity risk appetite (fetch current)
- Bias filter only, never entry trigger. Size up only when edge+macro align; cut fast when wrong; defense first, 5:1 asymmetry when available
- Confidence Medium; correlation shifts, re-verify

## 6. Derivatives data
- Funding extreme + rising OI + price stalling = crowded longs, avoid/fade tight
- Funding extreme negative + falling price + OI flush = squeeze setup
- Liquidation cascades mark exhaustion; wait stabilization, don't catch first knife
- Basis = leverage demand. Always live data. Confidence Medium-High context, Medium trigger

## 7. On-chain cycle
- MVRV, realized price, exchange reserves, LTH supply → multi-month zones, not entries
- Failure: ETFs/institutions alter structure; Hypothesis for future cycles

## 8. Basis / cash-and-carry
- Long spot + short future/perp positive funding; needs capital, margin buffer, rollover discipline
- Exchange/counterparty + margin-call + funding-flip risks. Lower directional risk, not zero

## 9. Quant validation checklist (Simons discipline)
- [ ] Rules written before testing
- [ ] 3+ years bull+bear+sideways; fees/funding/slippage in
- [ ] Walk-forward + OOS; nearby params still profitable
- [ ] Expectancy, max DD, PF, longest losing streak, trade count (30+ min, more better; MaFin gate 200+)
- [ ] Monte Carlo trade-order DD; paper before live
- Red flag: beautiful curve from many tuned params = overfit

## 10. Psychology & journal
Per trade: date, setup, entry, stop, target, size, risk%, result R, followed rules Y/N, emotion before/after, one lesson. Weekly: rule-breaks, expectancy, biggest deviation, one fix.
