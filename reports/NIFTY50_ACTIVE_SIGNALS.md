# Active `NIFTY 50` Signals & Watchlist (`2026-12-29` Close — Paper Only)

- **Best OOS Strategy (`n>=20`):** `S7_HYBRID_BE_TRAIL_1.0atr` (`OOS Net INR +12,887.44`, `WR 54.9%`, `Sharpe +0.630`)
- **All levels anchored to latest close** — re-anchor to next trading session's open if it gaps (`0.5%` = `₹5,000` risk parity, capped at `₹2L`, `31.04 bps` delivery RT cost). `T1`/`T2` are deviation-tracking references; `S7` trails SL to breakeven (`+35 bps`) from the next bar after `+1×ATR` and exits on day 10.

## Actionable Paper Triggers (`BUY_IB_RECT` / `BUY_RSI<30`)

| Symbol | Rule | Close | `RSI` | `ADX` | `HTF` | `SL (2×ATR)` | `T1 (2×ATR)` | `T2 (3×ATR)` | Qty | Est. RT Cost |
| :--- | :--- | ---: | ---: | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| **`TRENT`** | `IB_RECT` | ₹3,264.00 | 55.4 | 22.2 +DI | BULL | ₹3,099.30 | ₹3,428.70 | ₹3,511.04 | 30 | ₹312.12 |
| **`ADANIENT`** | `RSI<30` | ₹2,256.00 | 20.7 | 31.4 -DI | BEAR | ₹2,122.90 | ₹2,389.10 | ₹2,455.65 | 37 | ₹268.42 |
| **`RELIANCE`** | `RSI<30` | ₹1,221.00 | 28.7 | 36.9 -DI | BULL | ₹1,174.26 | ₹1,267.74 | ₹1,291.11 | 106 | ₹407.42 |

## `INSIDE_BAR` Breakout Watch (7 stocks — watch next-day high/low break)

**`ADANIPORTS`** (₹1,820.00, ADX 22.6 -DI, HTF NEUT), **`DRREDDY`** (₹1,358.00, ADX 26.6 -DI, HTF BULL), **`GRASIM`** (₹3,109.40, ADX 14.4 +DI, HTF BULL), **`NTPC`** (₹317.00, ADX 9.8 -DI, HTF BULL), **`ONGC`** (₹216.00, ADX 28.7 -DI, HTF BEAR), **`POWERGRID`** (₹266.70, ADX 20.6 +DI, HTF BULL), **`TITAN`** (₹4,772.00, ADX 13.5 +DI, HTF BULL)

## Near-Oversold `RSI < 38` Watch (4 stocks)

**`SHRIRAMFIN`** (RSI 33.7, ₹852.60), **`TATASTEEL`** (RSI 34.9, ₹157.95), **`SBILIFE`** (RSI 35.9, ₹1,724.50), **`POLYCAB`** (RSI 36.1, ₹7,112.50)

- *Excluded stale/short-history:* stale=`['TATAMOTORS']`, post-split short=`['TECHM']`.
- *Paper-trading research only — not financial advice.*
