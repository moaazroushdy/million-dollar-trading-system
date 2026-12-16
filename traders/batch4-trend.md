# Batch 4 — Trend / Technical Traders

> Evidence discipline: every performance number below is labelled with its source class —
> **audited/filing**, **reported** (book/magazine/firm), **self-reported**, or **legend** (repeated, unverifiable).
> Trend following's edge, where it exists, is a *portfolio* property (many markets, small bets, convex payoff),
> not a single-market entry signal. Parameters in "Testable rule" sections are **Hypotheses** to backtest,
> never verified optima. Nothing here promises profit; leveraged trading can lose everything.

---

## 1. Richard Dennis (1949–) — the Turtle experiment

**Verified record + sources**
- Floor trader from age 17; borrowed ~$1,600, made ~$500k in soybeans in 1974, millionaire before 26 — **reported** (multiple profiles).
  Source: https://alexkanecapital.com/wisdom/richard-dennis/
- 1983–84: with William Eckhardt, trained 23 novices ("Turtles") for two weeks, funded them with his capital.
  Aggregate profit **over $100M** (Turtles' own site, not audited); other accounts say **$175M** (Covel) — treat both as **reported, unaudited**.
  Sources: https://www.turtletrader.com/rules/ · https://patternswizard.com/turtle-traders/ · https://cdn2.hubspot.net/hubfs/313774/History_Updated.pdf

**Famous real trades**
- 1970s grain/soybean trends (incl. the 1972 Soviet wheat-buying era): long, held, pyramided — the template trade.
- The Turtle program itself (1984–88) is the famous "trade": proof a ruleset can be taught.

**Exact system rules (public — the Turtle rules, published 2003)**
- **N** = 20-day Wilder-smoothed true range: `N = (19·N_prev + TR)/20`.
- **Unit** sized so 1N move = 1% of equity. Stop 2N away ⇒ ~2% risk per unit before slippage.
- **System 1:** enter 1 tick beyond prior 20-day high/low; *skip* if the previous 20-day breakout would have won; exit at 10-day opposite extreme.
- **System 2:** enter beyond prior 55-day high/low, always taken; exit at 20-day opposite extreme.
- **Pyramiding:** add 1 unit every ½N favourable, max 4 units/market; stops trail to 2N from latest unit.
- **Limits:** 4 units/market, 6 closely correlated, 10 loosely correlated, 12 one direction.
- **Drawdown throttle:** notional account cut 20% per 10% drawdown (risk shrinks automatically after losses).
  Sources: https://wickii.app/guides/turtle-trading · https://conf-zone.com/en/strategy/turtle-trading

**Risk/sizing:** volatility-normalised units; correlation caps; automatic de-risking in drawdown. The sizing *is* the system.

**Blowups/failures**
- 1987–88: two public funds (Drexel-linked, ~$100–115M) lost **roughly half** (~$50M per *Time*); ~$10M on Black Monday alone;
  stopped managing outside money spring 1988; 1990 settlement >$2.5M over complaints he hadn't followed his own rules (no admission).
- 1992: equity reportedly peaked ~$86M then lost ~$48M. 2000: restarted fund closed after ~37% YTD loss.
  Sources: https://patternswizard.com/richard-dennis/ · https://alexkanecapital.com/wisdom/richard-dennis/
- Lesson: the teacher broke/overrode the discipline the students were forced to keep. Size + whipsaw regime killed him, not the entry rule.

**Transfer to BTC:** Donchian breakout + ATR unit sizing transfers directly; single-asset BTC removes the diversification that made it work,
so expect deeper drawdowns. Pyramiding into a 24/7 gap-prone perp needs liquidation distance ≫ stop.

**Testable rule (Hypothesis):** BTC daily, System 2 only: long on close > prior 55d high, short on close < prior 55d low;
unit = 0.5% equity per 1×ATR(20); add every 0.5 ATR to max 4 units; stop 2 ATR from last unit; exit 20d opposite extreme;
fees+funding+slippage in; compare vs buy-hold and vs System 1 (20/10 with skip filter) walk-forward.

---

## 2. William Eckhardt — the scientist of the Turtles

**Verified record + sources**
- Co-created Turtle program with Dennis; founded Eckhardt Trading Company (ETC) 1991 (Evolution strategy inception reported Jan 1987).
- *Futures Magazine* reported **17.35% annual compound over 20 years** — **reported, no complete audited composite published**.
- SEC-filed (unaudited) Grant Park capsule: Standard +34.12%/+13.15%/+20.60% (2007/08/10); Standard Plus +39.28%/+14.76%/+24.27%.
- Audited CMF Eckhardt Master Fund: −4.0% (2009), +30.7% (2010), −16.6% (2011) — higher-leverage implementation.
- Recent: +12.53% (2022), −6.69% (2023), +1.18% (2024), −14.00% (2025); max drawdown since inception −27.11% (Autumn Gold profile).
  Sources: https://investingcannon.abhishek-garg.com/investors/043-william-eckhardt · https://www.autumngold.com/Advisor/cta_profile.php?id=397

**Famous real trades:** no single famous trade — his fame is methodological: volatility as the primary state variable;
2007–08 ETC made bulk of profits in H1 2008 then cut exposure (avg margin ~4%) instead of riding Q4 like peers.
Source: https://thehedgefundjournal.com/eckhardt-trading-company/

**System rules (public parts):** entirely technical, volatility trend-following + (since 2012/2017) counter-trend and trend-neutral models;
multiple horizons; evolutionary-computing research process; five questions per trade (market state, volatility, position size, exit, risk).
Exact signals proprietary.

**Risk/sizing:** targets *utility*, not return/volatility; shorter-term models soften medium-term trend drawdowns; correlation to trend indices ~0.6–0.65.

**Blowups/failures:** no blowup; multi-year flat/negative stretches (2019 −8.11%, 2021 −4.85%, 2023–25 weak) and a long family-office period
after returning outside capital — edge decay + crowding are the failure mode, managed by research turnover.

**Transfer to BTC:** volatility-regime conditioning (trade trend harder when vol expands from compression; cut size when vol explodes)
and model diversification (trend + counter-trend sleeves) map well to BTC's regime shifts.

**Testable rule (Hypothesis):** BTC 4h Donchian(20) breakout only when ATR(14)/close is in its 30–70th percentile of trailing 180d
(skip dead chop and blow-off vol); risk 0.5%/trade, stop 2×ATR, exit 10-bar opposite extreme; A/B vs unconditional breakout.

---

## 3. Ed Seykota (1946–) — first computerised trend system

**Verified record + sources**
- Built one of the first commercial computerised futures systems (early 1970s, punched cards/IBM mainframe) after reading Donchian.
- *Market Wizards* (1989): one client account, $5,000 in 1972, **up over 250,000% cash-on-cash by mid-1988**; Seykota said it made over $15M
  despite withdrawals. **Reported by interviewer; single account; not audited; cash-on-cash ≠ CAGR.**
  Sources: https://www.tradepiko.com/blog/ed-seykota-trading-strategy · https://tradingprimer.com/wisdom/ed-seykota

**Famous real trades:** the 16-year compounding account itself; mentored Michael Marcus. No single-trade legend — the point is thousands of small rule-following trades.

**Exact system rules (public):** published two simple systems on his site: (1) EMA fast/slow crossover, act after close;
(2) dual channel — ~120d channel sets direction, ~30d channel times entries, stop under short-term low (mirror for shorts).
Core rules: cut losses, ride winners, keep bets small, follow rules without question.

**Risk/sizing:** size from risk (stop distance), small bets; psychology (Trading Tribe) treated as part of the system.

**Blowups/failures:** no public blowup; the honest caveat is evidence quality — one unaudited account from an era when
computerised trend following faced almost no competition. Whipsaw drawdowns are intrinsic and he says so ("Whipsaw Song").

**Transfer to BTC:** EMA/channel trend state as a *permission filter* for lower-timeframe entries (e.g. MaFin/Jayce setups only with the daily trend)
is the cleanest transfer; raw crossover entries on 15m BTC will whipsaw to death on fees.

**Testable rule (Hypothesis):** BTC daily EMA(20)>EMA(50) = long-only permission, EMA(20)<EMA(50) = short-only;
entries from 20d Donchian breakout in permitted direction; risk 0.5%, stop 2×ATR(20), trail exit on EMA cross back; measure vs unfiltered.

---

## 4. Larry Hite (1941–) — respecting risk

**Verified record + sources**
- Co-founded Mint Investment Management, trading from April 1981 with ~$2M; *Market Wizards*: **>30% compound annually to mid-1988,
  worst year +13%, best +60%**, AUM >$800M by mid-1988 (~$900M end-1980s per *Institutional Investor*, which also cites a lower ~24% compound).
  **Reported, not independently audited.**
  Sources: https://investingcannon.abhishek-garg.com/investors/045-larry-hite · https://tradermarkus.com/larry-hite-the-rule-review/

**Famous real trades:** none single — Mint traded dozens of markets mechanically. His famous anecdote is the coffee expert who
lost $100M knowing everything about coffee while Hite traded it knowing only the risk (**reported anecdote**, Market Wizards).

**Exact system rules (public):** four rules — (1) never risk >1% of equity on any trade; (2) follow the trend, never override
(partners contractually barred from countermanding the system); (3) diversify across markets *and* systems (short→long term);
(4) stop trading a market when its volatility skews expectancy vs risk.

**Risk/sizing:** the whole edge: tiny predefined loss per bet, many independent bets, asymmetric upside, survival first.
"If you don't bet you can't win; if you lose all your chips you can't bet."

**Blowups/failures:** no blowup — that is the point of his method. Failure mode is opportunity cost/regime dependence:
trend systems bleed slowly in chop; Mint-era returns came from less crowded markets.

**Transfer to BTC:** 1% hard cap (use 0.25–0.5% for single-asset BTC), no-override rule, and "stop trading when vol breaks expectancy"
are directly portable and are the correct governor on any MaFin signal.

**Testable rule (Hypothesis):** portfolio of BTC/ETH/SOL daily Donchian(55/20) systems, 0.5% risk each, max 1.5% concurrent,
skip a market when ATR(14)/close > 2× its 180d median; measure drawdown vs BTC-only version.

---

## 5. Jerry Parker — the Turtle who lasted 35+ years

**Verified record + sources**
- Original Turtle (accountant, no trading background); founded Chesapeake Capital Feb 1988 (~$1.9–3M start).
- Chesapeake Diversified composite (BarclayHedge via RCM whitepaper): **total ROR 2,175.91%, compound 11.41%/yr, stdev 19.80%,
  Sharpe 0.58, max DD −31.57%** vs CTA index 367.08% / 5.47% / Sharpe 0.56 / DD −15.66% (period as in whitepaper).
- Peak AUM reported ~$3B. "Trend following plus nothing — forever"; ~100+ markets, later ~40 single-stock futures;
  average holding period extended to ~1 year; some trades held 3–5 years.
  Sources: https://cdn2.hubspot.net/hubfs/313774/History_Updated.pdf · https://thehedgefundjournal.com/chesapeake-capitals-jerry-parker/

**Famous real trades:** longevity itself; strong 2013–14 (single-stock trend + classic CTA year). In Turtle days: **lost 60% in one day**
and still finished that year up ~140% (his own account, Meb Faber podcast) — leverage of the era, not a model to copy.
Source: https://mebfaber.com/2017/01/04/episode-35-just-boiled-one-question-will-big-winners-pay-small-losses/

**System rules (public):** classic trend following, few moving parts, minimal optimisation; longer horizons over time to cut slippage;
near-100% systematic (rare discretionary de-risking in extreme vol).

**Risk/sizing:** volatility-scaled, diversified; deliberately stripped volatility vs original Turtle sizing to build an institution;
~15% standard deviation target zone in later years.

**Blowups/failures:** −31.57% max drawdown; post-2008 chop years; AUM shrinkage from peak. Survival via diversification + slower signals.

**Transfer to BTC:** slower is better — daily/weekly trend horizons, few parameters, no optimisation. Parker's career is evidence
*against* 15m signal-chasing and *for* boring, slow, diversified trend exposure.

**Testable rule (Hypothesis):** BTC weekly Donchian: long above prior 26-week high, exit below prior 13-week low (mirror short);
vol-target position to 15% annualised using 90d realised vol, cap leverage 1×; compare vs daily version on drawdown/Sharpe.

---

## 6. David Harding — AHL → Winton, industrialised research

**Verified record + sources**
- Co-founded AHL 1987 (Adam, Harding & Lueck); Man Group acquired AHL (1994); left 1997, founded Winton (trading Oct 1997, $1.6M, 2 staff).
- Winton peak AUM widely reported >$25–30B; ~$10B late 2023. Reported ~15% net/yr average as of 2013 (**reported**).
- NJ pension memo (2011): Winton Futures Fund $8.8B of $23.9B firm AUM; 120 futures markets; vol target 7–10% (peers 15–19%);
  ~70% trend / 30% non-price factors; 5yr annualised 11.43% to 2011.
  Sources: https://www.nj.gov/treasury/doinvest/pdf/AlternativeInvestments/HedgeFund/WintonFuturesFund.pdf · https://www.montexalpharail.com/wizards/david-harding

**Famous real trades:** Q1 2002 drawdown >20% — did **not** intervene in the system; recovered. 2018: publicly cut trend allocation
in multi-strategy fund 50%→~25% citing crowding ("if any trade gets very crowded it can backfire") — later reversed as mix shifted back to trend.

**System rules (public):** systematic momentum/trend across 100+ futures + non-price signals; statistical persistence as admission
criterion, not economic narrative; continuous research pipeline replacing decaying edges.

**Risk/sizing:** low vol target (7–10%), broad diversification, research-driven signal turnover.

**Blowups/failures:** no blowup; 2010s trend drought + crowding compressed returns and AUM — the institutional failure mode is slow decay, not explosion.

**Transfer to BTC:** treat every MaFin signal as a decaying edge needing scheduled re-validation; vol-target sizing;
add non-price features (funding, OI, basis) as diversifying sleeves rather than stacking correlated price signals.

**Testable rule (Hypothesis):** BTC trend sleeve (55/20 Donchian daily) vol-targeted to 20% annualised, plus funding-rate
mean-reversion sleeve (short when 7d avg funding > +0.05%/8h and price > 20d high — parameters Hypothesis), equal risk;
measure correlation and combined drawdown vs trend alone.

---

## 7. Leda Braga — BlueTrend → Systematica

**Verified record + sources**
- Led BlueCrest systematic (BlueTrend, from 2004); spun out as Systematica Investments Jan 2015 (founder/CEO).
- BlueTrend **reported +43% in 2008**; Bloomberg/SWI reported +11.8% annualised 2004–Jan 2015 (**single-source exact CAGR**).
- Schroder GAIA BlueTrend (UCITS wrapper): **+45.6% in 2022** (short rates, long commodities/USD), lumpy months, substantial drawdowns possible (high vol target).
- BlueTrend peak assets ~$15.4B (Apr 2013, reported); Systematica ~$13B (AMG, reported) and $23.79B regulatory AUM in 2026 Form ADV (filing).
  Sources: https://investingcannon.abhishek-garg.com/investors/071-leda-braga · https://uat.trustnet.com/news/13407572/the-best-of-the-best-funds-chosen-and-managed-by-women

**Famous real trades:** 2008 crisis year (+43% reported) and 2022 inflation year (+45.6% UCITS) — trend following as crisis convexity:
short bonds + long commodities/dollar while equities fell.

**System rules (public):** systematic trend across ~150 liquid futures markets, long/short any asset class; medium-term,
shorter/faster end of CTA spectrum; BlueTrend/SAM carry 10–15% non-trend sleeve; hypothesis-testing research culture.

**Risk/sizing:** high volatility target (drawdowns explicitly warned); diversification + derivatives infrastructure; model-risk governance.

**Blowups/failures:** whipsaw regimes (e.g. BlueTrend −6.4% in H1 2017 while Alternative Markets +11.2% — Reuters);
severe early-2025 drawdown in UCITS share class before recovering to +0.2% for 2025 (reported). No blowup.

**Transfer to BTC:** crisis-convexity framing — BTC trend sleeve should be judged on payoff in sustained moves (2022-style),
not win rate; faster medium-term signals suit BTC's speed better than Parker's 1-year holds, at the cost of whipsaw.

**Testable rule (Hypothesis):** BTC 12h Donchian(40/15) breakout, risk 0.5%, stop 2×ATR(20 on 12h), exit opposite channel;
report performance split by regime (trend vs range via ADX(14)>25 on daily) — expect range losses, trend gains; reject if not.

---

## 8. Jesse Livermore (1877–1940) — pivotal points and ruin

**Verified record + sources**
- No audited record exists. **Legend/reported:** ~$3M in 1907 panic, ~$100M shorting 1929 crash — biography/press figures, never verified.
- **Documented:** bankruptcy filings 1915 and March 1934 (1934: liabilities ~$2.26M vs assets ~$84–185k, figures vary by source);
  died by suicide 1940. *Reminiscences of a Stock Operator* (1923) is a novelised account — lessons, not evidence.
  Sources: https://finabase.io/learn/articles/jesse-livermore-speculator · https://www.tradepiko.com/blog/jesse-livermore-trading-strategy

**Famous real trades:** short into Oct 1929 after building positions through spring 1929 (reportedly down >$6M on paper first);
1907 panic shorts; Bethlehem Steel disciplined comeback trade after 1915 (novelised).

**System rules (public, from *How to Trade in Stocks*, 1940):** pivotal points (reversal + continuation; round numbers/new highs);
trade the line of least resistance; probe small, add only to winners ("buy on a scale up"), never average down;
sit tight in a correct position; cut losses fast; wait for the market to confirm before committing size.

**Risk/sizing:** in theory probe-then-pyramid; in practice leverage and size repeatedly destroyed him. The method and the man contradict each other — copy the method's risk logic, not his sizing.

**Blowups/failures:** bankrupt three times (by most counts); cotton losses after following another trader's advice (1915 era);
1929 fortune gone by 1934. Canonical proof that being right about direction ≠ keeping money.

**Transfer to BTC:** pivotal-point = Jayce key level / BOS logic in 1920s language: enter/add only on confirmed break of a level
that matters (prior high, round number), probe size first, add on confirmation, invalidation = back through the pivot.

**Testable rule (Hypothesis):** BTC daily: probe 0.25% risk on close above prior 30d high; add 0.25% on close above probe entry +1×ATR(14)
and again +2×ATR (max 0.75% total); stop = close back below pivot −0.5×ATR; exit trailing 10d low. Compare vs full-size immediate entry.

---

## 9. Nicolas Darvas (1920–1977) — the box

**Verified record + sources**
- Self-reported: >$2M profits ~1957–59 trading by cable while touring as a dancer; book *How I Made $2,000,000 in the Stock Market* (1960),
  120k copies by Dec 1960 (*Time*). **Disputed:** NY Attorney General (Dec 1960) said it could trace ~$216k, not $2M (couldn't reach foreign accounts);
  Darvas denied. Headline number = **self-reported, unresolved**.
  Sources: https://www.tradepiko.com/blog/nicolas-darvas-trading-strategy · https://maxmarkets.app/strategies/darvas/

**Famous real trades:** late-1950s growth-stock breakouts (e.g. early electronics names in his book); stops took him out of everything
in Aug 1957 bear market — the box stop as automatic regime filter.

**Exact system rules (public):** "techno-fundamental": (1) only stocks making new highs, ideally growing industry/earnings;
(2) box = ceiling (high not exceeded ~3 sessions) + floor (low holding ~3 sessions); (3) buy breakout above ceiling on rising volume;
(4) stop just below box floor, placed with the buy; (5) raise stop to each new higher box floor; add on successive breakouts; sell without argument on stop.

**Risk/sizing:** stop distance defines risk; no separate sizing formula published — position risk = entry-to-box-floor distance.
Asymmetric by design: small defined losses, open-ended winners.

**Blowups/failures:** early losses on tips/fundamentals before the method; no blowup after. Evidence risk: one bull-market run,
disputed accounting, survivorship in the telling.

**Transfer to BTC:** box = consolidation shelf under a high (Jayce supply shelf / reaction box). Breakout + volume + stop under shelf
is directly testable on BTC 4h/daily; new-high condition = no overhead supply, same logic as ATH breakouts.

**Testable rule (Hypothesis):** BTC daily: box ceiling = 20d high not exceeded for 3 sessions, floor = lowest low since;
buy-stop 0.1% above ceiling only if volume > 1.5× 20d median; stop 0.5% below floor; trail stop to new box floors;
risk 0.5% sized by stop distance; skip if box height > 2×ATR(14) (risk too wide).

---

## 10. Richard Wyckoff (1873–1934) — composite operator

**Verified record + sources**
- Broker, publisher (*Magazine of Wall Street*), educator; **no verified personal trading track record** — his legacy is a method,
  later formalised by followers into accumulation/distribution schematics. Treat performance claims about Wyckoff himself as **unverified**.
  Sources: https://ta.dac.sg/learn/wyckoff-phases · https://learn.nerdative.com/trading/lesson/TA8_3/

**Famous real trades:** none documented as his own; the "Composite Operator" campaign (accumulate → markup → distribute → markdown)
is a teaching model of informed money, not a trade record.

**System rules (public):** three laws — supply/demand, cause/effect (range length ∝ subsequent move), effort vs result (volume vs price progress).
Accumulation: PS → SC → AR → ST (Phase A), range/absorption (B), **spring + test** (C), SOS + LPS (D), markup (E).
Distribution mirrors: PSY → BC → AR → ST, **upthrust/UTAD**, SOW, LPSY, markdown. Entries at spring/test (long) or SOS/LPS;
invalidation below spring low. Phase labels are retrospective — real-time labelling is the hard part.

**Risk/sizing:** no numeric sizing system; risk defined by event invalidation (spring low / UT high). Modern users must bolt on
Hite/Turtle sizing — Wyckoff alone has no risk engine.

**Blowups/failures:** method failure mode is narrative overfitting: any range can be labelled accumulation after the fact.
Springs fail into real breakdowns; without volume confirmation and invalidation discipline it becomes storytelling.

**Transfer to BTC:** spring = liquidity sweep below range low + reclaim (Jayce sweep/reclaim, SMC stop-hunt) — same event, older name.
Effort-vs-result = volume/ CVD divergence at levels. Useful as entry *location* logic inside a trend/risk framework, not standalone.

**Testable rule (Hypothesis):** BTC 4h: define range = 30-bar high/low after ≥20% decline; spring = wick ≥0.3×ATR(14) below range low
with close back inside within 2 bars and volume ≥1.5× 30-bar median; long on retest holding above spring low, stop below spring low,
target range high then trailing 10-bar low; risk 0.5%. Mirror UTAD short. Label Hypothesis — spring edge on BTC is unproven until this test passes OOS.

---

## Batch synthesis — what transfers to MaFin/BTC

1. **Sizing before signals** (Dennis/Hite/Parker): volatility units, ≤1% (BTC: 0.25–0.5%) per bet, correlation caps, drawdown throttle.
2. **Slow beats clever** (Parker/Harding/Braga): daily+ horizons, few parameters, scheduled re-validation; edges decay and crowd.
3. **Convexity is the product** (all CTAs): many small losses, few large wins; judge by expectancy/DD across regimes, never win rate.
4. **Location logic** (Livermore/Darvas/Wyckoff ≈ Jayce): pivotal point / box breakout / spring-reclaim are one family —
   enter on confirmed break or failed break of a level that matters, invalidation on the other side. Hypothesis until backtested.
5. **Ruin is a sizing event** (Livermore, Dennis 1988): every blowup here came from size/leverage/override, not from a wrong idea.
