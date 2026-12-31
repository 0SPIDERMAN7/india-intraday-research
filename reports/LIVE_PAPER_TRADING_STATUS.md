# Live / Near-Real-Time NSE Paper Trading & Self-Learning Status

- **Updated (UTC):** `2026-12-31T17:50:37.807333+00:00` | **Latest 5m Bar:** `2026-12-31 15:25 IST`
- **Data Provider:** `yahoo_v8_delayed_unofficial` | **Warnings:** `['UPSTOX_TOKEN_MISSING', 'UNOFFICIAL_DELAYED_FEED_WARNING']`
- **Active PAPER Champion:** **`C0_NO_TRADE`** *(paper-only — zero live order endpoints)*
- **Main Paper Equity:** `₹1,000,000.00` | **Net P&L:** `₹+0.00` | **Trades:** `0` (`0.0%` WR) | **Drawdown:** `0.00%` | **Costs:** `₹0.00`
- **Risk Controls:** `0.5%`/trade, `2%` daily loss halt, `10%` DD kill switch, max `5` pos, `20%`/symbol, `40%`/sector, `15:15 IST` square-off, IOC `10%` bar volume
- **Kill Switch / Daily Halt:** `OK`

## 1. Live Forward Shadow Books (All 4 Strategies Running Side-by-Side)

| Strategy | Role | MTM Equity | Net P&L (INR) | Trades | Win Rate | Costs (INR) | Sharpe | DD | Open |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `C0_NO_TRADE` | **CHAMPION** | ₹1,000,000.00 | ₹+0.00 | 0 | 0.0% | ₹0.00 | +0.000 | 0.00% | 0 |
| `C1_ORB_TREND` | Shadow | ₹968,217.14 | ₹-31,782.86 | 136 | 41.2% | ₹30,490.74 | -30.684 | 3.18% | 0 |
| `C2_VWAP_MEAN_REV` | Shadow | ₹989,494.42 | ₹-10,505.58 | 50 | 38.0% | ₹11,536.84 | -13.761 | 1.05% | 0 |
| `C3_ONLINE_LOGISTIC` | Shadow | ₹1,000,000.00 | ₹+0.00 | 0 | 0.0% | ₹0.00 | +0.000 | 0.00% | 0 |

## 2. Latest Purged Walk-Forward Self-Learning Cycle

- **Model:** `lin_dual_20261231_1704` | **SHA256:** `89bf93530c76aab5…` | **Symbols:** `15`
- **Split:** Dev `2026-10-05..2026-12-04 (42d)` (`42079` samples) → **1-day purge** → OOS `2026-12-08..2026-12-31 (17d)` (`17566` samples)
- **Calibration & Drift:** OOS Brier `0.2497` *(coinflip = 0.2500)* | ECE `0.0304` | Pred PSI `0.1323` | Conformal `q_abs` `34.3 bps` | Est RT cost `11.91 bps`
- **Self-Update Decision:** Kept Champion `C0_NO_TRADE` (no challenger cleared strict cost-adjusted OOS gates).

| Strategy (Unseen OOS 60d Replay) | OOS Trades | WR | OOS Net (INR) | Costs (INR) | OOS Sharpe | DD | Failure/Outcome Breakdown |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `C0_NO_TRADE` | 0 | 0.0% | ₹+0.00 | ₹0.00 | +0.000 | 0.00% | — |
| `C1_ORB_TREND` | 446 | 39.5% | ₹-94,226.30 | ₹101,220.19 | -19.550 | 9.78% | CHOP_BREAKOUT:84, COST_ERODED_WIN:1, GAP_STOP:1, SQUARE_OFF_LOSS:7, WIN_SQUARE_OFF:9, WIN_TARGET:48 |
| `C2_VWAP_MEAN_REV` | 141 | 35.5% | ₹-33,307.98 | ₹33,751.26 | -11.846 | 3.34% | COST_ERODED_WIN:7, GAP_STOP:6, SQUARE_OFF_LOSS:9, TREND_AGAINST_MR:69, WIN_SQUARE_OFF:11, WIN_TARGET:39 |
| `C3_ONLINE_LOGISTIC` | 0 | 0.0% | ₹+0.00 | ₹0.00 | +0.000 | 0.00% | — |

## 3. Open Main Paper Positions

*(None — flat / protecting capital)*

## 4. Recent Closed Main Paper Trades

*(None yet — main book starts live when Champion is active or shadow books accumulate signals)*

## Honest Caveats
- **No guaranteed profit:** Markets have irreducible uncertainty; if no strategy clears statutory intraday costs out-of-sample, `C0_NO_TRADE` stays active while `C1..C3` keep shadow-trading in real time.
- **Feed transparency:** Free keyless mode uses Yahoo Finance v8 `.NS` 5m bars (`UNOFFICIAL_DELAYED_FEED_WARNING`, personal non-commercial research only, no L2 order book). Adding a free `₹0` `UPSTOX_ACCESS_TOKEN` secret automatically switches to official Upstox v3 REST candles.
- **Paper-only:** Strictly zero live order endpoints; never weakens risk limits or statutory costs.
