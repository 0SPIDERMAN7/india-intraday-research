# Active `NIFTY 50` Signals & Watchlist (`2026-12-24` Close — Paper Only)

- **Best OOS Strategy (`n>=20`):** `S7_HYBRID_BE_TRAIL_1.0atr` (`OOS Net INR +13,610.78`, `WR 56.0%`, `Sharpe +0.666`)
- **All levels anchored to latest close** — re-anchor to next trading session's open if it gaps (`0.5%` = `₹5,000` risk parity, capped at `₹2L`, `31.04 bps` delivery RT cost). `T1`/`T2` are deviation-tracking references; `S7` trails SL to breakeven (`+35 bps`) from the next bar after `+1×ATR` and exits on day 10.

## Actionable Paper Triggers (`BUY_IB_RECT` / `BUY_RSI<30`)

| Symbol | Rule | Close | `RSI` | `ADX` | `HTF` | `SL (2×ATR)` | `T1 (2×ATR)` | `T2 (3×ATR)` | Qty | Est. RT Cost |
| :--- | :--- | ---: | ---: | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| **`INDUSINDBK`** | `IB_RECT` | ₹1,015.20 | 62.9 | 34.7 +DI | BULL | ₹956.88 | ₹1,073.52 | ₹1,102.68 | 85 | ₹276.95 |
| **`ADANIENT`** | `RSI<30` | ₹2,286.80 | 22.5 | 29.1 -DI | BEAR | ₹2,145.92 | ₹2,427.68 | ₹2,498.12 | 35 | ₹258.03 |
| **`RELIANCE`** | `RSI<30` | ₹1,228.80 | 30.0 | 35.3 -DI | BULL | ₹1,180.32 | ₹1,277.28 | ₹1,301.53 | 103 | ₹398.77 |

## `INSIDE_BAR` Breakout Watch (12 stocks — watch next-day high/low break)

**`APOLLOHOSP`** (₹9,457.50, ADX 43.2 +DI, HTF BULL), **`ASIANPAINT`** (₹2,470.00, ADX 18.0 -DI, HTF BULL), **`AXISBANK`** (₹1,393.30, ADX 38.9 +DI, HTF BULL), **`BAJAJFINSV`** (₹1,823.70, ADX 21.1 -DI, HTF BULL), **`BAJFINANCE`** (₹1,075.00, ADX 23.4 -DI, HTF BULL), **`CIPLA`** (₹1,536.60, ADX 49.0 +DI, HTF BULL), **`COALINDIA`** (₹383.00, ADX 27.7 -DI, HTF BEAR), **`DRREDDY`** (₹1,329.50, ADX 26.1 -DI, HTF BULL), **`HDFCBANK`** (₹859.80, ADX 31.2 +DI, HTF BULL), **`HINDALCO`** (₹919.55, ADX 9.9 -DI, HTF NEUT), **`ICICIBANK`** (₹1,630.00, ADX 35.4 +DI, HTF BULL), **`TATACONSUM`** (₹1,140.00, ADX 28.1 +DI, HTF BULL)

## Near-Oversold `RSI < 38` Watch (5 stocks)

**`ADANIPORTS`** (RSI 34.2, ₹1,797.30), **`POLYCAB`** (RSI 34.4, ₹7,085.00), **`BHARTIARTL`** (RSI 35.0, ₹1,940.00), **`TATASTEEL`** (RSI 35.5, ₹158.41), **`WIPRO`** (RSI 37.2, ₹182.13)

- *Excluded stale/short-history:* stale=`['TATAMOTORS']`, post-split short=`['TECHM']`.
- *Paper-trading research only — not financial advice.*
