# Automated EOD Forward Paper-Tracker Status

- **Updated At (UTC):** `2026-12-29T21:10:50.238554+00:00` | **Run Date (`as_of`):** `2026-12-29`
- **Latest Bhavcopy Loaded:** `2026-12-29`
- **Source:** Official `nsearchives.nseindia.com` CM-UDiFF Bhavcopy (`is_synthetic=False`, **paper trading only — NOT financial advice**)
- **Rules:** Re-anchors `2.0× ATR` SL, `2.0× ATR` T1, `3.0× ATR` T2 to actual **Dec 28 open** (`0.5%` = `₹5,000` risk-parity sizing, capped at `₹2L`); pessimistic stop-before-target; fixed 10-trading-day exit; exact NSE delivery RT cost (`0.1%` STT both legs, `0.015%` stamp buy, `₹15.93` DP sell, `3 bps` half-spread + `1 bp` slip/leg).
- **Triggered-Only Paper Net P&L (`ADANIENT` + `RELIANCE`):** **`INR -2,718.58`** *(incl. `POLYCAB` watch: `INR -2,643.47`)*

| Symbol | Rule (`Dec 24`) | Status | Entry (`Date @ Open`) | SL (`2×ATR`) | T1 (`2×ATR`) | T2 (`3×ATR`) | Last / Exit | Qty | Gross (INR) | Est. Cost | Net / MTM (INR) | T1/T2 Hit |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: | :--- |
| **`ADANIENT`** | **TRIGGER** (`RSI 22.5`) | OPEN (Day 2/10) | 2026-12-28 @ ₹2,290.70 | ₹2,155.94 | ₹2,425.46 | ₹2,492.84 | 2026-12-29 @ ₹2,256.00 | 37 | -1,283.90 | 272.30 | **-1,556.20** | T1:N / T2:N |
| **`RELIANCE`** | **TRIGGER** (`RSI 30.0`) | OPEN (Day 2/10) | 2026-12-28 @ ₹1,228.00 | ₹1,181.32 | ₹1,274.68 | ₹1,298.02 | 2026-12-29 @ ₹1,221.00 | 107 | -749.00 | 413.38 | **-1,162.38** | T1:N / T2:N |
| **`POLYCAB`** | WATCH (`RSI 32.5`) | OPEN (Day 2/10) | 2026-12-28 @ ₹7,085.00 | ₹6,771.28 | ₹7,398.72 | ₹7,555.58 | 2026-12-29 @ ₹7,112.50 | 15 | +412.50 | 337.39 | **+75.11** | T1:N / T2:N |

## Honest Caveats
- Paper-trading research tracker only — never guarantees profit and contains zero live order endpoints.
- `ADANIENT` carries elevated Dec 21 block-deal overhang (`>₹11,000 cr`); `POLYCAB` is outside the 41-stock `NIFTY 50` backtest and did **not** trigger `RSI(14) < 30`.
- Historical holdout win rate for the frozen `10d_DELIV_rsi_lt30_long` rule was `56.0%` (`DSR = 0.0200`, `UNIVERSE_SURVIVORSHIP_WARNING`).
