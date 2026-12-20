"""US & Korea Central Bank Policy Rate Trend + Live Official FOMC Dot Plot (SEP)."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import io
import re
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st
import yfinance as yf

from ui_components import _compact_html

POLICY_REV = "r8_nyfed_quarterly"

NYFED_EFFR_URL = "https://markets.newyorkfed.org/api/rates/unsecured/effr/search.json"
FRED_UPPER_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DFEDTARU&cosd=2008-12-16"
FRED_LOWER_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DFEDTARL&cosd=2008-12-16"
BOK_BASE_RATE_URL = "https://www.bok.or.kr/portal/singl/baseRate/list.do?dataSe=At&menuNo=200643"
FED_CALENDAR_URL = "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"
HTTP_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    )
}


def _fetch_fed_target_range() -> tuple[pd.Series, pd.Series]:
    """Daily FOMC target range (upper, lower) since 2008-12-16.

    NY Fed EFFR API first (official, includes targetRateFrom/To); FRED now answers bot/cloud traffic with
    'Access Denied', so it is only a fallback.
    """
    try:
        resp = requests.get(
            NYFED_EFFR_URL,
            params={"startDate": "2008-12-16", "endDate": pd.Timestamp.today().strftime("%Y-%m-%d")},
            timeout=15,
        )
        resp.raise_for_status()
        df = pd.DataFrame(resp.json().get("refRates", []))
        df["effectiveDate"] = pd.to_datetime(df["effectiveDate"], errors="coerce")
        df = df.dropna(subset=["effectiveDate", "targetRateFrom", "targetRateTo"]).set_index("effectiveDate").sort_index()
        df = df[~df.index.duplicated(keep="last")]
        if df.empty:
            raise ValueError("NY Fed target range empty")
        return df["targetRateTo"].astype(float), df["targetRateFrom"].astype(float)
    except Exception:
        return _fetch_fred_series(FRED_UPPER_URL), _fetch_fred_series(FRED_LOWER_URL)


def _fetch_fred_series(url: str) -> pd.Series:
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    df = pd.read_csv(io.StringIO(resp.text))
    df.columns = ["date", "val"]
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["val"] = pd.to_numeric(df["val"], errors="coerce")
    df = df.dropna().set_index("date").sort_index()
    return df["val"]


def _fetch_kr_changes() -> pd.DataFrame:
    resp = requests.get(BOK_BASE_RATE_URL, headers=HTTP_HEADERS, timeout=12)
    resp.raise_for_status()
    tables = pd.read_html(io.StringIO(resp.text))
    if not tables:
        return pd.DataFrame(columns=["date", "rate"])
    raw = tables[0]
    rows = []
    for _, r in raw.iterrows():
        yr_str = str(r.iloc[0]).strip()
        md_str = str(r.iloc[1]).strip()
        rate_val = pd.to_numeric(r.iloc[2], errors="coerce")
        m = re.search(r"(\d{1,2})\s*월\s*(\d{1,2})\s*일", md_str)
        if not yr_str.isdigit() or not m or pd.isna(rate_val):
            continue
        dt = pd.Timestamp(year=int(yr_str), month=int(m.group(1)), day=int(m.group(2)))
        rows.append({"date": dt, "rate": float(rate_val)})
    return pd.DataFrame(rows).sort_values("date").reset_index(drop=True)


def _fetch_latest_fomc_sep() -> dict:
    cal = requests.get(FED_CALENDAR_URL, headers=HTTP_HEADERS, timeout=12)
    cal.raise_for_status()
    links = sorted(set(re.findall(r"fomcprojtabl(\d{8})\.htm", cal.text)))
    if not links:
        raise ValueError("No FOMC SEP links found")

    latest_ymd = links[-1]
    sep_url = f"https://www.federalreserve.gov/monetarypolicy/fomcprojtabl{latest_ymd}.htm"
    sep = requests.get(sep_url, headers=HTTP_HEADERS, timeout=12)
    sep.raise_for_status()
    tables = pd.read_html(io.StringIO(sep.text))

    # 1) Find individual Dot Plot table (column 0 mentions Midpoint of target range)
    dot_df = None
    for tbl in tables:
        c0 = str(tbl.columns[0]) if len(tbl.columns) > 0 else ""
        if "midpoint of target range" in c0.lower():
            dot_df = tbl.copy()
            break
    if dot_df is None or dot_df.empty:
        raise ValueError("Dot plot table not found in SEP page")

    # Clean rate column + horizon columns
    rate_col = dot_df.columns[0]
    horizon_cols = [str(c) for c in dot_df.columns[1:]]
    dot_df[rate_col] = pd.to_numeric(dot_df[rate_col], errors="coerce")
    dot_df = dot_df.dropna(subset=[rate_col]).reset_index(drop=True)

    dots = []
    medians = {}
    for col in horizon_cols:
        col_vals = []
        for _, row in dot_df.iterrows():
            r_val = float(row[rate_col])
            cnt = pd.to_numeric(row[col], errors="coerce")
            if pd.notna(cnt) and int(round(cnt)) > 0:
                n_dots = int(round(cnt))
                dots.append({"horizon": col, "rate": r_val, "count": n_dots})
                col_vals.extend([r_val] * n_dots)
        if col_vals:
            col_vals.sort()
            mid_idx = len(col_vals) // 2
            if len(col_vals) % 2 == 1:
                med = col_vals[mid_idx]
            else:
                med = (col_vals[mid_idx - 1] + col_vals[mid_idx]) / 2.0
            medians[col] = med

    # Also read Table 0 reported medians (rounded to 0.1%) if available
    reported_medians = {}
    if tables:
        t0 = tables[0]
        if isinstance(t0.columns, pd.MultiIndex):
            var_col = t0.columns[0]
            fed_mask = t0[var_col].astype(str).str.contains("Federal funds rate", case=False, na=False)
            if fed_mask.any():
                fed_row = t0.loc[fed_mask].iloc[0]
                for lvl0, lvl1 in t0.columns:
                    if str(lvl0).startswith("Median"):
                        v = pd.to_numeric(fed_row[(lvl0, lvl1)], errors="coerce")
                        if pd.notna(v):
                            reported_medians[str(lvl1)] = float(v)

    sep_dt = datetime.strptime(latest_ymd, "%Y%m%d").strftime("%Y.%m.%d")
    return {
        "sep_date": sep_dt,
        "sep_url": sep_url,
        "horizons": horizon_cols,
        "dots": dots,
        "medians": medians,
        "reported_medians": reported_medians or medians,
    }


def _fetch_quarterly_futures() -> list[dict]:
    """Fetch quarterly (Mar/Jun/Sep/Dec) CME Fed Funds (ZQ) & SOFR (SR3) implied rate curve."""
    now = datetime.now()
    cur_q = (now.month - 1) // 3 + 1
    q_code = {1: ("H", "03"), 2: ("M", "06"), 3: ("U", "09"), 4: ("Z", "12")}

    quarters: list[dict] = []
    yr, q = now.year, cur_q
    for idx in range(16):
        m_code, m_num = q_code[q]
        yy = str(yr)[-2:]
        quarters.append(
            {
                "q_key": f"{yr} Q{q}",
                "year": yr,
                "q": q,
                "label": f"{yy}.{m_num}",
                "zq_sym": f"ZQ{m_code}{yy}.CBT" if idx < 5 else None,
                "sr_sym": f"SR3{m_code}{yy}.CME",
            }
        )
        q += 1
        if q > 4:
            q = 1
            yr += 1

    syms = [x["zq_sym"] for x in quarters if x["zq_sym"]] + [x["sr_sym"] for x in quarters]
    # 1-month window: thin far-dated contracts may not trade every day; retry any symbol that came back empty once
    raw = yf.download(syms, period="1mo", interval="1d", progress=False, threads=True)
    closes = raw["Close"] if isinstance(raw.columns, pd.MultiIndex) else pd.DataFrame()
    missing = [s for s in syms if s not in closes.columns or closes[s].dropna().empty]
    if missing:
        try:
            retry = yf.download(missing, period="1mo", interval="1d", progress=False, threads=True)
            r_close = retry["Close"] if isinstance(retry.columns, pd.MultiIndex) else (
                retry[["Close"]].rename(columns={"Close": missing[0]}) if len(missing) == 1 and "Close" in retry else pd.DataFrame()
            )
            for s in r_close.columns:
                if not r_close[s].dropna().empty:
                    closes[s] = r_close[s]
        except Exception:
            pass
    if closes.empty:
        return []

    def _last_px(sym: str | None) -> float | None:
        if not sym or sym not in closes.columns:
            return None
        s = closes[sym].dropna()
        return float(s.iloc[-1]) if not s.empty else None

    # Estimate SR3 vs ZQ basis spread across overlapping quarters (usually ~0.04~0.10%p)
    diffs = []
    for qt in quarters:
        z_px = _last_px(qt["zq_sym"])
        s_px = _last_px(qt["sr_sym"])
        if z_px is not None and s_px is not None:
            diffs.append((100.0 - s_px) - (100.0 - z_px))
    basis = diffs[-1] if diffs else 0.05

    curve: list[dict] = []
    for qt in quarters:
        z_px = _last_px(qt["zq_sym"])
        s_px = _last_px(qt["sr_sym"])
        if z_px is not None:
            rate = 100.0 - z_px
            src = "CME 연방기금선물(ZQ)"
        elif s_px is not None:
            rate = (100.0 - s_px) - basis
            src = "CME SOFR선물 연동(SR3)"
        else:
            continue
        curve.append(
            {
                "q_key": qt["q_key"],
                "year": qt["year"],
                "q": qt["q"],
                "label": qt["label"],
                "implied_rate": rate,
                "source": src,
            }
        )
    return curve


@st.cache_data(ttl=3600, show_spinner=False)
def load_policy_rates_and_dotplot(policy_v: str = POLICY_REV) -> dict:
    """Load US Fed target range, BOK base rate, FOMC Dot Plot, and quarterly CME futures curve in parallel."""
    _ = policy_v
    us_upper = pd.Series(dtype=float)
    us_lower = pd.Series(dtype=float)
    kr_changes = pd.DataFrame(columns=["date", "rate"])
    dotplot = None
    futures_curve: list[dict] = []
    errors = []

    with ThreadPoolExecutor(max_workers=4) as pool:
        f_us = pool.submit(_fetch_fed_target_range)
        f_kr = pool.submit(_fetch_kr_changes)
        f_dot = pool.submit(_fetch_latest_fomc_sep)
        f_fut = pool.submit(_fetch_quarterly_futures)

        try:
            us_upper, us_lower = f_us.result()
        except Exception as exc:
            errors.append(f"미국 금리: {exc}")

        try:
            kr_changes = f_kr.result()
        except Exception as exc:
            errors.append(f"한국 금리: {exc}")

        try:
            dotplot = f_dot.result()
        except Exception as exc:
            errors.append(f"FOMC 점도표: {exc}")

        try:
            futures_curve = f_fut.result()
        except Exception as exc:
            errors.append(f"CME 선물 커브: {exc}")

    # Align daily series from 2008-12-16 (or min available) through today
    today = pd.Timestamp.today().normalize()
    end_dt = max(today, us_upper.index.max() if not us_upper.empty else today)
    start_dt = pd.Timestamp("2008-12-16")
    daily_idx = pd.date_range(start_dt, end_dt, freq="D")

    us_up_d = us_upper.reindex(daily_idx).ffill() if not us_upper.empty else pd.Series(index=daily_idx, dtype=float)
    us_lo_d = us_lower.reindex(daily_idx).ffill() if not us_lower.empty else pd.Series(index=daily_idx, dtype=float)

    if not kr_changes.empty:
        kr_s = kr_changes.set_index("date")["rate"]
        # Extend backward to start_dt by including changes prior to start_dt before reindexing
        full_idx = kr_s.index.union(daily_idx).sort_values()
        kr_d = kr_s.reindex(full_idx).ffill().reindex(daily_idx)
    else:
        kr_d = pd.Series(index=daily_idx, dtype=float)

    daily_df = pd.DataFrame(
        {"US_Upper": us_up_d, "US_Lower": us_lo_d, "KR_Rate": kr_d},
        index=daily_idx,
    )
    daily_df["US_Mid"] = (daily_df["US_Upper"] + daily_df["US_Lower"]) / 2.0
    daily_df["Spread_KR_US"] = daily_df["KR_Rate"] - daily_df["US_Upper"]

    latest_us_up = float(us_upper.iloc[-1]) if not us_upper.empty else None
    latest_us_lo = float(us_lower.iloc[-1]) if not us_lower.empty else None
    latest_us_dt = us_upper.index[-1].strftime("%Y.%m.%d") if not us_upper.empty else "-"

    latest_kr = float(kr_changes["rate"].iloc[-1]) if not kr_changes.empty else None
    latest_kr_dt = kr_changes["date"].iloc[-1].strftime("%Y.%m.%d") if not kr_changes.empty else "-"

    spread_kr_us = (latest_kr - latest_us_up) if (latest_kr is not None and latest_us_up is not None) else None

    return {
        "daily_df": daily_df,
        "kr_changes": kr_changes,
        "latest_us_upper": latest_us_up,
        "latest_us_lower": latest_us_lo,
        "latest_us_date": latest_us_dt,
        "latest_kr_rate": latest_kr,
        "latest_kr_date": latest_kr_dt,
        "spread_kr_us": spread_kr_us,
        "dotplot": dotplot,
        "futures_curve": futures_curve,
        "errors": errors,
    }


def render_policy_rates_summary_html(pr: dict) -> str:
    """Render 4-column summary KPI strip for US Rate, KR Rate, Spread, and Quarterly Market vs Dot Plot."""
    us_up = pr.get("latest_us_upper")
    us_lo = pr.get("latest_us_lower")
    kr_r = pr.get("latest_kr_rate")
    sp = pr.get("spread_kr_us")
    dp = pr.get("dotplot") or {}
    fut = pr.get("futures_curve") or []

    us_str = f"{us_lo:.2f}~{us_up:.2f}%" if (us_lo is not None and us_up is not None) else "N/A"
    kr_str = f"{kr_r:.2f}%" if kr_r is not None else "N/A"
    sp_str = f"{sp:+.2f}%p" if sp is not None else "N/A"
    sp_col = "#dc2626" if (sp is not None and sp < 0) else "#15803d"
    sp_desc = f"한국이 미국 상단보다 {abs(sp):.2f}%p {'낮음 (역전)' if sp < 0 else '높음'}" if sp is not None else "-"

    rep_med = dp.get("reported_medians") or {}
    path_parts = []
    for k, v in rep_med.items():
        lbl = "장기" if "longer" in k.lower() else f"'{k[-2:]}"
        path_parts.append(f"{lbl} {v:.1f}%")
    path_str = " → ".join(path_parts) if path_parts else "데이터 불러오는 중"
    sep_dt = dp.get("sep_date", "-")

    fut_sub = "FOMC 위원 연말 목표금리 중간값"
    if fut:
        peak_pt = max(fut, key=lambda x: x["implied_rate"])
        fut_sub = f"CME 선물 예상 피크 {peak_pt['label']} {peak_pt['implied_rate']:.2f}%"

    return _compact_html(f"""
    <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(210px, 1fr)); gap:12px; margin:8px 0 14px 0;">
      <div class="glass-card" style="padding:14px 18px;">
        <div class="card-kicker"><span>🇺🇸 미국 기준금리 (Fed)</span><span class="ticker-badge">DFEDTARU</span></div>
        <div style="font-size:1.45rem; font-weight:700; color:#1d4ed8; margin:6px 0 2px 0; font-variant-numeric:tabular-nums;">{us_str}</div>
        <div style="font-size:0.75rem; color:#57534e;">기준일 {pr.get('latest_us_date', '-')} · 상단 {f'{us_up:.2f}%' if us_up is not None else '-'}</div>
      </div>
      <div class="glass-card" style="padding:14px 18px;">
        <div class="card-kicker"><span>🇰🇷 한국 기준금리 (한은)</span><span class="ticker-badge">BOK</span></div>
        <div style="font-size:1.45rem; font-weight:700; color:#dc2626; margin:6px 0 2px 0; font-variant-numeric:tabular-nums;">{kr_str}</div>
        <div style="font-size:0.75rem; color:#57534e;">최근 결정일 {pr.get('latest_kr_date', '-')} 금통위</div>
      </div>
      <div class="glass-card" style="padding:14px 18px;">
        <div class="card-kicker"><span>⚖️ 한·미 기준금리 격차</span><span class="ticker-badge">상단 기준</span></div>
        <div style="font-size:1.45rem; font-weight:700; color:{sp_col}; margin:6px 0 2px 0; font-variant-numeric:tabular-nums;">{sp_str}</div>
        <div style="font-size:0.75rem; color:#57534e;">{sp_desc}</div>
      </div>
      <div class="glass-card" style="padding:14px 18px;">
        <div class="card-kicker"><span>🎯 연준 점도표 · 시장선물</span><span class="ticker-badge">{sep_dt} SEP</span></div>
        <div style="font-size:0.95rem; font-weight:700; color:#1c1917; margin:8px 0 4px 0; line-height:1.35; font-variant-numeric:tabular-nums;">{path_str}</div>
        <div style="font-size:0.74rem; color:#0f766e; font-weight:600;">{fut_sub}</div>
      </div>
    </div>
    """)


def _thin_step_rows(df: pd.DataFrame) -> pd.DataFrame:
    """A step ("hv") line only needs rate-change days; month starts are kept so hover stays within ~2 weeks."""
    cols = [c for c in ("US_Upper", "US_Lower", "KR_Rate", "Spread_KR_US") if c in df.columns]
    if len(df) < 3 or not cols:
        return df
    vals = df[cols].round(4).fillna(-999.0)
    changed = vals.ne(vals.shift()).any(axis=1).to_numpy()
    per = df.index.to_period("M")
    keep = changed | np.r_[True, per[1:] != per[:-1]]
    keep[-1] = True
    return df[keep]


def build_us_kr_rate_trend_chart(pr: dict, span_label: str = "최근 8년 (2018~)") -> go.Figure:
    """Build step-line comparison chart for US Fed Upper/Lower Target vs BOK Base Rate."""
    df = pr["daily_df"]
    if "최근 5년" in span_label:
        cutoff = df.index.max() - pd.DateOffset(years=5)
        sub = df.loc[cutoff:]
    elif "전체" in span_label:
        sub = df
    else:
        sub = df.loc["2018-01-01":]
    sub = _thin_step_rows(sub)

    fig = go.Figure()
    if sub["US_Lower"].notna().any() and sub["US_Upper"].notna().any():
        fig.add_trace(
            go.Scatter(
                x=sub.index,
                y=sub["US_Lower"],
                mode="lines",
                line=dict(color="rgba(29,78,216,0.20)", width=0.8, shape="hv"),
                showlegend=False,
                hoverinfo="skip",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=sub.index,
                y=sub["US_Upper"],
                mode="lines",
                name="🇺🇸 미국 기준금리 (상단)",
                line=dict(color="#1d4ed8", width=2.6, shape="hv"),
                fill="tonexty",
                fillcolor="rgba(29, 78, 216, 0.12)",
                customdata=sub[["US_Lower", "Spread_KR_US"]].values,
                hovertemplate=(
                    "🇺🇸 미국: %{customdata[0]:.2f}~%{y:.2f}%<br>"
                    "한·미 격차: %{customdata[1]:+.2f}%p<extra></extra>"
                ),
            )
        )

    if sub["KR_Rate"].notna().any():
        fig.add_trace(
            go.Scatter(
                x=sub.index,
                y=sub["KR_Rate"],
                mode="lines",
                name="🇰🇷 한국 기준금리 (한은)",
                line=dict(color="#dc2626", width=2.5, shape="hv"),
                hovertemplate="🇰🇷 한국: %{y:.2f}%<extra></extra>",
            )
        )

    if pr.get("latest_us_upper") is not None:
        fig.add_hline(
            y=pr["latest_us_upper"],
            line_dash="dot",
            line_width=1.0,
            line_color="rgba(29,78,216,0.45)",
            annotation_text=f" US {pr['latest_us_upper']:.2f}% ",
            annotation_position="top right",
            annotation_font=dict(color="#ffffff", size=10.5),
            annotation_bgcolor="#1d4ed8",
        )
    if pr.get("latest_kr_rate") is not None:
        fig.add_hline(
            y=pr["latest_kr_rate"],
            line_dash="dot",
            line_width=1.0,
            line_color="rgba(220,38,38,0.45)",
            annotation_text=f" KR {pr['latest_kr_rate']:.2f}% ",
            annotation_position="bottom right",
            annotation_font=dict(color="#ffffff", size=10.5),
            annotation_bgcolor="#dc2626",
        )

    y_vals = pd.concat([sub["US_Upper"].dropna(), sub["KR_Rate"].dropna()])
    y_max = max(float(y_vals.max()) + 0.6, 4.5) if not y_vals.empty else 6.0

    fig.update_yaxes(
        range=[-0.1, y_max],
        ticksuffix="%",
        side="right",
        automargin=True,
        gridcolor="rgba(0,0,0,0.06)",
        tickfont=dict(color="#57534e", size=11),
    )
    fig.update_xaxes(
        automargin=True,
        gridcolor="rgba(0,0,0,0.04)",
        tickfont=dict(color="#57534e", size=11),
    )
    fig.update_layout(
        title=dict(text="🇺🇸 미국 vs 🇰🇷 한국 기준금리 추이 (%)", font=dict(size=14, color="#1c1917")),
        height=410,
        margin=dict(l=30, r=66, t=64, b=28),
        paper_bgcolor="#faf9f6",
        plot_bgcolor="#f5f2ec",
        font=dict(color="#1c1917", family="-apple-system, BlinkMacSystemFont, Pretendard, sans-serif", size=12),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0.0,
            bgcolor="rgba(250,249,246,0)",
            font=dict(color="#57534e", size=11.5),
        ),
        hovermode="x unified",
        hoverlabel=dict(bgcolor="#ffffff", bordercolor="#d6d3d1", font=dict(color="#1c1917", size=12)),
    )
    return fig


def _quarter_slots(n_q: int) -> list[dict]:
    """Consecutive calendar quarters from the current one: always 3-month spacing, whatever data arrived."""
    now = pd.Timestamp.today()
    yr, q = now.year, (now.month - 1) // 3 + 1
    slots: list[dict] = []
    seen_yr: set[int] = set()
    for _ in range(n_q):
        year_tag = "" if yr in seen_yr else f"<br><span style='color:#78716c; font-size:10px;'>{yr}</span>"
        seen_yr.add(yr)
        slots.append({"key": f"{yr} Q{q}", "label": f"<b>Q{q}</b>{year_tag}", "hover_label": f"{yr} Q{q}",
                      "year_h": str(yr) if q == 4 else None})
        q += 1
        if q > 4:
            q, yr = 1, yr + 1
    return slots


def build_fomc_dotplot_chart(pr: dict, max_years: int = 2) -> go.Figure | None:
    """Quarterly (every 3 months) CME futures curve + official FOMC year-end dots/medians + quarterly median path."""
    dp = pr.get("dotplot")
    fut_all = pr.get("futures_curve") or []
    if (not dp or not dp.get("dots")) and not fut_all:
        return None

    slots = _quarter_slots({1: 5, 2: 9, 3: 13}.get(max_years, 17))
    n_dated = len(slots)
    has_longer = bool(dp) and any("longer" in h.lower() for h in dp["horizons"])
    if max_years >= 4 and has_longer:
        longer_h = next(h for h in dp["horizons"] if "longer" in h.lower())
        slots.append(
            {
                "key": longer_h,
                "label": "<b>장기</b><br><span style='color:#78716c; font-size:10px;'>중립</span>",
                "hover_label": "장기 중립",
                "year_h": longer_h,
            }
        )
    vis_fut = [f for f in fut_all if f["q_key"] in {s["key"] for s in slots[:n_dated]}]

    x_by_key = {s["key"]: idx for idx, s in enumerate(slots)}
    x_by_year_h = {s["year_h"]: idx for idx, s in enumerate(slots) if s["year_h"]}
    label_by_year_h = {s["year_h"]: s["hover_label"] for s in slots if s["year_h"]}

    xs, ys, hover_texts = [], [], []
    if dp and dp.get("dots"):
        for entry in dp["dots"]:
            h = entry["horizon"]
            if h not in x_by_year_h:
                continue
            r = entry["rate"]
            cnt = entry["count"]
            cx = x_by_year_h[h]
            step = min(0.036, 0.44 / max(cnt, 1))
            for k in range(cnt):
                offset = (k - (cnt - 1) / 2.0) * step
                xs.append(cx + offset)
                ys.append(r)
                hover_texts.append(f"<b>{label_by_year_h[h]} (연준 점도표)</b> · {r:.3f}%<br>FOMC 위원 {cnt}명 예상")

    fig = go.Figure()
    if xs:
        fig.add_trace(
            go.Scatter(
                x=xs,
                y=ys,
                mode="markers",
                name="연준 위원 점 (연말)",
                marker=dict(color="#1d4ed8", size=7.5, line=dict(color="#ffffff", width=1.0), opacity=0.72),
                text=hover_texts,
                hovertemplate="%{text}<extra></extra>",
            )
        )

    # Precompute median & futures map for zero-collision text positioning
    vis_h = [h for h in dp["horizons"] if h in x_by_year_h and h in dp["medians"]] if (dp and dp.get("medians")) else []
    med_by_x = {x_by_year_h[h]: dp["medians"][h] for h in vis_h}
    fut_by_x = {x_by_key[f["q_key"]]: f["implied_rate"] for f in vis_fut} if vis_fut else {}

    # Quarterly CME Market Futures Curve (Q1/Q2/Q3/Q4 every 3 months!)
    fut_ys = []
    if vis_fut:
        fx_vals = [x_by_key[f["q_key"]] for f in vis_fut]
        fy_vals = [f["implied_rate"] for f in vis_fut]
        fut_ys = fy_vals
        f_texts = [f"{f['implied_rate']:.2f}%" for f in vis_fut]
        f_pos = [
            "bottom center" if (fx in med_by_x and fy < med_by_x[fx]) else "top center"
            for fx, fy in zip(fx_vals, fy_vals)
        ]
        f_custom = [[f["q_key"], f["source"]] for f in vis_fut]
        fig.add_trace(
            go.Scatter(
                x=fx_vals,
                y=fy_vals,
                mode="lines+markers+text",
                name="분기별 시장 선물 (CME)",
                line=dict(color="#0f766e", width=2.8),
                marker=dict(color="#14b8a6", size=8, line=dict(color="#ffffff", width=1.4)),
                text=f_texts,
                textposition=f_pos,
                textfont=dict(color="#0f766e", size=10),
                customdata=f_custom,
                hovertemplate="<b>%{customdata[0]}</b> · <b>%{y:.2f}%</b><br>출처: %{customdata[1]}<extra>시장 컨센서스</extra>",
            )
        )

    # Current Fed target midpoint: start of the quarterly median path + red reference line
    cur_mid = None
    if pr.get("latest_us_upper") is not None and pr.get("latest_us_lower") is not None:
        cur_mid = (pr["latest_us_upper"] + pr["latest_us_lower"]) / 2.0

    # FOMC median path every 3 months. The Fed publishes only year-end (Q4) medians, so the quarters in between are a
    # straight-line interpolation from today's rate to each year-end median (the hover says which points are official).
    med_ys = []
    path_ys: list[float] = []
    if vis_h:
        dated = sorted((x_by_year_h[h], dp["medians"][h]) for h in vis_h if x_by_year_h[h] < n_dated)
        anchors = list(dated)
        if cur_mid is not None and (not anchors or anchors[0][0] > 0):
            anchors.insert(0, (0, cur_mid))
        if len(anchors) >= 2:
            official_x = {x for x, _ in dated}
            px_vals = list(range(anchors[0][0], anchors[-1][0] + 1))
            path_ys = [float(v) for v in np.interp(px_vals, [a[0] for a in anchors], [a[1] for a in anchors])]
            path_txt = [
                f"<b>{slots[x]['hover_label']}</b> · {y:.3f}%<br>"
                + ("연준 점도표 연말 중앙값 (공식)" if x in official_x
                   else ("현재 연준 금리 (중간값)" if x == 0 else "분기 보간값 (현재 금리 → 연말 중앙값 직선)"))
                for x, y in zip(px_vals, path_ys)
            ]
            fig.add_trace(
                go.Scatter(
                    x=px_vals,
                    y=path_ys,
                    mode="lines+markers",
                    name="연준 중앙값 경로 (3개월 간격 · 분기는 보간)",
                    line=dict(color="#d97706", width=2.0, dash="dash"),
                    marker=dict(color="#fbbf24", size=6, line=dict(color="#92400e", width=0.8)),
                    text=path_txt,
                    hovertemplate="%{text}<extra></extra>",
                )
            )
        med_x = [x_by_year_h[h] for h in vis_h]
        med_ys = [dp["medians"][h] for h in vis_h]
        med_labels = [f"{dp['reported_medians'].get(h, dp['medians'][h]):.1f}%" for h in vis_h]
        med_pos = [
            "top center" if (mx in fut_by_x and my > fut_by_x[mx]) else "bottom center"
            for mx, my in zip(med_x, med_ys)
        ]
        fig.add_trace(
            go.Scatter(
                x=med_x,
                y=med_ys,
                mode="markers+text",
                name="연준 점도표 중앙값 (연말 공식)",
                marker=dict(color="#f59e0b", size=10, symbol="diamond", line=dict(color="#1c1917", width=1.3)),
                text=med_labels,
                textposition=med_pos,
                textfont=dict(color="#92400e", size=10.5, family="-apple-system, sans-serif"),
                hovertemplate="연준 중앙값: %{y:.3f}%<extra></extra>",
            )
        )

    if cur_mid is not None:
        fig.add_hline(
            y=cur_mid,
            line_dash="dot",
            line_width=1.4,
            line_color="#dc2626",
            annotation_text=f" 현재 중간값 {cur_mid:.3f}% ",
            annotation_position="bottom left",
            annotation_font=dict(color="#ffffff", size=10.5),
            annotation_bgcolor="#dc2626",
        )

    all_ys = ys + fut_ys + med_ys + path_ys + ([cur_mid] if cur_mid is not None else [])
    if not all_ys:
        return None
    y_min = min(all_ys) - 0.35
    y_max = max(all_ys) + 0.45

    fig.update_xaxes(
        tickvals=list(range(len(slots))),
        ticktext=[s["label"] for s in slots],
        tickangle=0,
        range=[-0.55, len(slots) - 0.45],
        zeroline=False,
        gridcolor="rgba(0,0,0,0.05)",
        tickfont=dict(color="#1c1917", size=10.5),
    )
    fig.update_yaxes(
        range=[y_min, y_max],
        ticksuffix="%",
        dtick=0.25,
        side="right",
        automargin=True,
        gridcolor="rgba(0,0,0,0.06)",
        tickfont=dict(color="#57534e", size=11),
    )
    span_tag = "4년+장기" if max_years >= 4 else f"{max_years}년 분기별"
    fig.update_layout(
        title=dict(
            text=f"🎯 3개월 간격 금리 전망 · {span_tag}",
            font=dict(size=14, color="#1c1917"),
            x=0.0,
            xanchor="left",
            y=0.96,
            yanchor="top",
        ),
        height=450,
        margin=dict(l=28, r=70, t=58, b=88),
        paper_bgcolor="#faf9f6",
        plot_bgcolor="#f5f2ec",
        font=dict(color="#1c1917", family="-apple-system, BlinkMacSystemFont, Pretendard, sans-serif", size=12),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.22,
            xanchor="left",
            x=0.0,
            bgcolor="rgba(250,249,246,0)",
            font=dict(color="#57534e", size=11),
        ),
        hovermode="closest",
        hoverlabel=dict(bgcolor="#ffffff", bordercolor="#d6d3d1", font=dict(color="#1c1917", size=12)),
    )
    return fig
