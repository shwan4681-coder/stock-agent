"""Holdings of the VanEck Morningstar Wide Moat fund (ticker MOAT) for the 주식발굴 tab.

The fund holds US companies that Morningstar rates "wide moat" and considers cheap; the list changes every quarter.
Source: the fund company's own daily holdings file, asked at most twice a day. When that site does not answer, the copy
saved in moat_fund.json is used and the page says so. `python moat_fund.py` refreshes that copy.
Every holding gets the same monopoly score, fair value and buy signal as the curated 30 (monopoly_screener). Holdings
that are also in the curated 30 reuse that view's result, so one stock never shows two different signals. Phone alerts
keep watching only the curated 30.
"""

from __future__ import annotations

import io
import json
import re
import time
import xml.etree.ElementTree as ET
import zipfile
from concurrent.futures import ThreadPoolExecutor, wait
from pathlib import Path
from typing import Callable

import requests
import streamlit as st

import monopoly_screener as ms  # used through the module, so a reloaded screener is picked up
import swr_cache

FUND_REV = "f1_moat_holdings"
FUND_PAGE_URL = "https://www.vaneck.com/us/en/investments/morningstar-wide-moat-etf-moat/holdings/"
HOLDINGS_FILE_URL = "https://www.vaneck.com/us/en/investments/morningstar-wide-moat-etf-moat/downloads/holdings/"
SAVED_FILE = Path(__file__).resolve().parent / "moat_fund.json"
SCAN_TTL = 7200
RETRY_AFTER = 180  # seconds to wait after a failed scan, so an outage does not start a new one on every click
_HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; StockAgentDashboard/1.0)"}
_XL = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"

# Korean names for holdings outside the app's own lists; a stock missing here simply shows its English name
NAMES_KR: dict[str, str] = {
    "ABNB": "에어비앤비", "ADI": "아날로그 디바이스", "ADSK": "오토데스크", "AMAT": "어플라이드 머티어리얼즈", "APH": "암페놀",
    "AZO": "오토존", "BA": "보잉", "BF-B": "브라운포맨", "BMY": "브리스톨 마이어스 스큅", "BR": "브로드리지", "CLX": "클로락스",
    "CMG": "치폴레", "CPRT": "코파트", "DHR": "다나허", "DPZ": "도미노피자", "EL": "에스티로더", "ENTG": "엔테그리스",
    "GEHC": "GE 헬스케어", "GWRE": "가이드와이어", "HII": "헌팅턴 잉걸스", "HONA": "하니웰 에어로스페이스", "HSY": "허쉬",
    "JKHY": "잭 헨리", "KVUE": "켄뷰", "LMT": "록히드마틴", "LOW": "로우스", "LPLA": "LPL 파이낸셜", "LRCX": "램리서치",
    "MAS": "마스코", "MCHP": "마이크로칩 테크놀로지", "MDLZ": "몬델리즈", "MKC": "맥코믹", "MPWR": "모놀리식 파워 시스템즈",
    "MSI": "모토로라 솔루션스", "NKE": "나이키", "NOC": "노스롭그루먼", "NXPI": "NXP 반도체", "OTIS": "오티스", "ROL": "롤린스",
    "SCHW": "찰스 슈왑", "STZ": "콘스텔레이션 브랜즈", "TDG": "트랜스다임", "TER": "테라다인", "TSCO": "트랙터 서플라이",
    "TYL": "타일러 테크놀로지스", "VEEV": "비바 시스템즈", "VYLR": "Vylor (종자 회사)", "ZBH": "짐머 바이오메트", "ZTS": "조에티스",
}
_SECTOR_FIX = {"VYLR": "소재"}  # Yahoo still files this new seed company under financial shell companies


# ---------------------------------------------------------------- The list itself
def parse_holdings(blob: bytes) -> dict | None:
    """{"as_of", "stocks": [{"symbol", "name", "weight"}]} from the fund company's XLSX, or None if it looks wrong."""
    if len(blob) > 3_000_000:
        return None
    try:
        book = zipfile.ZipFile(io.BytesIO(blob))
        shared = ["".join(t.text or "" for t in si.iter(f"{_XL}t")) for si in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        rows: list[dict[str, str]] = []
        for row in ET.fromstring(book.read("xl/worksheets/sheet1.xml")).iter(f"{_XL}row"):
            cells: dict[str, str] = {}
            for pos, c in enumerate(row.iter(f"{_XL}c")):
                col = re.sub(r"\d", "", c.get("r") or "") or chr(65 + pos)
                val = c.findtext(f"{_XL}v") or ""
                cells[col] = (shared[int(val)] if c.get("t") == "s" and val else val).strip()
            rows.append(cells)
    except (zipfile.BadZipFile, KeyError, ET.ParseError, ValueError, IndexError):
        return None

    day = next((m for r in rows[:5] for v in r.values() if (m := re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})", v))), None)
    head = next((r for r in rows if {"Ticker", "Asset Class", "% of Net Assets"} <= set(r.values())), None)
    if day is None or head is None:
        return None
    at = {title: col for col, title in head.items()}
    stocks = []
    for r in rows[rows.index(head) + 1:]:
        ticker, weight = r.get(at["Ticker"], ""), r.get(at["% of Net Assets"], "").rstrip("%")
        if r.get(at["Asset Class"]) != "Stock" or not re.fullmatch(r"[A-Z][A-Z0-9./-]{0,7}", ticker):
            continue
        try:
            stocks.append({"symbol": re.sub(r"[./]", "-", ticker), "name": re.sub(r"[<>]", "", r.get(at.get("Holding Name", ""), ticker)), "weight": float(weight)})
        except ValueError:
            continue
    if not 25 <= len(stocks) <= 150 or not 85.0 <= sum(s["weight"] for s in stocks) <= 102.0:
        return None
    return {"as_of": f"{day[3]}-{int(day[1]):02d}-{int(day[2]):02d}", "stocks": stocks}


def _download() -> dict | None:
    try:
        resp = requests.get(HOLDINGS_FILE_URL, headers=_HEADERS, timeout=12)
    except requests.RequestException:
        return None
    return parse_holdings(resp.content) if resp.status_code == 200 else None


def load_saved() -> dict:
    return json.loads(SAVED_FILE.read_text(encoding="utf-8"))


_MEMO: dict = {"at": 0.0, "fresh": False, "data": None}


def load_holdings() -> dict:
    """Newest list known: asked from the fund company at most twice a day (every 30 minutes while it does not answer)."""
    if _MEMO["data"] and time.time() - _MEMO["at"] < (43200 if _MEMO["fresh"] else 1800):
        return _MEMO["data"]
    found = _download()
    if found:
        data = {**found, "live": True}
    else:
        data = _MEMO["data"] or {**load_saved(), "live": False}
    _MEMO.update(at=time.time(), fresh=bool(found), data=data)
    return data


# ---------------------------------------------------------------- Every holding with the app's own analysis
def _display_name(holding: dict) -> str:
    sym = holding["symbol"]
    if sym in ms.MONOPOLY_UNIVERSE:
        return ms.MONOPOLY_UNIVERSE[sym]["name_kr"]
    return NAMES_KR.get(sym) or ms.US_TOP_MCAP_CATALOG.get(sym, (holding["name"],))[0]


def _label(stock: dict, holding: dict) -> dict:
    """Names and the small line under the company, for the table."""
    curated = holding["symbol"] in ms.MONOPOLY_UNIVERSE
    sector = _SECTOR_FIX.get(holding["symbol"]) or ms._SECTOR_EN_TO_KR.get(stock["sector"], stock["sector"])
    what = f'👑 {stock["moat_type"]}' if curated else sector
    return {
        **stock,
        "name_kr": _display_name(holding),
        "sector": sector,
        "fund_weight": holding["weight"],
        "in_monopoly": curated,
        "sub_label": f'{what} · 펀드 비중 {holding["weight"]:.1f}%',
    }


def _curated_now(may_wait: bool) -> dict[str, dict]:
    """The curated 30 exactly as the first view shows them ({} when that scan failed, or is not ready and may_wait is off)."""
    kw = {"schema_v": ms.SCREENER_SCHEMA_V}
    if not may_wait and swr_cache.age(ms.scan_monopoly_universe, **kw)[0] is None:
        return {}
    try:
        rows = swr_cache.get(ms.scan_monopoly_universe, ttl=1800, max_stale=21600, **kw)
    except Exception:
        return {}
    return {s["symbol"]: s for s in rows}


def _sorted(stocks: list[dict]) -> list[dict]:
    order = {"strong_buy": 0, "accumulate": 1, "watch": 2, "filtered": 3}
    return sorted(stocks, key=lambda s: (order.get(s["signal_code"], 9), -s["moat_score"], -s["buy_points"]))


def scan_moat_fund(rev: str = FUND_REV) -> dict:
    """{"as_of", "live", "stocks": analysed holdings, "missing": holdings whose prices did not load}"""
    _ = rev
    fund = load_holdings()
    held = {h["symbol"]: h for h in fund["stocks"]}
    curated = _curated_now(may_wait=True)
    stocks = [_label(curated[sym], h) for sym, h in held.items() if sym in curated]
    pool = ThreadPoolExecutor(max_workers=6)
    jobs = {pool.submit(ms.analyze_single_stock, sym): sym for sym in held if sym not in curated}
    done, _late = wait(jobs, timeout=150)
    pool.shutdown(wait=False, cancel_futures=True)
    stocks += [_label(f.result(), held[jobs[f]]) for f in done if f.exception() is None]
    if len(stocks) < 0.6 * len(held):
        raise RuntimeError(f"보유 종목 {len(held)}곳 중 {len(stocks)}곳만 분석했습니다")  # keeps an older complete scan
    seen = {s["symbol"] for s in stocks}
    return {"as_of": fund["as_of"], "live": fund["live"], "stocks": _sorted(stocks), "missing": [h for h in fund["stocks"] if h["symbol"] not in seen]}


# ---------------------------------------------------------------- Page
def _render_cards(data: dict) -> str:
    stocks = data["stocks"]
    high = sum(1 for s in stocks if s["moat"]["score"] is not None and s["moat"]["score"] >= 80)
    strong = sum(1 for s in stocks if s["signal_code"] == "strong_buy")
    buys = strong + sum(1 for s in stocks if s["signal_code"] == "accumulate")
    both = sum(1 for s in stocks if s["in_monopoly"])
    when = f'{data["as_of"]} 기준 · {"운용사 파일에서 자동 갱신" if data["live"] else "저장해 둔 명단"}'
    cards = (
        ("펀드 보유 종목", "MOAT", "#6e6e73", f'{len(stocks) + len(data["missing"])}종목', "#1d1d1f", when),
        ("독점 점수 80점 이상", "10년 평균", "#6e6e73", f"{high}종목", "#0071e3", "앱의 독점주 30과 같은 채점"),
        ("매수 · 분할매수 신호", f"강력 {strong}개", "#1d8f34", f"{buys}종목", "#1d8f34", "독점 점수 72점↑ · 조정/과매도/저PEG"),
        ("앱 독점주 30과 겹침", "👑", "#6e6e73", f"{both}종목", "#c96a00", "두 명단에 모두 있는 회사"),
    )
    return ms._compact_html(
        '<div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(210px, 1fr)); gap:14px; margin:10px 0 18px 0;">'
        + "".join(
            f'<div class="glass-card" style="padding:18px 20px;">'
            f'<div class="card-kicker"><span>{title}</span><span class="ticker-badge" style="color:{badge_col};">{badge}</span></div>'
            f'<div style="font-size:1.85rem; font-weight:700; color:{col}; margin:6px 0 2px 0; letter-spacing:-0.03em; font-variant-numeric:tabular-nums;">{value}</div>'
            f'<div style="font-size:0.78rem; color:#6e6e73;">{sub}</div></div>'
            for title, badge, badge_col, value, col, sub in cards
        )
        + "</div>"
    )


def _render_plain_list() -> None:
    """Names and weights only, when prices cannot be loaded at all."""
    fund = load_holdings()
    st.warning("시세를 불러오지 못해 보유 명단만 보여드립니다. 잠시 뒤 다시 열어 주세요.")
    st.dataframe(
        [{"티커": h["symbol"], "기업명": _display_name(h), "펀드 비중": f'{h["weight"]:.2f}%'} for h in fund["stocks"]],
        width="stretch",
        hide_index=True,
    )
    st.caption(f'기준일 {fund["as_of"]} · 출처: VanEck')


_FAILED = {"at": 0.0}


def render_moat_fund_view(show_detail: Callable[..., None], show_freshness: Callable[..., None]) -> None:
    data = None
    if swr_cache.age(scan_moat_fund, rev=FUND_REV)[0] is not None or time.time() - _FAILED["at"] > RETRY_AFTER:
        with st.spinner("모닝스타 '넓은 해자' 펀드의 보유 종목을 모두 분석하는 중... (처음 한 번만 1분 안팎)"):
            try:
                data = swr_cache.get(scan_moat_fund, ttl=SCAN_TTL, max_stale=86400, rev=FUND_REV)
            except Exception:
                _FAILED["at"] = time.time()
    if data is None:
        _render_plain_list()
        return
    show_freshness(scan_moat_fund, rev=FUND_REV)
    curated = _curated_now(may_wait=False)
    stocks = _sorted([
        _label(curated[s["symbol"]], {"symbol": s["symbol"], "name": s["name_kr"], "weight": s["fund_weight"]}) if s["symbol"] in curated else s
        for s in data["stocks"]
    ])
    data = {**data, "stocks": stocks}
    st.markdown(_render_cards(data), unsafe_allow_html=True)

    with st.expander("📖 이 명단은 무엇인가요? (쉬운 설명)", expanded=False):
        st.markdown(
            "- **무엇**: 투자 평가사 모닝스타가 경쟁 우위가 20년 이상 갈 것으로 본('넓은 해자') 미국 상장 기업 가운데, 적정가에 비해 싼 곳을 분기마다 골라 담는 펀드(티커 MOAT)의 보유 명단 전체입니다.\n"
            "- **명단에 없다고 해자가 없는 것은 아닙니다**: 해자가 넓어도 주가가 비싸지면 빠집니다.\n"
            "- **'넓은 해자'와 '독점'은 다릅니다**: 브랜드나 싼 원가로 이기는 회사도 들어 있습니다. 가격을 스스로 정할 힘이 있는지는 표의 **독점 점수**로 확인하세요.\n"
            "- **독점 점수 · 적정가 · 신호**: 모닝스타의 평가가 아니라 이 앱이 독점주 30과 똑같은 기준으로 계산한 값입니다. 은행과 보험은 점수를 매기지 않습니다.\n"
            "- **👑 표시**: 앱의 독점주 30에도 있는 회사입니다. 휴대폰 알림은 지금처럼 독점주 30만 확인합니다.\n"
            f"- **출처**: [운용사 VanEck의 보유 종목 페이지]({FUND_PAGE_URL})"
        )

    left, right = st.columns([3.8, 0.7], gap="small")
    with left:
        choice = st.radio(
            "넓은 해자 펀드 필터",
            options=["전체", "독점 점수 80점↑", "🟢 강력 매수만", "🔵 매수·분할매수", "👑 독점주 30과 겹침", "펀드 비중 순"],
            horizontal=True,
            label_visibility="collapsed",
            key="moat_fund_filter",
        )
    with right:
        if st.button("🔄 새로고침", width="stretch", key="moat_fund_refresh"):
            swr_cache.clear(scan_moat_fund)
            st.rerun()

    view = list(stocks)
    if "80점" in choice:
        view = [s for s in view if s["moat"]["score"] is not None and s["moat"]["score"] >= 80]
    elif "강력 매수만" in choice:
        view = [s for s in view if s["signal_code"] == "strong_buy"]
    elif "매수·분할매수" in choice:
        view = [s for s in view if s["signal_code"] in ("strong_buy", "accumulate")]
    elif "겹침" in choice:
        view = [s for s in view if s["in_monopoly"]]
    elif "비중 순" in choice:
        view.sort(key=lambda s: -s["fund_weight"])
    table = ms.render_monopoly_table_html(
        view,
        title="모닝스타 넓은 해자 펀드 보유 종목",
        first_col="기업 · 업종 · 펀드 비중",
        order="펀드 비중 순" if "비중 순" in choice else "매수 신호 우선 → 독점 점수 순",
    )
    st.markdown(table, unsafe_allow_html=True)
    if data["missing"]:
        st.caption("시세를 불러오지 못한 보유 종목: " + ", ".join(f'{_display_name(h)} ({h["symbol"]})' for h in data["missing"]))

    st.markdown('<div class="section-title">🔍 종목별 12대 기준 상세 진단 &amp; 리버스 DCF 시뮬레이터</div>', unsafe_allow_html=True)
    by_symbol = {s["symbol"]: s for s in stocks}

    def option_text(sym: str) -> str:
        s = by_symbol[sym]
        score = f'{s["moat"]["score"]}점' if s["moat"]["score"] is not None else "점수 없음"
        return f'{s["name_kr"]} ({sym}) · 시총 {ms.format_mcap_usd(s.get("mcap_usd"))} · {s["signal"]} · {score}'

    picked = by_symbol[st.selectbox("상세 분석할 보유 종목 선택", options=list(by_symbol), format_func=option_text, index=0, key="moat_fund_pick")]
    show_detail(picked, key_prefix=f'fund_{picked["symbol"]}')


if __name__ == "__main__":
    fresh = _download()
    if fresh is None:
        raise SystemExit("보유 명단을 받지 못했습니다. 저장된 파일은 그대로 둡니다.")
    body = ",\n".join("    " + json.dumps(s, ensure_ascii=False) for s in fresh["stocks"])
    SAVED_FILE.write_text(f'{{\n  "as_of": "{fresh["as_of"]}",\n  "source": "{HOLDINGS_FILE_URL}",\n  "stocks": [\n{body}\n  ]\n}}\n', encoding="utf-8")
    print(fresh["as_of"], len(fresh["stocks"]), "stocks saved")
