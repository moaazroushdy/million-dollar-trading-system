# MaFin-original — planned-RR payoff-template audit (cycle 50, non-K)
Directional verdicts: 19; unique rr_tp2: {1.65: 4, 1.77: 9, 1.79: 1, 1.87: 1, 1.88: 2, 1.93: 1, 2.63: 1}; verdict: **RR_VARIES_BUT_THRESHOLDS_KILL_BULL_CELL_NO_K**

- BEAR_TREND|SHORT: n=5 rr=[1.79, 1.87, 1.88, 1.93, 2.63] stdev=0.3083 breakeven win%=34.7 stop_atr 1.8137..2.0026
- BULL_TREND|LONG: n=5 rr=[1.65, 1.88] stdev=0.092 breakeven win%=37.7 stop_atr 1.9997..2.8658
- CHOP_HAZARD|SHORT: n=1 rr=[1.77] stdev=0.0 breakeven win%=36.1 stop_atr 4.1868..4.1868
- SIDEWAYS_RANGE|SHORT: n=8 rr=[1.77] stdev=0.0 breakeven win%=36.1 stop_atr 2.9247..3.6601
- RR>=1.7: kept 15 killed 4 cells ['BEAR_TREND|SHORT', 'BULL_TREND|LONG', 'CHOP_HAZARD|SHORT', 'SIDEWAYS_RANGE|SHORT'] bull_long kept 1/5
- RR>=1.8: kept 5 killed 14 cells ['BEAR_TREND|SHORT', 'BULL_TREND|LONG'] bull_long kept 1/5
- RR>=2.0: kept 1 killed 18 cells ['BEAR_TREND|SHORT'] bull_long kept 0/5

Paper only. MaFin-original edge NOT proven. No gate changed.
