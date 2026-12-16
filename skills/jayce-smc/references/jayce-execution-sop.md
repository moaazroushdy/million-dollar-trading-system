# Jayce — Pre-Trade Execution SOP

Execution detail for `jayce-smc-compined.md`: the final consolidated pre-trade SOP (pre-session risk, cycle + BASE/satellite/TF2, >30% body breakout, inducement, POI/IFVG/Double POI, 5-gate FVG selection, PAC, 10-point matrix, order placement, 1:1 partial + breakeven, checklist). Open when running a session or coding the entry gate. The main document resolves its conflicts with the rulebook (partial at 1:1 here vs 1:2 there; FVG room floor 1:2 vs matrix R:R >=1:2.5).

### Jayce Pham’s NCI Trading System: Complete Pre-Trade Execution Standard Operating Procedure (SOP)

This Standard Operating Procedure (SOP) consolidates **Jayce Pham’s New Concept Integration (NCI)** framework—incorporating **Market Structure**, **Smart Money Concepts (SMC)**, **Supply & Demand (S&D) Zones**, **Volume Spread Analysis (VSA/OBV)**, and the **2026 Strategy Upgrades** (4 Candle Types, PAC Standard, Market Cycle Phases, TF/2 Standard, and Double POI Optimization).

---

### Phase 0: Pre-Session & Risk Calibration
*Execute before opening any charts or placing orders.*

* **Account Risk Limit**: Maximum risk per trade is **0.5% to 1.0%** of total equity. Maximum daily drawdown limit is **2%**.
* **Session Hard Stop**: If **2 consecutive losses** occur in a single session, close the execution terminal for the remainder of the day.
* **High-Impact News Gate**: No new entries are permitted within **2 hours before or after** major economic releases (FOMC, CPI, NFP) or high-impact crypto news.
* **Asset Constraint**: Limit session monitoring to **1–3 core assets** (e.g., BTC/USDT) to avoid over-monitoring.

---

### Phase 1: Market Cycle & Multi-Timeframe System

#### 1. Macro Market Cycle Phase
Identify the macro phase before establishing directional bias:
* **Accumulation**: Sideways consolidation following a markdown. *Strategy*: Mark demand zones, wait for a bullish Break of Structure (BOS) out of the range.
* **Markup (Bullish Trend)**: Series of Higher Highs (HH) and Higher Lows (HL). *Rule*: **Long setups only** from Discount demand zones. Shorting supply zones during Markup is strictly prohibited.
* **Distribution**: Sideways consolidation following a markup. *Strategy*: Mark supply zones, wait for a bearish Change of Character (CHoCH).
* **Markdown (Bearish Trend)**: Series of Lower Lows (LL) and Lower Highs (LH). *Rule*: **Short setups only** from Premium supply zones. Longing demand zones during Markdown is strictly prohibited.

#### 2. The Timeframe Architecture (BASE + Satellites)
* **BASE Timeframe (Anchor)**: 4H (for swing trading) or 1H (for intraday/scalping). Establishes macro structure, primary key levels, and baseline trend.
* **Satellite Timeframes**:
  * **Higher Satellite (Daily)**: Verifies macro support/resistance and cycle phase.
  * **Lower Satellite (M15 / M5 / M1)**: Used strictly for zone refinement, lower-timeframe (LTF) structural confirmation, and entry timing.

#### 3. The TF/2 vs. Single TF (Level 4) Decision Gate
* **TF/2 Standard**: Examines 2–3 lower charts (e.g., M15 supported by M5 and M10) to confirm momentum and valid pullbacks.
* **Single TF (Level 4) Invalidation Rule**: When the **BASE timeframe** reaches a major decision point (HTF Key Level + Cycle Turning point), **stop dropping to lower timeframes**. LTF signals at HTF inflection boundaries carry elevated noise.

---

### Phase 2: Quantitative Market Structure Mapping

```
                     [ JAYCE STRUCTURAL MACRO TOPOLOGY ]

   $86,000 ───────────┌────────────────────────────────────────────────────────┐
   (Key Level 1)      │  DOWN KEY LEVEL (Proximal = Open, Distal = High)   │
   $85,200 ───────────└────────────────────────────────────────────────────────┘
                      │
                      │  [ MACRO IMPULSE WAVE ] (No minor micro-wicks connected!)
                      ▼
   $83,000 ───────────────┬────────────────────────── [ VALID BREAKOUT ]
                          │ (>30% of candle body closed below previous low)
                          ▼
                      Low 1 ($82,000)
                          │
                          │  [ VALID PULLBACK WAVE ]
                          ▲
   $84,500 ───────────┌───┴────────────────────────────────────────────────────┐
   (Key Level 2)      │  DOWN KEY LEVEL (New peak formed by the pullback)  │
   $84,000 ───────────└────────────────────────────────────────────────────────┘
```

#### 1. Valid Breakout & Body-Close Rule
* **Body Close Mandatory**: Structural breaks (**BOS** or **CHoCH**) require a **candle body close** beyond the structural swing point. Wicks past structural levels represent liquidity sweeps, not structural breaks.
* **The >30% Body Penetration Standard**: For a primary breakout candle to confirm a new structural leg or Key Level, **more than 30% of the candle's total body** must close outside the breakout boundary.

#### 2. Valid Pullback Standard
To eliminate minor candle noise, a leg is recognized as a valid structural pullback only if it meets one of these criteria:
1. **Two Marubozu Standard**: Two consecutive Marubozu candles moving in the pullback direction.
2. **Marubozu + Pause**: A strong Marubozu candle followed by a small Doji or Pinbar.
3. *Invalidation*: If price prints a large Pinbar immediately after a Marubozu without consolidation, it is classified as an invalid pullback and treated as internal range noise.

---

### Phase 3: Liquidity Mapping & Inducement Sequence

```
                     [ BULLISH STRUCTURE & CONFLUENCE ]

    Higher High (HH) ─────────────────────────────┐ (External Liquidity Target)
                                                 │
                                                 ▼
    Liquidity Sweep ───┐                     [ DISPLACEMENT LEG ]
    (Equal Lows)       │                         (BOS + Fresh FVG)
                       ▼                         │
    Higher Low (HL)  ──┴─────────────────────────┴── [ BUY ENTRY POI ]
                       (Key Support + Order Block / Discount Zone)
```

1. **Identify Liquidity Pools**:
   * **External Liquidity**: Major HTF swing highs (Buy-Side Liquidity / BSL) and swing lows (Sell-Side Liquidity / SSL).
   * **Internal Liquidity**: Equal Highs (EQH), Equal Lows (EQL), session extremes (Asian High/Low), and internal swing points.
2. **The 4-Step Inducement Sequence**:
   * **Step 1**: Price approaches a known liquidity pool (building retail stop clusters).
   * **Step 2 (The Sweep)**: Price pokes beyond the extreme level (triggering stop-loss market orders).
   * **Step 3 (The Reclaim)**: Price **immediately reclaims and closes back inside** the established structural range.
   * **Step 4 (Displacement Shift)**: Price executes an aggressive displacement move in the opposite direction, creating an LTF **CHoCH** and leaving a fresh **Fair Value Gap**.
   * *Rule*: A liquidity sweep alone is **never** an entry trigger. Entry occurs only after displacement confirms structural shift.

---

### Phase 4: Point of Interest (POI) & Imbalance Selection

#### 1. Order Block (OB) Validation
An Order Block is valid only if it represents the **last opposing candle** before an aggressive displacement leg that causes a BOS/CHoCH and creates a fresh FVG.
* **Freshness**: The OB must be completely unmitigated (untested).
* **Width Standard**: The OB width must be **\\(\le 1.5\times \text{ATR}\\)**. If wider, refine entry to the **50% body midpoint**.

#### 2. Fair Value Gap (FVG) & Inversion FVG (IFVG)
* **Fair Value Gap**: A 3-candle imbalance where Candle 1's wick does not overlap Candle 3's wick.
  * Bullish FVG Interval: \\([\text{High of Candle 1}, \text{Low of Candle 3}]\\).
  * Bearish FVG Interval: \\([\text{Low of Candle 3}, \text{High of Candle 1}]\\).
  * **Consequent Encroachment (CE)**: The 50% midpoint of the FVG spatial range.
* **Inversion FVG (IFVG)**: When price aggressively displaces *through* an established FVG with body closes, the gap flips roles (e.g., a violated bullish FVG becomes resistance).

#### 3. Double Order Block (Double POI) Optimization
When two valid POIs form in close proximity:
* **Confirmation Method**: Prohibit blind limit orders at POI 1. Require price to test either POI 1 or POI 2 and print an LTF sweep + LTF CHoCH before entering.
* **Position-Splitting Method**: Divide the total risk budget (e.g., 1.0% risk) into **0.5% at POI 1** and **0.5% at POI 2**.

---

### Phase 5: The 5-Gate FVG Selection Protocol

Before executing a limit order inside an FVG, the gap must pass all 5 sequential gates:

| Gate | Filter Name | Standard Criteria | Invalidation Condition |
| :---: | :--- | :--- | :--- |
| **Gate 1** | **Size Refinement** | HTF FVG must be well-proportioned relative to ATR; oversized gaps must be refined to internal LTF gaps. | Overly massive gaps inflating stop-loss distance are discarded. |
| **Gate 2** | **Location** | Longs strictly in Discount (\\(<50\%\\) of swing); Shorts strictly in Premium (\\(>50\%\\)). | Longs in Premium or Shorts in Discount are invalidated. |
| **Gate 3** | **Room** | Minimum **1:2 Risk-to-Reward ratio** available to the opposing structural barrier. | Setups offering \\(<1:2\\) R:R to opposing liquidity are rejected. |
| **Gate 4** | **Context** | Direction must align with HTF market structure and market cycle phase. | Gaps running counter to HTF structure without an HTF sweep context are ignored. |
| **Gate 5** | **Confirmation** | Price enters HTF POI, executes LTF sweep, prints LTF CHoCH, and leaves a fresh LTF FVG ("FVG in FVG"). | Blind limit entries without LTF structural confirmation inside HTF POI are prohibited. |

---

### Phase 6: Price Action Confirmation (PAC) Standard

Every candle entering a POI is classified into one of **4 Candle Power Types**:

| Candle Type | Quantitative Definition | Contextual Meaning | Execution Rule |
| :--- | :--- | :--- | :--- |
| **Marubozu** | Body \\(\ge 80\%\\) of total range. | High directional conviction. | Required for valid BOS/CHoCH. |
| **Pinbar** | Wick \\(\ge 2\times\\) body length; body in upper/lower \\(30\%\\). | High fluctuation / Rejection. | Rejection/sweep signal. |
| **Doji** | Body \\(\le 10\%\\) of total range. | Indecision / Balance. | **DO NOT TRADE**. |
| **Normal** | Mid-range parameters. | Unclear power. | Requires surrounding context. |

**The PAC Execution Gate**: When price pokes into a POI, the next **1–2 candles** on the entry timeframe must print a **Bullish/Bearish Marubozu** or a **Pinbar with immediate range reclaim**. If the reaction candle prints a **Doji or Normal candle**, immediate limit entries are invalidated—wait for subsequent candle confirmation.

---

### Phase 7: The 10-Point Confluence Matrix

Calculate the setup score across 10 evaluation layers before placing orders:

| Layer | Evaluation Criterion | Weight / Requirement |
| :---: | :--- | :--- |
| **1** | **Market Cycle Alignment** (Markup = Long, Markdown = Short) | Mandatory |
| **2** | **BASE Structure Alignment** (Pro-trend) | Mandatory |
| **3** | **Liquidity Sweep Completed & Reclaimed** | Mandatory |
| **4** | **Structure Shift Confirmed** (BOS or CHoCH via Body Close) | Mandatory |
| **5** | **Zone Validity** (Fresh Tier 1/2 S&D, Fresh OB/FVG) | Mandatory |
| **6** | **Premium / Discount Location** (Fib \\(<50\%\\) Long, \\(>50\%\\) Short) | Mandatory |
| **7** | **PAC Standard Confirmed at POI** (Marubozu/Pinbar) | Mandatory |
| **8** | **LTF Micro-Entry Timing** (M5/M1 CHoCH or FVG in FVG) | Preferred |
| **9** | **Volume Confirmation** (VSA Volume Spike on displacement) | Preferred |
| **10** | **Risk-to-Reward Ratio \\(\ge 1:2.5\\)** | Mandatory |

* **10/10 Score**: **A+ Setup** \\(\rightarrow\\) Execute with 100% standard position size.
* **7–9/10 Score**: **B Setup** \\(\rightarrow\\) Execute with 50% reduced position size.
* **Score \\(< 7/10\\)**: **NO TRADE** \\(\rightarrow\\) Discard setup immediately.

---

### Phase 8: Order Placement & Execution Protocols

1. **Limit Entry Placement**:
   * Set Buy/Sell Limit order at the **proximal edge** or **50% CE midpoint** of the LTF FVG/IFVG.
2. **Stop Loss Placement**:
   * Position Stop Loss strictly **beyond the structural extreme** formed by the liquidity sweep.
   * Add a technical buffer equal to **\\(0.3\times \text{ATR}\\)** beyond the sweep extreme to account for volatility spikes.
3. **Position Sizing Formula**:
\\[\text{Position Size (Units)} = \frac{\text{Account Balance} \times \text{Risk \%}}{\lvert \text{Entry Price} - \text{Stop Loss Price} \rvert}\\]

---

### Phase 9: Trade Management & Capital Preservation Rules

1. **1:1 RR Partial & Breakeven Rule**:
   * When price reaches a **1:1 Risk-to-Reward ratio** relative to the entry price, **liquidate 50% of the position**.
   * Immediately adjust the Stop Loss on the remaining 50% position to **Break-Even (BE / Entry Price)**.
2. **Dynamic Trailing Stop Protocol**:
   * As price continues toward primary HTF targets, trail the stop loss behind newly formed **Lower Highs** (for short positions) or **Higher Lows** (for long positions) following each subsequent lower-timeframe Break of Structure.
3. **Primary Profit Target**:
   * Target the primary opposing **HTF Liquidity Pool** (Equal Highs, Equal Lows, or Previous Session Extremes).

---

### Master Pre-Trade Checklist (Quick Reference)

```
PRE-SESSION:
[ ] BASE Timeframe locked & Macro Market Cycle identified
[ ] News calendar verified (No high-impact releases within 2 hours)
[ ] Daily risk cap (2%) & max 2 losses per session rule active

ANALYSIS & CONFLUENCE:
[ ] HTF Market Structure & Key Levels mapped via Body Closes
[ ] Sell-Side / Buy-Side Liquidity swept & reclaimed
[ ] Displacement leg created fresh FVG + OB
[ ] FVG passed 5-Gate Selection Protocol (Size, Location, Room, Context, Confirmation)
[ ] POI confirmed via PAC Standard (Marubozu/Pinbar; no Doji)
[ ] Confluence Matrix Score >= 7/10

EXECUTION & RISK:
[ ] Limit Order placed at FVG CE / OB Proximal Edge
[ ] Stop Loss set beyond sweep extreme + 0.3x ATR buffer
[ ] R:R >= 1:2.5 to opposing structural boundary
[ ] 50% Partial Limit set at 1:1 R:R with BE move trigger
```
