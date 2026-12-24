"""Cloud-ready, stdlib-only NSE CM-UDiFF Bhavcopy EOD forward paper-tracker scorer.

Designed to run in GitHub Actions (when the user's PC is powered off) at ~19:45 IST
Mon-Fri, tracking paper positions anchored from configs/paper_tracker_2026_12_28.json.
Paper-trading & research ONLY — contains zero broker or live-order code.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import time as pytime
import urllib.error
import urllib.request
import zipfile
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

BHAV_URL = "https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_{ymd}_F_0000.csv.zip"
DEFAULT_CONFIG = Path("configs/paper_tracker_2026_12_28.json")
DEFAULT_STATE = Path("reports/paper_tracker_state.json")
DEFAULT_REPORT = Path("reports/FORWARD_PAPER_TRACKER_STATUS.md")

RISK_BUDGET_INR = 5_000.0  # 0.5% of INR 1,000,000 paper capital
MAX_NOTIONAL_INR = 200_000.0
HOLD_TRADING_DAYS = 10


def delivery_rt_cost_inr(notional: float, half_spread_bps: float = 3.0, slip_bps: float = 1.0) -> float:
    """Official NSE CM equity delivery round-trip cost (discount broker ₹0 brok baseline)."""
    stt = 0.001 * notional * 2.0  # 0.1% both buy & sell
    nse_ipft = (0.000030699 + 0.00000001) * notional * 2.0
    sebi = 0.000001 * notional * 2.0
    stamp = 0.00015 * notional  # 0.015% buy only
    dp_charge = 15.93  # sell side DP incl. GST
    gst = 0.18 * (nse_ipft + sebi)
    spread_slip = ((half_spread_bps + slip_bps) * 2.0 / 10_000.0) * notional
    return stt + nse_ipft + sebi + stamp + dp_charge + gst + spread_slip


def fetch_bhavcopy_symbols(trade_day: date, symbols: set[str], timeout: float = 20.0) -> dict[str, dict[str, float]] | None:
    """Download official NSE CM-UDiFF Bhavcopy zip; return None on 404/holiday."""
    url = BHAV_URL.format(ymd=trade_day.strftime("%Y%m%d"))
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
            "Referer": "https://www.nseindia.com/all-reports",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                return None
            raw = resp.read()
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise
    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        csv_names = [n for n in zf.namelist() if n.lower().endswith(".csv")]
        if not csv_names:
            return None
        csv_text = zf.read(csv_names[0]).decode("utf-8", errors="replace")

    out: dict[str, dict[str, float]] = {}
    reader = csv.DictReader(io.StringIO(csv_text))
    for row in reader:
        sym = (row.get("TckrSymb") or row.get("SYMBOL") or "").strip().upper()
        series = (row.get("SctySrs") or row.get("SERIES") or "EQ").strip().upper()
        if sym not in symbols or series != "EQ":
            continue
        o_px = float(row.get("OpnPric") or row.get("OPEN") or 0.0)
        h_px = float(row.get("HghPric") or row.get("HIGH") or 0.0)
        l_px = float(row.get("LwPric") or row.get("LOW") or 0.0)
        c_px = float(row.get("ClsPric") or row.get("CLOSE") or 0.0)
        vol = float(row.get("TtlTradgVol") or row.get("TOTTRDQTY") or 0.0)
        if min(o_px, h_px, l_px, c_px) <= 0.0:
            continue
        out[sym] = {"open": o_px, "high": h_px, "low": l_px, "close": c_px, "volume": vol}
    return out if out else None


def score_position(pos_cfg: dict[str, Any], bars_by_date: dict[str, dict[str, dict[str, float]]]) -> dict[str, Any]:
    """Re-anchor levels on actual simulated entry open and track day-by-day pessimistically."""
    sym = str(pos_cfg["symbol"]).upper()
    entry_start = date.fromisoformat(str(pos_cfg["simulated_entry_date"]))
    atr_14 = float(pos_cfg["atr_14"])
    ref_close = float(pos_cfg["close"])

    eligible_dates = sorted(
        d_str for d_str, sym_map in bars_by_date.items() if date.fromisoformat(d_str) >= entry_start and sym in sym_map
    )

    if not eligible_dates:
        return {
            "symbol": sym,
            "rule_triggered_rsi_lt30": bool(pos_cfg.get("rule_triggered_rsi_lt30", False)),
            "rsi_14_dec24": pos_cfg["rsi_14"],
            "atr_14_dec24": atr_14,
            "ref_close_dec24": ref_close,
            "status": "PENDING_ENTRY",
            "entry_date": None,
            "entry_open": None,
            "sl_2x_atr": round(ref_close - 2.0 * atr_14, 2),
            "t1_2x_atr": round(ref_close + 2.0 * atr_14, 2),
            "t2_3x_atr": round(ref_close + 3.0 * atr_14, 2),
            "qty": min(max(1, int(RISK_BUDGET_INR // (2.0 * atr_14))), max(1, int(MAX_NOTIONAL_INR // ref_close))),
            "days_held": 0,
            "last_date": str(pos_cfg["as_of_date"]),
            "last_close": ref_close,
            "exit_date": None,
            "exit_price": None,
            "exit_reason": None,
            "t1_hit_intraday": False,
            "t2_hit_intraday": False,
            "gross_pnl_inr": 0.0,
            "est_rt_cost_inr": 0.0,
            "net_pnl_inr": 0.0,
        }

    entry_date = eligible_dates[0]
    entry_open = bars_by_date[entry_date][sym]["open"]
    # Re-anchor 2.0x ATR stop & 2.0x/3.0x ATR targets to ACTUAL entry_open (avoids gap inversion!)
    sl_px = round(entry_open - 2.0 * atr_14, 2)
    t1_px = round(entry_open + 2.0 * atr_14, 2)
    t2_px = round(entry_open + 3.0 * atr_14, 2)
    qty = min(max(1, int(RISK_BUDGET_INR // (2.0 * atr_14))), max(1, int(MAX_NOTIONAL_INR // entry_open)))
    notional = qty * entry_open
    rt_cost = delivery_rt_cost_inr(notional)

    exit_date: str | None = None
    exit_px: float | None = None
    exit_reason: str | None = None
    t1_hit = False
    t2_hit = False
    days_held = 0
    last_date = entry_date
    last_close = entry_open

    for d_str in eligible_dates:
        bar = bars_by_date[d_str][sym]
        days_held += 1
        last_date = d_str
        last_close = bar["close"]

        # Pessimistic stop check FIRST (gap-stop at open, then intraday low)
        if bar["open"] <= sl_px:
            exit_date, exit_px, exit_reason = d_str, bar["open"], "GAP_STOP_2X_ATR"
            break
        if bar["low"] <= sl_px:
            exit_date, exit_px, exit_reason = d_str, sl_px, "STOP_2X_ATR"
            break
        if bar["high"] >= t1_px:
            t1_hit = True
        if bar["high"] >= t2_px:
            t2_hit = True
        if days_held >= HOLD_TRADING_DAYS:
            exit_date, exit_px, exit_reason = d_str, bar["close"], "TIME_EXIT_10D"
            break

    mark_px = exit_px if exit_px is not None else last_close
    gross_pnl = (mark_px - entry_open) * qty
    net_pnl = gross_pnl - rt_cost
    status = f"CLOSED ({exit_reason})" if exit_date is not None else f"OPEN (Day {days_held}/{HOLD_TRADING_DAYS})"

    return {
        "symbol": sym,
        "rule_triggered_rsi_lt30": bool(pos_cfg.get("rule_triggered_rsi_lt30", False)),
        "rsi_14_dec24": pos_cfg["rsi_14"],
        "atr_14_dec24": atr_14,
        "ref_close_dec24": ref_close,
        "status": status,
        "entry_date": entry_date,
        "entry_open": round(entry_open, 2),
        "sl_2x_atr": sl_px,
        "t1_2x_atr": t1_px,
        "t2_3x_atr": t2_px,
        "qty": qty,
        "days_held": days_held,
        "last_date": last_date,
        "last_close": round(last_close, 2),
        "exit_date": exit_date,
        "exit_price": round(exit_px, 2) if exit_px is not None else None,
        "exit_reason": exit_reason,
        "t1_hit_intraday": t1_hit,
        "t2_hit_intraday": t2_hit,
        "gross_pnl_inr": round(gross_pnl, 2),
        "est_rt_cost_inr": round(rt_cost, 2),
        "net_pnl_inr": round(net_pnl, 2),
    }


def render_markdown(scored: list[dict[str, Any]], as_of: date, fetch_errors: list[str], latest_bhav: str | None) -> str:
    now_iso = datetime.now(UTC).isoformat()
    trig_rows = [r for r in scored if r["rule_triggered_rsi_lt30"]]
    tot_net_trig = sum(r["net_pnl_inr"] for r in trig_rows)
    tot_net_all = sum(r["net_pnl_inr"] for r in scored)

    lines = [
        "# Automated EOD Forward Paper-Tracker Status",
        "",
        f"- **Updated At (UTC):** `{now_iso}` | **Run Date (`as_of`):** `{as_of}`",
        f"- **Latest Bhavcopy Loaded:** `{latest_bhav or 'None yet (awaiting Mon 2026-12-28 open)'}`",
        "- **Source:** Official `nsearchives.nseindia.com` CM-UDiFF Bhavcopy (`is_synthetic=False`, **paper trading only — NOT financial advice**)",
        "- **Rules:** Re-anchors `2.0× ATR` SL, `2.0× ATR` T1, `3.0× ATR` T2 to actual **Dec 28 open** (`0.5%` = `₹5,000` risk-parity sizing, capped at `₹2L`); pessimistic stop-before-target; fixed 10-trading-day exit; exact NSE delivery RT cost (`0.1%` STT both legs, `0.015%` stamp buy, `₹15.93` DP sell, `3 bps` half-spread + `1 bp` slip/leg).",
        f"- **Triggered-Only Paper Net P&L (`ADANIENT` + `RELIANCE`):** **`INR {tot_net_trig:+,.2f}`** *(incl. `POLYCAB` watch: `INR {tot_net_all:+,.2f}`)*",
        "",
        "| Symbol | Rule (`Dec 24`) | Status | Entry (`Date @ Open`) | SL (`2×ATR`) | T1 (`2×ATR`) | T2 (`3×ATR`) | Last / Exit | Qty | Gross (INR) | Est. Cost | Net / MTM (INR) | T1/T2 Hit |",
        "| :--- | :--- | :--- | :--- | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: | :--- |",
    ]
    for r in scored:
        tag = "**TRIGGER**" if r["rule_triggered_rsi_lt30"] else "WATCH"
        ent_s = f"{r['entry_date']} @ ₹{r['entry_open']:,.2f}" if r["entry_date"] else f"pending (ref ₹{r['ref_close_dec24']:,.2f})"
        last_s = f"{r['exit_date']} @ ₹{r['exit_price']:,.2f}" if r["exit_date"] else f"{r['last_date']} @ ₹{r['last_close']:,.2f}"
        hits = f"T1:{'Y' if r['t1_hit_intraday'] else 'N'} / T2:{'Y' if r['t2_hit_intraday'] else 'N'}"
        lines.append(
            f"| **`{r['symbol']}`** | {tag} (`RSI {r['rsi_14_dec24']:.1f}`) | {r['status']} | {ent_s} | ₹{r['sl_2x_atr']:,.2f} | ₹{r['t1_2x_atr']:,.2f} | ₹{r['t2_3x_atr']:,.2f} | {last_s} | {r['qty']} | {r['gross_pnl_inr']:+,.2f} | {r['est_rt_cost_inr']:,.2f} | **{r['net_pnl_inr']:+,.2f}** | {hits} |"
        )
    if fetch_errors:
        lines.extend(["", f"- **Fetch Warnings (`{len(fetch_errors)}`):** `{fetch_errors[:5]}`"])
    lines.extend([
        "",
        "## Honest Caveats",
        "- Paper-trading research tracker only — never guarantees profit and contains zero live order endpoints.",
        "- `ADANIENT` carries elevated Dec 21 block-deal overhang (`>₹11,000 cr`); `POLYCAB` is outside the 41-stock `NIFTY 50` backtest and did **not** trigger `RSI(14) < 30`.",
        "- Historical holdout win rate for the frozen `10d_DELIV_rsi_lt30_long` rule was `56.0%` (`DSR = 0.0200`, `UNIVERSE_SURVIVORSHIP_WARNING`).",
    ])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Score forward NSE Bhavcopy paper tracker (stdlib only).")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--state", type=Path, default=DEFAULT_STATE)
    parser.add_argument("--output", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--as-of", type=str, default=None, help="Override run date YYYY-MM-DD (default: today UTC).")
    args = parser.parse_args()

    cfg_payload = json.loads(args.config.read_text(encoding="utf-8"))
    positions = cfg_payload["positions"]
    symbols = {str(p["symbol"]).upper() for p in positions}
    start_day = min(date.fromisoformat(str(p["simulated_entry_date"])) for p in positions)
    as_of = date.fromisoformat(args.as_of) if args.as_of else datetime.now(UTC).date()
    # Cap window to 21 calendar days past entry start (plenty for 10 trading days incl. holidays)
    end_day = min(as_of, start_day + timedelta(days=28))

    bars_by_date: dict[str, dict[str, dict[str, float]]] = {}
    if args.state.is_file():
        prev = json.loads(args.state.read_text(encoding="utf-8"))
        bars_by_date = dict(prev.get("bars_by_date", {}))

    fetch_errors: list[str] = []
    cur = start_day
    while cur <= end_day:
        d_str = cur.isoformat()
        if cur.weekday() < 5 and d_str not in bars_by_date:
            try:
                day_bars = fetch_bhavcopy_symbols(cur, symbols)
                if day_bars:
                    bars_by_date[d_str] = day_bars
            except Exception as exc:
                fetch_errors.append(f"{d_str}: {type(exc).__name__}: {exc}")
            pytime.sleep(0.5)
        cur += timedelta(days=1)

    scored = [score_position(p, bars_by_date) for p in positions]
    latest_bhav = max(bars_by_date.keys()) if bars_by_date else None

    args.state.parent.mkdir(parents=True, exist_ok=True)
    args.state.write_text(
        json.dumps(
            {
                "updated_at_utc": datetime.now(UTC).isoformat(),
                "as_of": as_of.isoformat(),
                "latest_bhavcopy_date": latest_bhav,
                "bars_by_date": bars_by_date,
                "scored": scored,
                "fetch_errors": fetch_errors,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render_markdown(scored, as_of, fetch_errors, latest_bhav), encoding="utf-8")
    print(f"SCORED {len(scored)} symbols | latest_bhav={latest_bhav} | errs={len(fetch_errors)} | report={args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
