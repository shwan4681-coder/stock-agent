"""Technical indicators & drawdown calculations for the Stock Agent."""

from __future__ import annotations

import numpy as np
import pandas as pd


def compute_rsi(close: pd.Series, period: int = 14) -> pd.Series:
    """Compute Wilder's Relative Strength Index (RSI)."""
    delta = close.diff()
    gain = delta.clip(lower=0.0)
    loss = (-delta).clip(lower=0.0)

    avg_gain = gain.ewm(alpha=1.0 / period, min_periods=period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1.0 / period, min_periods=period, adjust=False).mean()

    rs = avg_gain / avg_loss.replace(0.0, np.nan)
    rsi = 100.0 - (100.0 / (1.0 + rs))
    # When avg_loss == 0 and avg_gain > 0, RSI is 100; when both are 0, RSI is 50
    rsi = rsi.where(avg_loss != 0.0, np.where(avg_gain > 0.0, 100.0, 50.0))
    return rsi


def compute_mfi(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    volume: pd.Series,
    period: int = 14,
) -> pd.Series:
    """Compute Money Flow Index (MFI) using typical price and volume."""
    typical_price = (high + low + close) / 3.0
    raw_money_flow = typical_price * volume.fillna(0.0)
    tp_diff = typical_price.diff()

    pos_flow = pd.Series(
        np.where(tp_diff > 0.0, raw_money_flow, 0.0), index=close.index
    )
    neg_flow = pd.Series(
        np.where(tp_diff < 0.0, raw_money_flow, 0.0), index=close.index
    )

    pos_mf = pos_flow.rolling(window=period, min_periods=period).sum()
    neg_mf = neg_flow.rolling(window=period, min_periods=period).sum()

    mfr = pos_mf / neg_mf.replace(0.0, np.nan)
    mfi = 100.0 - (100.0 / (1.0 + mfr))
    mfi = mfi.where(neg_mf != 0.0, np.where(pos_mf > 0.0, 100.0, 50.0))
    return mfi


def enrich_market_df(df: pd.DataFrame) -> pd.DataFrame:
    """Attach RSI(14), MFI(14), moving averages, and running drawdown columns."""
    out = df.copy()
    out["RSI_14"] = compute_rsi(out["Close"], period=14)
    out["MFI_14"] = compute_mfi(
        out["High"], out["Low"], out["Close"], out["Volume"], period=14
    )
    out["MA_20"] = out["Close"].rolling(20).mean()
    out["MA_50"] = out["Close"].rolling(50).mean()
    out["MA_200"] = out["Close"].rolling(200).mean()
    out["Running_High"] = out["High"].cummax()
    out["Drawdown_Pct"] = (out["Close"] / out["Running_High"] - 1.0) * 100.0
    return out


def summarize_index(df: pd.DataFrame, symbol: str, name: str) -> dict:
    """Build a rich summary dictionary for a market index DataFrame."""
    enriched = enrich_market_df(df)
    latest = enriched.iloc[-1]
    prev = enriched.iloc[-2] if len(enriched) >= 2 else latest

    price = float(latest["Close"])
    prev_close = float(prev["Close"])
    change = price - prev_close
    change_pct = (change / prev_close * 100.0) if prev_close else 0.0

    # All-time / 5Y peak
    ath_idx = enriched["High"].idxmax()
    ath_price = float(enriched.loc[ath_idx, "High"])
    dd_ath_pct = (price / ath_price - 1.0) * 100.0
    recovery_ath_pct = ((ath_price / price) - 1.0) * 100.0 if price > 0 else 0.0

    # 52-week peak (~252 trading days)
    recent_52w = enriched.tail(252)
    h52_idx = recent_52w["High"].idxmax()
    high_52w = float(recent_52w.loc[h52_idx, "High"])
    low_52w = float(recent_52w["Low"].min())
    dd_52w_pct = (price / high_52w - 1.0) * 100.0

    rsi_now = float(latest["RSI_14"]) if pd.notna(latest["RSI_14"]) else None
    rsi_prev = float(prev["RSI_14"]) if pd.notna(prev["RSI_14"]) else None
    mfi_now = float(latest["MFI_14"]) if pd.notna(latest["MFI_14"]) else None
    mfi_prev = float(prev["MFI_14"]) if pd.notna(prev["MFI_14"]) else None

    ma20 = float(latest["MA_20"]) if pd.notna(latest["MA_20"]) else None
    ma50 = float(latest["MA_50"]) if pd.notna(latest["MA_50"]) else None
    ma200 = float(latest["MA_200"]) if pd.notna(latest["MA_200"]) else None
    disp_ma200_pct = ((price / ma200 - 1.0) * 100.0) if (ma200 is not None and ma200 > 0) else 0.0

    ftd8_active = False
    rsi_turn_active = False
    rsi_12d_min = None
    if len(enriched) >= 60:
        ftd8_s = compute_ftd_series(enriched, min_dd=-8.0, min_gain=1.5)
        ftd8_active = bool(ftd8_s.rolling(12).max().fillna(0).iloc[-1])
    if len(enriched) >= 20:
        rsi_turn_s = compute_rsi_turn_series(enriched["RSI_14"])
        rsi_turn_active = bool(rsi_turn_s.iloc[-1])
        r12 = enriched["RSI_14"].tail(12).min()
        if pd.notna(r12):
            rsi_12d_min = float(r12)

    return {
        "symbol": symbol,
        "name": name,
        "df": enriched,
        "price": price,
        "prev_close": prev_close,
        "change": change,
        "change_pct": change_pct,
        "last_date": enriched.index[-1],
        "ath_price": ath_price,
        "ath_date": ath_idx,
        "dd_ath_pct": dd_ath_pct,
        "recovery_ath_pct": recovery_ath_pct,
        "high_52w": high_52w,
        "high_52w_date": h52_idx,
        "low_52w": low_52w,
        "dd_52w_pct": dd_52w_pct,
        "rsi": rsi_now,
        "rsi_delta": (rsi_now - rsi_prev) if (rsi_now is not None and rsi_prev is not None) else 0.0,
        "mfi": mfi_now,
        "mfi_delta": (mfi_now - mfi_prev) if (mfi_now is not None and mfi_prev is not None) else 0.0,
        "ma20": ma20,
        "ma50": ma50,
        "ma200": ma200,
        "disp_ma200_pct": disp_ma200_pct,
        "ftd8_active": ftd8_active,
        "rsi_turn_active": rsi_turn_active,
        "rsi_12d_min": rsi_12d_min,
    }


IND_REV = "m3_slim_ind_v2"
MODEL_FREEZE_ID = "M3-slim-2026-12-17"
MODEL_FREEZE_DATE = "2026-12-17"


def compute_buy_multiplier(score: int) -> dict:
    """Return action guide: always keep 1x regular monthly DCA (zero cash drag) + deploy extra reserve only at >=70 / >=85."""
    if score >= 85:
        return {
            "multiplier": 3.0,
            "short": "1배+스나이퍼",
            "label": "정기 1배 유지 + 여윳돈 스나이퍼 집중 투입",
            "action": "예: 월 정기 적립(100만원) 유지 + 따로 모아둔 여윳돈(예: +200만원) 집중 분할 투입",
            "color": "#15803d",
        }
    if score >= 70:
        return {
            "multiplier": 2.0,
            "short": "1배+여윳돈",
            "label": "정기 1배 유지 + 모아둔 여윳돈 1차 분할 투입",
            "action": "예: 월 정기 적립(100만원) 유지 + 모아둔 여윳돈(예: +100만원) 2~3주 간격 추가 매수",
            "color": "#1d4ed8",
        }
    if score >= 45:
        return {
            "multiplier": 1.0,
            "short": "정기 1배 유지",
            "label": "평소 정기 적립금 그대로 유지 (1배)",
            "action": "예: 매달 100만원 적립 시 → 깎지 말고 평소대로 100만원 그대로 적립 (여윳돈은 70점↑ 대기)",
            "color": "#b45309",
        }
    if score >= 25:
        return {
            "multiplier": 1.0,
            "short": "정기 1배(여윳돈비축)",
            "label": "정기 적립 1배 유지 · 여윳돈은 현금 비축",
            "action": "월 정기 적립금(1배)은 줄이지 말고 그대로 사되, 보너스·여윳돈은 파킹통장에 모아두세요",
            "color": "#c2410c",
        }
    return {
        "multiplier": 1.0,
        "short": "정기 1배(추격금지)",
        "label": "정기 적립 1배 유지 · 추가 추격매수 금지",
        "action": "과열 구간: 월 정기 적립(1배)만 기계적으로 유지하고, 여윳돈 추가·추격 매수는 멈추세요",
        "color": "#b91c1c",
    }


def compute_ftd_series(df: pd.DataFrame, min_dd: float = -8.0, min_gain: float = 1.5) -> pd.Series:
    """Detect William O'Neil Follow-Through Days (day 4..10 bounce after correction low on higher volume)."""
    if df is None or len(df) < 60:
        return pd.Series(False, index=df.index if df is not None else None, dtype=bool)
    c = df["Close"]
    v = df["Volume"] if "Volume" in df.columns else pd.Series(0.0, index=df.index)
    pct1 = c.pct_change() * 100.0
    vol_up = (v > v.shift(1)).fillna(False)

    high_1y = df["High"].rolling(252, min_periods=60).max()
    dd_from_1y = (df["Low"] / high_1y - 1.0) * 100.0
    is_new_20d_low = df["Low"] <= df["Low"].rolling(20).min()
    in_corr = dd_from_1y.rolling(20).min() <= min_dd

    sig = pd.Series(False, index=df.index, dtype=bool)
    days_since_low = 999
    low_ref = float("nan")
    for i in range(60, len(df)):
        if bool(is_new_20d_low.iloc[i]) and pd.notna(dd_from_1y.iloc[i]) and float(dd_from_1y.iloc[i]) <= min_dd:
            days_since_low = 0
            low_ref = float(df["Low"].iloc[i])
        else:
            days_since_low += 1
            if low_ref == low_ref and float(c.iloc[i]) < low_ref:
                days_since_low = 0
                low_ref = float(df["Low"].iloc[i])

        if 4 <= days_since_low <= 10 and bool(in_corr.iloc[i]):
            if pd.notna(pct1.iloc[i]) and float(pct1.iloc[i]) >= min_gain and bool(vol_up.iloc[i]):
                sig.iloc[i] = True
                days_since_low = 999
    return sig


def compute_rsi_turn_series(
    rsi: pd.Series,
    min_rsi: float = 30.0,
    bounce: float = 4.0,
    max_rsi: float = 48.0,
    turn_window: int = 5,
) -> pd.Series:
    """Detect RSI oversold rebound (12d min <= min_rsi and bounced >= bounce while <= max_rsi) over turn_window."""
    if rsi is None or len(rsi) == 0:
        return pd.Series(False, index=rsi.index if rsi is not None else None, dtype=bool)
    rsi_12d_min = rsi.rolling(12).min()
    turn = (rsi_12d_min <= min_rsi) & (rsi >= rsi_12d_min + bounce) & (rsi <= max_rsi)
    return turn.rolling(turn_window).max().fillna(0).astype(bool)


def compute_reversal_pts_series(
    df: pd.DataFrame,
    rsi: pd.Series,
    vix: pd.Series | None = None,
    vix3m: pd.Series | None = None,
    hyg: pd.Series | None = None,
    ief: pd.Series | None = None,
    dd: pd.Series | None = None,
    fg: pd.Series | None = None,
) -> tuple[pd.Series, pd.Series]:
    """Compute v3-slim Pillar-5 (0~20pt) Wall Street reversal confirmation series and tier label series.

    Eliminates vixPanic double-counting (already scored in Pillar 3), unifies VIX backwardation unwind
    at >=1.03 -> <1.00 (20pt), and gates HYG credit stability (+5pt) to drawdown/fear regimes only.
    """
    idx = df.index
    ftd8_win12 = compute_ftd_series(df, min_dd=-8.0, min_gain=1.5).rolling(12).max().fillna(0).astype(bool)
    rsi_turn_win5 = compute_rsi_turn_series(rsi, min_rsi=30.0, bounce=4.0, max_rsi=48.0, turn_window=5)

    if vix is not None and vix3m is not None:
        vr = (vix / vix3m).reindex(idx).ffill()
        vr12_max = vr.rolling(12).max()
        vix_unwind = ((vr12_max >= 1.03) & (vr < 1.00)).fillna(False)
    else:
        vix_unwind = pd.Series(False, index=idx, dtype=bool)

    if dd is not None:
        dd_s = dd.reindex(idx).fillna(0.0)
    elif "Drawdown_Pct" in df.columns:
        dd_s = df["Drawdown_Pct"].fillna(0.0)
    else:
        ref_h = df["High"].rolling(2520, min_periods=200).max()
        dd_s = ((df["Close"] / ref_h - 1.0) * 100.0).fillna(0.0)

    if fg is not None:
        fg_s = fg.reindex(idx).fillna(50.0)
    else:
        fg_s = pd.Series(50.0, index=idx)

    if hyg is not None and ief is not None:
        hi = (hyg / ief).reindex(idx).ffill()
        hi_ma20 = hi.rolling(20).mean()
        hi_5d = hi.pct_change(5) * 100.0
        hyg_raw = ((hi >= hi_ma20) | (hi_5d >= 0.25)).fillna(False)
        hyg_ok = (hyg_raw & ((dd_s <= -8.0) | (fg_s <= 40.0))).fillna(False)
    else:
        hyg_ok = pd.Series(False, index=idx, dtype=bool)

    pts = pd.Series(0, index=idx, dtype=int)
    label = pd.Series("반전 대기", index=idx, dtype=object)

    tiers = [
        (hyg_ok, 5, "신용안정(HYG)"),
        (rsi_turn_win5, 13, "RSI 반등확인"),
        (ftd8_win12, 17, "오닐 FTD 확인"),
        (vix_unwind, 20, "VIX 1.03 해소"),
    ]
    for mask, score, lbl in tiers:
        m = mask.fillna(False).astype(bool)
        pts = pts.where(~m, score)
        label = label.where(~m, lbl)
    return pts, label


def summarize_reversal_context(
    vix_s: pd.Series | None,
    vix3m_s: pd.Series | None,
    hyg_s: pd.Series | None,
    ief_s: pd.Series | None,
) -> dict:
    """Summarize latest VIX/VIX3M term-structure unwind and HYG/IEF credit-spread posture."""
    vix_ratio = None
    vix_12d_max = None
    vix_unwind = False
    vix_panic = False

    if vix_s is not None and vix3m_s is not None and len(vix_s) > 0 and len(vix3m_s) > 0:
        vr = (vix_s / vix3m_s.reindex(vix_s.index).ffill()).dropna()
        if len(vr) > 0:
            vix_ratio = float(vr.iloc[-1])
            vix_12d_max = float(vr.tail(12).max())
            vix_unwind = vix_12d_max >= 1.03 and vix_ratio < 1.00
            vix_panic = vix_ratio >= 1.03

    hyg_ok = False
    hyg_above_ma20 = False
    hyg_ief_5d = None
    if hyg_s is not None and ief_s is not None and len(hyg_s) >= 20 and len(ief_s) >= 20:
        hi = (hyg_s / ief_s.reindex(hyg_s.index).ffill()).dropna()
        if len(hi) >= 20:
            ma20 = float(hi.tail(20).mean())
            hyg_above_ma20 = float(hi.iloc[-1]) >= ma20
            hyg_ief_5d = float((hi.iloc[-1] / hi.iloc[-6] - 1.0) * 100.0) if len(hi) >= 6 else 0.0
            hyg_ok = hyg_above_ma20 or hyg_ief_5d >= 0.25

    vix_price = float(vix_s.iloc[-1]) if (vix_s is not None and len(vix_s) > 0) else None
    return {
        "vix_price": vix_price,
        "vix_ratio": vix_ratio,
        "vix_12d_max": vix_12d_max,
        "vix_unwind": vix_unwind,
        "vix_unwind_103": vix_unwind,
        "vix_panic": vix_panic,
        "hyg_ok": hyg_ok,
        "hyg_above_ma20": hyg_above_ma20,
        "hyg_ief_5d": hyg_ief_5d,
    }


def lerp_score(val: float, best_val: float, worst_val: float, max_pts: int = 20) -> int:
    """Linearly map val from worst_val (0) to best_val (max_pts); max_pts only at/beyond best_val."""
    if worst_val == best_val:
        return 0
    if best_val < worst_val:
        if val <= best_val:
            return max_pts
        if val >= worst_val:
            return 0
        ratio = (worst_val - val) / (worst_val - best_val)
    else:
        if val >= best_val:
            return max_pts
        if val <= worst_val:
            return 0
        ratio = (val - worst_val) / (best_val - worst_val)
    return max(0, min(max_pts - 1, int(ratio * max_pts)))


def score_orthogonal_pillars(
    fg_val: float,
    rsi_val: float | None,
    mfi_val: float | None,
    dd_val: float,
    disp200: float | None,
    vix_val: float | None,
    vix_ratio: float | None,
    rev_pts: int,
) -> dict:
    """Compute v3-slim anti-overfitting orthogonal 5-pillar score (20x5 = 100 pts).

    Eliminates RSI+MFI multicollinearity, uses standard round thresholds (RSI 30..70, MFI 20..80, VIX 30..14),
    and adds a dedicated 20-pt VIX Volatility & Term-Structure stress pillar.
    """
    fg_p = lerp_score(float(fg_val), 15.0, 80.0, 20)
    rsi_p = lerp_score(float(rsi_val), 30.0, 70.0, 20) if rsi_val is not None else 10
    mfi_p = lerp_score(float(mfi_val), 20.0, 80.0, 20) if mfi_val is not None else rsi_p
    rm_p = int(round((rsi_p + mfi_p) / 2.0))

    vol_p = lerp_score(float(vix_val), 30.0, 14.0, 10) if (vix_val is not None and pd.notna(vix_val)) else 5
    vr_p = lerp_score(float(vix_ratio), 1.05, 0.85, 10) if (vix_ratio is not None and pd.notna(vix_ratio)) else 5
    vix_p = vol_p + vr_p

    dd20 = lerp_score(float(dd_val), -20.0, -1.0, 20)
    disp20 = lerp_score(float(disp200), -12.0, 8.0, 20) if (disp200 is not None and pd.notna(disp200)) else 10
    val_p = int(round((dd20 + disp20) / 2.0))

    total = max(0, min(100, fg_p + rm_p + vix_p + val_p + int(rev_pts)))
    return {
        "fg_pts": fg_p,
        "rsi_pts": rsi_p,
        "mfi_pts": mfi_p,
        "rm_pts": rm_p,
        "vol_pts": vol_p,
        "vr_pts": vr_p,
        "vix_pts": vix_p,
        "dd20": dd20,
        "disp20": disp20,
        "val_pts": val_p,
        "rev_pts": int(rev_pts),
        "total": total,
    }


def build_fg_proxy_series(
    df_idx: pd.DataFrame,
    sp_close: pd.Series | None,
    vix_close: pd.Series | None,
    cnn_history: pd.DataFrame | None = None,
) -> pd.Series:
    """Build daily Fear & Greed series (live CNN 1Y history + vol/mom/RSI proxy for earlier dates)."""
    rv20 = df_idx["Close"].pct_change().rolling(20).std() * (252 ** 0.5) * 100.0
    if vix_close is not None and len(vix_close) > 0:
        vol_used = vix_close.reindex(df_idx.index).ffill().combine_first(rv20)
    else:
        vol_used = rv20

    mom_src = sp_close.reindex(df_idx.index).ffill() if (sp_close is not None and len(sp_close) > 0) else df_idx["Close"]
    ma125 = mom_src.rolling(125).mean()
    mom_pct = (mom_src / ma125 - 1.0) * 100.0
    mom_rsi = compute_rsi(mom_src, 14)

    vol_score = (100.0 - (vol_used - 11.0) * 3.2).clip(0.0, 100.0)
    mom_score = (50.0 + mom_pct * 4.5).clip(0.0, 100.0)
    fg = (0.45 * vol_score + 0.35 * mom_score + 0.20 * mom_rsi.clip(0.0, 100.0)).clip(0.0, 100.0)

    if cnn_history is not None and not cnn_history.empty:
        cnn_s = cnn_history.copy()
        cnn_s["dt"] = pd.to_datetime(cnn_s["date"]).dt.normalize()
        cnn_daily = cnn_s.groupby("dt")["score"].last()
        for dt, val in cnn_daily.items():
            if dt in fg.index:
                fg.loc[dt] = float(val)
    return fg


def compute_m1_score_series(
    df_idx: pd.DataFrame,
    fg_series: pd.Series,
    vix_close: pd.Series | None = None,
    vix3m_close: pd.Series | None = None,
    hyg_close: pd.Series | None = None,
    ief_close: pd.Series | None = None,
) -> pd.DataFrame:
    """Compute daily M2 orthogonal (5-Pillar 20x5) Buy Score, DD, Disp200, and Reversal tag."""
    rsi = df_idx["RSI_14"]
    mfi = df_idx["MFI_14"]
    dd = df_idx["Drawdown_Pct"]
    disp = (df_idx["Close"] / df_idx["MA_200"] - 1.0) * 100.0
    rev_pts, rev_lbl = compute_reversal_pts_series(
        df_idx, rsi, vix=vix_close, vix3m=vix3m_close, hyg=hyg_close, ief=ief_close, dd=dd, fg=fg_series
    )

    rv20 = df_idx["Close"].pct_change().rolling(20).std() * (252 ** 0.5) * 100.0
    if vix_close is not None and len(vix_close) > 0:
        vx_s = vix_close.reindex(df_idx.index).ffill().combine_first(rv20)
    else:
        vx_s = rv20
    if vix3m_close is not None and len(vix3m_close) > 0:
        vr_s = (vx_s / vix3m_close.reindex(df_idx.index).ffill()).fillna(0.95)
    else:
        vr_s = pd.Series(0.95, index=df_idx.index)

    scores = []
    for dt in df_idx.index:
        fg_v = fg_series.loc[dt]
        rsi_v = rsi.loc[dt]
        mfi_v = mfi.loc[dt]
        dd_v = dd.loc[dt]
        disp_v = disp.loc[dt]
        vx_v = vx_s.loc[dt]
        vr_v = vr_s.loc[dt]
        rev_v = rev_pts.loc[dt]
        if pd.isna(fg_v) or pd.isna(rsi_v) or pd.isna(dd_v):
            scores.append(float("nan"))
            continue
        p = score_orthogonal_pillars(
            fg_val=float(fg_v),
            rsi_val=float(rsi_v),
            mfi_val=float(mfi_v) if pd.notna(mfi_v) else None,
            dd_val=float(dd_v),
            disp200=float(disp_v) if pd.notna(disp_v) else None,
            vix_val=float(vx_v) if pd.notna(vx_v) else None,
            vix_ratio=float(vr_v) if pd.notna(vr_v) else 0.95,
            rev_pts=int(rev_v),
        )
        scores.append(float(p["total"]))

    return pd.DataFrame(
        {
            "Score": scores,
            "DD": dd,
            "Disp200": disp,
            "Rev_Pts": rev_pts,
            "Rev_Label": rev_lbl,
        },
        index=df_idx.index,
    )
