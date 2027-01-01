# Full `NIFTY 50` Technicals, Target-Deviation Analysis & Rectified Strategy Scorecard

- **Updated At (UTC):** `2027-01-01T21:19:03.445447+00:00` | **Latest NSE Bhavcopy:** `2027-01-01`
- **Coverage:** **`49/50` active `NIFTY 50` stocks** + `POLYCAB` watch (excluded stale/demerged: `['TATAMOTORS']`)
- **Dev / Unseen OOS Split:** Dev `2025-06-19`..`2026-08-13` (`285`d) | **OOS `2026-08-14`..`2027-01-01` (`95`d)**
- **Best OOS Strategy (by Sharpe, `n>=20`):** **`S7_HYBRID_BE_TRAIL_1.0atr`** (OOS Net `INR +15,878.84`, WR `57.7%`, Sharpe `+0.767`, DD `3.01%` vs OOS `BuyAndHold` `INR -11,152.98`)
- **Dev-Window Caution:** All 7 variants were net-negative on Dev (`2025-06-19`..`2026-08-13`); treat OOS outperformance as research evidence for forward paper tracking, not a proven live edge.
- **Forward Deviation Log (`signal_deviation_log.json`):** `16` logged (`0` resolved, `16` pending 10d exit)

## 1. Strategy Rectification: Dev (75%) vs Unseen OOS (25%) (`MAX_POSITIONS=5`, `0.5%` Risk Parity, `31.04 bps` Delivery RT)

| Variant | Dev Trades | Dev Net (INR) | Dev Sharpe | **OOS Trades** | **OOS WR** | **OOS Gross** | **OOS Cost** | **OOS Net (INR)** | **OOS Sharpe** | **OOS DD** |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `S1_ALL_MEETH_1.5sl_2.0t` | 14 | -36,164.79 | -1.763 | **11** | **54.5%** | +18,166.84 | 4,951.24 | **+13,215.60** | **+1.781** | 0.63% |
| `S2_IB_RECT_1.5sl_2.0t` | 95 | -12,665.89 | -0.231 | **24** | **37.5%** | -2,955.98 | 11,067.86 | **-14,023.84** | **-0.894** | 3.40% |
| `S3_IB_RECT_2.0sl_2.0t` | 89 | -15,194.89 | -0.330 | **24** | **37.5%** | -6,942.71 | 8,369.15 | **-15,311.85** | **-1.244** | 2.68% |
| `S4_IB_RECT_2.0sl_1.5t` | 93 | -32,469.70 | -0.722 | **25** | **40.0%** | -11,481.82 | 8,775.79 | **-20,257.61** | **-1.704** | 3.11% |
| `S5_IB_RECT_2.0sl_10d_time` | 76 | -36,915.31 | -0.793 | **22** | **36.4%** | -6,308.02 | 7,698.40 | **-14,006.42** | **-1.444** | 1.99% |
| `S6_HYBRID_IB+RSI30_2.0sl_time` | 130 | -55,337.19 | -0.914 | **47** | **42.6%** | +27,926.48 | 17,018.40 | **+10,908.08** | **+0.486** | 5.25% |
| `S7_HYBRID_BE_TRAIL_1.0atr` 🏆 | 148 | -36,742.37 | -0.597 | **52** | **57.7%** | +34,862.39 | 18,983.55 | **+15,878.84** | **+0.767** | 3.01% |
| `BuyAndHold` (`49` stocks, OOS) | — | — | — | 49 | — | -7,347.58 | 3,805.40 | **-11,152.98** | — | — |

## 2. Target-vs-Actual Deviation Root-Cause Analysis (`NIFTY 50`, `2.0×ATR` SL vs `2.0×ATR` T1 / `3.0×ATR` T2, `10d`)

| Filter / Setup | `n` | Avg Net (bps) | Target Shortfall *(med bps)* | `HIT_T2` | `HIT_T1` | `WHIPSAW_RECOVERED` | `FADE_AFTER_MOVE` | `TARGET_TOO_FAR` | `KNIFE_CATCH` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `RSI<30 (10d L)` | 680 | -37.8 | +154 | 4.9% | 26.5% | **4.7%** | **7.6%** | 15.1% | 41.2% |
| `InsideBar BO Long (all)` | 589 | +19.0 | +124 | 7.5% | 28.9% | **1.7%** | **7.3%** | 14.9% | 39.7% |
| `IB BO + ADX>=20/+DI` | 227 | +49.4 | +127 | 8.4% | 29.1% | **1.8%** | **7.9%** | 16.7% | 36.1% |
| `IB BO + HTF BULL` | 242 | -17.2 | +155 | 5.0% | 27.3% | **2.1%** | **7.9%** | 15.7% | 42.1% |
| `IB BO + HTF NEUT` | 117 | +3.4 | +94 | 6.8% | 29.9% | **0.9%** | **9.4%** | 13.7% | 39.3% |
| `IB BO + HTF BEAR` | 230 | +65.2 | +115 | 10.4% | 30.0% | **1.7%** | **5.7%** | 14.8% | 37.4% |
| `IB RECT (ADX>=20/+DI, HTF!=BEAR)` | 162 | +9.4 | +139 | 5.6% | 29.6% | **1.9%** | **8.6%** | 16.0% | 38.3% |
| `S1 (ALL MEETH GATES)` | 26 | -103.6 | +234 | 3.8% | 23.1% | **3.8%** | **7.7%** | 11.5% | 50.0% |

## 3. Full `50`-Stock `NIFTY 50` (+ `POLYCAB`) Latest Daily Snapshot

| Symbol | Sector | Close | `RSI(14)` | `ADX(14)` | `ATR%` | `Vol` | `HTF Wk` | `EMA Stack` | Pattern | Verdict |
| :--- | :--- | ---: | ---: | :--- | ---: | ---: | :--- | :--- | :--- | :--- |
| **`ADANIENT`** | Metals & Mining | ₹2,237.00 | 19.5 | 35.2 -DI | 2.85% | 0.17x | BEAR | 20<50<200 | — | `BUY_RSI<30` |
| **`SBILIFE`** | Financial Services | ₹1,677.70 | 29.3 | 19.5 -DI | 2.37% | 1.04x | BULL | 20<50<200 | — | `BUY_RSI<30` |
| **`TATASTEEL`** | Metals & Mining | ₹155.20 | 33.3 | 31.9 -DI | 2.17% | 0.37x | BEAR | 20<50<200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`RELIANCE`** | Energy | ₹1,230.70 | 34.2 | 40.2 -DI | 1.85% | 0.43x | BULL | 20<50<200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`INFY`** | IT | ₹1,074.00 | 37.1 | 17.3 -DI | 2.66% | 0.43x | NEUT | 20<50<200 | — | `WATCH_RSI<38` |
| **`LICI`** | Financial Services | ₹390.90 | 37.1 | 17.7 -DI | 1.90% | 0.22x | BULL | 20<50<200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`SHRIRAMFIN`** | Financial Services | ₹845.00 | 37.4 | 28.2 -DI | 2.90% | 0.20x | BEAR | 20<50<200 | IB_BO_LONG | `WATCH_RSI<38` |
| **`ULTRACEMCO`** | Construction Materials | ₹11,529.00 | 39.0 | 19.9 -DI | 2.32% | 0.65x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`BRITANNIA`** | FMCG | ₹4,599.00 | 39.1 | 20.4 -DI | 2.38% | 0.34x | BULL | 20<50<200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`DRREDDY`** | Healthcare | ₹1,313.80 | 40.6 | 30.0 -DI | 2.57% | 0.36x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`ASIANPAINT`** | Consumer Durables | ₹2,451.00 | 40.8 | 21.4 -DI | 2.26% | 0.31x | BULL | 20<50<200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`BAJAJFINSV`** | Financial Services | ₹1,804.90 | 43.6 | 21.9 -DI | 2.28% | 0.22x | BULL | Mixed | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`BEL`** | Capital Goods | ₹404.75 | 44.2 | 20.3 -DI | 2.33% | 0.30x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`POLYCAB`** | Capital Goods | ₹7,195.00 | 46.2 | 21.5 -DI | 3.00% | 0.48x | NEUT | Mixed | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`HINDALCO`** | Metals & Mining | ₹906.00 | 47.1 | 13.6 -DI | 2.27% | 0.39x | NEUT | 20<50<200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`HCLTECH`** | IT | ₹1,418.00 | 47.2 | 13.7 +DI | 2.84% | 0.40x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`HDFCBANK`** | Financial Services | ₹842.50 | 47.6 | 26.8 -DI | 1.92% | 0.29x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`TCS`** | IT | ₹2,506.00 | 48.8 | 14.5 -DI | 2.65% | 0.43x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`TITAN`** | Consumer Durables | ₹4,750.00 | 50.6 | 11.9 -DI | 2.21% | 0.29x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`POWERGRID`** | Power | ₹272.25 | 57.4 | 23.4 +DI | 2.09% | 0.36x | BULL | Mixed | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`SUNPHARMA`** | Healthcare | ₹2,139.00 | 62.9 | 49.5 +DI | 2.20% | 0.49x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`BPCL`** | Energy | ₹288.80 | 39.3 | 9.1 -DI | 2.19% | 0.82x | NEUT | 20<50<200 | — | `NO_TRADE` |
| **`BHARTIARTL`** | Telecommunication | ₹1,963.10 | 40.4 | 19.9 -DI | 2.02% | 0.32x | BEAR | Mixed | IB_BO_LONG | `BLOCKED (Counter-HTF)` |
| **`WIPRO`** | IT | ₹184.00 | 42.1 | 17.9 -DI | 2.50% | 0.24x | BEAR | Mixed | — | `NO_TRADE` |
| **`MARUTI`** | Automobile | ₹13,000.00 | 42.2 | 24.4 -DI | 2.32% | 1.38x | BULL | Mixed | — | `NO_TRADE` |
| **`ONGC`** | Energy | ₹216.65 | 42.5 | 25.5 -DI | 1.61% | 0.31x | BEAR | 20<50<200 | — | `NO_TRADE` |
| **`ADANIPORTS`** | Services | ₹1,817.90 | 43.4 | 21.5 -DI | 2.14% | 0.53x | NEUT | 20>50>200 | — | `NO_TRADE` |
| **`SBIN`** | Financial Services | ₹1,070.00 | 43.5 | 22.3 -DI | 2.09% | 0.57x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`TATACONSUM`** | FMCG | ₹1,088.10 | 43.6 | 24.8 -DI | 2.83% | 0.72x | BULL | 20>50>200 | IB_BO_LONG | `NO_TRADE` |
| **`TECHM`** | IT | ₹914.50 | 44.3 | n/a | 2.86% | 0.44x | NEUT | Mixed | — | `LOW_CONF (POST_SPLIT)` |
| **`HDFCLIFE`** | Financial Services | ₹575.00 | 44.4 | 16.0 -DI | 2.44% | 0.60x | BULL | Mixed | — | `NO_TRADE` |
| **`JSWSTEEL`** | Metals & Mining | ₹1,296.70 | 45.9 | 7.5 -DI | 1.97% | 0.43x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`HEROMOTOCO`** | Automobile | ₹5,260.00 | 46.0 | 12.1 +DI | 2.61% | 1.03x | BULL | Mixed | — | `NO_TRADE` |
| **`NTPC`** | Power | ₹315.90 | 46.4 | 11.7 -DI | 2.01% | 0.33x | BULL | 20<50<200 | — | `NO_TRADE` |
| **`CIPLA`** | Healthcare | ₹1,482.10 | 47.8 | 44.1 +DI | 2.30% | 0.41x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`ITC`** | FMCG | ₹297.25 | 49.6 | 16.0 +DI | 1.96% | 0.49x | BULL | Mixed | IB_BO_LONG | `BLOCKED (ADX<20 Chop)` |
| **`HINDUNILVR`** | FMCG | ₹2,134.80 | 50.2 | 19.6 +DI | 2.10% | 0.63x | BULL | Mixed | — | `NO_TRADE` |
| **`ICICIBANK`** | Financial Services | ₹1,627.40 | 51.5 | 27.0 +DI | 1.85% | 0.50x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`LT`** | Construction | ₹4,193.50 | 51.6 | 29.8 +DI | 1.71% | 0.40x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`GRASIM`** | Construction Materials | ₹3,132.00 | 51.7 | 15.2 +DI | 2.19% | 0.55x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`COALINDIA`** | Metals & Mining | ₹390.00 | 52.1 | 30.7 -DI | 1.68% | 0.90x | BEAR | 20<50<200 | IB_BO_LONG | `BLOCKED (Counter-HTF)` |
| **`NESTLEIND`** | FMCG | ₹1,310.00 | 54.5 | 20.3 +DI | 1.90% | 0.98x | BULL | 20<50<200 | — | `NO_TRADE` |
| **`M&M`** | Automobile | ₹3,467.30 | 54.8 | 29.1 +DI | 2.34% | 0.81x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`BAJFINANCE`** | Financial Services | ₹1,102.00 | 55.0 | 20.0 -DI | 2.53% | 0.40x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`KOTAKBANK`** | Financial Services | ₹519.10 | 56.2 | 39.7 +DI | 2.16% | 0.52x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`INDUSINDBK`** | Financial Services | ₹1,004.50 | 57.0 | 35.4 +DI | 2.81% | 0.29x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`AXISBANK`** | Financial Services | ₹1,423.20 | 57.5 | 29.9 +DI | 1.93% | 0.60x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`APOLLOHOSP`** | Healthcare | ₹9,628.50 | 64.6 | 38.2 +DI | 1.85% | 0.23x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`TRENT`** | Consumer Services | ₹3,423.00 | 67.5 | 25.4 +DI | 2.59% | 0.85x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`EICHERMOT`** | Automobile | ₹8,846.00 | 74.5 | 38.5 +DI | 2.15% | 3.64x | BULL | 20>50>200 | — | `NO_TRADE` |

- **Excluded stale/demerged:** `['TATAMOTORS']`

## Honest Note
- **Note:** In Section 2, `HIT_T2` reflects bars reaching `+3×ATR` before an earlier bar exited at `+2×ATR` (`HIT_T1`); `T1`/`T2` are deviation-tracking reference levels, while `S7` uses `2×ATR` initial SL, `+35 bps` breakeven trail once `+1×ATR` is hit (next bar onward), and a `10d` time exit.
- Paper-trading research only — never guarantees profit, contains zero live order endpoints, and flags `UNIVERSE_SURVIVORSHIP_WARNING` (current `NIFTY 50` constituents projected backwards) plus `DAILY_FALLBACK_WARNING` (EOD daily bars only).
