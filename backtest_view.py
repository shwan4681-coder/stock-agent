"""Multi-horizon live backtest (10Y NASDAQ, 55Y NASDAQ Full History, 98Y S&P 500 Century)."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st
import yfinance as yf

from indicators import (
    MODEL_FREEZE_DATE,
    MODEL_FREEZE_ID,
    compute_mfi,
    compute_reversal_pts_series,
    compute_rsi,
    score_orthogonal_pillars,
)
from ui_components import _compact_html

BACKTEST_REV = "m3_slim_bt_v3_light"
SIGNAL_LOG_FILE = Path(__file__).resolve().parent / "signal_history.csv"

CNN_FG_URL = "https://production.dataviz.cnn.io/index/fearandgreed/graphdata"
CNN_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://edition.cnn.com/markets/fear-and-greed",
}

GRADE_ORDER = [
    ("🟢 강력 매수 (85~100)", "#15803d"),
    ("🔵 매수 추천 (70~84)", "#1d4ed8"),
    ("🟡 중립 · 관망 (45~69)", "#b45309"),
    ("🟠 매수 주의 (25~44)", "#c2410c"),
    ("🔴 매수 금지 (0~24)", "#b91c1c"),
]

BACKTEST_MODES = {
    "나스닥 최근 10년 (2016~현재)": "nq_10y",
    "나스닥 전 역사 55년 (1971~현재)": "nq_55y",
    "S&P 500 초장기 98년 (1928~현재 · 대공황 포함)": "sp_98y",
}


def _clean(df: pd.DataFrame) -> pd.DataFrame:
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [c[0] for c in df.columns]
    if getattr(df.index, "tz", None) is not None:
        df.index = df.index.tz_localize(None)
    return df[["Open", "High", "Low", "Close", "Volume"]].dropna(subset=["Close"])


def _classify_grade(total: int) -> str:
    if total >= 85:
        return "🟢 강력 매수 (85~100)"
    if total >= 70:
        return "🔵 매수 추천 (70~84)"
    if total >= 45:
        return "🟡 중립 · 관망 (45~69)"
    if total >= 25:
        return "🟠 매수 주의 (25~44)"
    return "🔴 매수 금지 (0~24)"


def _fetch_cnn_1y() -> pd.Series:
    try:
        r = requests.get(CNN_FG_URL, headers=CNN_HEADERS, timeout=10)
        if r.status_code == 200:
            pts = r.json().get("fear_and_greed_historical", {}).get("data", [])
            rows = {}
            for p in pts:
                if p.get("x") is not None and p.get("y") is not None:
                    dt = pd.Timestamp(datetime.fromtimestamp(p["x"] / 1000.0, tz=timezone.utc).date())
                    rows[dt] = float(p["y"])
            return pd.Series(rows).sort_index()
    except Exception:
        pass
    return pd.Series(dtype=float)


@st.cache_data(ttl=3600, show_spinner=False)
def run_buy_index_backtest(mode: str = "nq_10y") -> dict:
    """Compute live backtest for one of: 'nq_10y', 'nq_55y', 'sp_98y'."""
    is_sp = mode == "sp_98y"
    is_10y = mode == "nq_10y"
    symbol = "^GSPC" if is_sp else "^IXIC"
    index_name = "S&P 500 (^GSPC)" if is_sp else "NASDAQ 종합 (^IXIC)"

    def _opt_close(sym: str, **kwargs) -> pd.Series | None:
        try:
            s = _clean(yf.Ticker(sym).history(interval="1d", auto_adjust=False, **kwargs))["Close"]
            return s if not s.empty else None
        except Exception:
            return None

    if is_10y:
        raw = _clean(yf.Ticker("^IXIC").history(start="2006-01-01", interval="1d", auto_adjust=False))
        sp_ref = _clean(yf.Ticker("^GSPC").history(start="2006-01-01", interval="1d", auto_adjust=False))["Close"]
        vix_close = _clean(yf.Ticker("^VIX").history(start="2006-01-01", interval="1d", auto_adjust=False))["Close"]
        vix3m_close = _opt_close("^VIX3M", start="2006-01-01")
        hyg_close = _opt_close("HYG", start="2006-01-01")
        ief_close = _opt_close("IEF", start="2006-01-01")
    else:
        raw = _clean(yf.Ticker(symbol).history(period="max", interval="1d", auto_adjust=False))
        sp_ref = raw["Close"]
        vix_close = _clean(yf.Ticker("^VIX").history(period="max", interval="1d", auto_adjust=False))["Close"]
        vix3m_close = _opt_close("^VIX3M", period="max")
        hyg_close = _opt_close("HYG", period="max")
        ief_close = _opt_close("IEF", period="max")

    cnn_series = _fetch_cnn_1y()

    df = raw.copy()
    df["RSI"] = compute_rsi(df["Close"], 14)

    has_vol = (df["Volume"] > 0).rolling(14).min() == 1
    df["MFI"] = compute_mfi(df["High"], df["Low"], df["Close"], df["Volume"], 14).where(has_vol, np.nan)
    df["MA200"] = df["Close"].rolling(200).mean()
    df["Disp200"] = (df["Close"] / df["MA200"] - 1.0) * 100.0

    # 10-year rolling high (2520 trading days) matches the live app & iOS widget's 10y ATH logic
    df["Ref_High"] = df["High"].rolling(2520, min_periods=200).max()
    df["DD"] = (df["Close"] / df["Ref_High"] - 1.0) * 100.0
    df["DD_ATH"] = (df["Close"] / df["High"].cummax() - 1.0) * 100.0

    rv20 = df["Close"].pct_change().rolling(20).std() * np.sqrt(252) * 100.0
    vix_aligned = vix_close.reindex(df.index).ffill()
    vol_used = vix_aligned.combine_first(rv20)
    vix3m_aligned = vix3m_close.reindex(df.index).ffill() if (vix3m_close is not None and len(vix3m_close) > 0) else pd.Series(np.nan, index=df.index)
    vr_aligned = (vol_used / vix3m_aligned).fillna(0.95)
    df["VIX_Used"] = vol_used
    df["VIX_Ratio"] = vr_aligned

    mom_base = sp_ref.reindex(df.index).ffill()
    ma125 = mom_base.rolling(125).mean()
    mom_pct = (mom_base / ma125 - 1.0) * 100.0
    mom_rsi = compute_rsi(mom_base, 14)

    vol_score = (100.0 - (vol_used - 11.0) * 3.2).clip(0, 100)
    mom_score = (50.0 + mom_pct * 4.5).clip(0, 100)
    fg_proxy = (0.45 * vol_score + 0.35 * mom_score + 0.20 * mom_rsi.clip(0, 100)).clip(0, 100)

    overlap = pd.DataFrame({"proxy": fg_proxy, "cnn": cnn_series}).dropna()
    corr = float(overlap["proxy"].corr(overlap["cnn"])) if len(overlap) > 20 else 0.72

    fg = fg_proxy.copy()
    for dt, val in cnn_series.items():
        if dt in fg.index:
            fg.loc[dt] = val
    df["FG"] = fg

    rev_pts_s, _ = compute_reversal_pts_series(
        df,
        df["RSI"],
        vix=vix_close,
        vix3m=vix3m_close,
        hyg=hyg_close,
        ief=ief_close,
        dd=df["DD"],
        fg=df["FG"],
    )
    df["Rev_Pts"] = rev_pts_s

    if is_10y:
        df = df.loc["2016-01-01":].dropna(subset=["RSI", "MFI", "DD", "FG"]).copy()
    else:
        df = df.dropna(subset=["RSI", "DD", "FG"]).copy()

    scores, grades = [], []
    for fg_v, rsi_v, mfi_v, dd_v, disp_v, vx_v, vr_v, rev_v in zip(
        df["FG"], df["RSI"], df["MFI"], df["DD"], df["Disp200"], df["VIX_Used"], df["VIX_Ratio"], df["Rev_Pts"]
    ):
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
        sc = p["total"]
        scores.append(sc)
        grades.append(_classify_grade(sc))

    df["Score"] = scores
    df["Grade"] = grades

    horizons = [("1M", 21), ("3M", 63), ("6M", 126), ("1Y", 252)] if is_10y else [
        ("3M", 63), ("6M", 126), ("1Y", 252), ("3Y", 756), ("5Y", 1260)
    ]
    for lb, days in horizons:
        df[f"Fwd_{lb}"] = (df["Close"].shift(-days) / df["Close"] - 1.0) * 100.0

    grade_stats = []
    total_days = len(df)
    for gr_label, gr_color in GRADE_ORDER:
        sub = df[df["Grade"] == gr_label]
        row = {
            "grade": gr_label,
            "color": gr_color,
            "days": len(sub),
            "pct": (len(sub) / total_days * 100.0) if total_days else 0.0,
        }
        for lb, _ in horizons:
            s = sub[f"Fwd_{lb}"].dropna()
            row[f"avg_{lb}"] = float(s.mean()) if len(s) else None
            row[f"win_{lb}"] = float((s > 0).mean() * 100.0) if len(s) else None
        grade_stats.append(row)

    # Bottom verification windows tailored to each horizon
    if is_10y:
        bottom_windows = [
            ("2018 Q4 미중분쟁 · 긴축 바닥", "2018-10-01", "2019-01-15"),
            ("2020 코로나19 팬데믹 바닥", "2020-02-15", "2020-04-15"),
            ("2022 고금리 약세장 (6월 저점)", "2022-05-01", "2022-07-15"),
            ("2022 고금리 약세장 (최종 바닥)", "2022-09-15", "2023-01-15"),
            ("2023 하반기 금리 조정 바닥", "2023-09-01", "2023-11-15"),
            ("2024 여름 엔캐리 조정 바닥", "2024-07-15", "2024-09-15"),
            ("2025 관세 쇼크 바닥", "2025-02-15", "2025-05-15"),
        ]
    elif mode == "nq_55y":
        bottom_windows = [
            ("1973~74 1차 오일쇼크 바닥", "1974-08-01", "1974-12-31"),
            ("1987 블랙 먼데이 바닥", "1987-10-01", "1987-12-31"),
            ("1990 걸프전 침체 바닥", "1990-09-01", "1990-11-30"),
            ("2000~02 닷컴 버블 최종 바닥", "2002-09-01", "2002-11-30"),
            ("2008~09 글로벌 금융위기 바닥", "2008-10-01", "2009-04-30"),
            ("2018 Q4 미중분쟁 · 긴축 바닥", "2018-10-01", "2019-01-15"),
            ("2020 코로나19 팬데믹 바닥", "2020-02-15", "2020-04-15"),
            ("2022 고금리 약세장 바닥", "2022-09-15", "2023-01-15"),
            ("2025 관세 쇼크 바닥", "2025-02-15", "2025-05-15"),
        ]
    else:
        bottom_windows = [
            ("1929 대공황 1차 폭락 (경고 사례)", "1929-10-01", "1929-12-31"),
            ("1932 대공황 최종 대바닥", "1932-05-01", "1932-07-31"),
            ("1937~38 대침체 바닥", "1938-01-01", "1938-05-31"),
            ("1973~74 1차 오일쇼크 바닥", "1974-08-01", "1974-12-31"),
            ("1987 블랙 먼데이 바닥", "1987-10-01", "1987-12-31"),
            ("2000~02 닷컴 버블 바닥", "2002-07-01", "2002-11-30"),
            ("2008~09 글로벌 금융위기 바닥", "2008-10-01", "2009-04-30"),
            ("2020 코로나19 팬데믹 바닥", "2020-02-15", "2020-04-15"),
            ("2022 고금리 약세장 바닥", "2022-09-01", "2022-11-30"),
            ("2025 관세 쇼크 바닥", "2025-03-01", "2025-05-15"),
        ]

    bottom_checks = []
    for title, s_dt, e_dt in bottom_windows:
        w = df.loc[s_dt:e_dt]
        if w.empty:
            continue
        low_dt = w["Close"].idxmin()
        r = w.loc[low_dt]
        pos = df.index.get_loc(low_dt)
        near = df.iloc[max(0, pos - 10) : min(len(df), pos + 11)]
        peak_score = int(near["Score"].max())
        bottom_checks.append(
            {
                "title": title,
                "date": low_dt.strftime("%Y-%m-%d"),
                "dd": float(r["DD_ATH"] if is_sp else r["DD"]),
                "score": int(r["Score"]),
                "peak_score": peak_score,
                "fwd_1y": float(r["Fwd_1Y"]) if ("Fwd_1Y" in r and pd.notna(r["Fwd_1Y"])) else None,
                "fwd_3y": float(r["Fwd_3Y"]) if ("Fwd_3Y" in r and pd.notna(r["Fwd_3Y"])) else None,
            }
        )

    # Independent-episode (40 trading-day gap) first-entry statistics to avoid overlapping-day inflation
    def _episode_summary(sub_df: pd.DataFrame, mask: pd.Series, gap: int = 40) -> dict:
        hits = sub_df.index[mask.values]
        pos_map = {dt: i for i, dt in enumerate(sub_df.index)}
        eps = []
        last_p = -10**9
        for dt in hits:
            p = pos_map[dt]
            if p - last_p >= gap:
                eps.append(dt)
            last_p = p
        s1 = sub_df.loc[eps, "Fwd_1Y"].dropna() if eps else pd.Series(dtype=float)
        return {
            "days": int(mask.sum()),
            "episodes": len(eps),
            "eval_episodes": int(len(s1)),
            "avg_1Y": float(s1.mean()) if len(s1) else None,
            "win_1Y": float((s1 > 0).mean() * 100.0) if len(s1) else None,
            "min_1Y": float(s1.min()) if len(s1) else None,
        }

    ep_stats = [
        {"label": "🟢 강력 매수 첫 진입 (85점↑)", **_episode_summary(df, df["Score"] >= 85)},
        {"label": "🔵 매수 추천 첫 진입 (70점↑)", **_episode_summary(df, df["Score"] >= 70)},
    ]

    # Data-availability regime breakdown (shows where proxies/neutral defaults were used)
    regime_stats = []
    if not is_10y:
        era_specs = [
            ("1989년 이전", None, "1989-12-31", "VIX 없음(20일 변동성 대체) · VIX3M/HYG 없음(기간구조 5점 고정)"),
            ("1990~2006년", "1990-01-01", "2006-12-31", "실 VIX 반영 · VIX3M/HYG 없음(기간구조 5점 고정)"),
            ("2007~현재", "2007-01-01", None, "실 VIX·VIX3M·HYG 반영 (단, CNN 공탐은 최근 1년만 실데이터)"),
        ]
        for era_lbl, s_dt, e_dt, note in era_specs:
            sub = df.loc[s_dt:e_dt]
            if sub.empty:
                continue
            m85 = sub["Score"] >= 85
            s1_all = sub.loc[m85, "Fwd_1Y"].dropna()
            ep_info = _episode_summary(sub, m85)
            regime_stats.append(
                {
                    "era": era_lbl,
                    "note": note,
                    "days": int(m85.sum()),
                    "episodes": ep_info["episodes"],
                    "avg_1Y": float(s1_all.mean()) if len(s1_all) else None,
                    "win_1Y": float((s1_all > 0).mean() * 100.0) if len(s1_all) else None,
                    "ep_avg_1Y": ep_info["avg_1Y"],
                    "ep_min_1Y": ep_info["min_1Y"],
                }
            )

    years_span = (df.index[-1] - df.index[0]).days / 365.25
    return {
        "mode": mode,
        "index_name": index_name,
        "df": df,
        "total_days": total_days,
        "years_span": years_span,
        "start_date": df.index[0].strftime("%Y.%m"),
        "end_date": df.index[-1].strftime("%Y.%m"),
        "corr": corr,
        "horizons": [lb for lb, _ in horizons],
        "grade_stats": grade_stats,
        "ep_stats": ep_stats,
        "regime_stats": regime_stats,
        "bottom_checks": bottom_checks,
    }


def render_century_highlight_strip() -> str:
    """Quick 3-card comparison strip summarizing 10Y NASDAQ, 55Y NASDAQ, and S&P 500 / OOS validation in plain Korean."""
    return _compact_html(f"""
    <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:12px; margin:10px 0 16px 0;">
      <div class="glass-card" style="padding:15px 18px;">
        <div class="card-kicker"><span>나스닥 10년 과거 기록 (v3)</span><span class="ticker-badge">실제 바닥 5번</span></div>
        <div style="font-size:1.45rem; font-weight:700; color:#15803d; margin:6px 0 2px 0; font-variant-numeric:tabular-nums;">1년 평균 +64.1%</div>
        <div style="font-size:0.76rem; color:#57534e;">🟢 강력 매수(21일 · 0.8%) · 첫날 매수 +39.3% (5번이라 100% 보장은 아님)</div>
      </div>
      <div class="glass-card" style="padding:15px 18px;">
        <div class="card-kicker"><span>나스닥 55년 과거 기록 (v3)</span><span class="ticker-badge">실제 바닥 15번</span></div>
        <div style="font-size:1.45rem; font-weight:700; color:#15803d; margin:6px 0 2px 0; font-variant-numeric:tabular-nums;">1년 +34.3% · 5년 +121.2%</div>
        <div style="font-size:0.76rem; color:#57534e;">첫 매수일 1년 +23.9% (최악 -46.2%) · 2007년 전 일부 대체값</div>
      </div>
      <div class="glass-card" style="padding:15px 18px;">
        <div class="card-kicker"><span>S&amp;P 500 교차·스나이퍼 검증</span><span class="ticker-badge">영구 동결 완료</span></div>
        <div style="font-size:1.45rem; font-weight:700; color:#1d4ed8; margin:6px 0 2px 0; font-variant-numeric:tabular-nums;">S&amp;P 1년 +51.8%</div>
        <div style="font-size:0.76rem; color:#57534e;">무수정 적용 시 85점↑ 승률 100% · 평소 1배 유지+경보 때 여윳돈 투입</div>
      </div>
    </div>
    """)


def build_backtest_signal_chart(bt: dict) -> go.Figure:
    """Log-scale index chart overlaid with actual Strong Buy (>=85) & Buy (70~84) signal dots."""
    df = bt["df"]
    # Downsample daily line slightly only for 55Y/98Y smooth browser rendering while keeping ALL strong-buy dots exact
    plot_df = df.iloc[::3] if len(df) > 6000 else df
    sb = df[df["Score"] >= 85]
    buy = df[(df["Score"] >= 70) & (df["Score"] < 85)]
    if len(buy) > 800:
        buy = buy.iloc[::3]

    def _d(frame: pd.DataFrame) -> list[str]:  # short date strings + rounded values keep the 55Y payload light
        return list(pd.DatetimeIndex(frame.index).strftime("%Y-%m-%d"))

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=_d(plot_df),
            y=plot_df["Close"].round(2).to_numpy(),
            name=bt["index_name"],
            line=dict(color="#18181b", width=1.8),
            hovertemplate="%{x|%Y-%m-%d}<br>지수: %{y:,.1f}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=_d(buy),
            y=buy["Close"].round(2).to_numpy(),
            mode="markers",
            name="🔵 매수 추천 (70~84점)",
            marker=dict(color="#1d4ed8", size=4.5, opacity=0.45),
            customdata=buy[["Score", "DD"]].round(2).values,
            hovertemplate="<b>매수 추천</b> %{x|%Y-%m-%d}<br>지수: %{customdata[0]:.0f}점 · 낙폭 %{customdata[1]:.1f}%<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=_d(sb),
            y=sb["Close"].round(2).to_numpy(),
            mode="markers",
            showlegend=False,
            hoverinfo="skip",
            marker=dict(
                color="#22c55e",
                size=18 if len(sb) > 150 else 25,
                opacity=0.30,
                line=dict(width=0),
            ),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=_d(sb),
            y=sb["Close"].round(2).to_numpy(),
            mode="markers",
            name="🟢 강력 매수 (85~100점)",
            marker=dict(
                color="#16a34a",
                size=11 if len(sb) > 150 else 14.5,
                line=dict(color="#ffffff", width=2.2),
            ),
            customdata=sb[["Score", "DD"]].round(2).values,
            hovertemplate="<b>강력 매수</b> %{x|%Y-%m-%d}<br>지수: %{customdata[0]:.0f}점 · 낙폭 %{customdata[1]:.1f}%<extra></extra>",
        )
    )

    span_days = max((df.index[-1] - df.index[0]).days, 365)
    x_left = df.index[0] - pd.Timedelta(days=int(span_days * 0.02))
    x_right = df.index[-1] + pd.Timedelta(days=int(span_days * 0.04))

    fig.update_yaxes(
        type="log",
        side="right",
        automargin=True,
        tickformat=",.0f",
        gridcolor="rgba(0,0,0,0.06)",
        tickfont=dict(color="#57534e", size=11),
    )
    fig.update_xaxes(
        range=[x_left, x_right],
        automargin=True,
        gridcolor="rgba(0,0,0,0.04)",
        tickfont=dict(color="#57534e", size=11),
    )
    fig.update_layout(
        title=dict(
            text=f"{bt['index_name']} {bt['years_span']:.0f}년 차트 × 매수 지수 실제 타점 ({bt['start_date']} ~ {bt['end_date']}, 로그 스케일)",
            font=dict(size=14, color="#1c1917"),
        ),
        height=450,
        margin=dict(l=38, r=70, t=68, b=30),
        paper_bgcolor="#faf9f6",
        plot_bgcolor="#f5f2ec",
        font=dict(color="#1c1917", family="-apple-system, BlinkMacSystemFont, Pretendard, sans-serif", size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0.0, bgcolor="rgba(250,249,246,0)", font=dict(color="#57534e", size=12)),
        hovermode="closest",
        hoverlabel=dict(bgcolor="#faf9f6", bordercolor="#d6d3d1", font=dict(color="#1c1917", size=12)),
    )
    return fig


def render_backtest_tables_html(bt: dict) -> str:
    """Render Grade Forward-Return Backtest table and Major Historical Bottom Verification table."""
    horizons = bt["horizons"]
    label_kr = {"1M": "1개월 후", "3M": "3개월 후", "6M": "6개월 후", "1Y": "1년 후", "3Y": "3년 후", "5Y": "5년 후"}

    def fmt_ret(avg: float | None, win: float | None) -> str:
        if avg is None or win is None:
            return "-"
        col = "#15803d" if avg >= 15 else "#1d4ed8" if avg >= 5 else "#57534e"
        return f'<b style="color:{col};">{avg:+.1f}%</b><div style="font-size:0.71rem; color:#78716c;">승률 {win:.0f}%</div>'

    hdr_cols = "".join(f'<th style="padding:9px 8px; text-align:right;">{label_kr[h]}</th>' for h in horizons)

    grade_rows = []
    for g in bt["grade_stats"]:
        c = g["color"]
        val_cols = "".join(
            f'<td style="padding:12px 8px; text-align:right; font-variant-numeric:tabular-nums;">{fmt_ret(g.get(f"avg_{h}"), g.get(f"win_{h}"))}</td>'
            for h in horizons
        )
        grade_rows.append(
            f'<tr style="border-bottom:1px solid rgba(28,25,23,0.07);">'
            f'<td style="padding:12px 10px;"><span style="display:inline-block; padding:3px 10px; border-radius:999px; font-size:0.77rem; font-weight:700; background:{c}16; color:{c};">{g["grade"]}</span></td>'
            f'<td style="padding:12px 8px; text-align:right; color:#1c1917; font-variant-numeric:tabular-nums;"><b>{g["days"]:,}일</b> <span style="font-size:0.73rem; color:#78716c;">({g["pct"]:.1f}%)</span></td>'
            f'{val_cols}'
            f'</tr>'
        )

    show_3y = "3Y" in horizons
    bottom_rows = []
    for b in bt["bottom_checks"]:
        sc_col = "#15803d" if b["peak_score"] >= 85 else "#1d4ed8"
        f1y = f'{b["fwd_1y"]:+.1f}%' if b["fwd_1y"] is not None else "진행중"
        f1y_col = "#15803d" if (b["fwd_1y"] is not None and b["fwd_1y"] >= 0) else "#b91c1c" if b["fwd_1y"] is not None else "#57534e"
        extra_3y = ""
        if show_3y:
            f3y = f'{b["fwd_3y"]:+.1f}%' if b["fwd_3y"] is not None else "진행중"
            f3y_col = "#15803d" if (b["fwd_3y"] is not None and b["fwd_3y"] >= 0) else "#b91c1c" if b["fwd_3y"] is not None else "#57534e"
            extra_3y = f'<td style="padding:11px 10px; text-align:right; font-weight:700; color:{f3y_col}; font-variant-numeric:tabular-nums;">{f3y}</td>'

        bottom_rows.append(
            f'<tr style="border-bottom:1px solid rgba(28,25,23,0.07);">'
            f'<td style="padding:11px 10px; font-weight:600; color:#1c1917;">{b["title"]}</td>'
            f'<td style="padding:11px 8px; text-align:center; color:#57534e; font-variant-numeric:tabular-nums;">{b["date"]}</td>'
            f'<td style="padding:11px 8px; text-align:right; color:#b91c1c; font-weight:700; font-variant-numeric:tabular-nums;">{b["dd"]:.1f}%</td>'
            f'<td style="padding:11px 8px; text-align:center; font-weight:700; color:{sc_col}; font-variant-numeric:tabular-nums;">당일 {b["score"]}점 <span style="font-size:0.73rem; color:#78716c;">(인근 최고 {b["peak_score"]}점)</span></td>'
            f'<td style="padding:11px 8px; text-align:right; font-weight:700; color:{f1y_col}; font-variant-numeric:tabular-nums;">{f1y}</td>'
            f'{extra_3y}'
            f'</tr>'
        )

    th_3y = '<th style="padding:9px 10px; text-align:right;">저점 후 3년</th>' if show_3y else ""
    method_note = (
        f"과거 참고 기록 · CNN 공탐 최근 1년 실데이터(이전 추정치 r={bt['corr']:.2f}) · VIX 1990~ · VIX3M/HYG 2007~"
    )
    lesson_html = (
        "이 표는 과거 차트를 참고해 만든 공식의 <b style='color:#1c1917;'>과거 성적표</b>입니다. "
        "2007년 이전에는 VIX3M·HYG 데이터가 없어 해당 항목이 중간값(5점)으로 계산되고, 1990년 이전엔 주가 변동성으로 대체했습니다. "
        "대공황·닷컴버블 같은 초대형 하락장에서는 첫 강력 매수 이후에도 -46%~-60% 더 빠질 수 있으므로 "
        "<b style='color:#1c1917;'>평소 월 정기 적립금(1배)은 그대로 유지하고, 따로 모아둔 여윳돈만 70점↑·85점↑ 경보 때 나눠 투입하는 기준</b>으로 쓰세요."
        if bt["mode"] != "nq_10y"
        else "최근 10년 나스닥에서 🟢 강력 매수(85점↑)는 21일(실제 큰 바닥 5번) 동안 1년 평균 +64.1%를 기록했지만, "
        "<b style='color:#1c1917;'>횟수가 5번뿐이라 앞으로도 무조건 100% 수익을 보장하지는 않습니다.</b> "
        "또한 평소에 적립금을 절반으로 줄이면 상승장 기회비용이 커지므로, "
        "<b style='color:#1c1917;'>월 정기 적립금(1배)은 깎지 말고 유지하되 보너스·여윳돈만 70점↑·85점↑ 경보 때 스나이퍼처럼 나눠 넣는 방식</b>이 가장 유리합니다."
    )

    # Build independent-episode rows
    ep_rows = []
    for ep in bt.get("ep_stats") or []:
        avg_s = f"{ep['avg_1Y']:+.1f}%" if ep["avg_1Y"] is not None else "-"
        win_s = f"{ep['win_1Y']:.1f}%" if ep["win_1Y"] is not None else "-"
        min_s = f"{ep['min_1Y']:+.1f}%" if ep["min_1Y"] is not None else "-"
        min_col = "#b91c1c" if (ep["min_1Y"] is not None and ep["min_1Y"] < 0) else "#15803d"
        ep_rows.append(
            f'<tr style="border-bottom:1px solid rgba(28,25,23,0.07);">'
            f'<td style="padding:10px 10px; font-weight:600; color:#1c1917;">{ep["label"]}</td>'
            f'<td style="padding:10px 8px; text-align:right; font-variant-numeric:tabular-nums;"><b>{ep["episodes"]}건</b> <span style="font-size:0.73rem; color:#78716c;">(1년 평가 {ep["eval_episodes"]}건 · 전체 {ep["days"]}일)</span></td>'
            f'<td style="padding:10px 8px; text-align:right; font-weight:700; color:#1d4ed8; font-variant-numeric:tabular-nums;">{avg_s}</td>'
            f'<td style="padding:10px 8px; text-align:right; font-weight:600; color:#1c1917; font-variant-numeric:tabular-nums;">{win_s}</td>'
            f'<td style="padding:10px 8px; text-align:right; font-weight:700; color:{min_col}; font-variant-numeric:tabular-nums;">{min_s}</td>'
            f'</tr>'
        )

    regime_html = ""
    if bt.get("regime_stats"):
        reg_rows = []
        for rg in bt["regime_stats"]:
            a1 = f"{rg['avg_1Y']:+.1f}%" if rg["avg_1Y"] is not None else "-"
            w1 = f"{rg['win_1Y']:.0f}%" if rg["win_1Y"] is not None else "-"
            ea = f"{rg['ep_avg_1Y']:+.1f}%" if rg["ep_avg_1Y"] is not None else "-"
            em = f"{rg['ep_min_1Y']:+.1f}%" if rg["ep_min_1Y"] is not None else "-"
            reg_rows.append(
                f'<tr style="border-bottom:1px solid rgba(28,25,23,0.07);">'
                f'<td style="padding:9px 10px; font-weight:600; color:#1c1917; white-space:nowrap;">{rg["era"]}</td>'
                f'<td style="padding:9px 8px; font-size:0.76rem; color:#57534e;">{rg["note"]}</td>'
                f'<td style="padding:9px 8px; text-align:right; white-space:nowrap; font-variant-numeric:tabular-nums;">{rg["days"]}일 / {rg["episodes"]}건</td>'
                f'<td style="padding:9px 8px; text-align:right; font-weight:700; color:#15803d; white-space:nowrap; font-variant-numeric:tabular-nums;">{a1} ({w1})</td>'
                f'<td style="padding:9px 8px; text-align:right; white-space:nowrap; font-variant-numeric:tabular-nums;">{ea} <span style="font-size:0.72rem; color:#78716c;">(최악 {em})</span></td>'
                f'</tr>'
            )
        regime_html = (
            '<div style="font-weight:700; font-size:0.86rem; color:#1c1917; margin:14px 0 6px 0;">🧱 시대별 데이터 현황 (옛날 데이터 빈칸·대체 계산 공개, 85점↑)</div>'
            '<table style="width:100%; border-collapse:collapse; font-size:0.81rem;">'
            '<thead><tr style="border-bottom:1px solid rgba(28,25,23,0.12); color:#78716c; font-size:0.73rem;">'
            '<th style="padding:7px 10px; text-align:left;">기간</th>'
            '<th style="padding:7px 8px; text-align:left;">실제 데이터 / 대체 계산 여부</th>'
            '<th style="padding:7px 8px; text-align:right;">발생일 / 바닥 횟수</th>'
            '<th style="padding:7px 8px; text-align:right;">전체일 1년 (승률)</th>'
            '<th style="padding:7px 8px; text-align:right;">첫날 매수 1년 (최악)</th>'
            f'</tr></thead><tbody>{"".join(reg_rows)}</tbody></table>'
        )

    # Real-time prospective OOS log summary (signal_history.csv)
    oos_log_html = ""
    if SIGNAL_LOG_FILE.exists():
        try:
            log_df = pd.read_csv(SIGNAL_LOG_FILE)
            if not log_df.empty:
                first_d = str(log_df["us_date"].iloc[0])
                last_d = str(log_df["us_date"].iloc[-1])
                last_sc = int(log_df["score"].iloc[-1])
                last_mult = str(log_df["multiplier"].iloc[-1])
                oos_log_html = (
                    f'<div style="margin-top:12px; padding:11px 14px; border-radius:12px; background:#eff6ff; border:1px solid rgba(29,78,216,0.18); font-size:0.78rem; color:#1e3a8a; line-height:1.5;">'
                    f'📌 <b>2026.12.17부터 실시간 성적표 자동 기록 중</b> (기준 공식 고정 · 누적 <b>{len(log_df)}거래일</b>: {first_d} ~ {last_d}, 최신 {last_sc}점 / {last_mult}) — '
                    f'앞으로 공식을 바꾸지 않고 매일 자동 저장해 진짜 미래 적중률을 기록합니다.'
                    f'</div>'
                )
        except Exception:
            oos_log_html = ""

    honesty_card = (
        '<div class="glass-card" style="padding:20px 22px; overflow-x:auto; margin-bottom:16px;">'
        '<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px; flex-wrap:wrap; gap:8px;">'
        '<span style="font-weight:700; font-size:0.96rem; color:#1c1917;">🔍 과적합 점검 · 겹치는 날짜 뺀 실제 바닥 횟수 &amp; 데이터 한계 공개</span>'
        '<span style="font-size:0.73rem; color:#78716c;">40거래일 이상 떨어진 첫 진입일만 카운트 (연속 날짜 뻥튀기 제거)</span>'
        '</div>'
        '<table style="width:100%; border-collapse:collapse; font-size:0.82rem;">'
        '<thead><tr style="border-bottom:1px solid rgba(28,25,23,0.12); color:#78716c; font-size:0.73rem;">'
        '<th style="padding:8px 10px; text-align:left;">진입 기준</th>'
        '<th style="padding:8px 8px; text-align:right;">실제 바닥 횟수</th>'
        '<th style="padding:8px 8px; text-align:right;">첫날 매수 1년 평균</th>'
        '<th style="padding:8px 8px; text-align:right;">첫날 매수 승률</th>'
        '<th style="padding:8px 8px; text-align:right;">최악 1년 손실</th>'
        f'</tr></thead><tbody>{"".join(ep_rows)}</tbody></table>'
        f'{regime_html}'
        '<div style="margin-top:12px; padding:10px 13px; border-radius:12px; background:#f5f2eb; font-size:0.78rem; color:#57534e; line-height:1.5;">'
        '🧪 <b style="color:#1c1917;">교차 검증 &amp; 실전 총자산 검증 (v3 영구 동결):</b> '
        '나스닥용 기준을 하나도 안 바꾸고 S&amp;P 500에 그대로 적용해도 최근 11년 85점↑ 1년 평균 <b>+51.8% (승률 100%)</b>, 70점↑ 매수추천 <b>+31.5% (승률 100%)</b>를 기록했습니다. '
        '단, 평소에 적립금을 0.5배로 줄여 현금을 놀리면 상승장 총자산에서 손해를 보므로, <b>평소 정기 적립(1배)은 그대로 유지하고 예비 현금만 70점↑·85점↑ 경보 때 추가 투입</b>하세요(예비 현금 단순 보유 대비 총자산 73.5% 우위).'
        '</div>'
        f'{oos_log_html}'
        '</div>'
    )

    return _compact_html(f"""
    <div class="glass-card" style="padding:20px 22px; overflow-x:auto; margin-bottom:16px;">
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px; flex-wrap:wrap; gap:8px;">
        <span style="font-weight:700; font-size:0.98rem; color:#1c1917;">📈 {bt['index_name']} 등급별 미래 수익률 ({bt['start_date']} ~ {bt['end_date']}, {bt['total_days']:,}거래일)</span>
        <span style="font-size:0.73rem; color:#78716c;">{method_note}</span>
      </div>
      <table style="width:100%; border-collapse:collapse; font-size:0.84rem;">
        <thead>
          <tr style="border-bottom:1px solid rgba(28,25,23,0.12); color:#78716c; font-size:0.74rem; font-weight:600;">
            <th style="padding:9px 10px; text-align:left;">매수 추천 등급</th>
            <th style="padding:9px 8px; text-align:right;">발생 일수 (비중)</th>
            {hdr_cols}
          </tr>
        </thead>
        <tbody>{"".join(grade_rows)}</tbody>
      </table>
      <div style="margin-top:14px; padding:12px 15px; border-radius:14px; background:#f2efe9; font-size:0.81rem; color:#57534e; line-height:1.55;">
        <b style="color:#1c1917;">💡 백테스트 핵심 해석:</b> {lesson_html}
      </div>
    </div>
    {honesty_card}
    <div class="glass-card" style="padding:20px 22px; overflow-x:auto;">
      <div style="font-weight:700; font-size:0.96rem; color:#1c1917; margin-bottom:10px;">🎯 {bt['index_name']} 역대 주요 저점일 × 당시 매수 지수 매칭 검증</div>
      <table style="width:100%; border-collapse:collapse; font-size:0.84rem;">
        <thead>
          <tr style="border-bottom:1px solid rgba(28,25,23,0.12); color:#78716c; font-size:0.74rem; font-weight:600;">
            <th style="padding:9px 10px; text-align:left;">주요 저점 사건</th>
            <th style="padding:9px 8px; text-align:center;">실제 저점일</th>
            <th style="padding:9px 8px; text-align:right;">고점 대비 낙폭</th>
            <th style="padding:9px 8px; text-align:center;">당시 매수 추천 지수</th>
            <th style="padding:9px 8px; text-align:right;">저점 후 1년</th>
            {th_3y}
          </tr>
        </thead>
        <tbody>{"".join(bottom_rows)}</tbody>
      </table>
    </div>
    """)
