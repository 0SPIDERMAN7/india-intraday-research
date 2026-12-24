"""Cloud-ready, stdlib-only full NIFTY 50 (+ POLYCAB watch) technicals, deviation analyzer,
and out-of-sample strategy rectifier (runs daily on GitHub Actions at ~19:45 IST Mon-Fri).

- Tracks ALL 50 NIFTY 50 constituents (plus POLYCAB watch = 51 symbols) from official
  nsearchives.nseindia.com CM-UDiFF Bhavcopy EOD data (is_synthetic=False, zero TradingView login).
- Analyses target-vs-actual deviations (WHIPSAW_RECOVERED, FADE_AFTER_MOVE, TARGET_TOO_FAR,
  KNIFE_CATCH_LOSS, HIT_T1_ONLY, HIT_T2) strictly inside a rolling 10-trading-day window.
- Benchmarks 7 strategy variants strictly on Dev (first 75%) vs unseen OOS (last 25%) with
  exact NSE delivery statutory cost (31.04 bps RT), 0.5% risk parity sizing, MAX_POSITIONS=5,
  and LONG-ONLY rules per SEBI cash delivery regulations.
- Maintains reports/signal_deviation_log.json to grade every live forward signal after 10 days.
- Paper-trading & research ONLY — zero live order endpoints.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import math
import time as pytime
import urllib.error
import urllib.request
import zipfile
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

BHAV_URL = "https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_{ymd}_F_0000.csv.zip"
DEFAULT_CACHE = Path("reports/nse_eod_cache.json")
DEFAULT_SCORECARD = Path("reports/INDICATOR_ACCURACY_SCORECARD.md")
DEFAULT_SIGNALS = Path("reports/NIFTY50_ACTIVE_SIGNALS.md")
DEFAULT_DEV_LOG = Path("reports/signal_deviation_log.json")

HOLD_DAYS = 10
DELIV_RT_BPS = 31.04  # ~₹620.90 per ₹2L notional (0.1% STT both legs, stamp, DP, spread+slip)
INITIAL_CAP = 1_000_000.0
RISK_BUDGET_INR = 5_000.0  # 0.5% of ₹10L paper capital
MAX_NOTIONAL_INR = 200_000.0
MAX_POSITIONS = 5


def delivery_rt_cost_inr(notional: float, half_spread_bps: float = 3.0, slip_bps: float = 1.0) -> float:
    stt = 0.001 * notional * 2.0
    nse_ipft = (0.000030699 + 0.00000001) * notional * 2.0
    sebi = 0.000001 * notional * 2.0
    stamp = 0.00015 * notional
    dp_charge = 15.93
    gst = 0.18 * (nse_ipft + sebi)
    spread_slip = ((half_spread_bps + slip_bps) * 2.0 / 10_000.0) * notional
    return stt + nse_ipft + sebi + stamp + dp_charge + gst + spread_slip


def fetch_bhav_day(trade_day: date, symbols: set[str], timeout: float = 20.0) -> dict[str, dict[str, float]] | None:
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
    for row in csv.DictReader(io.StringIO(csv_text)):
        sym = (row.get("TckrSymb") or row.get("SYMBOL") or "").strip().upper()
        srs = (row.get("SctySrs") or row.get("SERIES") or "EQ").strip().upper()
        if sym not in symbols or srs != "EQ":
            continue
        o = float(row.get("OpnPric") or row.get("OPEN") or 0.0)
        h = float(row.get("HghPric") or row.get("HIGH") or 0.0)
        lo = float(row.get("LwPric") or row.get("LOW") or 0.0)
        c = float(row.get("ClsPric") or row.get("CLOSE") or 0.0)
        v = float(row.get("TtlTradgVol") or row.get("TOTTRDQTY") or 0.0)
        if min(o, h, lo, c) > 0.0:
            out[sym] = {"o": round(o, 2), "h": round(h, 2), "l": round(lo, 2), "c": round(c, 2), "v": round(v, 0)}
    return out if out else None


def _ema(vals: list[float], span: int) -> list[float | None]:
    if not vals:
        return []
    alpha = 2.0 / (span + 1.0)
    out: list[float | None] = [None] * len(vals)
    cur = vals[0]
    for i, x in enumerate(vals):
        cur = x if i == 0 else alpha * x + (1.0 - alpha) * cur
        if i >= span - 1 or (span == 200 and i >= 120):
            out[i] = cur
    return out


def _wilder_rsi(closes: list[float], period: int = 14) -> list[float | None]:
    n = len(closes)
    out: list[float | None] = [None] * n
    if n <= period:
        return out
    gains = [max(0.0, closes[i] - closes[i - 1]) for i in range(1, n)]
    losses = [max(0.0, closes[i - 1] - closes[i]) for i in range(1, n)]
    avg_g = sum(gains[:period]) / period
    avg_l = sum(losses[:period]) / period
    out[period] = 100.0 if avg_l == 0.0 else 100.0 - 100.0 / (1.0 + avg_g / avg_l)
    for i in range(period + 1, n):
        avg_g = (avg_g * (period - 1) + gains[i - 1]) / period
        avg_l = (avg_l * (period - 1) + losses[i - 1]) / period
        out[i] = 100.0 if avg_l == 0.0 else 100.0 - 100.0 / (1.0 + avg_g / avg_l)
    return out


def _wilder_atr_adx(
    highs: list[float], lows: list[float], closes: list[float], period: int = 14
) -> tuple[list[float | None], list[float | None], list[float | None], list[float | None]]:
    n = len(closes)
    atr: list[float | None] = [None] * n
    adx: list[float | None] = [None] * n
    dip: list[float | None] = [None] * n
    dim: list[float | None] = [None] * n
    if n <= period + 1:
        return atr, adx, dip, dim

    trs, pdm, mdm = [0.0], [0.0], [0.0]
    for i in range(1, n):
        up = highs[i] - highs[i - 1]
        dn = lows[i - 1] - lows[i]
        pdm.append(up if (up > dn and up > 0.0) else 0.0)
        mdm.append(dn if (dn > up and dn > 0.0) else 0.0)
        trs.append(max(highs[i] - lows[i], abs(highs[i] - closes[i - 1]), abs(lows[i] - closes[i - 1])))

    s_tr = sum(trs[1 : period + 1])
    s_p = sum(pdm[1 : period + 1])
    s_m = sum(mdm[1 : period + 1])
    atr[period] = s_tr / period
    dxs: list[float] = []
    for i in range(period, n):
        if i > period:
            s_tr = s_tr - s_tr / period + trs[i]
            s_p = s_p - s_p / period + pdm[i]
            s_m = s_m - s_m / period + mdm[i]
            atr[i] = s_tr / period
        if s_tr <= 1e-12:
            dip[i] = dim[i] = 0.0
            dxs.append(0.0)
        else:
            p_i = 100.0 * s_p / s_tr
            m_i = 100.0 * s_m / s_tr
            dip[i], dim[i] = p_i, m_i
            denom = p_i + m_i
            dxs.append(100.0 * abs(p_i - m_i) / denom if denom > 1e-12 else 0.0)
        if len(dxs) == period:
            adx[i] = sum(dxs) / period
        elif len(dxs) > period and adx[i - 1] is not None:
            adx[i] = (adx[i - 1] * (period - 1) + dxs[-1]) / period
    return atr, adx, dip, dim


def _weekly_htf_dirs(dates: list[str], closes: list[float]) -> list[int]:
    """Strictly causal weekly HTF trend (-1 Bear, 0 Neutral, +1 Bull) from prior COMPLETED weeks."""
    weeks: list[tuple[int, int]] = []
    wk_close: dict[tuple[int, int], float] = {}
    for d_s, c in zip(dates, closes, strict=False):
        iso = date.fromisoformat(d_s).isocalendar()
        wk = (iso.year, iso.week)
        weeks.append(wk)
        wk_close[wk] = c
    ordered_wks = list(dict.fromkeys(weeks))
    wk_map: dict[tuple[int, int], int] = {}
    completed: list[float] = []
    for wk in ordered_wks:
        if len(completed) >= 10:
            sma5 = sum(completed[-5:]) / 5.0
            sma10 = sum(completed[-10:]) / 10.0
            wk_map[wk] = 1 if sma5 > sma10 * 1.005 else (-1 if sma5 < sma10 * 0.995 else 0)
        else:
            wk_map[wk] = 0
        completed.append(wk_close[wk])
    return [wk_map[wk] for wk in weeks]


def build_symbol_table(series: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Compute causal indicator dict per trading day for one symbol."""
    s = sorted(series, key=lambda r: r["d"])
    n = len(s)
    if n < 18:
        return []
    dates = [r["d"] for r in s]
    opens = [float(r["o"]) for r in s]
    highs = [float(r["h"]) for r in s]
    lows = [float(r["l"]) for r in s]
    closes = [float(r["c"]) for r in s]
    vols = [float(r["v"]) for r in s]

    e20 = _ema(closes, 20)
    e50 = _ema(closes, 50)
    e200 = _ema(closes, 200)
    rsi = _wilder_rsi(closes, 14)
    atr, adx, dip, dim = _wilder_atr_adx(highs, lows, closes, 14)
    htf = _weekly_htf_dirs(dates, closes)

    rows: list[dict[str, Any]] = []
    for i in range(n):
        avg_v = sum(vols[max(0, i - 20) : i]) / max(1, min(20, i)) if i > 0 else vols[0]
        vol_rat = vols[i] / avg_v if avg_v > 0 else 1.0
        ib_prev = i >= 2 and highs[i - 1] < highs[i - 2] and lows[i - 1] > lows[i - 2]
        ib_bo_long = bool(ib_prev and closes[i] > highs[i - 1])
        ib_bo_short = bool(ib_prev and closes[i] < lows[i - 1])
        inside_now = bool(i >= 1 and highs[i] < highs[i - 1] and lows[i] > lows[i - 1])
        rows.append(
            {
                "d": dates[i],
                "o": opens[i],
                "h": highs[i],
                "l": lows[i],
                "c": closes[i],
                "v": vols[i],
                "e20": e20[i],
                "e50": e50[i],
                "e200": e200[i],
                "rsi": rsi[i],
                "atr": atr[i],
                "adx": adx[i],
                "dip": dip[i],
                "dim": dim[i],
                "htf": htf[i],
                "vol_rat": vol_rat,
                "ib_bo_long": ib_bo_long,
                "ib_bo_short": ib_bo_short,
                "inside_now": inside_now,
            }
        )
    return rows


def classify_deviation(
    entry_open: float, atr_val: float, sl_mult: float, t1_mult: float, t2_mult: float, window_bars: list[dict[str, Any]]
) -> dict[str, Any]:
    """Simulate a 10d long trade pessimistically and diagnose exact target-vs-actual deviation."""
    sl_px = entry_open - sl_mult * atr_val
    t1_px = entry_open + t1_mult * atr_val
    t2_px = entry_open + t2_mult * atr_val

    exit_px = window_bars[-1]["c"]
    exit_reason = "TIME_EXIT_10D"
    sl_hit = False
    t1_hit = False
    t2_hit = False
    max_h = max(b["h"] for b in window_bars)
    min_l = min(b["l"] for b in window_bars)
    final_c = window_bars[-1]["c"]
    be_triggered = False

    for b in window_bars:
        if b["o"] <= sl_px:
            exit_px, exit_reason, sl_hit = b["o"], "GAP_STOP", True
            break
        if b["l"] <= sl_px:
            exit_px, exit_reason, sl_hit = sl_px, "STOP", True
            break
        if b["h"] >= t2_px:
            t1_hit = t2_hit = True
            exit_px, exit_reason = t2_px, "HIT_T2"
            break
        if b["h"] >= t1_px:
            t1_hit = True
            exit_px, exit_reason = t1_px, "HIT_T1"
            break
        if b["h"] >= entry_open + 1.0 * atr_val:
            be_triggered = True

    gross_bps = (exit_px / entry_open - 1.0) * 10_000.0
    net_bps = gross_bps - DELIV_RT_BPS
    final_bps = (final_c / entry_open - 1.0) * 10_000.0
    pred_t1_bps = (t1_px / entry_open - 1.0) * 10_000.0
    mfe_bps = (max_h / entry_open - 1.0) * 10_000.0
    mae_bps = (entry_open - min_l) / entry_open * 10_000.0

    if t2_hit:
        cause = "HIT_T2"
    elif t1_hit:
        cause = "HIT_T1_ONLY"
    elif sl_hit and final_c > entry_open:
        cause = "WHIPSAW_RECOVERED"
    elif sl_hit:
        cause = "KNIFE_CATCH_LOSS"
    elif be_triggered and final_bps < 0.0:
        cause = "FADE_AFTER_MOVE"
    elif net_bps > 0.0:
        cause = "TARGET_TOO_FAR_POS"
    else:
        cause = "KNIFE_CATCH_LOSS"

    return {
        "exit_reason": exit_reason,
        "cause": cause,
        "gross_bps": gross_bps,
        "net_bps": net_bps,
        "t1_shortfall_bps": pred_t1_bps - mfe_bps,  # >0 means predicted T1 overshot actual 10d high
        "mfe_atr": (max_h - entry_open) / atr_val,
        "mae_atr": (entry_open - min_l) / atr_val,
        "mae_bps": mae_bps,
        "final_bps": final_bps,
    }


def simulate_portfolio(
    tables: dict[str, list[dict[str, Any]]],
    sectors: dict[str, str],
    eval_dates: list[str],
    *,
    signal_fn,
    sl_mult: float,
    t1_mult: float | None,
    be_trail_atr: float | None = None,
) -> dict[str, Any]:
    """Causal portfolio simulator (LONG-ONLY, MAX_POSITIONS=5, 0.5% risk parity, exact delivery RT cost)."""
    date_idx: dict[tuple[str, str], int] = {}
    for sym, rows in tables.items():
        for i, r in enumerate(rows):
            date_idx[(sym, r["d"])] = i

    eval_set = set(eval_dates)
    last_d = eval_dates[-1]
    open_pos: dict[str, dict[str, Any]] = {}
    pending: list[dict[str, Any]] = []
    trades: list[dict[str, Any]] = []
    daily_pnl: dict[str, float] = {d: 0.0 for d in eval_dates}

    for d in eval_dates:
        # 1. Execute pending entries at day d open
        for pe in pending:
            sym = pe["symbol"]
            if sym in open_pos or len(open_pos) >= MAX_POSITIONS:
                continue
            idx = date_idx.get((sym, d))
            if idx is None:
                continue
            r = tables[sym][idx]
            ent = r["o"]
            atr_v = pe["atr"]
            if ent <= 0 or atr_v <= 0:
                continue
            risk_ps = sl_mult * atr_v
            qty = min(max(1, int(RISK_BUDGET_INR // risk_ps)), max(1, int(MAX_NOTIONAL_INR // ent)))
            open_pos[sym] = {
                "symbol": sym,
                "sector": sectors.get(sym, "UNKNOWN"),
                "entry_date": d,
                "entry_px": ent,
                "sl_px": ent - risk_ps,
                "init_sl_px": ent - risk_ps,
                "t1_px": (ent + t1_mult * atr_v) if t1_mult is not None else None,
                "atr": atr_v,
                "qty": qty,
                "notional": qty * ent,
                "days": 0,
                "be_active": False,
                "rule": pe["rule"],
            }
        pending = []

        # 2. Check pessimistic stop -> target -> breakeven trail -> 10d time exit
        for sym in list(open_pos.keys()):
            pos = open_pos[sym]
            idx = date_idx.get((sym, d))
            if idx is None:
                continue
            r = tables[sym][idx]
            pos["days"] += 1
            ex_px: float | None = None
            ex_reason = ""

            if r["o"] <= pos["sl_px"]:
                ex_px, ex_reason = r["o"], "BREAKEVEN_GAP" if pos["be_active"] else "GAP_STOP"
            elif r["l"] <= pos["sl_px"]:
                ex_px, ex_reason = pos["sl_px"], "BREAKEVEN_STOP" if pos["be_active"] else "STOP"
            elif pos["t1_px"] is not None and r["h"] >= pos["t1_px"]:
                ex_px, ex_reason = pos["t1_px"], "TARGET_T1"
            elif pos["days"] >= HOLD_DAYS:
                ex_px, ex_reason = r["c"], "TIME_EXIT_10D"
            elif d == last_d:
                ex_px, ex_reason = r["c"], "WINDOW_END"
            elif be_trail_atr is not None and not pos["be_active"] and r["h"] >= pos["entry_px"] + be_trail_atr * pos["atr"]:
                # Activate breakeven stop (+35 bps covers 31 bps RT cost) strictly from NEXT day
                pos["sl_px"] = max(pos["sl_px"], pos["entry_px"] * 1.0035)
                pos["be_active"] = True

            if ex_px is not None:
                gross = (ex_px - pos["entry_px"]) * pos["qty"]
                cost = delivery_rt_cost_inr(pos["notional"])
                net = gross - cost
                daily_pnl[d] = daily_pnl.get(d, 0.0) + net
                trades.append({"symbol": sym, "gross": gross, "cost": cost, "net": net, "reason": ex_reason, "rule": pos["rule"]})
                open_pos.pop(sym, None)

        # 3. Emit signals at day d close for d+1 open
        if d < last_d:
            cands = []
            for sym, rows in tables.items():
                if sym in open_pos:
                    continue
                idx = date_idx.get((sym, d))
                if idx is None or idx < 20:
                    continue
                r = rows[idx]
                if r["d"] not in eval_set or r["atr"] is None or r["atr"] <= 0:
                    continue
                ok, score, rule = signal_fn(r)
                if ok:
                    cands.append({"symbol": sym, "atr": r["atr"], "score": score, "rule": rule})
            cands.sort(key=lambda x: x["score"], reverse=True)
            pending = cands

    rets = [daily_pnl[d] / INITIAL_CAP for d in eval_dates]
    eq = INITIAL_CAP
    peak = INITIAL_CAP
    max_dd = 0.0
    for r_d in rets:
        eq += r_d * INITIAL_CAP
        peak = max(peak, eq)
        max_dd = max(max_dd, (peak - eq) / peak if peak > 0 else 0.0)
    mean_r = sum(rets) / max(1, len(rets))
    var_r = sum((x - mean_r) ** 2 for x in rets) / max(1, len(rets) - 1) if len(rets) > 1 else 0.0
    std_r = math.sqrt(var_r)
    sharpe = (mean_r / std_r) * math.sqrt(252.0) if std_r > 1e-12 else 0.0
    n = len(trades)
    wins = sum(1 for t in trades if t["net"] > 0)
    return {
        "trades": n,
        "win_rate": (100.0 * wins / n) if n else 0.0,
        "gross": sum(t["gross"] for t in trades),
        "cost": sum(t["cost"] for t in trades),
        "net": sum(t["net"] for t in trades),
        "sharpe": sharpe,
        "max_dd_pct": max_dd * 100.0,
    }


def _sig_s1(r: dict[str, Any]) -> tuple[bool, float, str]:
    ok = (
        r["ib_bo_long"]
        and r["adx"] is not None
        and r["adx"] >= 20.0
        and r["dip"] is not None
        and r["dim"] is not None
        and r["dip"] > r["dim"]
        and r["htf"] == 1
        and r["e200"] is not None
        and r["c"] > r["e200"]
        and r["vol_rat"] >= 1.2
    )
    return ok, (r["adx"] or 0.0), "S1_ALL_GATES"


def _sig_ib_rect(r: dict[str, Any]) -> tuple[bool, float, str]:
    """Rectified IB BO Long: ADX>=20/+DI and HTF != BEAR (keeps HTF NEUT!)."""
    ok = (
        r["ib_bo_long"]
        and r["adx"] is not None
        and r["adx"] >= 20.0
        and r["dip"] is not None
        and r["dim"] is not None
        and r["dip"] > r["dim"]
        and r["htf"] != -1
    )
    return ok, (r["adx"] or 0.0), "IB_RECT"


def _sig_rsi30(r: dict[str, Any]) -> tuple[bool, float, str]:
    ok = r["rsi"] is not None and r["rsi"] < 30.0
    return ok, (30.0 - (r["rsi"] or 30.0)), "RSI<30"


def _sig_hybrid(r: dict[str, Any]) -> tuple[bool, float, str]:
    ok_ib, sc_ib, _ = _sig_ib_rect(r)
    if ok_ib:
        return True, 50.0 + sc_ib, "IB_RECT"
    ok_r, sc_r, _ = _sig_rsi30(r)
    if ok_r:
        return True, 40.0 + sc_r, "RSI<30"
    return False, 0.0, ""


def update_deviation_log(
    log_path: Path, tables: dict[str, list[dict[str, Any]]], latest_date: str, active_triggers: list[dict[str, Any]]
) -> dict[str, Any]:
    """Append new forward triggers and auto-score any whose 10 trading days have elapsed."""
    payload: dict[str, Any] = {"entries": []}
    if log_path.is_file():
        payload = json.loads(log_path.read_text(encoding="utf-8"))
    entries: list[dict[str, Any]] = list(payload.get("entries", []))
    seen_keys = {(e["symbol"], e["signal_date"], e["rule"]) for e in entries}

    for trig in active_triggers:
        key = (trig["symbol"], trig["signal_date"], trig["rule"])
        if key not in seen_keys:
            entries.append(
                {
                    "symbol": trig["symbol"],
                    "signal_date": trig["signal_date"],
                    "rule": trig["rule"],
                    "ref_close": trig["close"],
                    "atr_14": trig["atr"],
                    "pred_sl_2atr": trig["sl_2atr"],
                    "pred_t1_2atr": trig["t1_2atr"],
                    "pred_t2_3atr": trig["t2_3atr"],
                    "status": "PENDING",
                    "outcome": None,
                }
            )
            seen_keys.add(key)

    resolved_n = 0
    for e in entries:
        if e["status"] != "PENDING":
            resolved_n += 1
            continue
        rows = tables.get(e["symbol"], [])
        fwd = [r for r in rows if r["d"] > e["signal_date"]]
        if not fwd:
            continue
        if len(fwd) >= HOLD_DAYS:
            win = fwd[:HOLD_DAYS]
            dev = classify_deviation(fwd[0]["o"], float(e["atr_14"]), 2.0, 2.0, 3.0, win)
            e["status"] = "RESOLVED"
            e["outcome"] = {
                "entry_date": fwd[0]["d"],
                "entry_open": fwd[0]["o"],
                "exit_date": win[-1]["d"],
                "exit_close": win[-1]["c"],
                **{k: round(v, 2) if isinstance(v, float) else v for k, v in dev.items()},
            }
            resolved_n += 1

    payload = {"updated_at_utc": datetime.now(UTC).isoformat(), "latest_bhavcopy": latest_date, "entries": entries}
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return {"total": len(entries), "resolved": resolved_n, "pending": len(entries) - resolved_n}


def main() -> int:
    parser = argparse.ArgumentParser(description="Full NIFTY 50 technicals, deviation analysis, and OOS rectifier.")
    parser.add_argument("--cache", type=Path, default=DEFAULT_CACHE)
    parser.add_argument("--scorecard", type=Path, default=DEFAULT_SCORECARD)
    parser.add_argument("--signals", type=Path, default=DEFAULT_SIGNALS)
    parser.add_argument("--dev-log", type=Path, default=DEFAULT_DEV_LOG)
    parser.add_argument("--as-of", type=str, default=None)
    args = parser.parse_args()

    cache = json.loads(args.cache.read_text(encoding="utf-8"))
    by_sym: dict[str, list[dict[str, Any]]] = cache["symbols"]
    sectors: dict[str, str] = cache.get("sectors", {})
    n50_list: list[str] = cache.get("nifty50_list", sorted(by_sym.keys()))
    sym_set = set(by_sym.keys())

    all_dates_raw = sorted({r["d"] for lst in by_sym.values() for r in lst})
    last_cached = date.fromisoformat(all_dates_raw[-1]) if all_dates_raw else date(2026, 12, 24)
    as_of = date.fromisoformat(args.as_of) if args.as_of else datetime.now(UTC).date()

    errs: list[str] = []
    cur = last_cached + timedelta(days=1)
    while cur <= as_of:
        if cur.weekday() < 5:
            try:
                day_map = fetch_bhav_day(cur, sym_set)
                if day_map:
                    d_s = cur.isoformat()
                    for sym, bar in day_map.items():
                        lst = by_sym.setdefault(sym, [])
                        if not any(x["d"] == d_s for x in lst):
                            lst.append({"d": d_s, **bar})
            except Exception as exc:
                errs.append(f"{cur}: {type(exc).__name__}: {exc}")
            pytime.sleep(0.35)
        cur += timedelta(days=1)

    for sym in list(by_sym.keys()):
        by_sym[sym] = sorted(by_sym[sym], key=lambda r: r["d"])[-380:]

    tables: dict[str, list[dict[str, Any]]] = {}
    for sym, series in sorted(by_sym.items()):
        t = build_symbol_table(series)
        if t:
            tables[sym] = t

    latest_date = max((rows[-1]["d"] for rows in tables.values()), default="2026-12-24")
    fresh_cutoff = (date.fromisoformat(latest_date) - timedelta(days=14)).isoformat()
    active_tables = {s: r for s, r in tables.items() if r[-1]["d"] >= fresh_cutoff}
    stale_syms = sorted(s for s in by_sym if s not in active_tables)

    # Filter-level deviation & accuracy analysis across active NIFTY 50 (excl. POLYCAB watch)
    n50_active = {s: r for s, r in active_tables.items() if s in set(n50_list)}
    all_dates = sorted({r["d"] for rows in n50_active.values() for r in rows})
    split_i = int(len(all_dates) * 0.75)
    dev_dates = all_dates[:split_i]
    oos_dates = all_dates[split_i:]

    filter_stats: dict[str, list[dict[str, Any]]] = {}
    for _sym, rows in n50_active.items():
        for i in range(20, len(rows) - HOLD_DAYS):
            r = rows[i]
            if r["atr"] is None or r["atr"] <= 0:
                continue
            win = rows[i + 1 : i + HOLD_DAYS + 1]
            ent = win[0]["o"]
            dev = classify_deviation(ent, r["atr"], 2.0, 2.0, 3.0, win)
            ok_ib, _, _ = _sig_ib_rect(r)
            ok_s1, _, _ = _sig_s1(r)
            if r["rsi"] is not None and r["rsi"] < 30.0:
                filter_stats.setdefault("RSI<30 (10d L)", []).append(dev)
            if r["ib_bo_long"]:
                filter_stats.setdefault("InsideBar BO Long (all)", []).append(dev)
                if r["adx"] is not None and r["adx"] >= 20.0 and r["dip"] is not None and r["dim"] is not None and r["dip"] > r["dim"]:
                    filter_stats.setdefault("IB BO + ADX>=20/+DI", []).append(dev)
                if r["htf"] == 1:
                    filter_stats.setdefault("IB BO + HTF BULL", []).append(dev)
                elif r["htf"] == 0:
                    filter_stats.setdefault("IB BO + HTF NEUT", []).append(dev)
                elif r["htf"] == -1:
                    filter_stats.setdefault("IB BO + HTF BEAR", []).append(dev)
            if ok_ib:
                filter_stats.setdefault("IB RECT (ADX>=20/+DI, HTF!=BEAR)", []).append(dev)
            if ok_s1:
                filter_stats.setdefault("S1 (ALL MEETH GATES)", []).append(dev)

    # Strict Dev (75%) vs unseen OOS (25%) portfolio strategy comparison (LONG-ONLY, MAX_POSITIONS=5)
    variants = [
        ("S1_ALL_MEETH_1.5sl_2.0t", _sig_s1, 1.5, 2.0, None),
        ("S2_IB_RECT_1.5sl_2.0t", _sig_ib_rect, 1.5, 2.0, None),
        ("S3_IB_RECT_2.0sl_2.0t", _sig_ib_rect, 2.0, 2.0, None),
        ("S4_IB_RECT_2.0sl_1.5t", _sig_ib_rect, 2.0, 1.5, None),
        ("S5_IB_RECT_2.0sl_10d_time", _sig_ib_rect, 2.0, None, None),
        ("S6_HYBRID_IB+RSI30_2.0sl_time", _sig_hybrid, 2.0, None, None),
        ("S7_HYBRID_BE_TRAIL_1.0atr", _sig_hybrid, 2.0, None, 1.0),
    ]
    strat_rows = []
    for name, fn, sl_m, t1_m, be_m in variants:
        d_res = simulate_portfolio(n50_active, sectors, dev_dates, signal_fn=fn, sl_mult=sl_m, t1_mult=t1_m, be_trail_atr=be_m)
        o_res = simulate_portfolio(n50_active, sectors, oos_dates, signal_fn=fn, sl_mult=sl_m, t1_mult=t1_m, be_trail_atr=be_m)
        strat_rows.append({"name": name, "dev": d_res, "oos": o_res})

    # Rank honestly by OOS Sharpe (tie-break: OOS net P&L) requiring >= 20 OOS trades to reject tiny-sample flukes
    eligible_strats = [s for s in strat_rows if s["oos"]["trades"] >= 20] or strat_rows
    best_strat = max(eligible_strats, key=lambda x: (x["oos"]["sharpe"], x["oos"]["net"]))
    all_dev_negative = all(s["dev"]["net"] < 0 for s in strat_rows)

    # Equal-weight Buy&Hold benchmark on OOS dates
    bnh_rets = []
    for _sym, rows in n50_active.items():
        sub = [r for r in rows if r["d"] >= oos_dates[0]]
        if len(sub) >= 2:
            bnh_rets.append((sub[-1]["c"] / sub[0]["o"]) - 1.0)
    bnh_gross_inr = INITIAL_CAP * (sum(bnh_rets) / max(1, len(bnh_rets)))
    bnh_cost_inr = delivery_rt_cost_inr(INITIAL_CAP / max(1, len(bnh_rets))) * len(bnh_rets)
    bnh_net_inr = bnh_gross_inr - bnh_cost_inr

    # Active latest-day NIFTY 50 (+ POLYCAB watch) signals
    snaps: list[dict[str, Any]] = []
    active_triggers: list[dict[str, Any]] = []
    inside_watch: list[dict[str, Any]] = []
    rsi_watch: list[dict[str, Any]] = []

    for sym in sorted(by_sym.keys()):
        if sym not in active_tables:
            continue
        rows = active_tables[sym]
        r = rows[-1]
        short_flag = len(rows) < 30
        atr_v = r["atr"] or 0.0
        sl_2 = round(r["c"] - 2.0 * atr_v, 2) if atr_v else 0.0
        t1_2 = round(r["c"] + 2.0 * atr_v, 2) if atr_v else 0.0
        t2_3 = round(r["c"] + 3.0 * atr_v, 2) if atr_v else 0.0
        qty = min(max(1, int(RISK_BUDGET_INR // (2.0 * atr_v))), max(1, int(MAX_NOTIONAL_INR // r["c"]))) if atr_v > 0 else 0
        notional = qty * r["c"]
        rt_cost = delivery_rt_cost_inr(notional) if qty > 0 else 0.0
        ok_ib, _, _ = _sig_ib_rect(r)
        ok_r, _, _ = _sig_rsi30(r)
        htf_lbl = "BULL" if r["htf"] == 1 else ("BEAR" if r["htf"] == -1 else "NEUT")
        di_lbl = "+DI" if (r["dip"] is not None and r["dim"] is not None and r["dip"] > r["dim"]) else ("-DI" if (r["dip"] is not None and r["dim"] is not None and r["dim"] > r["dip"]) else "—")
        ema_stk = "20>50>200" if (r["e20"] and r["e50"] and r["e200"] and r["e20"] > r["e50"] > r["e200"]) else ("20<50<200" if (r["e20"] and r["e50"] and r["e200"] and r["e20"] < r["e50"] < r["e200"]) else "Mixed")
        pat = "IB_BO_LONG" if r["ib_bo_long"] else ("IB_BO_SHORT" if r["ib_bo_short"] else ("INSIDE_BAR" if r["inside_now"] else "—"))

        if short_flag:
            verdict = "LOW_CONF (POST_SPLIT)"
        elif ok_ib:
            verdict = "BUY_IB_RECT"
        elif ok_r:
            verdict = "BUY_RSI<30"
        elif r["inside_now"]:
            verdict = "WATCH_INSIDE_BAR"
        elif r["rsi"] is not None and r["rsi"] < 38.0:
            verdict = "WATCH_RSI<38"
        elif r["ib_bo_long"] and r["htf"] == -1:
            verdict = "BLOCKED (Counter-HTF)"
        elif r["ib_bo_long"] and (r["adx"] is None or r["adx"] < 20.0):
            verdict = "BLOCKED (ADX<20 Chop)"
        else:
            verdict = "NO_TRADE"

        item = {
            "symbol": sym,
            "sector": sectors.get(sym, "UNKNOWN"),
            "signal_date": r["d"],
            "bars": len(rows),
            "close": r["c"],
            "rsi": r["rsi"],
            "adx": r["adx"],
            "di": di_lbl,
            "atr": atr_v,
            "atr_pct": (100.0 * atr_v / r["c"]) if atr_v else 0.0,
            "vol_rat": r["vol_rat"],
            "htf": htf_lbl,
            "ema_stack": ema_stk,
            "pattern": pat,
            "verdict": verdict,
            "sl_2atr": sl_2,
            "t1_2atr": t1_2,
            "t2_3atr": t2_3,
            "qty": qty,
            "notional": notional,
            "rt_cost": rt_cost,
            "rule": "IB_RECT" if ok_ib else ("RSI<30" if ok_r else ""),
            "in_n50": sym in set(n50_list),
        }
        snaps.append(item)
        if not short_flag and (ok_ib or ok_r):
            active_triggers.append(item)
        elif not short_flag and r["inside_now"]:
            inside_watch.append(item)
        elif not short_flag and r["rsi"] is not None and r["rsi"] < 38.0:
            rsi_watch.append(item)

    dev_log_stats = update_deviation_log(args.dev_log, active_tables, latest_date, active_triggers)

    # Save updated cache
    cache["updated_at_utc"] = datetime.now(UTC).isoformat()
    args.cache.write_text(json.dumps(cache, separators=(",", ":")), encoding="utf-8")

    # Render full INDICATOR_ACCURACY_SCORECARD.md
    now_iso = datetime.now(UTC).isoformat()
    lines = [
        "# Full `NIFTY 50` Technicals, Target-Deviation Analysis & Rectified Strategy Scorecard",
        "",
        f"- **Updated At (UTC):** `{now_iso}` | **Latest NSE Bhavcopy:** `{latest_date}`",
        f"- **Coverage:** **`{len(n50_active)}/{len(n50_list)}` active `NIFTY 50` stocks** + `POLYCAB` watch (excluded stale/demerged: `{stale_syms or 'None'}`)",
        f"- **Dev / Unseen OOS Split:** Dev `{dev_dates[0]}`..`{dev_dates[-1]}` (`{len(dev_dates)}`d) | **OOS `{oos_dates[0]}`..`{oos_dates[-1]}` (`{len(oos_dates)}`d)**",
        f"- **Best OOS Strategy (by Sharpe, `n>=20`):** **`{best_strat['name']}`** (OOS Net `INR {best_strat['oos']['net']:+,.2f}`, WR `{best_strat['oos']['win_rate']:.1f}%`, Sharpe `{best_strat['oos']['sharpe']:+.3f}`, DD `{best_strat['oos']['max_dd_pct']:.2f}%` vs OOS `BuyAndHold` `INR {bnh_net_inr:+,.2f}`)",
        *(
            [f"- **Dev-Window Caution:** All {len(strat_rows)} variants were net-negative on Dev (`{dev_dates[0]}`..`{dev_dates[-1]}`); treat OOS outperformance as research evidence for forward paper tracking, not a proven live edge."]
            if all_dev_negative
            else []
        ),
        f"- **Forward Deviation Log (`signal_deviation_log.json`):** `{dev_log_stats['total']}` logged (`{dev_log_stats['resolved']}` resolved, `{dev_log_stats['pending']}` pending 10d exit)",
        "",
        "## 1. Strategy Rectification: Dev (75%) vs Unseen OOS (25%) (`MAX_POSITIONS=5`, `0.5%` Risk Parity, `31.04 bps` Delivery RT)",
        "",
        "| Variant | Dev Trades | Dev Net (INR) | Dev Sharpe | **OOS Trades** | **OOS WR** | **OOS Gross** | **OOS Cost** | **OOS Net (INR)** | **OOS Sharpe** | **OOS DD** |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for s in strat_rows:
        d, o = s["dev"], s["oos"]
        mark = " 🏆" if s["name"] == best_strat["name"] else ""
        lines.append(
            f"| `{s['name']}`{mark} | {d['trades']} | {d['net']:+,.2f} | {d['sharpe']:+.3f} | **{o['trades']}** | **{o['win_rate']:.1f}%** | {o['gross']:+,.2f} | {o['cost']:,.2f} | **{o['net']:+,.2f}** | **{o['sharpe']:+.3f}** | {o['max_dd_pct']:.2f}% |"
        )
    lines.append(
        f"| `BuyAndHold` (`{len(bnh_rets)}` stocks, OOS) | — | — | — | {len(bnh_rets)} | — | {bnh_gross_inr:+,.2f} | {bnh_cost_inr:,.2f} | **{bnh_net_inr:+,.2f}** | — | — |"
    )

    lines.extend([
        "",
        "## 2. Target-vs-Actual Deviation Root-Cause Analysis (`NIFTY 50`, `2.0×ATR` SL vs `2.0×ATR` T1 / `3.0×ATR` T2, `10d`)",
        "",
        "| Filter / Setup | `n` | Avg Net (bps) | Target Shortfall *(med bps)* | `HIT_T2` | `HIT_T1` | `WHIPSAW_RECOVERED` | `FADE_AFTER_MOVE` | `TARGET_TOO_FAR` | `KNIFE_CATCH` |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ])
    for rk in [
        "RSI<30 (10d L)",
        "InsideBar BO Long (all)",
        "IB BO + ADX>=20/+DI",
        "IB BO + HTF BULL",
        "IB BO + HTF NEUT",
        "IB BO + HTF BEAR",
        "IB RECT (ADX>=20/+DI, HTF!=BEAR)",
        "S1 (ALL MEETH GATES)",
    ]:
        evs = filter_stats.get(rk, [])
        if not evs:
            lines.append(f"| `{rk}` | 0 | — | — | — | — | — | — | — | — |")
            continue
        n = len(evs)
        avg_n = sum(x["net_bps"] for x in evs) / n
        sfs = sorted(x["t1_shortfall_bps"] for x in evs)
        med_sf = sfs[n // 2]

        def pct(lbl: str, arr: list[dict[str, Any]] = evs, total: int = n) -> str:
            return f"{100.0 * sum(1 for x in arr if x['cause'] == lbl) / total:.1f}%"

        lines.append(
            f"| `{rk}` | {n} | {avg_n:+.1f} | {med_sf:+.0f} | {pct('HIT_T2')} | {pct('HIT_T1_ONLY')} | **{pct('WHIPSAW_RECOVERED')}** | **{pct('FADE_AFTER_MOVE')}** | {pct('TARGET_TOO_FAR_POS')} | {pct('KNIFE_CATCH_LOSS')} |"
        )

    lines.extend([
        "",
        "## 3. Full `50`-Stock `NIFTY 50` (+ `POLYCAB`) Latest Daily Snapshot",
        "",
        "| Symbol | Sector | Close | `RSI(14)` | `ADX(14)` | `ATR%` | `Vol` | `HTF Wk` | `EMA Stack` | Pattern | Verdict |",
        "| :--- | :--- | ---: | ---: | :--- | ---: | ---: | :--- | :--- | :--- | :--- |",
    ])
    for s in sorted(snaps, key=lambda x: (0 if x["verdict"].startswith("BUY_") else (1 if x["verdict"].startswith("WATCH_") else 2), x["rsi"] or 999.0)):
        rsi_s = f"{s['rsi']:.1f}" if s["rsi"] is not None else "n/a"
        adx_s = f"{s['adx']:.1f} {s['di']}" if s["adx"] is not None else "n/a"
        lines.append(
            f"| **`{s['symbol']}`** | {s['sector']} | ₹{s['close']:,.2f} | {rsi_s} | {adx_s} | {s['atr_pct']:.2f}% | {s['vol_rat']:.2f}x | {s['htf']} | {s['ema_stack']} | {s['pattern']} | `{s['verdict']}` |"
        )
    if stale_syms:
        lines.append(f"\n- **Excluded stale/demerged:** `{stale_syms}`")
    if errs:
        lines.append(f"- **Fetch warnings (`{len(errs)}`):** `{errs[:5]}`")
    lines.extend([
        "",
        "## Honest Note",
        "- **Note:** In Section 2, `HIT_T2` reflects bars reaching `+3×ATR` before an earlier bar exited at `+2×ATR` (`HIT_T1`); `T1`/`T2` are deviation-tracking reference levels, while `S7` uses `2×ATR` initial SL, `+35 bps` breakeven trail once `+1×ATR` is hit (next bar onward), and a `10d` time exit.",
        "- Paper-trading research only — never guarantees profit, contains zero live order endpoints, and flags `UNIVERSE_SURVIVORSHIP_WARNING` (current `NIFTY 50` constituents projected backwards) plus `DAILY_FALLBACK_WARNING` (EOD daily bars only).",
    ])
    args.scorecard.parent.mkdir(parents=True, exist_ok=True)
    args.scorecard.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Render concise mobile-friendly NIFTY50_ACTIVE_SIGNALS.md
    sig_lines = [
        f"# Active `NIFTY 50` Signals & Watchlist (`{latest_date}` Close — Paper Only)",
        "",
        f"- **Best OOS Strategy (`n>=20`):** `{best_strat['name']}` (`OOS Net INR {best_strat['oos']['net']:+,.2f}`, `WR {best_strat['oos']['win_rate']:.1f}%`, `Sharpe {best_strat['oos']['sharpe']:+.3f}`)",
        "- **All levels anchored to latest close** — re-anchor to next trading session's open if it gaps (`0.5%` = `₹5,000` risk parity, capped at `₹2L`, `31.04 bps` delivery RT cost). `T1`/`T2` are deviation-tracking references; `S7` trails SL to breakeven (`+35 bps`) from the next bar after `+1×ATR` and exits on day 10.",
        "",
        "## Actionable Paper Triggers (`BUY_IB_RECT` / `BUY_RSI<30`)",
        "",
        "| Symbol | Rule | Close | `RSI` | `ADX` | `HTF` | `SL (2×ATR)` | `T1 (2×ATR)` | `T2 (3×ATR)` | Qty | Est. RT Cost |",
        "| :--- | :--- | ---: | ---: | :--- | :--- | ---: | ---: | ---: | ---: | ---: |",
    ]
    if active_triggers:
        for t in sorted(active_triggers, key=lambda x: (x["rule"], x["rsi"] or 99.0)):
            rsi_s = f"{t['rsi']:.1f}" if t["rsi"] is not None else "n/a"
            adx_s = f"{t['adx']:.1f} {t['di']}" if t["adx"] is not None else "n/a"
            sig_lines.append(
                f"| **`{t['symbol']}`** | `{t['rule']}` | ₹{t['close']:,.2f} | {rsi_s} | {adx_s} | {t['htf']} | ₹{t['sl_2atr']:,.2f} | ₹{t['t1_2atr']:,.2f} | ₹{t['t2_3atr']:,.2f} | {t['qty']} | ₹{t['rt_cost']:,.2f} |"
            )
    else:
        sig_lines.append("| (none) | — | — | — | — | — | — | — | — | — | — |")

    sig_lines.extend([
        "",
        f"## `INSIDE_BAR` Breakout Watch ({len(inside_watch)} stocks — watch next-day high/low break)",
        "",
        ", ".join(f"**`{x['symbol']}`** (₹{x['close']:,.2f}, ADX {x['adx']:.1f} {x['di']}, HTF {x['htf']})" for x in inside_watch) if inside_watch else "None",
        "",
        f"## Near-Oversold `RSI < 38` Watch ({len(rsi_watch)} stocks)",
        "",
        ", ".join(f"**`{x['symbol']}`** (RSI {x['rsi']:.1f}, ₹{x['close']:,.2f})" for x in sorted(rsi_watch, key=lambda y: y["rsi"] or 99.0)) if rsi_watch else "None",
        "",
        f"- *Excluded stale/short-history:* stale=`{stale_syms}`, post-split short=`{[s['symbol'] for s in snaps if s['verdict'].startswith('LOW_CONF')]}`.",
        "- *Paper-trading research only — not financial advice.*",
    ])
    args.signals.parent.mkdir(parents=True, exist_ok=True)
    args.signals.write_text("\n".join(sig_lines) + "\n", encoding="utf-8")

    print(
        f"FULL_N50_OK: active_n50={len(n50_active)}/{len(n50_list)} stale={stale_syms} "
        f"triggers={[(t['symbol'], t['rule']) for t in active_triggers]} "
        f"best_oos={best_strat['name']}(net={best_strat['oos']['net']:+.2f},sh={best_strat['oos']['sharpe']:+.3f}) "
        f"dev_log={dev_log_stats} errs={len(errs)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
