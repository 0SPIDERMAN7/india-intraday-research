# Full `NIFTY 50` Technicals, Target-Deviation Analysis & Rectified Strategy Scorecard

- **Updated At (UTC):** `2026-12-28T23:48:10.897705+00:00` | **Latest NSE Bhavcopy:** `2026-12-28`
- **Coverage:** **`49/50` active `NIFTY 50` stocks** + `POLYCAB` watch (excluded stale/demerged: `['TATAMOTORS']`)
- **Dev / Unseen OOS Split:** Dev `2025-06-13`..`2026-08-07` (`285`d) | **OOS `2026-08-10`..`2026-12-28` (`95`d)**
- **Best OOS Strategy (by Sharpe, `n>=20`):** **`S7_HYBRID_BE_TRAIL_1.0atr`** (OOS Net `INR +13,934.39`, WR `56.0%`, Sharpe `+0.683`, DD `3.32%` vs OOS `BuyAndHold` `INR -12,269.25`)
- **Dev-Window Caution:** All 7 variants were net-negative on Dev (`2025-06-13`..`2026-08-07`); treat OOS outperformance as research evidence for forward paper tracking, not a proven live edge.
- **Forward Deviation Log (`signal_deviation_log.json`):** `5` logged (`0` resolved, `5` pending 10d exit)

## 1. Strategy Rectification: Dev (75%) vs Unseen OOS (25%) (`MAX_POSITIONS=5`, `0.5%` Risk Parity, `31.04 bps` Delivery RT)

| Variant | Dev Trades | Dev Net (INR) | Dev Sharpe | **OOS Trades** | **OOS WR** | **OOS Gross** | **OOS Cost** | **OOS Net (INR)** | **OOS Sharpe** | **OOS DD** |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `S1_ALL_MEETH_1.5sl_2.0t` | 15 | -49,583.69 | -2.436 | **11** | **54.5%** | +17,114.59 | 4,981.55 | **+12,133.04** | **+1.629** | 0.63% |
| `S2_IB_RECT_1.5sl_2.0t` | 97 | -10,540.12 | -0.185 | **23** | **34.8%** | -11,034.93 | 10,609.00 | **-21,643.93** | **-1.369** | 3.26% |
| `S3_IB_RECT_2.0sl_2.0t` | 93 | -4,884.91 | -0.102 | **23** | **34.8%** | -10,231.30 | 8,022.64 | **-18,253.94** | **-1.455** | 2.47% |
| `S4_IB_RECT_2.0sl_1.5t` | 96 | -21,514.66 | -0.470 | **24** | **37.5%** | -11,219.99 | 8,429.29 | **-19,649.28** | **-1.651** | 2.57% |
| `S5_IB_RECT_2.0sl_10d_time` | 79 | -17,009.10 | -0.349 | **21** | **33.3%** | -10,963.13 | 7,351.89 | **-18,315.03** | **-1.935** | 1.83% |
| `S6_HYBRID_IB+RSI30_2.0sl_time` | 132 | -43,852.79 | -0.690 | **45** | **44.4%** | +24,652.18 | 16,338.15 | **+8,314.02** | **+0.372** | 5.46% |
| `S7_HYBRID_BE_TRAIL_1.0atr` 🏆 | 149 | -32,079.88 | -0.481 | **50** | **56.0%** | +32,244.31 | 18,309.92 | **+13,934.39** | **+0.683** | 3.32% |
| `BuyAndHold` (`49` stocks, OOS) | — | — | — | 49 | — | -8,463.85 | 3,805.40 | **-12,269.25** | — | — |

## 2. Target-vs-Actual Deviation Root-Cause Analysis (`NIFTY 50`, `2.0×ATR` SL vs `2.0×ATR` T1 / `3.0×ATR` T2, `10d`)

| Filter / Setup | `n` | Avg Net (bps) | Target Shortfall *(med bps)* | `HIT_T2` | `HIT_T1` | `WHIPSAW_RECOVERED` | `FADE_AFTER_MOVE` | `TARGET_TOO_FAR` | `KNIFE_CATCH` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `RSI<30 (10d L)` | 679 | -39.1 | +159 | 4.9% | 26.1% | **4.9%** | **7.5%** | 15.0% | 41.7% |
| `InsideBar BO Long (all)` | 588 | +18.7 | +124 | 7.5% | 28.9% | **1.7%** | **7.1%** | 15.1% | 39.6% |
| `IB BO + ADX>=20/+DI` | 224 | +51.9 | +124 | 8.9% | 28.6% | **1.8%** | **7.6%** | 17.4% | 35.7% |
| `IB BO + HTF BULL` | 237 | -12.2 | +144 | 5.1% | 27.8% | **2.1%** | **7.6%** | 16.0% | 41.4% |
| `IB BO + HTF NEUT` | 116 | +4.1 | +92 | 6.9% | 30.2% | **0.9%** | **7.8%** | 14.7% | 39.7% |
| `IB BO + HTF BEAR` | 235 | +57.1 | +119 | 10.2% | 29.4% | **1.7%** | **6.4%** | 14.5% | 37.9% |
| `IB RECT (ADX>=20/+DI, HTF!=BEAR)` | 156 | +17.7 | +130 | 6.4% | 29.5% | **1.9%** | **7.7%** | 17.3% | 37.2% |
| `S1 (ALL MEETH GATES)` | 26 | -137.2 | +234 | 3.8% | 19.2% | **7.7%** | **7.7%** | 11.5% | 50.0% |

## 3. Full `50`-Stock `NIFTY 50` (+ `POLYCAB`) Latest Daily Snapshot

| Symbol | Sector | Close | `RSI(14)` | `ADX(14)` | `ATR%` | `Vol` | `HTF Wk` | `EMA Stack` | Pattern | Verdict |
| :--- | :--- | ---: | ---: | :--- | ---: | ---: | :--- | :--- | :--- | :--- |
| **`ADANIENT`** | Metals & Mining | ₹2,263.50 | 21.1 | 30.3 -DI | 3.04% | 0.22x | BEAR | 20<50<200 | — | `BUY_RSI<30` |
| **`ICICIBANK`** | Financial Services | ₹1,646.00 | 56.0 | 34.1 +DI | 1.85% | 0.47x | BULL | 20>50>200 | IB_BO_LONG | `BUY_IB_RECT` |
| **`RELIANCE`** | Energy | ₹1,230.40 | 30.8 | 36.0 -DI | 1.93% | 0.48x | BULL | 20<50<200 | — | `WATCH_RSI<38` |
| **`POLYCAB`** | Capital Goods | ₹7,100.00 | 35.3 | 20.9 -DI | 2.41% | 0.61x | NEUT | Mixed | — | `WATCH_RSI<38` |
| **`SHRIRAMFIN`** | Financial Services | ₹862.00 | 35.8 | 21.7 -DI | 2.82% | 0.41x | BEAR | 20<50<200 | — | `WATCH_RSI<38` |
| **`TATASTEEL`** | Metals & Mining | ₹158.56 | 36.0 | 27.9 -DI | 2.03% | 0.43x | BEAR | 20<50<200 | — | `WATCH_RSI<38` |
| **`BHARTIARTL`** | Telecommunication | ₹1,946.40 | 36.4 | 21.0 -DI | 2.16% | 0.52x | BEAR | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`BRITANNIA`** | FMCG | ₹4,640.00 | 36.6 | 16.6 -DI | 2.26% | 0.68x | BULL | 20<50<200 | — | `WATCH_RSI<38` |
| **`SBILIFE`** | Financial Services | ₹1,734.50 | 37.6 | 19.9 -DI | 2.22% | 0.41x | BULL | Mixed | — | `WATCH_RSI<38` |
| **`INFY`** | IT | ₹1,093.30 | 40.5 | 17.7 -DI | 2.90% | 0.36x | NEUT | Mixed | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`ULTRACEMCO`** | Construction Materials | ₹11,823.00 | 43.3 | 21.4 -DI | 2.08% | 0.54x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`BEL`** | Capital Goods | ₹413.80 | 49.7 | 19.7 -DI | 2.16% | 0.39x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`TRENT`** | Consumer Services | ₹3,211.00 | 50.0 | 22.8 +DI | 2.61% | 0.46x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`WIPRO`** | IT | ₹183.24 | 39.1 | 20.7 -DI | 2.68% | 0.36x | BEAR | Mixed | — | `NO_TRADE` |
| **`ONGC`** | Energy | ₹217.00 | 40.9 | 28.1 -DI | 1.50% | 0.71x | BEAR | 20<50<200 | — | `NO_TRADE` |
| **`TECHM`** | IT | ₹904.20 | 41.1 | n/a | 3.24% | 0.71x | NEUT | Mixed | — | `LOW_CONF (POST_SPLIT)` |
| **`ASIANPAINT`** | Consumer Durables | ₹2,477.90 | 41.7 | 18.2 -DI | 2.25% | 0.33x | BULL | Mixed | — | `NO_TRADE` |
| **`BPCL`** | Energy | ₹292.80 | 42.9 | 10.2 -DI | 2.21% | 0.56x | NEUT | 20<50<200 | — | `NO_TRADE` |
| **`MARUTI`** | Automobile | ₹13,150.00 | 43.1 | 22.5 -DI | 2.14% | 0.64x | BULL | Mixed | — | `NO_TRADE` |
| **`COALINDIA`** | Metals & Mining | ₹384.75 | 43.9 | 28.5 -DI | 1.54% | 0.75x | BEAR | 20<50<200 | IB_BO_LONG | `BLOCKED (Counter-HTF)` |
| **`HEROMOTOCO`** | Automobile | ₹5,250.00 | 44.2 | 14.0 -DI | 2.61% | 0.26x | BULL | Mixed | — | `NO_TRADE` |
| **`LICI`** | Financial Services | ₹402.00 | 44.6 | 14.2 -DI | 1.80% | 0.13x | BULL | Mixed | — | `NO_TRADE` |
| **`HCLTECH`** | IT | ₹1,410.00 | 45.1 | 17.1 -DI | 3.14% | 0.33x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`ADANIPORTS`** | Services | ₹1,835.80 | 45.6 | 21.5 -DI | 2.22% | 0.98x | NEUT | 20>50>200 | — | `NO_TRADE` |
| **`TCS`** | IT | ₹2,492.40 | 46.1 | 17.7 -DI | 2.73% | 0.36x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`BAJAJFINSV`** | Financial Services | ₹1,825.00 | 47.5 | 20.2 -DI | 2.15% | 0.55x | BULL | Mixed | — | `NO_TRADE` |
| **`DRREDDY`** | Healthcare | ₹1,358.50 | 48.5 | 26.3 -DI | 2.66% | 2.36x | BULL | 20>50>200 | IB_BO_LONG | `NO_TRADE` |
| **`JSWSTEEL`** | Metals & Mining | ₹1,309.90 | 48.7 | 8.5 -DI | 1.93% | 0.39x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`TATACONSUM`** | FMCG | ₹1,124.80 | 48.8 | 26.1 -DI | 2.43% | 0.66x | BULL | 20>50>200 | IB_BO_SHORT | `NO_TRADE` |
| **`ITC`** | FMCG | ₹297.20 | 48.9 | 19.8 -DI | 2.05% | 2.27x | BULL | Mixed | — | `NO_TRADE` |
| **`NTPC`** | Power | ₹319.00 | 49.0 | 9.9 -DI | 2.03% | 0.55x | BULL | 20<50<200 | — | `NO_TRADE` |
| **`NESTLEIND`** | FMCG | ₹1,293.40 | 49.0 | 22.7 +DI | 2.00% | 0.59x | BULL | 20<50<200 | — | `NO_TRADE` |
| **`HINDALCO`** | Metals & Mining | ₹918.00 | 49.0 | 10.2 -DI | 2.00% | 0.54x | NEUT | 20<50<200 | — | `NO_TRADE` |
| **`AXISBANK`** | Financial Services | ₹1,394.00 | 49.2 | 36.1 -DI | 2.00% | 0.50x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`SBIN`** | Financial Services | ₹1,101.80 | 51.1 | 27.4 +DI | 2.14% | 0.59x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`GRASIM`** | Construction Materials | ₹3,126.90 | 51.9 | 15.2 +DI | 2.21% | 0.87x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`HINDUNILVR`** | FMCG | ₹2,149.00 | 52.1 | 24.9 +DI | 2.17% | 0.55x | BULL | Mixed | — | `NO_TRADE` |
| **`HDFCLIFE`** | Financial Services | ₹589.90 | 52.2 | 19.1 -DI | 2.32% | 0.62x | BULL | Mixed | — | `NO_TRADE` |
| **`BAJFINANCE`** | Financial Services | ₹1,089.70 | 53.1 | 23.7 -DI | 2.56% | 0.39x | BULL | 20>50>200 | IB_BO_LONG | `NO_TRADE` |
| **`TITAN`** | Consumer Durables | ₹4,791.90 | 54.0 | 13.9 +DI | 2.26% | 0.34x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`M&M`** | Automobile | ₹3,452.00 | 54.3 | 32.7 +DI | 2.18% | 0.66x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`LT`** | Construction | ₹4,220.00 | 54.7 | 36.3 +DI | 1.72% | 0.82x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`HDFCBANK`** | Financial Services | ₹857.55 | 55.0 | 29.2 -DI | 1.86% | 0.60x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`POWERGRID`** | Power | ₹269.70 | 55.9 | 20.7 +DI | 2.06% | 0.41x | BULL | Mixed | — | `NO_TRADE` |
| **`KOTAKBANK`** | Financial Services | ₹516.75 | 56.6 | 47.9 +DI | 2.06% | 0.50x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`CIPLA`** | Healthcare | ₹1,538.90 | 59.2 | 49.3 +DI | 2.30% | 0.46x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`INDUSINDBK`** | Financial Services | ₹1,010.00 | 61.3 | 35.0 +DI | 2.82% | 0.75x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`APOLLOHOSP`** | Healthcare | ₹9,483.50 | 61.4 | 42.4 +DI | 1.85% | 0.43x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`EICHERMOT`** | Automobile | ₹8,439.50 | 64.3 | 41.4 +DI | 1.93% | 0.56x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`SUNPHARMA`** | Healthcare | ₹2,149.00 | 71.2 | 48.7 +DI | 2.01% | 0.57x | BULL | 20>50>200 | — | `NO_TRADE` |

- **Excluded stale/demerged:** `['TATAMOTORS']`

## Honest Note
- **Note:** In Section 2, `HIT_T2` reflects bars reaching `+3×ATR` before an earlier bar exited at `+2×ATR` (`HIT_T1`); `T1`/`T2` are deviation-tracking reference levels, while `S7` uses `2×ATR` initial SL, `+35 bps` breakeven trail once `+1×ATR` is hit (next bar onward), and a `10d` time exit.
- Paper-trading research only — never guarantees profit, contains zero live order endpoints, and flags `UNIVERSE_SURVIVORSHIP_WARNING` (current `NIFTY 50` constituents projected backwards) plus `DAILY_FALLBACK_WARNING` (EOD daily bars only).
