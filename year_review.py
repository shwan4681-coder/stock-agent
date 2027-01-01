"""1년 수익률 정리: 최근 1년(매일 갱신) 또는 연도별 결산을 포스터 모양으로 보여 준다.

수익률은 1년 전(결산은 전년 말) 종가 대비 가격 변동(분할 반영, 배당 제외)이다.
"""

from __future__ import annotations

import csv
import io
from collections import Counter
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path

import pandas as pd
import requests
import streamlit as st
import yfinance as yf

from market_leaders import ALL_BAROMETER_ETFS, EXTRA_KR_NAMES
from monopoly_screener import MONOPOLY_UNIVERSE, US_TOP_MCAP_CATALOG
from ui_components import _compact_html

REVIEW_REV = "y4_fixed_px"
FIRST_YEAR = 2026  # 결산용 종목 목록(sp500_list.csv)이 2026년 말 기준이라 그 이전 해는 제공하지 않는다
ROLLING = 0
LIST_URL = "https://raw.githubusercontent.com/datasets/s-and-p-500-companies/main/data/constituents.csv"

# 회사를 떼어 내 주가가 내려간 종목과 그 날짜. 주주는 새 회사 주식도 받았으므로 가격만 보면 손실이 부풀려진다
SPINOFFS = {"APTV": ("앱티브", "2026-04-01"), "FDX": ("페덱스", "2026-06-01"), "HON": ("허니웰", "2026-06-29")}

# 테마: (이름, 연한 색, 진한 색)
THEMES = {
    "sec": ("보안", "#fbd5ee", "#c0268c"),
    "ai": ("AI인프라", "#fdeebf", "#d18a06"),
    "chip": ("반도체", "#dbe4ff", "#3b5bdb"),
    "sw": ("SW", "#ffe08a", "#b7791f"),
    "plat": ("플랫폼", "#d3ecfb", "#0b7bb5"),
    "fin": ("금융", "#fbe0d2", "#c2410c"),
    "fintech": ("핀테크", "#fbd3bd", "#d9480f"),
    "bio": ("헬스케어", "#d8f3d6", "#2b8a3e"),
    "med": ("의료기기", "#d3f1f2", "#0c8599"),
    "energy": ("에너지", "#d3d9e3", "#475569"),
    "power": ("전력", "#e6f4b8", "#5c940d"),
    "cons": ("소비재", "#fde2e7", "#d6336c"),
    "auto": ("자동차", "#e3dafb", "#6741d9"),
    "ind": ("산업재", "#e6e2dd", "#6b5f53"),
    "mat": ("소재", "#eddcc4", "#8d5a1e"),
    "re": ("부동산", "#e0ead9", "#54743f"),
    "tel": ("통신", "#dcdcf7", "#4c4fb0"),
}

# GICS 세부 업종 → (테마, 특징)
SUB_THEME = {
    "Advertising": ("plat", "광고"), "Aerospace & Defense": ("ind", "방산·항공"), "Agricultural & Farm Machinery": ("ind", "농기계"),
    "Agricultural Products & Services": ("cons", "곡물"), "Air Freight & Logistics": ("ind", "물류"), "Apparel Retail": ("cons", "의류유통"),
    "Apparel, Accessories & Luxury Goods": ("cons", "소비재(의류)"), "Application Software": ("sw", "SW"),
    "Asset Management & Custody Banks": ("fin", "자산운용"), "Automobile Manufacturers": ("auto", "완성차"),
    "Automotive Parts & Equipment": ("auto", "자동차 부품"), "Automotive Retail": ("auto", "자동차 유통"), "Biotechnology": ("bio", "바이오"),
    "Broadcasting": ("plat", "방송"), "Broadline Retail": ("plat", "이커머스"), "Building Products": ("ind", "건축자재"),
    "Cable & Satellite": ("tel", "케이블"), "Cargo Ground Transportation": ("ind", "육상운송"), "Casinos & Gaming": ("cons", "카지노"),
    "Commercial & Residential Mortgage Finance": ("fintech", "주택대출"), "Commodity Chemicals": ("mat", "화학"),
    "Communications Equipment": ("ai", "통신장비"), "Computer & Electronics Retail": ("cons", "전자제품 유통"),
    "Construction & Engineering": ("ind", "건설·설비"), "Construction Machinery & Heavy Transportation Equipment": ("ind", "중장비"),
    "Construction Materials": ("mat", "건자재"), "Consumer Electronics": ("cons", "전자기기"), "Consumer Finance": ("fin", "카드·대출"),
    "Consumer Staples Merchandise Retail": ("cons", "대형마트"), "Copper": ("mat", "구리"), "Data Center REITs": ("re", "데이터센터"),
    "Data Processing & Outsourced Services": ("fintech", "데이터 처리"), "Distillers & Vintners": ("cons", "주류"), "Distributors": ("cons", "유통"),
    "Diversified Banks": ("fin", "대형은행"), "Diversified Support Services": ("ind", "기업서비스"), "Electric Utilities": ("power", "전력"),
    "Electrical Components & Equipment": ("power", "전력기기"), "Electronic Components": ("ai", "전자부품"),
    "Electronic Equipment & Instruments": ("ind", "계측기기"), "Electronic Manufacturing Services": ("ai", "전자제조"),
    "Environmental & Facilities Services": ("ind", "폐기물"), "Fertilizers & Agricultural Chemicals": ("mat", "비료"),
    "Financial Exchanges & Data": ("fin", "거래소·데이터"), "Food Distributors": ("cons", "식자재"), "Food Retail": ("cons", "식료품점"),
    "Footwear": ("cons", "신발"), "Gas Utilities": ("power", "가스"), "Gold": ("mat", "금광"), "Health Care Distributors": ("bio", "의약품 유통"),
    "Health Care Equipment": ("med", "의료기기"), "Health Care Facilities": ("bio", "병원"), "Health Care REITs": ("re", "헬스케어 리츠"),
    "Health Care Services": ("bio", "의료서비스"), "Health Care Supplies": ("med", "의료용품"), "Health Care Technology": ("sw", "SW(의료)"),
    "Heavy Electrical Equipment": ("power", "발전설비"), "Home Improvement Retail": ("cons", "주택용품"), "Homebuilding": ("re", "주택건설"),
    "Homefurnishing Retail": ("cons", "가구"), "Hotel & Resort REITs": ("re", "호텔 리츠"), "Hotels, Resorts & Cruise Lines": ("cons", "여행"),
    "Household Appliances": ("cons", "소비재(가전)"), "Household Products": ("cons", "생활용품"), "Human Resource & Employment Services": ("ind", "급여·인사"),
    "IT Consulting & Other Services": ("sw", "IT서비스"), "Independent Power Producers & Energy Traders": ("power", "민간발전"),
    "Industrial Conglomerates": ("ind", "복합산업"), "Industrial Gases": ("mat", "산업가스"),
    "Industrial Machinery & Supplies & Components": ("ind", "기계"), "Industrial REITs": ("re", "물류 리츠"), "Insurance Brokers": ("fin", "보험중개"),
    "Integrated Oil & Gas": ("energy", "종합석유"), "Integrated Telecommunication Services": ("tel", "통신"),
    "Interactive Home Entertainment": ("plat", "게임"), "Interactive Media & Services": ("plat", "플랫폼"),
    "Internet Services & Infrastructure": ("sw", "인터넷 인프라"), "Investment Banking & Brokerage": ("fin", "증권"), "Leisure Products": ("cons", "완구"),
    "Life & Health Insurance": ("fin", "생명보험"), "Life Sciences Tools & Services": ("bio", "바이오 장비"), "Managed Health Care": ("bio", "건강보험"),
    "Metal, Glass & Plastic Containers": ("mat", "용기"), "Movies & Entertainment": ("plat", "엔터·콘텐츠"), "Multi-Family Residential REITs": ("re", "아파트 리츠"),
    "Multi-Sector Holdings": ("fin", "지주회사"), "Multi-Utilities": ("power", "전력·가스"), "Multi-line Insurance": ("fin", "종합보험"),
    "Office REITs": ("re", "오피스 리츠"), "Oil & Gas Equipment & Services": ("energy", "유전서비스"),
    "Oil & Gas Exploration & Production": ("energy", "석유·가스 생산"), "Oil & Gas Refining & Marketing": ("energy", "정유"),
    "Oil & Gas Storage & Transportation": ("energy", "송유관"), "Other Specialized REITs": ("re", "특수 리츠"), "Other Specialty Retail": ("cons", "전문유통"),
    "Packaged Foods & Meats": ("cons", "식품"), "Paper & Plastic Packaging Products & Materials": ("mat", "포장재"), "Passenger Airlines": ("ind", "항공사"),
    "Passenger Ground Transportation": ("plat", "차량호출"), "Personal Care Products": ("cons", "화장품·생활용품"), "Pharmaceuticals": ("bio", "제약"),
    "Property & Casualty Insurance": ("fin", "손해보험"), "Publishing": ("plat", "언론"), "Rail Transportation": ("ind", "철도"),
    "Real Estate Services": ("re", "부동산 서비스"), "Regional Banks": ("fin", "지역은행"), "Reinsurance": ("fin", "재보험"),
    "Research & Consulting Services": ("ind", "신용·데이터"), "Restaurants": ("cons", "외식"), "Retail REITs": ("re", "상가 리츠"),
    "Self-Storage REITs": ("re", "창고 리츠"), "Semiconductor Materials & Equipment": ("chip", "반도체 장비"), "Semiconductors": ("chip", "반도체"),
    "Single-Family Residential REITs": ("re", "주택 리츠"), "Soft Drinks & Non-alcoholic Beverages": ("cons", "음료"),
    "Specialized Consumer Services": ("plat", "배달"), "Specialty Chemicals": ("mat", "특수화학"), "Steel": ("mat", "철강"), "Systems Software": ("sw", "SW"),
    "Technology Distributors": ("ind", "IT유통"), "Technology Hardware, Storage & Peripherals": ("ai", "하드웨어"), "Telecom Tower REITs": ("re", "통신탑 리츠"),
    "Timber REITs": ("re", "산림 리츠"), "Tobacco": ("cons", "담배"), "Trading Companies & Distributors": ("ind", "산업재 유통"),
    "Transaction & Payment Processing Services": ("fintech", "결제"), "Water Utilities": ("power", "수도"),
    "Wireless Telecommunication Services": ("tel", "이동통신"),
}
# 업종 이름만으로는 특징이 안 드러나는 종목
SYM_THEME = {
    "MRNA": ("bio", "바이오(백신)"), "OKTA": ("sec", "사이버보안"), "PANW": ("sec", "사이버보안"), "FTNT": ("sec", "사이버보안"),
    "CRWD": ("sec", "사이버보안"), "GEN": ("sec", "사이버보안"), "FFIV": ("sec", "네트워크 보안"), "DELL": ("ai", "서버(AI)"), "HPE": ("ai", "서버(AI)"),
    "SMCI": ("ai", "서버(AI)"), "SNDK": ("ai", "메모리(AI)"), "MU": ("ai", "메모리(AI)"), "STX": ("ai", "저장장치(AI)"), "WDC": ("ai", "저장장치(AI)"),
    "NTAP": ("ai", "저장장치"), "P": ("ai", "저장장치"), "BE": ("ai", "전력(연료전지)"), "VRT": ("ai", "전력·냉각(AI)"), "LITE": ("ai", "광통신(AI)"),
    "COHR": ("ai", "광통신(AI)"), "CIEN": ("ai", "광통신(AI)"), "GLW": ("ai", "광섬유(AI)"), "ANET": ("ai", "네트워크(AI)"), "CSCO": ("ai", "네트워크"),
    "NVDA": ("chip", "AI 반도체"), "AMD": ("chip", "AI 반도체"), "AVGO": ("chip", "AI 반도체"), "MRVL": ("chip", "AI 반도체"), "INTC": ("chip", "CPU"),
    "FSLR": ("power", "태양광"), "AAPL": ("plat", "스마트폰"), "HPQ": ("ind", "PC"), "FICO": ("sw", "SW(신용점수)"), "INTU": ("sw", "SW(세무·회계)"),
    "ADBE": ("sw", "SW(디자인)"), "CRM": ("sw", "SW(고객관리)"), "NOW": ("sw", "SW(업무자동화)"), "ORCL": ("sw", "SW(클라우드)"), "MSFT": ("sw", "SW(클라우드)"),
    "PLTR": ("sw", "SW(AI 분석)"), "ADSK": ("sw", "SW(설계)"), "SNPS": ("sw", "SW(반도체 설계)"), "CDNS": ("sw", "SW(반도체 설계)"), "TWLO": ("sw", "SW(메시지)"),
    "DDOG": ("sw", "SW(모니터링)"), "IT": ("sw", "IT 리서치"), "GDDY": ("sw", "도메인"), "FIS": ("fintech", "핀테크(은행정산)"), "COIN": ("fintech", "핀테크(코인)"),
    "HOOD": ("fintech", "핀테크(증권앱)"), "PYPL": ("fintech", "핀테크(결제)"), "XYZ": ("fintech", "핀테크(결제)"), "RDDT": ("plat", "플랫폼(커뮤니티)"),
    "META": ("plat", "플랫폼(SNS)"), "GOOGL": ("plat", "플랫폼(검색)"), "GOOG": ("plat", "플랫폼(검색)"), "NFLX": ("plat", "OTT"), "CSGP": ("sw", "SW(부동산정보)"),
    "TSLA": ("auto", "전기차"), "CVNA": ("auto", "중고차"), "LLY": ("bio", "비만약"), "ISRG": ("med", "수술로봇"), "DXCM": ("med", "혈당측정"),
    "PODD": ("med", "의료기기(인슐린)"), "LULU": ("cons", "소비재(의류)"), "NKE": ("cons", "소비재(스포츠)"), "AXON": ("ind", "경찰장비"),
}
KR_NAMES = {
    "MRNA": "모더나", "SNDK": "샌디스크", "DELL": "델", "OKTA": "옥타", "FICO": "페어아이작", "INTU": "인튜이트", "PANW": "팔로알토", "FTNT": "포티넷",
    "MU": "마이크론", "STX": "시게이트", "WDC": "웨스턴디지털", "BE": "블룸에너지", "VLO": "발레로", "MPC": "마라톤페트롤리엄", "SN": "샤크닌자",
    "PSX": "필립스66", "CIEN": "시에나", "LITE": "루멘텀", "COHR": "코히런트", "CHTR": "차터", "IT": "가트너", "GDDY": "고대디", "CSGP": "코스타그룹",
    "HPE": "HP엔터프라이즈", "TWLO": "트윌리오", "ILMN": "일루미나", "VRT": "버티브", "RDDT": "레딧", "CVNA": "카바나", "FIS": "FIS", "CRWD": "크라우드스트라이크",
    "COIN": "코인베이스", "LULU": "룰루레몬", "BSX": "보스턴사이언티픽", "PODD": "인슐렛", "NKE": "나이키", "AMD": "AMD", "INTC": "인텔", "SMCI": "슈퍼마이크로",
    "DXCM": "덱스콤", "MRVL": "마벨", "GLW": "코닝", "TER": "테라다인", "GNRC": "제너락", "FIX": "컴포트시스템즈", "APTV": "앱티브", "ALGN": "얼라인", "DASH": "도어대시",
    "HOOD": "로빈후드", "XYZ": "블록", "PYPL": "페이팔", "CMG": "치폴레", "DECK": "데커스", "ABNB": "에어비앤비", "GEN": "젠디지털", "P": "에버퓨어",
}
INDEX_ETFS = [("DIA", "다우30"), ("SPY", "S&P500"), ("QQQ", "나스닥100"), ("MAGS", "빅7"), ("SOXX", "반도체")]
BIG_TECH = [
    ("ANT", "앤트로픽"), ("AAPL", "애플"), ("AMZN", "아마존"), ("META", "메타"), ("SPCX", "스페이스X"),
    ("MSFT", "마소"), ("GOOGL", "알파벳"), ("TSLA", "테슬라"), ("NVDA", "엔비디아"),
]
NEW_LISTINGS = {"ANT", "SPCX"}  # 상장 1년이 안 됐으면 상장 첫날 시가와 비교한다
WORLD = [
    ("^KS11", "코스피"), ("^KQ11", "코스닥"), ("^N225", "일본 닛케이225"), ("^HSI", "홍콩 항셍"),
    ("000001.SS", "중국 상하이종합"), ("^STOXX50E", "유로스톡스50"), ("^RUT", "러셀2000"),
]
ASSETS = [("GC=F", "금"), ("CL=F", "WTI 원유"), ("BTC-USD", "비트코인"), ("KRW=X", "달러/원 환율")]
MY_ETFS = [("QQQM", "나스닥100"), ("QLD", "나스닥100 2배")]


def _constituents(live: bool) -> list[dict]:
    """최근 1년은 최신 구성 종목, 결산은 저장해 둔 그해 말 목록을 쓴다."""
    if live:
        try:
            resp = requests.get(LIST_URL, timeout=8)
            resp.raise_for_status()
            rows = [
                {"symbol": r["Symbol"].replace(".", "-"), "name": r["Security"], "sub": r["GICS Sub-Industry"]}
                for r in csv.DictReader(io.StringIO(resp.text))
            ]
            if 490 <= len(rows) <= 515:
                return rows
        except Exception:
            pass
    with (Path(__file__).parent / "sp500_list.csv").open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _returns(close: pd.DataFrame, base_day: pd.Timestamp, end: pd.Timestamp) -> dict[str, float]:
    """base_day 이전 마지막 종가 대비 수익률(%). 비교할 가격이 없거나 거래가 멈춘 종목은 뺀다."""
    out = {}
    for sym in close.columns:
        s = close[sym].dropna()
        base, cur = s[s.index <= base_day], s[(s.index > base_day) & (s.index <= end)]
        if base.empty or cur.empty or base.iloc[-1] <= 0:
            continue
        if (base_day - base.index[-1]).days > 10 or (end - cur.index[-1]).days > 7:
            continue
        out[sym] = float(cur.iloc[-1] / base.iloc[-1] - 1.0) * 100.0
    return out


def _download(tickers: list[str], start: str, stop: str | None) -> dict[str, pd.DataFrame]:
    raw = yf.download(tickers, start=start, end=stop, interval="1d", auto_adjust=False, progress=False)
    out = {}
    for field in ("Open", "Close"):
        df = raw[field]
        if getattr(df.index, "tz", None) is not None:
            df.index = df.index.tz_localize(None)
        out[field] = df
    return out


def theme_of(sym: str, sub: str) -> tuple[str, str]:
    return SYM_THEME.get(sym) or SUB_THEME.get(sub) or ("ind", sub)


@st.cache_data(ttl=3600, show_spinner=False)
def scan_year_review(period: int = ROLLING, rev: str = REVIEW_REV) -> dict:
    """period: 0이면 최근 1년, 아니면 그 연도 결산."""
    _ = rev
    members = _constituents(live=period == ROLLING)
    stocks = [m["symbol"] for m in members]
    etfs = list(ALL_BAROMETER_ETFS)
    other = [s for group in (INDEX_ETFS, BIG_TECH, WORLD, ASSETS, MY_ETFS) for s, _n in group]
    tickers = sorted(set(stocks + etfs + other + ["^GSPC"]))
    if period == ROLLING:
        start, stop = (datetime.now(timezone.utc) - timedelta(days=390)).strftime("%Y-%m-%d"), None
    else:
        start, stop = f"{period - 1}-12-15", f"{period + 1}-01-01"
    px = _download(tickers, start, stop)
    spx_close = px["Close"]["^GSPC"].dropna()
    end = spx_close.index[-1]
    target = end - pd.DateOffset(years=1) if period == ROLLING else pd.Timestamp(period - 1, 12, 31)
    base_day = spx_close[spx_close.index <= target].index[-1]
    # 해외 시장은 휴장일이 달라 하루 이틀 뒤 시세까지 포함될 수 있으므로 미국 마지막 거래일로 맞춘다
    rets = _returns(px["Close"], base_day, end)
    missing = [t for t in tickers if t not in rets and t not in NEW_LISTINGS]
    if missing:  # 일시적으로 빠진 종목만 한 번 더 받는다
        rets.update(_returns(_download(missing, start, stop)["Close"], base_day, end))

    since: dict[str, str] = {}
    for sym in NEW_LISTINGS:
        if sym in rets or sym not in px["Close"].columns:
            continue
        o, c = px["Open"][sym].dropna(), px["Close"][sym].dropna()
        c = c[c.index <= end]
        if len(o) and len(c) and o.iloc[0] > 0:
            rets[sym] = float(c.iloc[-1] / o.iloc[0] - 1.0) * 100.0
            since[sym] = f"{o.index[0]:%Y-%m-%d}"

    spun = {s: n for s, (n, d) in SPINOFFS.items() if base_day < pd.Timestamp(d) <= end}
    ranked = []
    for m in members:
        s = m["symbol"]
        if s in rets and s not in spun:
            key, feature = theme_of(s, m["sub"])
            ranked.append({"symbol": s, "name": _kr(s, m["name"]), "theme": key, "feature": feature, "ret": rets[s]})
    ranked.sort(key=lambda r: -r["ret"])
    if len(ranked) < 450:
        raise ValueError(f"S&P 500 시세가 {len(ranked)}종목만 내려왔습니다")

    def pick(group: list[tuple[str, str]], sort: bool = True) -> list[dict]:
        rows = [{"symbol": s, "name": n, "ret": rets[s]} for s, n in group if s in rets]
        return sorted(rows, key=lambda r: -r["ret"]) if sort else rows

    etf_rows = pick([(e, ALL_BAROMETER_ETFS[e]["name_kr"]) for e in etfs])
    vals = pd.Series([r["ret"] for r in ranked])
    spx = rets["^GSPC"]
    return {
        "period": period, "base": base_day, "asof": end, "count": len(ranked), "spun": list(spun.values()),
        "up": int((vals > 0).sum()), "beat": int((vals > spx).sum()), "median": float(vals.median()), "spx": spx,
        "top10": ranked[:10], "worst10": ranked[::-1][:10],
        "index_etfs": pick(INDEX_ETFS, sort=False), "bigtech": pick(BIG_TECH), "since": since,
        "etf_top5": etf_rows[:5], "etf_worst5": etf_rows[::-1][:5],
        "my_etfs": pick(MY_ETFS, sort=False), "world": pick(WORLD), "assets": pick(ASSETS),
    }


def period_options() -> list[int]:
    """최근 1년 + 끝난 해의 결산."""
    us_now = datetime.now(timezone(timedelta(hours=-5)))
    return [ROLLING, *range(us_now.year - 1, FIRST_YEAR - 1, -1)]


def period_label(period: int) -> str:
    return "📆 최근 1년 (매일 갱신)" if period == ROLLING else f"🏁 {period}년 결산"


def _kr(sym: str, fallback: str) -> str:
    name = KR_NAMES.get(sym) or EXTRA_KR_NAMES.get(sym)
    if not name and sym in US_TOP_MCAP_CATALOG:
        name = US_TOP_MCAP_CATALOG[sym][0]
    if not name and sym in MONOPOLY_UNIVERSE:
        name = MONOPOLY_UNIVERSE[sym]["name_kr"]
    return name or fallback


MEDALS = {1: "🥇", 2: "🥈", 3: "🥉"}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Jua&display=swap');
.yr-wrap, .yr-wrap * { font-family:'Jua','Pretendard','Noto Sans KR',sans-serif !important; }
.yr-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(400px,100%),1fr)); gap:18px; align-items:stretch; margin-bottom:18px; }
.yr-poster { background:#fff3d1; border:3px solid #231f1b; border-radius:16px 12px 18px 11px; padding:12px 13px 13px; display:flex; flex-direction:column; min-width:0; box-shadow:4px 4px 0 rgba(35,31,27,0.13); }
.yr-head { display:flex; justify-content:space-between; align-items:flex-end; gap:8px; border-bottom:3px solid #231f1b; padding:0 3px 7px; margin-bottom:11px; }
.yr-title { font-size:21.1px; color:#231f1b; line-height:1.2; }
.yr-date { font-size:12.2px; color:#57503f; white-space:nowrap; }
.yr-panel { background:#fff; border:2px solid #231f1b; border-radius:11px 14px 10px 13px; padding:12px 10px; flex:1; overflow-x:auto; }
.yr-tbl { width:100%; border-collapse:collapse; }
.yr-tbl th { background:#26231f; color:#fff; font-weight:400; font-size:13.8px; padding:8px 6px; text-align:center; white-space:nowrap; }
.yr-tbl td { border:1px solid #37322c; padding:7px 8px; font-size:15.2px; color:#1c1917; line-height:1.25; white-space:nowrap; }
.yr-tbl td.n { text-align:center; white-space:nowrap; }
.yr-tbl td.r { background:#fff; position:relative; text-align:right; min-width:84px; white-space:nowrap; }
.yr-tbl td.r i { position:absolute; left:2px; top:3px; bottom:3px; border-radius:3px; }
.yr-tbl td.r span { position:relative; }
.yr-cols { display:flex; gap:0; }
.yr-col { flex:1 1 0; min-width:50px; text-align:center; }
.yr-many .yr-col { min-width:0; }
.yr-many .yr-val { font-size:13.4px; }
.yr-many .yr-name { font-size:12.8px; letter-spacing:-0.03em; }
.yr-area { position:relative; background-image:repeating-linear-gradient(to bottom,transparent 0 31px,rgba(35,31,27,0.09) 31px 32px); margin:0; }
.yr-bar { position:absolute; left:20%; right:20%; }
.yr-val { position:absolute; left:-10px; right:-10px; font-size:16.0px; color:#2b2722; white-space:nowrap; }
.yr-base { position:absolute; left:0; right:0; height:5px; background:#171412; }
.yr-name { font-size:14.7px; color:#3f3a33; margin-top:7px; line-height:1.2; word-break:keep-all; }
.yr-tag { display:inline-block; font-size:12.8px; color:#1c1917; padding:3px 9px; margin-top:6px; transform:rotate(-4deg); box-shadow:1px 2px 3px rgba(0,0,0,0.20); white-space:nowrap; }
.yr-chip { display:inline-block; font-size:13.4px; color:#1c1917; padding:2px 9px; border-radius:6px; margin:2px 3px 2px 0; }
@media (max-width:640px) {
  .yr-poster { padding:10px 8px; }
  .yr-panel { padding:8px 5px; }
  .yr-title { font-size:17.9px; }
  .yr-tbl th { font-size:11.8px; padding:6px 3px; }
  .yr-tbl td { font-size:12.5px; padding:6px 4px; letter-spacing:-0.03em; }
  .yr-tbl td.r { min-width:62px; }
  .yr-val { font-size:13.4px; }
  .yr-name { font-size:12.8px; }
  .yr-many .yr-col { min-width:44px; }
  .yr-tag { font-size:11.5px; padding:2px 6px; }
}
</style>
"""


def _poster(title: str, date: str, body: str) -> str:
    return (
        f'<div class="yr-poster"><div class="yr-head"><span class="yr-title">{title}</span><span class="yr-date">{date}</span></div>'
        f'<div class="yr-panel">{body}</div></div>'
    )


def _table(rows: list[dict]) -> str:
    peak = max((abs(r["ret"]) for r in rows), default=1.0) or 1.0
    trs = []
    for i, r in enumerate(rows, 1):
        light = THEMES[r["theme"]][1]
        grad = "linear-gradient(90deg,#4fb67c,#d6f2e0)" if r["ret"] >= 0 else "linear-gradient(90deg,#fbd5d5,#ee4b4b)"
        width = max(4.0, abs(r["ret"]) / peak * 96.0)
        side = "" if r["ret"] >= 0 else "left:auto; right:2px; "
        cell = f' style="background:{light};"'
        trs.append(
            f'<tr><td class="n"{cell}>{MEDALS.get(i, i)}</td><td class="n"{cell}>{escape(r["symbol"])}</td>'
            f'<td{cell}>{escape(r["name"])}</td><td{cell}>{escape(r["feature"])}</td>'
            f'<td class="r"><i style="{side}width:{width:.0f}%; background:{grad};"></i><span>{r["ret"]:+.1f}%</span></td></tr>'
        )
    return (
        '<table class="yr-tbl"><thead><tr><th>순위</th><th>티커</th><th>종목</th><th>특징</th><th>1년 수익률</th></tr></thead>'
        f'<tbody>{"".join(trs)}</tbody></table>'
    )


def _columns(rows: list[dict], height: int = 230, themed: bool = False, up: str = "#12a150", down: str = "#e03131") -> str:
    """0% 기준선 위아래로 뻗는 세로 막대. 막대 길이는 수익률에 정비례한다."""
    if not rows:
        return '<div style="font-size:0.85rem; color:#78716c;">시세를 받지 못했습니다.</div>'
    hi, lo = max(0.0, *(r["ret"] for r in rows)), max(0.0, *(-r["ret"] for r in rows))
    scale = height / ((hi + lo) or 1.0)
    top_pad, bottom_pad = (28 if hi else 6), (28 if lo else 6)
    zero = top_pad + hi * scale
    total = zero + lo * scale + bottom_pad
    cols = []
    for i, r in enumerate(rows, 1):
        v = r["ret"]
        size = max(3.0, abs(v) * scale)
        col = THEMES[r["theme"]][2] if themed else (up if v >= 0 else down)
        if v >= 0:
            bar = f"top:{zero - size:.0f}px; height:{size:.0f}px; border-radius:7px 7px 0 0;"
            val = f"top:{zero - size - 25:.0f}px;"
        else:
            bar = f"top:{zero:.0f}px; height:{size + 4:.0f}px; border-radius:0 0 7px 7px;"
            val = f"top:{zero + size + 6:.0f}px;"
        tag = f'<div class="yr-tag" style="background:{THEMES[r["theme"]][1]};">{THEMES[r["theme"]][0]}</div>' if themed else ""
        medal = f"{MEDALS[i]} " if themed and i in MEDALS else ""
        sub = "" if themed or r.get("sub") is None else f'<div style="font-size:11.5px; color:#78716c;">{escape(r["sub"])}</div>'
        cols.append(
            f'<div class="yr-col"><div class="yr-area" style="height:{total:.0f}px;">'
            f'<div class="yr-bar" style="{bar} background:{col};"></div><div class="yr-base" style="top:{zero - 2:.0f}px;"></div>'
            f'<div class="yr-val" style="{val}">{v:+.1f}%</div></div>'
            f'<div class="yr-name">{medal}{escape(r["name"])}</div>{sub}{tag}</div>'
        )
    many = " yr-many" if len(rows) > 6 else ""
    return f'<div class="yr-cols{many}">{"".join(cols)}</div>'


def _theme_count(rows: list[dict]) -> str:
    return "".join(
        f'<span class="yr-chip" style="background:{THEMES[k][1]};">{THEMES[k][0]} {n}개</span>'
        for k, n in Counter(r["theme"] for r in rows).most_common()
    )


def render_year_review_html(d: dict) -> str:
    rolling = d["period"] == ROLLING
    head = "최근 1년" if rolling else f"{d['period']}"
    title = "📆 최근 1년 수익률 정리" if rolling else f"🏁 {d['period']}년 수익률 결산"
    span = f"{d['base']:%y.%m.%d} → {d['asof']:%y.%m.%d}"
    index_rows = [{**r, "sub": r["symbol"]} for r in d["index_etfs"]]
    tech_rows = [{**r, "sub": "상장 후" if r["symbol"] in d["since"] else r["symbol"]} for r in d["bigtech"]]
    names = dict(BIG_TECH)
    since = " · ".join(f"{names[s]}({day} 상장)" for s, day in d["since"].items())
    notes = ["지금 S&amp;P 500에 있는 종목 기준이며 배당은 뺐습니다." if rolling else "그해 말 S&amp;P 500에 있던 종목 기준이며 배당은 뺐습니다.",
             "비교할 1년 전 가격이 없는 종목은 순위에서 뺐습니다."]
    if since:
        notes.append(f"{since}은 상장 첫날 시작가와 비교했습니다.")
    if d["spun"]:
        notes.append(f"회사를 분할해 가격만으로 비교하면 손실이 부풀려지는 {'·'.join(d['spun'])}도 순위에서 뺐습니다.")
    return CSS + _compact_html(f"""
    <div class="yr-wrap" style="margin:6px 0 14px 0;">
      <div style="font-size:1.55rem; color:#1c1917;">{title}</div>
      <div style="font-size:0.90rem; color:#57503f; margin:2px 0 10px 0;">{d["base"]:%Y-%m-%d} 종가와 {d["asof"]:%Y-%m-%d} 가격 비교</div>
      <div style="font-size:1.0rem; color:#292524; line-height:1.75; background:#fff; border:2px solid #231f1b; border-radius:12px; padding:11px 14px; margin-bottom:18px;">
        S&amp;P 500은 {d["spx"]:+.1f}%, {d["count"]}종목 중 {d["up"]}개가 올랐습니다. 지수보다 더 오른 종목은 {d["beat"]}개({d["beat"] / d["count"] * 100:.0f}%)입니다.<br/>
        🔥 Top 10 테마 {_theme_count(d["top10"])}<br/>🧊 Worst 10 테마 {_theme_count(d["worst10"])}
      </div>
      <div class="yr-grid">
        {_poster(f"{head} 수익률 Top 10 📈", span, _table(d["top10"]))}
        {_poster(f"{head} 수익률 Top 5 🏆", "*S&amp;P500 기준", _columns(d["top10"][:5], height=300, themed=True))}
      </div>
      <div class="yr-grid">
        {_poster(f"{head} 수익률 Worst 10 📉", span, _table(d["worst10"]))}
        {_poster(f"{head} 수익률 Worst 5 🥶", "*S&amp;P500 기준", _columns(d["worst10"][:5], height=300, themed=True))}
      </div>
      <div class="yr-grid">
        {_poster(f"{head} 주요 시장 지수 🌎", "지수 ETF", _columns(index_rows))}
        {_poster(f"{head} 주요 빅테크 💻", span, _columns(tech_rows, up="#3467eb"))}
      </div>
      <div style="font-size:0.80rem; color:#78716c; line-height:1.65;">{" ".join(notes)}</div>
    </div>
    """)


def render_more_html(d: dict) -> str:
    """원래 있던 ETF·세계 지수·자산 정리."""
    def rows(items: list[dict]) -> str:
        return "".join(
            '<div style="display:flex; justify-content:space-between; font-size:0.86rem; padding:6px 2px; border-bottom:1px solid rgba(28,25,23,0.08);">'
            f'<span>{escape(r["name"])}</span><b style="color:{"#15803d" if r["ret"] >= 0 else "#b91c1c"}; font-variant-numeric:tabular-nums;">{r["ret"]:+.1f}%</b></div>'
            for r in items
        )

    def card(title: str, items: list[dict]) -> str:
        return f'<div><div style="font-size:0.88rem; font-weight:800; margin-bottom:4px;">{title}</div>{rows(items)}</div>'

    return _compact_html(f"""
    <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:20px;">
      {card("📌 내 전략 ETF", [{**r, "name": f'{r["symbol"]} {r["name"]}'} for r in d["my_etfs"]])}
      {card("섹터·테마 ETF Top 5", d["etf_top5"])}
      {card("섹터·테마 ETF Worst 5", d["etf_worst5"])}
      {card("세계 지수 (각 나라 통화)", d["world"])}
      {card("금·원유·코인·환율", d["assets"])}
    </div>
    """)
