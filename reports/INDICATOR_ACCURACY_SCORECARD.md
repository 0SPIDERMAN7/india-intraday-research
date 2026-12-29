# Full `NIFTY 50` Technicals, Target-Deviation Analysis & Rectified Strategy Scorecard

- **Updated At (UTC):** `2026-12-29T21:10:51.145024+00:00` | **Latest NSE Bhavcopy:** `2026-12-29`
- **Coverage:** **`49/50` active `NIFTY 50` stocks** + `POLYCAB` watch (excluded stale/demerged: `['TATAMOTORS']`)
- **Dev / Unseen OOS Split:** Dev `2025-06-16`..`2026-08-10` (`285`d) | **OOS `2026-08-11`..`2026-12-29` (`95`d)**
- **Best OOS Strategy (by Sharpe, `n>=20`):** **`S7_HYBRID_BE_TRAIL_1.0atr`** (OOS Net `INR +12,887.44`, WR `54.9%`, Sharpe `+0.630`, DD `3.26%` vs OOS `BuyAndHold` `INR -18,689.50`)
- **Dev-Window Caution:** All 7 variants were net-negative on Dev (`2025-06-16`..`2026-08-10`); treat OOS outperformance as research evidence for forward paper tracking, not a proven live edge.
- **Forward Deviation Log (`signal_deviation_log.json`):** `8` logged (`0` resolved, `8` pending 10d exit)

## 1. Strategy Rectification: Dev (75%) vs Unseen OOS (25%) (`MAX_POSITIONS=5`, `0.5%` Risk Parity, `31.04 bps` Delivery RT)

| Variant | Dev Trades | Dev Net (INR) | Dev Sharpe | **OOS Trades** | **OOS WR** | **OOS Gross** | **OOS Cost** | **OOS Net (INR)** | **OOS Sharpe** | **OOS DD** |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `S1_ALL_MEETH_1.5sl_2.0t` | 14 | -38,467.34 | -1.935 | **10** | **50.0%** | +14,969.59 | 4,457.54 | **+10,512.05** | **+1.385** | 0.63% |
| `S2_IB_RECT_1.5sl_2.0t` | 97 | -24,863.84 | -0.445 | **23** | **30.4%** | -14,239.03 | 10,644.93 | **-24,883.97** | **-1.566** | 3.56% |
| `S3_IB_RECT_2.0sl_2.0t` | 92 | -15,153.30 | -0.318 | **23** | **30.4%** | -15,737.52 | 8,046.99 | **-23,784.51** | **-1.711** | 3.08% |
| `S4_IB_RECT_2.0sl_1.5t` | 95 | -27,831.05 | -0.611 | **24** | **33.3%** | -16,730.72 | 8,453.64 | **-25,184.35** | **-1.893** | 3.18% |
| `S5_IB_RECT_2.0sl_10d_time` | 79 | -21,723.38 | -0.454 | **21** | **28.6%** | -14,601.97 | 7,376.24 | **-21,978.21** | **-2.274** | 2.20% |
| `S6_HYBRID_IB+RSI30_2.0sl_time` | 132 | -28,753.11 | -0.454 | **45** | **42.2%** | +22,137.98 | 16,362.50 | **+5,775.48** | **+0.257** | 5.46% |
| `S7_HYBRID_BE_TRAIL_1.0atr` 🏆 | 151 | -10,190.19 | -0.161 | **51** | **54.9%** | +31,484.12 | 18,596.68 | **+12,887.44** | **+0.630** | 3.26% |
| `BuyAndHold` (`49` stocks, OOS) | — | — | — | 49 | — | -14,884.10 | 3,805.40 | **-18,689.50** | — | — |

## 2. Target-vs-Actual Deviation Root-Cause Analysis (`NIFTY 50`, `2.0×ATR` SL vs `2.0×ATR` T1 / `3.0×ATR` T2, `10d`)

| Filter / Setup | `n` | Avg Net (bps) | Target Shortfall *(med bps)* | `HIT_T2` | `HIT_T1` | `WHIPSAW_RECOVERED` | `FADE_AFTER_MOVE` | `TARGET_TOO_FAR` | `KNIFE_CATCH` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `RSI<30 (10d L)` | 698 | -38.8 | +157 | 4.7% | 26.6% | **4.9%** | **7.3%** | 15.2% | 41.3% |
| `InsideBar BO Long (all)` | 589 | +18.8 | +124 | 7.5% | 29.0% | **1.7%** | **7.3%** | 14.9% | 39.6% |
| `IB BO + ADX>=20/+DI` | 226 | +51.6 | +122 | 8.8% | 28.8% | **1.8%** | **8.0%** | 16.8% | 35.8% |
| `IB BO + HTF BULL` | 238 | -15.4 | +153 | 5.0% | 27.7% | **2.1%** | **8.0%** | 15.5% | 41.6% |
| `IB BO + HTF NEUT` | 121 | -2.1 | +95 | 6.6% | 29.8% | **0.8%** | **9.1%** | 14.0% | 39.7% |
| `IB BO + HTF BEAR` | 230 | +65.1 | +115 | 10.4% | 30.0% | **1.7%** | **5.7%** | 14.8% | 37.4% |
| `IB RECT (ADX>=20/+DI, HTF!=BEAR)` | 160 | +12.5 | +132 | 6.2% | 29.4% | **1.9%** | **8.8%** | 16.2% | 37.5% |
| `S1 (ALL MEETH GATES)` | 26 | -103.6 | +234 | 3.8% | 23.1% | **3.8%** | **7.7%** | 11.5% | 50.0% |

## 3. Full `50`-Stock `NIFTY 50` (+ `POLYCAB`) Latest Daily Snapshot

| Symbol | Sector | Close | `RSI(14)` | `ADX(14)` | `ATR%` | `Vol` | `HTF Wk` | `EMA Stack` | Pattern | Verdict |
| :--- | :--- | ---: | ---: | :--- | ---: | ---: | :--- | :--- | :--- | :--- |
| **`ADANIENT`** | Metals & Mining | ₹2,256.00 | 20.7 | 31.4 -DI | 2.95% | 0.18x | BEAR | 20<50<200 | — | `BUY_RSI<30` |
| **`RELIANCE`** | Energy | ₹1,221.00 | 28.7 | 36.9 -DI | 1.91% | 0.66x | BULL | 20<50<200 | — | `BUY_RSI<30` |
| **`TRENT`** | Consumer Services | ₹3,264.00 | 55.4 | 22.2 +DI | 2.52% | 0.60x | BULL | 20>50>200 | IB_BO_LONG | `BUY_IB_RECT` |
| **`SHRIRAMFIN`** | Financial Services | ₹852.60 | 33.7 | 23.0 -DI | 2.80% | 0.45x | BEAR | 20<50<200 | — | `WATCH_RSI<38` |
| **`TATASTEEL`** | Metals & Mining | ₹157.95 | 34.9 | 28.3 -DI | 1.99% | 0.71x | BEAR | 20<50<200 | — | `WATCH_RSI<38` |
| **`SBILIFE`** | Financial Services | ₹1,724.50 | 35.9 | 20.1 -DI | 2.20% | 0.45x | BULL | Mixed | — | `WATCH_RSI<38` |
| **`POLYCAB`** | Capital Goods | ₹7,112.50 | 36.1 | 21.3 -DI | 2.35% | 1.58x | NEUT | Mixed | — | `WATCH_RSI<38` |
| **`ONGC`** | Energy | ₹216.00 | 38.9 | 28.7 -DI | 1.49% | 0.65x | BEAR | 20<50<200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`ADANIPORTS`** | Services | ₹1,820.00 | 42.3 | 22.6 -DI | 2.16% | 0.40x | NEUT | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`NTPC`** | Power | ₹317.00 | 46.7 | 9.8 -DI | 2.00% | 0.58x | BULL | 20<50<200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`DRREDDY`** | Healthcare | ₹1,358.00 | 48.4 | 26.6 -DI | 2.55% | 1.38x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`GRASIM`** | Construction Materials | ₹3,109.40 | 49.9 | 14.4 +DI | 2.17% | 0.68x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`POWERGRID`** | Power | ₹266.70 | 51.3 | 20.6 +DI | 2.03% | 0.52x | BULL | Mixed | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`TITAN`** | Consumer Durables | ₹4,772.00 | 52.5 | 13.5 +DI | 2.18% | 0.40x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`BHARTIARTL`** | Telecommunication | ₹1,954.00 | 38.2 | 21.7 -DI | 2.09% | 0.61x | BEAR | 20>50>200 | — | `NO_TRADE` |
| **`MARUTI`** | Automobile | ₹12,963.00 | 38.6 | 23.0 -DI | 2.23% | 1.20x | BULL | Mixed | — | `NO_TRADE` |
| **`ASIANPAINT`** | Consumer Durables | ₹2,450.00 | 38.7 | 18.7 -DI | 2.23% | 0.86x | BULL | Mixed | — | `NO_TRADE` |
| **`WIPRO`** | IT | ₹183.18 | 39.1 | 21.0 -DI | 2.56% | 0.49x | BEAR | Mixed | — | `NO_TRADE` |
| **`BEL`** | Capital Goods | ₹400.00 | 39.5 | 19.8 -DI | 2.36% | 1.31x | BULL | 20>50>200 | IB_BO_SHORT | `NO_TRADE` |
| **`INFY`** | IT | ₹1,088.50 | 39.8 | 17.9 -DI | 2.81% | 0.39x | NEUT | 20<50<200 | — | `NO_TRADE` |
| **`ULTRACEMCO`** | Construction Materials | ₹11,715.00 | 40.7 | 21.5 -DI | 2.08% | 0.69x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`COALINDIA`** | Metals & Mining | ₹382.20 | 41.0 | 29.2 -DI | 1.52% | 0.85x | BEAR | 20<50<200 | — | `NO_TRADE` |
| **`TECHM`** | IT | ₹905.30 | 41.4 | n/a | 3.12% | 0.38x | NEUT | Mixed | — | `LOW_CONF (POST_SPLIT)` |
| **`BRITANNIA`** | FMCG | ₹4,713.80 | 42.2 | 17.1 -DI | 2.24% | 1.15x | BULL | 20<50<200 | — | `NO_TRADE` |
| **`HINDALCO`** | Metals & Mining | ₹901.70 | 42.5 | 10.8 -DI | 2.03% | 0.94x | NEUT | 20<50<200 | — | `NO_TRADE` |
| **`TATACONSUM`** | FMCG | ₹1,095.80 | 42.5 | 26.4 -DI | 2.72% | 3.69x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`BPCL`** | Energy | ₹293.30 | 43.7 | 10.1 -DI | 2.16% | 1.63x | NEUT | 20<50<200 | — | `NO_TRADE` |
| **`HCLTECH`** | IT | ₹1,399.90 | 43.8 | 16.4 -DI | 3.07% | 0.46x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`TCS`** | IT | ₹2,470.70 | 44.1 | 17.2 -DI | 2.71% | 0.67x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`HEROMOTOCO`** | Automobile | ₹5,261.00 | 44.9 | 13.7 -DI | 2.55% | 0.47x | BULL | Mixed | — | `NO_TRADE` |
| **`BAJAJFINSV`** | Financial Services | ₹1,813.90 | 45.3 | 19.3 -DI | 2.07% | 1.38x | BULL | Mixed | — | `NO_TRADE` |
| **`LICI`** | Financial Services | ₹403.60 | 46.6 | 13.8 -DI | 1.74% | 0.61x | BULL | Mixed | — | `NO_TRADE` |
| **`SBIN`** | Financial Services | ₹1,085.10 | 46.6 | 25.6 -DI | 2.18% | 0.66x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`NESTLEIND`** | FMCG | ₹1,288.90 | 47.7 | 21.7 +DI | 1.96% | 0.81x | BULL | 20<50<200 | — | `NO_TRADE` |
| **`AXISBANK`** | Financial Services | ₹1,394.90 | 49.4 | 34.1 +DI | 1.97% | 0.78x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`ITC`** | FMCG | ₹298.05 | 50.0 | 19.2 -DI | 2.00% | 0.93x | BULL | Mixed | — | `NO_TRADE` |
| **`HDFCLIFE`** | Financial Services | ₹587.30 | 50.8 | 17.9 +DI | 2.30% | 0.51x | BULL | Mixed | — | `NO_TRADE` |
| **`LT`** | Construction | ₹4,187.00 | 50.9 | 34.6 +DI | 1.71% | 0.71x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`HDFCBANK`** | Financial Services | ₹850.75 | 51.0 | 27.8 -DI | 1.88% | 0.97x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`JSWSTEEL`** | Metals & Mining | ₹1,318.90 | 51.7 | 8.3 +DI | 1.89% | 0.73x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`HINDUNILVR`** | FMCG | ₹2,149.80 | 52.2 | 23.3 +DI | 2.11% | 0.82x | BULL | Mixed | — | `NO_TRADE` |
| **`BAJFINANCE`** | Financial Services | ₹1,090.30 | 53.3 | 23.8 -DI | 2.47% | 0.49x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`CIPLA`** | Healthcare | ₹1,513.00 | 54.0 | 48.6 +DI | 2.36% | 1.05x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`M&M`** | Automobile | ₹3,457.20 | 54.9 | 31.7 +DI | 2.14% | 0.69x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`INDUSINDBK`** | Financial Services | ₹988.00 | 54.9 | 34.9 +DI | 2.85% | 0.49x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`ICICIBANK`** | Financial Services | ₹1,642.10 | 55.0 | 33.1 +DI | 1.81% | 0.84x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`KOTAKBANK`** | Financial Services | ₹516.00 | 55.9 | 46.4 +DI | 2.03% | 0.55x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`APOLLOHOSP`** | Healthcare | ₹9,460.00 | 59.8 | 41.1 +DI | 1.87% | 0.72x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`EICHERMOT`** | Automobile | ₹8,400.00 | 61.6 | 40.8 +DI | 1.91% | 0.70x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`SUNPHARMA`** | Healthcare | ₹2,167.50 | 72.8 | 49.3 +DI | 1.95% | 1.02x | BULL | 20>50>200 | — | `NO_TRADE` |

- **Excluded stale/demerged:** `['TATAMOTORS']`

## Honest Note
- **Note:** In Section 2, `HIT_T2` reflects bars reaching `+3×ATR` before an earlier bar exited at `+2×ATR` (`HIT_T1`); `T1`/`T2` are deviation-tracking reference levels, while `S7` uses `2×ATR` initial SL, `+35 bps` breakeven trail once `+1×ATR` is hit (next bar onward), and a `10d` time exit.
- Paper-trading research only — never guarantees profit, contains zero live order endpoints, and flags `UNIVERSE_SURVIVORSHIP_WARNING` (current `NIFTY 50` constituents projected backwards) plus `DAILY_FALLBACK_WARNING` (EOD daily bars only).
