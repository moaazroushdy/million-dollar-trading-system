# Batch 5 — Swing, Momentum & Tail-Risk Masters

> Educational research, not financial advice. No profit is promised; leveraged trading can lose everything.
> Labels: **Verified** = organiser/regulator/filing or multiple reputable reports · **Reported** = press/self-reported, not audited · **Hypothesis** = transfer idea to test · **Recommendation** = risk rule to adopt/test.
> Record grades are honest: a famous percentage is not an audited lifetime record.

---

## 1. Linda Raschke — pattern library, small stops, longevity

**Verified/Reported record**
- **Reported (Medium):** Professional trader since 1981 (options floor), CTA/LBRGroup in the 1990s, retired from outside-money management ~2015, still trades own account; profiled in Schwager's *The New Market Wizards* (1992); co-authored *Street Smarts* (1996); IFTA Lifetime Achievement Award 2024.
- **Reported (Low–Medium):** Granat Fund ranked 17th of ~4,500 hedge funds over five years by BarclayHedge — widely repeated, no primary document retrieved. No complete audited public return series exists; vendor database figures exist but are database-reported, not a verified lifetime record.
- Sources: https://www.tapereader.us/blog/linda-raschke · https://investingcannon.abhishek-garg.com/investors/073-linda-bradford-raschke

**Famous real trades / setups**
- **Turtle Soup** (*Street Smarts*): fade a failed 20-day breakout — enter against the breakout when price makes a new 20-day high/low but fails to follow through, harvesting trend-followers' stops. **Verified as published setup; edge today = Hypothesis.**
- Early disaster: lost roughly $80k overnight on sold options around a takeover in the early 1980s, wiping out profits and going into debt (**Reported**, Schwager interview).

**Principles**
- Small library of named, written setups — each with entry, stop, target defined the night before.
- Three core ideas: pullback in trend, momentum divergence, breakout from quiet compression — plus failed-breakout fade.
- Trade only patterns you have rehearsed; journal and review weekly.

**Risk rules (Recommendation)**
- Fixed small stop on every trade (she cited ~$500 risk/contract in S&P futures, 3–5 points — **Reported**).
- Short holding periods (minutes–3 days); if it doesn't work fast, exit.
- Never sell naked convexity you cannot survive (the $80k lesson).

**Failures / caveats**
- No audited returns; "~70% winners" and "one losing year" are self-reported (**Low**).
- Setups from 1990s futures may decay; must re-test on BTC with fees/slippage.

**Transfer to BTC swing (Hypothesis)**
- Turtle Soup maps cleanly: 20-day Donchian breakout on BTC daily/4H that closes back inside within 1–2 bars = fade candidate, because breakout chasers' stops cluster beyond the level.
- Pullback-to-20EMA in a daily uptrend = Raschke-style swing entry aligned with Jayce HTF bias.

**One testable rule**
> BTC 4H: if price breaks the prior 20-bar high intrabar but closes back below it, short next bar open; stop above breakout high + 0.25×ATR(14); target 1.5R; only when daily trend is not strongly up (close < 50DMA or ADX<25). Backtest 3+ years, fees+funding+slippage, report expectancy/PF/maxDD vs random-entry baseline.

---

## 2. Mark Minervini — SEPA / VCP, contest-verified momentum

**Verified/Reported record**
- **Verified (High):** Won U.S. Investing Championship $1,000,000+ stock division in 2021 with **+334.8%** (organiser-reported, real-money contest, 338 entrants; prior record +119.1%).
- **Reported (Medium):** Won 1997 championship; **+155%** figure is his own, organiser confirms first place, not the percentage. "~220%/yr mid-1990s" is self-reported via Schwager — **not audited**.
- Sources: https://asianetnews.net/news/stock-trader-wins-u-s-investing-championship-a-second-time-breaks-record/ · https://www.tapereader.us/blog/mark-minervini

**Famous real trade**
- The 2021 contest year itself (+334.8% on a $1m+ account) — two contest wins 24 years apart is the strongest public evidence in this batch for swing momentum. **Verified (High) for 2021.**

**Principles (SEPA)**
- Trend Template: price above rising 50/150/200DMA, near 52-week high, relative strength leadership.
- Volatility Contraction Pattern (VCP): successive tighter pullbacks on drying volume, then breakout on expanding volume.
- Buy strength, not weakness; fundamentals (earnings acceleration) + technical pivot.

**Risk rules (Recommendation)**
- Hard stop ~5–8% max on stocks (his stated discipline); position size follows recent results (press when winning, cut size after losses).
- Sell into strength partially; never average down.

**Failures / caveats**
- Contest years are single-year, single-account; no audited multi-year record; method has no independent published test.
- Early career included regulatory/business setbacks (Quantech era) — biography is partly self-published.

**Transfer to BTC swing (Hypothesis)**
- VCP is timeframe-agnostic: BTC bases with contracting ATR/Bollinger bandwidth near highs + volume dry-up, then expansion breakout.
- Trend Template filter prevents counter-trend longs in bear regimes (MaFin's range-fade leak).

**One testable rule**
> BTC daily: close > 50DMA > 150DMA (rising), within 15% of 1-year high, 14-day ATR percentile < 30th of prior year; buy breakout of 20-day high on volume > 1.5× 50-day avg; stop 2×ATR or below pivot; trail 3×ATR. Test vs buy-and-hold and vs breakout without VCP filter.

---

## 3. William O'Neil — CAN SLIM, market-direction gate

**Verified/Reported record**
- **Verified (High):** Founded Investor's Business Daily (1984); *How to Make Money in Stocks* (1988); CAN SLIM derived from studying biggest winners (500 stocks 1953–93, later expanded).
- **Reported (Medium):** AAII's independent CAN SLIM screen (since 1998) reported strong long-run outperformance vs S&P 500 (figures vary by variant/date; e.g. 19.2%/yr to May 2023 for original screen per AAII). Screens are hypothetical, no slippage/taxes, survivorship caveats.
- **Verified (Medium):** A 20-year point-in-time S&P 500 replication found full CAN SLIM lagged the equal-weight index, with about half the drawdown — the sell rules worked, stock-picking on large caps lagged.
- Personal "5,000% over 25 years" claims: **Reported (Low)**, unaudited.
- Sources: https://www.aaii.com/journal/article/68036-a-tribute-to-william-o-neil-revisiting-the-can-slim-strategy · https://quanterlab.com/research/o-neil-s-can-slim-taken-apart-twenty-years-on-the-s-p-500-as-it-stood

**Famous real trade**
- No single verified trade; his edge claim is the system + IBD. The famous artifact is CAN SLIM itself and the 7–8% sell rule.

**Principles**
- C/A: current + annual earnings acceleration. N: new product/high. S: small float/supply. L: leader (relative strength ≥70). I: institutional sponsorship. M: market direction — **buy nothing in a falling market**.
- Buy breakouts from sound bases (cup-with-handle) near pivot, not extended chases.

**Risk rules (Recommendation)**
- Cut every loss at 7–8% below buy price, no exceptions (scale to ATR for BTC).
- Market gate (M) overrides all setups — the single most transferable rule.

**Failures / caveats**
- Earnings letters arrive late on large caps; high cash drag; screens ≠ tradable returns.
- Growth-stock momentum crashes hard in bear markets if M is ignored.

**Transfer to BTC swing (Hypothesis)**
- Replace earnings with on-chain/derivatives "acceleration": rising spot volume, ETF inflows, funding not extreme, relative strength vs ETH/alts.
- M = BTC daily trend/regime gate (Gemini GO / Jayce bias) before any long swing.

**One testable rule**
> Long BTC/alts only when BTC close > 200DMA and 50DMA rising (M gate); buy 55-day breakout with RS vs BTC in top decile; stop −8% or 2.5×ATR (whichever smaller); exit on close < 50DMA. Compare with/without M gate over 2019–present.

---

## 4. Dan Zanger — chart-pattern momentum, extreme record, extreme regime

**Verified/Reported record**
- **Reported (Medium):** Effron Enterprises performance letter (9 Aug 1999) measured **+29,223%** for the year ending 31 May 1999 vs +23% S&P 500; letter is published on his own site. Only first 12 months measured.
- **Reported (Low–Medium):** $10,775 → $18m in 18 months (Jun 1998–Dec 1999), peak ~$42m; Fortune (Dec 2000) reported ~$14.2m 1999 capital gains. No independent body certifies a "world record"; no audited returns since 1999.
- Sources: https://nasdaqstocks.com/motivational-trading-articles/how-dan-zanger-turned-10000-to-42000000-trading-stocks/ · https://www.tradepiko.com/blog/dan-zanger-trading-strategy

**Famous real trade**
- January 1999 CMGI position reportedly +210% in four trading days (**Reported**). The run was dot-com momentum on ~2:1 margin.

**Principles**
- Master few patterns deeply: bull flags, cup-with-handle, double bottoms, falling wedges — after studying thousands of charts.
- Breakout + volume surge in the strongest sector/leader; sell quickly if breakout fails.
- Trade far less than you think; wait for A+ patterns only (his later lesson).

**Risk rules (Recommendation)**
- ~1% risk per trade (his stated rule); exit immediately on failed breakout (close back below pivot).
- Margin only after mastery — his 2:1 margin in a bubble is **not** a template (Recommendation: 1–3x max, and only with proven edge).

**Failures / caveats**
- Lost more than half the peak when the bubble burst in 2000 (**Reported**). Regime-specific: 1998–99 internet mania ≠ normal markets.
- Newsletter sells patterns without disclosing holdings/audited results since.

**Transfer to BTC swing (Hypothesis)**
- Bull-flag breakout on BTC/ETH 4H–daily with volume expansion during risk-on regime; leaders only (highest RS alts).
- Failed-breakout immediate exit = Raschke Turtle Soup mirror.

**One testable rule**
> BTC 4H bull flag: impulse ≥3×ATR in ≤10 bars, then ≤38% retracement consolidation ≥5 bars with declining volume; buy break of flag high on volume >1.5× avg; stop below flag low; target measured move or 2R; exit if close back inside flag within 2 bars.

---

## 5. Michael Burry — deep-value research + asymmetric CDS short

**Verified/Reported record**
- **Reported (Medium):** Scion Capital (Nov 2000–Jun 2008) **+489.34% net** vs ~+2% S&P 500 (Michael Lewis reporting via investor letters; unaudited public series). 2007 reportedly +138% net; 2006 −18%.
- Sources: https://www.equationseries.com/books/trading/companies/scion-capital-michael-burry/ · https://hedgefundalpha.com/michael-burry-bio/

**Famous real trade — subprime CDS (2005–07)**
- Read loan-level mortgage prospectuses; concluded teaser-rate resets would spike defaults. Bought CDS protection on subprime RMBS starting 19 May 2005 ($60m from Deutsche Bank, **Reported**), scaling to >$1bn notional, paying heavy premiums while underwater ~2 years.
- Payoff 2007: ~$725m profit for investors, ~$100m for Burry (**Reported**, Lewis). Investor revolt/side-pocket nearly killed the fund first.

**Principles**
- Primary-source research: read the actual documents/data everyone else skips.
- Asymmetry: defined premium cost vs many-multiple payout; be early only with survivable carry.
- Concentration after exhaustive work; ignore consensus and mark-to-market mockery.

**Risk rules (Recommendation)**
- Size so 2 years of bleed cannot force liquidation; lock-up capital or own money for early contrarian bets.
- Predefine thesis invalidation (data that proves you wrong), not price pain alone.

**Failures / caveats**
- Being right early = investor revolt, −18% year, near-redemption death. Later macro calls have mixed, often unverified outcomes; 2025 deregistration/liquidation letter reported.
- Survivorship: many early shorts died before payoff.

**Transfer to BTC (Hypothesis)**
- Read primary data: exchange proof-of-reserves gaps, stablecoin issuer attestations, miner debt, ETF flow plumbing, liquidation cascades.
- Cheap convex puts when implied vol is depressed and leverage (funding/OI) is extreme = Burry-style asymmetry.

**One testable rule**
> When BTC funding > +0.05%/8h for 7+ days AND OI/spot-volume at 1-year high AND 25-delta put IV < 40th percentile, buy 30–60d 20% OTM puts costing ≤0.5% of portfolio/month; monetize on −20% drawdown. Backtest premium bleed vs payoff 2020–present.

---

## 6. John Paulson — greatest trade ever, then mean reversion of the manager

**Verified/Reported record**
- **Reported (Medium–High):** Paulson Credit Opportunities **+590% net in 2007**, Credit Opportunities II +352%; firm profit >$15bn; Paulson personally ~$3.7–4bn (Alpha/Institutional Investor rankings).
- Sources: https://www.institutionalinvestor.com/article/2btgd2idtfahw7g6wy3uo/portfolio/paulson-at-center-of-goldman-complaint · https://www.euromoney.com/article/27bjsstsqxhkmh1tkrfz8/best-hedge-fund/

**Famous real trade — subprime short (2006–07)**
- With analyst Paolo Pellegrini: BBB subprime tranches wiped out by ~7% pool losses, yet CDS insurance cost only ~1–2%/yr — payoff asymmetry ~50–100:1 (**Reported**).
- Dedicated funds (2006), ~$25bn notional short by mid-2007, ~$500m/yr premium as max loss. ABX collapse Feb 2007 → fund +66% that month (**Reported**).
- ABACUS 2007-AC1: SEC charged Goldman over disclosure; Goldman settled $550m; Paulson not charged, made ~$1bn on that deal per SEC complaint (**Verified as SEC allegation/settlement**).

**Principles**
- Find mispriced asymmetry where downside is premium, upside is par.
- Dedicated vehicle + aligned capital so the trade cannot be redeemed away.
- Scale aggressively once thesis + instrument are right; hire the analyst who sees it (Pellegrini).

**Risk rules (Recommendation)**
- Max loss = total premiums budgeted in advance; never let carry exceed pre-committed % of NAV.
- Counterparty risk: CDS/options only where payout is collateralized/cleared.

**Failures / caveats**
- Post-2007 record faded badly (gold, European banks, later fund losses/shrinkage — widely reported). One regime-defining trade ≠ repeatable process.
- Ethical/legal shadow via ABACUS selection role.

**Transfer to BTC (Hypothesis)**
- Hunt 50:1 mispricings: far-OTM puts in euphoria, basis/funding dislocations, depeg insurance when stablecoin risk is underpriced.
- Dedicated "tail sleeve" budget, separated from swing capital.

**One testable rule**
> Allocate fixed 0.5%/month premium budget to BTC puts 30% OTM, 1–2 month expiry, only when 30d IV percentile < 35; roll monthly; harvest 50% on 10×, rest on 25×. Measure portfolio CAGR/DD vs unhedged BTC over full cycles — judge on whole portfolio, not sleeve %.

---

## 7. Nassim Taleb — fat tails, barbell, ruin avoidance

**Verified/Reported record**
- **Reported (Low–Medium):** Financially independent after Black Monday 1987 (19 Oct 1987, Dow −22.6%) holding long out-of-the-money Eurodollar options at First Boston; exact personal P&L never published/audited.
- **Reported (Medium):** Empirica Capital (1999–2004); Empirica Kurtosis ~+56.9% in 2000; weak/losing calm years followed; closed 2004, returned capital (~$375m reported).
- Adviser ("Distinguished Scientist") to Universa since 2007, passive role — Universa returns are **not** Taleb's personal audited record.
- Sources: https://en.wikipedia.org/wiki/Nassim_Nicholas_Taleb · https://investingcannon.abhishek-garg.com/investors/080-nassim-nicholas-taleb

**Famous real trade**
- 1987 long-convexity book: small daily bleed, explosive payoff in a ~20-sigma (Gaussian-model) crash. Lesson: returns are fat-tailed; crash insurance is persistently underpriced (**Hypothesis with strong theoretical support**).

**Principles**
- Barbell: 80–90% ultra-safe, 10–20% convex bets; avoid the fragile middle.
- Never risk ruin; ergodicity first — survival > optimization.
- Skin in the game; distrust models that assume Gaussian tails (VaR).

**Risk rules (Recommendation)**
- Cap tail-hedge bleed budget in advance (e.g. ≤3%/yr of portfolio); if bleed forces behavior change, size is wrong.
- No short naked options, no leverage that can margin-call you in a gap.

**Failures / caveats**
- Empirica closed after calm years: clients/investors cannot tolerate bleed — the strategy's hardest risk is behavioral/career, not mathematical.
- 1987 figure unverified; books outsell audited trading proof.

**Transfer to BTC (Hypothesis)**
- BTC is fat-tailed by construction: barbell = spot/T-bills core + small long-put/call convexity sleeve; never leveraged perp as "core".
- Judge hedges on portfolio survival/CAGR, not win rate.

**One testable rule**
> Portfolio: 90% BTC spot (or 70% spot/20% T-bills), spend ≤0.25%/month on 25–35% OTM 1–2m puts; rebalance quarterly; compare maxDD and CAGR vs 100% spot 2018–present including premium bleed and option spreads.

---

## 8. Mark Spitznagel / Universa — systematic tail hedge, honest denominators

**Verified/Reported record**
- **Reported (Medium):** Universa Black Swan Protection Protocol **+3,612% in March 2020, +4,144% Q1 2020 — on required hedge capital**, per client letter via Bloomberg/Yahoo. Hypothetical 3.33% hedge + 96.67% S&P 500 portfolio: **+0.4% in March 2020** vs S&P −12.4% (firm-calculated illustration).
- **Verified (High):** Universa Form ADV (31 Mar 2026) reports ~$21.3bn regulatory AUM — mostly protection notional, not cash in options.
- Sources: https://copiocapital.com/blog/mark-spitznagel-universa-tail-hedging-allocation · https://www.tapereader.us/blog/mark-spitznagel

**Famous real trade**
- March 2020 COVID crash: far-OTM S&P puts (~30% OTM, monthly roll) exploded; monetized and kept protection on. October 2008: Universa funds reportedly +65% to +115% that month (**Reported**).

**Principles**
- Cost-effective risk mitigation must **raise portfolio CAGR**, not just cut drawdown (*Safe Haven*).
- Systematic, rules-based roll; no crash prediction — always insured.
- Geometric compounding: avoiding −50% beats chasing +50%.

**Risk rules (Recommendation)**
- Hedge budget ~0.5%/month premium (his published rule of thumb: 2-month puts ~30% OTM) — **Reported**; size by portfolio effect, never headline sleeve %.
- Pre-commit monetization/rebalance rules before the crash.

**Failures / caveats**
- Headline % uses tiny denominator; whole-portfolio effect is far smaller; calm-decade bleed is real (~0.22%/month estimated by critics in non-crash periods — **Reported estimate**).
- AQR/academic critics dispute long-run put-buying value; results depend on crash frequency and IV paid.

**Transfer to BTC tail-hedging (Hypothesis)**
- BTC crashes are deeper/faster (−50%+): puts are pricier (higher IV), so strike/expiry/budget must be re-derived, not copied from equities.
- Alternative convexity: long vol via options spreads to cut bleed.

**One testable rule**
> 96.67% BTC spot + 3.33% tail sleeve: monthly buy 30% OTM puts, 2m expiry, spend ≤0.5% NAV/month; monetize 50% at 10×; report whole-portfolio CAGR/maxDD vs spot-only over 2019–present. Reject if CAGR does not improve or DD cut < bleed cost.

---

## 9. Carl Icahn — activism: create the catalyst, don't predict it

**Verified/Reported record**
- **Reported (Medium):** ~31%/yr compounding 1968–2011 vs ~7% market (secondary summaries; not a single audited composite). Icahn Enterprises NAV fell from ~$5.6bn (Dec 2022) to ~$3.2bn (Dec 2025) per filings summaries; IEP units compounded deeply negative since Oct 2018.
- Sources: https://www.edgepedia.org/carl-icahn · https://iwpfinance.com/case-studies/carl-icahn-activist-playbook

**Famous real trades**
- **Netflix 2012–15:** ~10% stake at avg ~$58 (pre-split); profit estimates $825m–$2bn depending on source (**Reported, estimates vary**).
- **Apple 2013–16:** pushed buybacks; sold Apr 2016, reported ~$2bn profit (**Reported**).
- **Herbalife 2013–21:** long opposite Ackman's short, raised stake toward ~21%, board seats; Icahn said ~$1bn made (CNBC, **self-reported**); company bought back ~$600m from him in 2021.
- **Hertz 2020:** sold 39% stake at ~$2bn loss after bankruptcy (**Reported**) — same method, opposite outcome.

**Principles**
- Buy undervalued assets with a catalyst you can force: board seats, buybacks, spinoffs, breakup.
- Concentration + public pressure; management accountability as alpha source.
- Sum-of-parts > market price = margin of safety.

**Risk rules (Recommendation)**
- Only concentrate where you control/force the catalyst; otherwise diversify.
- Leverage at holding-company level (IEP) can destroy decades — cap structural leverage.

**Failures / caveats**
- TWA debt-loading, Hertz, IEP collapse, 2024 SEC settlement ($1.5m IEP + $500k Icahn, no admission) — governance and leverage risks are real.
- Activism needs size/control retail cannot replicate.

**Transfer to BTC (Hypothesis)**
- No board to capture in BTC; transfer = catalyst calendar (ETF flows, unlocks, halvings, governance votes in alts) + sum-of-parts for crypto equities/treasuries.
- "Icahn lift" analog: large buyer disclosure (13F/ETF) reprices float — trade the flow, not the story.

**One testable rule**
> Event rule: buy BTC/alt 5 days before scheduled catalyst (ETF decision, major unlock <2% supply, halving) only in daily uptrend; exit day after event or −1.5×ATR stop; measure event-window expectancy vs matched non-event days. No catalyst control = small size.

---

## 10. Bill Ackman — concentrated activism, cheap insurance, public conviction risk

**Verified/Reported record**
- **Verified (High):** Founded Pershing Square (2004); concentrated activist portfolio, 13F-disclosed longs.
- No single audited lifetime composite cited here; famous trades below are press/filing-reported.
- Sources: https://www.structurex-indicator.com/stories/bill-ackman/ · https://tradeonpurpose.com/executive/bill-ackman_at_pershing-square

**Famous real trades**
- **Herbalife short 2012–18 (loss):** ~$1bn bet, public pyramid-scheme campaign; FTC settled 2016 ($200m, restructuring, no shutdown); Ackman exited Feb 2018, loss estimated near $1bn (**Reported**, exact loss undisclosed). Icahn took the other side and won.
- **Valeant long (loss):** exited Mar 2017, losses reported above $4bn (**Reported**).
- **COVID hedge Feb–Mar 2020 (win):** ~$27m credit-index CDS protection → ~$2.6bn proceeds by 23 Mar 2020 (~100×), redeployed into stocks (**Reported**, Pershing letter/press). Fixed-cost insurance bought when cheap.

**Principles**
- Concentrated, research-deep positions; public thesis as catalyst.
- Buy insurance when consensus is complacent and premium is tiny vs portfolio.
- Monetize hedges into panic and buy quality assets — hedge as dry powder.

**Risk rules (Recommendation)**
- Shorts: defined-risk structures (puts) over naked short + public campaign; ego/public commitment is a position-sizing risk.
- Hedge budget fixed in advance (Ackman's was ~0.1% of NAV for 100× payoff — asymmetry, not prediction).

**Failures / caveats**
- Herbalife + Valeant show concentration + conviction + publicity can compound error for years.
- 13F shows longs only; derivatives (the best trade) are invisible — copying 13F ≠ copying Ackman.

**Transfer to BTC swing/tail (Hypothesis)**
- Ackman hedge = template: when BTC IV/funding show complacency (low IV, crowded longs), buy cheap puts; sell into liquidation cascade, buy spot.
- Never public-thesis short BTC naked; defined-risk puts only.

**One testable rule**
> Complacency hedge: if BTC 30d IV percentile < 25 AND funding ≥0 for 14 days AND price within 5% of ATH, spend 0.25% NAV on 60d 25% OTM puts; exit at 8× or expiry; proceeds buy spot if BTC −25% from ATH. Backtest 2019–present, count bleed years honestly.

---

## Batch synthesis — what actually transfers to MaFin/BTC

| Lesson | Masters | MaFin application (Hypothesis) |
|---|---|---|
| Market gate before setups | O'Neil (M), Minervini, Raschke | Gemini GO + Jayce HTF bias must agree; no longs in RANGE/NO_EDGE |
| Failed breakout = fuel | Raschke, Zanger | Turtle Soup fade vs breakout continuation — test both, don't assume |
| VCP/compression breakout | Minervini, Zanger, O'Neil | ATR/bandwidth contraction + volume expansion entry filter |
| Asymmetric cheap insurance | Burry, Paulson, Taleb, Spitznagel, Ackman | Fixed premium budget puts; judge on whole-portfolio CAGR/DD |
| Catalyst you can verify | Icahn, Ackman | ETF flows/unlocks calendar; no naked public shorts |
| Record honesty | All | Contest/audited > press > self-reported; sleeve % ≠ portfolio % |

**Non-negotiable (Recommendation):** risk 0.5–1%/trade, hard stop, daily/weekly loss caps, leverage 1–3x until live-proven, fees+funding+slippage in every backtest, ≥200 non-overlapping OOS trades before scaling. Every rule above is a hypothesis until it passes that gate.
