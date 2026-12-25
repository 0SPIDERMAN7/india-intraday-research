# Automated EOD Forward Paper-Tracker Status

- **Updated At (UTC):** `2026-12-25T19:47:23.707661+00:00` | **Run Date (`as_of`):** `2026-12-25`
- **Latest Bhavcopy Loaded:** `None yet (awaiting Mon 2026-12-28 open)`
- **Source:** Official `nsearchives.nseindia.com` CM-UDiFF Bhavcopy (`is_synthetic=False`, **paper trading only — NOT financial advice**)
- **Rules:** Re-anchors `2.0× ATR` SL, `2.0× ATR` T1, `3.0× ATR` T2 to actual **Dec 28 open** (`0.5%` = `₹5,000` risk-parity sizing, capped at `₹2L`); pessimistic stop-before-target; fixed 10-trading-day exit; exact NSE delivery RT cost (`0.1%` STT both legs, `0.015%` stamp buy, `₹15.93` DP sell, `3 bps` half-spread + `1 bp` slip/leg).
- **Triggered-Only Paper Net P&L (`ADANIENT` + `RELIANCE`):** **`INR +0.00`** *(incl. `POLYCAB` watch: `INR +0.00`)*

| Symbol | Rule (`Dec 24`) | Status | Entry (`Date @ Open`) | SL (`2×ATR`) | T1 (`2×ATR`) | T2 (`3×ATR`) | Last / Exit | Qty | Gross (INR) | Est. Cost | Net / MTM (INR) | T1/T2 Hit |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: | :--- |
| **`ADANIENT`** | **TRIGGER** (`RSI 22.5`) | PENDING_ENTRY | pending (ref ₹2,286.80) | ₹2,152.04 | ₹2,421.56 | ₹2,488.94 | 2026-12-24 @ ₹2,286.80 | 37 | +0.00 | 0.00 | **+0.00** | T1:N / T2:N |
| **`RELIANCE`** | **TRIGGER** (`RSI 30.0`) | PENDING_ENTRY | pending (ref ₹1,228.80) | ₹1,182.12 | ₹1,275.48 | ₹1,298.82 | 2026-12-24 @ ₹1,228.80 | 107 | +0.00 | 0.00 | **+0.00** | T1:N / T2:N |
| **`POLYCAB`** | WATCH (`RSI 32.5`) | PENDING_ENTRY | pending (ref ₹7,085.00) | ₹6,771.28 | ₹7,398.72 | ₹7,555.58 | 2026-12-24 @ ₹7,085.00 | 15 | +0.00 | 0.00 | **+0.00** | T1:N / T2:N |

## Honest Caveats
- Paper-trading research tracker only — never guarantees profit and contains zero live order endpoints.
- `ADANIENT` carries elevated Dec 21 block-deal overhang (`>₹11,000 cr`); `POLYCAB` is outside the 41-stock `NIFTY 50` backtest and did **not** trigger `RSI(14) < 30`.
- Historical holdout win rate for the frozen `10d_DELIV_rsi_lt30_long` rule was `56.0%` (`DSR = 0.0200`, `UNIVERSE_SURVIVORSHIP_WARNING`).
