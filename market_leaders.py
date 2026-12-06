"""Wall Street Market Leaders (주도주) Scanner — IBD RS + Minervini Trend + Drawdown Defense + Sector Strength."""

from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st
import yfinance as yf

from monopoly_screener import (
    MONOPOLY_UNIVERSE,
    US_TOP_MCAP_CATALOG,
    fetch_us_marketcap_top50,
    format_mcap_usd,
)
from ui_components import _compact_html

LEADERS_REV = "r1_market_leaders"

SECTOR_ETF_KR: dict[str, str] = {
    "XLK": "테크·반도체",
    "XLC": "빅테크·통신",
    "XLY": "임의소비재",
    "XLF": "금융",
    "XLI": "산업재·방산",
    "XLV": "헬스케어",
    "XLE": "에너지",
    "XLP": "필수소비재",
    "XLU": "유틸리티·전력",
    "XLB": "소재",
    "XLRE": "리츠·부동산",
}


def _pct_return(series: pd.Series, lookback: int) -> float | None:
    if series is None or len(series) < 5:
        return None
    idx = max(0, len(series) - 1 - lookback)
    start = float(series.iloc[idx])
    end = float(series.iloc[-1])
    if start <= 0:
        return None
    return (end / start - 1.0) * 100.0


@st.cache_data(ttl=1800, show_spinner=False)
def scan_wall_street_leaders(rev: str = LEADERS_REV) -> dict:
    """Scan live US Top 50 + Monopoly 30 + 11 S&P Sectors in ONE batched 1Y download (~2-3s)."""
    _ = rev

    # 1. Build live universe (Dynamic Top 50 ∪ Curated Monopoly 30)
    top50 = fetch_us_marketcap_top50()
    meta_map: dict[str, dict] = {}
    for r in top50:
        meta_map[r["symbol"]] = {
            "name_kr": r["name_kr"],
            "sector": r["sector"],
            "mcap_usd": r.get("mcap_usd"),
        }
    for sym, m in MONOPOLY_UNIVERSE.items():
        if sym not in meta_map:
            meta_map[sym] = {
                "name_kr": m["name_kr"],
                "sector": m["sector"],
                "mcap_usd": None,
            }
    for sym, (nk, sec) in US_TOP_MCAP_CATALOG.items():
        if sym not in meta_map:
            meta_map[sym] = {"name_kr": nk, "sector": sec, "mcap_usd": None}

    stock_syms = sorted(meta_map.keys())
    sector_syms = list(SECTOR_ETF_KR.keys())
    all_tickers = stock_syms + sector_syms + ["SPY"]

    # 2. Single batched 1-year OHLCV download
    raw = yf.download(all_tickers, period="1y", interval="1d", auto_adjust=False, progress=False)
    closes = raw["Close"] if isinstance(raw.columns, pd.MultiIndex) else raw
    highs = raw["High"] if (isinstance(raw.columns, pd.MultiIndex) and "High" in raw.columns.levels[0]) else closes
    vols = raw["Volume"] if (isinstance(raw.columns, pd.MultiIndex) and "Volume" in raw.columns.levels[0]) else pd.DataFrame()

    if getattr(closes.index, "tz", None) is not None:
        closes.index = closes.index.tz_localize(None)
        highs.index = highs.index.tz_localize(None)
        if not vols.empty:
            vols.index = vols.index.tz_localize(None)

    spy_c = closes["SPY"].dropna() if "SPY" in closes.columns else pd.Series(dtype=float)
    spy_ret_1m = _pct_return(spy_c, 21) or 0.0
    spy_ret_3m = _pct_return(spy_c, 63) or 0.0
    spy_ret_6m = _pct_return(spy_c, 126) or 0.0
    spy_ret_9m = _pct_return(spy_c, 189) or 0.0
    spy_ret_12m = _pct_return(spy_c, 250) or 0.0
    spy_daily = spy_c.pct_change().dropna()
    down_days = spy_daily.tail(63)[spy_daily.tail(63) <= -0.008].index

    # 3. Rank 11 S&P Sectors by 3-month return & RS vs SPY
    sector_rows = []
    for etf, kr_name in SECTOR_ETF_KR.items():
        if etf not in closes.columns:
            continue
        sc = closes[etf].dropna()
        if len(sc) < 25:
            continue
        r1 = _pct_return(sc, 21) or 0.0
        r3 = _pct_return(sc, 63) or 0.0
        r6 = _pct_return(sc, 126) or 0.0
        above50 = bool(len(sc) >= 50 and float(sc.iloc[-1]) >= float(sc.rolling(50).mean().iloc[-1]))
        sector_rows.append(
            {
                "etf": etf,
                "name_kr": kr_name,
                "ret_1m": r1,
                "ret_3m": r3,
                "ret_6m": r6,
                "vs_spy_3m": r3 - spy_ret_3m,
                "above50": above50,
            }
        )
    sector_rows.sort(key=lambda x: x["ret_3m"], reverse=True)

    # 4. Score every stock using Wall Street Leader criteria
    prelim: list[dict] = []
    for sym in stock_syms:
        if sym not in closes.columns:
            continue
        sc = closes[sym].dropna()
        if len(sc) < 8:
            continue
        sh = highs[sym].dropna() if sym in highs.columns else sc
        sv = vols[sym].dropna() if (not vols.empty and sym in vols.columns) else pd.Series(dtype=float)

        price = float(sc.iloc[-1])
        prev = float(sc.iloc[-2]) if len(sc) >= 2 else price
        chg_1d = ((price - prev) / prev * 100.0) if prev > 0 else 0.0
        high_52w = float(sh.max()) if not sh.empty else price
        dd_52w = ((price / high_52w) - 1.0) * 100.0 if high_52w > 0 else 0.0

        n_days = len(sc)
        r1 = _pct_return(sc, min(21, n_days - 1)) or 0.0
        r3 = _pct_return(sc, min(63, n_days - 1)) or 0.0
        r6 = _pct_return(sc, min(126, n_days - 1)) or r3
        r9 = _pct_return(sc, min(189, n_days - 1)) or r6
        r12 = _pct_return(sc, min(250, n_days - 1)) or r9

        # IBD-style weighted relative performance vs SPY (3M 40%, 6M 25%, 9M 20%, 12M 15%)
        # For recent IPOs (<60d), compare against SPY over the same listing window
        if n_days < 60:
            spy_same = _pct_return(spy_c.reindex(sc.index).dropna(), n_days - 1) or 0.0
            rs_raw = (r3 - spy_same) * 1.0
        else:
            rs_raw = (
                0.40 * (r3 - spy_ret_3m)
                + 0.25 * (r6 - spy_ret_6m)
                + 0.20 * (r9 - spy_ret_9m)
                + 0.15 * (r12 - spy_ret_12m)
            )

        # Minervini Trend Alignment (50d / 200d MA)
        ma20 = float(sc.rolling(20).mean().iloc[-1]) if n_days >= 20 else None
        ma50 = float(sc.rolling(50).mean().iloc[-1]) if n_days >= 50 else None
        ma200 = float(sc.rolling(200).mean().iloc[-1]) if n_days >= 200 else None

        if ma50 is not None and ma200 is not None:
            above_50 = price >= ma50
            bull_stack = ma50 >= ma200
            trend_pts = (10 if above_50 else 0) + (10 if bull_stack else 0)
            trend_label = "정배열 ✅" if (above_50 and bull_stack) else "50일선 위" if above_50 else "역배열"
        elif ma20 is not None:
            above_20 = price >= ma20
            trend_pts = 15 if above_20 else 5
            trend_label = "신규상장 강세" if above_20 else "신규상장 눌림"
        else:
            trend_pts = 12 if r1 > 0 else 4
            trend_label = "신규상장"

        # 52W High Proximity (25 pts max)
        if dd_52w >= -5.0:
            high_pts = 25
        elif dd_52w >= -10.0:
            high_pts = 21
        elif dd_52w >= -15.0:
            high_pts = 16
        elif dd_52w >= -22.0:
            high_pts = 9
        else:
            high_pts = 0

        # Market Down-Day Defense (10 pts max): average relative excess return on SPY <= -0.8% days
        st_daily = sc.pct_change().dropna()
        common_down = st_daily.index.intersection(down_days)
        if len(common_down) >= 3:
            rel_defense = float((st_daily.loc[common_down] - spy_daily.loc[common_down]).mean() * 100.0)
            if rel_defense >= 0.4:
                def_pts = 10
                def_label = f"방어 우수 ({rel_defense:+.2f}%p)"
            elif rel_defense >= 0.0:
                def_pts = 7
                def_label = f"지수 방어 ({rel_defense:+.2f}%p)"
            elif rel_defense >= -0.4:
                def_pts = 4
                def_label = f"보통 ({rel_defense:+.2f}%p)"
            else:
                def_pts = 0
                def_label = f"변동성 큼 ({rel_defense:+.2f}%p)"
        else:
            rel_defense = 0.0
            def_pts = 5
            def_label = "신규/관찰"

        # Institutional Volume Accumulation (5 pts max): Up-day avg vol / Down-day avg vol (last 20d)
        vol_ratio = None
        vol_pts = 2
        if len(sv) >= 20 and len(st_daily) >= 20:
            sub_r = st_daily.tail(20)
            sub_v = sv.reindex(sub_r.index).dropna()
            up_v = sub_v[sub_r.reindex(sub_v.index) > 0]
            dn_v = sub_v[sub_r.reindex(sub_v.index) < 0]
            if not up_v.empty and not dn_v.empty and float(dn_v.mean()) > 0:
                vol_ratio = float(up_v.mean() / dn_v.mean())
                vol_pts = 5 if vol_ratio >= 1.25 else 3 if vol_ratio >= 1.0 else 1

        prelim.append(
            {
                "symbol": sym,
                "name_kr": meta_map[sym]["name_kr"],
                "sector": meta_map[sym]["sector"],
                "mcap_str": format_mcap_usd(meta_map[sym].get("mcap_usd")),
                "price": price,
                "chg_1d": chg_1d,
                "ret_1m": r1,
                "ret_3m": r3,
                "ret_6m": r6,
                "dd_52w": dd_52w,
                "rs_raw": rs_raw,
                "trend_pts": trend_pts,
                "trend_label": trend_label,
                "high_pts": high_pts,
                "def_pts": def_pts,
                "def_label": def_label,
                "vol_pts": vol_pts,
                "vol_ratio": vol_ratio,
                "in_monopoly": sym in MONOPOLY_UNIVERSE,
            }
        )

    # Convert raw RS into 1~99 percentile across scanned US leaders
    if prelim:
        rs_sorted = sorted(r["rs_raw"] for r in prelim)
        n_tot = len(rs_sorted)
        for r in prelim:
            # Percentile rank (1~99)
            pos = sum(1 for x in rs_sorted if x <= r["rs_raw"])
            rs_pct = max(1, min(99, int(round(pos / n_tot * 99))))
            r["rs_rating"] = rs_pct
            rs_pts = int(round(rs_pct / 99.0 * 40.0))
            total_score = int(max(0, min(100, rs_pts + r["high_pts"] + r["trend_pts"] + r["def_pts"] + r["vol_pts"])))
            r["leader_score"] = total_score

            if total_score >= 78 and r["dd_52w"] >= -15.0 and r["trend_pts"] >= 15:
                r["grade"] = "🔥 핵심 주도주"
                r["grade_code"] = "leader"
            elif total_score >= 64:
                r["grade"] = "⚡ 강세 선도주"
                r["grade_code"] = "strong"
            elif total_score >= 48:
                r["grade"] = "🔵 반등 시도"
                r["grade_code"] = "rebound"
            else:
                r["grade"] = "⚪ 비주도 · 조정"
                r["grade_code"] = "lagging"

    prelim.sort(key=lambda x: (-x["leader_score"], -x["rs_rating"], -x["ret_3m"]))
    for rank, r in enumerate(prelim, 1):
        r["rank"] = rank

    return {
        "spy_ret_1m": spy_ret_1m,
        "spy_ret_3m": spy_ret_3m,
        "spy_ret_6m": spy_ret_6m,
        "sectors": sector_rows,
        "leaders": prelim,
    }


def render_sector_leaders_html(leader_data: dict) -> str:
    """Render Top 3 leading sectors + Bottom 3 lagging sectors strip in Apple Warm-Stone style."""
    sectors = leader_data.get("sectors", [])
    if not sectors:
        return ""
    top3 = sectors[:3]
    bot3 = list(reversed(sectors[-3:]))
    spy3 = leader_data.get("spy_ret_3m", 0.0)

    def _pill(sec: dict, is_top: bool) -> str:
        col = "#15803d" if is_top else "#b91c1c"
        bg = "rgba(21,128,61,0.08)" if is_top else "rgba(185,28,28,0.07)"
        diff = sec["vs_spy_3m"]
        return (
            f'<div style="background:{bg}; border:1px solid {col}26; border-radius:12px; padding:9px 12px; flex:1; min-width:155px;">'
            f'<div style="display:flex; justify-content:space-between; align-items:center; gap:6px;">'
            f'<b style="font-size:0.82rem; color:#1c1917;">{sec["name_kr"]}</b>'
            f'<span style="font-size:0.70rem; color:#78716c; font-weight:600;">{sec["etf"]}</span>'
            f'</div>'
            f'<div style="font-size:1.05rem; font-weight:800; color:{col}; margin-top:4px; font-variant-numeric:tabular-nums;">3개월 {sec["ret_3m"]:+.1f}%</div>'
            f'<div style="font-size:0.71rem; color:#57534e; margin-top:2px;">S&amp;P500 대비 {diff:+.1f}%p · 1개월 {sec["ret_1m"]:+.1f}%</div>'
            f'</div>'
        )

    leaders_cnt = sum(1 for r in leader_data.get("leaders", []) if r["grade_code"] == "leader")
    strong_cnt = sum(1 for r in leader_data.get("leaders", []) if r["grade_code"] == "strong")

    return _compact_html(f"""
    <div class="glass-card" style="padding:18px 20px; margin:8px 0 14px 0;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:12px;">
        <div>
          <span style="font-size:0.95rem; font-weight:800; color:#1c1917;">🔥 지금 미국 증시를 이끄는 주도 업종 TOP 3</span>
          <span style="font-size:0.76rem; color:#78716c; margin-left:8px;">기준 S&amp;P 500 최근 3개월 {spy3:+.1f}%</span>
        </div>
        <div style="display:flex; gap:8px; flex-wrap:wrap;">
          <span style="font-size:0.74rem; font-weight:700; color:#15803d; background:rgba(21,128,61,0.10); padding:3px 10px; border-radius:999px;">🔥 핵심 주도주 {leaders_cnt}종목</span>
          <span style="font-size:0.74rem; font-weight:700; color:#1d4ed8; background:rgba(29,78,216,0.10); padding:3px 10px; border-radius:999px;">⚡ 강세 선도주 {strong_cnt}종목</span>
        </div>
      </div>
      <div style="display:flex; gap:10px; flex-wrap:wrap;">
        {"".join(_pill(s, True) for s in top3)}
      </div>
      <div style="font-size:0.74rem; font-weight:700; color:#78716c; margin:12px 0 6px 0;">❄️ 최근 3개월 소외 업종 하위 3개</div>
      <div style="display:flex; gap:10px; flex-wrap:wrap;">
        {"".join(_pill(s, False) for s in bot3)}
      </div>
    </div>
    """)
