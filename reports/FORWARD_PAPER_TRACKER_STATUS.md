# Automated EOD Forward Paper-Tracker Status

- **Updated At (UTC):** `2026-12-30T22:00:38.568908+00:00` | **Run Date (`as_of`):** `2026-12-30`
- **Latest Bhavcopy Loaded:** `2026-12-30`
- **Source:** Official `nsearchives.nseindia.com` CM-UDiFF Bhavcopy (`is_synthetic=False`, **paper trading only — NOT financial advice**)
- **Rules:** Re-anchors `2.0× ATR` SL, `2.0× ATR` T1, `3.0× ATR` T2 to actual **Dec 28 open** (`0.5%` = `₹5,000` risk-parity sizing, capped at `₹2L`); pessimistic stop-before-target; fixed 10-trading-day exit; exact NSE delivery RT cost (`0.1%` STT both legs, `0.015%` stamp buy, `₹15.93` DP sell, `3 bps` half-spread + `1 bp` slip/leg).
- **Triggered-Only Paper Net P&L (`ADANIENT` + `RELIANCE`):** **`INR -2,732.18`** *(incl. `POLYCAB` watch: `INR -7,775.37`)*

| Symbol | Rule (`Dec 24`) | Status | Entry (`Date @ Open`) | SL (`2×ATR`) | T1 (`2×ATR`) | T2 (`3×ATR`) | Last / Exit | Qty | Gross (INR) | Est. Cost | Net / MTM (INR) | T1/T2 Hit |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: | :--- |
| **`ADANIENT`** | **TRIGGER** (`RSI 22.5`) | OPEN (Day 3/10) | 2026-12-28 @ ₹2,290.70 | ₹2,155.94 | ₹2,425.46 | ₹2,492.84 | 2026-12-30 @ ₹2,256.50 | 37 | -1,265.40 | 272.30 | **-1,537.70** | T1:N / T2:N |
| **`RELIANCE`** | **TRIGGER** (`RSI 30.0`) | OPEN (Day 3/10) | 2026-12-28 @ ₹1,228.00 | ₹1,181.32 | ₹1,274.68 | ₹1,298.02 | 2026-12-30 @ ₹1,220.70 | 107 | -781.10 | 413.38 | **-1,194.48** | T1:N / T2:N |
| **`POLYCAB`** | WATCH (`RSI 32.5`) | CLOSED (STOP_2X_ATR) | 2026-12-28 @ ₹7,085.00 | ₹6,771.28 | ₹7,398.72 | ₹7,555.58 | 2026-12-30 @ ₹6,771.28 | 15 | -4,705.80 | 337.39 | **-5,043.19** | T1:N / T2:N |

## Honest Caveats
- Paper-trading research tracker only — never guarantees profit and contains zero live order endpoints.
- `ADANIENT` carries elevated Dec 21 block-deal overhang (`>₹11,000 cr`); `POLYCAB` is outside the 41-stock `NIFTY 50` backtest and did **not** trigger `RSI(14) < 30`.
- Historical holdout win rate for the frozen `10d_DELIV_rsi_lt30_long` rule was `56.0%` (`DSR = 0.0200`, `UNIVERSE_SURVIVORSHIP_WARNING`).
