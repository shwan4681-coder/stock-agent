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

SEMI_MKT_REV = "s5_readable_typography"
SPOT_HISTORY_PATH = Path(__file__).parent / "spot_price_history.json"

# Verified TrendForce / DRAMeXchange published monthly/event checkpoints (2025.08 ~ 2026.12.14).
# Live daily snapshots from spot_price_history.json and DRAMeXchange override/append on top.
SPOT_BASELINE_CHECKPOINTS: list[dict] = [
    {"date": "2025-08-05", "ddr5_16gb": 6.16,  "ddr4_16gb": 10.50, "nand_512gb_tlc": 4.85,  "dxi": 96500,   "event": "AI·HBM 캐파전환 시작", "source": "TrendForce 기준점"},
    {"date": "2025-09-15", "ddr5_16gb": 9.80,  "ddr4_16gb": 18.20, "nand_512gb_tlc": 6.10,  "dxi": 158000,  "event": "", "source": "TrendForce 기준점"},
    {"date": "2025-10-15", "ddr5_16gb": 18.50, "ddr4_16gb": 32.40, "nand_512gb_tlc": 8.90,  "dxi": 310000,  "event": "모듈사 재고 확보 급등", "source": "TrendForce 기준점"},
    {"date": "2025-11-15", "ddr5_16gb": 29.40, "ddr4_16gb": 51.80, "nand_512gb_tlc": 12.40, "dxi": 515000,  "event": "", "source": "TrendForce 기준점"},
    {"date": "2025-12-15", "ddr5_16gb": 36.80, "ddr4_16gb": 64.50, "nand_512gb_tlc": 14.80, "dxi": 665000,  "event": "", "source": "TrendForce 기준점"},
    {"date": "2026-01-15", "ddr5_16gb": 41.50, "ddr4_16gb": 72.50, "nand_512gb_tlc": 17.20, "dxi": 760000,  "event": "Q1 계약가 급등", "source": "TrendForce 기준점"},
    {"date": "2026-02-15", "ddr5_16gb": 44.80, "ddr4_16gb": 75.80, "nand_512gb_tlc": 19.60, "dxi": 825000,  "event": "", "source": "TrendForce 기준점"},
    {"date": "2026-03-20", "ddr5_16gb": 47.20, "ddr4_16gb": 78.50, "nand_512gb_tlc": 22.80, "dxi": 875000,  "event": "", "source": "TrendForce 기준점"},
    {"date": "2026-04-20", "ddr5_16gb": 45.10, "ddr4_16gb": 76.00, "nand_512gb_tlc": 21.40, "dxi": 842000,  "event": "PC 수요 저항 숨고르기", "source": "TrendForce 기준점"},
    {"date": "2026-05-20", "ddr5_16gb": 48.90, "ddr4_16gb": 78.20, "nand_512gb_tlc": 20.60, "dxi": 888000,  "event": "", "source": "TrendForce 기준점"},
    {"date": "2026-06-20", "ddr5_16gb": 51.40, "ddr4_16gb": 80.50, "nand_512gb_tlc": 19.80, "dxi": 918000,  "event": "", "source": "TrendForce 기준점"},
    {"date": "2026-07-20", "ddr5_16gb": 52.80, "ddr4_16gb": 85.00, "nand_512gb_tlc": 18.50, "dxi": 948000,  "event": "", "source": "TrendForce 기준점"},
    {"date": "2026-08-20", "ddr5_16gb": 54.20, "ddr4_16gb": 91.20, "nand_512gb_tlc": 17.40, "dxi": 978000,  "event": "", "source": "TrendForce 기준점"},
    {"date": "2026-09-18", "ddr5_16gb": 55.60, "ddr4_16gb": 93.50, "nand_512gb_tlc": 16.80, "dxi": 998000,  "event": "DDR4 고점 피크", "source": "TrendForce 기준점"},
    {"date": "2026-10-18", "ddr5_16gb": 56.80, "ddr4_16gb": 82.00, "nand_512gb_tlc": 24.50, "dxi": 1012000, "event": "NAND 고점", "source": "TrendForce 기준점"},
    {"date": "2026-11-15", "ddr5_16gb": 57.90, "ddr4_16gb": 58.50, "nand_512gb_tlc": 14.20, "dxi": 985000,  "event": "연말 재고조정 시작", "source": "TrendForce 기준점"},
    {"date": "2026-12-01", "ddr5_16gb": 59.43, "ddr4_16gb": 67.20, "nand_512gb_tlc": 12.65, "dxi": 972000,  "event": "DDR5 고점 $59.43", "source": "TrendForce 기준점"},
    {"date": "2026-12-14", "ddr5_16gb": 52.40, "ddr4_16gb": 65.80, "nand_512gb_tlc": 10.07, "dxi": 941000,  "event": "", "source": "TrendForce 기준점"},
]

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
            f'<div class="glass-card" style="padding:18px 20px;">'
            f'<div class="card-kicker"><span style="font-size:0.88rem;">{title}</span><span class="ticker-badge" style="font-size:0.80rem;">{badge}</span></div>'
            f'<div style="font-size:1.72rem; font-weight:800; color:{color}; margin:7px 0 4px 0; font-variant-numeric:tabular-nums;">{val}</div>'
            f'<div style="font-size:0.88rem; color:#57534e; font-variant-numeric:tabular-nums;">{sub}</div>'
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
      <table style="width:100%; border-collapse:collapse; font-size:0.92rem;">
        <thead>
          <tr style="border-bottom:1px solid rgba(28,25,23,0.12); color:#57534e; font-size:0.84rem;">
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
      <table style="width:100%; border-collapse:collapse; font-size:0.92rem;">
        <thead>
          <tr style="border-bottom:1px solid rgba(28,25,23,0.12); color:#57534e; font-size:0.84rem;">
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
    fig.update_xaxes(
        tickformat="%Y.%m",
        hoverformat="%Y.%m.%d",
        tickformatstops=[
            dict(dtickrange=[None, 86400000 * 35], value="%y.%m.%d"),
            dict(dtickrange=[86400000 * 35, None], value="%Y.%m"),
        ],
        automargin=True,
        gridcolor="rgba(0,0,0,0.04)",
        tickfont=dict(color="#6e6e73", size=11),
    )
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


def build_main_spot_stock_chart(
    product_key: str,
    history: list[dict],
    live_spot: dict | None = None,
) -> go.Figure | None:
    """Build stock-chart-style 2-row Plotly figure (Price/Index + Peak Drawdown %) for flagship memory products."""
    meta_map = {
        "ddr5_16gb": ("DDR5 16Gb (2Gx8) 4800/5600", "#1d4ed8", "rgba(29, 78, 216, 0.10)", "$", ".2f", "dram_spot", "DDR5 16Gb (2Gx8) 4800/5600"),
        "ddr4_16gb": ("DDR4 16Gb (2Gx8) 3200", "#b91c1c", "rgba(185, 28, 28, 0.09)", "$", ".2f", "dram_spot", "DDR4 16Gb (2Gx8) 3200"),
        "nand_512gb_tlc": ("NAND 512Gb TLC 웨이퍼", "#15803d", "rgba(21, 128, 61, 0.09)", "$", ".2f", "nand_wafer", "512Gb TLC"),
        "dxi": ("DXI 반도체 종합 지수", "#1c1917", "rgba(28, 25, 23, 0.08)", "", ",.0f", "", ""),
    }
    if product_key not in meta_map:
        return None
    title_lbl, line_col, fill_col, prefix, fmt, spot_group, spot_kw = meta_map[product_key]

    by_date: dict[str, dict] = {}
    for cp in SPOT_BASELINE_CHECKPOINTS:
        by_date[cp["date"]] = dict(cp)
    for row in history or []:
        dt = str(row.get("date", "")).strip()
        if dt:
            rec = dict(row)
            rec["source"] = "DRAMeXchange LIVE"
            rec["event"] = rec.get("event", "")
            by_date[dt] = {**by_date.get(dt, {}), **rec}
    live_rec = spot_to_history_record(live_spot) if live_spot else None
    if live_rec:
        live_rec["source"] = "DRAMeXchange LIVE"
        live_rec["event"] = "최신 LIVE"
        by_date[live_rec["date"]] = {**by_date.get(live_rec["date"], {}), **live_rec}

    df = pd.DataFrame(sorted(by_date.values(), key=lambda x: x["date"]))
    if df.empty or product_key not in df.columns:
        return None
    df["dt"] = pd.to_datetime(df["date"])
    df["val"] = pd.to_numeric(df[product_key], errors="coerce")
    df = df.dropna(subset=["val"]).reset_index(drop=True)
    if len(df) < 2:
        return None

    df["ma3"] = df["val"].rolling(3, min_periods=2).mean()
    df["peak"] = df["val"].cummax()
    df["dd_pct"] = ((df["val"] / df["peak"]) - 1.0) * 100.0

    last_val = float(df["val"].iloc[-1])
    first_val = float(df["val"].iloc[0])
    ath_val = float(df["val"].max())
    ath_dd = ((last_val / ath_val) - 1.0) * 100.0 if ath_val > 0 else 0.0
    tot_ret = ((last_val / first_val) - 1.0) * 100.0 if first_val > 0 else 0.0

    val_str = f"{prefix}{last_val:{fmt}}"
    ath_str = f"{prefix}{ath_val:{fmt}}"
    last_dt = df["dt"].iloc[-1]

    # Check live daily Low~High spread for vertical wick at latest date
    live_lo, live_hi, live_chg = None, None, ""
    if live_spot and spot_group and spot_kw:
        hit = _find_item(live_spot.get(spot_group, []), spot_kw)
        if hit:
            live_lo = _parse_float(hit.get("low"))
            live_hi = _parse_float(hit.get("high"))
            live_chg = str(hit.get("change", ""))

    y_min_vals = [float(df["val"].min())]
    y_max_vals = [ath_val]
    if live_lo is not None:
        y_min_vals.append(live_lo)
    if live_hi is not None:
        y_max_vals.append(live_hi)
    y_lo, y_hi = min(y_min_vals), max(y_max_vals)
    y_pad = max((y_hi - y_lo) * 0.11, 1.0 if not prefix else 0.5)

    dd_min = min(-25.0, float(df["dd_pct"].min()) - 4.0)
    chg_badge = f" · 전일비 {live_chg}" if live_chg else ""
    src_list = df["source"].fillna("TrendForce 기준점").tolist()
    evt_list = df["event"].fillna("").tolist()
    custom_main = list(zip(df["dd_pct"].round(1), src_list, evt_list))

    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.09,
        row_heights=[0.66, 0.34],
        subplot_titles=(
            f"{title_lbl} · 현재 {val_str} (고점 대비 {ath_dd:.1f}% · 기간 {tot_ret:+.0f}%{chg_badge})",
            "사이클 고점 대비 낙폭 (Drawdown %)",
        ),
    )

    # Row 1: Stock-style filled area price line + 3-point trend line
    marker_colors = [
        "#15803d" if s == "DRAMeXchange LIVE" else line_col for s in src_list
    ]
    marker_sizes = [10 if s == "DRAMeXchange LIVE" else 5.5 for s in src_list]

    fig.add_trace(
        go.Scatter(
            x=df["dt"],
            y=df["val"],
            name=title_lbl,
            mode="lines+markers",
            line=dict(color=line_col, width=2.6),
            marker=dict(size=marker_sizes, color=marker_colors, line=dict(color="#ffffff", width=1.2)),
            fill="tozeroy",
            fillcolor=fill_col,
            customdata=custom_main,
            hovertemplate=(
                f"{prefix}%{{y:{fmt}}} (고점대비 %{{customdata[0]:+.1f}}%)<br>"
                "출처: %{customdata[1]} %{customdata[2]}<extra>" + title_lbl + "</extra>"
            ),
        ),
        row=1,
        col=1,
    )
    fig.add_trace(
        go.Scatter(
            x=df["dt"],
            y=df["ma3"],
            name="추세선 (3구간 평균)",
            mode="lines",
            line=dict(color="#ff9500", width=1.5, dash="dash"),
            hovertemplate=f"{prefix}%{{y:{fmt}}}<extra>추세선</extra>",
        ),
        row=1,
        col=1,
    )

    # Optional vertical wick for latest session Low ~ High spread
    if live_lo is not None and live_hi is not None and live_hi > live_lo:
        fig.add_trace(
            go.Scatter(
                x=[last_dt, last_dt],
                y=[live_lo, live_hi],
                mode="lines",
                name="당일 저가~고가 범위",
                line=dict(color="rgba(21,128,61,0.55)", width=5),
                hovertemplate=f"당일 거래범위: {prefix}{live_lo:{fmt}} ~ {prefix}{live_hi:{fmt}}<extra>당일 범위</extra>",
            ),
            row=1,
            col=1,
        )

    # ATH line & current price right badge (matches NASDAQ / S&P 500 charts)
    fig.add_hline(
        y=ath_val,
        line_dash="dash",
        line_width=1.2,
        line_color="rgba(29, 29, 31, 0.35)",
        annotation_text=f" 최고점 {ath_str} ({ath_dd:.1f}%)",
        annotation_position="top left",
        annotation_font=dict(color="#6e6e73", size=11),
        row=1,
        col=1,
    )
    fig.add_hline(
        y=last_val,
        line_dash="dot",
        line_width=1.1,
        line_color=line_col,
        annotation_text=f" {val_str} ",
        annotation_position="bottom right",
        annotation_font=dict(color="#ffffff", size=11),
        annotation_bgcolor=line_col,
        row=1,
        col=1,
    )

    # Highlight key event callouts (sparse, non-overlapping)
    for _, row in df.iterrows():
        ev = str(row.get("event", "") or "")
        if ev and ev not in ("최신 LIVE",):
            fig.add_annotation(
                x=row["dt"],
                y=row["val"],
                text=ev,
                showarrow=True,
                arrowhead=0,
                arrowcolor="rgba(28,25,23,0.28)",
                ax=0,
                ay=-22,
                font=dict(size=9.5, color="#57534e"),
                bgcolor="rgba(255,255,255,0.82)",
                bordercolor="rgba(28,25,23,0.12)",
                borderwidth=1,
                borderpad=2,
                row=1,
                col=1,
            )

    # Row 2: Drawdown %
    fig.add_trace(
        go.Scatter(
            x=df["dt"],
            y=df["dd_pct"],
            name="낙폭(%)",
            mode="lines",
            line=dict(color="#d70015", width=1.9),
            fill="tozeroy",
            fillcolor="rgba(215, 0, 21, 0.09)",
            hovertemplate="%{y:.1f}%<extra>고점 대비 낙폭</extra>",
        ),
        row=2,
        col=1,
    )
    fig.add_hline(y=-10, line_dash="dot", line_width=1.0, line_color="#c96a00", annotation_text=" -10% 조정", annotation_font=dict(color="#c96a00", size=10), row=2, col=1)
    fig.add_hline(y=-20, line_dash="dot", line_width=1.0, line_color="#d70015", annotation_text=" -20% 약세", annotation_font=dict(color="#d70015", size=10), row=2, col=1)

    x_left = df["dt"].iloc[0] - pd.Timedelta(days=12)
    x_right = df["dt"].iloc[-1] + pd.Timedelta(days=20)
    fig.update_yaxes(
        range=[max(0.0, y_lo - y_pad), y_hi + y_pad],
        tickprefix=prefix,
        tickformat=fmt,
        side="right",
        automargin=True,
        gridcolor="rgba(0,0,0,0.06)",
        tickfont=dict(color="#6e6e73", size=11),
        row=1,
        col=1,
    )
    fig.update_yaxes(
        range=[dd_min, 2.0],
        ticksuffix="%",
        side="right",
        automargin=True,
        gridcolor="rgba(0,0,0,0.06)",
        tickfont=dict(color="#6e6e73", size=11),
        row=2,
        col=1,
    )
    fig.update_xaxes(
        range=[x_left, x_right],
        tickformat="%Y.%m",
        hoverformat="%Y.%m.%d",
        tickformatstops=[
            dict(dtickrange=[None, 86400000 * 35], value="%y.%m.%d"),
            dict(dtickrange=[86400000 * 35, None], value="%Y.%m"),
        ],
        automargin=True,
        gridcolor="rgba(0,0,0,0.04)",
        tickfont=dict(color="#6e6e73", size=11),
    )
    for ann in fig.layout.annotations:
        if ann.font is None or ann.font.color is None:
            ann.font = dict(color="#1d1d1f", size=13)

    fig.update_layout(
        height=540,
        margin=dict(l=30, r=76, t=72, b=28),
        paper_bgcolor="#faf9f6",
        plot_bgcolor="#f5f2ec",
        font=dict(color="#1d1d1f", family="-apple-system, BlinkMacSystemFont, Pretendard, sans-serif", size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.03, xanchor="left", x=0.0, bgcolor="rgba(255,255,255,0)", font=dict(color="#6e6e73", size=12)),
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
    fig.update_xaxes(
        tickformat="%Y.%m",
        hoverformat="%Y.%m.%d",
        tickformatstops=[
            dict(dtickrange=[None, 86400000 * 35], value="%y.%m.%d"),
            dict(dtickrange=[86400000 * 35, None], value="%Y.%m"),
        ],
        automargin=True,
        gridcolor="rgba(0,0,0,0.04)",
        tickfont=dict(color="#6e6e73", size=11),
    )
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
