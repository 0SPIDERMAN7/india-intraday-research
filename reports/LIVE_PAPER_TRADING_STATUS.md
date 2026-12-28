# Live / Near-Real-Time NSE Paper Trading & Self-Learning Status

- **Updated (UTC):** `2026-12-28T12:54:35.855261+00:00` | **Latest 5m Bar:** `2026-12-28 15:25 IST`
- **Data Provider:** `yahoo_v8_delayed_unofficial` | **Warnings:** `['UPSTOX_TOKEN_MISSING', 'UNOFFICIAL_DELAYED_FEED_WARNING']`
- **Active PAPER Champion:** **`C0_NO_TRADE`** *(paper-only — zero live order endpoints)*
- **Main Paper Equity:** `₹1,000,000.00` | **Net P&L:** `₹+0.00` | **Trades:** `0` (`0.0%` WR) | **Drawdown:** `0.00%` | **Costs:** `₹0.00`
- **Risk Controls:** `0.5%`/trade, `2%` daily loss halt, `10%` DD kill switch, max `5` pos, `20%`/symbol, `40%`/sector, `15:15 IST` square-off, IOC `10%` bar volume
- **Kill Switch / Daily Halt:** `OK`

## 1. Live Forward Shadow Books (All 4 Strategies Running Side-by-Side)

| Strategy | Role | MTM Equity | Net P&L (INR) | Trades | Win Rate | Costs (INR) | Sharpe | DD | Open |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `C0_NO_TRADE` | **CHAMPION** | ₹1,000,000.00 | ₹+0.00 | 0 | 0.0% | ₹0.00 | +0.000 | 0.00% | 0 |
| `C1_ORB_TREND` | Shadow | ₹983,474.40 | ₹-16,525.60 | 51 | 35.3% | ₹11,569.23 | -58.118 | 1.65% | 0 |
| `C2_VWAP_MEAN_REV` | Shadow | ₹995,830.51 | ₹-4,169.49 | 24 | 45.8% | ₹5,643.07 | -8.391 | 0.42% | 0 |
| `C3_ONLINE_LOGISTIC` | Shadow | ₹1,000,000.00 | ₹+0.00 | 0 | 0.0% | ₹0.00 | +0.000 | 0.00% | 0 |

## 2. Latest Purged Walk-Forward Self-Learning Cycle

- **Model:** `lin_dual_20261228_1756` | **SHA256:** `5f5e0c66d0a0070f…` | **Symbols:** `15`
- **Split:** Dev `2026-09-29..2026-12-01 (42d)` (`42057` samples) → **1-day purge** → OOS `2026-12-03..2026-12-28 (17d)` (`17515` samples)
- **Calibration & Drift:** OOS Brier `0.2496` *(coinflip = 0.2500)* | ECE `0.0064` | Pred PSI `0.0199` | Conformal `q_abs` `34.0 bps` | Est RT cost `11.91 bps`
- **Self-Update Decision:** Kept Champion `C0_NO_TRADE` (no challenger cleared strict cost-adjusted OOS gates).

| Strategy (Unseen OOS 60d Replay) | OOS Trades | WR | OOS Net (INR) | Costs (INR) | OOS Sharpe | DD | Failure/Outcome Breakdown |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `C0_NO_TRADE` | 0 | 0.0% | ₹+0.00 | ₹0.00 | +0.000 | 0.00% | — |
| `C1_ORB_TREND` | 410 | 37.3% | ₹-99,318.38 | ₹93,380.11 | -18.609 | 10.08% | CHOP_BREAKOUT:83, COST_ERODED_WIN:4, GAP_STOP:5, SQUARE_OFF_LOSS:7, WIN_SQUARE_OFF:9, WIN_TARGET:42 |
| `C2_VWAP_MEAN_REV` | 141 | 36.9% | ₹-31,840.75 | ₹33,638.56 | -11.440 | 3.24% | COST_ERODED_WIN:5, GAP_STOP:7, SQUARE_OFF_LOSS:10, TREND_AGAINST_MR:67, WIN_SQUARE_OFF:12, WIN_TARGET:40 |
| `C3_ONLINE_LOGISTIC` | 0 | 0.0% | ₹+0.00 | ₹0.00 | +0.000 | 0.00% | — |

## 3. Open Main Paper Positions

*(None — flat / protecting capital)*

## 4. Recent Closed Main Paper Trades

*(None yet — main book starts live when Champion is active or shadow books accumulate signals)*

## Honest Caveats
- **No guaranteed profit:** Markets have irreducible uncertainty; if no strategy clears statutory intraday costs out-of-sample, `C0_NO_TRADE` stays active while `C1..C3` keep shadow-trading in real time.
- **Feed transparency:** Free keyless mode uses Yahoo Finance v8 `.NS` 5m bars (`UNOFFICIAL_DELAYED_FEED_WARNING`, personal non-commercial research only, no L2 order book). Adding a free `₹0` `UPSTOX_ACCESS_TOKEN` secret automatically switches to official Upstox v3 REST candles.
- **Paper-only:** Strictly zero live order endpoints; never weakens risk limits or statutory costs.
