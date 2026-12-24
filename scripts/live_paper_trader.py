"""Stdlib-only real-time / delayed NSE 5m paper trader with guarded self-learning loop.

- PAPER-TRADING ONLY: zero live order endpoints anywhere; order attributes raise
  LiveOrderForbiddenError.
- Data provider priority:
    1. Official ₹0 Upstox v3 REST (when UPSTOX_ACCESS_TOKEN is set in env and valid).
    2. Keyless ₹0 Yahoo Finance v8 .NS 5m bars (personal research only; ALWAYS flagged with
       UNOFFICIAL_DELAYED_FEED_WARNING — never misrepresented as exchange real-time).
- Exact statutory NSE cash-equity intraday costs matching src/india_intraday/costs/india_equity.py
  and hard non-overridable RiskEngine limits matching configs/default.yaml.
- Shadow-trades C0_NO_TRADE, C1_ORB_TREND, C2_VWAP_MEAN_REV, and C3_ONLINE_LOGISTIC on every
  live 5m bar. Post-close (`learn`), refits C3 on rolling 60d real 5m bars with purged/embargoed
  validation, computes Brier/ECE/PSI drift, diagnoses trade failure modes, and updates the
  paper-only Champion ONLY when strict cost-adjusted OOS promotion gates pass (with full rollback).
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import json
import math
import os
import sys
import time as pytime
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass, field
from datetime import UTC, date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Any

IST_TZ = timezone(timedelta(hours=5, minutes=30), name="IST")

# Core liquid NIFTY 50 leaders spanning all major sectors (keeps keyless polling fast & polite)
CORE_15_SYMBOLS: tuple[str, ...] = (
    "RELIANCE",
    "HDFCBANK",
    "ICICIBANK",
    "INFY",
    "TCS",
    "ITC",
    "LT",
    "BHARTIARTL",
    "SBIN",
    "AXISBANK",
    "KOTAKBANK",
    "M&M",
    "SUNPHARMA",
    "ADANIENT",
    "INDUSINDBK",
)

# Non-overridable RiskEngine & cost constants matching configs/default.yaml
INITIAL_CAPITAL_INR = 1_000_000.0
MAX_RISK_PER_TRADE_PCT = 0.005
MAX_DAILY_LOSS_PCT = 0.02
MAX_DRAWDOWN_PCT = 0.10
MAX_OPEN_POSITIONS = 5
MAX_SYMBOL_EXPOSURE_PCT = 0.20
MAX_SECTOR_EXPOSURE_PCT = 0.40
MAX_BAR_PARTICIPATION = 0.10
DEFAULT_HALF_SPREAD_BPS = 3.0
SLIPPAGE_K = 0.25

SESSION_OPEN_IST = time(9, 15, 0)
ORB_END_IST = time(9, 30, 0)
NO_NEW_ENTRY_AFTER_IST = time(14, 55, 0)
SQUARE_OFF_IST = time(15, 15, 0)
LAST_BAR_OPEN_IST = time(15, 25, 0)
POST_CLOSE_LEARN_IST = time(15, 35, 0)
BAR_MINUTES = 5
HORIZON_BARS = 6  # 30 minutes forward triple-barrier / return label
EMBARGO_BARS = 6

FEATURE_COLS: tuple[str, ...] = (
    "ret_1",
    "ret_3",
    "ret_6",
    "rsi_14",
    "vwap_z",
    "atr_pct",
    "vol_ratio",
    "orb_pos",
    "body_pct",
    "tod_frac",
    "adx_14",
    "di_diff",
)

DEFAULT_CACHE = Path("reports/nse_eod_cache.json")
DEFAULT_STATE = Path("reports/live_paper_state.json")
DEFAULT_REPORT = Path("reports/LIVE_PAPER_TRADING_STATUS.md")
DEFAULT_MODEL_DIR = Path("reports/live_paper_models")
DEFAULT_ACTIVE_MODEL = DEFAULT_MODEL_DIR / "active_model.json"
DEFAULT_HISTORY = DEFAULT_MODEL_DIR / "history.json"

_FORBIDDEN_ORDER_ATTRS = frozenset(
    {
        "place_order",
        "modify_order",
        "cancel_order",
        "placeorder",
        "modifyorder",
        "cancelorder",
        "place_gtt",
        "exit_position",
        "convert_position",
        "orderapi",
        "place_multi_order",
        "cancel_all_orders",
        "create_order",
        "execute_order",
    }
)


class LiveOrderForbiddenError(RuntimeError):
    """Raised whenever any live order placement/modification/cancellation path is accessed."""


def _guard_forbidden(cls_name: str, item: str) -> None:
    if item.lower() in _FORBIDDEN_ORDER_ATTRS:
        raise LiveOrderForbiddenError(
            f"Live order attribute '{item}' is strictly forbidden on {cls_name} (paper-only)."
        )


def compute_intraday_leg_cost(
    side: str,
    notional_inr: float,
    half_spread_bps: float = DEFAULT_HALF_SPREAD_BPS,
    slippage_bps: float = 0.0,
) -> dict[str, float]:
    """Exact NSE cash-equity intraday leg cost matching src/india_intraday/costs/india_equity.py."""
    if notional_inr <= 0.0:
        return {
            "brokerage": 0.0,
            "stt": 0.0,
            "exchange_tx": 0.0,
            "ipft": 0.0,
            "sebi_fee": 0.0,
            "stamp_duty": 0.0,
            "gst": 0.0,
            "half_spread": 0.0,
            "slippage": 0.0,
            "total": 0.0,
        }
    brokerage = round(min(20.0, 0.0003 * notional_inr), 2)
    stt = round(0.00025 * notional_inr, 2) if side == "SELL" else 0.0
    exchange_tx = round(0.000030699 * notional_inr, 2)
    ipft = round(0.00000001 * notional_inr, 2)
    sebi_fee = round(0.000001 * notional_inr, 2)
    stamp_duty = round(0.00003 * notional_inr, 2) if side == "BUY" else 0.0
    gst = round(0.18 * (brokerage + exchange_tx + ipft + sebi_fee), 2)
    half_spread = (max(0.0, half_spread_bps) / 10_000.0) * notional_inr
    slippage = (max(0.0, slippage_bps) / 10_000.0) * notional_inr
    total = brokerage + stt + exchange_tx + ipft + sebi_fee + stamp_duty + gst + half_spread + slippage
    return {
        "brokerage": brokerage,
        "stt": stt,
        "exchange_tx": exchange_tx,
        "ipft": ipft,
        "sebi_fee": sebi_fee,
        "stamp_duty": stamp_duty,
        "gst": gst,
        "half_spread": round(half_spread, 4),
        "slippage": round(slippage, 4),
        "total": round(total, 4),
    }


def compute_impact_slippage_bps(qty: int, bar_volume: float, bar_vol_frac: float) -> float:
    if qty <= 0 or bar_vol_frac <= 0.0:
        return 0.0
    participation = 1.0 if bar_volume <= 0.0 else float(qty) / float(bar_volume)
    return float(SLIPPAGE_K * bar_vol_frac * math.sqrt(participation) * 10_000.0)


def estimate_rt_cost_bps(notional_inr: float = 200_000.0) -> float:
    buy_c = compute_intraday_leg_cost("BUY", notional_inr)["total"]
    sell_c = compute_intraday_leg_cost("SELL", notional_inr)["total"]
    return ((buy_c + sell_c) / max(1.0, notional_inr)) * 10_000.0


@dataclass
class Bar5m:
    symbol: str
    ts_utc: str  # ISO-8601 bar OPEN timestamp in UTC
    open: float
    high: float
    low: float
    close: float
    volume: float
    source: str

    def open_dt(self) -> datetime:
        return datetime.fromisoformat(self.ts_utc).astimezone(UTC)

    def pub_dt(self) -> datetime:
        return self.open_dt() + timedelta(minutes=BAR_MINUTES)

    def ist_dt(self) -> datetime:
        return self.open_dt().astimezone(IST_TZ)


class YahooV8DelayedProvider:
    """Keyless ₹0 Yahoo Finance v8 .NS 5m bar fetcher (unofficial, personal research only)."""

    name = "yahoo_v8_delayed_unofficial"
    warning = "UNOFFICIAL_DELAYED_FEED_WARNING"

    def __getattr__(self, item: str) -> Any:
        _guard_forbidden(self.__class__.__name__, item)
        raise AttributeError(f"'{self.__class__.__name__}' object has no attribute '{item}'")

    def fetch_5m(
        self,
        symbol: str,
        *,
        range_str: str = "5d",
        now_utc: datetime | None = None,
        timeout: float = 15.0,
    ) -> list[Bar5m]:
        ref_now = (now_utc or datetime.now(UTC)).astimezone(UTC)
        ticker = urllib.parse.quote(f"{symbol}.NS", safe="")
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?range={range_str}&interval=5m"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                raise RuntimeError(f"HTTP {resp.status} for {symbol}")
            payload = json.loads(resp.read().decode("utf-8", errors="replace"))

        results = payload.get("chart", {}).get("result") or []
        if not results:
            return []
        res = results[0]
        timestamps = res.get("timestamp") or []
        quotes = (res.get("indicators", {}).get("quote") or [{}])[0]
        opens = quotes.get("open") or []
        highs = quotes.get("high") or []
        lows = quotes.get("low") or []
        closes = quotes.get("close") or []
        vols = quotes.get("volume") or []

        bars: dict[str, Bar5m] = {}
        for i, ts_raw in enumerate(timestamps):
            if ts_raw is None or i >= len(closes):
                continue
            o, h, lo, c, v = opens[i], highs[i], lows[i], closes[i], vols[i]
            if any(x is None for x in (o, h, lo, c)):
                continue
            o_f, h_f, lo_f, c_f = float(o), float(h), float(lo), float(c)
            v_f = float(v or 0.0)
            if not all(math.isfinite(x) for x in (o_f, h_f, lo_f, c_f, v_f)):
                continue
            if min(o_f, h_f, lo_f, c_f) <= 0.0 or v_f <= 0.0:
                continue
            open_dt = datetime.fromtimestamp(float(ts_raw), tz=UTC)
            ist_dt = open_dt.astimezone(IST_TZ)
            t_ist = ist_dt.time()
            if ist_dt.weekday() >= 5 or t_ist < SESSION_OPEN_IST or t_ist > LAST_BAR_OPEN_IST:
                continue
            # Strictly exclude incomplete forming bar
            if open_dt + timedelta(minutes=BAR_MINUTES) > ref_now:
                continue
            ts_iso = open_dt.isoformat()
            bars[ts_iso] = Bar5m(
                symbol=symbol,
                ts_utc=ts_iso,
                open=round(o_f, 2),
                high=round(max(h_f, o_f, c_f), 2),
                low=round(min(lo_f, o_f, c_f), 2),
                close=round(c_f, 2),
                volume=round(v_f, 0),
                source=self.name,
            )
        return [bars[k] for k in sorted(bars.keys())]


class UpstoxV3ReadOnlyProvider:
    """Official ₹0 Upstox v3 REST market-data-only provider (stdlib only, zero orders)."""

    name = "upstox_v3_realtime"
    warning = ""
    _INSTRUMENTS_URL = "https://assets.upstox.com/market-quote/instruments/exchange/NSE.csv.gz"
    _V3_BASE = "https://api.upstox.com/v3"
    _V2_BASE = "https://api.upstox.com/v2"

    def __init__(self, access_token: str) -> None:
        self._token = access_token.strip()
        self._key_map: dict[str, str] = {}

    def __getattr__(self, item: str) -> Any:
        _guard_forbidden(self.__class__.__name__, item)
        raise AttributeError(f"'{self.__class__.__name__}' object has no attribute '{item}'")

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self._token}", "Accept": "application/json"}

    def health_ok(self, timeout: float = 10.0) -> tuple[bool, str]:
        if not self._token:
            return False, "UPSTOX_ACCESS_TOKEN_MISSING"
        req = urllib.request.Request(f"{self._V2_BASE}/user/profile", headers=self._headers())
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return (resp.status == 200, "OK" if resp.status == 200 else f"HTTP_{resp.status}")
        except urllib.error.HTTPError as exc:
            return False, f"UPSTOX_AUTH_HTTP_{exc.code}"
        except Exception as exc:
            return False, f"UPSTOX_ERR_{type(exc).__name__}"

    def _ensure_keys(self, timeout: float = 20.0) -> dict[str, str]:
        if self._key_map:
            return self._key_map
        req = urllib.request.Request(self._INSTRUMENTS_URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = gzip.decompress(resp.read()).decode("utf-8", errors="replace")
        mapping: dict[str, str] = {}
        for row in csv.DictReader(io.StringIO(raw)):
            if (row.get("exchange") or "").upper() == "NSE_EQ" and (row.get("instrument_type") or "").upper() == "EQ":
                sym = (row.get("tradingsymbol") or "").strip().upper()
                key = (row.get("instrument_key") or "").strip()
                if sym and key:
                    mapping[sym] = key
        self._key_map = mapping
        return mapping

    def fetch_5m(
        self,
        symbol: str,
        *,
        range_str: str = "5d",
        now_utc: datetime | None = None,
        timeout: float = 15.0,
    ) -> list[Bar5m]:
        ref_now = (now_utc or datetime.now(UTC)).astimezone(UTC)
        ikey = self._ensure_keys().get(symbol.upper())
        if not ikey:
            raise RuntimeError(f"Instrument key not found for {symbol}")
        enc = urllib.parse.quote(ikey, safe="")
        days = 60 if "60" in range_str else 7
        chunks: list[str] = []
        end_d = ref_now.astimezone(IST_TZ).date()
        start_d = end_d - timedelta(days=days)
        cur_end = end_d
        while cur_end >= start_d:
            cur_start = max(start_d, cur_end - timedelta(days=25))
            chunks.append(f"{self._V3_BASE}/historical-candle/{enc}/minutes/5/{cur_end.isoformat()}/{cur_start.isoformat()}")
            cur_end = cur_start - timedelta(days=1)
        chunks.append(f"{self._V3_BASE}/historical-candle/intraday/{enc}/minutes/5")

        bars: dict[str, Bar5m] = {}
        for url in chunks:
            req = urllib.request.Request(url, headers=self._headers())
            try:
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    candles = json.loads(resp.read().decode("utf-8")).get("data", {}).get("candles", [])
            except urllib.error.HTTPError as exc:
                if exc.code == 404:
                    continue
                raise
            for row in candles:
                open_dt = datetime.fromisoformat(str(row[0])).astimezone(UTC)
                ist_dt = open_dt.astimezone(IST_TZ)
                if ist_dt.weekday() >= 5 or ist_dt.time() < SESSION_OPEN_IST or ist_dt.time() > LAST_BAR_OPEN_IST:
                    continue
                if open_dt + timedelta(minutes=BAR_MINUTES) > ref_now:
                    continue
                o_f, h_f, lo_f, c_f, v_f = map(float, row[1:6])
                if not all(math.isfinite(x) for x in (o_f, h_f, lo_f, c_f, v_f)) or min(o_f, h_f, lo_f, c_f) <= 0.0 or v_f <= 0.0:
                    continue
                ts_iso = open_dt.isoformat()
                bars[ts_iso] = Bar5m(
                    symbol=symbol,
                    ts_utc=ts_iso,
                    open=round(o_f, 2),
                    high=round(max(h_f, o_f, c_f), 2),
                    low=round(min(lo_f, o_f, c_f), 2),
                    close=round(c_f, 2),
                    volume=round(v_f, 0),
                    source=self.name,
                )
            pytime.sleep(0.1)
        return [bars[k] for k in sorted(bars.keys())]


def select_provider() -> tuple[Any, list[str]]:
    """Prefer official ₹0 Upstox v3 when UPSTOX_ACCESS_TOKEN is valid; else warn & use Yahoo v8."""
    warnings: list[str] = []
    token = os.getenv("UPSTOX_ACCESS_TOKEN", "").strip()
    if token:
        upstox = UpstoxV3ReadOnlyProvider(token)
        ok, msg = upstox.health_ok()
        if ok:
            return upstox, warnings
        warnings.append(f"UPSTOX_FALLBACK:{msg}")
    else:
        warnings.append("UPSTOX_TOKEN_MISSING")
    yahoo = YahooV8DelayedProvider()
    warnings.append(yahoo.warning)
    return yahoo, warnings


def compute_5m_features(bars: list[Bar5m]) -> list[dict[str, Any]]:
    """Compute strictly causal 5m intraday features per bar (zero look-ahead)."""
    s = sorted(bars, key=lambda b: b.ts_utc)
    n = len(s)
    if n == 0:
        return []

    out: list[dict[str, Any]] = []
    avg_g = 0.0
    avg_l = 0.0
    atr = 0.0
    s_tr = 0.0
    s_p = 0.0
    s_m = 0.0
    dxs: list[float] = []
    adx = 0.0
    period = 14

    cur_day: date | None = None
    cum_pv = 0.0
    cum_v = 0.0
    orb_hi = -1.0
    orb_lo = float("inf")
    orb_count = 0

    for i, b in enumerate(s):
        ist_dt = b.ist_dt()
        d_ist = ist_dt.date()
        if cur_day != d_ist:
            cur_day = d_ist
            cum_pv = 0.0
            cum_v = 0.0
            orb_hi = -1.0
            orb_lo = float("inf")
            orb_count = 0

        typ = (b.high + b.low + b.close) / 3.0
        cum_pv += typ * b.volume
        cum_v += b.volume
        vwap = (cum_pv / cum_v) if cum_v > 0.0 else b.close

        if ist_dt.time() < ORB_END_IST:
            orb_hi = max(orb_hi, b.high)
            orb_lo = min(orb_lo, b.low)
            orb_count += 1

        if i == 0:
            tr = b.high - b.low
            pdm = 0.0
            mdm = 0.0
            gain = 0.0
            loss = 0.0
        else:
            prev = s[i - 1]
            diff = b.close - prev.close
            gain = max(0.0, diff)
            loss = max(0.0, -diff)
            tr = max(b.high - b.low, abs(b.high - prev.close), abs(b.low - prev.close))
            up = b.high - prev.high
            dn = prev.low - b.low
            pdm = up if (up > dn and up > 0.0) else 0.0
            mdm = dn if (dn > up and dn > 0.0) else 0.0

        dip = 0.0
        dim = 0.0
        rsi = 50.0
        if i <= period and i > 0:
            avg_g = (avg_g * (i - 1) + gain) / i
            avg_l = (avg_l * (i - 1) + loss) / i
            s_tr += tr
            s_p += pdm
            s_m += mdm
            if i == period:
                atr = s_tr / period
                rsi = 100.0 if avg_l == 0.0 else 100.0 - 100.0 / (1.0 + avg_g / avg_l)
        elif i > period:
            avg_g = (avg_g * (period - 1) + gain) / period
            avg_l = (avg_l * (period - 1) + loss) / period
            rsi = 100.0 if avg_l == 0.0 else 100.0 - 100.0 / (1.0 + avg_g / avg_l)
            s_tr = s_tr - s_tr / period + tr
            s_p = s_p - s_p / period + pdm
            s_m = s_m - s_m / period + mdm
            atr = s_tr / period

        if i >= period and s_tr > 1e-12:
            dip = 100.0 * s_p / s_tr
            dim = 100.0 * s_m / s_tr
            dx = 100.0 * abs(dip - dim) / (dip + dim) if (dip + dim) > 1e-12 else 0.0
            dxs.append(dx)
            if len(dxs) == period:
                adx = sum(dxs) / period
            elif len(dxs) > period:
                adx = (adx * (period - 1) + dx) / period

        def _ret(k: int, idx: int = i) -> float:
            if idx < k or s[idx - k].close <= 0.0:
                return 0.0
            return (s[idx].close / s[idx - k].close) - 1.0

        vol_win = [s[j].volume for j in range(max(0, i - 20), i)]
        avg_vol = (sum(vol_win) / len(vol_win)) if vol_win else b.volume
        vol_ratio = (b.volume / avg_vol) if avg_vol > 0.0 else 1.0
        eff_atr = atr if atr > 1e-9 else max(b.high - b.low, b.close * 0.002)
        orb_span = orb_hi - orb_lo
        orb_pos = ((b.close - orb_lo) / orb_span - 0.5) if (orb_count >= 1 and orb_span > 1e-6) else 0.0
        orb_pos = max(-5.0, min(5.0, orb_pos))
        rng = max(b.high - b.low, 1e-6)
        mins_from_open = (ist_dt.hour * 60 + ist_dt.minute) - (9 * 60 + 15)
        tod_frac = max(0.0, min(1.0, mins_from_open / 375.0))

        # Ready only after indicator warmup
        ready = i >= 28 and atr > 0.0
        out.append(
            {
                "symbol": b.symbol,
                "ts_utc": b.ts_utc,
                "ist_date": d_ist.isoformat(),
                "ist_time": ist_dt.strftime("%H:%M:%S"),
                "bar": b,
                "ready": ready,
                "vwap": vwap,
                "atr_14": eff_atr,
                "orb_ready": orb_count >= 2 and ist_dt.time() >= ORB_END_IST and orb_span > 1e-6,
                "orb_hi": orb_hi,
                "orb_lo": orb_lo,
                "features": {
                    "ret_1": _ret(1),
                    "ret_3": _ret(3),
                    "ret_6": _ret(6),
                    "rsi_14": rsi,
                    "vwap_z": max(-6.0, min(6.0, (b.close - vwap) / eff_atr)),
                    "atr_pct": eff_atr / max(b.close, 1e-6),
                    "vol_ratio": max(0.0, min(10.0, vol_ratio)),
                    "orb_pos": orb_pos,
                    "body_pct": (b.close - b.open) / rng,
                    "tod_frac": tod_frac,
                    "adx_14": adx,
                    "di_diff": (dip - dim) / 100.0,
                },
            }
        )
    return out


def _sigmoid(z: float) -> float:
    if z >= 35.0:
        return 1.0
    if z <= -35.0:
        return 0.0
    return 1.0 / (1.0 + math.exp(-z))


def _solve_linear_system(a: list[list[float]], b: list[float]) -> list[float]:
    """Simple Gaussian elimination with partial pivoting for small Ridge (d x d) systems."""
    m = len(b)
    mat = [list(a[i]) + [b[i]] for i in range(m)]
    for col in range(m):
        pivot = max(range(col, m), key=lambda r: abs(mat[r][col]))
        mat[col], mat[pivot] = mat[pivot], mat[col]
        if abs(mat[col][col]) < 1e-12:
            mat[col][col] = 1e-12
        inv = 1.0 / mat[col][col]
        for j in range(col, m + 1):
            mat[col][j] *= inv
        for r in range(m):
            if r == col:
                continue
            factor = mat[r][col]
            if abs(factor) > 0.0:
                for j in range(col, m + 1):
                    mat[r][j] -= factor * mat[col][j]
    return [mat[i][m] for i in range(m)]


def canonical_model_sha(payload: dict[str, Any]) -> str:
    clean = {k: v for k, v in payload.items() if k != "sha256"}
    raw = json.dumps(clean, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


@dataclass
class LinearDualHeadModel:
    """Pure-stdlib L2 Logistic + Ridge dual-head model with conformal residual quantile."""

    model_id: str
    feature_cols: list[str]
    means: list[float]
    stds: list[float]
    w_cls: list[float]
    b_cls: float
    w_reg: list[float]
    b_reg: float
    q_abs_bps: float
    trained_at_utc: str
    n_train: int
    n_cal: int
    ref_probs: list[float] = field(default_factory=list)
    sha256: str = ""

    def _transform(self, feat: dict[str, float]) -> list[float]:
        out: list[float] = []
        for col, mu, sd in zip(self.feature_cols, self.means, self.stds, strict=False):
            val = float(feat.get(col, mu))
            if not math.isfinite(val):
                val = mu
            out.append(max(-6.0, min(6.0, (val - mu) / max(sd, 1e-6))))
        return out

    def predict(self, feat: dict[str, float]) -> tuple[float, float, float]:
        x = self._transform(feat)
        z = self.b_cls + sum(w * xi for w, xi in zip(self.w_cls, x, strict=False))
        prob_up = _sigmoid(z)
        exp_bps = self.b_reg + sum(w * xi for w, xi in zip(self.w_reg, x, strict=False))
        return prob_up, exp_bps, self.q_abs_bps

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["sha256"] = canonical_model_sha(d)
        self.sha256 = d["sha256"]
        return d

    @classmethod
    def from_dict(cls, data: dict[str, Any], *, verify_sha: bool = True) -> LinearDualHeadModel:
        if verify_sha and data.get("sha256"):
            expected = str(data["sha256"])
            actual = canonical_model_sha(data)
            if actual != expected:
                raise ValueError(f"Model SHA256 mismatch: expected {expected}, got {actual}")
        return cls(**{k: data[k] for k in cls.__dataclass_fields__ if k in data})

    @classmethod
    def fit(
        cls,
        rows: list[tuple[dict[str, float], float]],
        *,
        model_id: str,
        feature_cols: list[str] | None = None,
        l2_cls: float = 0.05,
        l2_reg: float = 25.0,
        lr: float = 0.15,
        epochs: int = 80,
        conformal_alpha: float = 0.20,
    ) -> LinearDualHeadModel:
        """Fit strictly causally with chronological 80/20 conformal calibration split + embargo."""
        cols = list(feature_cols or FEATURE_COLS)
        n = len(rows)
        if n < 40:
            raise ValueError(f"Need >=40 samples to fit LinearDualHeadModel, got {n}")
        split = max(20, int(n * 0.80))
        cal_start = min(n - 5, split + EMBARGO_BARS)
        tr_rows = rows[:split]
        cal_rows = rows[cal_start:] if cal_start < n - 3 else rows[split:]

        d = len(cols)
        means = [sum(float(r[0][c]) for r in tr_rows) / len(tr_rows) for c in cols]
        stds = []
        for j, c in enumerate(cols):
            var = sum((float(r[0][c]) - means[j]) ** 2 for r in tr_rows) / max(1, len(tr_rows) - 1)
            stds.append(max(math.sqrt(var), 1e-6))

        def _xmat(subset: list[tuple[dict[str, float], float]]) -> list[list[float]]:
            return [
                [max(-6.0, min(6.0, (float(r[0][c]) - means[j]) / stds[j])) for j, c in enumerate(cols)]
                for r in subset
            ]

        x_tr = _xmat(tr_rows)
        y_ret = [float(r[1]) for r in tr_rows]
        y_bin = [1.0 if rv > 0.0 else 0.0 for rv in y_ret]

        # Batch L2 Logistic Regression (deterministic)
        w_cls = [0.0] * d
        b_cls = 0.0
        inv_n = 1.0 / len(x_tr)
        for _ in range(epochs):
            g_w = [0.0] * d
            g_b = 0.0
            for xi, yi in zip(x_tr, y_bin, strict=False):
                err = _sigmoid(b_cls + sum(w * xj for w, xj in zip(w_cls, xi, strict=False))) - yi
                g_b += err
                for j in range(d):
                    g_w[j] += err * xi[j]
            b_cls -= lr * g_b * inv_n
            for j in range(d):
                w_cls[j] -= lr * (g_w[j] * inv_n + l2_cls * w_cls[j])

        # Exact L2 Ridge Regression with intercept (d+1 system)
        xtx = [[0.0] * (d + 1) for _ in range(d + 1)]
        xty = [0.0] * (d + 1)
        for xi, yi in zip(x_tr, y_ret, strict=False):
            aug = xi + [1.0]
            for r_i in range(d + 1):
                xty[r_i] += aug[r_i] * yi
                for c_i in range(d + 1):
                    xtx[r_i][c_i] += aug[r_i] * aug[c_i]
        for j in range(d):
            xtx[j][j] += l2_reg
        xtx[d][d] += 1e-6
        sol = _solve_linear_system(xtx, xty)
        w_reg = sol[:d]
        b_reg = sol[d]

        # Split-conformal residual quantile on purged calibration slice
        x_cal = _xmat(cal_rows)
        residuals: list[float] = []
        ref_probs: list[float] = []
        for xi, (_, y_true) in zip(x_cal, cal_rows, strict=False):
            p_u = _sigmoid(b_cls + sum(w * xj for w, xj in zip(w_cls, xi, strict=False)))
            pred_bps = b_reg + sum(w * xj for w, xj in zip(w_reg, xi, strict=False))
            residuals.append(abs(float(y_true) - pred_bps))
            ref_probs.append(round(p_u, 5))
        residuals.sort()
        q_idx = min(len(residuals) - 1, max(0, int(math.ceil((1.0 - conformal_alpha) * len(residuals))) - 1))
        q_abs = float(residuals[q_idx]) if residuals else 100.0

        if len(ref_probs) > 250:
            step = len(ref_probs) / 250.0
            sampled_probs = [ref_probs[min(len(ref_probs) - 1, int(k * step))] for k in range(250)]
        else:
            sampled_probs = ref_probs

        m = cls(
            model_id=model_id,
            feature_cols=cols,
            means=[round(v, 8) for v in means],
            stds=[round(v, 8) for v in stds],
            w_cls=[round(v, 8) for v in w_cls],
            b_cls=round(b_cls, 8),
            w_reg=[round(v, 8) for v in w_reg],
            b_reg=round(b_reg, 8),
            q_abs_bps=round(q_abs, 4),
            trained_at_utc=datetime.now(UTC).isoformat(),
            n_train=len(tr_rows),
            n_cal=len(cal_rows),
            ref_probs=sampled_probs,
        )
        m.to_dict()
        return m


def compute_brier_and_ece(y_true: list[float], y_prob: list[float], bins: int = 10) -> tuple[float, float]:
    n = len(y_true)
    if n == 0:
        return 0.0, 0.0
    brier = sum((p - y) ** 2 for y, p in zip(y_true, y_prob, strict=False)) / n
    ece = 0.0
    for b_i in range(bins):
        lo = b_i / bins
        hi = (b_i + 1) / bins
        idxs = [i for i, p in enumerate(y_prob) if (lo <= p <= hi if b_i == bins - 1 else lo <= p < hi)]
        if idxs:
            acc = sum(y_true[i] for i in idxs) / len(idxs)
            conf = sum(y_prob[i] for i in idxs) / len(idxs)
            ece += (len(idxs) / n) * abs(acc - conf)
    return float(brier), float(ece)


def compute_psi(expected: list[float], actual: list[float], bins: int = 8) -> float:
    if len(expected) < 4 or len(actual) < 4:
        return 0.0
    se = sorted(expected)
    edges = sorted({se[min(len(se) - 1, int(len(se) * k / bins))] for k in range(1, bins)})
    if not edges:
        return 0.0

    def _hist(arr: list[float]) -> list[float]:
        cnts = [0] * (len(edges) + 1)
        for v in arr:
            idx = 0
            while idx < len(edges) and v >= edges[idx]:
                idx += 1
            cnts[idx] += 1
        eps = 1e-6
        pcts = [max(eps, c / len(arr)) for c in cnts]
        tot = sum(pcts)
        return [p / tot for p in pcts]

    ep = _hist(expected)
    ap = _hist(actual)
    return float(max(0.0, sum((a - e) * math.log(a / e) for e, a in zip(ep, ap, strict=False))))


def evaluate_strategy_signal(
    strategy_id: str,
    row: dict[str, Any],
    *,
    rt_cost_bps: float,
    model: LinearDualHeadModel | None = None,
) -> dict[str, Any]:
    """Return {'side': 'LONG'|'SHORT'|None, 'score': float, 'sl_dist': float, 'tp_dist': float, 'reason': str, 'prob_up': float, 'exp_bps': float}."""
    if not row["ready"] or strategy_id == "C0_NO_TRADE":
        return {"side": None, "score": 0.0, "sl_dist": 0.0, "tp_dist": 0.0, "reason": "NO_TRADE", "prob_up": 0.5, "exp_bps": 0.0}

    b: Bar5m = row["bar"]
    f = row["features"]
    atr = float(row["atr_14"])

    if strategy_id == "C1_ORB_TREND":
        if row["orb_ready"] and f["adx_14"] >= 20.0 and f["vol_ratio"] >= 1.2:
            if b.close > row["orb_hi"] and f["di_diff"] > 0.0:
                return {"side": "LONG", "score": f["adx_14"], "sl_dist": 1.5 * atr, "tp_dist": 2.5 * atr, "reason": "ORB_BO_LONG", "prob_up": 0.55, "exp_bps": 15.0}
            if b.close < row["orb_lo"] and f["di_diff"] < 0.0:
                return {"side": "SHORT", "score": f["adx_14"], "sl_dist": 1.5 * atr, "tp_dist": 2.5 * atr, "reason": "ORB_BO_SHORT", "prob_up": 0.45, "exp_bps": -15.0}
        return {"side": None, "score": 0.0, "sl_dist": 0.0, "tp_dist": 0.0, "reason": "WAIT_ORB", "prob_up": 0.5, "exp_bps": 0.0}

    if strategy_id == "C2_VWAP_MEAN_REV":
        if f["adx_14"] < 25.0:
            dist_vwap = abs(b.close - float(row["vwap"]))
            if f["vwap_z"] <= -1.5 and f["rsi_14"] < 32.0:
                return {"side": "LONG", "score": abs(f["vwap_z"]), "sl_dist": 1.5 * atr, "tp_dist": max(1.0 * atr, dist_vwap), "reason": "VWAP_MR_LONG", "prob_up": 0.55, "exp_bps": 15.0}
            if f["vwap_z"] >= 1.5 and f["rsi_14"] > 68.0:
                return {"side": "SHORT", "score": abs(f["vwap_z"]), "sl_dist": 1.5 * atr, "tp_dist": max(1.0 * atr, dist_vwap), "reason": "VWAP_MR_SHORT", "prob_up": 0.45, "exp_bps": -15.0}
        return {"side": None, "score": 0.0, "sl_dist": 0.0, "tp_dist": 0.0, "reason": "WAIT_MR", "prob_up": 0.5, "exp_bps": 0.0}

    if strategy_id == "C3_ONLINE_LOGISTIC" and model is not None:
        prob_up, exp_bps, q_abs = model.predict(f)
        if prob_up > 0.5 and exp_bps > 0.0:
            if (exp_bps - q_abs) > rt_cost_bps:
                return {"side": "LONG", "score": exp_bps - q_abs, "sl_dist": 1.5 * atr, "tp_dist": 2.0 * atr, "reason": "ML_EDGE_LONG", "prob_up": prob_up, "exp_bps": exp_bps}
            return {"side": None, "score": 0.0, "sl_dist": 0.0, "tp_dist": 0.0, "reason": "BELOW_COST_UNCERT", "prob_up": prob_up, "exp_bps": exp_bps}
        if prob_up < 0.5 and exp_bps < 0.0:
            if (-exp_bps - q_abs) > rt_cost_bps:
                return {"side": "SHORT", "score": -exp_bps - q_abs, "sl_dist": 1.5 * atr, "tp_dist": 2.0 * atr, "reason": "ML_EDGE_SHORT", "prob_up": prob_up, "exp_bps": exp_bps}
            return {"side": None, "score": 0.0, "sl_dist": 0.0, "tp_dist": 0.0, "reason": "BELOW_COST_UNCERT", "prob_up": prob_up, "exp_bps": exp_bps}
        return {"side": None, "score": 0.0, "sl_dist": 0.0, "tp_dist": 0.0, "reason": "HEAD_DISAGREEMENT", "prob_up": prob_up, "exp_bps": exp_bps}

    return {"side": None, "score": 0.0, "sl_dist": 0.0, "tp_dist": 0.0, "reason": "NO_MODEL", "prob_up": 0.5, "exp_bps": 0.0}


def default_book_state(strategy_id: str) -> dict[str, Any]:
    return {
        "strategy_id": strategy_id,
        "cash_inr": INITIAL_CAPITAL_INR,
        "day_start_equity_inr": INITIAL_CAPITAL_INR,
        "peak_equity_inr": INITIAL_CAPITAL_INR,
        "realized_pnl_inr": 0.0,
        "current_ist_date": None,
        "daily_halted": False,
        "kill_switch_reason": "",
        "open_positions": {},
        "pending_entries": [],
        "last_prices": {},
        "closed_trades": [],
        "total_trades": 0,
        "wins": 0,
        "total_cost_inr": 0.0,
        "daily_pnl_map": {},
    }


def _book_mtm_equity(book: dict[str, Any]) -> float:
    eq = float(book["cash_inr"])
    for sym, pos in book["open_positions"].items():
        px = float(book["last_prices"].get(sym, pos["entry_price"]))
        if pos["side"] == "LONG":
            eq += (px - float(pos["entry_price"])) * int(pos["qty"])
        else:
            eq += (float(pos["entry_price"]) - px) * int(pos["qty"])
    return eq


def _close_position(
    book: dict[str, Any],
    sym: str,
    exit_px: float,
    exit_ts_utc: str,
    exit_reason: str,
    bar: Bar5m,
    bar_vol_frac: float,
) -> dict[str, Any]:
    pos = book["open_positions"].pop(sym)
    qty = int(pos["qty"])
    exit_side = "SELL" if pos["side"] == "LONG" else "BUY"
    slip_bps = compute_impact_slippage_bps(qty, bar.volume, bar_vol_frac)
    ex_cost_bd = compute_intraday_leg_cost(exit_side, qty * exit_px, slippage_bps=slip_bps)
    gross = (exit_px - pos["entry_price"]) * qty if pos["side"] == "LONG" else (pos["entry_price"] - exit_px) * qty
    total_cost = float(pos["entry_cost_inr"]) + ex_cost_bd["total"]
    net = gross - total_cost

    book["cash_inr"] = float(book["cash_inr"]) + gross - ex_cost_bd["total"]
    book["realized_pnl_inr"] = float(book["realized_pnl_inr"]) + net
    book["total_cost_inr"] = float(book["total_cost_inr"]) + total_cost
    book["total_trades"] = int(book["total_trades"]) + 1
    if net > 0.0:
        book["wins"] = int(book["wins"]) + 1
    book["last_prices"][sym] = exit_px

    if net > 0.0:
        cause = "WIN_TARGET" if exit_reason == "TARGET" else "WIN_SQUARE_OFF"
    elif gross > 0.0 and net <= 0.0:
        cause = "COST_ERODED_WIN"
    elif exit_reason == "GAP_STOP":
        cause = "GAP_STOP"
    elif exit_reason == "STOP":
        cause = "CHOP_BREAKOUT" if "ORB" in pos["reason"] else ("TREND_AGAINST_MR" if "MR" in pos["reason"] else "STOP_LOSS")
    else:
        cause = "SQUARE_OFF_LOSS"

    day_key = bar.ist_dt().date().isoformat()
    book["daily_pnl_map"][day_key] = round(float(book["daily_pnl_map"].get(day_key, 0.0)) + net, 2)

    tr = {
        "symbol": sym,
        "sector": pos["sector"],
        "side": pos["side"],
        "qty": qty,
        "entry_ts": pos["entry_ts"],
        "exit_ts": exit_ts_utc,
        "entry_price": round(float(pos["entry_price"]), 2),
        "exit_price": round(exit_px, 2),
        "stop_price": round(float(pos["stop_price"]), 2),
        "target_price": round(float(pos["target_price"]), 2),
        "gross_pnl": round(gross, 2),
        "cost_inr": round(total_cost, 2),
        "net_pnl": round(net, 2),
        "exit_reason": exit_reason,
        "cause": cause,
        "signal_reason": pos["reason"],
    }
    book["closed_trades"] = (list(book["closed_trades"]) + [tr])[-150:]
    return tr


def step_book_on_timestamp(
    book: dict[str, Any],
    ts_utc: str,
    rows_at_ts: list[dict[str, Any]],
    *,
    sectors: dict[str, str],
    model: LinearDualHeadModel | None,
    stale_blocked: bool = False,
) -> list[dict[str, Any]]:
    """Advance one paper portfolio book causally by one 5m timestamp step."""
    if not rows_at_ts:
        return []
    first_b: Bar5m = rows_at_ts[0]["bar"]
    ist_dt = first_b.ist_dt()
    ist_date_s = ist_dt.date().isoformat()
    t_ist = ist_dt.time()
    pub_ts = first_b.pub_dt().isoformat()
    closed_now: list[dict[str, Any]] = []

    # 1. Day rollover reset (clears daily loss halt; NEVER clears peak drawdown kill switch!)
    if book["current_ist_date"] != ist_date_s:
        book["current_ist_date"] = ist_date_s
        book["pending_entries"] = []
        book["daily_halted"] = False
        book["day_start_equity_inr"] = _book_mtm_equity(book)

    by_sym: dict[str, dict[str, Any]] = {r["symbol"]: r for r in rows_at_ts}
    for sym, r in by_sym.items():
        book["last_prices"][sym] = r["bar"].close

    # 2. Check pessimistic stop -> target -> mandatory 15:15 square-off
    for sym in list(book["open_positions"].keys()):
        if sym not in by_sym:
            continue
        r = by_sym[sym]
        b = r["bar"]
        pos = book["open_positions"][sym]
        bar_vol_frac = float(r["atr_14"]) / max(b.close, 1e-6)
        ex_px: float | None = None
        ex_reason = ""
        if pos["side"] == "LONG":
            if b.open <= pos["stop_price"]:
                ex_px, ex_reason = b.open, "GAP_STOP"
            elif b.low <= pos["stop_price"]:
                ex_px, ex_reason = pos["stop_price"], "STOP"
            elif b.high >= pos["target_price"]:
                ex_px, ex_reason = pos["target_price"], "TARGET"
        else:
            if b.open >= pos["stop_price"]:
                ex_px, ex_reason = b.open, "GAP_STOP"
            elif b.high >= pos["stop_price"]:
                ex_px, ex_reason = pos["stop_price"], "STOP"
            elif b.low <= pos["target_price"]:
                ex_px, ex_reason = pos["target_price"], "TARGET"

        if ex_px is None and t_ist >= SQUARE_OFF_IST:
            ex_px, ex_reason = b.close, "SQUARE_OFF_1515"

        if ex_px is not None:
            closed_now.append(_close_position(book, sym, ex_px, pub_ts, ex_reason, b, bar_vol_frac))

    # 3. Check RiskEngine daily-loss halt (2%) and drawdown kill switch (10%)
    mtm_eq = _book_mtm_equity(book)
    book["peak_equity_inr"] = max(float(book["peak_equity_inr"]), mtm_eq)
    dd = (float(book["peak_equity_inr"]) - mtm_eq) / max(1.0, float(book["peak_equity_inr"]))
    day_loss = (float(book["day_start_equity_inr"]) - mtm_eq) / max(1.0, float(book["day_start_equity_inr"]))

    if dd >= MAX_DRAWDOWN_PCT and not book["kill_switch_reason"]:
        book["kill_switch_reason"] = f"DRAWDOWN_KILL:{dd*100:.2f}%"
    if day_loss >= MAX_DAILY_LOSS_PCT:
        book["daily_halted"] = True

    if book["kill_switch_reason"] or book["daily_halted"]:
        reason = "DRAWDOWN_KILL" if book["kill_switch_reason"] else "DAILY_LOSS_HALT"
        book["pending_entries"] = []
        for sym in list(book["open_positions"].keys()):
            if sym in by_sym:
                b = by_sym[sym]["bar"]
                bv = float(by_sym[sym]["atr_14"]) / max(b.close, 1e-6)
                closed_now.append(_close_position(book, sym, b.close, pub_ts, reason, b, bv))
        return closed_now

    # 4. Execute pending entries from previous bar close at THIS bar open (latency = 1 bar)
    pending = list(book["pending_entries"])
    book["pending_entries"] = []
    if not stale_blocked and t_ist < NO_NEW_ENTRY_AFTER_IST and t_ist < SQUARE_OFF_IST:
        for pe in pending:
            sym = pe["symbol"]
            if sym in book["open_positions"] or len(book["open_positions"]) >= MAX_OPEN_POSITIONS:
                continue
            r = by_sym.get(sym)
            if r is None:
                continue
            b = r["bar"]
            ent = b.open
            sl_dist = float(pe["sl_dist"])
            tp_dist = float(pe["tp_dist"])
            if ent <= 0.0 or sl_dist <= 0.0:
                continue
            # Reject stale-gap breach past original stop or target
            if pe["side"] == "LONG":
                stop_px = ent - sl_dist
                target_px = ent + tp_dist
                if ent <= float(pe["ref_stop"]) or ent >= float(pe["ref_target"]):
                    continue
            else:
                stop_px = ent + sl_dist
                target_px = ent - tp_dist
                if ent >= float(pe["ref_stop"]) or ent <= float(pe["ref_target"]):
                    continue

            mtm_now = _book_mtm_equity(book)
            risk_qty = int(math.floor((MAX_RISK_PER_TRADE_PCT * mtm_now) / sl_dist))
            sym_cap_qty = int(math.floor((MAX_SYMBOL_EXPOSURE_PCT * mtm_now) / ent))
            sec = sectors.get(sym, "UNKNOWN")
            sec_used = sum(
                int(p["qty"]) * float(book["last_prices"].get(s, p["entry_price"]))
                for s, p in book["open_positions"].items()
                if p["sector"] == sec
            )
            sec_avail = max(0.0, MAX_SECTOR_EXPOSURE_PCT * mtm_now - sec_used)
            sec_cap_qty = int(math.floor(sec_avail / ent))
            max_ioc = int(math.floor(max(0.0, b.volume) * MAX_BAR_PARTICIPATION))
            qty = min(risk_qty, sym_cap_qty, sec_cap_qty, max_ioc)
            if qty <= 0:
                continue

            bar_vol_frac = float(r["atr_14"]) / max(b.close, 1e-6)
            slip_bps = compute_impact_slippage_bps(qty, b.volume, bar_vol_frac)
            side_ord = "BUY" if pe["side"] == "LONG" else "SELL"
            ent_cost_bd = compute_intraday_leg_cost(side_ord, qty * ent, slippage_bps=slip_bps)
            book["cash_inr"] = float(book["cash_inr"]) - ent_cost_bd["total"]
            book["open_positions"][sym] = {
                "symbol": sym,
                "sector": sec,
                "side": pe["side"],
                "qty": qty,
                "entry_price": ent,
                "stop_price": stop_px,
                "target_price": target_px,
                "entry_ts": ts_utc,
                "entry_cost_inr": ent_cost_bd["total"],
                "reason": pe["reason"],
            }

    # 5. Generate new signals at bar close for NEXT bar open
    if not stale_blocked and t_ist < NO_NEW_ENTRY_AFTER_IST and t_ist < SQUARE_OFF_IST:
        rt_bps = estimate_rt_cost_bps(MAX_SYMBOL_EXPOSURE_PCT * max(1.0, _book_mtm_equity(book)))
        cands: list[dict[str, Any]] = []
        for sym, r in by_sym.items():
            if sym in book["open_positions"]:
                continue
            sig = evaluate_strategy_signal(book["strategy_id"], r, rt_cost_bps=rt_bps, model=model)
            if sig["side"] in ("LONG", "SHORT"):
                b = r["bar"]
                ref_stop = b.close - sig["sl_dist"] if sig["side"] == "LONG" else b.close + sig["sl_dist"]
                ref_target = b.close + sig["tp_dist"] if sig["side"] == "LONG" else b.close - sig["tp_dist"]
                cands.append(
                    {
                        "symbol": sym,
                        "side": sig["side"],
                        "score": sig["score"],
                        "sl_dist": sig["sl_dist"],
                        "tp_dist": sig["tp_dist"],
                        "ref_stop": ref_stop,
                        "ref_target": ref_target,
                        "reason": sig["reason"],
                    }
                )
        cands.sort(key=lambda x: x["score"], reverse=True)
        book["pending_entries"] = cands[:MAX_OPEN_POSITIONS]

    return closed_now


def _book_summary(book: dict[str, Any]) -> dict[str, Any]:
    mtm = _book_mtm_equity(book)
    net = mtm - INITIAL_CAPITAL_INR
    n = int(book["total_trades"])
    wr = (100.0 * int(book["wins"]) / n) if n else 0.0
    dpnl = [float(v) / INITIAL_CAPITAL_INR for v in book["daily_pnl_map"].values()]
    sharpe = 0.0
    if len(dpnl) >= 2:
        mu = sum(dpnl) / len(dpnl)
        var = sum((x - mu) ** 2 for x in dpnl) / (len(dpnl) - 1)
        sd = math.sqrt(var)
        sharpe = (mu / sd) * math.sqrt(252.0) if sd > 1e-12 else 0.0
    dd = ((float(book["peak_equity_inr"]) - mtm) / max(1.0, float(book["peak_equity_inr"]))) * 100.0
    return {
        "strategy_id": book["strategy_id"],
        "mtm_equity": mtm,
        "net_pnl": net,
        "trades": n,
        "win_rate": wr,
        "sharpe": sharpe,
        "cost_inr": float(book["total_cost_inr"]),
        "drawdown_pct": max(0.0, dd),
        "open_count": len(book["open_positions"]),
        "halted": bool(book["daily_halted"] or book["kill_switch_reason"]),
    }


def _build_training_samples(
    feat_tables: dict[str, list[dict[str, Any]]],
    *,
    date_filter: set[str] | None = None,
) -> list[tuple[dict[str, float], float, str]]:
    """Return chronologically sorted (features, forward_6bar_bps, ts_utc) tuples with zero leakage."""
    samples: list[tuple[dict[str, float], float, str]] = []
    for _sym, rows in feat_tables.items():
        n = len(rows)
        for i in range(n - HORIZON_BARS - 1):
            r = rows[i]
            if not r["ready"]:
                continue
            if date_filter is not None and r["ist_date"] not in date_filter:
                continue
            entry_bar: Bar5m = rows[i + 1]["bar"]
            exit_bar: Bar5m = rows[i + HORIZON_BARS]["bar"]
            if entry_bar.ist_dt().date() != exit_bar.ist_dt().date():
                # Do not bridge overnight gaps into intraday 30m labels
                continue
            ret_bps = (exit_bar.close / max(entry_bar.open, 1e-6) - 1.0) * 10_000.0
            if math.isfinite(ret_bps):
                samples.append((r["features"], ret_bps, r["ts_utc"]))
    samples.sort(key=lambda x: x[2])
    return samples


def _simulate_slice(
    strategy_id: str,
    feat_tables: dict[str, list[dict[str, Any]]],
    dates: list[str],
    sectors: dict[str, str],
    model: LinearDualHeadModel | None,
) -> dict[str, Any]:
    date_set = set(dates)
    by_ts: dict[str, list[dict[str, Any]]] = {}
    for rows in feat_tables.values():
        for r in rows:
            if r["ist_date"] in date_set:
                by_ts.setdefault(r["ts_utc"], []).append(r)
    book = default_book_state(strategy_id)
    for ts in sorted(by_ts.keys()):
        step_book_on_timestamp(book, ts, by_ts[ts], sectors=sectors, model=model)
    summary = _book_summary(book)
    causes: dict[str, int] = {}
    for tr in book["closed_trades"]:
        causes[tr["cause"]] = causes.get(tr["cause"], 0) + 1
    summary["causes"] = causes
    return summary


def run_learning_cycle(
    state: dict[str, Any],
    provider: Any,
    symbols: list[str],
    sectors: dict[str, str],
    *,
    active_model_path: Path,
    history_path: Path,
    warnings: list[str],
    now_utc: datetime | None = None,
) -> dict[str, Any]:
    """Fetch 60d real 5m bars, run purged walk-forward learning & guarded paper-only promotion."""
    ref_now = (now_utc or datetime.now(UTC)).astimezone(UTC)
    feat_tables: dict[str, list[dict[str, Any]]] = {}
    fetch_errs: list[str] = []

    for sym in symbols:
        try:
            bars = provider.fetch_5m(sym, range_str="60d", now_utc=ref_now)
            if len(bars) >= 40:
                feat_tables[sym] = compute_5m_features(bars)
        except Exception as exc:
            fetch_errs.append(f"{sym}:{type(exc).__name__}:{exc}")
        pytime.sleep(0.35)

    all_dates = sorted({r["ist_date"] for rows in feat_tables.values() for r in rows})
    if len(all_dates) < 12:
        return {"ok": False, "reason": f"INSUFFICIENT_DAYS:{len(all_dates)}", "fetch_errs": fetch_errs}

    split_idx = int(len(all_dates) * 0.70)
    dev_dates = all_dates[:split_idx]
    # Purge 1 full trading day between Dev and OOS so zero boundary/indicator carryover leaks
    oos_dates = all_dates[min(len(all_dates) - 3, split_idx + 1) :]

    dev_samples = _build_training_samples(feat_tables, date_filter=set(dev_dates))
    oos_samples = _build_training_samples(feat_tables, date_filter=set(oos_dates))
    if len(dev_samples) < 80 or len(oos_samples) < 20:
        return {"ok": False, "reason": "INSUFFICIENT_SAMPLES", "fetch_errs": fetch_errs}

    cand_id = f"lin_dual_{ref_now.astimezone(IST_TZ).strftime('%Y%m%d_%H%M')}"
    dev_model = LinearDualHeadModel.fit([(f, y) for f, y, _ in dev_samples], model_id=f"{cand_id}_dev")

    # Compute genuine OOS Brier, ECE & PSI drift vs training calibration probabilities
    y_true = [1.0 if y > 0.0 else 0.0 for _, y, _ in oos_samples]
    y_prob = [dev_model.predict(f)[0] for f, _, _ in oos_samples]
    brier, ece = compute_brier_and_ece(y_true, y_prob)
    pred_psi = compute_psi(dev_model.ref_probs, y_prob)

    # Evaluate C0..C3 strictly on unseen OOS window with exact intraday costs & RiskEngine
    leaderboard: dict[str, dict[str, Any]] = {}
    for sid in ("C0_NO_TRADE", "C1_ORB_TREND", "C2_VWAP_MEAN_REV", "C3_ONLINE_LOGISTIC"):
        leaderboard[sid] = _simulate_slice(
            sid, feat_tables, oos_dates, sectors, model=(dev_model if sid == "C3_ONLINE_LOGISTIC" else None)
        )

    # Refit final rolling 60d C3 model for NEXT session forward shadow trading (saved w/ SHA256)
    full_samples = _build_training_samples(feat_tables)
    full_model = LinearDualHeadModel.fit([(f, y) for f, y, _ in full_samples], model_id=cand_id)
    model_dict = full_model.to_dict()
    active_model_path.parent.mkdir(parents=True, exist_ok=True)
    active_model_path.write_text(json.dumps(model_dict, indent=2), encoding="utf-8")

    # Guarded paper-only promotion gate (never weakens risk or forces negative-edge trading!)
    prev_champ = str(state.get("champion_strategy") or "C0_NO_TRADE")
    prev_oos = leaderboard.get(prev_champ, leaderboard["C0_NO_TRADE"])
    new_champ = prev_champ
    promoted = False
    promo_note = f"Kept Champion `{prev_champ}` (no challenger cleared strict cost-adjusted OOS gates)."

    candidates = [
        (sid, stats)
        for sid, stats in leaderboard.items()
        if sid != "C0_NO_TRADE"
        and stats["trades"] >= 15
        and stats["net_pnl"] > 0.0
        and (sid != "C3_ONLINE_LOGISTIC" or brier <= 0.255)
    ]
    if candidates:
        best_sid, best_stats = max(candidates, key=lambda kv: (kv[1]["sharpe"], kv[1]["net_pnl"]))
        if best_sid != prev_champ and (
            best_stats["net_pnl"] > prev_oos["net_pnl"] and best_stats["sharpe"] > prev_oos["sharpe"]
        ):
            new_champ = best_sid
            promoted = True
            promo_note = (
                f"Auto-promoted PAPER Champion `{prev_champ}` -> `{new_champ}` "
                f"(OOS net INR {best_stats['net_pnl']:+,.2f} vs {prev_oos['net_pnl']:+,.2f}, "
                f"Sharpe {best_stats['sharpe']:+.3f} vs {prev_oos['sharpe']:+.3f}, n={best_stats['trades']})."
            )
    elif prev_champ != "C0_NO_TRADE" and prev_oos["net_pnl"] < 0.0 and prev_oos["trades"] >= 15:
        new_champ = "C0_NO_TRADE"
        promoted = True
        promo_note = (
            f"De-promoted `{prev_champ}` -> `C0_NO_TRADE` "
            f"(OOS net INR {prev_oos['net_pnl']:+,.2f}, protecting paper capital)."
        )

    state["champion_strategy"] = new_champ
    state["main_book"]["strategy_id"] = new_champ
    state["last_learn_date_ist"] = ref_now.astimezone(IST_TZ).date().isoformat()
    state["latest_learning"] = {
        "ran_at_utc": ref_now.isoformat(),
        "model_id": cand_id,
        "sha256": model_dict["sha256"],
        "n_symbols": len(feat_tables),
        "dev_window": f"{dev_dates[0]}..{dev_dates[-1]} ({len(dev_dates)}d)",
        "oos_window": f"{oos_dates[0]}..{oos_dates[-1]} ({len(oos_dates)}d)",
        "n_dev_samples": len(dev_samples),
        "n_oos_samples": len(oos_samples),
        "oos_brier": round(brier, 5),
        "oos_ece": round(ece, 5),
        "pred_psi": round(pred_psi, 5),
        "conformal_q_bps": full_model.q_abs_bps,
        "rt_cost_bps_2l": round(estimate_rt_cost_bps(200_000.0), 2),
        "leaderboard": leaderboard,
        "promoted": promoted,
        "promotion_note": promo_note,
        "fetch_errs": fetch_errs[:10],
        "warnings": warnings,
    }

    hist: list[dict[str, Any]] = []
    if history_path.is_file():
        hist = json.loads(history_path.read_text(encoding="utf-8"))
    hist.append(
        {
            "ran_at_utc": ref_now.isoformat(),
            "model_id": cand_id,
            "sha256": model_dict["sha256"],
            "champion_after": new_champ,
            "promoted": promoted,
            "oos_brier": round(brier, 5),
            "oos_ece": round(ece, 5),
            "pred_psi": round(pred_psi, 5),
            "model_snapshot": model_dict,
        }
    )
    history_path.write_text(json.dumps(hist[-20:], indent=2), encoding="utf-8")
    return state["latest_learning"]


def load_active_model(path: Path) -> LinearDualHeadModel | None:
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return LinearDualHeadModel.from_dict(data, verify_sha=True)
    except Exception:
        return None


def run_tick(
    state: dict[str, Any],
    provider: Any,
    symbols: list[str],
    sectors: dict[str, str],
    *,
    active_model: LinearDualHeadModel | None,
    warnings: list[str],
    now_utc: datetime | None = None,
) -> dict[str, Any]:
    """Fetch latest 5m bars and advance main + shadow books across all unseen completed bars."""
    ref_now = (now_utc or datetime.now(UTC)).astimezone(UTC)
    by_ts: dict[str, list[dict[str, Any]]] = {}
    latest_bar_utc: str = ""
    fetch_errs: list[str] = []

    for sym in symbols:
        try:
            bars = provider.fetch_5m(sym, range_str="5d", now_utc=ref_now)
            if not bars:
                continue
            rows = compute_5m_features(bars)
            for r in rows:
                by_ts.setdefault(r["ts_utc"], []).append(r)
            if bars[-1].ts_utc > latest_bar_utc:
                latest_bar_utc = bars[-1].ts_utc
        except Exception as exc:
            fetch_errs.append(f"{sym}:{type(exc).__name__}:{exc}")
        pytime.sleep(0.35)

    last_seen = str(state.get("last_processed_bar_utc") or "")
    unseen_ts = [ts for ts in sorted(by_ts.keys()) if ts > last_seen]
    # On very first run, process only the latest trading day so live paper book starts fresh
    if not last_seen and unseen_ts:
        latest_day = datetime.fromisoformat(unseen_ts[-1]).astimezone(IST_TZ).date().isoformat()
        unseen_ts = [
            ts for ts in unseen_ts if datetime.fromisoformat(ts).astimezone(IST_TZ).date().isoformat() == latest_day
        ]

    # Check quote staleness during active continuous NSE session
    now_ist = ref_now.astimezone(IST_TZ)
    in_session = now_ist.weekday() < 5 and time(9, 25, 0) <= now_ist.time() <= time(15, 25, 0)
    max_stale_sec = 300.0 if provider.name == "upstox_v3_realtime" else 1200.0
    stale_age_sec = 0.0
    stale_blocked = False
    if latest_bar_utc:
        latest_pub = datetime.fromisoformat(latest_bar_utc).astimezone(UTC) + timedelta(minutes=BAR_MINUTES)
        stale_age_sec = max(0.0, (ref_now - latest_pub).total_seconds())
        if in_session and stale_age_sec > max_stale_sec:
            stale_blocked = True
            warnings.append(f"STALE_DATA_SHUTDOWN:{int(stale_age_sec)}s")
    elif in_session:
        stale_blocked = True
        warnings.append("EMPTY_LIVE_FEED_HALT")

    new_closed = 0
    for ts in unseen_ts:
        rows_at = by_ts[ts]
        # Keep main book aligned with Champion strategy
        state["main_book"]["strategy_id"] = state["champion_strategy"]
        new_closed += len(
            step_book_on_timestamp(
                state["main_book"], ts, rows_at, sectors=sectors, model=active_model, stale_blocked=stale_blocked
            )
        )
        for sid in ("C0_NO_TRADE", "C1_ORB_TREND", "C2_VWAP_MEAN_REV", "C3_ONLINE_LOGISTIC"):
            step_book_on_timestamp(
                state["shadow_books"][sid], ts, rows_at, sectors=sectors, model=active_model, stale_blocked=stale_blocked
            )
        state["last_processed_bar_utc"] = ts

    state["provider"] = provider.name
    state["warnings"] = list(dict.fromkeys(warnings))
    state["last_tick_utc"] = ref_now.isoformat()
    state["last_bar_utc"] = latest_bar_utc or last_seen
    state["last_bar_age_sec"] = round(stale_age_sec, 1)
    state["fetch_errs"] = fetch_errs[:10]
    return {
        "bars_advanced": len(unseen_ts),
        "new_main_closed": new_closed,
        "latest_bar_utc": state["last_bar_utc"],
        "stale_blocked": stale_blocked,
        "fetch_errs": fetch_errs[:10],
    }


def load_or_init_state(path: Path) -> dict[str, Any]:
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    return {
        "paper_only": True,
        "champion_strategy": "C0_NO_TRADE",
        "provider": "",
        "warnings": [],
        "last_tick_utc": "",
        "last_bar_utc": "",
        "last_bar_age_sec": 0.0,
        "last_processed_bar_utc": "",
        "last_learn_date_ist": "",
        "main_book": default_book_state("C0_NO_TRADE"),
        "shadow_books": {
            sid: default_book_state(sid)
            for sid in ("C0_NO_TRADE", "C1_ORB_TREND", "C2_VWAP_MEAN_REV", "C3_ONLINE_LOGISTIC")
        },
        "latest_learning": None,
        "fetch_errs": [],
    }


def render_markdown_report(state: dict[str, Any], report_path: Path) -> None:
    main_s = _book_summary(state["main_book"])
    warns = state.get("warnings") or ["None"]
    last_bar_ist = "n/a"
    if state.get("last_bar_utc"):
        last_bar_ist = datetime.fromisoformat(state["last_bar_utc"]).astimezone(IST_TZ).strftime("%Y-%m-%d %H:%M IST")

    lines = [
        "# Live / Near-Real-Time NSE Paper Trading & Self-Learning Status",
        "",
        f"- **Updated (UTC):** `{state.get('last_tick_utc', 'n/a')}` | **Latest 5m Bar:** `{last_bar_ist}`",
        f"- **Data Provider:** `{state.get('provider', 'n/a')}` | **Warnings:** `{warns}`",
        f"- **Active PAPER Champion:** **`{state['champion_strategy']}`** *(paper-only — zero live order endpoints)*",
        f"- **Main Paper Equity:** `₹{main_s['mtm_equity']:,.2f}` | **Net P&L:** `₹{main_s['net_pnl']:+,.2f}` | **Trades:** `{main_s['trades']}` (`{main_s['win_rate']:.1f}%` WR) | **Drawdown:** `{main_s['drawdown_pct']:.2f}%` | **Costs:** `₹{main_s['cost_inr']:,.2f}`",
        "- **Risk Controls:** `0.5%`/trade, `2%` daily loss halt, `10%` DD kill switch, max `5` pos, `20%`/symbol, `40%`/sector, `15:15 IST` square-off, IOC `10%` bar volume",
        f"- **Kill Switch / Daily Halt:** `{state['main_book'].get('kill_switch_reason') or ('DAILY_HALT' if state['main_book'].get('daily_halted') else 'OK')}`",
        "",
        "## 1. Live Forward Shadow Books (All 4 Strategies Running Side-by-Side)",
        "",
        "| Strategy | Role | MTM Equity | Net P&L (INR) | Trades | Win Rate | Costs (INR) | Sharpe | DD | Open |",
        "| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for sid in ("C0_NO_TRADE", "C1_ORB_TREND", "C2_VWAP_MEAN_REV", "C3_ONLINE_LOGISTIC"):
        s = _book_summary(state["shadow_books"][sid])
        role = "**CHAMPION**" if sid == state["champion_strategy"] else "Shadow"
        lines.append(
            f"| `{sid}` | {role} | ₹{s['mtm_equity']:,.2f} | ₹{s['net_pnl']:+,.2f} | {s['trades']} | {s['win_rate']:.1f}% | ₹{s['cost_inr']:,.2f} | {s['sharpe']:+.3f} | {s['drawdown_pct']:.2f}% | {s['open_count']} |"
        )

    learn = state.get("latest_learning")
    if learn:
        lines.extend(
            [
                "",
                "## 2. Latest Purged Walk-Forward Self-Learning Cycle",
                "",
                f"- **Model:** `{learn['model_id']}` | **SHA256:** `{learn['sha256'][:16]}…` | **Symbols:** `{learn['n_symbols']}`",
                f"- **Split:** Dev `{learn['dev_window']}` (`{learn['n_dev_samples']}` samples) → **1-day purge** → OOS `{learn['oos_window']}` (`{learn['n_oos_samples']}` samples)",
                f"- **Calibration & Drift:** OOS Brier `{learn['oos_brier']:.4f}` *(coinflip = 0.2500)* | ECE `{learn['oos_ece']:.4f}` | Pred PSI `{learn['pred_psi']:.4f}` | Conformal `q_abs` `{learn['conformal_q_bps']:.1f} bps` | Est RT cost `{learn['rt_cost_bps_2l']:.2f} bps`",
                f"- **Self-Update Decision:** {learn['promotion_note']}",
                "",
                "| Strategy (Unseen OOS 60d Replay) | OOS Trades | WR | OOS Net (INR) | Costs (INR) | OOS Sharpe | DD | Failure/Outcome Breakdown |",
                "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |",
            ]
        )
        for sid in ("C0_NO_TRADE", "C1_ORB_TREND", "C2_VWAP_MEAN_REV", "C3_ONLINE_LOGISTIC"):
            st = learn["leaderboard"][sid]
            cause_s = ", ".join(f"{k}:{v}" for k, v in sorted(st.get("causes", {}).items())) or "—"
            lines.append(
                f"| `{sid}` | {st['trades']} | {st['win_rate']:.1f}% | ₹{st['net_pnl']:+,.2f} | ₹{st['cost_inr']:,.2f} | {st['sharpe']:+.3f} | {st['drawdown_pct']:.2f}% | {cause_s} |"
            )

    open_pos = state["main_book"].get("open_positions") or {}
    lines.extend(["", "## 3. Open Main Paper Positions", ""])
    if open_pos:
        lines.append("| Symbol | Side | Qty | Entry | Stop | Target | Signal |")
        lines.append("| :--- | :--- | ---: | ---: | ---: | ---: | :--- |")
        for sym, p in open_pos.items():
            lines.append(
                f"| **`{sym}`** | `{p['side']}` | {p['qty']} | ₹{p['entry_price']:,.2f} | ₹{p['stop_price']:,.2f} | ₹{p['target_price']:,.2f} | `{p['reason']}` |"
            )
    else:
        lines.append("*(None — flat / protecting capital)*")

    recent_tr = list(reversed(state["main_book"].get("closed_trades") or []))[:15]
    lines.extend(["", "## 4. Recent Closed Main Paper Trades", ""])
    if recent_tr:
        lines.append("| Exit (UTC) | Symbol | Side | Qty | Entry | Exit | Gross | Cost | Net (INR) | Cause |")
        lines.append("| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |")
        for tr in recent_tr:
            lines.append(
                f"| `{tr['exit_ts'][:16]}` | **`{tr['symbol']}`** | `{tr['side']}` | {tr['qty']} | ₹{tr['entry_price']:,.2f} | ₹{tr['exit_price']:,.2f} | ₹{tr['gross_pnl']:+,.2f} | ₹{tr['cost_inr']:,.2f} | **₹{tr['net_pnl']:+,.2f}** | `{tr['cause']}` |"
            )
    else:
        lines.append("*(None yet — main book starts live when Champion is active or shadow books accumulate signals)*")

    lines.extend(
        [
            "",
            "## Honest Caveats",
            "- **No guaranteed profit:** Markets have irreducible uncertainty; if no strategy clears statutory intraday costs out-of-sample, `C0_NO_TRADE` stays active while `C1..C3` keep shadow-trading in real time.",
            "- **Feed transparency:** Free keyless mode uses Yahoo Finance v8 `.NS` 5m bars (`UNOFFICIAL_DELAYED_FEED_WARNING`, personal non-commercial research only, no L2 order book). Adding a free `₹0` `UPSTOX_ACCESS_TOKEN` secret automatically switches to official Upstox v3 REST candles.",
            "- **Paper-only:** Strictly zero live order endpoints; never weakens risk limits or statutory costs.",
        ]
    )
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def rollback_model(model_id: str, history_path: Path, active_model_path: Path, state_path: Path) -> None:
    if not history_path.is_file():
        raise FileNotFoundError("No model history.json found.")
    hist = json.loads(history_path.read_text(encoding="utf-8"))
    match = next((h for h in reversed(hist) if h.get("model_id") == model_id), None)
    if match is None:
        raise ValueError(f"Model '{model_id}' not found in history.")
    snap = match["model_snapshot"]
    # Verify SHA256 integrity before restoring
    LinearDualHeadModel.from_dict(snap, verify_sha=True)
    active_model_path.write_text(json.dumps(snap, indent=2), encoding="utf-8")
    state = load_or_init_state(state_path)
    state["champion_strategy"] = match.get("champion_after", "C0_NO_TRADE")
    state["main_book"]["strategy_id"] = state["champion_strategy"]
    state_path.write_text(json.dumps(state, indent=2), encoding="utf-8")
    print(f"ROLLBACK_OK: restored {model_id} (champion={state['champion_strategy']})")


def _load_sectors(cache_path: Path) -> dict[str, str]:
    if cache_path.is_file():
        try:
            data = json.loads(cache_path.read_text(encoding="utf-8"))
            return dict(data.get("sectors", {}))
        except Exception:
            pass
    return {}


def _resolve_symbols(universe: str, raw_symbols: str | None, cache_path: Path) -> list[str]:
    if raw_symbols:
        return [s.strip().upper() for s in raw_symbols.split(",") if s.strip()]
    if universe == "nifty50" and cache_path.is_file():
        data = json.loads(cache_path.read_text(encoding="utf-8"))
        return [s for s in data.get("nifty50_list", list(CORE_15_SYMBOLS)) if s != "TATAMOTORS"]
    return list(CORE_15_SYMBOLS)


def main() -> int:
    parser = argparse.ArgumentParser(description="NSE 5m paper trader with guarded self-learning loop.")
    parser.add_argument("--mode", choices=["auto", "tick", "learn", "status", "rollback"], default="auto")
    parser.add_argument("--universe", choices=["core15", "nifty50"], default="core15")
    parser.add_argument("--symbols", type=str, default=None)
    parser.add_argument("--state", type=Path, default=DEFAULT_STATE)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--active-model", type=Path, default=DEFAULT_ACTIVE_MODEL)
    parser.add_argument("--history", type=Path, default=DEFAULT_HISTORY)
    parser.add_argument("--cache", type=Path, default=DEFAULT_CACHE)
    parser.add_argument("--model-id", type=str, default=None, help="Target model_id for rollback.")
    parser.add_argument("--loop", action="store_true", help="Continuous local polling during NSE hours.")
    parser.add_argument("--interval-sec", type=int, default=300)
    args = parser.parse_args()

    if args.mode == "rollback":
        if not args.model_id:
            print("ERROR: --model-id required for rollback", file=sys.stderr)
            return 2
        rollback_model(args.model_id, args.history, args.active_model, args.state)
        return 0

    state = load_or_init_state(args.state)
    if args.mode == "status":
        render_markdown_report(state, args.report)
        print("STATUS_OK:", _book_summary(state["main_book"]))
        return 0

    sectors = _load_sectors(args.cache)
    symbols = _resolve_symbols(args.universe, args.symbols, args.cache)

    def _run_once() -> None:
        provider, warnings = select_provider()
        now_utc = datetime.now(UTC)
        now_ist = now_utc.astimezone(IST_TZ)
        today_ist = now_ist.date().isoformat()
        active_model = load_active_model(args.active_model)

        do_tick = args.mode in ("auto", "tick")
        do_learn = args.mode == "learn" or (
            args.mode == "auto"
            and now_ist.weekday() < 5
            and now_ist.time() >= POST_CLOSE_LEARN_IST
            and state.get("last_learn_date_ist") != today_ist
        )

        if do_tick:
            tick_res = run_tick(
                state,
                provider,
                symbols,
                sectors,
                active_model=active_model,
                warnings=list(warnings),
                now_utc=now_utc,
            )
            print("TICK_OK:", tick_res)
        if do_learn:
            learn_res = run_learning_cycle(
                state,
                provider,
                symbols,
                sectors,
                active_model_path=args.active_model,
                history_path=args.history,
                warnings=list(warnings),
                now_utc=now_utc,
            )
            print("LEARN_OK:", {k: v for k, v in learn_res.items() if k != "leaderboard"})

        args.state.parent.mkdir(parents=True, exist_ok=True)
        args.state.write_text(json.dumps(state, indent=2), encoding="utf-8")
        render_markdown_report(state, args.report)

    if args.loop:
        print(f"Starting local paper loop every {args.interval_sec}s (Ctrl+C to stop)...")
        try:
            while True:
                _run_once()
                pytime.sleep(max(60, args.interval_sec))
        except KeyboardInterrupt:
            print("Loop stopped cleanly.")
            return 0
    else:
        _run_once()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
