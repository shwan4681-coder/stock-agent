"""Live DRAMeXchange Spot Prices (DXI, DDR5, DDR4, NAND Wafer) & Semiconductor Stock Peers."""

from __future__ import annotations

import json
from pathlib import Path
import re
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import requests
import streamlit as st
import yfinance as yf

SEMI_MKT_REV = "s2_spot_charts_v1"
SPOT_HISTORY_PATH = Path(__file__).parent / "spot_price_history.json"

DRAMEXCHANGE_URL = "https://www.dramexchange.com/"

SEMI_PEER_TICKERS: list[tuple[str, str, str, str]] = [
    # (symbol, name_kr, group, currency)
    ("000660.KS", "SK하이닉스", "메모리", "₩"),
    ("005930.KS", "삼성전자", "메모리", "₩"),
    ("MU", "마이크론", "메모리", "$"),
    ("NVDA", "엔비디아", "AI·파운드리", "$"),
    ("TSM", "TSMC", "AI·파운드리", "$"),
    ("ASML", "ASML (EUV 노광)", "핵심장비", "$"),
    ("LRCX", "램리서치 (HARC 식각)", "핵심장비", "$"),
    ("AMAT", "어플라이드 (증착/CMP)", "핵심장비", "$"),
    ("KLAC", "KLA (계측/검사)", "핵심장비", "$"),
    ("SOXX", "필라델피아 반도체", "벤치마크", "$"),
]


def _compact(html: str) -> str:
    return "\n".join(line.strip() for line in html.splitlines() if line.strip())


def _strip_tags(raw: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", raw)).strip()


def _parse_float(raw: str) -> float | None:
    s = str(raw or "").replace(",", "").replace("%", "").replace("$", "").strip()
    if not s or s == "-":
        return None
    try:
        return float(s)
    except ValueError:
        return None


def _parse_spot_table(table_html: str) -> list[dict]:
    rows_html = re.findall(r"<tr[^>]*>(.*?)</tr>", table_html, flags=re.S | re.I)
    if len(rows_html) < 2:
        return []
    out: list[dict] = []
    for r_html in rows_html[1:]:
        cells = [_strip_tags(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r_html, flags=re.S | re.I)]
        if len(cells) < 7 or not cells[0]:
            continue
        out.append(
            {
                "item": cells[0],
                "high": cells[1],
                "low": cells[2],
                "session_high": cells[3],
                "session_low": cells[4],
                "avg": cells[5],
                "avg_num": _parse_float(cells[5]),
                "change": cells[6],
                "chg_num": _parse_float(cells[6]),
            }
        )
    return out


@st.cache_data(ttl=1800, show_spinner=False)
def fetch_dramexchange_spot() -> dict:
    """Scrape live public spot price tables & DXI index from DRAMeXchange."""
    empty = {
        "ok": False,
        "last_update": "",
        "dxi": None,
        "dxi_date": "",
        "dxi_chg": "",
        "dxi_chg_pct": None,
        "dram_spot": [],
        "module_spot": [],
        "nand_wafer": [],
        "nand_chip": [],
        "gddr_spot": [],
    }
    try:
        resp = requests.get(
            DRAMEXCHANGE_URL,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
                )
            },
            timeout=12,
        )
        if resp.status_code != 200 or len(resp.text) < 5000:
            return empty
        html = resp.text
    except Exception:
        return empty

    # Parse DXI index
    dxi_val = None
    dxi_date = ""
    dxi_chg = ""
    dxi_chg_pct = None

    m_date = re.search(r'DxiD1_lbl_idxs_date"[^>]*>([^<]+)<', html)
    if m_date:
        dxi_date = m_date.group(1).strip()

    m_dxi = re.search(r'href="/Market/DXI"[^>]*>\s*([0-9,]+\.[0-9]+)', html, flags=re.I)
    if not m_dxi:
        m_dxi = re.search(r'title="DXI">\s*([0-9,]+\.[0-9]+)', html, flags=re.I)
    if m_dxi:
        dxi_val = _parse_float(m_dxi.group(1))

    m_chg = re.search(r'dxi_(?:up|down)\.gif"[^>]*>\s*([+\-]?[0-9.,]+\s*\([+\-]?[0-9.,]+\s*%\))', html, flags=re.I)
    if m_chg:
        dxi_chg = m_chg.group(1).strip()
        m_pct = re.search(r"\(([+\-]?[0-9.,]+)\s*%\)", dxi_chg)
        if m_pct:
            dxi_chg_pct = _parse_float(m_pct.group(1))

    m_upd = re.search(r"Last Update:\s*([^<\n]+)", html, flags=re.I)
    last_update = re.sub(r"\s+", " ", m_upd.group(1)).strip() if m_upd else dxi_date

    # Parse tables dynamically by header/row keywords (resilient to index shifts)
    tables = re.findall(r"<table[^>]*>.*?</table>", html, flags=re.S | re.I)
    dram_spot, module_spot, nand_wafer, nand_chip, gddr_spot = [], [], [], [], []
    for t in tables:
        if "Session Average" not in t:
            continue
        parsed = _parse_spot_table(t)
        if not parsed:
            continue
        joined = " ".join(r["item"] for r in parsed)
        if "DDR5 16Gb" in joined and not dram_spot:
            dram_spot = parsed
        elif ("UDIMM" in joined or "RDIMM" in joined) and not module_spot:
            module_spot = parsed
        elif "512Gb TLC" in joined and not nand_wafer:
            nand_wafer = parsed
        elif ("SLC 2Gb" in joined or "MLC" in joined) and "512Gb TLC" not in joined and not nand_chip:
            nand_chip = parsed
        elif "GDDR" in joined and not gddr_spot:
            gddr_spot = parsed

    ok = bool(dram_spot or nand_wafer or dxi_val is not None)
    return {
        "ok": ok,
        "last_update": last_update,
        "dxi": dxi_val,
        "dxi_date": dxi_date,
        "dxi_chg": dxi_chg,
        "dxi_chg_pct": dxi_chg_pct,
        "dram_spot": dram_spot,
        "module_spot": module_spot,
        "nand_wafer": nand_wafer,
        "nand_chip": nand_chip,
        "gddr_spot": gddr_spot,
    }


@st.cache_data(ttl=300, show_spinner=False)
def fetch_semi_ecosystem_stocks() -> dict:
    """Fetch 1Y daily closes for memory makers, AI/foundry, DRAM WFE equipment, and SOXX."""
    syms = [x[0] for x in SEMI_PEER_TICKERS]
    try:
        raw = yf.download(syms, period="1y", interval="1d", auto_adjust=False, progress=False)
    except Exception:
        return {"rows": [], "norm_df": pd.DataFrame()}
    if raw is None or raw.empty:
        return {"rows": [], "norm_df": pd.DataFrame()}

    closes = raw["Close"] if isinstance(raw.columns, pd.MultiIndex) else raw
    if getattr(closes.index, "tz", None) is not None:
        closes.index = closes.index.tz_localize(None)

    def _ret(s: pd.Series, lb: int) -> float:
        if len(s) < 3:
            return 0.0
        idx = max(0, len(s) - 1 - lb)
        start, end = float(s.iloc[idx]), float(s.iloc[-1])
        return ((end / start) - 1.0) * 100.0 if start > 0 else 0.0

    rows: list[dict] = []
    norm_cols: dict[str, pd.Series] = {}
    for sym, name_kr, group, cur in SEMI_PEER_TICKERS:
        if sym not in closes.columns:
            continue
        s = pd.to_numeric(closes[sym], errors="coerce").dropna()
        if len(s) < 5:
            continue
        price = float(s.iloc[-1])
        high_52w = float(s.max())
        rows.append(
            {
                "symbol": sym,
                "name_kr": name_kr,
                "group": group,
                "currency": cur,
                "price": price,
                "chg_1d": _ret(s, 1),
                "ret_1m": _ret(s, 21),
                "ret_3m": _ret(s, 63),
                "ret_1y": ((price / float(s.iloc[0])) - 1.0) * 100.0 if float(s.iloc[0]) > 0 else 0.0,
                "dd_52w": ((price / high_52w) - 1.0) * 100.0 if high_52w > 0 else 0.0,
            }
        )
        if sym in ("000660.KS", "005930.KS", "MU", "NVDA", "ASML", "LRCX", "SOXX"):
            norm_cols[name_kr.split(" (")[0]] = (s / float(s.iloc[0])) * 100.0

    norm_df = pd.DataFrame(norm_cols).ffill().dropna(how="all") if norm_cols else pd.DataFrame()
    return {"rows": rows, "norm_df": norm_df}


def _find_item(rows: list[dict], keyword: str) -> dict | None:
    for r in rows:
        if keyword in r["item"]:
            return r
    return None


def render_spot_kpi_cards_html(spot: dict) -> str:
    dxi = spot.get("dxi")
    dxi_pct = spot.get("dxi_chg_pct")
    dxi_col = "#15803d" if (dxi_pct or 0) >= 0 else "#b91c1c"
    dxi_str = f"{dxi:,.1f}" if dxi is not None else "N/A"
    dxi_sub = spot.get("dxi_chg") or spot.get("dxi_date") or "DRAMeXchange 기준"

    ddr5 = _find_item(spot.get("dram_spot", []), "DDR5 16Gb (2Gx8) 4800/5600") or _find_item(spot.get("dram_spot", []), "DDR5 16Gb")
    ddr4 = _find_item(spot.get("dram_spot", []), "DDR4 16Gb (2Gx8) 3200") or _find_item(spot.get("dram_spot", []), "DDR4 16Gb")
    nand = _find_item(spot.get("nand_wafer", []), "512Gb TLC")

    def _card(title: str, badge: str, val: str, sub: str, color: str) -> str:
        return (
            f'<div class="glass-card" style="padding:16px 18px;">'
            f'<div class="card-kicker"><span>{title}</span><span class="ticker-badge">{badge}</span></div>'
            f'<div style="font-size:1.58rem; font-weight:800; color:{color}; margin:6px 0 3px 0; font-variant-numeric:tabular-nums;">{val}</div>'
            f'<div style="font-size:0.75rem; color:#57534e; font-variant-numeric:tabular-nums;">{sub}</div>'
            f'</div>'
        )

    def _spot_vals(r: dict | None) -> tuple[str, str, str]:
        if not r:
            return "N/A", "조회 대기", "#57534e"
        col = "#15803d" if (r.get("chg_num") or 0) >= 0 else "#b91c1c"
        return f"${r['avg']}", f"전일비 {r['change']} · 범위 ${r['low']}~${r['high']}", col

    v5, s5, c5 = _spot_vals(ddr5)
    v4, s4, c4 = _spot_vals(ddr4)
    vn, sn, cn = _spot_vals(nand)

    return _compact(f"""
    <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:13px; margin:8px 0 14px 0;">
      {_card("DXI 반도체 지수", "DRAMeXchange", dxi_str, dxi_sub, dxi_col)}
      {_card("DDR5 16Gb 현물가", "4800/5600", v5, s5, c5)}
      {_card("DDR4 16Gb 현물가", "3200", v4, s4, c4)}
      {_card("NAND 512Gb TLC 웨이퍼", "SPOT", vn, sn, cn)}
    </div>
    """)


def render_spot_table_html(title: str, rows: list[dict], subtitle: str = "") -> str:
    if not rows:
        return ""
    trs = []
    for r in rows:
        chg_v = r.get("chg_num")
        chg_col = "#15803d" if (chg_v or 0) > 0 else "#b91c1c" if (chg_v or 0) < 0 else "#57534e"
        trs.append(
            f'<tr style="border-bottom:1px solid rgba(28,25,23,0.07);">'
            f'<td style="padding:9px 10px; font-weight:700; color:#1c1917;">{r["item"]}</td>'
            f'<td style="padding:9px 8px; text-align:right; color:#57534e; font-variant-numeric:tabular-nums;">${r["low"]} ~ ${r["high"]}</td>'
            f'<td style="padding:9px 8px; text-align:right; font-weight:800; color:#1c1917; font-variant-numeric:tabular-nums;">${r["avg"]}</td>'
            f'<td style="padding:9px 10px; text-align:right; font-weight:800; color:{chg_col}; font-variant-numeric:tabular-nums;">{r["change"]}</td>'
            f'</tr>'
        )
    sub_html = f'<span style="font-size:0.73rem; color:#78716c;">{subtitle}</span>' if subtitle else ""
    return _compact(f"""
    <div class="glass-card" style="padding:16px 18px; margin-bottom:12px; overflow-x:auto;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px; margin-bottom:8px;">
        <span style="font-weight:800; font-size:0.94rem; color:#1c1917;">{title}</span>
        {sub_html}
      </div>
      <table style="width:100%; border-collapse:collapse; font-size:0.81rem;">
        <thead>
          <tr style="border-bottom:1px solid rgba(28,25,23,0.12); color:#78716c; font-size:0.72rem;">
            <th style="padding:7px 10px; text-align:left;">품목 (USD)</th>
            <th style="padding:7px 8px; text-align:right;">저가 ~ 고가</th>
            <th style="padding:7px 8px; text-align:right;">평균 현물가</th>
            <th style="padding:7px 10px; text-align:right;">등락률</th>
          </tr>
        </thead>
        <tbody>{"".join(trs)}</tbody>
      </table>
    </div>
    """)


def render_semi_stocks_table_html(rows: list[dict]) -> str:
    if not rows:
        return '<div class="glass-card" style="padding:18px; color:#57534e;">반도체 종목 데이터를 불러오지 못했습니다.</div>'
    trs = []
    for r in rows:
        px = f"{r['currency']}{r['price']:,.0f}" if r["currency"] == "₩" else f"${r['price']:,.2f}"
        def _c(v: float) -> str:
            return "#15803d" if v > 0 else "#b91c1c" if v < 0 else "#57534e"
        trs.append(
            f'<tr style="border-bottom:1px solid rgba(28,25,23,0.07);">'
            f'<td style="padding:9px 10px;"><b style="color:#1c1917;">{r["name_kr"]}</b> <span style="font-size:0.71rem; color:#78716c;">{r["symbol"]}</span></td>'
            f'<td style="padding:9px 8px; text-align:center;"><span style="font-size:0.69rem; font-weight:700; color:#57534e; background:rgba(28,25,23,0.06); padding:2px 7px; border-radius:5px;">{r["group"]}</span></td>'
            f'<td style="padding:9px 8px; text-align:right; font-weight:700; color:#1c1917; font-variant-numeric:tabular-nums;">{px}</td>'
            f'<td style="padding:9px 8px; text-align:right; font-weight:700; color:{_c(r["chg_1d"])}; font-variant-numeric:tabular-nums;">{r["chg_1d"]:+.1f}%</td>'
            f'<td style="padding:9px 8px; text-align:right; font-weight:700; color:{_c(r["ret_1m"])}; font-variant-numeric:tabular-nums;">{r["ret_1m"]:+.1f}%</td>'
            f'<td style="padding:9px 8px; text-align:right; font-weight:700; color:{_c(r["ret_3m"])}; font-variant-numeric:tabular-nums;">{r["ret_3m"]:+.1f}%</td>'
            f'<td style="padding:9px 8px; text-align:right; font-weight:700; color:{_c(r["ret_1y"])}; font-variant-numeric:tabular-nums;">{r["ret_1y"]:+.1f}%</td>'
            f'<td style="padding:9px 10px; text-align:right; font-weight:700; color:#b91c1c; font-variant-numeric:tabular-nums;">{r["dd_52w"]:.1f}%</td>'
            f'</tr>'
        )
    return _compact(f"""
    <div class="glass-card" style="padding:18px 20px; margin:12px 0; overflow-x:auto;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px; margin-bottom:10px;">
        <span style="font-weight:800; font-size:0.96rem; color:#1c1917;">📈 메모리 · 파운드리 · DRAM 핵심 장비주 실시간 현황</span>
        <span style="font-size:0.73rem; color:#78716c;">Yahoo Finance LIVE (5분 캐시)</span>
      </div>
      <table style="width:100%; border-collapse:collapse; font-size:0.81rem;">
        <thead>
          <tr style="border-bottom:1px solid rgba(28,25,23,0.12); color:#78716c; font-size:0.72rem;">
            <th style="padding:7px 10px; text-align:left;">종목</th>
            <th style="padding:7px 8px; text-align:center;">분류</th>
            <th style="padding:7px 8px; text-align:right;">현재가</th>
            <th style="padding:7px 8px; text-align:right;">1일</th>
            <th style="padding:7px 8px; text-align:right;">1개월</th>
            <th style="padding:7px 8px; text-align:right;">3개월</th>
            <th style="padding:7px 8px; text-align:right;">1년</th>
            <th style="padding:7px 10px; text-align:right;">고점 대비</th>
          </tr>
        </thead>
        <tbody>{"".join(trs)}</tbody>
      </table>
    </div>
    """)


def load_spot_price_history() -> list[dict]:
    """Load daily accumulated DRAMeXchange spot price snapshots."""
    if not SPOT_HISTORY_PATH.exists():
        return []
    try:
        data = json.loads(SPOT_HISTORY_PATH.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _parse_session_date(last_update: str) -> str:
    """Convert DRAMeXchange 'Dec.24 2026 18:10 (GMT+8)' to '2026-12-24'."""
    from datetime import datetime, timedelta, timezone

    m = re.search(r"([A-Za-z]{3})\.?\s*(\d{1,2})\s+(\d{4})", str(last_update or ""))
    if m:
        mon_map = {
            "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
            "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
        }
        mo = mon_map.get(m.group(1).lower())
        if mo:
            return f"{int(m.group(3)):04d}-{mo:02d}-{int(m.group(2)):02d}"
    return datetime.now(timezone(timedelta(hours=9))).strftime("%Y-%m-%d")


def spot_to_history_record(spot: dict) -> dict | None:
    """Extract normalized daily snapshot dict from live DRAMeXchange payload."""
    if not spot or not spot.get("ok"):
        return None
    dram = spot.get("dram_spot", [])
    mod = spot.get("module_spot", [])
    nw = spot.get("nand_wafer", [])

    def _val(rows: list[dict], kw: str) -> float | None:
        hit = _find_item(rows, kw)
        return hit["avg_num"] if hit else None

    return {
        "date": _parse_session_date(spot.get("last_update") or spot.get("dxi_date") or ""),
        "dxi": spot.get("dxi"),
        "ddr5_16gb": _val(dram, "DDR5 16Gb (2Gx8) 4800/5600") or _val(dram, "DDR5 16Gb"),
        "ddr5_ett": _val(dram, "DDR5 16Gb (2Gx8) eTT"),
        "ddr4_16gb": _val(dram, "DDR4 16Gb (2Gx8) 3200") or _val(dram, "DDR4 16Gb"),
        "ddr4_8gb": _val(dram, "DDR4 8Gb (1Gx8) 3200") or _val(dram, "DDR4 8Gb"),
        "nand_512gb_tlc": _val(nw, "512Gb TLC"),
        "nand_256gb_tlc": _val(nw, "256Gb TLC"),
        "ddr5_udimm_16gb": _val(mod, "UDIMM 16GB"),
    }


def build_spot_range_chart(spot: dict, category: str = "dram") -> go.Figure | None:
    """Build Apple Studio Light horizontal Low~High range + Session Average spot price chart."""
    if not spot or not spot.get("ok"):
        return None

    if category == "nand":
        raw_rows = list(spot.get("nand_wafer", [])) + list(spot.get("nand_chip", []))
        title = "NAND 플래시 웨이퍼 · 칩 현물가 범위 및 평균 (USD)"
    elif category == "module":
        raw_rows = list(spot.get("module_spot", [])) + list(spot.get("gddr_spot", []))
        title = "DRAM 모듈 (UDIMM/RDIMM) · GDDR 현물가 범위 및 평균 (USD)"
    else:
        raw_rows = list(spot.get("dram_spot", []))
        title = "DRAM 칩 현물가 범위 및 평균 (USD · Daily Spot)"

    valid = []
    for r in raw_rows:
        lo = _parse_float(r.get("low"))
        hi = _parse_float(r.get("high"))
        avg = r.get("avg_num")
        if avg is None:
            continue
        if lo is None:
            lo = avg
        if hi is None:
            hi = avg
        valid.append({**r, "lo_f": lo, "hi_f": max(hi, lo)})

    if not valid:
        return None

    # Reverse so top item (e.g. DDR5 16Gb) appears at the top of the horizontal chart
    valid = list(reversed(valid))
    labels = [r["item"] for r in valid]
    lows = [r["lo_f"] for r in valid]
    spans = [max(r["hi_f"] - r["lo_f"], (max(r["hi_f"], 1.0) * 0.008)) for r in valid]
    avgs = [r["avg_num"] for r in valid]
    colors = [
        "#15803d" if (r.get("chg_num") or 0) > 0 else "#b91c1c" if (r.get("chg_num") or 0) < 0 else "#57534e"
        for r in valid
    ]
    texts = [f" ${r['avg']} ({r['change']})" for r in valid]
    custom = [[r["low"], r["high"], r["avg"], r["change"]] for r in valid]

    max_x = max(r["hi_f"] for r in valid) * 1.24 if valid else 100.0
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            y=labels,
            x=spans,
            base=lows,
            orientation="h",
            name="저가~고가 범위",
            marker=dict(color="rgba(29, 78, 216, 0.18)", line=dict(color="rgba(29, 78, 216, 0.45)", width=1)),
            customdata=custom,
            hovertemplate="<b>%{y}</b><br>저가: $%{customdata[0]} · 고가: $%{customdata[1]}<br>평균: $%{customdata[2]} (전일비 %{customdata[3]})<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            y=labels,
            x=avgs,
            mode="markers+text",
            name="평균 현물가",
            marker=dict(size=13, color=colors, line=dict(color="#ffffff", width=2)),
            text=texts,
            textposition="middle right",
            textfont=dict(size=11, color="#1c1917"),
            customdata=custom,
            hovertemplate="<b>%{y}</b><br>평균: $%{customdata[2]} (%{customdata[3]})<br>범위: $%{customdata[0]} ~ $%{customdata[1]}<extra></extra>",
        )
    )
    height = max(310, 56 * len(valid) + 110)
    fig.update_layout(
        title=dict(text=title, font=dict(size=14, color="#1c1917")),
        height=height,
        margin=dict(l=18, r=28, t=64, b=34),
        xaxis=dict(range=[0, max_x], tickprefix="$", gridcolor="rgba(0,0,0,0.06)", tickfont=dict(color="#6e6e73", size=11)),
        yaxis=dict(automargin=True, tickfont=dict(color="#1c1917", size=11)),
        paper_bgcolor="#faf9f6",
        plot_bgcolor="#f5f2ec",
        font=dict(color="#1c1917", family="-apple-system, BlinkMacSystemFont, Pretendard, sans-serif", size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0.0, bgcolor="rgba(255,255,255,0)"),
        hoverlabel=dict(bgcolor="#ffffff", bordercolor="#d2d2d7", font=dict(color="#1d1d1f", size=12)),
    )
    return fig


def build_spot_history_chart(history: list[dict], live_spot: dict | None = None) -> go.Figure | None:
    """Build 2-row daily spot price trend chart (Row 1: DDR5/DDR4/NAND, Row 2: DXI)."""
    by_date: dict[str, dict] = {}
    for row in history or []:
        dt = str(row.get("date", "")).strip()
        if dt:
            by_date[dt] = row
    live_rec = spot_to_history_record(live_spot) if live_spot else None
    if live_rec:
        by_date[live_rec["date"]] = live_rec
    if not by_date:
        return None

    df = pd.DataFrame(sorted(by_date.values(), key=lambda x: x["date"]))
    df["dt"] = pd.to_datetime(df["date"])

    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.11,
        row_heights=[0.60, 0.40],
        subplot_titles=(
            f"메모리 주요 품목 일별 현물가 추이 (USD · 누적 {len(df)}일)",
            "DXI 반도체 지수 추이",
        ),
    )

    series_meta = [
        ("ddr5_16gb", "DDR5 16Gb", "#1d4ed8"),
        ("ddr4_16gb", "DDR4 16Gb", "#b91c1c"),
        ("ddr4_8gb", "DDR4 8Gb", "#b45309"),
        ("nand_512gb_tlc", "NAND 512Gb TLC", "#15803d"),
    ]
    for col, label, color in series_meta:
        if col not in df.columns:
            continue
        s = pd.to_numeric(df[col], errors="coerce")
        if s.notna().any():
            fig.add_trace(
                go.Scatter(
                    x=df["dt"],
                    y=s,
                    name=label,
                    mode="lines+markers",
                    line=dict(color=color, width=2.2),
                    marker=dict(size=7, color=color, line=dict(color="#ffffff", width=1.4)),
                    hovertemplate="$%{y:.2f}<extra>" + label + "</extra>",
                ),
                row=1,
                col=1,
            )

    if "dxi" in df.columns:
        dxi_s = pd.to_numeric(df["dxi"], errors="coerce")
        if dxi_s.notna().any():
            fig.add_trace(
                go.Scatter(
                    x=df["dt"],
                    y=dxi_s,
                    name="DXI 지수",
                    mode="lines+markers",
                    line=dict(color="#1c1917", width=2.2),
                    marker=dict(size=7, color="#1c1917", line=dict(color="#ffffff", width=1.4)),
                    hovertemplate="%{y:,.1f}<extra>DXI</extra>",
                ),
                row=2,
                col=1,
            )

    # Pad x-axis gently when only 1~2 data points exist
    if len(df) <= 2:
        d0 = df["dt"].min() - pd.Timedelta(days=2)
        d1 = df["dt"].max() + pd.Timedelta(days=2)
        fig.update_xaxes(range=[d0, d1])

    fig.update_yaxes(side="right", tickprefix="$", automargin=True, gridcolor="rgba(0,0,0,0.06)", tickfont=dict(color="#6e6e73", size=11), row=1, col=1)
    fig.update_yaxes(side="right", tickformat=",.0f", automargin=True, gridcolor="rgba(0,0,0,0.06)", tickfont=dict(color="#6e6e73", size=11), row=2, col=1)
    fig.update_xaxes(automargin=True, gridcolor="rgba(0,0,0,0.04)", tickfont=dict(color="#6e6e73", size=11))
    fig.update_layout(
        height=470,
        margin=dict(l=28, r=68, t=68, b=28),
        paper_bgcolor="#faf9f6",
        plot_bgcolor="#f5f2ec",
        font=dict(color="#1c1917", family="-apple-system, BlinkMacSystemFont, Pretendard, sans-serif", size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.03, xanchor="left", x=0.0, bgcolor="rgba(255,255,255,0)"),
        hovermode="x unified",
        hoverlabel=dict(bgcolor="#ffffff", bordercolor="#d2d2d7", font=dict(color="#1d1d1f", size=12)),
    )
    return fig


def build_semi_relative_chart(stocks_data: dict) -> go.Figure | None:
    norm_df = stocks_data.get("norm_df")
    if norm_df is None or norm_df.empty:
        return None

    colors = {
        "SK하이닉스": "#b91c1c",
        "삼성전자": "#1d4ed8",
        "마이크론": "#0d9488",
        "엔비디아": "#15803d",
        "ASML": "#7e22ce",
        "램리서치": "#b45309",
        "필라델피아 반도체": "#1c1917",
    }
    fig = go.Figure()
    for col in norm_df.columns:
        width = 2.6 if col in ("SK하이닉스", "삼성전자", "마이크론") else 1.6
        dash = "dot" if col == "필라델피아 반도체" else "solid"
        fig.add_trace(
            go.Scatter(
                x=norm_df.index,
                y=norm_df[col],
                name=col,
                line=dict(color=colors.get(col, "#64748b"), width=width, dash=dash),
                hovertemplate="%{y:.1f}<extra>" + col + "</extra>",
            )
        )
    fig.add_hline(y=100, line_dash="dash", line_width=1, line_color="rgba(28,25,23,0.3)")
    fig.update_yaxes(side="right", automargin=True, gridcolor="rgba(0,0,0,0.06)", tickfont=dict(color="#6e6e73", size=11))
    fig.update_xaxes(automargin=True, gridcolor="rgba(0,0,0,0.04)", tickfont=dict(color="#6e6e73", size=11))
    fig.update_layout(
        title=dict(text="글로벌 메모리 · 핵심 장비주 1년 상대 성과 (시작일 = 100)", font=dict(size=14, color="#1c1917")),
        height=430,
        margin=dict(l=30, r=60, t=68, b=30),
        paper_bgcolor="#faf9f6",
        plot_bgcolor="#f5f2ec",
        font=dict(color="#1c1917", family="-apple-system, BlinkMacSystemFont, Pretendard, sans-serif", size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0.0, bgcolor="rgba(255,255,255,0)"),
        hovermode="x unified",
        hoverlabel=dict(bgcolor="#ffffff", bordercolor="#d2d2d7", font=dict(color="#1d1d1f", size=12)),
    )
    return fig
