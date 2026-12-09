"""US & Korea Central Bank Policy Rate Trend + Live Official FOMC Dot Plot (SEP)."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import io
import re
import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

from ui_components import _compact_html

POLICY_REV = "r3_us_kr_dotplot_horizons"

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


def _fetch_fred_series(url: str) -> pd.Series:
    resp = requests.get(url, timeout=25)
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


@st.cache_data(ttl=3600, show_spinner=False)
def load_policy_rates_and_dotplot() -> dict:
    """Load US Fed target range, Bank of Korea base rate, and latest FOMC Dot Plot in parallel."""
    us_upper = pd.Series(dtype=float)
    us_lower = pd.Series(dtype=float)
    kr_changes = pd.DataFrame(columns=["date", "rate"])
    dotplot = None
    errors = []

    with ThreadPoolExecutor(max_workers=4) as pool:
        f_us_up = pool.submit(_fetch_fred_series, FRED_UPPER_URL)
        f_us_lo = pool.submit(_fetch_fred_series, FRED_LOWER_URL)
        f_kr = pool.submit(_fetch_kr_changes)
        f_dot = pool.submit(_fetch_latest_fomc_sep)

        try:
            us_upper = f_us_up.result()
            us_lower = f_us_lo.result()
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
        "errors": errors,
    }


def render_policy_rates_summary_html(pr: dict) -> str:
    """Render 4-column summary KPI strip for US Rate, KR Rate, Spread, and Fed Dot Plot Path."""
    us_up = pr.get("latest_us_upper")
    us_lo = pr.get("latest_us_lower")
    kr_r = pr.get("latest_kr_rate")
    sp = pr.get("spread_kr_us")
    dp = pr.get("dotplot") or {}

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
        <div class="card-kicker"><span>🎯 연준 점도표 중앙값</span><span class="ticker-badge">{sep_dt} SEP</span></div>
        <div style="font-size:0.96rem; font-weight:700; color:#1c1917; margin:8px 0 4px 0; line-height:1.35; font-variant-numeric:tabular-nums;">{path_str}</div>
        <div style="font-size:0.74rem; color:#57534e;">FOMC 위원 연말 목표금리 중간값</div>
      </div>
    </div>
    """)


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


def build_fomc_dotplot_chart(pr: dict, max_years: int = 3) -> go.Figure | None:
    """Build official FOMC Dot Plot scatter chart with selectable horizon (2Y, 3Y, or 4Y+Longer Run)."""
    dp = pr.get("dotplot")
    if not dp or not dp.get("dots"):
        return None

    all_horizons = dp["horizons"]
    year_horizons = [h for h in all_horizons if "longer" not in h.lower()]
    if max_years >= 4:
        horizons = list(all_horizons)
    else:
        horizons = year_horizons[:max_years]
    if not horizons:
        horizons = list(all_horizons)

    allowed = set(horizons)
    label_map = {h: ("장기 중립" if "longer" in h.lower() else f"{h}말") for h in horizons}
    x_pos_map = {h: idx for idx, h in enumerate(horizons)}

    xs, ys, hover_texts = [], [], []
    for entry in dp["dots"]:
        h = entry["horizon"]
        if h not in allowed:
            continue
        r = entry["rate"]
        cnt = entry["count"]
        cx = x_pos_map[h]
        # Symmetric horizontal spread per bucket (max width +/- 0.28)
        step = min(0.046, 0.56 / max(cnt, 1))
        for k in range(cnt):
            offset = (k - (cnt - 1) / 2.0) * step
            xs.append(cx + offset)
            ys.append(r)
            hover_texts.append(f"<b>{label_map[h]}</b> · {r:.3f}%<br>위원 {cnt}명 동일 예상")

    if not ys:
        return None

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=xs,
            y=ys,
            mode="markers",
            name="FOMC 위원 개별 점",
            marker=dict(
                color="#1d4ed8",
                size=9,
                line=dict(color="#ffffff", width=1.2),
                opacity=0.88,
            ),
            text=hover_texts,
            hovertemplate="%{text}<extra></extra>",
        )
    )

    # Median path line + diamond markers
    med_x = [x_pos_map[h] for h in horizons if h in dp["medians"]]
    med_y = [dp["medians"][h] for h in horizons if h in dp["medians"]]
    med_labels = [f"{dp['reported_medians'].get(h, dp['medians'][h]):.1f}%" for h in horizons if h in dp["medians"]]
    fig.add_trace(
        go.Scatter(
            x=med_x,
            y=med_y,
            mode="lines+markers+text",
            name="중앙값 경로 (Median)",
            line=dict(color="#d97706", width=2.2, dash="dash"),
            marker=dict(color="#f59e0b", size=11, symbol="diamond", line=dict(color="#1c1917", width=1.4)),
            text=med_labels,
            textposition="top center",
            textfont=dict(color="#92400e", size=11, family="-apple-system, sans-serif"),
            hovertemplate="중앙값: %{y:.3f}%<extra></extra>",
        )
    )

    # Current Fed target midpoint reference line
    cur_mid = None
    if pr.get("latest_us_upper") is not None and pr.get("latest_us_lower") is not None:
        cur_mid = (pr["latest_us_upper"] + pr["latest_us_lower"]) / 2.0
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

    y_min = min(ys + ([cur_mid] if cur_mid is not None else [])) - 0.35
    y_max = max(ys + ([cur_mid] if cur_mid is not None else [])) + 0.45

    fig.update_xaxes(
        tickvals=list(range(len(horizons))),
        ticktext=[label_map[h] for h in horizons],
        range=[-0.55, len(horizons) - 0.45],
        zeroline=False,
        gridcolor="rgba(0,0,0,0.05)",
        tickfont=dict(color="#1c1917", size=11.5),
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
    span_tag = "4년+장기" if max_years >= 4 else f"{max_years}년"
    fig.update_layout(
        title=dict(
            text=f"🎯 연준 FOMC 점도표 · {span_tag} ({dp['sep_date']} SEP)",
            font=dict(size=14, color="#1c1917"),
            x=0.0,
            xanchor="left",
        ),
        height=420,
        margin=dict(l=28, r=74, t=82, b=28),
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
        hovermode="closest",
        hoverlabel=dict(bgcolor="#ffffff", bordercolor="#d6d3d1", font=dict(color="#1c1917", size=12)),
    )
    return fig
