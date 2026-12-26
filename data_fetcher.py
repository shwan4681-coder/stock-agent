"""Real-time free market data fetcher (Yahoo Finance + CNN Fear & Greed Index)."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import threading
from zoneinfo import ZoneInfo
import pandas as pd
import requests
import streamlit as st
from streamlit.runtime.scriptrunner import add_script_run_ctx, get_script_run_ctx
import yfinance as yf

from indicators import (
    build_fg_proxy_series,
    compute_m1_score_series,
    summarize_index,
    summarize_reversal_context,
)

FETCHER_REV = "m3_slim_v5_treasury"

CNN_FG_URL = "https://production.dataviz.cnn.io/index/fearandgreed/graphdata"
CNN_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://edition.cnn.com/markets/fear-and-greed",
}


def _clean_yf_history(hist: pd.DataFrame) -> pd.DataFrame:
    if hist is None or hist.empty:
        return pd.DataFrame()
    df = hist.copy()
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [c[0] for c in df.columns]
    if getattr(df.index, "tz", None) is not None:
        df.index = df.index.tz_localize(None)
    return df[["Open", "High", "Low", "Close", "Volume"]].dropna(subset=["Close"])


@st.cache_data(ttl=900, show_spinner=False)
def _fetch_index_history(symbol: str, period: str) -> pd.DataFrame:
    """Daily bars (10y download): refreshed every 15 min; the live quote is overlaid every minute in fetch_index_data."""
    hist = _clean_yf_history(yf.Ticker(symbol).history(period=period, interval="1d", auto_adjust=False))
    if hist.empty:  # raise so an empty download is never cached
        raise RuntimeError(f"{symbol} 데이터를 불러오지 못했습니다.")
    return hist


@st.cache_data(ttl=60, show_spinner=False)
def fetch_index_data(symbol: str, name: str, period: str = "10y") -> dict:
    """Fetch historical + latest market data from Yahoo Finance (no API key required)."""
    hist = _fetch_index_history(symbol, period).copy()
    ticker = yf.Ticker(symbol)

    # Overlay latest intraday/close quote; append new US trading-date row instead of overwriting yesterday's bar
    try:
        fast = ticker.fast_info
        live_price = getattr(fast, "last_price", None)
        if live_price is None and isinstance(fast, dict):
            live_price = fast.get("lastPrice") or fast.get("last_price")
        if live_price and live_price > 0:
            live_f = float(live_price)
            last_idx = hist.index[-1]
            now_et = datetime.now(ZoneInfo("America/New_York"))
            if last_idx.date() == now_et.date():
                hist.loc[last_idx, "Close"] = live_f
                if live_f > float(hist.loc[last_idx, "High"]):
                    hist.loc[last_idx, "High"] = live_f
                if live_f < float(hist.loc[last_idx, "Low"]):
                    hist.loc[last_idx, "Low"] = live_f
            elif last_idx.date() < now_et.date() and now_et.weekday() < 5:
                prev_close_fi = getattr(fast, "regular_market_previous_close", None)
                if prev_close_fi is None and isinstance(fast, dict):
                    prev_close_fi = fast.get("regularMarketPreviousClose")
                last_close = float(hist.loc[last_idx, "Close"])
                if prev_close_fi and last_close > 0 and abs(float(prev_close_fi) - last_close) / last_close < 0.005:
                    if abs(live_f - float(prev_close_fi)) / float(prev_close_fi) > 1e-6:
                        day_open = fast.get("open") if isinstance(fast, dict) else getattr(fast, "open", None)
                        day_high = fast.get("dayHigh") if isinstance(fast, dict) else getattr(fast, "day_high", None)
                        day_low = fast.get("dayLow") if isinstance(fast, dict) else getattr(fast, "day_low", None)
                        last_vol = fast.get("lastVolume") if isinstance(fast, dict) else getattr(fast, "last_volume", None)
                        new_ts = pd.Timestamp(now_et.date())
                        hist.loc[new_ts] = {
                            "Open": float(day_open) if day_open else live_f,
                            "High": max(float(day_high) if day_high else live_f, live_f),
                            "Low": min(float(day_low) if day_low else live_f, live_f),
                            "Close": live_f,
                            "Volume": float(last_vol) if last_vol else float(hist.loc[last_idx, "Volume"]),
                        }
    except Exception:
        pass

    return summarize_index(hist, symbol=symbol, name=name)


@st.cache_data(ttl=120, show_spinner=False)
def fetch_vix() -> dict:
    """Fetch CBOE Volatility Index (^VIX) as auxiliary sentiment indicator."""
    try:
        ticker = yf.Ticker("^VIX")
        hist = _clean_yf_history(ticker.history(period="6mo", interval="1d"))
        if hist.empty:
            return {"price": None, "change_pct": 0.0}
        price = float(hist["Close"].iloc[-1])
        prev = float(hist["Close"].iloc[-2]) if len(hist) >= 2 else price
        chg_pct = ((price - prev) / prev * 100.0) if prev else 0.0
        return {"price": price, "change_pct": chg_pct}
    except Exception:
        return {"price": None, "change_pct": 0.0}


def rating_to_korean(rating: str) -> tuple[str, str]:
    """Map CNN rating string to (Korean label, accent hex color)."""
    r = (rating or "").strip().lower()
    if "extreme fear" in r:
        return "극단적 공포", "#ef4444"
    if "fear" in r:
        return "공포", "#f97316"
    if "extreme greed" in r:
        return "극단적 탐욕", "#10b981"
    if "greed" in r:
        return "탐욕", "#22c55e"
    return "중립", "#eab308"


def score_to_rating(score: float) -> str:
    if score < 25:
        return "extreme fear"
    if score < 45:
        return "fear"
    if score <= 55:
        return "neutral"
    if score <= 75:
        return "greed"
    return "extreme greed"


@st.cache_data(ttl=180, show_spinner=False)
def fetch_fear_and_greed() -> dict:
    """Fetch live CNN Fear & Greed Index with 1-year history (fallback to VIX estimate)."""
    try:
        resp = requests.get(CNN_FG_URL, headers=CNN_HEADERS, timeout=10)
        resp.raise_for_status()
        payload = resp.json()
        fg = payload.get("fear_and_greed", {})
        score = float(fg["score"])
        rating = fg.get("rating") or score_to_rating(score)
        kr_label, color = rating_to_korean(rating)

        hist_raw = payload.get("fear_and_greed_historical", {}).get("data", [])
        hist_rows = []
        for pt in hist_raw:
            ts_ms = pt.get("x")
            val = pt.get("y")
            if ts_ms is not None and val is not None:
                dt = datetime.fromtimestamp(ts_ms / 1000.0, tz=timezone.utc).replace(tzinfo=None)
                hist_rows.append({"date": dt, "score": float(val), "rating": pt.get("rating", "")})
        hist_df = pd.DataFrame(hist_rows).sort_values("date") if hist_rows else pd.DataFrame(columns=["date", "score", "rating"])

        return {
            "source": "CNN Fear & Greed Index (실시간)",
            "is_fallback": False,
            "score": score,
            "rating": rating,
            "kr_label": kr_label,
            "color": color,
            "timestamp": fg.get("timestamp", ""),
            "previous_close": float(fg.get("previous_close", score)),
            "previous_1_week": float(fg.get("previous_1_week", score)),
            "previous_1_month": float(fg.get("previous_1_month", score)),
            "previous_1_year": float(fg.get("previous_1_year", score)),
            "history": hist_df,
        }
    except Exception as exc:
        # Calibrated fallback using VIX + S&P 500 125d momentum + RSI (r=0.77 with CNN)
        vix = fetch_vix()
        vix_val = float(vix.get("price") or 20.0)
        try:
            sp_hist = _clean_yf_history(yf.Ticker("^GSPC").history(period="1y", interval="1d", auto_adjust=False))
            vix_s = pd.Series(vix_val, index=sp_hist.index)
            proxy_s = build_fg_proxy_series(sp_hist, sp_hist["Close"], vix_s)
            est_score = float(proxy_s.dropna().iloc[-1])
        except Exception:
            est_score = float(max(0.0, min(100.0, 100.0 - (vix_val - 11.0) * 3.2)))
        rating = score_to_rating(est_score)
        kr_label, color = rating_to_korean(rating)
        return {
            "source": f"VIX·모멘텀 추정치 (CNN 일시 지연: {exc})",
            "is_fallback": True,
            "score": est_score,
            "rating": rating,
            "kr_label": f"{kr_label} (추정)",
            "color": color,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "previous_close": est_score,
            "previous_1_week": est_score,
            "previous_1_month": est_score,
            "previous_1_year": est_score,
            "history": pd.DataFrame(columns=["date", "score", "rating"]),
        }


@st.cache_data(ttl=300, show_spinner=False)
def fetch_reversal_context() -> dict:
    """Fetch 10-year VIX, VIX3M, HYG, and IEF closes and summarize v3-slim reversal context + series."""
    try:
        raw = yf.download(
            ["^VIX", "^VIX3M", "HYG", "IEF"],
            period="10y",
            interval="1d",
            auto_adjust=True,
            progress=False,
            threads=True,
        )
        closes = raw["Close"] if isinstance(raw.columns, pd.MultiIndex) else pd.DataFrame()
        if getattr(closes.index, "tz", None) is not None:
            closes.index = closes.index.tz_localize(None)
        closes.index = pd.to_datetime(closes.index).normalize()
        vix_s = closes["^VIX"].dropna() if "^VIX" in closes.columns else None
        vix3m_s = closes["^VIX3M"].dropna() if "^VIX3M" in closes.columns else None
        hyg_s = closes["HYG"].dropna() if "HYG" in closes.columns else None
        ief_s = closes["IEF"].dropna() if "IEF" in closes.columns else None
        summary = summarize_reversal_context(vix_s, vix3m_s, hyg_s, ief_s)
        summary["series"] = {"vix": vix_s, "vix3m": vix3m_s, "hyg": hyg_s, "ief": ief_s}
        return summary
    except Exception:
        summary = summarize_reversal_context(None, None, None, None)
        summary["series"] = {}
        return summary


def _compute_idx_m1_history(
    idx_dict: dict,
    sp_close: pd.Series,
    cnn_hist: pd.DataFrame | None,
    rev_series: dict,
) -> pd.DataFrame:
    df_idx = idx_dict["df"]
    fg_s = build_fg_proxy_series(df_idx, sp_close, rev_series.get("vix"), cnn_history=cnn_hist)
    return compute_m1_score_series(
        df_idx,
        fg_s,
        vix_close=rev_series.get("vix"),
        vix3m_close=rev_series.get("vix3m"),
        hyg_close=rev_series.get("hyg"),
        ief_close=rev_series.get("ief"),
    )


def _run_parallel(calls: dict) -> dict:
    """Run independent (individually cached) fetchers concurrently, keeping Streamlit's script context."""
    ctx = get_script_run_ctx(suppress_warning=True)  # None when refreshed by a background thread

    def bind(fn, args):
        def run():
            if ctx is not None:
                add_script_run_ctx(threading.current_thread(), ctx)
            return fn(*args)
        return run

    with ThreadPoolExecutor(max_workers=len(calls)) as pool:
        futures = {key: pool.submit(bind(fn, args)) for key, (fn, args) in calls.items()}
        return {key: fut.result() for key, fut in futures.items()}


@st.cache_data(ttl=60, show_spinner=False)
def load_all_market_data(nasdaq_symbol: str = "^IXIC") -> dict:
    """Load S&P 500, NASDAQ (Composite + 100), VIX, CNN Fear & Greed Index, and 10Y buy-index chart history.

    Cached for 60s so reruns (clicks, auto-refresh) reuse the 10-year buy-index histories instead of recomputing them.
    """
    got = _run_parallel({
        "sp500": (fetch_index_data, ("^GSPC", "S&P 500", "10y")),
        "nasdaq_comp": (fetch_index_data, ("^IXIC", "NASDAQ 종합", "10y")),
        "nasdaq_100": (fetch_index_data, ("^NDX", "NASDAQ 100", "10y")),
        "vix": (fetch_vix, ()),
        "fg": (fetch_fear_and_greed, ()),
        "reversal": (fetch_reversal_context, ()),
    })
    sp500, nasdaq_comp, nasdaq_100 = got["sp500"], got["nasdaq_comp"], got["nasdaq_100"]
    vix, fg, reversal = got["vix"], got["fg"], got["reversal"]

    rev_series = reversal.get("series") or {}
    sp_close = sp500["df"]["Close"]
    cnn_hist = fg.get("history")

    nasdaq_comp["m1_history"] = _compute_idx_m1_history(nasdaq_comp, sp_close, cnn_hist, rev_series)
    nasdaq_100["m1_history"] = _compute_idx_m1_history(nasdaq_100, sp_close, cnn_hist, rev_series)

    sp_m1 = _compute_idx_m1_history(sp500, sp_close, cnn_hist, rev_series)
    nq_m1 = nasdaq_comp["m1_history"].reindex(sp_m1.index)
    use_mkt_85 = (nq_m1["Score"] >= 85) & (sp_m1["Score"].fillna(0) < 85)
    use_mkt_70 = (nq_m1["Score"] >= 70) & (nq_m1["Score"] < 85) & (sp_m1["Score"].fillna(0) < 70)
    use_mkt = use_mkt_85 | use_mkt_70
    if bool(use_mkt.any()):
        sp_m1.loc[use_mkt, "Score"] = nq_m1.loc[use_mkt, "Score"]
        sp_m1.loc[use_mkt, "Rev_Label"] = "시장M1 · " + nq_m1.loc[use_mkt, "Rev_Label"].astype(str)
    sp500["m1_history"] = sp_m1

    selected_nasdaq = nasdaq_comp if nasdaq_symbol == "^IXIC" else nasdaq_100
    return {
        "sp500": sp500,
        "nasdaq": selected_nasdaq,
        "nasdaq_comp": nasdaq_comp,
        "nasdaq_100": nasdaq_100,
        "vix": vix,
        "fear_greed": fg,
        "reversal": reversal,
    }


@st.cache_data(ttl=300, show_spinner=False)
def fetch_treasury_chart_data(period: str = "10y") -> dict:
    """Load US Treasury benchmark yields (^TNX 10Y, 2YY=F 2Y, ^TYX 30Y, ^IRX 3M) and 20Y+ bond ETF (TLT)."""
    tickers = ["^TNX", "^TYX", "^IRX", "2YY=F", "TLT"]
    try:
        raw = yf.download(tickers, period=period, interval="1d", auto_adjust=False, progress=False)
    except Exception:
        return {}
    if raw is None or raw.empty:
        return {}

    closes = raw["Close"] if isinstance(raw.columns, pd.MultiIndex) else raw
    if getattr(closes.index, "tz", None) is not None:
        closes.index = closes.index.tz_localize(None)

    def _col(sym: str) -> pd.Series:
        if sym not in closes.columns:
            return pd.Series(dtype=float)
        return pd.to_numeric(closes[sym], errors="coerce").dropna()

    y10 = _col("^TNX")
    if y10.empty or len(y10) < 10:
        return {}

    df = pd.DataFrame(index=y10.index)
    df["Y10"] = y10
    df["Y2"] = _col("2YY=F").reindex(df.index).ffill(limit=3)
    df["Y30"] = _col("^TYX").reindex(df.index).ffill(limit=3)
    df["Y3M"] = _col("^IRX").reindex(df.index).ffill(limit=3)
    df["TLT"] = _col("TLT").reindex(df.index).ffill(limit=3)

    df["Y10_MA20"] = df["Y10"].rolling(20).mean()
    df["Y10_MA50"] = df["Y10"].rolling(50).mean()
    df["Y10_MA200"] = df["Y10"].rolling(200).mean()

    df["TLT_MA20"] = df["TLT"].rolling(20).mean()
    df["TLT_MA50"] = df["TLT"].rolling(50).mean()
    df["TLT_MA200"] = df["TLT"].rolling(200).mean()

    df["Spread_10_2"] = df["Y10"] - df["Y2"]
    df["Spread_10_3M"] = df["Y10"] - df["Y3M"]

    y10_last = float(df["Y10"].iloc[-1])
    y10_prev = float(df["Y10"].iloc[-2]) if len(df) >= 2 else y10_last
    y2_s = df["Y2"].dropna()
    y30_s = df["Y30"].dropna()
    sp10_2_s = df["Spread_10_2"].dropna()
    sp10_3m_s = df["Spread_10_3M"].dropna()
    tlt_s = df["TLT"].dropna()

    return {
        "df": df,
        "y10_last": y10_last,
        "y10_chg_1d": y10_last - y10_prev,
        "y2_last": float(y2_s.iloc[-1]) if not y2_s.empty else None,
        "y30_last": float(y30_s.iloc[-1]) if not y30_s.empty else None,
        "spread_10_2": float(sp10_2_s.iloc[-1]) if not sp10_2_s.empty else None,
        "spread_10_3m": float(sp10_3m_s.iloc[-1]) if not sp10_3m_s.empty else None,
        "tlt_last": float(tlt_s.iloc[-1]) if not tlt_s.empty else None,
        "tlt_ath": float(tlt_s.max()) if not tlt_s.empty else None,
    }
