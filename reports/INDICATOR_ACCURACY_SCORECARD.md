# Full `NIFTY 50` Technicals, Target-Deviation Analysis & Rectified Strategy Scorecard

- **Updated At (UTC):** `2026-12-30T22:00:39.480763+00:00` | **Latest NSE Bhavcopy:** `2026-12-30`
- **Coverage:** **`49/50` active `NIFTY 50` stocks** + `POLYCAB` watch (excluded stale/demerged: `['TATAMOTORS']`)
- **Dev / Unseen OOS Split:** Dev `2025-06-17`..`2026-08-11` (`285`d) | **OOS `2026-08-12`..`2026-12-30` (`95`d)**
- **Best OOS Strategy (by Sharpe, `n>=20`):** **`S7_HYBRID_BE_TRAIL_1.0atr`** (OOS Net `INR +10,617.74`, WR `54.7%`, Sharpe `+0.505`, DD `3.26%` vs OOS `BuyAndHold` `INR -19,181.97`)
- **Dev-Window Caution:** All 7 variants were net-negative on Dev (`2025-06-17`..`2026-08-11`); treat OOS outperformance as research evidence for forward paper tracking, not a proven live edge.
- **Forward Deviation Log (`signal_deviation_log.json`):** `13` logged (`0` resolved, `13` pending 10d exit)

## 1. Strategy Rectification: Dev (75%) vs Unseen OOS (25%) (`MAX_POSITIONS=5`, `0.5%` Risk Parity, `31.04 bps` Delivery RT)

| Variant | Dev Trades | Dev Net (INR) | Dev Sharpe | **OOS Trades** | **OOS WR** | **OOS Gross** | **OOS Cost** | **OOS Net (INR)** | **OOS Sharpe** | **OOS DD** |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `S1_ALL_MEETH_1.5sl_2.0t` | 14 | -36,164.78 | -1.763 | **10** | **60.0%** | +18,617.59 | 4,457.54 | **+14,160.05** | **+1.901** | 0.63% |
| `S2_IB_RECT_1.5sl_2.0t` | 97 | -23,243.79 | -0.417 | **24** | **33.3%** | -16,139.93 | 11,057.12 | **-27,197.05** | **-1.704** | 3.79% |
| `S3_IB_RECT_2.0sl_2.0t` | 92 | -12,802.98 | -0.270 | **24** | **33.3%** | -17,065.12 | 8,360.11 | **-25,425.23** | **-1.990** | 3.25% |
| `S4_IB_RECT_2.0sl_1.5t` | 96 | -26,614.89 | -0.576 | **25** | **36.0%** | -18,057.12 | 8,766.76 | **-26,823.87** | **-2.198** | 3.35% |
| `S5_IB_RECT_2.0sl_10d_time` | 78 | -20,642.74 | -0.426 | **22** | **31.8%** | -15,929.57 | 7,689.36 | **-23,618.93** | **-2.288** | 2.36% |
| `S6_HYBRID_IB+RSI30_2.0sl_time` | 130 | -31,543.91 | -0.496 | **47** | **40.4%** | +23,910.69 | 16,971.51 | **+6,939.19** | **+0.299** | 4.97% |
| `S7_HYBRID_BE_TRAIL_1.0atr` 🏆 | 151 | -20,026.66 | -0.296 | **53** | **54.7%** | +29,966.72 | 19,348.98 | **+10,617.74** | **+0.505** | 3.26% |
| `BuyAndHold` (`49` stocks, OOS) | — | — | — | 49 | — | -15,376.57 | 3,805.40 | **-19,181.97** | — | — |

## 2. Target-vs-Actual Deviation Root-Cause Analysis (`NIFTY 50`, `2.0×ATR` SL vs `2.0×ATR` T1 / `3.0×ATR` T2, `10d`)

| Filter / Setup | `n` | Avg Net (bps) | Target Shortfall *(med bps)* | `HIT_T2` | `HIT_T1` | `WHIPSAW_RECOVERED` | `FADE_AFTER_MOVE` | `TARGET_TOO_FAR` | `KNIFE_CATCH` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `RSI<30 (10d L)` | 694 | -40.9 | +159 | 4.8% | 26.2% | **4.8%** | **7.3%** | 15.1% | 41.8% |
| `InsideBar BO Long (all)` | 590 | +18.5 | +124 | 7.5% | 29.0% | **1.7%** | **7.3%** | 14.9% | 39.7% |
| `IB BO + ADX>=20/+DI` | 227 | +52.5 | +121 | 8.8% | 28.6% | **1.8%** | **8.4%** | 16.7% | 35.7% |
| `IB BO + HTF BULL` | 239 | -16.0 | +153 | 5.0% | 27.6% | **2.1%** | **7.9%** | 15.5% | 41.8% |
| `IB BO + HTF NEUT` | 121 | -2.2 | +95 | 6.6% | 29.8% | **0.8%** | **9.1%** | 14.0% | 39.7% |
| `IB BO + HTF BEAR` | 230 | +65.2 | +115 | 10.4% | 30.0% | **1.7%** | **5.7%** | 14.8% | 37.4% |
| `IB RECT (ADX>=20/+DI, HTF!=BEAR)` | 161 | +14.0 | +130 | 6.2% | 29.2% | **1.9%** | **9.3%** | 16.1% | 37.3% |
| `S1 (ALL MEETH GATES)` | 26 | -103.6 | +234 | 3.8% | 23.1% | **3.8%** | **7.7%** | 11.5% | 50.0% |

## 3. Full `50`-Stock `NIFTY 50` (+ `POLYCAB`) Latest Daily Snapshot

| Symbol | Sector | Close | `RSI(14)` | `ADX(14)` | `ATR%` | `Vol` | `HTF Wk` | `EMA Stack` | Pattern | Verdict |
| :--- | :--- | ---: | ---: | :--- | ---: | ---: | :--- | :--- | :--- | :--- |
| **`ADANIENT`** | Metals & Mining | ₹2,256.50 | 20.8 | 32.8 -DI | 2.97% | 0.25x | BEAR | 20<50<200 | — | `BUY_RSI<30` |
| **`POLYCAB`** | Capital Goods | ₹6,749.50 | 26.1 | 23.1 -DI | 2.71% | 3.82x | NEUT | Mixed | — | `BUY_RSI<30` |
| **`SHRIRAMFIN`** | Financial Services | ₹818.00 | 27.1 | 25.0 -DI | 3.06% | 1.16x | BEAR | 20<50<200 | — | `BUY_RSI<30` |
| **`RELIANCE`** | Energy | ₹1,220.70 | 28.6 | 38.1 -DI | 1.96% | 1.40x | BULL | 20<50<200 | — | `BUY_RSI<30` |
| **`POWERGRID`** | Power | ₹273.70 | 59.6 | 21.4 +DI | 2.08% | 1.54x | BULL | Mixed | IB_BO_LONG | `BUY_IB_RECT` |
| **`TATASTEEL`** | Metals & Mining | ₹155.07 | 30.5 | 29.6 -DI | 2.24% | 1.67x | BEAR | 20<50<200 | — | `WATCH_RSI<38` |
| **`BRITANNIA`** | FMCG | ₹4,519.90 | 33.7 | 18.3 -DI | 2.54% | 1.37x | BULL | 20<50<200 | — | `WATCH_RSI<38` |
| **`LICI`** | Financial Services | ₹388.50 | 34.2 | 15.2 -DI | 2.03% | 0.92x | BULL | Mixed | — | `WATCH_RSI<38` |
| **`HINDALCO`** | Metals & Mining | ₹875.05 | 34.3 | 12.5 -DI | 2.21% | 2.01x | NEUT | 20<50<200 | — | `WATCH_RSI<38` |
| **`MARUTI`** | Automobile | ₹12,802.00 | 35.1 | 23.6 -DI | 2.35% | 0.88x | BULL | Mixed | — | `WATCH_RSI<38` |
| **`ASIANPAINT`** | Consumer Durables | ₹2,419.90 | 35.7 | 19.6 -DI | 2.30% | 2.09x | BULL | Mixed | — | `WATCH_RSI<38` |
| **`TATACONSUM`** | FMCG | ₹1,057.20 | 36.0 | 26.0 -DI | 3.02% | 3.14x | BULL | 20>50>200 | — | `WATCH_RSI<38` |
| **`SBILIFE`** | Financial Services | ₹1,732.00 | 38.2 | 19.3 -DI | 2.26% | 1.06x | BULL | Mixed | — | `NO_TRADE` |
| **`BHARTIARTL`** | Telecommunication | ₹1,957.00 | 38.9 | 21.4 -DI | 2.09% | 0.72x | BEAR | 20>50>200 | — | `NO_TRADE` |
| **`INFY`** | IT | ₹1,088.00 | 39.7 | 17.5 -DI | 2.76% | 0.48x | NEUT | 20<50<200 | — | `NO_TRADE` |
| **`BEL`** | Capital Goods | ₹401.20 | 40.6 | 20.1 -DI | 2.36% | 1.83x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`TCS`** | IT | ₹2,432.40 | 40.7 | 16.3 -DI | 2.79% | 0.66x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`TECHM`** | IT | ₹906.35 | 41.7 | n/a | 3.03% | 1.73x | NEUT | Mixed | — | `LOW_CONF (POST_SPLIT)` |
| **`NTPC`** | Power | ₹312.30 | 41.8 | 10.6 -DI | 2.13% | 1.79x | BULL | 20<50<200 | IB_BO_SHORT | `NO_TRADE` |
| **`HDFCBANK`** | Financial Services | ₹831.80 | 41.8 | 27.4 -DI | 2.00% | 1.02x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`HEROMOTOCO`** | Automobile | ₹5,208.00 | 42.2 | 13.3 -DI | 2.55% | 0.66x | BULL | Mixed | — | `NO_TRADE` |
| **`JSWSTEEL`** | Metals & Mining | ₹1,286.80 | 42.3 | 7.9 -DI | 2.02% | 1.08x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`DRREDDY`** | Healthcare | ₹1,324.90 | 42.4 | 27.4 -DI | 2.64% | 0.54x | BULL | 20>50>200 | IB_BO_SHORT | `NO_TRADE` |
| **`HCLTECH`** | IT | ₹1,397.00 | 43.4 | 15.4 -DI | 2.99% | 0.64x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`SBIN`** | Financial Services | ₹1,071.70 | 43.4 | 24.2 -DI | 2.19% | 0.70x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`ITC`** | FMCG | ₹293.10 | 44.2 | 17.9 -DI | 2.09% | 0.78x | BULL | Mixed | — | `NO_TRADE` |
| **`HINDUNILVR`** | FMCG | ₹2,103.60 | 45.0 | 22.2 -DI | 2.21% | 0.74x | BULL | Mixed | — | `NO_TRADE` |
| **`COALINDIA`** | Metals & Mining | ₹385.00 | 45.2 | 30.6 -DI | 1.62% | 1.69x | BEAR | 20<50<200 | — | `NO_TRADE` |
| **`HDFCLIFE`** | Financial Services | ₹578.05 | 45.8 | 16.8 -DI | 2.39% | 0.84x | BULL | Mixed | — | `NO_TRADE` |
| **`ADANIPORTS`** | Services | ₹1,836.00 | 46.5 | 22.2 -DI | 2.12% | 0.43x | NEUT | 20>50>200 | IB_BO_LONG | `NO_TRADE` |
| **`BAJAJFINSV`** | Financial Services | ₹1,819.70 | 46.7 | 20.2 -DI | 2.41% | 1.56x | BULL | Mixed | — | `NO_TRADE` |
| **`WIPRO`** | IT | ₹187.94 | 47.2 | 19.9 -DI | 2.52% | 0.76x | BEAR | Mixed | — | `NO_TRADE` |
| **`BPCL`** | Energy | ₹296.00 | 47.6 | 9.9 +DI | 2.15% | 0.76x | NEUT | 20<50<200 | — | `NO_TRADE` |
| **`KOTAKBANK`** | Financial Services | ₹506.30 | 48.0 | 43.9 +DI | 2.19% | 1.81x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`ICICIBANK`** | Financial Services | ₹1,612.00 | 48.0 | 30.9 +DI | 1.92% | 0.83x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`NESTLEIND`** | FMCG | ₹1,290.10 | 48.1 | 21.1 +DI | 1.92% | 1.31x | BULL | 20<50<200 | — | `NO_TRADE` |
| **`M&M`** | Automobile | ₹3,402.90 | 48.6 | 31.4 +DI | 2.25% | 1.04x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`ONGC`** | Energy | ₹219.55 | 48.6 | 27.6 -DI | 1.58% | 1.05x | BEAR | 20<50<200 | IB_BO_LONG | `BLOCKED (Counter-HTF)` |
| **`ULTRACEMCO`** | Construction Materials | ₹11,995.00 | 49.2 | 20.3 -DI | 2.12% | 1.60x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`AXISBANK`** | Financial Services | ₹1,395.50 | 49.6 | 32.3 +DI | 1.97% | 0.56x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`LT`** | Construction | ₹4,187.50 | 51.0 | 33.4 +DI | 1.72% | 0.86x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`CIPLA`** | Healthcare | ₹1,513.50 | 54.1 | 47.6 +DI | 2.33% | 0.95x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`TITAN`** | Consumer Durables | ₹4,795.20 | 54.1 | 13.5 +DI | 2.15% | 0.81x | BULL | 20>50>200 | IB_BO_LONG | `BLOCKED (ADX<20 Chop)` |
| **`APOLLOHOSP`** | Healthcare | ₹9,373.50 | 54.4 | 39.7 +DI | 1.89% | 0.65x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`GRASIM`** | Construction Materials | ₹3,176.00 | 56.8 | 14.6 +DI | 2.20% | 2.58x | BULL | 20>50>200 | IB_BO_LONG | `BLOCKED (ADX<20 Chop)` |
| **`BAJFINANCE`** | Financial Services | ₹1,115.40 | 58.9 | 22.5 -DI | 2.48% | 2.33x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`EICHERMOT`** | Automobile | ₹8,362.50 | 59.1 | 40.1 +DI | 1.92% | 0.77x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`TRENT`** | Consumer Services | ₹3,309.50 | 59.4 | 22.9 +DI | 2.52% | 1.31x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`INDUSINDBK`** | Financial Services | ₹1,020.00 | 61.3 | 35.0 +DI | 2.81% | 1.12x | BULL | 20>50>200 | — | `NO_TRADE` |
| **`SUNPHARMA`** | Healthcare | ₹2,206.20 | 75.7 | 50.1 +DI | 2.00% | 1.58x | BULL | 20>50>200 | — | `NO_TRADE` |

- **Excluded stale/demerged:** `['TATAMOTORS']`

## Honest Note
- **Note:** In Section 2, `HIT_T2` reflects bars reaching `+3×ATR` before an earlier bar exited at `+2×ATR` (`HIT_T1`); `T1`/`T2` are deviation-tracking reference levels, while `S7` uses `2×ATR` initial SL, `+35 bps` breakeven trail once `+1×ATR` is hit (next bar onward), and a `10d` time exit.
- Paper-trading research only — never guarantees profit, contains zero live order endpoints, and flags `UNIVERSE_SURVIVORSHIP_WARNING` (current `NIFTY 50` constituents projected backwards) plus `DAILY_FALLBACK_WARNING` (EOD daily bars only).
