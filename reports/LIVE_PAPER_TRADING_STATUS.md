# Live / Near-Real-Time NSE Paper Trading & Self-Learning Status

- **Updated (UTC):** `2026-12-24T14:22:58.973172+00:00` | **Latest 5m Bar:** `2026-12-24 15:25 IST`
- **Data Provider:** `yahoo_v8_delayed_unofficial` | **Warnings:** `['UPSTOX_TOKEN_MISSING', 'UNOFFICIAL_DELAYED_FEED_WARNING']`
- **Active PAPER Champion:** **`C0_NO_TRADE`** *(paper-only — zero live order endpoints)*
- **Main Paper Equity:** `₹1,000,000.00` | **Net P&L:** `₹+0.00` | **Trades:** `0` (`0.0%` WR) | **Drawdown:** `0.00%` | **Costs:** `₹0.00`
- **Risk Controls:** `0.5%`/trade, `2%` daily loss halt, `10%` DD kill switch, max `5` pos, `20%`/symbol, `40%`/sector, `15:15 IST` square-off, IOC `10%` bar volume
- **Kill Switch / Daily Halt:** `OK`

## 1. Live Forward Shadow Books (All 4 Strategies Running Side-by-Side)

| Strategy | Role | MTM Equity | Net P&L (INR) | Trades | Win Rate | Costs (INR) | Sharpe | DD | Open |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `C0_NO_TRADE` | **CHAMPION** | ₹1,000,000.00 | ₹+0.00 | 0 | 0.0% | ₹0.00 | +0.000 | 0.00% | 0 |
| `C1_ORB_TREND` | Shadow | ₹993,333.07 | ₹-6,666.93 | 26 | 42.3% | ₹6,184.31 | +0.000 | 0.67% | 0 |
| `C2_VWAP_MEAN_REV` | Shadow | ₹995,126.52 | ₹-4,873.48 | 13 | 38.5% | ₹3,179.64 | +0.000 | 0.49% | 0 |
| `C3_ONLINE_LOGISTIC` | Shadow | ₹1,000,000.00 | ₹+0.00 | 0 | 0.0% | ₹0.00 | +0.000 | 0.00% | 0 |

## 2. Latest Purged Walk-Forward Self-Learning Cycle

- **Model:** `lin_dual_20261224_1952` | **SHA256:** `cf11159ba76389c4…` | **Symbols:** `15`
- **Split:** Dev `2026-09-28..2026-11-30 (42d)` (`42036` samples) → **1-day purge** → OOS `2026-12-02..2026-12-24 (17d)` (`17493` samples)
- **Calibration & Drift:** OOS Brier `0.2494` *(coinflip = 0.2500)* | ECE `0.0176` | Pred PSI `0.0834` | Conformal `q_abs` `34.5 bps` | Est RT cost `11.91 bps`
- **Self-Update Decision:** Kept Champion `C0_NO_TRADE` (no challenger cleared strict cost-adjusted OOS gates).

| Strategy (Unseen OOS 60d Replay) | OOS Trades | WR | OOS Net (INR) | Costs (INR) | OOS Sharpe | DD | Failure/Outcome Breakdown |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `C0_NO_TRADE` | 0 | 0.0% | ₹+0.00 | ₹0.00 | +0.000 | 0.00% | — |
| `C1_ORB_TREND` | 419 | 37.2% | ₹-97,333.33 | ₹97,049.52 | -18.316 | 10.06% | CHOP_BREAKOUT:82, COST_ERODED_WIN:5, GAP_STOP:4, SQUARE_OFF_LOSS:8, WIN_SQUARE_OFF:8, WIN_TARGET:43 |
| `C2_VWAP_MEAN_REV` | 138 | 34.8% | ₹-34,800.32 | ₹33,277.36 | -12.943 | 3.57% | COST_ERODED_WIN:6, GAP_STOP:8, SQUARE_OFF_LOSS:8, TREND_AGAINST_MR:68, WIN_SQUARE_OFF:11, WIN_TARGET:37 |
| `C3_ONLINE_LOGISTIC` | 0 | 0.0% | ₹+0.00 | ₹0.00 | +0.000 | 0.00% | — |

## 3. Open Main Paper Positions

*(None — flat / protecting capital)*

## 4. Recent Closed Main Paper Trades

*(None yet — main book starts live when Champion is active or shadow books accumulate signals)*

## Honest Caveats
- **No guaranteed profit:** Markets have irreducible uncertainty; if no strategy clears statutory intraday costs out-of-sample, `C0_NO_TRADE` stays active while `C1..C3` keep shadow-trading in real time.
- **Feed transparency:** Free keyless mode uses Yahoo Finance v8 `.NS` 5m bars (`UNOFFICIAL_DELAYED_FEED_WARNING`, personal non-commercial research only, no L2 order book). Adding a free `₹0` `UPSTOX_ACCESS_TOKEN` secret automatically switches to official Upstox v3 REST candles.
- **Paper-only:** Strictly zero live order endpoints; never weakens risk limits or statutory costs.
