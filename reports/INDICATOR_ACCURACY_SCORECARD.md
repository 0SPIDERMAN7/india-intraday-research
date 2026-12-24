# Automated Technicals & `MEETH` Indicator Accuracy Scorecard

- **Updated At (UTC):** `2026-12-24T14:10:09.482998+00:00` | **Latest NSE Bhavcopy:** `2026-12-24`
- **Source:** Official `nsearchives.nseindia.com` CM-UDiFF Bhavcopy EOD (`is_synthetic=False`, zero TradingView login, runs on GitHub cloud while PC is off)
- **Rules Evaluated:** `10`-trading-day forward outcome (`t+1 open → t+10 close`), net after `~31.04 bps` NSE equity delivery cost; **`HTF Neutral` fix from `MEETH v27`** applied.

## 1. Latest Daily Technical Snapshot (`MEETH`-Equivalent EOD Filters)

| Symbol | Close | `RSI(14)` | `ADX(14)` | `ATR%` | `Vol` | `HTF Wk` | `EMA Stack` | Pattern | Verdict |
| :--- | ---: | ---: | :--- | ---: | ---: | :--- | :--- | :--- | :--- |
| **`ADANIENT`** | ₹2,286.80 | 22.5 | 29.1 -DI | 3.08% | 0.50x | BEAR | 20<50<200 | — | RSI<30 LONG |
| **`RELIANCE`** | ₹1,228.80 | 30.0 | 35.3 -DI | 1.97% | 0.56x | BULL | 20<50<200 | — | RSI<30 LONG |
| **`POLYCAB`** | ₹7,085.00 | 34.4 | 19.7 -DI | 2.51% | 0.68x | NEUT | Mixed | — | NEUTRAL |
| **`BHARTIARTL`** | ₹1,940.00 | 35.0 | 20.4 -DI | 2.23% | 1.05x | BULL | 20>50>200 | IB_BO_SHORT | NEUTRAL |
| **`TATASTEEL`** | ₹158.41 | 35.5 | 27.3 -DI | 2.10% | 0.52x | BEAR | 20<50<200 | — | NEUTRAL |
| **`WIPRO`** | ₹182.13 | 37.2 | 20.4 -DI | 2.80% | 0.49x | NEUT | Mixed | — | NEUTRAL |
| **`INFY`** | ₹1,083.50 | 38.2 | 17.7 -DI | 3.04% | 0.53x | BEAR | Mixed | IB_BO_SHORT | NEUTRAL |
| **`TCS`** | ₹2,474.90 | 44.2 | 18.2 -DI | 2.82% | 0.55x | BULL | 20>50>200 | IB_BO_SHORT | NEUTRAL |
| **`ITC`** | ₹296.50 | 48.1 | 20.3 -DI | 2.10% | 0.97x | BULL | Mixed | — | NEUTRAL |
| **`SBIN`** | ₹1,092.00 | 48.4 | 29.3 -DI | 2.19% | 0.60x | BULL | 20>50>200 | — | NEUTRAL |
| **`AXISBANK`** | ₹1,393.30 | 49.0 | 38.9 +DI | 2.03% | 0.70x | BULL | 20>50>200 | INSIDE_BAR | NEUTRAL |
| **`ICICIBANK`** | ₹1,630.00 | 52.8 | 35.4 +DI | 1.86% | 0.67x | BULL | 20>50>200 | INSIDE_BAR | NEUTRAL |
| **`LT`** | ₹4,220.00 | 54.7 | 37.5 +DI | 1.74% | 0.58x | BULL | 20>50>200 | — | NEUTRAL |
| **`HDFCBANK`** | ₹859.80 | 56.4 | 31.2 +DI | 1.90% | 0.56x | BULL | 20>50>200 | INSIDE_BAR | NEUTRAL |
| **`SUNPHARMA`** | ₹2,130.50 | 69.7 | 48.4 +DI | 2.07% | 0.41x | BULL | 20>50>200 | — | NEUTRAL |

## 2. Rolling Out-of-Sample Filter Accuracy (Official NSE EOD, `10d` Horizon)

| Filter / Rule | Samples (`n`) | Gross Win Rate | Net Win Rate (after `31 bps`) | Avg Gross (bps) | Avg Net (bps) | Avg Net w/ `2×ATR` SL (bps) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `RSI<30 (10d L)` | 212 | 50.0% | 48.6% | +30.9 | -0.1 | -28.5 |
| `RSI<30 + >200EMA` | 1 | 100.0% | 100.0% | +586.8 | +555.8 | +555.8 |
| `InsideBar BO Long` | 142 | 53.5% | 49.3% | +87.6 | +56.5 | +84.5 |
| `IB BO Long + ADX>=20/+DI` | 70 | 61.4% | 55.7% | +116.6 | +85.6 | +153.5 |
| `IB BO Long + HTF BULL` | 53 | 43.4% | 39.6% | -81.3 | -112.4 | -50.5 |
| `IB BO Long + HTF NEUT` | 33 | 60.6% | 57.6% | +114.2 | +83.1 | +97.7 |
| `IB BO Long + Vol>=1.2x` | 44 | 50.0% | 47.7% | +69.1 | +38.1 | +104.2 |
| `IB BO Long (ALL MEETH GATES)` | 7 | 42.9% | 42.9% | -137.0 | -168.0 | -62.3 |
| `IB BO Short (dir-only)` | 175 | 57.7% | 52.6% | +32.4 | +1.4 | +1.4 |

## Honest Note
- This scorecard measures **daily EOD** versions of `MEETH`'s technical filters (no intraday `1m`/`5m` bars or `BTCUSD` feed) — use it to compare which filters genuinely raise hit rate vs add chop before editing Pine Script.
- Paper-trading research only; `IB BO Short (dir-only)` measures direction because retail overnight shorting is prohibited without SLBM.
