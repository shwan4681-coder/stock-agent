"""연간 수익률 정리: S&P 500 상·하위 10종목, ETF 상·하위 5개, 주요 지수, 빅테크.

수익률은 전년 마지막 종가 → 그해 마지막 종가의 가격 변동(분할 반영, 배당 제외)이다.
"""

from __future__ import annotations

import csv
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st
import yfinance as yf

from market_leaders import ALL_BAROMETER_ETFS, EXTRA_KR_NAMES
from monopoly_screener import MONOPOLY_UNIVERSE, US_TOP_MCAP_CATALOG
from ui_components import _compact_html

REVIEW_REV = "y2_spinoff"
FIRST_YEAR = 2026  # 종목 목록(sp500_list.csv)이 2026년 말 기준이라 그 이전 해는 제공하지 않는다

# 회사를 떼어 내 주가가 내려간 종목. 주주는 새 회사 주식도 받았으므로 가격만 보면 손실이 부풀려진다
SPINOFFS = {2026: {"APTV": "앱티브", "HON": "허니웰", "FDX": "페덱스"}}

SECTOR_KR = {
    "Information Technology": "IT", "Health Care": "헬스케어", "Financials": "금융", "Consumer Discretionary": "임의소비재",
    "Communication Services": "커뮤니케이션", "Industrials": "산업재", "Consumer Staples": "필수소비재", "Energy": "에너지",
    "Utilities": "유틸리티", "Real Estate": "부동산", "Materials": "소재",
}
KR_NAMES = {
    "MRNA": "모더나", "SNDK": "샌디스크", "DELL": "델 테크놀로지스", "OKTA": "옥타", "FICO": "페어아이작", "INTU": "인튜이트",
    "STX": "시게이트", "WDC": "웨스턴디지털", "BE": "블룸에너지", "VLO": "발레로에너지", "MPC": "마라톤페트롤리엄",
    "SN": "샤크닌자", "TTD": "트레이드데스크", "PSX": "필립스66", "CIEN": "시에나", "LITE": "루멘텀", "COHR": "코히런트",
    "CHTR": "차터 커뮤니케이션스", "IT": "가트너", "GDDY": "고대디", "EPAM": "EPAM 시스템즈", "CSGP": "코스타그룹", "FIS": "피델리티 내셔널 인포메이션(FIS)", "CRWD": "크라우드스트라이크",
    "HPE": "휴렛팩커드 엔터프라이즈", "TWLO": "트윌리오", "ILMN": "일루미나", "VRT": "버티브", "RDDT": "레딧", "LULU": "룰루레몬", "BSX": "보스턴 사이언티픽", "PODD": "인슐렛", "NKE": "나이키", "CVNA": "카바나",
}
BIG_TECH = [
    ("NVDA", "엔비디아"), ("AAPL", "애플"), ("MSFT", "마이크로소프트"), ("GOOGL", "알파벳"), ("AMZN", "아마존"),
    ("META", "메타"), ("TSLA", "테슬라"), ("AVGO", "브로드컴"),
]
INDEXES = [
    ("^GSPC", "S&P 500"), ("^NDX", "나스닥100"), ("^IXIC", "나스닥 종합"), ("^DJI", "다우존스"), ("^RUT", "러셀2000"),
    ("^SOX", "필라델피아 반도체"), ("^KS11", "코스피"), ("^KQ11", "코스닥"), ("^N225", "일본 닛케이225"),
    ("^HSI", "홍콩 항셍"), ("000001.SS", "중국 상하이종합"), ("^STOXX50E", "유로스톡스50"),
]
ASSETS = [("GC=F", "금"), ("CL=F", "WTI 원유"), ("BTC-USD", "비트코인"), ("KRW=X", "달러/원 환율")]
MY_ETFS = [("QQQM", "나스닥100"), ("QLD", "나스닥100 2배")]


def _constituents() -> list[dict]:
    with (Path(__file__).parent / "sp500_list.csv").open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _returns(close: pd.DataFrame, year: int) -> tuple[dict[str, float], dict[str, pd.Timestamp]]:
    """종목별 그해 수익률(%)과 마지막 종가 날짜. 전년 말 가격이 없는 종목(그해 상장)은 뺀다."""
    start, end = pd.Timestamp(year - 1, 12, 31), pd.Timestamp(year, 12, 31)
    rets, asof = {}, {}
    for sym in close.columns:
        s = close[sym].dropna()
        base, cur = s[s.index <= start], s[(s.index > start) & (s.index <= end)]
        if base.empty or cur.empty or (start - base.index[-1]).days > 10 or base.iloc[-1] <= 0:
            continue
        rets[sym] = float(cur.iloc[-1] / base.iloc[-1] - 1.0) * 100.0
        asof[sym] = cur.index[-1]
    return rets, asof


def _download(tickers: list[str], year: int) -> pd.DataFrame:
    close = yf.download(
        tickers, start=f"{year - 1}-12-15", end=f"{year + 1}-01-01", interval="1d", auto_adjust=False, progress=False
    )["Close"]
    if getattr(close.index, "tz", None) is not None:
        close.index = close.index.tz_localize(None)
    return close


@st.cache_data(ttl=21600, show_spinner=False)
def scan_year_review(year: int, rev: str = REVIEW_REV) -> dict:
    _ = rev
    members = _constituents()
    stocks = [m["symbol"] for m in members]
    etfs = list(ALL_BAROMETER_ETFS)
    other = [s for group in (INDEXES, ASSETS, MY_ETFS, BIG_TECH) for s, _n in group]
    tickers = sorted(set(stocks + etfs + other))
    rets, asof = _returns(_download(tickers, year), year)
    missing = [t for t in tickers if t not in rets]
    if missing:  # 일시적으로 빠진 종목만 한 번 더 받는다
        r2, a2 = _returns(_download(missing, year), year)
        rets.update(r2)
        asof.update(a2)
    last = asof.get("^GSPC")
    # 중간에 거래가 멈춘 종목은 그해 수익률이 아니므로 뺀다
    ranked = sorted(
        ({**m, "ret": rets[m["symbol"]]} for m in members
         if m["symbol"] in rets and m["symbol"] not in SPINOFFS.get(year, {}) and last is not None and (last - asof[m["symbol"]]).days <= 5),
        key=lambda r: -r["ret"],
    )
    if len(ranked) < 450:
        raise ValueError(f"S&P 500 시세가 {len(ranked)}종목만 내려왔습니다")
    etf_rows = sorted(
        ({"symbol": e, "name": ALL_BAROMETER_ETFS[e]["name_kr"], "ret": rets[e]} for e in etfs if e in rets),
        key=lambda r: -r["ret"],
    )
    spx = rets["^GSPC"]

    def pick(group: list[tuple[str, str]], sort: bool = True) -> list[dict]:
        rows = [{"symbol": s, "name": n, "ret": rets[s]} for s, n in group if s in rets]
        return sorted(rows, key=lambda r: -r["ret"]) if sort else rows

    vals = pd.Series([r["ret"] for r in ranked])
    return {
        "year": year,
        "asof": last,
        "count": len(ranked),
        "excluded": [s for s in stocks if s not in {r["symbol"] for r in ranked}],
        "up": int((vals > 0).sum()),
        "beat": int((vals > spx).sum()),
        "median": float(vals.median()),
        "spx": spx,
        "top10": ranked[:10],
        "worst10": ranked[::-1][:10],
        "etf_top5": etf_rows[:5],
        "etf_worst5": etf_rows[::-1][:5],
        "my_etfs": pick(MY_ETFS, sort=False),
        "indexes": pick(INDEXES),
        "assets": pick(ASSETS),
        "bigtech": pick(BIG_TECH),
    }


def available_years() -> list[int]:
    """첫 거래일 종가가 나온 해까지. 새해 1월 4일(미국 기준)부터 그해를 보여 준다."""
    us_now = datetime.now(timezone(timedelta(hours=-5)))
    latest = us_now.year if us_now.timetuple().tm_yday >= 5 else us_now.year - 1
    return list(range(max(latest, FIRST_YEAR), FIRST_YEAR - 1, -1))


def _kr(row: dict) -> str:
    s = row["symbol"]
    name = KR_NAMES.get(s) or EXTRA_KR_NAMES.get(s)
    if not name and s in US_TOP_MCAP_CATALOG:
        name = US_TOP_MCAP_CATALOG[s][0]
    if not name and s in MONOPOLY_UNIVERSE:
        name = MONOPOLY_UNIVERSE[s]["name_kr"]
    return name or row["name"]


def _rows(rows: list[dict], numbered: bool = False, stock: bool = False) -> str:
    if not rows:
        return '<div style="font-size:0.78rem; color:#78716c;">시세를 받지 못했습니다.</div>'
    # 1위가 압도적으로 커도 나머지 막대가 보이도록 제곱근 비율로 그린다
    peak = max(abs(r["ret"]) for r in rows) or 1.0
    out = []
    for i, r in enumerate(rows, 1):
        up = r["ret"] >= 0
        col, bar = ("#15803d", "rgba(21,128,61,0.16)") if up else ("#b91c1c", "rgba(220,38,38,0.14)")
        width = max(2.0, (abs(r["ret"]) / peak) ** 0.5 * 100.0)
        name = escape(_kr(r) if stock else r["name"])
        code = "" if any(c in r["symbol"] for c in "^=") or r["symbol"] in ("000001.SS", "BTC-USD") else escape(r["symbol"])
        sub = code + (f' · {SECTOR_KR.get(r["sector"], r["sector"])}' if stock else "")
        num = f'<span style="font-size:0.74rem; font-weight:800; color:#78716c; min-width:20px;">{i}</span>' if numbered else ""
        out.append(
            '<div style="position:relative; display:flex; justify-content:space-between; align-items:center; gap:8px; padding:7px 10px; border-radius:8px; overflow:hidden; background:rgba(28,25,23,0.025); margin-bottom:5px;">'
            f'<div style="position:absolute; left:0; top:0; bottom:0; width:{width:.1f}%; background:{bar};"></div>'
            f'<div style="position:relative; display:flex; align-items:baseline; gap:6px; min-width:0;">{num}'
            f'<b style="font-size:0.82rem; color:#1c1917;">{name}</b>'
            f'<span style="font-size:0.70rem; color:#57534e;">{sub}</span></div>'
            f'<b style="position:relative; font-size:0.84rem; color:{col}; font-variant-numeric:tabular-nums; white-space:nowrap;">{r["ret"]:+.1f}%</b>'
            "</div>"
        )
    return "".join(out)


def _card(title: str, body: str) -> str:
    return (
        '<div style="background:#ffffff; border:1px solid rgba(28,25,23,0.09); border-radius:14px; padding:13px 14px;">'
        f'<div style="font-size:0.90rem; font-weight:800; color:#1c1917; margin-bottom:9px;">{title}</div>{body}</div>'
    )


def render_year_review_html(d: dict) -> str:
    y = d["year"]
    done = d["asof"].year == y and d["asof"].month == 12 and d["asof"].day >= 29
    label = f"{y}년 1년 수익률" if done else f"{y}년 올해 수익률 (진행 중)"
    spun = SPINOFFS.get(y)
    spin = f" 회사를 분할해 가격만으로 비교할 수 없는 {'·'.join(spun.values())}도 순위에서 뺐습니다." if spun else ""
    grid = "display:grid; grid-template-columns:repeat(auto-fit, minmax(min(330px, 100%), 1fr)); gap:12px; align-items:start; margin-bottom:12px;"
    sub = '<div style="font-size:0.74rem; font-weight:700; color:#78716c; margin:10px 0 6px 0;">{}</div>'
    index_body = _rows(d["indexes"]) + sub.format("함께 볼 자산") + _rows(d["assets"])
    etf_top = _rows(d["etf_top5"], numbered=True) + sub.format("📌 내 전략 ETF") + _rows(d["my_etfs"])
    return _compact_html(f"""
    <div class="glass-card" style="padding:18px 20px; margin:6px 0 14px 0;">
      <div style="font-size:1.05rem; font-weight:800; color:#1c1917;">🏁 {label} 정리</div>
      <div style="font-size:0.76rem; color:#78716c; margin:3px 0 10px 0;">{y - 1}년 마지막 종가 → {d["asof"]:%Y-%m-%d} 종가 · 배당 제외</div>
      <div style="font-size:0.82rem; color:#292524; line-height:1.7; background:rgba(28,25,23,0.04); border-radius:10px; padding:10px 13px; margin-bottom:14px;">
        S&amp;P 500은 <b>{d["spx"]:+.1f}%</b>. {d["count"]}종목 중 <b>{d["up"]}개</b>가 올랐고, 지수보다 더 오른 종목은 <b>{d["beat"]}개({d["beat"] / d["count"] * 100:.0f}%)</b>입니다. 딱 가운데 종목의 수익률은 <b>{d["median"]:+.1f}%</b>입니다.
      </div>
      <div style="{grid}">
        {_card("1. 수익률 Top 10 (S&amp;P 500)", _rows(d["top10"], numbered=True, stock=True))}
        {_card("2. 수익률 Top 5 (섹터·테마 ETF)", etf_top)}
      </div>
      <div style="{grid}">
        {_card("3. 수익률 Worst 10 (S&amp;P 500)", _rows(d["worst10"], numbered=True, stock=True))}
        {_card("4. 수익률 Worst 5 (섹터·테마 ETF)", _rows(d["etf_worst5"], numbered=True))}
      </div>
      <div style="{grid} margin-bottom:0;">
        {_card("5. 주요 시장지수", index_body)}
        {_card("6. 주요 빅테크", _rows(d["bigtech"]))}
      </div>
      <div style="font-size:0.73rem; color:#78716c; line-height:1.65; margin-top:12px;">지금 S&amp;P 500에 있는 종목으로 계산해, 그해 중간에 빠진 종목은 없고 새로 들어온 종목은 1년 전체 수익률로 넣었습니다. 그해 상장하거나 분할돼 전년 말 가격이 없는 종목은 뺐습니다.{spin} 지수는 각 나라 통화 기준입니다. 막대 길이는 큰 값을 줄여 그렸으니 크기는 숫자로 비교하세요.</div>
    </div>
    """)
