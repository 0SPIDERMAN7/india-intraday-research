# Active `NIFTY 50` Signals & Watchlist (`2026-12-28` Close — Paper Only)

- **Best OOS Strategy (`n>=20`):** `S7_HYBRID_BE_TRAIL_1.0atr` (`OOS Net INR +13,934.39`, `WR 56.0%`, `Sharpe +0.683`)
- **All levels anchored to latest close** — re-anchor to next trading session's open if it gaps (`0.5%` = `₹5,000` risk parity, capped at `₹2L`, `31.04 bps` delivery RT cost). `T1`/`T2` are deviation-tracking references; `S7` trails SL to breakeven (`+35 bps`) from the next bar after `+1×ATR` and exits on day 10.

## Actionable Paper Triggers (`BUY_IB_RECT` / `BUY_RSI<30`)

| Symbol | Rule | Close | `RSI` | `ADX` | `HTF` | `SL (2×ATR)` | `T1 (2×ATR)` | `T2 (3×ATR)` | Qty | Est. RT Cost |
| :--- | :--- | ---: | ---: | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| **`ICICIBANK`** | `IB_RECT` | ₹1,646.00 | 56.0 | 34.1 +DI | BULL | ₹1,585.23 | ₹1,706.77 | ₹1,737.16 | 82 | ₹424.20 |
| **`ADANIENT`** | `RSI<30` | ₹2,263.50 | 21.1 | 30.3 -DI | BEAR | ₹2,125.87 | ₹2,401.13 | ₹2,469.94 | 36 | ₹262.41 |

## `INSIDE_BAR` Breakout Watch (5 stocks — watch next-day high/low break)

**`BEL`** (₹413.80, ADX 19.7 -DI, HTF BULL), **`BHARTIARTL`** (₹1,946.40, ADX 21.0 -DI, HTF BEAR), **`INFY`** (₹1,093.30, ADX 17.7 -DI, HTF NEUT), **`TRENT`** (₹3,211.00, ADX 22.8 +DI, HTF BULL), **`ULTRACEMCO`** (₹11,823.00, ADX 21.4 -DI, HTF BULL)

## Near-Oversold `RSI < 38` Watch (6 stocks)

**`RELIANCE`** (RSI 30.8, ₹1,230.40), **`POLYCAB`** (RSI 35.3, ₹7,100.00), **`SHRIRAMFIN`** (RSI 35.8, ₹862.00), **`TATASTEEL`** (RSI 36.0, ₹158.56), **`BRITANNIA`** (RSI 36.6, ₹4,640.00), **`SBILIFE`** (RSI 37.6, ₹1,734.50)

- *Excluded stale/short-history:* stale=`['TATAMOTORS']`, post-split short=`['TECHM']`.
- *Paper-trading research only — not financial advice.*
