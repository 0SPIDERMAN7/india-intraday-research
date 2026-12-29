# Live / Near-Real-Time NSE Paper Trading & Self-Learning Status

- **Updated (UTC):** `2026-12-29T17:53:42.004778+00:00` | **Latest 5m Bar:** `2026-12-29 15:25 IST`
- **Data Provider:** `yahoo_v8_delayed_unofficial` | **Warnings:** `['UPSTOX_TOKEN_MISSING', 'UNOFFICIAL_DELAYED_FEED_WARNING']`
- **Active PAPER Champion:** **`C0_NO_TRADE`** *(paper-only — zero live order endpoints)*
- **Main Paper Equity:** `₹1,000,000.00` | **Net P&L:** `₹+0.00` | **Trades:** `0` (`0.0%` WR) | **Drawdown:** `0.00%` | **Costs:** `₹0.00`
- **Risk Controls:** `0.5%`/trade, `2%` daily loss halt, `10%` DD kill switch, max `5` pos, `20%`/symbol, `40%`/sector, `15:15 IST` square-off, IOC `10%` bar volume
- **Kill Switch / Daily Halt:** `OK`

## 1. Live Forward Shadow Books (All 4 Strategies Running Side-by-Side)

| Strategy | Role | MTM Equity | Net P&L (INR) | Trades | Win Rate | Costs (INR) | Sharpe | DD | Open |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `C0_NO_TRADE` | **CHAMPION** | ₹1,000,000.00 | ₹+0.00 | 0 | 0.0% | ₹0.00 | +0.000 | 0.00% | 0 |
| `C1_ORB_TREND` | Shadow | ₹978,874.29 | ₹-21,125.71 | 81 | 42.0% | ₹18,351.41 | -42.195 | 2.11% | 0 |
| `C2_VWAP_MEAN_REV` | Shadow | ₹995,827.96 | ₹-4,172.04 | 31 | 48.4% | ₹7,364.63 | -7.270 | 0.42% | 0 |
| `C3_ONLINE_LOGISTIC` | Shadow | ₹1,000,000.00 | ₹+0.00 | 0 | 0.0% | ₹0.00 | +0.000 | 0.00% | 0 |

## 2. Latest Purged Walk-Forward Self-Learning Cycle

- **Model:** `lin_dual_20261229_1708` | **SHA256:** `15655bbc0022914d…` | **Symbols:** `15`
- **Split:** Dev `2026-09-30..2026-12-02 (42d)` (`42066` samples) → **1-day purge** → OOS `2026-12-04..2026-12-29 (17d)` (`17545` samples)
- **Calibration & Drift:** OOS Brier `0.2496` *(coinflip = 0.2500)* | ECE `0.0148` | Pred PSI `0.0636` | Conformal `q_abs` `33.4 bps` | Est RT cost `11.91 bps`
- **Self-Update Decision:** Kept Champion `C0_NO_TRADE` (no challenger cleared strict cost-adjusted OOS gates).

| Strategy (Unseen OOS 60d Replay) | OOS Trades | WR | OOS Net (INR) | Costs (INR) | OOS Sharpe | DD | Failure/Outcome Breakdown |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `C0_NO_TRADE` | 0 | 0.0% | ₹+0.00 | ₹0.00 | +0.000 | 0.00% | — |
| `C1_ORB_TREND` | 396 | 37.1% | ₹-101,149.48 | ₹91,115.57 | -19.542 | 10.11% | CHOP_BREAKOUT:86, COST_ERODED_WIN:3, GAP_STOP:3, SQUARE_OFF_LOSS:8, WIN_SQUARE_OFF:10, WIN_TARGET:40 |
| `C2_VWAP_MEAN_REV` | 139 | 38.1% | ₹-29,285.06 | ₹33,135.40 | -10.586 | 3.08% | COST_ERODED_WIN:5, GAP_STOP:6, SQUARE_OFF_LOSS:10, TREND_AGAINST_MR:65, WIN_SQUARE_OFF:12, WIN_TARGET:41 |
| `C3_ONLINE_LOGISTIC` | 0 | 0.0% | ₹+0.00 | ₹0.00 | +0.000 | 0.00% | — |

## 3. Open Main Paper Positions

*(None — flat / protecting capital)*

## 4. Recent Closed Main Paper Trades

*(None yet — main book starts live when Champion is active or shadow books accumulate signals)*

## Honest Caveats
- **No guaranteed profit:** Markets have irreducible uncertainty; if no strategy clears statutory intraday costs out-of-sample, `C0_NO_TRADE` stays active while `C1..C3` keep shadow-trading in real time.
- **Feed transparency:** Free keyless mode uses Yahoo Finance v8 `.NS` 5m bars (`UNOFFICIAL_DELAYED_FEED_WARNING`, personal non-commercial research only, no L2 order book). Adding a free `₹0` `UPSTOX_ACCESS_TOKEN` secret automatically switches to official Upstox v3 REST candles.
- **Paper-only:** Strictly zero live order endpoints; never weakens risk limits or statutory costs.
