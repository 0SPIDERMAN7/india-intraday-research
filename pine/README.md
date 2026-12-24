# Pine Script Version Control (`MEETH`)

This folder tracks reviewed, evidence-backed Pine Script updates for **manual** copy-paste into TradingView (zero automated account access or credential storage).

## Files
- `Meeth_Investor_Network_Pro_v27.pine` — derived from the latest local `v26` snapshot with **4 verified surgical patches** from the 16-chart TradingView audit (`BTCUSD`, `NIFTY`, `RELIANCE`, `HDFCBANK` across `5m`/`15m`/`1h`/`1D`):
  1. **`evalConfluence` (`HTF Neutral` fix):** Stops labelling `hDir == 0` (`NEUT`) as `"Counter-HTF"`; reports `"HTF Neutral"` instead.
  2. **`evalSpringboard` (`HTF Neutral` fix):** Same accurate label separation for `hDir == -1` vs `hDir == 0`.
  3. **Counter-trend forming labels dimmed:** When a forming setup fights `htfDir` or `200 EMA`, dims the label to gray `[CT ...%] WAIT > / <` instead of printing bright green `BUY above` / red `SELL below` (as seen on `HDFCBANK 5m`).
  4. **Bottom-right HUD clarity:** Appends `incl. pend` on `Top:` so resolved `T1 Hit` counts and total `profCount` are never confused.

## Important Parity Note
Your live TradingView account currently has **`MEETH v37.0`** saved on `24.12.2026 10:31`, which includes minor edits beyond local `v26` (e.g., the `Locked` bottom-right message). **Do not blindly overwrite `v37.0` with `v27`** — either apply the 4 targeted patches above onto `v37.0`, or paste `v37.0` here so we track exact parity in Git.

## Using the Scorecard to Improve Rules
Check [../reports/INDICATOR_ACCURACY_SCORECARD.md](../reports/INDICATOR_ACCURACY_SCORECARD.md) after automated weekday `19:45 IST` runs to compare which filters (`RSI<30`, `ADX>=20`, `>200EMA`, `HTF BULL/NEUT`, `Vol>=1.2x`, `2.0x ATR` SL) genuinely improve out-of-sample hit rate before changing Pine Script.
