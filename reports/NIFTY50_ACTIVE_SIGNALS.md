# Active `NIFTY 50` Signals & Watchlist (`2026-12-31` Close — Paper Only)

- **Best OOS Strategy (`n>=20`):** `S7_HYBRID_BE_TRAIL_1.0atr` (`OOS Net INR +11,143.62`, `WR 56.6%`, `Sharpe +0.531`)
- **All levels anchored to latest close** — re-anchor to next trading session's open if it gaps (`0.5%` = `₹5,000` risk parity, capped at `₹2L`, `31.04 bps` delivery RT cost). `T1`/`T2` are deviation-tracking references; `S7` trails SL to breakeven (`+35 bps`) from the next bar after `+1×ATR` and exits on day 10.

## Actionable Paper Triggers (`BUY_IB_RECT` / `BUY_RSI<30`)

| Symbol | Rule | Close | `RSI` | `ADX` | `HTF` | `SL (2×ATR)` | `T1 (2×ATR)` | `T2 (3×ATR)` | Qty | Est. RT Cost |
| :--- | :--- | ---: | ---: | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| **`ADANIENT`** | `RSI<30` | ₹2,248.50 | 20.3 | 34.0 -DI | BEAR | ₹2,117.86 | ₹2,379.14 | ₹2,444.47 | 38 | ₹274.38 |

## `INSIDE_BAR` Breakout Watch (19 stocks — watch next-day high/low break)

**`BAJAJFINSV`** (₹1,822.70, ADX 21.1 -DI, HTF BULL), **`BHARTIARTL`** (₹1,962.00, ADX 21.1 -DI, HTF BEAR), **`BRITANNIA`** (₹4,594.40, ADX 19.4 -DI, HTF BULL), **`COALINDIA`** (₹387.00, ADX 31.9 -DI, HTF BEAR), **`GRASIM`** (₹3,120.20, ADX 14.9 +DI, HTF BULL), **`HDFCBANK`** (₹847.90, ADX 27.1 -DI, HTF BULL), **`ICICIBANK`** (₹1,623.80, ADX 28.8 +DI, HTF BULL), **`INDUSINDBK`** (₹1,008.30, ADX 35.1 +DI, HTF BULL), **`ITC`** (₹296.30, ADX 16.6 -DI, HTF BULL), **`JSWSTEEL`** (₹1,307.10, ADX 7.6 -DI, HTF BULL), **`KOTAKBANK`** (₹521.70, ADX 41.6 +DI, HTF BULL), **`LICI`** (₹390.25, ADX 16.5 -DI, HTF BULL), **`NTPC`** (₹316.00, ADX 11.3 -DI, HTF BULL), **`ONGC`** (₹217.33, ADX 26.6 -DI, HTF BEAR), **`RELIANCE`** (₹1,231.00, ADX 39.2 -DI, HTF BULL), **`SHRIRAMFIN`** (₹841.80, ADX 26.9 -DI, HTF BEAR), **`TATACONSUM`** (₹1,083.10, ADX 25.6 -DI, HTF BULL), **`TATASTEEL`** (₹156.80, ADX 30.8 -DI, HTF BEAR), **`WIPRO`** (₹185.26, ADX 19.0 -DI, HTF BEAR)

## Near-Oversold `RSI < 38` Watch (2 stocks)

**`SBILIFE`** (RSI 36.9, ₹1,725.00), **`MARUTI`** (RSI 37.9, ₹12,878.00)

- *Excluded stale/short-history:* stale=`['TATAMOTORS']`, post-split short=`['TECHM']`.
- *Paper-trading research only — not financial advice.*
