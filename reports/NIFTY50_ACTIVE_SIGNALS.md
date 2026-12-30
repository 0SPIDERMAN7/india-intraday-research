# Active `NIFTY 50` Signals & Watchlist (`2026-12-30` Close — Paper Only)

- **Best OOS Strategy (`n>=20`):** `S7_HYBRID_BE_TRAIL_1.0atr` (`OOS Net INR +10,617.74`, `WR 54.7%`, `Sharpe +0.505`)
- **All levels anchored to latest close** — re-anchor to next trading session's open if it gaps (`0.5%` = `₹5,000` risk parity, capped at `₹2L`, `31.04 bps` delivery RT cost). `T1`/`T2` are deviation-tracking references; `S7` trails SL to breakeven (`+35 bps`) from the next bar after `+1×ATR` and exits on day 10.

## Actionable Paper Triggers (`BUY_IB_RECT` / `BUY_RSI<30`)

| Symbol | Rule | Close | `RSI` | `ADX` | `HTF` | `SL (2×ATR)` | `T1 (2×ATR)` | `T2 (3×ATR)` | Qty | Est. RT Cost |
| :--- | :--- | ---: | ---: | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| **`POWERGRID`** | `IB_RECT` | ₹273.70 | 59.6 | 21.4 +DI | BULL | ₹262.31 | ₹285.09 | ₹290.78 | 439 | ₹379.38 |
| **`ADANIENT`** | `RSI<30` | ₹2,256.50 | 20.8 | 32.8 -DI | BEAR | ₹2,122.64 | ₹2,390.36 | ₹2,457.29 | 37 | ₹268.47 |
| **`POLYCAB`** | `RSI<30` | ₹6,749.50 | 26.1 | 23.1 -DI | NEUT | ₹6,383.64 | ₹7,115.36 | ₹7,298.29 | 13 | ₹281.34 |
| **`SHRIRAMFIN`** | `RSI<30` | ₹818.00 | 27.1 | 25.0 -DI | BEAR | ₹767.87 | ₹868.13 | ₹893.19 | 99 | ₹260.89 |
| **`RELIANCE`** | `RSI<30` | ₹1,220.70 | 28.6 | 38.1 -DI | BULL | ₹1,172.88 | ₹1,268.52 | ₹1,292.42 | 104 | ₹399.94 |

## `INSIDE_BAR` Breakout Watch (0 stocks — watch next-day high/low break)

None

## Near-Oversold `RSI < 38` Watch (7 stocks)

**`TATASTEEL`** (RSI 30.5, ₹155.07), **`BRITANNIA`** (RSI 33.7, ₹4,519.90), **`LICI`** (RSI 34.2, ₹388.50), **`HINDALCO`** (RSI 34.3, ₹875.05), **`MARUTI`** (RSI 35.1, ₹12,802.00), **`ASIANPAINT`** (RSI 35.7, ₹2,419.90), **`TATACONSUM`** (RSI 36.0, ₹1,057.20)

- *Excluded stale/short-history:* stale=`['TATAMOTORS']`, post-split short=`['TECHM']`.
- *Paper-trading research only — not financial advice.*
