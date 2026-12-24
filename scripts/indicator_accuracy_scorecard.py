"""Cloud-ready, stdlib-only NSE technical indicator & accuracy scorecard (runs in GitHub Actions).

Computes MEETH-equivalent daily indicators (EMA 20/50/200, Wilder RSI(14), Wilder ADX(14)/+DI/-DI,
ATR(14), Weekly HTF trend using the v27 'HTF Neutral' fix, Volume ratio, Inside Bar BO) on official
NSE CM-UDiFF Bhavcopy EOD data and tracks rolling out-of-sample 10-day hit rates per filter.
Paper-trading & research ONLY — zero TradingView login, zero broker or live-order code.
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
DEFAULT_CACHE = Path("reports/nse_eod_cache.json")
DEFAULT_OUT = Path("reports/INDICATOR_ACCURACY_SCORECARD.md")
HOLD_DAYS = 10
DELIV_RT_BPS = 31.04  # ~₹620.90 per ₹2L notional (0.1% STT both legs, stamp, DP, spread+slip)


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
        if i >= span - 1 or (span == 200 and i >= 100):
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


def _wilder_atr_adx(highs: list[float], lows: list[float], closes: list[float], period: int = 14) -> tuple[list[float | None], list[float | None], list[float | None], list[float | None]]:
    n = len(closes)
    atr: list[float | None] = [None] * n
    adx: list[float | None] = [None] * n
    dip: list[float | None] = [None] * n
    dim: list[float | None] = [None] * n
    if n <= period * 2:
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
    """Strictly causal weekly HTF trend (-1 Bear, 0 Neutral, +1 Bull) using prior COMPLETED weeks."""
    weeks: list[tuple[int, int]] = []
    wk_close: dict[tuple[int, int], float] = {}
    for d_s, c in zip(dates, closes, strict=False):
        iso = date.fromisoformat(d_s).isocalendar()
        wk = (iso.year, iso.week)
        weeks.append(wk)
        wk_close[wk] = c
    ordered_wks = list(dict.fromkeys(weeks))
    wk_map: dict[tuple[int, int], int] = {}
    completed_closes: list[float] = []
    for wk in ordered_wks:
        # Trend visible during `wk` uses strictly completed weeks prior to `wk`
        if len(completed_closes) >= 10:
            sma5 = sum(completed_closes[-5:]) / 5.0
            sma10 = sum(completed_closes[-10:]) / 10.0
            if sma5 > sma10 * 1.005:
                wk_map[wk] = 1
            elif sma5 < sma10 * 0.995:
                wk_map[wk] = -1
            else:
                wk_map[wk] = 0
        else:
            wk_map[wk] = 0
        completed_closes.append(wk_close[wk])
    return [wk_map[wk] for wk in weeks]


def analyze_symbol(sym: str, series: list[dict[str, Any]]) -> tuple[dict[str, Any] | None, list[dict[str, Any]]]:
    """Return (latest_snapshot, historical_signals_with_10d_outcomes)."""
    if len(series) < 30:
        return None, []
    series = sorted(series, key=lambda r: r["d"])
    dates = [r["d"] for r in series]
    opens = [float(r["o"]) for r in series]
    highs = [float(r["h"]) for r in series]
    lows = [float(r["l"]) for r in series]
    closes = [float(r["c"]) for r in series]
    vols = [float(r["v"]) for r in series]

    e20 = _ema(closes, 20)
    e50 = _ema(closes, 50)
    e200 = _ema(closes, 200)
    rsi = _wilder_rsi(closes, 14)
    atr, adx, dip, dim = _wilder_atr_adx(highs, lows, closes, 14)
    htf = _weekly_htf_dirs(dates, closes)

    events: list[dict[str, Any]] = []
    for i in range(20, len(series)):
        r_v = rsi[i]
        a_v = atr[i]
        avg_v = sum(vols[max(0, i - 20) : i]) / max(1, min(20, i))
        vol_rat = vols[i] / avg_v if avg_v > 0 else 1.0
        ib_prev = highs[i - 1] < highs[i - 2] and lows[i - 1] > lows[i - 2]
        ib_bo_long = ib_prev and closes[i] > highs[i - 1]
        ib_bo_short = ib_prev and closes[i] < lows[i - 1]
        rsi_oversold = r_v is not None and r_v < 30.0
        above_200 = e200[i] is not None and closes[i] > e200[i]
        adx_ok = adx[i] is not None and adx[i] >= 20.0
        di_bull = dip[i] is not None and dim[i] is not None and dip[i] > dim[i]
        htf_lbl = "BULL" if htf[i] == 1 else ("BEAR" if htf[i] == -1 else "NEUT")

        # Record 10d forward outcome if enough future bars exist (strictly causal t+1 open -> t+10 close)
        if i + HOLD_DAYS < len(series) and a_v is not None and a_v > 0:
            ent = opens[i + 1]
            win_low = min(lows[i + 1 : i + HOLD_DAYS + 1])
            final_c = closes[i + HOLD_DAYS]
            ret_bps = (final_c / ent - 1.0) * 10_000.0
            sl2_hit = win_low <= ent - 2.0 * a_v
            ret_sl2_bps = (-2.0 * a_v / ent) * 10_000.0 if sl2_hit else ret_bps

            if rsi_oversold:
                events.append({"rule": "RSI<30 (10d L)", "ret_bps": ret_bps, "net_bps": ret_bps - DELIV_RT_BPS, "net_sl2_bps": ret_sl2_bps - DELIV_RT_BPS})
                if above_200:
                    events.append({"rule": "RSI<30 + >200EMA", "ret_bps": ret_bps, "net_bps": ret_bps - DELIV_RT_BPS, "net_sl2_bps": ret_sl2_bps - DELIV_RT_BPS})
            if ib_bo_long:
                events.append({"rule": "InsideBar BO Long", "ret_bps": ret_bps, "net_bps": ret_bps - DELIV_RT_BPS, "net_sl2_bps": ret_sl2_bps - DELIV_RT_BPS})
                if adx_ok and di_bull:
                    events.append({"rule": "IB BO Long + ADX>=20/+DI", "ret_bps": ret_bps, "net_bps": ret_bps - DELIV_RT_BPS, "net_sl2_bps": ret_sl2_bps - DELIV_RT_BPS})
                if htf[i] == 1:
                    events.append({"rule": "IB BO Long + HTF BULL", "ret_bps": ret_bps, "net_bps": ret_bps - DELIV_RT_BPS, "net_sl2_bps": ret_sl2_bps - DELIV_RT_BPS})
                elif htf[i] == 0:
                    events.append({"rule": "IB BO Long + HTF NEUT", "ret_bps": ret_bps, "net_bps": ret_bps - DELIV_RT_BPS, "net_sl2_bps": ret_sl2_bps - DELIV_RT_BPS})
                if vol_rat >= 1.2:
                    events.append({"rule": "IB BO Long + Vol>=1.2x", "ret_bps": ret_bps, "net_bps": ret_bps - DELIV_RT_BPS, "net_sl2_bps": ret_sl2_bps - DELIV_RT_BPS})
                if adx_ok and di_bull and htf[i] == 1 and above_200 and vol_rat >= 1.2:
                    events.append({"rule": "IB BO Long (ALL MEETH GATES)", "ret_bps": ret_bps, "net_bps": ret_bps - DELIV_RT_BPS, "net_sl2_bps": ret_sl2_bps - DELIV_RT_BPS})
            if ib_bo_short:
                # Track directional accuracy only (retail overnight delivery shorting prohibited)
                events.append({"rule": "IB BO Short (dir-only)", "ret_bps": -ret_bps, "net_bps": -ret_bps - DELIV_RT_BPS, "net_sl2_bps": -ret_bps - DELIV_RT_BPS})

    i = len(series) - 1
    avg_v = sum(vols[max(0, i - 20) : i]) / max(1, min(20, i))
    vol_rat = vols[i] / avg_v if avg_v > 0 else 1.0
    ib_prev = highs[i - 1] < highs[i - 2] and lows[i - 1] > lows[i - 2]
    ib_sig = "IB_BO_LONG" if (ib_prev and closes[i] > highs[i - 1]) else ("IB_BO_SHORT" if (ib_prev and closes[i] < lows[i - 1]) else ("INSIDE_BAR" if highs[i] < highs[i - 1] and lows[i] > lows[i - 1] else "—"))
    htf_lbl = "BULL" if htf[i] == 1 else ("BEAR" if htf[i] == -1 else "NEUT")
    ema_stack = "20>50>200" if (e20[i] and e50[i] and e200[i] and e20[i] > e50[i] > e200[i]) else ("20<50<200" if (e20[i] and e50[i] and e200[i] and e20[i] < e50[i] < e200[i]) else "Mixed")

    if rsi[i] is not None and rsi[i] < 30.0:
        verdict = "RSI<30 LONG"
    elif ib_sig == "IB_BO_LONG" and htf[i] == 0:
        verdict = "WAIT (HTF Neutral)"
    elif ib_sig == "IB_BO_LONG" and htf[i] == -1:
        verdict = "NO-BUY (Counter-HTF)"
    elif ib_sig == "IB_BO_LONG" and (adx[i] is None or adx[i] < 20.0):
        verdict = "NO-BUY (ADX<20 Chop)"
    elif ib_sig == "IB_BO_LONG":
        verdict = "IB BUY (Aligned)"
    else:
        verdict = "NEUTRAL"

    snap = {
        "symbol": sym,
        "date": dates[i],
        "bars": len(series),
        "close": closes[i],
        "rsi_14": round(rsi[i], 1) if rsi[i] is not None else None,
        "adx_14": round(adx[i], 1) if adx[i] is not None else None,
        "di_dir": "+DI" if (dip[i] is not None and dim[i] is not None and dip[i] > dim[i]) else ("-DI" if (dip[i] is not None and dim[i] is not None and dim[i] > dip[i]) else "—"),
        "atr_pct": round(100.0 * atr[i] / closes[i], 2) if atr[i] is not None else None,
        "vol_ratio": round(vol_rat, 2),
        "htf_weekly": htf_lbl,
        "ema_stack": ema_stack,
        "pattern": ib_sig,
        "verdict": verdict,
    }
    return snap, events


def render_scorecard(snaps: list[dict[str, Any]], events: list[dict[str, Any]], latest_date: str | None, errs: list[str]) -> str:
    now_iso = datetime.now(UTC).isoformat()
    lines = [
        "# Automated Technicals & `MEETH` Indicator Accuracy Scorecard",
        "",
        f"- **Updated At (UTC):** `{now_iso}` | **Latest NSE Bhavcopy:** `{latest_date or 'n/a'}`",
        "- **Source:** Official `nsearchives.nseindia.com` CM-UDiFF Bhavcopy EOD (`is_synthetic=False`, zero TradingView login, runs on GitHub cloud while PC is off)",
        f"- **Rules Evaluated:** `10`-trading-day forward outcome (`t+1 open → t+10 close`), net after `~{DELIV_RT_BPS:.2f} bps` NSE equity delivery cost; **`HTF Neutral` fix from `MEETH v27`** applied.",
        "",
        "## 1. Latest Daily Technical Snapshot (`MEETH`-Equivalent EOD Filters)",
        "",
        "| Symbol | Close | `RSI(14)` | `ADX(14)` | `ATR%` | `Vol` | `HTF Wk` | `EMA Stack` | Pattern | Verdict |",
        "| :--- | ---: | ---: | :--- | ---: | ---: | :--- | :--- | :--- | :--- |",
    ]
    for s in sorted(snaps, key=lambda x: x["rsi_14"] if x["rsi_14"] is not None else 999.0):
        rsi_s = f"{s['rsi_14']:.1f}" if s["rsi_14"] is not None else "n/a"
        adx_s = f"{s['adx_14']:.1f} {s['di_dir']}" if s["adx_14"] is not None else "n/a"
        atr_s = f"{s['atr_pct']:.2f}%" if s["atr_pct"] is not None else "n/a"
        lines.append(
            f"| **`{s['symbol']}`** | ₹{s['close']:,.2f} | {rsi_s} | {adx_s} | {atr_s} | {s['vol_ratio']:.2f}x | {s['htf_weekly']} | {s['ema_stack']} | {s['pattern']} | {s['verdict']} |"
        )

    lines.extend([
        "",
        "## 2. Rolling Out-of-Sample Filter Accuracy (Official NSE EOD, `10d` Horizon)",
        "",
        "| Filter / Rule | Samples (`n`) | Gross Win Rate | Net Win Rate (after `31 bps`) | Avg Gross (bps) | Avg Net (bps) | Avg Net w/ `2×ATR` SL (bps) |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ])
    by_rule: dict[str, list[dict[str, Any]]] = {}
    for ev in events:
        by_rule.setdefault(ev["rule"], []).append(ev)
    rule_order = [
        "RSI<30 (10d L)",
        "RSI<30 + >200EMA",
        "InsideBar BO Long",
        "IB BO Long + ADX>=20/+DI",
        "IB BO Long + HTF BULL",
        "IB BO Long + HTF NEUT",
        "IB BO Long + Vol>=1.2x",
        "IB BO Long (ALL MEETH GATES)",
        "IB BO Short (dir-only)",
    ]
    for rk in rule_order:
        rs = by_rule.get(rk, [])
        if not rs:
            lines.append(f"| `{rk}` | 0 | — | — | — | — | — |")
            continue
        n = len(rs)
        g_wr = 100.0 * sum(1 for x in rs if x["ret_bps"] > 0) / n
        n_wr = 100.0 * sum(1 for x in rs if x["net_bps"] > 0) / n
        avg_g = sum(x["ret_bps"] for x in rs) / n
        avg_n = sum(x["net_bps"] for x in rs) / n
        avg_sl = sum(x["net_sl2_bps"] for x in rs) / n
        lines.append(f"| `{rk}` | {n} | {g_wr:.1f}% | {n_wr:.1f}% | {avg_g:+.1f} | {avg_n:+.1f} | {avg_sl:+.1f} |")

    if errs:
        lines.extend(["", f"- **Fetch Warnings (`{len(errs)}`):** `{errs[:5]}`"])
    lines.extend([
        "",
        "## Honest Note",
        "- This scorecard measures **daily EOD** versions of `MEETH`'s technical filters (no intraday `1m`/`5m` bars or `BTCUSD` feed) — use it to compare which filters genuinely raise hit rate vs add chop before editing Pine Script.",
        "- Paper-trading research only; `IB BO Short (dir-only)` measures direction because retail overnight shorting is prohibited without SLBM.",
    ])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Update NSE EOD technicals & MEETH filter scorecard.")
    parser.add_argument("--cache", type=Path, default=DEFAULT_CACHE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--as-of", type=str, default=None)
    args = parser.parse_args()

    cache = json.loads(args.cache.read_text(encoding="utf-8"))
    by_sym: dict[str, list[dict[str, Any]]] = cache["symbols"]
    sym_set = set(by_sym.keys())

    all_dates = [r["d"] for lst in by_sym.values() for r in lst]
    last_cached = date.fromisoformat(max(all_dates)) if all_dates else date(2026, 12, 24)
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
            pytime.sleep(0.4)
        cur += timedelta(days=1)

    # Keep rolling max 360 trading days per symbol so repo stays compact
    for sym in list(by_sym.keys()):
        by_sym[sym] = sorted(by_sym[sym], key=lambda r: r["d"])[-360:]

    snaps: list[dict[str, Any]] = []
    events: list[dict[str, Any]] = []
    for sym in sorted(by_sym.keys()):
        sp, evs = analyze_symbol(sym, by_sym[sym])
        if sp is not None:
            snaps.append(sp)
        events.extend(evs)

    latest_date = max((s["date"] for s in snaps), default=None)
    cache["updated_at_utc"] = datetime.now(UTC).isoformat()
    args.cache.parent.mkdir(parents=True, exist_ok=True)
    args.cache.write_text(json.dumps(cache, separators=(",", ":")), encoding="utf-8")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render_scorecard(snaps, events, latest_date, errs), encoding="utf-8")
    print(f"SCORECARD_OK: syms={len(snaps)} events={len(events)} latest={latest_date} errs={len(errs)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
