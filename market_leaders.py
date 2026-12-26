"""Wall Street Market Leaders (주도주) & Granular Theme ETF Barometer Scanner."""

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

LEADERS_REV = "r5_theme_barometer_qqq_spy"

# 1. 5-Group Theme ETF Barometer Catalog (30 ETFs covering Sector, Value/Growth, Dividend, Growth Themes, Innovation Themes)
THEME_BAROMETER_GROUPS: list[dict] = [
    {
        "key": "sector",
        "title": "🏛️ 기본 섹터 (11개 GICS)",
        "tag": "섹터",
        "items": [
            ("XLK", "정보기술", False),   # Subdivided into SOXX/SKYY/AIQ/CIBR/IGV for granular Top-5 theme ranking
            ("XLV", "헬스케어", True),
            ("XLF", "금융", True),
            ("XLC", "커뮤니케이션", True),
            ("XLY", "소비순환재", True),
            ("XLP", "경기방어주", True),
            ("XLI", "산업재", True),
            ("XLU", "유틸리티", True),
            ("XLE", "에너지", True),
            ("XLRE", "리츠", True),
            ("XLB", "소재", True),
        ],
    },
    {
        "key": "style",
        "title": "⚖️ 가치 / 성장 스타일",
        "tag": "가치/성장",
        "items": [
            ("VUG", "대형성장", False),
            ("IWP", "중형성장", False),
            ("VTV", "대형가치", False),
            ("VOE", "중형가치", False),
        ],
    },
    {
        "key": "dividend",
        "title": "💰 배당 · 인컴",
        "tag": "배당",
        "items": [
            ("VIG", "기술·배당성장", False),
            ("SCHD", "고배당성장", False),
            ("VNQ", "리츠배당", False),
            ("JEPQ", "나스닥커버드콜", False),
        ],
    },
    {
        "key": "growth",
        "title": "🚀 핵심 성장 세부 테마",
        "tag": "성장",
        "items": [
            ("SOXX", "반도체", True),
            ("SKYY", "클라우드", True),
            ("AIQ", "인공지능(AI)", True),
            ("CIBR", "사이버보안", True),
            ("IGV", "소프트웨어", True),
            ("QQQ", "나스닥100", False),   # Pinned benchmark comparison row at bottom of growth box
            ("SPY", "S&P 500", False),     # Pinned benchmark comparison row below QQQ
        ],
    },
    {
        "key": "innovation",
        "title": "⚡ 미래 혁신 · 모멘텀 테마",
        "tag": "혁신",
        "items": [
            ("BOTZ", "로봇·자동화", True),
            ("URA", "원전·우라늄", True),
            ("ITA", "방산·우주항공", True),
            ("XBI", "바이오테크", True),
            ("IBIT", "비트코인·크립토", True),
            ("ARKK", "파괴적혁신", True),
        ],
    },
]

ALL_BAROMETER_ETFS: dict[str, dict] = {}
for _grp in THEME_BAROMETER_GROUPS:
    for _etf, _kr, _rankable in _grp["items"]:
        ALL_BAROMETER_ETFS[_etf] = {
            "etf": _etf,
            "name_kr": _kr,
            "group_key": _grp["key"],
            "group_tag": _grp["tag"],
            "rankable": _rankable,
        }

# 2. Representative stocks for each actionable theme/sector ETF (for live Top 1/2/3 leader extraction)
THEME_REPRESENTATIVES: dict[str, list[str]] = {
    # 11 GICS Sectors
    "XLK": ["NVDA", "AAPL", "MSFT", "AVGO", "ORCL", "CRM", "CSCO", "IBM", "NOW", "PANW", "PLTR", "INTU", "ANET"],
    "XLV": ["LLY", "UNH", "JNJ", "ABBV", "MRK", "ABT", "TMO", "AMGN", "ISRG", "SYK", "DHR", "VRTX", "REGN", "IDXX"],
    "XLF": ["BRK-B", "JPM", "V", "MA", "BAC", "WFC", "GS", "MS", "BLK", "SPGI", "AXP", "MCO", "FICO", "MSCI"],
    "XLC": ["GOOGL", "META", "NFLX", "TMUS", "DIS", "SPOT", "VZ", "T", "CMCSA"],
    "XLY": ["AMZN", "TSLA", "HD", "MCD", "BKNG", "TJX", "LOW", "SBUX", "MELI", "SHOP"],
    "XLP": ["WMT", "COST", "PG", "KO", "PEP", "PM", "MDLZ", "CL"],
    "XLI": ["GE", "CAT", "RTX", "ETN", "UBER", "UNP", "HON", "LMT", "DE", "PWR", "AXON"],
    "XLU": ["NEE", "CEG", "SO", "DUK", "VST", "AEP"],
    "XLE": ["XOM", "CVX", "COP", "EOG", "WMB", "SLB", "MPC"],
    "XLRE": ["WELL", "PLD", "AMT", "EQIX", "SPG", "O"],
    "XLB": ["LIN", "SHW", "ECL", "NEM", "FCX", "APD"],
    # Growth Sub-themes
    "SOXX": ["NVDA", "AVGO", "TSM", "ASML", "AMD", "MU", "KLAC", "QCOM", "TXN", "ARM", "SNPS", "CDNS"],
    "SKYY": ["MSFT", "ORCL", "AMZN", "GOOGL", "NOW", "CRM", "SNOW", "DDOG", "ANET", "NET"],
    "AIQ": ["PLTR", "NVDA", "META", "GOOGL", "MSFT", "IBM", "APP", "ORCL", "AVGO"],
    "CIBR": ["CRWD", "PANW", "FTNT", "ZS", "NET", "CSCO"],
    "IGV": ["MSFT", "ORCL", "CRM", "NOW", "INTU", "PLTR", "PANW", "CRWD", "SNPS", "CDNS", "DDOG", "SNOW"],
    # Innovation Sub-themes
    "BOTZ": ["ISRG", "NVDA", "SYK", "ROK", "TER", "SYM"],
    "URA": ["CEG", "VST", "CCJ", "GEV", "OKLO"],
    "ITA": ["GE", "RTX", "LMT", "AXON", "RKLB", "HON"],
    "XBI": ["VRTX", "REGN", "AMGN", "ABBV", "LLY"],
    "IBIT": ["MSTR", "COIN", "HOOD"],
    "ARKK": ["TSLA", "COIN", "SHOP", "PLTR", "HOOD"],
}

# 3. Granular, unambiguous sub-theme classification for every individual stock in the Leaders Table
STOCK_SUBTHEME_MAP: dict[str, str] = {
    # 반도체 (SOXX)
    "NVDA": "💾 반도체 (SOXX)",
    "AVGO": "💾 반도체 (SOXX)",
    "TSM": "💾 반도체 (SOXX)",
    "ASML": "💾 반도체 (SOXX)",
    "AMD": "💾 반도체 (SOXX)",
    "MU": "💾 반도체 (SOXX)",
    "KLAC": "💾 반도체 (SOXX)",
    "QCOM": "💾 반도체 (SOXX)",
    "TXN": "💾 반도체 (SOXX)",
    "ARM": "💾 반도체 (SOXX)",
    "SNPS": "💾 반도체 (SOXX)",
    "CDNS": "💾 반도체 (SOXX)",
    "SKHY": "💾 반도체 (SOXX)",
    # 사이버보안 (CIBR)
    "CRWD": "🛡️ 사이버보안 (CIBR)",
    "PANW": "🛡️ 사이버보안 (CIBR)",
    "FTNT": "🛡️ 사이버보안 (CIBR)",
    "ZS": "🛡️ 사이버보안 (CIBR)",
    "NET": "🛡️ 사이버보안 (CIBR)",
    # 클라우드·SW (SKYY/IGV)
    "MSFT": "☁️ 클라우드·SW (SKYY)",
    "ORCL": "☁️ 클라우드·SW (SKYY)",
    "NOW": "☁️ 클라우드·SW (SKYY)",
    "CRM": "☁️ 클라우드·SW (SKYY)",
    "INTU": "☁️ 클라우드·SW (SKYY)",
    "SNOW": "☁️ 클라우드·SW (SKYY)",
    "DDOG": "☁️ 클라우드·SW (SKYY)",
    "ANET": "☁️ 클라우드·SW (SKYY)",
    # 인공지능·빅데이터 (AIQ)
    "PLTR": "🤖 인공지능·AI (AIQ)",
    "IBM": "🤖 인공지능·AI (AIQ)",
    "APP": "🤖 인공지능·AI (AIQ)",
    "ANT": "🤖 인공지능·AI (AIQ)",
    # 빅테크·통신·미디어 (XLC/XLK)
    "AAPL": "📱 빅테크·디바이스 (XLK)",
    "CSCO": "📱 빅테크·디바이스 (XLK)",
    "GOOGL": "📡 빅테크·미디어 (XLC)",
    "META": "📡 빅테크·미디어 (XLC)",
    "NFLX": "📡 빅테크·미디어 (XLC)",
    "SPOT": "📡 빅테크·미디어 (XLC)",
    "DIS": "📡 빅테크·미디어 (XLC)",
    "TMUS": "📡 통신·네트워크 (XLC)",
    "VZ": "📡 통신·네트워크 (XLC)",
    "T": "📡 통신·네트워크 (XLC)",
    "CMCSA": "📡 통신·네트워크 (XLC)",
    # 소비순환·이커머스 (XLY)
    "AMZN": "🛍️ 이커머스·소비재 (XLY)",
    "BKNG": "🛍️ 이커머스·소비재 (XLY)",
    "MELI": "🛍️ 이커머스·소비재 (XLY)",
    "SHOP": "🛍️ 이커머스·소비재 (XLY)",
    "HD": "🛍️ 이커머스·소비재 (XLY)",
    "LOW": "🛍️ 이커머스·소비재 (XLY)",
    "MCD": "🛍️ 이커머스·소비재 (XLY)",
    "SBUX": "🛍️ 이커머스·소비재 (XLY)",
    "TJX": "🛍️ 이커머스·소비재 (XLY)",
    # 전기차·모빌리티 (ARKK/XLY)
    "TSLA": "🚗 전기차·자율주행 (ARKK)",
    "UBER": "🚗 전기차·자율주행 (ARKK)",
    # 로봇·자동화 (BOTZ)
    "ISRG": "🦾 로봇·자동화 (BOTZ)",
    "SYK": "🦾 로봇·자동화 (BOTZ)",
    "ROK": "🦾 로봇·자동화 (BOTZ)",
    "TER": "🦾 로봇·자동화 (BOTZ)",
    "SYM": "🦾 로봇·자동화 (BOTZ)",
    # 원전·AI전력 (URA)
    "CEG": "⚛️ 원전·AI전력 (URA)",
    "VST": "⚛️ 원전·AI전력 (URA)",
    "CCJ": "⚛️ 원전·AI전력 (URA)",
    "GEV": "⚛️ 원전·AI전력 (URA)",
    "OKLO": "⚛️ 원전·AI전력 (URA)",
    # 방산·우주항공 (ITA)
    "GE": "🛰️ 방산·우주항공 (ITA)",
    "RTX": "🛰️ 방산·우주항공 (ITA)",
    "LMT": "🛰️ 방산·우주항공 (ITA)",
    "AXON": "🛰️ 방산·우주항공 (ITA)",
    "RKLB": "🛰️ 방산·우주항공 (ITA)",
    "SPCX": "🛰️ 방산·우주항공 (ITA)",
    # 제약·바이오 / 헬스케어 (XLV/XBI)
    "LLY": "💊 대형제약·비만 (XLV)",
    "ABBV": "💊 대형제약·비만 (XLV)",
    "JNJ": "💊 대형제약·비만 (XLV)",
    "MRK": "💊 대형제약·비만 (XLV)",
    "AMGN": "🧬 바이오테크 (XBI)",
    "VRTX": "🧬 바이오테크 (XBI)",
    "REGN": "🧬 바이오테크 (XBI)",
    "UNH": "🏥 의료기기·헬스케어 (XLV)",
    "ABT": "🏥 의료기기·헬스케어 (XLV)",
    "TMO": "🏥 의료기기·헬스케어 (XLV)",
    "DHR": "🏥 의료기기·헬스케어 (XLV)",
    "IDXX": "🏥 의료기기·헬스케어 (XLV)",
    # 경기방어주 (XLP)
    "WMT": "🛒 경기방어·필수소비 (XLP)",
    "COST": "🛒 경기방어·필수소비 (XLP)",
    "PG": "🛒 경기방어·필수소비 (XLP)",
    "KO": "🛒 경기방어·필수소비 (XLP)",
    "PEP": "🛒 경기방어·필수소비 (XLP)",
    "PM": "🛒 경기방어·필수소비 (XLP)",
    "MDLZ": "🛒 경기방어·필수소비 (XLP)",
    "CL": "🛒 경기방어·필수소비 (XLP)",
    # 금융 / 결제 / 크립토
    "BRK-B": "🏦 금융·은행·운용 (XLF)",
    "JPM": "🏦 금융·은행·운용 (XLF)",
    "BAC": "🏦 금융·은행·운용 (XLF)",
    "WFC": "🏦 금융·은행·운용 (XLF)",
    "GS": "🏦 금융·은행·운용 (XLF)",
    "MS": "🏦 금융·은행·운용 (XLF)",
    "BLK": "🏦 금융·은행·운용 (XLF)",
    "V": "💳 결제·금융데이터 (XLF)",
    "MA": "💳 결제·금융데이터 (XLF)",
    "AXP": "💳 결제·금융데이터 (XLF)",
    "SPGI": "💳 결제·금융데이터 (XLF)",
    "MCO": "💳 결제·금융데이터 (XLF)",
    "MSCI": "💳 결제·금융데이터 (XLF)",
    "FICO": "💳 결제·금융데이터 (XLF)",
    "COIN": "🪙 비트코인·크립토 (IBIT)",
    "MSTR": "🪙 비트코인·크립토 (IBIT)",
    "HOOD": "🪙 비트코인·크립토 (IBIT)",
    # 산업재 / 유틸리티 / 에너지 / 리츠 / 소재
    "CAT": "🏗️ 산업재·전력망 (XLI)",
    "ETN": "🏗️ 산업재·전력망 (XLI)",
    "HON": "🏗️ 산업재·전력망 (XLI)",
    "UNP": "🏗️ 산업재·전력망 (XLI)",
    "DE": "🏗️ 산업재·전력망 (XLI)",
    "PWR": "🏗️ 산업재·전력망 (XLI)",
    "NEE": "⚡ 유틸리티·전력 (XLU)",
    "SO": "⚡ 유틸리티·전력 (XLU)",
    "DUK": "⚡ 유틸리티·전력 (XLU)",
    "AEP": "⚡ 유틸리티·전력 (XLU)",
    "XOM": "🛢️ 에너지·천연가스 (XLE)",
    "CVX": "🛢️ 에너지·천연가스 (XLE)",
    "COP": "🛢️ 에너지·천연가스 (XLE)",
    "EOG": "🛢️ 에너지·천연가스 (XLE)",
    "SLB": "🛢️ 에너지·천연가스 (XLE)",
    "MPC": "🛢️ 에너지·천연가스 (XLE)",
    "WMB": "🛢️ 에너지·천연가스 (XLE)",
    "WELL": "🏢 리츠·데이터센터 (XLRE)",
    "PLD": "🏢 리츠·데이터센터 (XLRE)",
    "AMT": "🏢 리츠·데이터센터 (XLRE)",
    "EQIX": "🏢 리츠·데이터센터 (XLRE)",
    "SPG": "🏢 리츠·데이터센터 (XLRE)",
    "O": "🏢 리츠·데이터센터 (XLRE)",
    "LIN": "⛏️ 소재·금·구리 (XLB)",
    "SHW": "⛏️ 소재·금·구리 (XLB)",
    "ECL": "⛏️ 소재·금·구리 (XLB)",
    "NEM": "⛏️ 소재·금·구리 (XLB)",
    "FCX": "⛏️ 소재·금·구리 (XLB)",
    "APD": "⛏️ 소재·금·구리 (XLB)",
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
    "FTNT": "포티넷",
    "ZS": "지스케일러",
    "NET": "클라우드플레어",
    "SNOW": "스노우플레이크",
    "DDOG": "데이터독",
    "APP": "앱러빈",
    "SYK": "스트라이커",
    "ROK": "로크웰오토",
    "TER": "테라다인",
    "SYM": "심보틱",
    "CCJ": "카메코",
    "GEV": "GE버노바",
    "OKLO": "오클로",
    "AXON": "액손엔터프라이즈",
    "RKLB": "로켓랩",
    "COIN": "코인베이스",
    "MSTR": "스트래티지",
    "HOOD": "로빈후드",
    "SHOP": "쇼피파이",
    "VRTX": "버텍스파마",
    "REGN": "리제네론",
    "SPOT": "스포티파이",
    "PWR": "콴타서비스",
    "WMB": "윌리엄스",
}

_FALLBACK_SECTOR_NORMALIZE: dict[str, str] = {
    "Technology": "☁️ 클라우드·SW (SKYY)",
    "Consumer Cyclical": "🛍️ 이커머스·소비재 (XLY)",
    "Consumer Defensive": "🛒 경기방어·필수소비 (XLP)",
    "Financial Services": "🏦 금융·은행·운용 (XLF)",
    "Healthcare": "💊 대형제약·비만 (XLV)",
    "Communication Services": "📡 빅테크·미디어 (XLC)",
    "Industrials": "🏗️ 산업재·전력망 (XLI)",
    "Energy": "🛢️ 에너지·천연가스 (XLE)",
    "Utilities": "⚡ 유틸리티·전력 (XLU)",
    "Real Estate": "🏢 리츠·데이터센터 (XLRE)",
    "Basic Materials": "⛏️ 소재·금·구리 (XLB)",
}


def _resolve_subtheme(sym: str, raw_sector: str) -> str:
    if sym in STOCK_SUBTHEME_MAP:
        return STOCK_SUBTHEME_MAP[sym]
    if raw_sector in _FALLBACK_SECTOR_NORMALIZE:
        return _FALLBACK_SECTOR_NORMALIZE[raw_sector]
    if "반도체" in raw_sector:
        return "💾 반도체 (SOXX)"
    if "보안" in raw_sector:
        return "🛡️ 사이버보안 (CIBR)"
    if "소프트웨어" in raw_sector or "클라우드" in raw_sector:
        return "☁️ 클라우드·SW (SKYY)"
    if "헬스케어" in raw_sector:
        return "💊 대형제약·비만 (XLV)"
    if "금융" in raw_sector:
        return "🏦 금융·은행·운용 (XLF)"
    if "소비재" in raw_sector:
        return "🛒 경기방어·필수소비 (XLP)"
    if "에너지" in raw_sector:
        return "🛢️ 에너지·천연가스 (XLE)"
    return raw_sector or "📱 빅테크·디바이스 (XLK)"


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
    """Scan live US Top 50 + Monopoly 30 + Theme Leaders + 30 Theme Barometer ETFs in ONE batched 1Y download."""
    _ = rev

    # 1. Build live stock universe
    top50 = fetch_us_marketcap_top50()
    meta_map: dict[str, dict] = {}
    for r in top50:
        sym = r["symbol"]
        meta_map[sym] = {
            "name_kr": EXTRA_KR_NAMES.get(sym, r["name_kr"]),
            "sector": _resolve_subtheme(sym, r.get("sector", "")),
            "mcap_usd": r.get("mcap_usd"),
        }
    for sym, m in MONOPOLY_UNIVERSE.items():
        if sym not in meta_map:
            meta_map[sym] = {
                "name_kr": EXTRA_KR_NAMES.get(sym, m["name_kr"]),
                "sector": _resolve_subtheme(sym, m["sector"]),
                "mcap_usd": None,
            }
    for sym, (nk, sec) in US_TOP_MCAP_CATALOG.items():
        if sym not in meta_map:
            meta_map[sym] = {
                "name_kr": EXTRA_KR_NAMES.get(sym, nk),
                "sector": _resolve_subtheme(sym, sec),
                "mcap_usd": None,
            }

    for etf, syms in THEME_REPRESENTATIVES.items():
        etf_kr = ALL_BAROMETER_ETFS.get(etf, {}).get("name_kr", etf)
        for sym in syms:
            if sym not in meta_map:
                meta_map[sym] = {
                    "name_kr": EXTRA_KR_NAMES.get(sym, sym),
                    "sector": _resolve_subtheme(sym, etf_kr),
                    "mcap_usd": None,
                }
            else:
                meta_map[sym]["sector"] = _resolve_subtheme(sym, meta_map[sym]["sector"])
                if sym in EXTRA_KR_NAMES and (meta_map[sym]["name_kr"] == sym or meta_map[sym]["name_kr"].isascii()):
                    meta_map[sym]["name_kr"] = EXTRA_KR_NAMES[sym]

    stock_syms = sorted(meta_map.keys())
    etf_syms = list(ALL_BAROMETER_ETFS.keys())
    all_tickers = sorted(set(stock_syms + etf_syms + ["SPY"]))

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
    spy_h = highs["SPY"].dropna() if "SPY" in highs.columns else spy_c
    spy_ret_1m = _pct_return(spy_c, 21) or 0.0
    spy_ret_3m = _pct_return(spy_c, 63) or 0.0
    spy_ret_6m = _pct_return(spy_c, 126) or 0.0
    spy_ret_9m = _pct_return(spy_c, 189) or 0.0
    spy_ret_12m = _pct_return(spy_c, 250) or 0.0
    spy_dd_52w = ((float(spy_c.iloc[-1]) / float(spy_h.max())) - 1.0) * 100.0 if (not spy_c.empty and not spy_h.empty) else 0.0
    spy_daily = spy_c.pct_change().dropna()
    down_days = spy_daily.tail(63)[spy_daily.tail(63) <= -0.008].index

    # 3. Compute metrics for all 30 Theme Barometer ETFs
    etf_metrics: dict[str, dict] = {}
    for etf, info in ALL_BAROMETER_ETFS.items():
        if etf not in closes.columns:
            continue
        sc = closes[etf].dropna()
        if len(sc) < 20:
            continue
        sh = highs[etf].dropna() if etf in highs.columns else sc
        price = float(sc.iloc[-1])
        high_52w = float(sh.max()) if not sh.empty else price
        low_20d = float(sc.tail(21).min()) if len(sc) >= 5 else price
        dd_52w = ((price / high_52w) - 1.0) * 100.0 if high_52w > 0 else 0.0
        rebound_20d = ((price / low_20d) - 1.0) * 100.0 if low_20d > 0 else 0.0
        r1 = _pct_return(sc, 21) or 0.0
        r3 = _pct_return(sc, 63) or 0.0
        r6 = _pct_return(sc, 126) or 0.0
        above50 = bool(len(sc) >= 50 and price >= float(sc.rolling(50).mean().iloc[-1]))
        etf_metrics[etf] = {
            "etf": etf,
            "name_kr": info["name_kr"],
            "group_key": info["group_key"],
            "group_tag": info["group_tag"],
            "rankable": info["rankable"],
            "price": price,
            "dd_52w": dd_52w,
            "rebound_20d": rebound_20d,
            "ret_1m": r1,
            "ret_3m": r3,
            "ret_6m": r6,
            "vs_spy_3m": r3 - spy_ret_3m,
            "above50": above50,
        }

    # 4. Score every individual stock using Wall Street Leader criteria
    prelim: list[dict] = []
    etf_set = set(etf_syms) | {"SPY"}
    for sym in stock_syms:
        if sym in etf_set or sym not in closes.columns:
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

    if prelim:
        rs_sorted = sorted(r["rs_raw"] for r in prelim)
        n_tot = len(rs_sorted)
        for r in prelim:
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

    # 5. Attach live Top 1/2/3 leading stocks to every actionable theme/sector ETF
    by_sym = {r["symbol"]: r for r in prelim}
    for etf, m in etf_metrics.items():
        candidates = [by_sym[sym] for sym in THEME_REPRESENTATIVES.get(etf, []) if sym in by_sym]
        candidates.sort(key=lambda x: (-x["leader_score"], -x["ret_3m"]))
        m["top_stocks"] = [
            {
                "symbol": c["symbol"],
                "name_kr": c["name_kr"],
                "leader_score": c["leader_score"],
                "ret_3m": c["ret_3m"],
                "ret_1m": c["ret_1m"],
                "dd_52w": c["dd_52w"],
                "grade_code": c["grade_code"],
            }
            for c in candidates[:3]
        ]

    # Rankable granular themes (21 themes: 10 non-XLK GICS sectors + 5 growth themes + 6 innovation themes)
    ranked_themes = [m for m in etf_metrics.values() if m["rankable"]]
    ranked_themes.sort(key=lambda x: x["ret_3m"], reverse=True)

    return {
        "spy_ret_1m": spy_ret_1m,
        "spy_ret_3m": spy_ret_3m,
        "spy_ret_6m": spy_ret_6m,
        "spy_dd_52w": spy_dd_52w,
        "barometer": etf_metrics,
        "sectors": ranked_themes,
        "leaders": prelim,
    }


def render_theme_barometer_html(leader_data: dict, metric_mode: str = "ret_3m") -> str:
    """Render 5-box Theme ETF Barometer (matching screenshot layout) + plain-Korean market leadership decoder."""
    baro = leader_data.get("barometer", {})
    if not baro:
        return ""

    spy3 = leader_data.get("spy_ret_3m", 0.0)
    spy1 = leader_data.get("spy_ret_1m", 0.0)
    spy_dd = leader_data.get("spy_dd_52w", 0.0)
    ranked = leader_data.get("sectors", [])

    # Build 3-line plain-Korean market leadership summary so the user immediately sees what leads
    vug = baro.get("VUG", {})
    vtv = baro.get("VTV", {})
    schd = baro.get("SCHD", {})
    vig = baro.get("VIG", {})

    vug3 = vug.get("ret_3m", 0.0)
    vtv3 = vtv.get("ret_3m", 0.0)
    div3 = max(schd.get("ret_3m", -99.0), vig.get("ret_3m", -99.0))
    if vtv3 - vug3 >= 3.0:
        style_line = f"<b>방어·가치 우위 장세</b> — 최근 3개월 대형가치(<b>VTV {vtv3:+.1f}%</b>)·배당(<b>{div3:+.1f}%</b>)이 대형성장(<b>VUG {vug3:+.1f}%</b>)보다 훨씬 잘 버티고 있습니다."
    elif vug3 - vtv3 >= 3.0:
        style_line = f"<b>공격·성장 주도 장세</b> — 최근 3개월 대형성장(<b>VUG {vug3:+.1f}%</b>)이 대형가치(<b>VTV {vtv3:+.1f}%</b>)를 앞지르며 성장주로 자금이 쏠리고 있습니다."
    else:
        style_line = f"<b>가치·성장 균형 순환매</b> — 대형성장(<b>VUG {vug3:+.1f}%</b>)과 대형가치(<b>VTV {vtv3:+.1f}%</b>)가 큰 격차 없이 종목별 각개전투 중입니다."

    top3 = ranked[:3]
    top3_parts = []
    for idx, t in enumerate(top3, 1):
        ts = t.get("top_stocks", [])
        st_names = "·".join(s["name_kr"] for s in ts[:2]) if ts else "-"
        top3_parts.append(f"<b>{idx}위 {t['name_kr']}({t['etf']} {t['ret_3m']:+.1f}%</b>, 대장주: {st_names})")
    lead_line = " · ".join(top3_parts) if top3_parts else "-"

    hot_1m = sorted(ranked, key=lambda x: x["ret_1m"], reverse=True)[:3]
    hot_parts = [f"<b>{t['name_kr']}({t['etf']} {t['ret_1m']:+.1f}%)</b>" for t in hot_1m]
    rebound_line = " · ".join(hot_parts) if hot_parts else "-"

    if metric_mode == "dd_52w":
        mode_title = "52주 최고점 대비 낙폭 (%)"
        mode_bench = f"S&amp;P 500 고점 대비 {spy_dd:.1f}% · 회색 뱃지는 최근 20거래일 저점 대비 반등폭(▲)"
        scale_max = 55.0
    elif metric_mode == "ret_1m":
        mode_title = "최근 1개월 단기 수익률 (%)"
        mode_bench = f"S&amp;P 500 최근 1개월 {spy1:+.1f}% · 보조 표기는 52주 고점 대비 낙폭"
        scale_max = 25.0
    else:
        mode_title = "최근 3개월 주도 수익률 (%)"
        mode_bench = f"S&amp;P 500 최근 3개월 {spy3:+.1f}% · 보조 표기는 52주 고점 대비 낙폭"
        scale_max = 32.0

    def _render_group_box(grp_key: str) -> str:
        grp = next(g for g in THEME_BAROMETER_GROUPS if g["key"] == grp_key)
        bench_etfs = {"QQQ", "SPY"} if grp_key == "growth" else set()
        rows = [baro[etf] for etf, _, _ in grp["items"] if etf in baro and etf not in bench_etfs]
        bench_rows = [baro[etf] for etf, _, _ in grp["items"] if etf in baro and etf in bench_etfs]
        # Sort strongest to weakest by selected metric so #1 leader in every category sits right at the top
        rows.sort(key=lambda r: r.get(metric_mode, -999.0), reverse=True)

        def _build_row_html(r: dict, is_leader_top: bool, is_bench: bool = False) -> str:
            val = float(r.get(metric_mode, 0.0))

            if metric_mode == "dd_52w":
                # Closer to 0% = green/strong, deep drawdown = proportional red bar (like screenshot)
                is_pos = val >= -3.0
                bar_col = "rgba(21,128,61,0.22)" if is_pos else "rgba(220,38,38,0.22)"
                txt_col = "#15803d" if is_pos else "#b91c1c" if val <= -15.0 else "#334155"
                width_pct = min(100.0, max(4.0, abs(val) / scale_max * 100.0))
                reb = r.get("rebound_20d", 0.0)
                sub_badge = (
                    f'<span title="최근 20일 저점 대비 반등률" style="font-size:0.66rem; font-weight:700; color:#1e293b; background:rgba(28,25,23,0.07); border:1px solid rgba(28,25,23,0.12); padding:1px 5px; border-radius:5px; font-variant-numeric:tabular-nums;">▲{reb:.1f}%</span>'
                    if reb >= 3.5
                    else ""
                )
            else:
                is_pos = val >= 0.0
                bar_col = "rgba(21,128,61,0.22)" if is_pos else "rgba(220,38,38,0.18)"
                txt_col = "#15803d" if is_pos else "#b91c1c"
                width_pct = min(100.0, max(4.0, abs(val) / scale_max * 100.0))
                dd = r.get("dd_52w", 0.0)
                sub_badge = (
                    f'<span title="52주 고점 대비 낙폭" style="font-size:0.65rem; font-weight:600; color:#78716c; font-variant-numeric:tabular-nums;">고점 {dd:.0f}%</span>'
                )

            prefix = "📌 " if is_bench else ("🔥 " if is_leader_top else "")
            val_str = f"{val:.1f}%" if metric_mode == "dd_52w" else f"{val:+.1f}%"
            row_border = "border:1px solid rgba(30,64,175,0.18);" if is_bench else ""
            row_bg = "rgba(30,64,175,0.035)" if is_bench else "rgba(28,25,23,0.025)"
            pill_style = (
                "font-size:0.68rem; font-weight:700; color:#1e40af; background:rgba(30,64,175,0.08); padding:1px 5px; border-radius:4px;"
                if is_bench
                else "font-size:0.68rem; font-weight:700; color:#57534e; background:rgba(255,255,255,0.78); padding:1px 5px; border-radius:4px;"
            )
            bench_tag = (
                '<span style="font-size:0.62rem; font-weight:700; color:#1e40af; background:rgba(30,64,175,0.08); padding:1px 4px; border-radius:4px;">기준</span>'
                if is_bench
                else ""
            )

            return (
                f'<div style="position:relative; display:flex; justify-content:space-between; align-items:center; padding:6px 9px; border-radius:8px; overflow:hidden; background:{row_bg}; {row_border} margin-bottom:5px;">'
                f'<div style="position:absolute; right:0; top:0; bottom:0; width:{width_pct:.1f}%; background:{bar_col}; border-radius:0 8px 8px 0; pointer-events:none;"></div>'
                f'<div style="position:relative; display:flex; align-items:center; gap:6px; min-width:0;">'
                f'<span style="font-size:0.80rem; font-weight:700; color:#1c1917; white-space:nowrap;">{prefix}{r["name_kr"]}</span>'
                f'<span style="{pill_style}">{r["etf"]}</span>'
                f'{bench_tag}'
                f'</div>'
                f'<div style="position:relative; display:flex; align-items:center; gap:7px; flex-shrink:0;">'
                f'{sub_badge}'
                f'<span style="font-size:0.82rem; font-weight:800; color:{txt_col}; font-variant-numeric:tabular-nums; min-width:52px; text-align:right;">{val_str}</span>'
                f'</div>'
                f'</div>'
            )

        row_htmls = []
        for idx, r in enumerate(rows):
            val = float(r.get(metric_mode, 0.0))
            is_leader_top = idx == 0 and (
                (metric_mode == "dd_52w" and val >= -6.5)
                or (metric_mode != "dd_52w" and val > 0.0)
            )
            row_htmls.append(_build_row_html(r, is_leader_top=is_leader_top, is_bench=False))

        if bench_rows:
            row_htmls.append('<div style="border-top:1px dashed rgba(28,25,23,0.14); margin:7px 0 6px 0;"></div>')
            for r in bench_rows:
                row_htmls.append(_build_row_html(r, is_leader_top=False, is_bench=True))

        return (
            f'<div style="background:#ffffff; border:1px solid rgba(28,25,23,0.09); border-radius:14px; padding:12px 13px; box-shadow:0 1px 3px rgba(0,0,0,0.02);">'
            f'<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">'
            f'<span style="font-size:0.78rem; font-weight:800; color:#ffffff; background:#1c1917; padding:3px 10px; border-radius:6px; letter-spacing:0.02em;">{grp["tag"]}</span>'
            f'<span style="font-size:0.70rem; font-weight:600; color:#78716c;">{grp["title"]}</span>'
            f'</div>'
            f'{"".join(row_htmls)}'
            f'</div>'
        )

    box_sector = _render_group_box("sector")
    box_style = _render_group_box("style")
    box_div = _render_group_box("dividend")
    box_growth = _render_group_box("growth")
    box_innov = _render_group_box("innovation")

    return _compact_html(f"""
    <div class="glass-card" style="padding:18px 20px; margin:6px 0 14px 0;">
      <div style="background:rgba(21,128,61,0.06); border:1px solid rgba(21,128,61,0.18); border-radius:12px; padding:12px 15px; margin-bottom:14px;">
        <div style="font-size:0.84rem; font-weight:800; color:#14532d; margin-bottom:5px;">🧭 지금 뭐가 주도주야? (실시간 월가 자금 흐름 3줄 요약)</div>
        <div style="font-size:0.79rem; color:#292524; line-height:1.65;">
          • <b>시장 색깔:</b> {style_line}<br/>
          • <b>3개월 진짜 주도 테마:</b> {lead_line}<br/>
          • <b>최근 1개월 급반등 테마:</b> {rebound_line}
        </div>
      </div>

      <div style="display:flex; justify-content:space-between; align-items:baseline; flex-wrap:wrap; gap:8px; margin-bottom:11px;">
        <div>
          <span style="font-size:0.98rem; font-weight:800; color:#1c1917;">📊 세분화 테마 ETF 바로미터 (5대 그룹 · 30개 테마 + QQQ·SPY 비교)</span>
          <span style="font-size:0.76rem; color:#57534e; margin-left:8px;">현재 기준: <b>{mode_title}</b></span>
        </div>
        <span style="font-size:0.73rem; color:#78716c;">{mode_bench}</span>
      </div>

      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(275px, 1fr)); gap:12px; align-items:start;">
        <div>{box_sector}</div>
        <div style="display:flex; flex-direction:column; gap:12px;">{box_style}{box_div}</div>
        <div style="display:flex; flex-direction:column; gap:12px;">{box_growth}{box_innov}</div>
      </div>
    </div>
    """)


def render_sector_leaders_html(leader_data: dict) -> str:
    """Render Top 5 granular leading themes + Bottom 3 lagging themes, each with live Top 1/2/3 stocks."""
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
        tag_chip = sec.get("group_tag", "테마")
        top_lines = []
        for idx, st_item in enumerate(sec.get("top_stocks", [])[:3]):
            r3 = st_item["ret_3m"]
            r3_col = "#15803d" if r3 >= 0 else "#b91c1c"
            fire = "🔥" if st_item.get("grade_code") == "leader" else ""
            top_lines.append(
                f'<div style="display:flex; justify-content:space-between; align-items:center; gap:6px; font-size:0.72rem; line-height:1.6;">'
                f'<span style="color:#292524; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">{medals[idx]} <b>{st_item["name_kr"]}</b>{fire} <span style="color:#78716c;">{st_item["symbol"]} · {st_item["leader_score"]}점</span></span>'
                f'<span style="color:{r3_col}; font-weight:700; white-space:nowrap; font-variant-numeric:tabular-nums;">{r3:+.1f}%</span>'
                f'</div>'
            )
        leaders_block = (
            f'<div style="margin-top:8px; padding-top:7px; border-top:1px dashed rgba(28,25,23,0.10);">'
            f'<div style="font-size:0.67rem; font-weight:700; color:#78716c; margin-bottom:2px;">테마 내 대장주 1·2·3위 (주도점수 · 3개월)</div>'
            f'{"".join(top_lines)}'
            f'</div>'
            if top_lines
            else ""
        )
        return (
            f'<div style="background:{bg}; border:1px solid {col}26; border-radius:14px; padding:11px 13px;">'
            f'<div style="display:flex; justify-content:space-between; align-items:center; gap:6px;">'
            f'<b style="font-size:0.84rem; color:#1c1917;">{rank_badge}{sec["name_kr"]}</b>'
            f'<span style="font-size:0.68rem; color:#57534e; font-weight:700; background:rgba(255,255,255,0.75); padding:1px 6px; border-radius:5px;">{tag_chip} · {sec["etf"]}</span>'
            f'</div>'
            f'<div style="font-size:1.08rem; font-weight:800; color:{col}; margin-top:4px; font-variant-numeric:tabular-nums;">3개월 {sec["ret_3m"]:+.1f}%</div>'
            f'<div style="font-size:0.70rem; color:#57534e; margin-top:1px;">S&amp;P500 대비 {diff:+.1f}%p · 1개월 {sec["ret_1m"]:+.1f}% · 고점 {sec["dd_52w"]:.1f}%</div>'
            f'{leaders_block}'
            f'</div>'
        )

    leaders_cnt = sum(1 for r in leader_data.get("leaders", []) if r["grade_code"] == "leader")
    strong_cnt = sum(1 for r in leader_data.get("leaders", []) if r["grade_code"] == "strong")

    return _compact_html(f"""
    <div class="glass-card" style="padding:18px 20px; margin:8px 0 14px 0;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:12px;">
        <div>
          <span style="font-size:0.96rem; font-weight:800; color:#1c1917;">🔥 세부 주도 테마 TOP 5 &amp; 테마별 진짜 대장주 1·2·3위</span>
          <span style="font-size:0.76rem; color:#78716c; margin-left:8px;">21개 세부 섹터·성장·혁신 테마 중 상위 5개 (S&amp;P 500 3개월 {spy3:+.1f}%)</span>
        </div>
        <div style="display:flex; gap:8px; flex-wrap:wrap;">
          <span style="font-size:0.74rem; font-weight:700; color:#15803d; background:rgba(21,128,61,0.10); padding:3px 10px; border-radius:999px;">🔥 핵심 주도주 {leaders_cnt}종목</span>
          <span style="font-size:0.74rem; font-weight:700; color:#1d4ed8; background:rgba(29,78,216,0.10); padding:3px 10px; border-radius:999px;">⚡ 강세 선도주 {strong_cnt}종목</span>
        </div>
      </div>
      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:10px;">
        {"".join(_pill(s, True, idx + 1) for idx, s in enumerate(top5))}
      </div>
      <div style="font-size:0.74rem; font-weight:700; color:#78716c; margin:14px 0 7px 0;">❄️ 최근 3개월 가장 많이 빠진 소외 테마 하위 3개 (내부 상대 방어 1·2·3위)</div>
      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:10px;">
        {"".join(_pill(s, False) for s in bot3)}
      </div>
    </div>
    """)
