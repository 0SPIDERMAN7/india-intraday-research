# Full `NIFTY 50` Technicals, Target-Deviation Analysis & Rectified Strategy Scorecard

- **Updated At (UTC):** `2026-12-31T20:55:00.210967+00:00` | **Latest NSE Bhavcopy:** `2026-12-31`
- **Coverage:** **`49/50` active `NIFTY 50` stocks** + `POLYCAB` watch (excluded stale/demerged: `['TATAMOTORS']`)
- **Dev / Unseen OOS Split:** Dev `2025-06-18`..`2026-08-12` (`285`d) | **OOS `2026-08-13`..`2026-12-31` (`95`d)**
- **Best OOS Strategy (by Sharpe, `n>=20`):** **`S7_HYBRID_BE_TRAIL_1.0atr`** (OOS Net `INR +11,143.62`, WR `56.6%`, Sharpe `+0.531`, DD `3.26%` vs OOS `BuyAndHold` `INR -10,313.29`)
- **Dev-Window Caution:** All 7 variants were net-negative on Dev (`2025-06-18`..`2026-08-12`); treat OOS outperformance as research evidence for forward paper tracking, not a proven live edge.
- **Forward Deviation Log (`signal_deviation_log.json`):** `14` logged (`0` resolved, `14` pending 10d exit)

## 1. Strategy Rectification: Dev (75%) vs Unseen OOS (25%) (`MAX_POSITIONS=5`, `0.5%` Risk Parity, `31.04 bps` Delivery RT)

| Variant | Dev Trades | Dev Net (INR) | Dev Sharpe | **OOS Trades** | **OOS WR** | **OOS Gross** | **OOS Cost** | **OOS Net (INR)** | **OOS Sharpe** | **OOS DD** |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `S1_ALL_MEETH_1.5sl_2.0t` | 14 | -36,164.79 | -1.763 | **11** | **54.5%** | +18,980.29 | 4,951.24 | **+14,029.05** | **+1.886** | 0.63% |
| `S2_IB_RECT_1.5sl_2.0t` | 95 | -26,757.53 | -0.485 | **25** | **36.0%** | -10,417.23 | 11,550.82 | **-21,968.06** | **-1.386** | 3.42% |
| `S3_IB_RECT_2.0sl_2.0t` | 90 | -16,193.83 | -0.347 | **25** | **36.0%** | -13,323.82 | 8,734.57 | **-22,058.39** | **-1.779** | 2.91% |
| `S4_IB_RECT_2.0sl_1.5t` | 94 | -29,483.68 | -0.646 | **26** | **38.5%** | -14,322.12 | 9,141.22 | **-23,463.34** | **-1.983** | 3.01% |
| `S5_IB_RECT_2.0sl_10d_time` | 77 | -37,763.43 | -0.796 | **23** | **34.8%** | -12,188.27 | 8,063.83 | **-20,252.09** | **-2.056** | 2.04% |
| `S6_HYBRID_IB+RSI30_2.0sl_time` | 131 | -46,832.00 | -0.759 | **47** | **42.6%** | +27,174.69 | 16,971.51 | **+10,203.19** | **+0.445** | 4.97% |
| `S7_HYBRID_BE_TRAIL_1.0atr` 🏆 | 150 | -28,724.15 | -0.427 | **53** | **56.6%** | +30,492.59 | 19,348.98 | **+11,143.62** | **+0.531** | 3.26% |
| `BuyAndHold` (`49` stocks, OOS) | — | — | — | 49 | — | -6,507.89 | 3,805.40 | **-10,313.29** | — | — |

## 2. Target-vs-Actual Deviation Root-Cause Analysis (`NIFTY 50`, `2.0×ATR` SL vs `2.0×ATR` T1 / `3.0×ATR` T2, `10d`)

| Filter / Setup | `n` | Avg Net (bps) | Target Shortfall *(med bps)* | `HIT_T2` | `HIT_T1` | `WHIPSAW_RECOVERED` | `FADE_AFTER_MOVE` | `TARGET_TOO_FAR` | `KNIFE_CATCH` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `RSI<30 (10d L)` | 687 | -41.3 | +159 | 4.8% | 26.3% | **4.8%** | **7.6%** | 14.8% | 41.6% |
| `InsideBar BO Long (all)` | 587 | +19.2 | +124 | 7.5% | 29.0% | **1.7%** | **7.3%** | 14.8% | 39.7% |
| `IB BO + ADX>=20/+DI` | 226 | +49.1 | +124 | 8.4% | 28.8% | **1.8%** | **8.0%** | 16.8% | 36.3% |
| `IB BO + HTF BULL` | 240 | -17.1 | +154 | 5.0% | 27.5% | **2.1%** | **7.9%** | 15.4% | 42.1% |
| `IB BO + HTF NEUT` | 117 | +3.4 | +92 | 6.8% | 29.9% | **0.9%** | **9.4%** | 13.7% | 39.3% |
| `IB BO + HTF BEAR` | 230 | +65.2 | +115 | 10.4% | 30.0% | **1.7%** | **5.7%** | 14.8% | 37.4% |
| `IB RECT (ADX>=20/+DI, HTF!=BEAR)` | 160 | +8.9 | +138 | 5.6% | 29.4% | **1.9%** | **8.8%** | 16.2% | 38.1% |
| `S1 (ALL MEETH GATES)` | 26 | -103.6 | +234 | 3.8% | 23.1% | **3.8%** | **7.7%** | 11.5% | 50.0% |

## 3. Full `50`-Stock `NIFTY 50` (+ `POLYCAB`) Latest Daily Snapshot

| Symbol | Sector | Close | `RSI(14)` | `ADX(14)` | `ATR%` | `Vol` | `HTF Wk` | `EMA Stack` | Pattern | Verdict |
| :--- | :--- | ---: | ---: | :--- | ---: | ---: | :--- | :--- | :--- | :--- |
| **`ADANIENT`** | Metals & Mining | ₹2,248.50 | 20.3 | 34.0 -DI | 2.91% | 0.21x | BEAR | 20<50<200 | INSIDE_BAR | `BUY_RSI<30` |
| **`RELIANCE`** | Energy | ₹1,231.00 | 34.3 | 39.2 -DI | 1.91% | 0.49x | BULL | 20<50<200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`TATASTEEL`** | Metals & Mining | ₹156.80 | 35.8 | 30.8 -DI | 2.21% | 0.80x | BEAR | 20<50<200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`SHRIRAMFIN`** | Financial Services | ₹841.80 | 36.3 | 26.9 -DI | 2.97% | 0.51x | BEAR | 20<50<200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`LICI`** | Financial Services | ₹390.25 | 36.3 | 16.5 -DI | 1.96% | 0.50x | BULL | 20<50<200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`SBILIFE`** | Financial Services | ₹1,725.00 | 36.9 | 18.9 -DI | 2.23% | 0.53x | BULL | 20<50<200 | — | `WATCH_RSI<38` |
| **`MARUTI`** | Automobile | ₹12,878.00 | 37.9 | 24.5 -DI | 2.31% | 0.55x | BULL | Mixed | — | `WATCH_RSI<38` |
| **`BRITANNIA`** | FMCG | ₹4,594.40 | 38.8 | 19.4 -DI | 2.48% | 0.87x | BULL | 20<50<200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`BHARTIARTL`** | Telecommunication | ₹1,962.00 | 40.2 | 21.1 -DI | 2.04% | 0.49x | BEAR | Mixed | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`TATACONSUM`** | FMCG | ₹1,083.10 | 42.4 | 25.6 -DI | 2.94% | 0.93x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`WIPRO`** | IT | ₹185.26 | 43.7 | 19.0 -DI | 2.57% | 0.52x | BEAR | Mixed | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`ONGC`** | Energy | ₹217.33 | 43.9 | 26.6 -DI | 1.66% | 0.63x | BEAR | 20<50<200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`NTPC`** | Power | ₹316.00 | 46.6 | 11.3 -DI | 2.06% | 0.59x | BULL | 20<50<200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`BAJAJFINSV`** | Financial Services | ₹1,822.70 | 47.4 | 21.1 -DI | 2.33% | 0.62x | BULL | Mixed | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`COALINDIA`** | Metals & Mining | ₹387.00 | 48.1 | 31.9 -DI | 1.62% | 0.69x | BEAR | 20<50<200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`ITC`** | FMCG | ₹296.30 | 48.4 | 16.6 -DI | 2.01% | 0.44x | BULL | Mixed | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`JSWSTEEL`** | Metals & Mining | ₹1,307.10 | 48.6 | 7.6 -DI | 2.01% | 0.85x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`HDFCBANK`** | Financial Services | ₹847.90 | 50.0 | 27.1 -DI | 1.97% | 0.68x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`GRASIM`** | Construction Materials | ₹3,120.20 | 50.5 | 14.9 +DI | 2.27% | 0.89x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`ICICIBANK`** | Financial Services | ₹1,623.80 | 50.7 | 28.8 +DI | 1.90% | 1.01x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`INDUSINDBK`** | Financial Services | ₹1,008.30 | 58.0 | 35.1 +DI | 2.86% | 0.66x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`KOTAKBANK`** | Financial Services | ₹521.70 | 58.2 | 41.6 +DI | 2.19% | 1.12x | BULL | 20>50>200 | INSIDE_BAR | `WATCH_INSIDE_BAR` |
| **`INFY`** | IT | ₹1,086.40 | 39.4 | 17.2 -DI | 2.67% | 0.73x | NEUT | 20<50<200 | — | `NO_TRADE` |
| **`ULTRACEMCO`** | Construction Materials | ₹11,590.00 | 40.2 | 20.1 -DI | 2.40% | 1.68x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`DRREDDY`** | Healthcare | ₹1,314.80 | 40.8 | 28.7 -DI | 2.67% | 1.08x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`ASIANPAINT`** | Consumer Durables | ₹2,451.10 | 40.8 | 20.5 -DI | 2.31% | 0.74x | BULL | 20<50<200 | — | `NO_TRADE` |
| **`TECHM`** | IT | ₹918.00 | 45.1 | n/a | 2.94% | 0.43x | NEUT | Mixed | — | `LOW_CONF (POST_SPLIT)` |
| **`BEL`** | Capital Goods | ₹406.30 | 45.3 | 20.2 -DI | 2.38% | 0.65x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`NESTLEIND`** | FMCG | ₹1,283.80 | 46.2 | 20.3 +DI | 1.89% | 0.66x | BULL | 20<50<200 | — | `NO_TRADE` |
| **`BPCL`** | Energy | ₹295.00 | 46.3 | 9.5 +DI | 2.13% | 0.64x | NEUT | 20<50<200 | — | `NO_TRADE` |
| **`SBIN`** | Financial Services | ₹1,083.00 | 46.8 | 23.1 -DI | 2.11% | 0.60x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`HINDALCO`** | Metals & Mining | ₹908.95 | 48.0 | 13.1 -DI | 2.34% | 1.46x | NEUT | 20<50<200 | — | `NO_TRADE` |
| **`HDFCLIFE`** | Financial Services | ₹581.85 | 48.0 | 16.6 -DI | 2.37% | 0.87x | BULL | Mixed | — | `NO_TRADE` |
| **`HINDUNILVR`** | FMCG | ₹2,122.00 | 48.1 | 21.0 -DI | 2.12% | 0.37x | BULL | Mixed | — | `NO_TRADE` |
| **`TITAN`** | Consumer Durables | ₹4,721.00 | 48.4 | 12.6 -DI | 2.26% | 0.53x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`POLYCAB`** | Capital Goods | ₹7,300.00 | 49.1 | 22.3 -DI | 3.05% | 9.20x | NEUT | Mixed | — | `NO_TRADE` |
| **`HEROMOTOCO`** | Automobile | ₹5,330.00 | 49.6 | 12.6 -DI | 2.55% | 0.77x | BULL | Mixed | — | `NO_TRADE` |
| **`HCLTECH`** | IT | ₹1,434.50 | 49.7 | 14.5 +DI | 2.89% | 0.63x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`TCS`** | IT | ₹2,518.90 | 50.0 | 15.4 -DI | 2.75% | 0.61x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`AXISBANK`** | Financial Services | ₹1,401.70 | 51.5 | 30.5 +DI | 1.90% | 0.50x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`ADANIPORTS`** | Services | ₹1,858.00 | 51.7 | 21.8 -DI | 2.09% | 0.63x | NEUT | 20>50>200 | — | `NO_TRADE` |
| **`LT`** | Construction | ₹4,200.00 | 52.4 | 31.5 +DI | 1.73% | 0.45x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`CIPLA`** | Healthcare | ₹1,508.30 | 53.0 | 45.9 +DI | 2.30% | 0.69x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`BAJFINANCE`** | Financial Services | ₹1,104.10 | 55.6 | 21.3 -DI | 2.58% | 0.81x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`M&M`** | Automobile | ₹3,480.30 | 56.3 | 29.8 +DI | 2.31% | 0.91x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`POWERGRID`** | Power | ₹272.90 | 58.4 | 22.4 +DI | 2.14% | 1.00x | BULL | Mixed | — | `NO_TRADE` |
| **`SUNPHARMA`** | Healthcare | ₹2,136.00 | 62.6 | 49.8 +DI | 2.25% | 0.90x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`APOLLOHOSP`** | Healthcare | ₹9,618.00 | 64.3 | 38.9 +DI | 1.89% | 0.62x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`EICHERMOT`** | Automobile | ₹8,485.50 | 64.3 | 38.2 +DI | 1.99% | 1.13x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`TRENT`** | Consumer Services | ₹3,378.00 | 64.5 | 23.8 +DI | 2.52% | 0.67x | BULL | 20>50>200 | — | `NO_TRADE` |

- **Excluded stale/demerged:** `['TATAMOTORS']`

## Honest Note
- **Note:** In Section 2, `HIT_T2` reflects bars reaching `+3×ATR` before an earlier bar exited at `+2×ATR` (`HIT_T1`); `T1`/`T2` are deviation-tracking reference levels, while `S7` uses `2×ATR` initial SL, `+35 bps` breakeven trail once `+1×ATR` is hit (next bar onward), and a `10d` time exit.
- Paper-trading research only — never guarantees profit, contains zero live order endpoints, and flags `UNIVERSE_SURVIVORSHIP_WARNING` (current `NIFTY 50` constituents projected backwards) plus `DAILY_FALLBACK_WARNING` (EOD daily bars only).
