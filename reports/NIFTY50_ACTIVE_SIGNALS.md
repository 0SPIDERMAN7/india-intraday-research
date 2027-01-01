# Active `NIFTY 50` Signals & Watchlist (`2027-01-01` Close — Paper Only)

- **Best OOS Strategy (`n>=20`):** `S7_HYBRID_BE_TRAIL_1.0atr` (`OOS Net INR +15,878.84`, `WR 57.7%`, `Sharpe +0.767`)
- **All levels anchored to latest close** — re-anchor to next trading session's open if it gaps (`0.5%` = `₹5,000` risk parity, capped at `₹2L`, `31.04 bps` delivery RT cost). `T1`/`T2` are deviation-tracking references; `S7` trails SL to breakeven (`+35 bps`) from the next bar after `+1×ATR` and exits on day 10.

## Actionable Paper Triggers (`BUY_IB_RECT` / `BUY_RSI<30`)

| Symbol | Rule | Close | `RSI` | `ADX` | `HTF` | `SL (2×ATR)` | `T1 (2×ATR)` | `T2 (3×ATR)` | Qty | Est. RT Cost |
| :--- | :--- | ---: | ---: | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| **`ADANIENT`** | `RSI<30` | ₹2,237.00 | 19.5 | 35.2 -DI | BEAR | ₹2,109.47 | ₹2,364.53 | ₹2,428.29 | 39 | ₹279.83 |
| **`SBILIFE`** | `RSI<30` | ₹1,677.70 | 29.3 | 19.5 -DI | BULL | ₹1,598.25 | ₹1,757.15 | ₹1,796.87 | 62 | ₹330.57 |

## `INSIDE_BAR` Breakout Watch (17 stocks — watch next-day high/low break)

**`ASIANPAINT`** (₹2,451.00, ADX 21.4 -DI, HTF BULL), **`BAJAJFINSV`** (₹1,804.90, ADX 21.9 -DI, HTF BULL), **`BEL`** (₹404.75, ADX 20.3 -DI, HTF BULL), **`BRITANNIA`** (₹4,599.00, ADX 20.4 -DI, HTF BULL), **`DRREDDY`** (₹1,313.80, ADX 30.0 -DI, HTF BULL), **`HCLTECH`** (₹1,418.00, ADX 13.7 +DI, HTF BULL), **`HDFCBANK`** (₹842.50, ADX 26.8 -DI, HTF BULL), **`HINDALCO`** (₹906.00, ADX 13.6 -DI, HTF NEUT), **`LICI`** (₹390.90, ADX 17.7 -DI, HTF BULL), **`POLYCAB`** (₹7,195.00, ADX 21.5 -DI, HTF NEUT), **`POWERGRID`** (₹272.25, ADX 23.4 +DI, HTF BULL), **`RELIANCE`** (₹1,230.70, ADX 40.2 -DI, HTF BULL), **`SUNPHARMA`** (₹2,139.00, ADX 49.5 +DI, HTF BULL), **`TATASTEEL`** (₹155.20, ADX 31.9 -DI, HTF BEAR), **`TCS`** (₹2,506.00, ADX 14.5 -DI, HTF BULL), **`TITAN`** (₹4,750.00, ADX 11.9 -DI, HTF BULL), **`ULTRACEMCO`** (₹11,529.00, ADX 19.9 -DI, HTF BULL)

## Near-Oversold `RSI < 38` Watch (2 stocks)

**`INFY`** (RSI 37.1, ₹1,074.00), **`SHRIRAMFIN`** (RSI 37.4, ₹845.00)

- *Excluded stale/short-history:* stale=`['TATAMOTORS']`, post-split short=`['TECHM']`.
- *Paper-trading research only — not financial advice.*
