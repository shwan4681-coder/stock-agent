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

LEADERS_REV = "r2_top5_sector_leaders"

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

# Official GICS sector representatives so every sector card shows accurate live Top 1/2/3 leaders
SECTOR_REPRESENTATIVES: dict[str, list[str]] = {
    "XLK": ["NVDA", "AAPL", "MSFT", "AVGO", "TSM", "MU", "AMD", "ORCL", "PLTR", "PANW", "ASML", "INTU", "NOW", "CRM", "CSCO", "IBM", "QCOM", "TXN", "ANT"],
    "XLC": ["GOOGL", "META", "NFLX", "DIS", "TMUS", "VZ", "T", "CMCSA"],
    "XLY": ["AMZN", "TSLA", "HD", "MCD", "BKNG", "LOW", "TJX", "SBUX", "MELI"],
    "XLF": ["BRK-B", "JPM", "V", "MA", "BAC", "WFC", "GS", "MS", "BLK", "SPGI", "MCO", "AXP"],
    "XLI": ["GE", "CAT", "RTX", "UBER", "HON", "UNP", "LMT", "ETN", "DE", "SPCX"],
    "XLV": ["LLY", "UNH", "JNJ", "ABBV", "MRK", "ABT", "TMO", "AMGN", "ISRG", "IDXX", "DHR"],
    "XLE": ["XOM", "CVX", "COP", "EOG", "SLB", "MPC"],
    "XLP": ["WMT", "COST", "PG", "KO", "PEP", "PM", "MDLZ", "CL"],
    "XLU": ["NEE", "SO", "DUK", "CEG", "VST", "AEP"],
    "XLB": ["LIN", "SHW", "ECL", "FCX", "NEM", "APD"],
    "XLRE": ["PLD", "AMT", "EQIX", "WELL", "SPG", "O"],
}

EXTRA_KR_NAMES: dict[str, str] = {
    "TMO": "써모피셔",
    "AMGN": "암젠",
    "PANW": "팔로알토",
    "DHR": "다나허",
    "VZ": "버라이즌",
    "T": "AT&T",
    "CMCSA": "컴캐스트",
    "LOW": "로우스",
    "TJX": "TJX",
    "SBUX": "스타벅스",
    "AXP": "아멕스",
    "HON": "허니웰",
    "UNP": "유니온퍼시픽",
    "LMT": "록히드마틴",
    "ETN": "이튼",
    "DE": "디어",
    "COP": "코노코필립스",
    "EOG": "EOG리소스",
    "SLB": "슐럼버거",
    "MPC": "마라톤페트롤",
    "MDLZ": "몬델리즈",
    "CL": "콜게이트",
    "NEE": "넥스트에라",
    "SO": "서던컴퍼니",
    "DUK": "듀크에너지",
    "CEG": "컨스텔레이션",
    "VST": "비스트라",
    "AEP": "아메리칸전력",
    "SHW": "셔윈윌리엄스",
    "ECL": "이콜랩",
    "FCX": "프리포트맥모란",
    "NEM": "뉴몬트",
    "APD": "에어프로덕츠",
    "PLD": "프롤로지스",
    "AMT": "아메리칸타워",
    "EQIX": "에퀴닉스",
    "WELL": "웰타워",
    "SPG": "사이먼프로퍼티",
    "O": "리얼티인컴",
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

    # Include all 11-sector GICS representatives so every sector card has live Top 1/2/3 leaders
    sym_to_etf: dict[str, str] = {}
    for etf, syms in SECTOR_REPRESENTATIVES.items():
        etf_kr = SECTOR_ETF_KR[etf]
        for sym in syms:
            sym_to_etf[sym] = etf
            if sym not in meta_map:
                meta_map[sym] = {
                    "name_kr": EXTRA_KR_NAMES.get(sym, sym),
                    "sector": etf_kr,
                    "mcap_usd": None,
                }
            elif sym in EXTRA_KR_NAMES and meta_map[sym]["name_kr"] == sym or (
                sym in EXTRA_KR_NAMES and meta_map[sym]["name_kr"].isascii()
            ):
                meta_map[sym]["name_kr"] = EXTRA_KR_NAMES[sym]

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

    # Attach live Top 1/2/3 leading stocks to each of the 11 sector cards
    by_sym = {r["symbol"]: r for r in prelim}
    for sec_row in sector_rows:
        etf = sec_row["etf"]
        candidates = [by_sym[sym] for sym in SECTOR_REPRESENTATIVES.get(etf, []) if sym in by_sym]
        candidates.sort(key=lambda x: (-x["leader_score"], -x["ret_3m"]))
        sec_row["top_stocks"] = [
            {
                "symbol": c["symbol"],
                "name_kr": c["name_kr"],
                "leader_score": c["leader_score"],
                "ret_3m": c["ret_3m"],
                "dd_52w": c["dd_52w"],
            }
            for c in candidates[:3]
        ]

    return {
        "spy_ret_1m": spy_ret_1m,
        "spy_ret_3m": spy_ret_3m,
        "spy_ret_6m": spy_ret_6m,
        "sectors": sector_rows,
        "leaders": prelim,
    }


def render_sector_leaders_html(leader_data: dict) -> str:
    """Render Top 5 leading sectors + Bottom 3 lagging sectors, each with live Top 1/2/3 stocks."""
    sectors = leader_data.get("sectors", [])
    if not sectors:
        return ""
    top5 = sectors[:5]
    bot3 = list(reversed(sectors[-3:]))
    spy3 = leader_data.get("spy_ret_3m", 0.0)
    medals = ["🥇", "🥈", "🥉"]

    def _pill(sec: dict, is_top: bool, rank_num: int | None = None) -> str:
        col = "#15803d" if is_top else "#b91c1c"
        bg = "rgba(21,128,61,0.07)" if is_top else "rgba(185,28,28,0.06)"
        diff = sec["vs_spy_3m"]
        rank_badge = f"{rank_num}위 · " if rank_num is not None else ""
        top_lines = []
        for idx, st_item in enumerate(sec.get("top_stocks", [])[:3]):
            r3 = st_item["ret_3m"]
            r3_col = "#15803d" if r3 >= 0 else "#b91c1c"
            top_lines.append(
                f'<div style="display:flex; justify-content:space-between; align-items:center; gap:6px; font-size:0.72rem; line-height:1.55;">'
                f'<span style="color:#292524; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">{medals[idx]} <b>{st_item["name_kr"]}</b> <span style="color:#78716c;">{st_item["symbol"]}</span></span>'
                f'<span style="color:{r3_col}; font-weight:700; white-space:nowrap; font-variant-numeric:tabular-nums;">{r3:+.1f}%</span>'
                f'</div>'
            )
        leaders_block = (
            f'<div style="margin-top:8px; padding-top:7px; border-top:1px dashed rgba(28,25,23,0.10);">'
            f'<div style="font-size:0.67rem; font-weight:700; color:#78716c; margin-bottom:2px;">업종 대장주 1·2·3위 (3개월)</div>'
            f'{"".join(top_lines)}'
            f'</div>'
            if top_lines
            else ""
        )
        return (
            f'<div style="background:{bg}; border:1px solid {col}26; border-radius:14px; padding:11px 13px;">'
            f'<div style="display:flex; justify-content:space-between; align-items:center; gap:6px;">'
            f'<b style="font-size:0.83rem; color:#1c1917;">{rank_badge}{sec["name_kr"]}</b>'
            f'<span style="font-size:0.69rem; color:#78716c; font-weight:700;">{sec["etf"]}</span>'
            f'</div>'
            f'<div style="font-size:1.08rem; font-weight:800; color:{col}; margin-top:4px; font-variant-numeric:tabular-nums;">3개월 {sec["ret_3m"]:+.1f}%</div>'
            f'<div style="font-size:0.70rem; color:#57534e; margin-top:1px;">S&amp;P500 대비 {diff:+.1f}%p · 1개월 {sec["ret_1m"]:+.1f}%</div>'
            f'{leaders_block}'
            f'</div>'
        )

    leaders_cnt = sum(1 for r in leader_data.get("leaders", []) if r["grade_code"] == "leader")
    strong_cnt = sum(1 for r in leader_data.get("leaders", []) if r["grade_code"] == "strong")

    return _compact_html(f"""
    <div class="glass-card" style="padding:18px 20px; margin:8px 0 14px 0;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:12px;">
        <div>
          <span style="font-size:0.96rem; font-weight:800; color:#1c1917;">🔥 지금 미국 증시를 이끄는 주도 업종 TOP 5 &amp; 업종별 대장주</span>
          <span style="font-size:0.76rem; color:#78716c; margin-left:8px;">기준 S&amp;P 500 최근 3개월 {spy3:+.1f}%</span>
        </div>
        <div style="display:flex; gap:8px; flex-wrap:wrap;">
          <span style="font-size:0.74rem; font-weight:700; color:#15803d; background:rgba(21,128,61,0.10); padding:3px 10px; border-radius:999px;">🔥 핵심 주도주 {leaders_cnt}종목</span>
          <span style="font-size:0.74rem; font-weight:700; color:#1d4ed8; background:rgba(29,78,216,0.10); padding:3px 10px; border-radius:999px;">⚡ 강세 선도주 {strong_cnt}종목</span>
        </div>
      </div>
      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(215px, 1fr)); gap:10px;">
        {"".join(_pill(s, True, idx + 1) for idx, s in enumerate(top5))}
      </div>
      <div style="font-size:0.74rem; font-weight:700; color:#78716c; margin:14px 0 7px 0;">❄️ 최근 3개월 소외 업종 하위 3개 (내부 상대 강세 1·2·3위)</div>
      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(215px, 1fr)); gap:10px;">
        {"".join(_pill(s, False) for s in bot3)}
      </div>
    </div>
    """)
