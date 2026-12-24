# Full `NIFTY 50` Technicals, Target-Deviation Analysis & Rectified Strategy Scorecard

- **Updated At (UTC):** `2026-12-24T14:15:37.954868+00:00` | **Latest NSE Bhavcopy:** `2026-12-24`
- **Coverage:** **`49/50` active `NIFTY 50` stocks** + `POLYCAB` watch (excluded stale/demerged: `['TATAMOTORS']`)
- **Dev / Unseen OOS Split:** Dev `2025-06-12`..`2026-08-06` (`285`d) | **OOS `2026-08-07`..`2026-12-24` (`95`d)**
- **Best OOS Strategy (by Sharpe, `n>=20`):** **`S7_HYBRID_BE_TRAIL_1.0atr`** (OOS Net `INR +13,610.78`, WR `56.0%`, Sharpe `+0.666`, DD `3.32%` vs OOS `BuyAndHold` `INR -13,823.28`)
- **Dev-Window Caution:** All 7 variants were net-negative on Dev (`2025-06-12`..`2026-08-06`); treat OOS outperformance as research evidence for forward paper tracking, not a proven live edge.
- **Forward Deviation Log (`signal_deviation_log.json`):** `3` logged (`0` resolved, `3` pending 10d exit)

## 1. Strategy Rectification: Dev (75%) vs Unseen OOS (25%) (`MAX_POSITIONS=5`, `0.5%` Risk Parity, `31.04 bps` Delivery RT)

| Variant | Dev Trades | Dev Net (INR) | Dev Sharpe | **OOS Trades** | **OOS WR** | **OOS Gross** | **OOS Cost** | **OOS Net (INR)** | **OOS Sharpe** | **OOS DD** |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `S1_ALL_MEETH_1.5sl_2.0t` | 14 | -47,585.84 | -2.349 | **10** | **50.0%** | +16,715.59 | 4,618.55 | **+12,097.04** | **+1.625** | 0.63% |
| `S2_IB_RECT_1.5sl_2.0t` | 93 | -9,964.91 | -0.183 | **23** | **34.8%** | -10,395.33 | 10,609.00 | **-21,004.33** | **-1.385** | 3.09% |
| `S3_IB_RECT_2.0sl_2.0t` | 89 | -4,246.63 | -0.092 | **23** | **34.8%** | -10,603.40 | 8,022.64 | **-18,626.04** | **-1.468** | 2.51% |
| `S4_IB_RECT_2.0sl_1.5t` | 92 | -19,645.64 | -0.437 | **24** | **37.5%** | -11,603.99 | 8,429.29 | **-20,033.28** | **-1.662** | 2.61% |
| `S5_IB_RECT_2.0sl_10d_time` | 77 | -16,007.08 | -0.338 | **21** | **33.3%** | -13,056.23 | 7,351.89 | **-20,408.13** | **-2.133** | 2.04% |
| `S6_HYBRID_IB+RSI30_2.0sl_time` | 130 | -42,258.02 | -0.681 | **45** | **44.4%** | +23,592.08 | 16,338.15 | **+7,253.92** | **+0.324** | 5.46% |
| `S7_HYBRID_BE_TRAIL_1.0atr` 🏆 | 149 | -23,835.20 | -0.379 | **50** | **56.0%** | +31,920.70 | 18,309.92 | **+13,610.78** | **+0.666** | 3.32% |
| `BuyAndHold` (`49` stocks, OOS) | — | — | — | 49 | — | -10,017.87 | 3,805.40 | **-13,823.28** | — | — |

## 2. Target-vs-Actual Deviation Root-Cause Analysis (`NIFTY 50`, `2.0×ATR` SL vs `2.0×ATR` T1 / `3.0×ATR` T2, `10d`)

| Filter / Setup | `n` | Avg Net (bps) | Target Shortfall *(med bps)* | `HIT_T2` | `HIT_T1` | `WHIPSAW_RECOVERED` | `FADE_AFTER_MOVE` | `TARGET_TOO_FAR` | `KNIFE_CATCH` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `RSI<30 (10d L)` | 681 | -36.6 | +159 | 4.8% | 26.3% | **5.0%** | **7.5%** | 15.0% | 41.4% |
| `InsideBar BO Long (all)` | 587 | +19.9 | +124 | 7.5% | 29.0% | **1.7%** | **7.2%** | 15.2% | 39.5% |
| `IB BO + ADX>=20/+DI` | 221 | +53.1 | +121 | 8.6% | 29.0% | **1.8%** | **7.7%** | 17.2% | 35.7% |
| `IB BO + HTF BULL` | 235 | -8.9 | +143 | 5.1% | 28.1% | **2.1%** | **7.7%** | 16.2% | 40.9% |
| `IB BO + HTF NEUT` | 117 | +2.9 | +92 | 6.8% | 29.9% | **0.9%** | **7.7%** | 14.5% | 40.2% |
| `IB BO + HTF BEAR` | 235 | +57.2 | +119 | 10.2% | 29.4% | **1.7%** | **6.4%** | 14.5% | 37.9% |
| `IB RECT (ADX>=20/+DI, HTF!=BEAR)` | 152 | +19.0 | +130 | 5.9% | 30.3% | **2.0%** | **7.9%** | 17.1% | 36.8% |
| `S1 (ALL MEETH GATES)` | 26 | -137.2 | +234 | 3.8% | 19.2% | **7.7%** | **7.7%** | 11.5% | 50.0% |

## 3. Full `50`-Stock `NIFTY 50` (+ `POLYCAB`) Latest Daily Snapshot

| Symbol | Sector | Close | `RSI(14)` | `ADX(14)` | `ATR%` | `Vol` | `HTF Wk` | `EMA Stack` | Pattern | Verdict |
| :--- | :--- | ---: | ---: | :--- | ---: | ---: | :--- | :--- | :--- | :--- |
| **`ADANIENT`** | Metals & Mining | ₹2,286.80 | 22.5 | 29.1 -DI | 3.08% | 0.50x | BEAR | 20<50<200 | — | `BUY_RSI<30` |
| **`RELIANCE`** | Energy | ₹1,228.80 | 30.0 | 35.3 -DI | 1.97% | 0.56x | BULL | 20<50<200 | — | `BUY_RSI<30` |
| **`INDUSINDBK`** | Financial Services | ₹1,015.20 | 62.9 | 34.7 +DI | 2.87% | 1.58x | BULL | 20>50>200 | IB_BO_LONG | `BUY_IB_RECT` |
| **`ADANIPORTS`** | Services | ₹1,797.30 | 34.2 | 20.4 -DI | 2.28% | 0.84x | BULL | 20>50>200 | IB_BO_SHORT | `WATCH_RSI<38` |
| **`POLYCAB`** | Capital Goods | ₹7,085.00 | 34.4 | 19.7 -DI | 2.51% | 0.68x | NEUT | Mixed | — | `WATCH_RSI<38` |
| **`BHARTIARTL`** | Telecommunication | ₹1,940.00 | 35.0 | 20.4 -DI | 2.23% | 1.05x | BULL | 20>50>200 | IB_BO_SHORT | `WATCH_RSI<38` |
| **`TATASTEEL`** | Metals & Mining | ₹158.41 | 35.5 | 27.3 -DI | 2.10% | 0.52x | BEAR | 20<50<200 | — | `WATCH_RSI<38` |
| **`WIPRO`** | IT | ₹182.13 | 37.2 | 20.4 -DI | 2.80% | 0.49x | NEUT | Mixed | — | `WATCH_RSI<38` |
| **`ASIANPAINT`** | Consumer Durables | ₹2,470.00 | 40.5 | 18.0 -DI | 2.32% | 0.32x | BULL | Mixed | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`COALINDIA`** | Metals & Mining | ₹383.00 | 41.3 | 27.7 -DI | 1.57% | 0.51x | BEAR | 20<50<200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`DRREDDY`** | Healthcare | ₹1,329.50 | 42.4 | 26.1 -DI | 2.55% | 0.98x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`BAJAJFINSV`** | Financial Services | ₹1,823.70 | 47.2 | 21.1 -DI | 2.20% | 0.31x | BULL | Mixed | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`AXISBANK`** | Financial Services | ₹1,393.30 | 49.0 | 38.9 +DI | 2.03% | 0.70x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`BAJFINANCE`** | Financial Services | ₹1,075.00 | 49.6 | 23.4 -DI | 2.61% | 0.49x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`HINDALCO`** | Metals & Mining | ₹919.55 | 49.7 | 9.9 -DI | 2.04% | 0.52x | NEUT | 20<50<200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`TATACONSUM`** | FMCG | ₹1,140.00 | 52.5 | 28.1 +DI | 2.40% | 0.32x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`ICICIBANK`** | Financial Services | ₹1,630.00 | 52.8 | 35.4 +DI | 1.86% | 0.67x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`HDFCBANK`** | Financial Services | ₹859.80 | 56.4 | 31.2 +DI | 1.90% | 0.56x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`CIPLA`** | Healthcare | ₹1,536.60 | 58.9 | 49.0 +DI | 2.35% | 0.93x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`APOLLOHOSP`** | Healthcare | ₹9,457.50 | 60.3 | 43.2 +DI | 1.90% | 0.79x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`TECHM`** | IT | ₹890.70 | 37.4 | n/a | 3.37% | 0.78x | NEUT | Mixed | — | `LOW_CONF (POST_SPLIT)` |
| **`INFY`** | IT | ₹1,083.50 | 38.2 | 17.7 -DI | 3.04% | 0.53x | BEAR | Mixed | IB_BO_SHORT | `NO_TRADE` |
| **`SHRIRAMFIN`** | Financial Services | ₹872.30 | 38.4 | 20.6 -DI | 2.83% | 0.29x | NEUT | 20<50<200 | — | `NO_TRADE` |
| **`SBILIFE`** | Financial Services | ₹1,739.50 | 38.5 | 20.0 -DI | 2.27% | 0.49x | BULL | Mixed | — | `NO_TRADE` |
| **`BRITANNIA`** | FMCG | ₹4,691.60 | 39.1 | 15.6 -DI | 2.28% | 0.32x | BULL | 20<50<200 | — | `NO_TRADE` |
| **`ONGC`** | Energy | ₹216.54 | 39.6 | 27.5 -DI | 1.47% | 0.58x | BEAR | 20<50<200 | — | `NO_TRADE` |
| **`BPCL`** | Energy | ₹291.80 | 41.5 | 10.6 -DI | 2.31% | 0.67x | BULL | 20<50<200 | — | `NO_TRADE` |
| **`ULTRACEMCO`** | Construction Materials | ₹11,797.00 | 42.5 | 21.7 -DI | 2.17% | 0.68x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`HCLTECH`** | IT | ₹1,394.00 | 42.5 | 17.9 -DI | 3.29% | 0.42x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`HEROMOTOCO`** | Automobile | ₹5,230.00 | 43.0 | 13.6 -DI | 2.70% | 0.32x | BULL | Mixed | — | `NO_TRADE` |
| **`LICI`** | Financial Services | ₹401.50 | 44.0 | 14.2 -DI | 1.86% | 0.13x | BULL | Mixed | — | `NO_TRADE` |
| **`TCS`** | IT | ₹2,474.90 | 44.2 | 18.2 -DI | 2.82% | 0.55x | BULL | 20>50>200 | IB_BO_SHORT | `NO_TRADE` |
| **`MARUTI`** | Automobile | ₹13,231.00 | 45.2 | 22.9 -DI | 2.18% | 0.69x | BULL | Mixed | — | `NO_TRADE` |
| **`NESTLEIND`** | FMCG | ₹1,281.50 | 45.4 | 23.8 +DI | 2.06% | 1.01x | BULL | 20<50<200 | — | `NO_TRADE` |
| **`NTPC`** | Power | ₹316.20 | 45.5 | 10.0 -DI | 2.05% | 0.82x | BULL | 20<50<200 | — | `NO_TRADE` |
| **`ITC`** | FMCG | ₹296.50 | 48.1 | 20.3 -DI | 2.10% | 0.97x | BULL | Mixed | — | `NO_TRADE` |
| **`HINDUNILVR`** | FMCG | ₹2,125.00 | 48.4 | 26.8 +DI | 2.22% | 0.55x | BULL | Mixed | — | `NO_TRADE` |
| **`SBIN`** | Financial Services | ₹1,092.00 | 48.4 | 29.3 -DI | 2.19% | 0.60x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`BEL`** | Capital Goods | ₹412.40 | 48.4 | 21.1 -DI | 2.24% | 1.50x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`JSWSTEEL`** | Metals & Mining | ₹1,309.40 | 48.6 | 9.0 +DI | 1.99% | 0.52x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`HDFCLIFE`** | Financial Services | ₹583.15 | 48.6 | 20.5 +DI | 2.37% | 0.31x | BULL | Mixed | — | `NO_TRADE` |
| **`TRENT`** | Consumer Services | ₹3,211.00 | 50.0 | 24.3 +DI | 2.73% | 0.46x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`GRASIM`** | Construction Materials | ₹3,123.40 | 51.6 | 16.0 +DI | 2.23% | 1.21x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`KOTAKBANK`** | Financial Services | ₹510.00 | 51.8 | 49.9 +DI | 2.08% | 0.58x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`TITAN`** | Consumer Durables | ₹4,776.00 | 53.0 | 14.3 +DI | 2.33% | 0.31x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`M&M`** | Automobile | ₹3,442.00 | 53.4 | 33.8 +DI | 2.24% | 0.87x | BULL | 20>50>200 | IB_BO_SHORT | `NO_TRADE` |
| **`POWERGRID`** | Power | ₹267.80 | 53.4 | 20.9 +DI | 2.06% | 0.49x | BULL | Mixed | — | `NO_TRADE` |
| **`LT`** | Construction | ₹4,220.00 | 54.7 | 37.5 +DI | 1.74% | 0.58x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`EICHERMOT`** | Automobile | ₹8,335.00 | 60.0 | 42.4 +DI | 1.94% | 0.39x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`SUNPHARMA`** | Healthcare | ₹2,130.50 | 69.7 | 48.4 +DI | 2.07% | 0.41x | BULL | 20>50>200 | — | `NO_TRADE` |

- **Excluded stale/demerged:** `['TATAMOTORS']`

## Honest Note
- **Note:** In Section 2, `HIT_T2` reflects bars reaching `+3×ATR` before an earlier bar exited at `+2×ATR` (`HIT_T1`); `T1`/`T2` are deviation-tracking reference levels, while `S7` uses `2×ATR` initial SL, `+35 bps` breakeven trail once `+1×ATR` is hit (next bar onward), and a `10d` time exit.
- Paper-trading research only — never guarantees profit, contains zero live order endpoints, and flags `UNIVERSE_SURVIVORSHIP_WARNING` (current `NIFTY 50` constituents projected backwards) plus `DAILY_FALLBACK_WARNING` (EOD daily bars only).
