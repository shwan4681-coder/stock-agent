"""Wide-Moat Monopoly Screener, Warren Buffett Scorecard & Real-Time Buy Signal Engine."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
import math
import re
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import requests
import streamlit as st
import yfinance as yf

from indicators import compute_mfi, compute_rsi
from ui_components import _compact_html


# Curated global wide-moat monopoly & oligopoly universe (30 leaders across 5 core sectors)
# Qualitative moat / market share / leadership profiles are paired with 100% live Yahoo Finance financials & price signals.
MONOPOLY_UNIVERSE: dict[str, dict] = {
    # --- 반도체 · AI 인프라 ---
    "NVDA": {
        "name_kr": "엔비디아",
        "sector": "반도체·AI",
        "market_share_pct": 85,
        "moat_type": "독점 (AI GPU · CUDA 생태계)",
        "moat_note": "데이터센터 AI 가속기 점유율 ~85%+ · CUDA 소프트웨어 락인",
        "mgmt_score": 5,
        "mgmt_note": "젠슨 황 창업자 CEO · 압도적 기술 비전과 고ROIC 자본배분",
    },
    "ASML": {
        "name_kr": "ASML",
        "sector": "반도체·AI",
        "market_share_pct": 100,
        "moat_type": "완전 독점 (EUV 노광장비)",
        "moat_note": "첨단 반도체 필수 EUV 노광장비 글로벌 100% 단독 공급",
        "mgmt_score": 5,
        "mgmt_note": "장기 R&D 집중 및 글로벌 공급망 통제력 최상위",
    },
    "TSM": {
        "name_kr": "TSMC",
        "sector": "반도체·AI",
        "market_share_pct": 65,
        "moat_type": "독점적 선두 (첨단 파운드리)",
        "moat_note": "글로벌 파운드리 ~65%+(3nm/5nm 선단공정 80%+) · 고객과 비경쟁 원칙",
        "mgmt_score": 5,
        "mgmt_note": "철저한 기술 리더십·수율 관리 및 안정적 설비투자(CapEx) 규율",
    },
    "AVGO": {
        "name_kr": "브로드컴",
        "sector": "반도체·AI",
        "market_share_pct": 65,
        "moat_type": "독점적 선두 (맞춤형 AI 칩)",
        "moat_note": "하이퍼스케일러 커스텀 AI ASIC 및 고속 이더넷 스위치 점유율 ~65%+",
        "mgmt_score": 5,
        "mgmt_note": "혹 탄 CEO · 탁월한 M&A(VMware 등) 통합 및 고배당·현금흐름 경영",
    },
    "KLAC": {
        "name_kr": "KLA",
        "sector": "반도체·AI",
        "market_share_pct": 55,
        "moat_type": "독점적 선두 (반도체 검사·계측)",
        "moat_note": "웨이퍼 공정 제어·검사 장비 글로벌 점유율 ~55%+ · 미세화 필수 수혜",
        "mgmt_score": 5,
        "mgmt_note": "고마진 서비스 매출 확대 및 일관된 자사주 매입·배당 성장",
    },
    "SNPS": {
        "name_kr": "시높시스",
        "sector": "반도체·AI",
        "market_share_pct": 50,
        "moat_type": "과독점 (반도체 설계 EDA)",
        "moat_note": "케이던스와 반도체 설계 소프트웨어(EDA) 글로벌 양강 과독점",
        "mgmt_score": 5,
        "mgmt_note": "Ansys 인수로 칩-시스템 통합 설계 해자 확장 · 높은 반복 구독 매출",
    },
    "CDNS": {
        "name_kr": "케이던스 디자인",
        "sector": "반도체·AI",
        "market_share_pct": 50,
        "moat_type": "과독점 (반도체 설계 EDA)",
        "moat_note": "시높시스와 EDA 툴 양강 과독점 · AI 칩 설계 복잡도 증가 수혜",
        "mgmt_score": 5,
        "mgmt_note": "높은 전환 비용 기반 안정적 고마진 및 소프트웨어 중심 고ROIC",
    },
    "ANET": {
        "name_kr": "아리스타 네트웍스",
        "sector": "반도체·AI",
        "market_share_pct": 50,
        "moat_type": "독점적 선두 (AI 데이터센터 스위치)",
        "moat_note": "하이퍼스케일 고속(400G/800G) 클라우드 네트워킹 점유율 선두",
        "mgmt_score": 5,
        "mgmt_note": "제이슈리 울랄 CEO · 무차입 요새형 재무 및 EOS 소프트웨어 경쟁력",
    },
    "ARM": {
        "name_kr": "ARM 홀딩스",
        "sector": "반도체·AI",
        "market_share_pct": 95,
        "moat_type": "독점 (저전력 CPU 아키텍처)",
        "moat_note": "스마트폰 CPU 아키텍처 점유율 ~95%+ · 로열티·라이선스 통행세 모델",
        "mgmt_score": 4,
        "mgmt_note": "v9 아키텍처 전환으로 칩당 로열티 단가 상승 및 데이터센터 확장",
    },
    # --- 소프트웨어 · 클라우드 ---
    "MSFT": {
        "name_kr": "마이크로소프트",
        "sector": "소프트웨어·클라우드",
        "market_share_pct": 75,
        "moat_type": "독점 (기업 OS · 오피스)",
        "moat_note": "기업용 OS/오피스 ~75%+ · Azure 클라우드 및 AI 코파일럿 락인",
        "mgmt_score": 5,
        "mgmt_note": "사티아 나델라 CEO · 클라우드/AI 전환 성공 & 주주친화 배당·자사주",
    },
    "INTU": {
        "name_kr": "인튜이트",
        "sector": "소프트웨어·클라우드",
        "market_share_pct": 75,
        "moat_type": "독점 (미국 세무·회계 SW)",
        "moat_note": "TurboTax(개인세무)·QuickBooks(중소기업 회계) 미국 점유율 ~75%+",
        "mgmt_score": 5,
        "mgmt_note": "높은 전환비용과 가격결정력 · AI 기반 금융 플랫폼 확장",
    },
    "NOW": {
        "name_kr": "서비스나우",
        "sector": "소프트웨어·클라우드",
        "market_share_pct": 55,
        "moat_type": "독점적 선두 (기업 IT 워크플로우)",
        "moat_note": "포춘 500 기업의 85%+ 도입 · 98%대 갱신율의 엔터프라이즈 표준",
        "mgmt_score": 5,
        "mgmt_note": "빌 맥더멋 CEO · 탁월한 대형 엔터프라이즈 영업력 및 AI 에이전트 확장",
    },
    "CRWD": {
        "name_kr": "크라우드스트라이크",
        "sector": "소프트웨어·클라우드",
        "market_share_pct": 50,
        "moat_type": "선두 과독점 (클라우드 보안)",
        "moat_note": "차세대 클라우드 엔드포인트 보안(Falcon) 플랫폼 모듈 확장성",
        "mgmt_score": 4,
        "mgmt_note": "조지 커츠 창업자 CEO · 높은 잉여현금흐름 마진과 플랫폼 통합 전략",
    },
    # --- 금융 · 결제 · 데이터 ---
    "FICO": {
        "name_kr": "페어 아이작 (FICO)",
        "sector": "금융·데이터",
        "market_share_pct": 90,
        "moat_type": "독점 (미국 표준 신용점수)",
        "moat_note": "미국 모기지·대출 심사 표준 FICO 스코어 점유율 ~90% · 초강력 가격결정력",
        "mgmt_score": 5,
        "mgmt_note": "윌 랜싱 CEO · 강력한 가격 인상 전략과 공격적 자사주 소각",
    },
    "V": {
        "name_kr": "비자",
        "sector": "금융·데이터",
        "market_share_pct": 53,
        "moat_type": "과독점 (글로벌 카드 결제망)",
        "moat_note": "글로벌 카드 결제 점유율 ~53% · 인플레이션 수혜 통행세 비즈니스",
        "mgmt_score": 5,
        "mgmt_note": "안정적 65%+ 영업이익률 유지 · 지속적 배당 성장 및 자사주 매입",
    },
    "MA": {
        "name_kr": "마스터카드",
        "sector": "금융·데이터",
        "market_share_pct": 50,
        "moat_type": "과독점 (비자와 글로벌 양강)",
        "moat_note": "비자와 글로벌 결제망 양강 과독점 · 부가가치 보안/데이터 매출 고성장",
        "mgmt_score": 5,
        "mgmt_note": "초고ROE 자본효율성 · 꾸준한 주주환원 정책",
    },
    "SPGI": {
        "name_kr": "S&P 글로벌",
        "sector": "금융·데이터",
        "market_share_pct": 50,
        "moat_type": "과독점 (신용평가 · S&P500 지수)",
        "moat_note": "무디스와 글로벌 신용평가 양강 과독점 · S&P 500 지수 라이선스 통행세",
        "mgmt_score": 5,
        "mgmt_note": "50년 이상 배당귀족 · IHS Markit 합병으로 데이터 해자 강화",
    },
    "MCO": {
        "name_kr": "무디스",
        "sector": "금융·데이터",
        "market_share_pct": 50,
        "moat_type": "과독점 (워렌 버핏 핵심 보유주)",
        "moat_note": "S&P와 글로벌 채권 신용평가 양강 과독점 · 버크셔 해서웨이 장기 보유",
        "mgmt_score": 5,
        "mgmt_note": "신용평가 규제 장벽 + Analytics 구독 매출 비중 확대로 안정성 극대화",
    },
    "MSCI": {
        "name_kr": "MSCI",
        "sector": "금융·데이터",
        "market_share_pct": 65,
        "moat_type": "독점적 표준 (글로벌 기관 지수)",
        "moat_note": "글로벌 ETF·연기금 벤치마크 지수 라이선스 및 포트폴리오 분석 표준",
        "mgmt_score": 5,
        "mgmt_note": "헨리 페르난데스 CEO · 50%대 초고영업이익률 및 강력한 주주환원",
    },
    # --- 빅테크 · 플랫폼 · 소비재 ---
    "GOOGL": {
        "name_kr": "알파벳 (구글)",
        "sector": "플랫폼·소비재",
        "market_share_pct": 90,
        "moat_type": "독점 (글로벌 검색 · 유튜브)",
        "moat_note": "글로벌 검색 점유율 ~90% · 유튜브·안드로이드·구글 클라우드 생태계",
        "mgmt_score": 4,
        "mgmt_note": "막대한 현금창출력 기반 AI 자체 칩(TPU) 투자 및 자사주 매입 확대",
    },
    "META": {
        "name_kr": "메타",
        "sector": "플랫폼·소비재",
        "market_share_pct": 60,
        "moat_type": "과독점 (글로벌 SNS 네트워크)",
        "moat_note": "일활성이용자 32억+ · 인스타그램/페이스북/왓츠앱 대체불가 네트워크 효과",
        "mgmt_score": 4,
        "mgmt_note": "마크 저커버그 창업자 CEO · 효율성 개선 및 오픈소스 AI 투자",
    },
    "AAPL": {
        "name_kr": "애플",
        "sector": "플랫폼·소비재",
        "market_share_pct": 60,
        "moat_type": "독점적 생태계 (프리미엄 iOS)",
        "moat_note": "글로벌 프리미엄 스마트폰·활성 기기 22억대 · 앱스토어/서비스 고마진 락인",
        "mgmt_score": 5,
        "mgmt_note": "팀 쿡 CEO · 워렌 버핏이 극찬한 공급망 관리 및 역대급 자사주 매입",
    },
    "AMZN": {
        "name_kr": "아마존",
        "sector": "플랫폼·소비재",
        "market_share_pct": 50,
        "moat_type": "독점적 선두 (AWS · 미국 커머스)",
        "moat_note": "글로벌 클라우드(AWS) 1위 + 프라임 물류망·고마진 광고 사업 급성장",
        "mgmt_score": 5,
        "mgmt_note": "앤디 재시 CEO · 물류 지역화 효율 개선으로 영업이익률 구조적 도약",
    },
    "NFLX": {
        "name_kr": "넷플릭스",
        "sector": "플랫폼·소비재",
        "market_share_pct": 50,
        "moat_type": "독점적 1위 (글로벌 프리미엄 OTT)",
        "moat_note": "전 세계 3억+ 유료 구독자 · 규모의 경제로 경쟁사 대비 압도적 수익성",
        "mgmt_score": 5,
        "mgmt_note": "광고 요금제·계정 공유 단속 성공으로 FCF 및 영업이익률 급상승",
    },
    "BKNG": {
        "name_kr": "부킹 홀딩스",
        "sector": "플랫폼·소비재",
        "market_share_pct": 65,
        "moat_type": "독점적 선두 (유럽·글로벌 숙박 OTA)",
        "moat_note": "Booking.com·아고다 기반 글로벌 호텔 예약 네트워크 효과",
        "mgmt_score": 5,
        "mgmt_note": "글렌 포겔 CEO · 자산 경량(Asset-light) 초고현금흐름 및 자사주 소각",
    },
    "MELI": {
        "name_kr": "메르카도리브레",
        "sector": "플랫폼·소비재",
        "market_share_pct": 55,
        "moat_type": "독점적 1위 (중남미 이커머스·핀테크)",
        "moat_note": "중남미 아마존+페이팔(Mercado Pago) 결합 생태계 압도적 1위",
        "mgmt_score": 5,
        "mgmt_note": "마르코스 갈페린 창업자 CEO · 중남미 디지털 금융·물류 인프라 장악",
    },
    "COST": {
        "name_kr": "코스트코",
        "sector": "플랫폼·소비재",
        "market_share_pct": 60,
        "moat_type": "독점적 1위 (창고형 멤버십 유통)",
        "moat_note": "멤버십 갱신율 ~93% · 규모의 경제(Scale Economies Shared) 찰리 멍거 최애주",
        "mgmt_score": 5,
        "mgmt_note": "철저한 최저마진·고객신뢰 원칙과 안정적 멤버십 수수료 수익 구조",
    },
    # --- 헬스케어 · 바이오 ---
    "ISRG": {
        "name_kr": "인튜이티브 서지컬",
        "sector": "헬스케어",
        "market_share_pct": 80,
        "moat_type": "독점 (수술용 로봇 다빈치)",
        "moat_note": "최소침습 로봇수술 글로벌 점유율 ~80% · 소모품 반복매출 구조",
        "mgmt_score": 5,
        "mgmt_note": "무차입 요새형 재무구조 · 의료진 교육 생태계 기반 장기 독점 구축",
    },
    "LLY": {
        "name_kr": "일라이 릴리",
        "sector": "헬스케어",
        "market_share_pct": 55,
        "moat_type": "과독점 선두 (비만·당뇨 GLP-1)",
        "moat_note": "마운자로·젭바운드 기반 글로벌 비만치료제 시장 과독점 선도",
        "mgmt_score": 5,
        "mgmt_note": "데이비드 릭스 CEO · 대규모 R&D 및 생산설비 선제 투자로 격차 확대",
    },
    "IDXX": {
        "name_kr": "아이덱스 래버러토리스",
        "sector": "헬스케어",
        "market_share_pct": 55,
        "moat_type": "독점적 선두 (반려동물 진단)",
        "moat_note": "동물병원 진단기기 설치 후 소모품·시약 반복매출(Razor & Blade) 해자",
        "mgmt_score": 5,
        "mgmt_note": "99%에 가까운 고객 유지율과 높은 ROIC 기반 자본배분",
    },
}


def _pick_row(df: pd.DataFrame | None, candidates: list[str]) -> pd.Series | None:
    if df is None or df.empty:
        return None
    idx_map = {str(k).strip().lower(): k for k in df.index}
    for cand in candidates:
        key = idx_map.get(cand.lower())
        if key is not None:
            s = df.loc[key].dropna()
            if not s.empty:
                return s
    return None


def _safe_float(val) -> float | None:
    if val is None:
        return None
    try:
        f = float(val)
        return None if (math.isnan(f) or math.isinf(f)) else f
    except Exception:
        return None


_FX_CACHE: dict[str, float] = {"USD": 1.0}
_FX_FALLBACK: dict[str, float] = {"TWD": 0.031, "EUR": 1.06, "GBP": 1.27, "JPY": 0.0065, "KRW": 0.00073, "CNY": 0.14}
_KNOWN_FIN_CURRENCY: dict[str, str] = {"TSM": "TWD", "ASML": "EUR"}
SCREENER_SCHEMA_V = "v7_dcf_gated_strong_buy"
MODULE_REV = "r16_compact_table_fit"

US_TOP_MCAP_CATALOG: dict[str, tuple[str, str]] = {
    "AAPL": ("애플", "빅테크·플랫폼"),
    "NVDA": ("엔비디아", "반도체·AI"),
    "MSFT": ("마이크로소프트", "빅테크·AI"),
    "AMZN": ("아마존", "빅테크·플랫폼"),
    "GOOGL": ("알파벳 (구글)", "빅테크·AI"),
    "META": ("메타 플랫폼스", "빅테크·플랫폼"),
    "AVGO": ("브로드컴", "반도체·AI"),
    "TSM": ("TSMC", "반도체·AI"),
    "SPCX": ("스페이스X", "우주·AI·방산"),
    "ANT": ("앤트로픽", "AI·소프트웨어"),
    "TSLA": ("테슬라", "전기차·AI"),
    "BRK-B": ("버크셔 해서웨이", "금융·지주"),
    "LLY": ("일라이 릴리", "헬스케어"),
    "WMT": ("월마트", "소비재·유통"),
    "SKHY": ("SK하이닉스 (ADR)", "반도체·AI"),
    "MU": ("마이크론", "반도체·AI"),
    "JPM": ("JP모건 체이스", "금융"),
    "V": ("비자", "금융·결제"),
    "XOM": ("엑슨모빌", "에너지"),
    "MA": ("마스터카드", "금융·결제"),
    "ORCL": ("오라클", "소프트웨어·AI"),
    "COST": ("코스트코", "소비재·유통"),
    "NFLX": ("넷플릭스", "빅테크·플랫폼"),
    "JNJ": ("존슨앤존슨", "헬스케어"),
    "PG": ("프록터앤갬블", "소비재·유통"),
    "ABBV": ("애브비", "헬스케어"),
    "HD": ("홈디포", "소비재·유통"),
    "BAC": ("뱅크오브아메리카", "금융"),
    "PLTR": ("팔란티어", "소프트웨어·AI"),
    "ASML": ("ASML", "반도체·AI"),
    "UNH": ("유나이티드헬스", "헬스케어"),
    "CRM": ("세일즈포스", "소프트웨어·AI"),
    "CVX": ("셰브론", "에너지"),
    "KO": ("코카콜라", "소비재·유통"),
    "TMUS": ("T-모바일", "통신"),
    "MRK": ("머크", "헬스케어"),
    "AMD": ("AMD", "반도체·AI"),
    "CSCO": ("시스코", "네트워크·IT"),
    "WFC": ("웰스파고", "금융"),
    "PM": ("필립모리스", "소비재·유통"),
    "PEP": ("펩시코", "소비재·유통"),
    "IBM": ("IBM", "소프트웨어·AI"),
    "ABT": ("애보트", "헬스케어"),
    "MCD": ("맥도날드", "소비재·유통"),
    "LIN": ("린데", "산업재·소재"),
    "GE": ("GE 에어로스페이스", "산업재·항공"),
    "GS": ("골드만삭스", "금융"),
    "DIS": ("월트디즈니", "미디어·플랫폼"),
    "INTU": ("인튜이트", "소프트웨어·AI"),
    "NOW": ("서비스나우", "소프트웨어·AI"),
    "CAT": ("캐터필러", "산업재·소재"),
    "RTX": ("RTX (레이시온)", "산업재·항공"),
    "ISRG": ("인튜이티브 서지컬", "헬스케어"),
    "UBER": ("우버", "빅테크·플랫폼"),
    "QCOM": ("퀄컴", "반도체·AI"),
    "TXN": ("텍사스 인스트루먼트", "반도체·AI"),
    "BKNG": ("부킹 홀딩스", "빅테크·플랫폼"),
    "MS": ("모건스탠리", "금융"),
    "BLK": ("블랙록", "금융"),
}

_DUAL_CLASS_SKIP = {"GOOG", "BRK-A", "BRK.A", "NWS", "FOX", "BABA.F"}
_SECTOR_EN_TO_KR = {
    "Technology": "테크·AI",
    "Communication Services": "빅테크·플랫폼",
    "Consumer Cyclical": "소비재·유통",
    "Consumer Defensive": "필수소비재",
    "Financial Services": "금융",
    "Healthcare": "헬스케어",
    "Industrials": "산업재",
    "Energy": "에너지",
    "Basic Materials": "소재",
    "Utilities": "유틸리티",
    "Real Estate": "리츠·부동산",
}


def format_mcap_usd(mcap_usd: float | None) -> str:
    if not mcap_usd or mcap_usd <= 0:
        return "-"
    if mcap_usd >= 1e12:
        return f"${mcap_usd / 1e12:.2f}T"
    if mcap_usd >= 1e9:
        return f"${mcap_usd / 1e9:,.0f}B"
    return f"${mcap_usd / 1e6:,.0f}M"


@st.cache_data(ttl=1800, show_spinner=False)
def fetch_us_marketcap_top50(mcap_v: str = "v2_dynamic") -> list[dict]:
    """Dynamically fetch live US Market Cap TOP 50 via Yahoo Finance Screener (includes new IPOs like ANT, SPCX)."""
    _ = mcap_v
    rows: list[dict] = []

    # Primary: live dynamic Yahoo Finance EquityQuery screener (1 single API call, zero blind spots)
    try:
        q = yf.EquityQuery(
            "and",
            [
                yf.EquityQuery("eq", ["region", "us"]),
                yf.EquityQuery("gt", ["intradaymarketcap", 50_000_000_000]),
            ],
        )
        res = yf.screen(q, size=80, sortField="intradaymarketcap", sortAsc=False)
        quotes = res.get("quotes", []) if isinstance(res, dict) else []
        seen: set[str] = set()
        for qt in quotes:
            sym = str(qt.get("symbol") or "").strip().upper()
            if not sym or sym in seen or sym in _DUAL_CLASS_SKIP:
                continue
            # Filter out non-US OTC 5-letter 'F'/'Y' tickers unless explicitly listed/recognized
            if len(sym) == 5 and sym.endswith(("F", "Y")) and sym not in US_TOP_MCAP_CATALOG:
                continue
            mc = _safe_float(qt.get("marketCap"))
            lp = _safe_float(qt.get("regularMarketPrice"))
            chg = _safe_float(qt.get("regularMarketChangePercent")) or 0.0
            if not mc or not lp:
                continue
            seen.add(sym)
            if sym in US_TOP_MCAP_CATALOG:
                name_kr, sector = US_TOP_MCAP_CATALOG[sym]
            else:
                name_kr = qt.get("shortName") or qt.get("longName") or sym
                raw_sec = qt.get("sectorDisp") or qt.get("sector") or ""
                sector = _SECTOR_EN_TO_KR.get(raw_sec, raw_sec or "미국 대형주")
            rows.append(
                {
                    "symbol": sym,
                    "name_kr": name_kr,
                    "sector": sector,
                    "mcap_usd": mc,
                    "mcap_str": format_mcap_usd(mc),
                    "price": lp,
                    "chg_pct": chg,
                    "in_monopoly": sym in MONOPOLY_UNIVERSE,
                }
            )
    except Exception:
        rows = []

    # Fallback: parallel fast_info over curated mega-cap catalog if screener endpoint is throttled
    if len(rows) < 25:
        def _one(sym: str) -> dict | None:
            try:
                fi = yf.Ticker(sym).fast_info
                mc = _safe_float(fi.get("marketCap")) if hasattr(fi, "get") else _safe_float(getattr(fi, "market_cap", None))
                lp = _safe_float(fi.get("lastPrice")) if hasattr(fi, "get") else _safe_float(getattr(fi, "last_price", None))
                pc = _safe_float(fi.get("previousClose")) if hasattr(fi, "get") else _safe_float(getattr(fi, "previous_close", None))
                if not mc or not lp:
                    return None
                chg = ((lp - pc) / pc * 100.0) if (pc and pc > 0) else 0.0
                name_kr, sector = US_TOP_MCAP_CATALOG[sym]
                return {
                    "symbol": sym,
                    "name_kr": name_kr,
                    "sector": sector,
                    "mcap_usd": mc,
                    "mcap_str": format_mcap_usd(mc),
                    "price": lp,
                    "chg_pct": chg,
                    "in_monopoly": sym in MONOPOLY_UNIVERSE,
                }
            except Exception:
                return None

        rows = []
        with ThreadPoolExecutor(max_workers=10) as pool:
            futs = {pool.submit(_one, sym): sym for sym in US_TOP_MCAP_CATALOG}
            for fut in as_completed(futs, timeout=25):
                try:
                    res = fut.result(timeout=8)
                    if res:
                        rows.append(res)
                except Exception:
                    continue

    rows.sort(key=lambda x: x["mcap_usd"], reverse=True)
    top50 = rows[:50]
    for rank, r in enumerate(top50, 1):
        r["rank"] = rank
    return top50

_SEC_HEADERS = {"User-Agent": "StockAgentDashboard/1.0 (personal-analytics@stockagent.local)"}
_SEC_REV_TAGS_US = [
    "RevenueFromContractWithCustomerExcludingAssessedTax",
    "Revenues",
    "RevenueFromContractWithCustomerIncludingAssessedTax",
    "SalesRevenueNet",
    "SalesRevenueGoodsNet",
    "SalesRevenueServicesNet",
]
_SEC_REV_TAGS_IFRS = ["Revenue", "RevenueFromContractsWithCustomers"]
_SEC_OP_TAGS_US = ["OperatingIncomeLoss"]
_SEC_OP_TAGS_IFRS = ["ProfitLossFromOperatingActivities", "OperatingIncomeLoss"]


@st.cache_data(ttl=86400, show_spinner=False)
def _load_sec_cik_map() -> dict[str, str]:
    """Fetch official SEC ticker -> 10-digit CIK map once per day (free, zero API key)."""
    try:
        r = requests.get("https://www.sec.gov/files/company_tickers.json", headers=_SEC_HEADERS, timeout=12)
        if r.status_code == 200:
            data = r.json()
            return {v["ticker"].upper(): str(v["cik_str"]).zfill(10) for v in data.values() if v.get("ticker")}
    except Exception:
        pass
    return {}


def _extract_sec_annual_by_unit(facts_root: dict, ns_tags_list: list[tuple[str, list[str]]]) -> dict[str, dict[str, tuple[float, str, str]]]:
    """Extract {unit: {year: (val, tag, filed)}} for full-year (~330-385d) 10-K / 20-F entries."""
    by_unit: dict[str, dict[str, tuple[float, str, str]]] = {}
    for ns, tags in ns_tags_list:
        ns_dict = facts_root.get(ns, {})
        for tag in tags:
            if tag not in ns_dict:
                continue
            units = ns_dict[tag].get("units", {})
            for unit_key, entries in units.items():
                if unit_key not in ("USD", "TWD", "EUR", "GBP", "JPY", "CNY", "KRW"):
                    continue
                unit_bucket = by_unit.setdefault(unit_key, {})
                for item in entries:
                    if item.get("form", "") not in ("10-K", "20-F", "10-K/A", "20-F/A"):
                        continue
                    start, end, val = item.get("start"), item.get("end"), item.get("val")
                    if not start or not end or val is None:
                        continue
                    try:
                        days = (date.fromisoformat(end) - date.fromisoformat(start)).days
                    except Exception:
                        continue
                    if not (330 <= days <= 385):
                        continue
                    yr = end[:4]
                    filed = item.get("filed", "")
                    prev = unit_bucket.get(yr)
                    # Keep higher-priority tag unless same tag has a newer filing
                    if prev is None or (prev[1] == tag and filed > prev[2]):
                        unit_bucket[yr] = (float(val), tag, filed)
    return by_unit


@st.cache_data(ttl=86400, show_spinner=False)
def _fetch_sec_raw_annual(symbol: str, preferred_curr: str = "USD") -> tuple[list[dict], str]:
    """Fetch up to 10 years of annual Revenue (USD-converted) & Operating Margin from SEC EDGAR."""
    sym = symbol.strip().upper()
    cik = _load_sec_cik_map().get(sym)
    if not cik:
        return [], ""
    try:
        resp = requests.get(
            f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json",
            headers=_SEC_HEADERS,
            timeout=12,
        )
        if resp.status_code != 200:
            return [], ""
        facts = resp.json().get("facts", {})
    except Exception:
        return [], ""

    rev_by_u = _extract_sec_annual_by_unit(facts, [("us-gaap", _SEC_REV_TAGS_US), ("ifrs-full", _SEC_REV_TAGS_IFRS)])
    op_by_u = _extract_sec_annual_by_unit(facts, [("us-gaap", _SEC_OP_TAGS_US), ("ifrs-full", _SEC_OP_TAGS_IFRS)])
    if not rev_by_u:
        return [], ""

    # Pick the single currency with the deepest multi-year coverage (keeps YoY % distortion-free)
    pref = (preferred_curr or "USD").upper()
    best_unit = max(
        rev_by_u.keys(),
        key=lambda u: (len(rev_by_u[u]), 1 if u == pref else (0.5 if u == "USD" else 0.0)),
    )
    fx = _fx_to_usd(best_unit)
    revs = rev_by_u[best_unit]
    ops = op_by_u.get(best_unit, {})

    rows = []
    for yr in sorted(revs.keys()):
        rv = revs[yr][0]
        if rv <= 0:
            continue
        op_entry = ops.get(yr)
        opm = (op_entry[0] / rv * 100.0) if (op_entry is not None and rv > 0) else None
        rows.append(
            {
                "year": yr,
                "revenue_usd": rv * fx,
                "op_margin_pct": opm,
            }
        )
    return rows, best_unit


def get_10y_annual_rows_usd(symbol: str, yahoo_rows: list[dict], fin_curr: str = "USD") -> tuple[list[dict], str]:
    """Merge SEC EDGAR 10Y history with latest Yahoo Finance years, all normalized to USD."""
    pref_curr = fin_curr or _KNOWN_FIN_CURRENCY.get(symbol.upper(), "USD")
    sec_rows, sec_unit = _fetch_sec_raw_annual(symbol, preferred_curr=pref_curr)
    merged: dict[str, dict] = {r["year"]: r.copy() for r in sec_rows}

    y_fx = _fx_to_usd(pref_curr)
    for yr_row in yahoo_rows or []:
        yr = str(yr_row["year"])
        rv = yr_row.get("revenue")
        if not rv or rv <= 0:
            continue
        # Add newest Yahoo year (e.g. recently closed FY before SEC 20-F XBRL indexing) or fill missing OPM
        if yr not in merged:
            merged[yr] = {
                "year": yr,
                "revenue_usd": rv * y_fx,
                "op_margin_pct": yr_row.get("op_margin_pct"),
            }
        elif merged[yr].get("op_margin_pct") is None and yr_row.get("op_margin_pct") is not None:
            merged[yr]["op_margin_pct"] = yr_row.get("op_margin_pct")

    ordered = [merged[y] for y in sorted(merged.keys())][-10:]
    if sec_rows:
        curr_note = f" ({sec_unit}→USD 환산)" if sec_unit and sec_unit != "USD" else ""
        src = f"SEC EDGAR 10-K/20-F · Yahoo Finance{curr_note}"
    else:
        curr_note = f" ({pref_curr}→USD 환산)" if pref_curr != "USD" else ""
        src = f"Yahoo Finance{curr_note}"
    return ordered, src


def _compute_forward_3y_bundle(
    symbol: str,
    last_year_str: str,
    last_rev_usd: float,
    last_opm_pct: float | None,
    fin_curr: str = "USD",
    ticker_obj: yf.Ticker | None = None,
) -> tuple[list[dict], float | None, float | None]:
    """Fetch 3Y forward Wall Street estimates (0y/+1y Revenue+EPS + +2y Consensus EPS) & 3Y averages."""
    sym = symbol.strip().upper()
    m_yr = re.search(r"\d{4}", str(last_year_str))
    base_yr = int(m_yr.group()) if m_yr else 2025

    re_df = pd.DataFrame()
    ee_df = pd.DataFrame()
    end_dates: dict[str, str] = {}
    nq_rows: list[dict] = []

    def _get_yf():
        t = ticker_obj if ticker_obj is not None else yf.Ticker(sym)
        r_est = t.revenue_estimate
        e_est = t.earnings_estimate
        ed = {}
        try:
            raw = t._data.get_raw_json(
                f"https://query2.finance.yahoo.com/v10/finance/quoteSummary/{sym}",
                params={"modules": "earningsTrend"},
            )
            for item in raw.get("quoteSummary", {}).get("result", [{}])[0].get("earningsTrend", {}).get("trend", []):
                p = item.get("period")
                if p in ("0y", "+1y") and item.get("endDate"):
                    ed[p] = str(item["endDate"])
        except Exception:
            pass
        return r_est, e_est, ed

    def _get_nasdaq():
        nsym = sym.replace("-", ".")
        hdr = {
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
            ),
            "Accept": "application/json, text/plain, */*",
        }
        resp = requests.get(f"https://api.nasdaq.com/api/analyst/{nsym}/earnings-forecast", headers=hdr, timeout=4)
        if resp.status_code != 200:
            return []
        yf_obj = (resp.json().get("data") or {}).get("yearlyForecast") or {}
        return yf_obj.get("rows") or []

    with ThreadPoolExecutor(max_workers=2) as pool:
        fyf = pool.submit(_get_yf)
        fnq = pool.submit(_get_nasdaq)
        try:
            re_df, ee_df, end_dates = fyf.result()
        except Exception:
            pass
        try:
            nq_rows = fnq.result()
        except Exception:
            pass

    if re_df is None or re_df.empty or "0y" not in re_df.index:
        return [], None, None

    rev_curr = fin_curr
    if "currency" in re_df.columns:
        cval = str(re_df.loc["0y", "currency"] or "").strip().upper()
        if cval and cval != "NAN":
            rev_curr = cval
    fx = _fx_to_usd(rev_curr)

    nq_by_yr: dict[int, tuple[float, int]] = {}
    for nr in nq_rows:
        m_nq = re.search(r"(\d{4})", str(nr.get("fiscalEnd", "")))
        eps_nq = _safe_float(nr.get("consensusEPSForecast"))
        cnt_nq = int(_safe_float(nr.get("noOfEstimates")) or 0)
        if m_nq and eps_nq is not None:
            nq_by_yr[int(m_nq.group(1))] = (eps_nq, cnt_nq)

    est_rows: list[dict] = []
    prev_rev = float(last_rev_usd) if (last_rev_usd and last_rev_usd > 0) else 0.0
    prev_opm = float(last_opm_pct) if last_opm_pct is not None else None
    last_rev_g = None
    last_eps_g = None
    last_est_yr = base_yr

    for period_key in ("0y", "+1y"):
        if period_key not in re_df.index:
            continue
        avg_rev = _safe_float(re_df.loc[period_key, "avg"])
        if not avg_rev or avg_rev <= 0:
            continue
        rev_usd = avg_rev * fx

        ed = end_dates.get(period_key, "")
        yr_num = int(ed[:4]) if (len(ed) >= 4 and ed[:4].isdigit()) else (last_est_yr + 1)
        if yr_num <= last_est_yr:
            yr_num = last_est_yr + 1

        rev_g = ((rev_usd / prev_rev) - 1.0) if prev_rev > 0 else _safe_float(re_df.loc[period_key].get("growth"))
        eps_g = _safe_float(ee_df.loc[period_key, "growth"]) if (ee_df is not None and period_key in ee_df.index and "growth" in ee_df.columns) else None
        eps_val = _safe_float(ee_df.loc[period_key, "avg"]) if (ee_df is not None and period_key in ee_df.index and "avg" in ee_df.columns) else None
        n_an = int(_safe_float(re_df.loc[period_key].get("numberOfAnalysts")) or 0)

        # Normalize one-time 0y GAAP distortion (e.g. AMZN/GOOGL) if Nasdaq same-basis consensus >= 5 analysts shows positive growth
        if period_key == "+1y" and eps_g is not None and eps_g < -0.05 and rev_g is not None and rev_g > 0.08:
            if yr_num in nq_by_yr and (yr_num - 1) in nq_by_yr:
                nq_e2, nq_c2 = nq_by_yr[yr_num]
                nq_e1, nq_c1 = nq_by_yr[yr_num - 1]
                if nq_c2 >= 5 and nq_c1 >= 5 and nq_e1 > 0 and nq_e2 > nq_e1:
                    eps_g = (nq_e2 / nq_e1) - 1.0

        est_opm = prev_opm
        if prev_opm is not None and eps_g is not None and rev_g is not None and (1.0 + rev_g) > 0.35 and (1.0 + eps_g) > 0.35:
            raw_opm = prev_opm * (1.0 + eps_g) / (1.0 + rev_g)
            est_opm = max(-30.0, min(85.0, max(prev_opm - 6.0, min(prev_opm + 6.0, raw_opm))))

        est_rows.append(
            {
                "year": f"{yr_num}E",
                "year_int": yr_num,
                "revenue_usd": rev_usd,
                "rev_g_pct": rev_g * 100.0 if rev_g is not None else None,
                "eps_g_pct": eps_g * 100.0 if eps_g is not None else None,
                "op_margin_pct": est_opm,
                "eps": eps_val,
                "analysts": n_an,
                "kind": f"컨센서스 ({n_an}명)" if n_an > 0 else "컨센서스",
            }
        )
        prev_rev = rev_usd
        prev_opm = est_opm
        last_rev_g = rev_g
        last_eps_g = eps_g
        last_est_yr = yr_num

    # Year 3 (+2y): link to Nasdaq Consensus EPS (+2y) safely, bounded by Year 2 revenue trend
    if est_rows and prev_rev > 0:
        y3_yr = last_est_yr + 1
        rev_g_3 = None
        eps_g_3 = None
        y3_kind = "추세 둔화 추정"
        y3_eps = None
        y3_an = 0

        if y3_yr in nq_by_yr and last_est_yr in nq_by_yr:
            eps3, cnt3 = nq_by_yr[y3_yr]
            eps2, _ = nq_by_yr[last_est_yr]
            if eps2 >= 0.50 and eps3 > 0 and cnt3 >= 2:
                eps_g_3 = max(-0.25, min(0.85, (eps3 / eps2) - 1.0))
                lev = (last_rev_g / last_eps_g) if (last_rev_g is not None and last_eps_g is not None and last_eps_g > 0.03) else 0.90
                lev = max(0.55, min(1.15, lev))
                rev_g_3 = eps_g_3 * lev
                if last_rev_g is not None and last_rev_g > 0.05:
                    rev_g_3 = max(last_rev_g * 0.50, min(last_rev_g * 1.05, rev_g_3))
                else:
                    rev_g_3 = max(-0.20, min(0.60, rev_g_3))
                y3_eps = eps3
                y3_an = cnt3
                y3_kind = f"컨센서스 EPS연동 ({cnt3}명)"

        if rev_g_3 is None and last_rev_g is not None:
            rev_g_3 = max(-0.15, min(0.50, last_rev_g * 0.72))
        if eps_g_3 is None and last_eps_g is not None:
            eps_g_3 = max(-0.20, min(0.50, last_eps_g * 0.72))

        if rev_g_3 is not None:
            rev_3 = prev_rev * (1.0 + rev_g_3)
            est_opm_3 = prev_opm
            if prev_opm is not None and eps_g_3 is not None and (1.0 + rev_g_3) > 0.35 and (1.0 + eps_g_3) > 0.35:
                raw_opm3 = prev_opm * (1.0 + eps_g_3) / (1.0 + rev_g_3)
                est_opm_3 = max(-30.0, min(85.0, max(prev_opm - 4.0, min(prev_opm + 4.0, raw_opm3))))
            est_rows.append(
                {
                    "year": f"{y3_yr}E",
                    "year_int": y3_yr,
                    "revenue_usd": rev_3,
                    "rev_g_pct": rev_g_3 * 100.0,
                    "eps_g_pct": eps_g_3 * 100.0 if eps_g_3 is not None else None,
                    "op_margin_pct": est_opm_3,
                    "eps": y3_eps,
                    "analysts": y3_an,
                    "kind": y3_kind,
                }
            )

    rev_gs = [r["rev_g_pct"] for r in est_rows if r.get("rev_g_pct") is not None]
    eps_gs = [r["eps_g_pct"] for r in est_rows if r.get("eps_g_pct") is not None]
    fwd_rev_3y_avg = (sum(rev_gs) / len(rev_gs)) if rev_gs else None
    fwd_eps_3y_avg = (sum(eps_gs) / len(eps_gs)) if eps_gs else None
    return est_rows, fwd_rev_3y_avg, fwd_eps_3y_avg


@st.cache_data(ttl=3600, show_spinner=False)
def _fetch_forward_3y_estimates(
    symbol: str,
    last_year_str: str,
    last_rev_usd: float,
    last_opm_pct: float | None,
    fin_curr: str = "USD",
) -> list[dict]:
    est_rows, _, _ = _compute_forward_3y_bundle(
        symbol=symbol,
        last_year_str=last_year_str,
        last_rev_usd=last_rev_usd,
        last_opm_pct=last_opm_pct,
        fin_curr=fin_curr,
    )
    return est_rows


_SEC_NI_TAGS_US = ["NetIncomeLoss"]
_SEC_NI_TAGS_IFRS = ["ProfitLoss", "ProfitLossAttributableToOwnersOfParent"]


@st.cache_data(ttl=1800, show_spinner=False)
def _fetch_ttm_eps_anchors(symbol: str, fallback_mcap_usd: float | None = None, fallback_price: float | None = None) -> tuple[float | None, list[tuple[str, float]]]:
    """Return (current_trailing_eps_usd, [(end_date_iso, ttm_net_income), ...]) for split/FX/ADR-safe daily PER."""
    sym = symbol.strip().upper()
    t = yf.Ticker(sym)

    trailing_eps = None
    try:
        info = t.info or {}
        trailing_eps = _safe_float(info.get("trailingEps"))
        if trailing_eps is None:
            tpe = _safe_float(info.get("trailingPE"))
            cp = _safe_float(info.get("currentPrice")) or fallback_price
            if tpe and tpe > 0 and cp and cp > 0:
                trailing_eps = cp / tpe
    except Exception:
        info = {}

    # Collect quarterly Net Income (preferred: SEC EDGAR 8~12 quarters -> Yahoo quarterly_income_stmt fallback)
    q_ni_points: dict[str, float] = {}
    cik = _load_sec_cik_map().get(sym)
    if cik:
        try:
            resp = requests.get(
                f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json",
                headers=_SEC_HEADERS,
                timeout=10,
            )
            if resp.status_code == 200:
                facts = resp.json().get("facts", {})
                by_u: dict[str, dict[str, tuple[float, str]]] = {}
                for ns, tags in [("us-gaap", _SEC_NI_TAGS_US), ("ifrs-full", _SEC_NI_TAGS_IFRS)]:
                    ns_d = facts.get(ns, {})
                    for tag in tags:
                        if tag not in ns_d:
                            continue
                        for u_key, entries in ns_d[tag].get("units", {}).items():
                            if u_key not in ("USD", "TWD", "EUR", "GBP", "JPY"):
                                continue
                            bkt = by_u.setdefault(u_key, {})
                            for item in entries:
                                if item.get("form", "") not in ("10-Q", "10-K", "20-F", "6-K"):
                                    continue
                                st_d, en_d, val = item.get("start"), item.get("end"), item.get("val")
                                if not st_d or not en_d or val is None:
                                    continue
                                try:
                                    days = (date.fromisoformat(en_d) - date.fromisoformat(st_d)).days
                                except Exception:
                                    continue
                                # Single-quarter entries (~70-110 days)
                                if 70 <= days <= 110:
                                    filed = item.get("filed", "")
                                    prev = bkt.get(en_d)
                                    if prev is None or filed > prev[1]:
                                        bkt[en_d] = (float(val), filed)
                if by_u:
                    best_u = max(by_u.keys(), key=lambda u: len(by_u[u]))
                    q_ni_points = {k: v[0] for k, v in by_u[best_u].items()}
        except Exception:
            pass

    # Merge Yahoo quarterly Net Income (especially helpful for recent quarters & ADRs like TSM/ASML)
    try:
        q_inc = t.quarterly_income_stmt
        ni_q = _pick_row(q_inc, ["Net Income", "Net Income Common Stockholders", "Net Income Continuous Operations"])
        if ni_q is not None:
            y_pts = {str(dt)[:10]: float(val) for dt, val in ni_q.dropna().items() if _safe_float(val) is not None}
            if len(y_pts) >= 4 and len(q_ni_points) < 6:
                q_ni_points = y_pts
            else:
                for dt_s, v in y_pts.items():
                    if dt_s not in q_ni_points:
                        q_ni_points[dt_s] = v
    except Exception:
        pass

    # Build rolling 4-quarter TTM Net Income checkpoints
    ttm_ni_series: list[tuple[str, float]] = []
    sorted_q = sorted(q_ni_points.items())
    if len(sorted_q) >= 4:
        for i in range(3, len(sorted_q)):
            ttm_val = sum(sorted_q[j][1] for j in range(i - 3, i + 1))
            if ttm_val > 0:
                ttm_ni_series.append((sorted_q[i][0], ttm_val))

    # Cloud fallback if info.trailingEps was throttled
    if (trailing_eps is None or trailing_eps <= 0) and ttm_ni_series and fallback_mcap_usd and fallback_price and fallback_price > 0:
        fx = _fx_to_usd(_KNOWN_FIN_CURRENCY.get(sym, "USD"))
        latest_ttm_ni_usd = ttm_ni_series[-1][1] * fx
        if latest_ttm_ni_usd > 0:
            est_pe = fallback_mcap_usd / latest_ttm_ni_usd
            if 1.0 <= est_pe <= 300.0:
                trailing_eps = fallback_price / est_pe

    return trailing_eps, ttm_ni_series


def _compute_daily_per_series(s: dict, sub: pd.DataFrame) -> tuple[pd.Series | None, float | None]:
    """Compute split/FX/ADR-safe daily Trailing PER series over the 1Y window."""
    trailing_eps, ttm_ni = _fetch_ttm_eps_anchors(
        s["symbol"],
        fallback_mcap_usd=s.get("mcap_usd"),
        fallback_price=s.get("price"),
    )
    if trailing_eps is None or trailing_eps <= 0 or sub.empty:
        return None, None

    if len(ttm_ni) >= 2 and ttm_ni[-1][1] > 0:
        latest_ni = ttm_ni[-1][1]
        # Shift quarter-end by +35 days (approx earnings release date) so PER steps when results publish
        anchors = [
            (pd.Timestamp(dt_s) + pd.Timedelta(days=35), trailing_eps * (ni_v / latest_ni))
            for dt_s, ni_v in ttm_ni
            if ni_v > 0
        ]
        eps_vals = []
        for ts in sub.index:
            cur_eps = anchors[0][1]
            for a_dt, a_eps in anchors:
                if ts >= a_dt:
                    cur_eps = a_eps
                else:
                    break
            eps_vals.append(cur_eps)
        eps_s = pd.Series(eps_vals, index=sub.index)
    else:
        eps_s = pd.Series(trailing_eps, index=sub.index)

    per_s = (sub["Close"] / eps_s).replace([np.inf, -np.inf], np.nan)
    per_s = per_s.where((per_s > 0) & (per_s <= 250.0))
    if per_s.dropna().empty:
        return None, None
    return per_s, float(per_s.dropna().iloc[-1])


def _fx_to_usd(curr: str | None) -> float:
    """Convert foreign financial statement currency to USD (fixes Yahoo ADR currency mismatch)."""
    c = (curr or "USD").strip().upper()
    if c in _FX_CACHE:
        return _FX_CACHE[c]
    try:
        pair = yf.Ticker(f"{c}USD=X").history(period="5d")
        if pair is not None and not pair.empty:
            rate = float(pair["Close"].iloc[-1])
            if rate > 0:
                _FX_CACHE[c] = rate
                return rate
    except Exception:
        pass
    try:
        inv = yf.Ticker(f"{c}=X").history(period="5d")
        if inv is not None and not inv.empty:
            val = float(inv["Close"].iloc[-1])
            if val > 0:
                _FX_CACHE[c] = 1.0 / val
                return _FX_CACHE[c]
    except Exception:
        pass
    return _FX_FALLBACK.get(c, 1.0)


def compute_dcf_ev(fcf0: float, g1_5: float, g6_10: float, r: float = 0.10, g_term: float = 0.03) -> float:
    """Two-stage 10-year Buffett DCF Enterprise Value."""
    if r <= g_term:
        r = g_term + 0.01
    pv = 0.0
    fcf = fcf0
    for t in range(1, 11):
        g = g1_5 if t <= 5 else g6_10
        fcf = fcf * (1.0 + g)
        pv += fcf / ((1.0 + r) ** t)
    tv = fcf * (1.0 + g_term) / (r - g_term)
    pv += tv / ((1.0 + r) ** 10)
    return pv


def compute_reverse_dcf_growth(target_ev: float, fcf0: float, r: float = 0.10, g_term: float = 0.03) -> float | None:
    """Binary search for the 10-year annual FCF growth rate (%) baked into current Enterprise Value."""
    if fcf0 <= 0 or target_ev <= 0:
        return None
    lo, hi = -0.20, 0.65
    for _ in range(36):
        mid = (lo + hi) / 2.0
        g6_10 = mid * 0.70 if mid > g_term else mid
        ev = compute_dcf_ev(fcf0, mid, g6_10, r=r, g_term=g_term)
        if ev < target_ev:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0 * 100.0


def recompute_valuation_at_rate(s: dict, discount_rate_pct: float = 10.0) -> dict:
    """Instant interactive Reverse DCF & Conservative Buffett DCF recalculation for slider UI."""
    r = discount_rate_pct / 100.0
    fcf_usd = s.get("fcf_for_dcf_usd")
    ev_usd = s.get("ev_usd")
    mcap_usd = s.get("mcap_usd")
    cash_usd = s.get("cash_usd") or 0.0
    debt_usd = s.get("debt_usd") or 0.0
    shares = s.get("shares")
    rev_cagr = s.get("rev_cagr_pct") or 10.0
    price = s["price"]

    eff_shares = (mcap_usd / price) if (mcap_usd and price > 0) else shares
    if not fcf_usd or fcf_usd <= 0 or not ev_usd or ev_usd <= 0 or not eff_shares:
        return {"implied_g": None, "fair_price": None, "upside_pct": None, "assumed_g": None}

    implied_g = compute_reverse_dcf_growth(ev_usd, fcf_usd, r=r, g_term=0.03)
    g1_5 = max(0.04, min(0.18, (rev_cagr / 100.0) * 0.85))
    g6_10 = max(0.04, g1_5 * 0.60)
    ev_fair = compute_dcf_ev(fcf_usd, g1_5, g6_10, r=r, g_term=0.03)
    eq_fair = ev_fair + cash_usd - debt_usd
    fair_price = max(0.0, eq_fair / eff_shares)
    upside_pct = ((fair_price / price) - 1.0) * 100.0 if price > 0 else None
    return {
        "implied_g": implied_g,
        "fair_price": fair_price,
        "upside_pct": upside_pct,
        "assumed_g": g1_5 * 100.0,
    }


def analyze_single_stock(
    symbol: str,
    custom_share_pct: int | None = None,
    custom_mgmt_score: int | None = None,
) -> dict:
    """Fetch live Yahoo Finance financials + price indicators and evaluate Monopoly + Buffett criteria."""
    sym = symbol.strip().upper()
    meta = MONOPOLY_UNIVERSE.get(
        sym,
        {
            "name_kr": sym,
            "sector": "사용자 지정",
            "market_share_pct": custom_share_pct if custom_share_pct is not None else 50,
            "moat_type": "사용자 입력 종목 (해자 직접 확인)",
            "moat_note": "시장 점유율·경영진 항목은 슬라이더로 직접 조정 가능합니다.",
            "mgmt_score": custom_mgmt_score if custom_mgmt_score is not None else 4,
            "mgmt_note": "재무 ROIC/ROE와 경영진 주주환원 이력을 함께 확인하세요.",
        },
    ).copy()

    if custom_share_pct is not None:
        meta["market_share_pct"] = custom_share_pct
    if custom_mgmt_score is not None:
        meta["mgmt_score"] = custom_mgmt_score

    ticker = yf.Ticker(sym)
    hist = ticker.history(period="2y", interval="1d", auto_adjust=False)
    if hist is None or hist.empty:
        raise RuntimeError(f"'{sym}' 주가 데이터를 찾을 수 없습니다. 티커를 확인해 주세요.")
    if isinstance(hist.columns, pd.MultiIndex):
        hist.columns = [c[0] for c in hist.columns]
    if getattr(hist.index, "tz", None) is not None:
        hist.index = hist.index.tz_localize(None)
    hist = hist[["Open", "High", "Low", "Close", "Volume"]].dropna(subset=["Close"])

    hist["RSI_14"] = compute_rsi(hist["Close"], 14)
    hist["MFI_14"] = compute_mfi(hist["High"], hist["Low"], hist["Close"], hist["Volume"], 14)
    hist["MA_50"] = hist["Close"].rolling(50).mean()
    hist["MA_200"] = hist["Close"].rolling(200).mean()

    price = float(hist["Close"].iloc[-1])
    prev = float(hist["Close"].iloc[-2]) if len(hist) >= 2 else price
    chg_pct = ((price - prev) / prev * 100.0) if prev else 0.0
    high_2y = float(hist["High"].max())
    dd_pct = ((price / high_2y) - 1.0) * 100.0 if high_2y > 0 else 0.0
    rsi = _safe_float(hist["RSI_14"].iloc[-1])
    mfi = _safe_float(hist["MFI_14"].iloc[-1])

    try:
        info = ticker.info or {}
    except Exception:
        info = {}

    if sym not in MONOPOLY_UNIVERSE:
        meta["name_kr"] = info.get("shortName") or info.get("longName") or sym
        meta["sector"] = info.get("sector") or meta["sector"]

    # Annual statements (Yahoo Finance provides 4~5 annual fiscal periods; reliable even when ticker.info is throttled)
    try:
        inc = ticker.income_stmt
    except Exception:
        inc = pd.DataFrame()
    try:
        bs = ticker.balance_sheet
    except Exception:
        bs = pd.DataFrame()
    try:
        cf = ticker.cashflow
    except Exception:
        cf = pd.DataFrame()

    rev_s = _pick_row(inc, ["Total Revenue", "Operating Revenue", "Revenue"])
    gp_s = _pick_row(inc, ["Gross Profit"])
    cor_s = _pick_row(inc, ["Cost Of Revenue", "Reconciled Cost Of Revenue"])
    op_s = _pick_row(inc, ["Operating Income", "Total Operating Income As Reported", "EBIT"])
    ni_s = _pick_row(inc, ["Net Income", "Net Income Common Stockholders", "Net Income Continuous Operations"])
    eps_s = _pick_row(inc, ["Diluted EPS", "Basic EPS"])
    fcf_s = _pick_row(cf, ["Free Cash Flow"])

    eq_s = _pick_row(bs, ["Stockholders Equity", "Common Stock Equity", "Total Equity Gross Minority Interest"])
    assets_s = _pick_row(bs, ["Total Assets"])
    debt_s = _pick_row(bs, ["Total Debt", "Long Term Debt And Capital Lease Obligation", "Long Term Debt"])
    net_debt_s = _pick_row(bs, ["Net Debt"])
    ca_s = _pick_row(bs, ["Current Assets"])
    cl_s = _pick_row(bs, ["Current Liabilities"])

    def _latest_val(series: pd.Series | None) -> float | None:
        if series is None or series.empty:
            return None
        s_sorted = series.sort_index()
        for val in reversed(s_sorted.values):
            f = _safe_float(val)
            if f is not None:
                return f
        return None

    annual_rows = []
    if rev_s is not None:
        rev_sorted = rev_s.sort_index()
        for dt_col, rev_val in rev_sorted.items():
            rv = _safe_float(rev_val)
            if not rv or rv <= 0:
                continue
            op_val = _safe_float(op_s.get(dt_col)) if (op_s is not None and dt_col in op_s.index) else None
            op_margin = (op_val / rv * 100.0) if op_val is not None else None
            fcf_val = _safe_float(fcf_s.get(dt_col)) if (fcf_s is not None and dt_col in fcf_s.index) else None
            fcf_margin_y = (fcf_val / rv * 100.0) if fcf_val is not None else None
            yr_label = str(dt_col)[:4]
            annual_rows.append(
                {
                    "year": yr_label,
                    "revenue": rv,
                    "op_income": op_val,
                    "op_margin_pct": op_margin,
                    "fcf_margin_pct": fcf_margin_y,
                }
            )

    # 1. Revenue CAGR (Multi-year annual CAGR)
    rev_cagr_pct = None
    if len(annual_rows) >= 2:
        r_start = annual_rows[0]["revenue"]
        r_end = annual_rows[-1]["revenue"]
        n_years = len(annual_rows) - 1
        if r_start > 0 and r_end > 0 and n_years > 0:
            rev_cagr_pct = ((r_end / r_start) ** (1.0 / n_years) - 1.0) * 100.0

    recent_rev_growth = _safe_float(info.get("revenueGrowth"))
    if recent_rev_growth is not None:
        recent_rev_growth *= 100.0
    if rev_cagr_pct is None:
        rev_cagr_pct = recent_rev_growth

    # 2. Operating margin 5Y consistency (>= 20%)
    valid_op_margins = [r["op_margin_pct"] for r in annual_rows if r["op_margin_pct"] is not None]
    op_years_total = len(valid_op_margins)
    op_years_pass = sum(1 for m in valid_op_margins if m >= 20.0)
    latest_op_margin = valid_op_margins[-1] if valid_op_margins else (
        _safe_float(info.get("operatingMargins")) * 100.0 if _safe_float(info.get("operatingMargins")) is not None else None
    )
    avg_op_margin = float(np.mean(valid_op_margins)) if valid_op_margins else latest_op_margin

    # 3. Warren Buffett core fundamental criteria (statements-backed so never N/A on Cloud)
    latest_rev = annual_rows[-1]["revenue"] if annual_rows else _latest_val(rev_s)
    latest_op_inc = annual_rows[-1]["op_income"] if annual_rows else _latest_val(op_s)
    latest_ni = _latest_val(ni_s)
    latest_eq = _latest_val(eq_s)
    latest_assets = _latest_val(assets_s)
    latest_debt = _latest_val(debt_s)
    latest_net_debt = _latest_val(net_debt_s)
    latest_ca = _latest_val(ca_s)
    latest_cl = _latest_val(cl_s)

    gm_raw = _safe_float(info.get("grossMargins"))
    gross_margin_pct = gm_raw * 100.0 if gm_raw is not None else None
    if gross_margin_pct is None and latest_rev and latest_rev > 0:
        latest_gp = _latest_val(gp_s)
        if latest_gp is None:
            latest_cor = _latest_val(cor_s)
            if latest_cor is not None:
                latest_gp = latest_rev - latest_cor
        if latest_gp is not None:
            gross_margin_pct = latest_gp / latest_rev * 100.0

    roe_raw = _safe_float(info.get("returnOnEquity"))
    roe_pct = roe_raw * 100.0 if roe_raw is not None else None
    roa_pct = (latest_ni / latest_assets * 100.0) if (latest_ni is not None and latest_assets and latest_assets > 0) else None
    negative_equity_buyback = bool(latest_eq is not None and latest_eq <= 0 and latest_ni is not None and latest_ni > 0)
    if roe_pct is None and not negative_equity_buyback and latest_ni is not None and latest_eq and latest_eq > 0:
        roe_pct = latest_ni / latest_eq * 100.0

    fcf_info = _safe_float(info.get("freeCashflow"))
    rev_info = _safe_float(info.get("totalRevenue"))
    fcf_margin_pct = (fcf_info / rev_info * 100.0) if (fcf_info is not None and rev_info and rev_info > 0) else None
    if fcf_margin_pct is None and annual_rows:
        valid_fcf = [r["fcf_margin_pct"] for r in annual_rows if r["fcf_margin_pct"] is not None]
        if valid_fcf:
            fcf_margin_pct = valid_fcf[-1]

    current_ratio = _safe_float(info.get("currentRatio"))
    if current_ratio is None and latest_ca is not None and latest_cl and latest_cl > 0:
        current_ratio = latest_ca / latest_cl

    dte = _safe_float(info.get("debtToEquity"))
    net_debt_to_op = (
        (latest_net_debt / latest_op_inc)
        if (latest_net_debt is not None and latest_op_inc and latest_op_inc > 0)
        else ((latest_debt / latest_op_inc) if (latest_debt is not None and latest_op_inc and latest_op_inc > 0) else None)
    )
    if dte is None and not negative_equity_buyback:
        if latest_debt is not None and latest_eq and latest_eq > 0:
            dte = latest_debt / latest_eq * 100.0
        elif latest_debt is None and latest_eq and latest_eq > 0:
            dte = 0.0

    trailing_pe = _safe_float(info.get("trailingPE"))
    forward_pe = _safe_float(info.get("forwardPE"))
    if forward_pe is None:
        latest_eps = _latest_val(eps_s)
        if latest_eps and latest_eps > 0:
            forward_pe = price / latest_eps

    peg = _safe_float(info.get("pegRatio")) or _safe_float(info.get("trailingPegRatio"))
    peg_source = "Yahoo Finance"
    if (peg is None or peg <= 0) and forward_pe is not None and forward_pe > 0:
        eps_cagr = None
        if eps_s is not None and len(eps_s.dropna()) >= 2:
            es = eps_s.dropna().sort_index()
            e_start, e_end = _safe_float(es.iloc[0]), _safe_float(es.iloc[-1])
            n_yr = len(es) - 1
            if e_start and e_end and e_start > 0 and e_end > 0 and n_yr > 0:
                eps_cagr = ((e_end / e_start) ** (1.0 / n_yr) - 1.0) * 100.0
        growth_base = eps_cagr if (eps_cagr is not None and eps_cagr >= 3.0) else rev_cagr_pct
        if growth_base is not None and growth_base >= 3.0:
            peg = forward_pe / growth_base
            peg_source = "PER ÷ 성장률 자체 산출"
    if peg is not None and peg <= 0:
        peg = None

    # 4. Wall Street EV/EBITDA & Reverse DCF (with ADR FX conversion + AI CapEx normalization)
    fin_curr = info.get("financialCurrency") or _KNOWN_FIN_CURRENCY.get(sym) or info.get("currency") or "USD"
    fx = _fx_to_usd(fin_curr)

    fast_mcap = None
    fast_shares = None
    try:
        fi = ticker.fast_info
        if fi is not None:
            fast_mcap = _safe_float(fi.get("marketCap")) if hasattr(fi, "get") else _safe_float(getattr(fi, "market_cap", None))
            fast_shares = _safe_float(fi.get("shares")) if hasattr(fi, "get") else _safe_float(getattr(fi, "shares", None))
    except Exception:
        pass

    shares_s = _pick_row(bs, ["Ordinary Shares Number", "Share Issued"])
    cash_s = _pick_row(bs, ["Cash Cash Equivalents And Short Term Investments", "Cash And Cash Equivalents"])
    ebitda_s = _pick_row(inc, ["EBITDA", "Normalized EBITDA"])
    ocf_s = _pick_row(cf, ["Operating Cash Flow", "Cash Flow From Continuing Operating Activities"])

    raw_shares = _safe_float(info.get("sharesOutstanding")) or fast_shares or _latest_val(shares_s)
    mcap_usd = _safe_float(info.get("marketCap")) or fast_mcap or (price * raw_shares if raw_shares else None)
    # Use marketCap / price so multi-class stocks (GOOGL, V, MA) and ADRs (TSM, ASML) match quoted share price
    shares = (mcap_usd / price) if (mcap_usd and price > 0) else raw_shares
    debt_usd = ((_safe_float(info.get("totalDebt")) or latest_debt or 0.0) * fx)
    cash_usd = ((_safe_float(info.get("totalCash")) or _latest_val(cash_s) or 0.0) * fx)
    ev_usd = (mcap_usd + debt_usd - cash_usd) if mcap_usd else None

    ebitda_raw = _safe_float(info.get("ebitda")) or _latest_val(ebitda_s)
    if ebitda_raw is None and latest_op_inc is not None:
        ebitda_raw = latest_op_inc * 1.15  # conservative proxy when D&A line omitted
    ebitda_usd = (ebitda_raw * fx) if (ebitda_raw and ebitda_raw > 0) else None
    ev_ebitda = (ev_usd / ebitda_usd) if (ev_usd and ebitda_usd and ebitda_usd > 0) else None

    fcf_raw = fcf_info if (fcf_info is not None and fcf_info > 0) else _latest_val(fcf_s)
    ocf_raw = _safe_float(info.get("operatingCashflow")) or _latest_val(ocf_s)
    fcf_usd = (fcf_raw * fx) if (fcf_raw is not None and fcf_raw > 0) else None
    ocf_usd = (ocf_raw * fx) if (ocf_raw is not None and ocf_raw > 0) else None

    # Handle temporary AI Data Center CapEx surge (e.g. MSFT/META where FCF < 25% of OCF)
    dcf_note_suffix = "실제 FCF 기준 (할인율 10%)"
    fcf_for_dcf_usd = fcf_usd
    if ocf_usd and (fcf_usd is None or fcf_usd < ocf_usd * 0.25):
        fcf_for_dcf_usd = ocf_usd * 0.55  # Buffett Owner Earnings proxy (45% steady-state CapEx)
        dcf_note_suffix = "대규모 CapEx 구간 · OCF 55% 보정 (할인율 10%)"

    reverse_dcf_g = (
        compute_reverse_dcf_growth(ev_usd, fcf_for_dcf_usd, r=0.10, g_term=0.03)
        if (ev_usd and fcf_for_dcf_usd and fcf_for_dcf_usd > 0)
        else None
    )
    dcf_fair_price = None
    dcf_upside_pct = None
    if ev_usd and fcf_for_dcf_usd and fcf_for_dcf_usd > 0 and shares and shares > 0:
        base_cagr = rev_cagr_pct if rev_cagr_pct is not None else 10.0
        g1_5 = max(0.04, min(0.18, (base_cagr / 100.0) * 0.85))
        g6_10 = max(0.04, g1_5 * 0.60)
        ev_fair = compute_dcf_ev(fcf_for_dcf_usd, g1_5, g6_10, r=0.10, g_term=0.03)
        dcf_fair_price = max(0.0, (ev_fair + cash_usd - debt_usd) / shares)
        dcf_upside_pct = ((dcf_fair_price / price) - 1.0) * 100.0 if price > 0 else None

    if trailing_pe is None and mcap_usd and latest_ni and latest_ni > 0:
        est_tpe = mcap_usd / (latest_ni * fx)
        if 1.0 <= est_tpe <= 500.0:
            trailing_pe = est_tpe

    ev_ebitda_pass = ev_ebitda is not None and ev_ebitda <= 25.0
    per_eval = forward_pe if (forward_pe is not None and forward_pe > 0) else trailing_pe
    per_pass = per_eval is not None and 0 < per_eval <= 25.0

    # Cloud fallback: recompute PEG using trailing_pe (mcap/net_income) when ticker.info is throttled
    if (peg is None or peg <= 0) and per_eval is not None and per_eval > 0:
        ni_cagr = None
        if ni_s is not None and len(ni_s.dropna()) >= 2:
            ns = ni_s.dropna().sort_index()
            n_start, n_end = _safe_float(ns.iloc[0]), _safe_float(ns.iloc[-1])
            n_yr = len(ns) - 1
            if n_start and n_end and n_start > 0 and n_end > 0 and n_yr > 0:
                ni_cagr = ((n_end / n_start) ** (1.0 / n_yr) - 1.0) * 100.0
        growth_base = ni_cagr if (ni_cagr is not None and 3.0 <= ni_cagr <= 150.0) else rev_cagr_pct
        if growth_base is not None and growth_base >= 3.0:
            peg = per_eval / growth_base
            peg_source = "TTM PER ÷ 성장률 자체 산출"
    if forward_pe is not None and forward_pe > 0:
        per_value_str = f"Fwd {forward_pe:.1f}x"
        per_note_str = (
            f"향후 12개월 예상 실적 기준 주가수익비율"
            + (f" · 현재 TTM PER {trailing_pe:.1f}x" if (trailing_pe is not None and trailing_pe > 0) else "")
            + " (25x 이하 합리적 구간)"
        )
    elif trailing_pe is not None and trailing_pe > 0:
        per_value_str = f"TTM {trailing_pe:.1f}x"
        per_note_str = "최근 12개월 확정 실적(TTM) 기준 주가수익비율 (25x 이하 합리적 구간)"
    else:
        per_value_str = "N/A"
        per_note_str = "향후 12개월 예상 실적 기준 주가수익비율"
    reverse_dcf_pass = (
        reverse_dcf_g is not None
        and rev_cagr_pct is not None
        and reverse_dcf_g <= rev_cagr_pct
    )

    # ---------------- 8-Criteria Scorecard (100 pts) ----------------
    mgmt_pass = meta["mgmt_score"] >= 4
    mgmt_pts = 12 if meta["mgmt_score"] >= 5 else 9 if meta["mgmt_score"] >= 4 else 4

    rev_pass = rev_cagr_pct is not None and rev_cagr_pct >= 20.0
    if rev_cagr_pct is not None:
        rev_pts = 16 if rev_cagr_pct >= 20.0 else 11 if rev_cagr_pct >= 12.0 else 6 if rev_cagr_pct >= 7.0 else 2
    else:
        rev_pts = 5

    op_all_pass = op_years_total >= 3 and op_years_pass == op_years_total
    if op_all_pass:
        op_pts = 16
    elif op_years_total > 0 and op_years_pass >= max(1, op_years_total - 1):
        op_pts = 12
    elif latest_op_margin is not None and latest_op_margin >= 20.0:
        op_pts = 9
    else:
        op_pts = 3

    share_pct = meta["market_share_pct"]
    share_pass = share_pct >= 50
    share_pts = 16 if share_pct >= 70 else 13 if share_pct >= 50 else 5

    if roe_pct is not None:
        roe_pass = roe_pct >= 15.0
        roe_pts = 10 if roe_pct >= 20.0 else 8 if roe_pass else 3
        roe_display = f"{roe_pct:.1f}%"
        roe_note = "주주 자본으로 얼마나 높은 이익을 복리로 창출하는지 측정"
    elif negative_equity_buyback and roa_pct is not None:
        roe_pass = roa_pct >= 10.0
        roe_pts = 10 if roa_pct >= 15.0 else 8 if roe_pass else 4
        roe_display = f"ROA {roa_pct:.1f}% (자사주 소각)"
        roe_note = "대규모 자사주 소각으로 장부자본이 음수(-)인 주주환원 기업 · ROA로 대체 평가"
    else:
        roe_pass = False
        roe_pts = 3
        roe_display = "N/A"
        roe_note = "주주 자본으로 얼마나 높은 이익을 복리로 창출하는지 측정"

    gm_pass = gross_margin_pct is not None and gross_margin_pct >= 40.0
    gm_pts = 10 if (gross_margin_pct is not None and gross_margin_pct >= 55.0) else 8 if gm_pass else 3

    fcf_pass = fcf_margin_pct is not None and fcf_margin_pct >= 15.0
    fcf_pts = 10 if (fcf_margin_pct is not None and fcf_margin_pct >= 20.0) else 8 if fcf_pass else 3

    if dte is not None:
        debt_pass = dte <= 100.0
        debt_pts = 10 if dte <= 50.0 else 8 if dte <= 100.0 else 5 if (current_ratio and current_ratio >= 1.3) else 2
        debt_display = "무차입 (D/E 0.0%)" if dte < 0.5 else f"D/E {dte:.1f}%"
        debt_note = "금리 상승이나 경기 침체에도 흔들리지 않는 보수적 재무구조"
    elif net_debt_to_op is not None:
        debt_pass = net_debt_to_op <= 4.0
        debt_pts = 10 if net_debt_to_op <= 2.0 else 8 if debt_pass else 4
        debt_display = f"순부채/영업이익 {net_debt_to_op:.1f}x"
        debt_note = "자사주 소각 음수자본 기업 · 영업이익 4년치 이내 순부채 상환 여부 평가"
    else:
        debt_pass = current_ratio is not None and current_ratio >= 1.2
        debt_pts = 7 if debt_pass else 4
        debt_display = f"유동비율 {current_ratio:.2f}" if current_ratio else "N/A"
        debt_note = "금리 상승이나 경기 침체에도 흔들리지 않는 보수적 재무구조"

    moat_score = int(mgmt_pts + rev_pts + op_pts + share_pts + roe_pts + gm_pts + fcf_pts + debt_pts)

    # ---------------- Real-Time Buy Signal Engine ----------------
    # Combines Quality (moat_score) + Valuation/Discount (Drawdown, RSI, MFI, PEG)
    buy_points = 0
    buy_reasons = []

    if dd_pct <= -20.0:
        buy_points += 35
        buy_reasons.append(f"고점 대비 {dd_pct:.1f}% 깊은 할인")
    elif dd_pct <= -12.0:
        buy_points += 25
        buy_reasons.append(f"고점 대비 {dd_pct:.1f}% 조정 눌림목")
    elif dd_pct <= -6.0:
        buy_points += 12
        buy_reasons.append(f"고점 대비 {dd_pct:.1f}% 완만한 조정")

    if rsi is not None and rsi <= 32.0:
        buy_points += 25
        buy_reasons.append(f"RSI {rsi:.1f} 과매도")
    elif rsi is not None and rsi <= 42.0:
        buy_points += 14
        buy_reasons.append(f"RSI {rsi:.1f} 약세 접근")
    elif rsi is not None and rsi >= 70.0:
        buy_points -= 15
        buy_reasons.append(f"RSI {rsi:.1f} 단기 과열")

    if mfi is not None and mfi <= 30.0:
        buy_points += 15
        buy_reasons.append(f"MFI {mfi:.1f} 저점 자금이탈")
    elif mfi is not None and mfi >= 80.0:
        buy_points -= 10

    val_pts = 0
    if peg is not None and 0 < peg <= 1.5:
        val_pts += 20
        buy_reasons.append(f"PEG {peg:.2f} 저평가 성장")
    elif peg is not None and 0 < peg <= 2.2:
        val_pts += 10
        buy_reasons.append(f"PEG {peg:.2f} 합리적 밸류")
    elif per_eval is not None and 0 < per_eval <= 25.0:
        val_pts += 10
        buy_reasons.append(f"PER {per_eval:.1f}x 양호")

    if reverse_dcf_pass and ev_ebitda_pass:
        val_pts += 15
        buy_reasons.append("리버스DCF·EV/EBITDA 저평가")
    elif reverse_dcf_pass:
        val_pts += 10
        buy_reasons.append("리버스DCF 저평가")
    buy_points += min(25, val_pts)

    val_ok_for_strong = bool(reverse_dcf_pass) or (dcf_upside_pct is not None and dcf_upside_pct >= 0.0)
    if moat_score >= 80 and buy_points >= 55 and val_ok_for_strong:
        signal = "🟢 강력 매수 관심"
        signal_code = "strong_buy"
        signal_color = "#10b981"
    elif moat_score >= 72 and buy_points >= 32:
        signal = "🔵 분할 매수 관심"
        signal_code = "accumulate"
        signal_color = "#38bdf8"
        if moat_score >= 80 and buy_points >= 55 and not val_ok_for_strong:
            buy_reasons.insert(0, "기술적 과매도 · DCF 적정가 상회(분할접근)")
    elif moat_score >= 70:
        signal = "🟡 초우량 · 눌림 대기"
        signal_code = "watch"
        signal_color = "#eab308"
    else:
        signal = "⚪ 조건 일부 미달"
        signal_code = "filtered"
        signal_color = "#94a3b8"

    checklist = [
        {
            "title": "1. 훌륭한 경영진 & 자본배분",
            "passed": mgmt_pass,
            "value": f"{meta['mgmt_score']}/5점",
            "rule": "4점 이상",
            "note": meta["mgmt_note"],
        },
        {
            "title": "2. 연평균 매출 성장률 (CAGR)",
            "passed": rev_pass,
            "value": f"{rev_cagr_pct:+.1f}%" if rev_cagr_pct is not None else "N/A",
            "rule": "연 20% 이상",
            "note": f"최근 {max(1, len(annual_rows)-1)}개년 연평균 성장 (최근 분기 YoY: {recent_rev_growth:+.1f}%)" if recent_rev_growth is not None else "연간 재무제표 기준",
        },
        {
            "title": "3. 영업이익률 5년 지속성",
            "passed": op_all_pass,
            "value": f"{op_years_pass}/{op_years_total}년 (평균 {avg_op_margin:.1f}%)" if (op_years_total and avg_op_margin is not None) else "N/A",
            "rule": "매년 20% 이상",
            "note": "Yahoo Finance 최근 연간 손익계산서 전 기간 영업이익률 20% 돌파 여부",
        },
        {
            "title": "4. 시장 점유율 (독점·과독점)",
            "passed": share_pass,
            "value": f"약 {share_pct}%+",
            "rule": "50% 이상",
            "note": meta["moat_note"],
        },
        {
            "title": "5. [버핏] 자기자본이익률 (ROE)",
            "passed": roe_pass,
            "value": roe_display,
            "rule": "15% 이상 (자사주소각 ROA 10%↑)",
            "note": roe_note,
        },
        {
            "title": "6. [버핏] 가격결정력 (매출총이익률)",
            "passed": gm_pass,
            "value": f"{gross_margin_pct:.1f}%" if gross_margin_pct is not None else "N/A",
            "rule": "40% 이상",
            "note": "높은 매출총이익률은 경쟁자가 흉내 낼 수 없는 경제적 해자의 증거",
        },
        {
            "title": "7. [버핏] 주주이익 (FCF 마진)",
            "passed": fcf_pass,
            "value": f"{fcf_margin_pct:.1f}%" if fcf_margin_pct is not None else "N/A",
            "rule": "15% 이상",
            "note": "회계상 순이익이 아닌 실제 회사 금고에 쌓이는 잉여현금흐름 비율",
        },
        {
            "title": "8. [버핏] 요새형 재무건전성 (부채비율)",
            "passed": debt_pass,
            "value": debt_display,
            "rule": "D/E 100% 이하 또는 순부채 4x 이하",
            "note": debt_note,
        },
        {
            "title": "9. [밸류] 성장 대비 저평가 (PEG)",
            "passed": peg is not None and 0 < peg <= 1.5,
            "value": f"{peg:.2f}" if peg is not None else "N/A",
            "rule": "1.5 이하 (1.0 이하 저평가)",
            "note": f"PER을 성장률로 나눈 지표 · 1.5 이하는 성장성 대비 합리적 가격 ({peg_source})",
        },
        {
            "title": "10. [월가] EV/EBITDA (현금창출 밸류)",
            "passed": ev_ebitda_pass,
            "value": f"{ev_ebitda:.1f}x" if ev_ebitda is not None else "N/A",
            "rule": "25x 이하",
            "note": "부채와 현금을 반영한 기업가치(EV) 대비 실질 상각전 영업이익 배수 (통화 자동 환산)",
        },
        {
            "title": "11. [월가아재] 리버스 DCF (시장 요구 성장률)",
            "passed": reverse_dcf_pass,
            "value": f"연 {reverse_dcf_g:+.1f}%" if reverse_dcf_g is not None else "N/A",
            "rule": f"과거 CAGR({rev_cagr_pct:+.1f}%) 이하" if rev_cagr_pct is not None else "실제 성장률 이하",
            "note": (
                f"현재 주가가 요구하는 향후 10년 연평균 FCF 성장률 · {dcf_note_suffix}"
                + (f" · 보수적 적정가 ${dcf_fair_price:,.1f}" if dcf_fair_price else "")
            ),
        },
        {
            "title": "12. [밸류] 주가수익비율 (PER)",
            "passed": per_pass,
            "value": per_value_str,
            "rule": "25x 이하",
            "note": per_note_str,
        },
    ]

    fwd_3y_rows: list[dict] = []
    fwd_rev_3y_avg_pct = None
    fwd_eps_3y_avg_pct = None
    if annual_rows:
        try:
            lr_usd = float(annual_rows[-1]["revenue"]) * fx
            fwd_3y_rows, fwd_rev_3y_avg_pct, fwd_eps_3y_avg_pct = _compute_forward_3y_bundle(
                symbol=sym,
                last_year_str=str(annual_rows[-1]["year"]),
                last_rev_usd=lr_usd,
                last_opm_pct=annual_rows[-1].get("op_margin_pct"),
                fin_curr=fin_curr,
                ticker_obj=ticker,
            )
        except Exception:
            pass

    return {
        "symbol": sym,
        "name_kr": meta["name_kr"],
        "sector": meta["sector"],
        "moat_type": meta["moat_type"],
        "market_share_pct": share_pct,
        "mgmt_score": meta["mgmt_score"],
        "price": price,
        "chg_pct": chg_pct,
        "high_2y": high_2y,
        "dd_pct": dd_pct,
        "rsi": rsi,
        "mfi": mfi,
        "rev_cagr_pct": rev_cagr_pct,
        "fwd_3y_rows": fwd_3y_rows,
        "fwd_rev_3y_avg_pct": fwd_rev_3y_avg_pct,
        "fwd_eps_3y_avg_pct": fwd_eps_3y_avg_pct,
        "op_years_pass": op_years_pass,
        "op_years_total": op_years_total,
        "avg_op_margin": avg_op_margin,
        "latest_op_margin": latest_op_margin,
        "roe_pct": roe_pct,
        "roa_pct": roa_pct,
        "roe_display": roe_display,
        "gross_margin_pct": gross_margin_pct,
        "fcf_margin_pct": fcf_margin_pct,
        "dte": dte,
        "debt_display": debt_display,
        "trailing_pe": trailing_pe,
        "forward_pe": forward_pe,
        "peg": peg,
        "ev_ebitda": ev_ebitda,
        "reverse_dcf_g": reverse_dcf_g,
        "reverse_dcf_pass": reverse_dcf_pass,
        "dcf_fair_price": dcf_fair_price,
        "dcf_upside_pct": dcf_upside_pct,
        "dcf_note_suffix": dcf_note_suffix,
        "fcf_for_dcf_usd": fcf_for_dcf_usd,
        "ev_usd": ev_usd,
        "mcap_usd": mcap_usd,
        "cash_usd": cash_usd,
        "debt_usd": debt_usd,
        "shares": shares,
        "moat_score": moat_score,
        "buy_points": buy_points,
        "signal": signal,
        "signal_code": signal_code,
        "signal_color": signal_color,
        "buy_reasons": buy_reasons or ["펀더멘털 우량 · 기술적 눌림목 대기"],
        "checklist": checklist,
        "annual_rows": annual_rows,
        "fin_curr": fin_curr,
        "fx_to_usd": fx,
        "hist": hist,
    }


@st.cache_data(ttl=1800, show_spinner=False)
def scan_monopoly_universe(schema_v: str = SCREENER_SCHEMA_V) -> list[dict]:
    """Fetch and score all curated wide-moat monopoly stocks politely for Cloud stability."""
    _ = schema_v
    results = []
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(analyze_single_stock, sym): sym for sym in MONOPOLY_UNIVERSE}
        for fut in as_completed(futures, timeout=60):
            try:
                results.append(fut.result(timeout=20))
            except Exception:
                continue
    order = {"strong_buy": 0, "accumulate": 1, "watch": 2, "filtered": 3}
    results.sort(key=lambda x: (order.get(x["signal_code"], 9), -x["moat_score"], -x["buy_points"]))
    return results


@st.cache_data(ttl=900, show_spinner=False)
def analyze_custom_ticker_cached(
    symbol: str,
    share_pct: int | None = None,
    mgmt_score: int | None = None,
    schema_v: str = SCREENER_SCHEMA_V,
) -> dict:
    _ = schema_v
    return analyze_single_stock(symbol, custom_share_pct=share_pct, custom_mgmt_score=mgmt_score)


def _apple_signal_color(hex_c: str) -> str:
    return {
        "#10b981": "#1d8f34",
        "#38bdf8": "#0071e3",
        "#eab308": "#9a6700",
        "#94a3b8": "#6e6e73",
    }.get(hex_c.lower(), hex_c)


def render_monopoly_summary_cards(stocks: list[dict]) -> str:
    total = len(stocks)
    buy_cnt = sum(1 for s in stocks if s["signal_code"] in ("strong_buy", "accumulate"))
    strong_cnt = sum(1 for s in stocks if s["signal_code"] == "strong_buy")
    avg_op = np.mean([s["avg_op_margin"] for s in stocks if s["avg_op_margin"] is not None]) if stocks else 0.0
    avg_dd = np.mean([s["dd_pct"] for s in stocks]) if stocks else 0.0
    return _compact_html(f"""
    <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(210px, 1fr)); gap:14px; margin:10px 0 18px 0;">
      <div class="glass-card" style="padding:18px 20px;">
        <div class="card-kicker"><span>스캔 독점 후보</span><span class="ticker-badge">LIVE</span></div>
        <div style="font-size:1.85rem; font-weight:700; color:#1d1d1f; margin:6px 0 2px 0; letter-spacing:-0.03em; font-variant-numeric:tabular-nums;">{total}종목</div>
        <div style="font-size:0.78rem; color:#6e6e73;">글로벌 과독점 · 경제적 해자 선도주</div>
      </div>
      <div class="glass-card" style="padding:18px 20px;">
        <div class="card-kicker"><span>매수 · 분할매수 신호</span><span class="ticker-badge" style="color:#1d8f34; background:rgba(29,143,52,0.1);">강력 {strong_cnt}개</span></div>
        <div style="font-size:1.85rem; font-weight:700; color:#1d8f34; margin:6px 0 2px 0; letter-spacing:-0.03em; font-variant-numeric:tabular-nums;">{buy_cnt}종목</div>
        <div style="font-size:0.78rem; color:#6e6e73;">해자 72점↑ · 조정/과매도/저PEG</div>
      </div>
      <div class="glass-card" style="padding:18px 20px;">
        <div class="card-kicker"><span>후보군 평균 영업이익률</span><span class="ticker-badge">AVG</span></div>
        <div style="font-size:1.85rem; font-weight:700; color:#0071e3; margin:6px 0 2px 0; letter-spacing:-0.03em; font-variant-numeric:tabular-nums;">{avg_op:.1f}%</div>
        <div style="font-size:0.78rem; color:#6e6e73;">기준: 다개년 연속 20% 이상</div>
      </div>
      <div class="glass-card" style="padding:18px 20px;">
        <div class="card-kicker"><span>후보군 평균 고점 낙폭</span><span class="ticker-badge">2Y HIGH</span></div>
        <div style="font-size:1.85rem; font-weight:700; color:#c96a00; margin:6px 0 2px 0; letter-spacing:-0.03em; font-variant-numeric:tabular-nums;">{avg_dd:.1f}%</div>
        <div style="font-size:0.78rem; color:#6e6e73;">우량 독점주 할인 폭 실시간 추적</div>
      </div>
    </div>
    """)


def render_monopoly_table_html(stocks: list[dict]) -> str:
    if not stocks:
        return _compact_html('<div class="glass-card">선택한 필터 조건에 해당하는 종목이 없습니다.</div>')

    rows = []
    for s in stocks:
        sc = _apple_signal_color(s["signal_color"])
        rev_str = f"{s['rev_cagr_pct']:+.1f}%" if s["rev_cagr_pct"] is not None else "-"
        rev_col = "#1d8f34" if (s["rev_cagr_pct"] is not None and s["rev_cagr_pct"] >= 20.0) else "#1d1d1f"
        fwd_r = s.get("fwd_rev_3y_avg_pct")
        fwd_e = s.get("fwd_eps_3y_avg_pct")
        fwd_r_str = f"{fwd_r:+.1f}%" if fwd_r is not None else "-"
        fwd_e_str = f"{fwd_e:+.1f}%" if fwd_e is not None else "-"
        fwd_r_col = "#15803d" if (fwd_r is not None and fwd_r >= 15.0) else "#0071e3" if (fwd_r is not None and fwd_r >= 5.0) else "#b91c1c" if (fwd_r is not None and fwd_r < 0.0) else "#1d1d1f"
        fwd_e_col = "#15803d" if (fwd_e is not None and fwd_e >= 15.0) else "#b91c1c" if (fwd_e is not None and fwd_e < 0.0) else "#57534e"
        op_str = f"{s['avg_op_margin']:.1f}% ({s['op_years_pass']}/{s['op_years_total']}년)" if s["avg_op_margin"] is not None else "-"
        op_col = "#1d8f34" if (s["op_years_total"] >= 3 and s["op_years_pass"] == s["op_years_total"]) else "#c96a00"
        roe_str = f"ROE {s['roe_pct']:.0f}%" if s["roe_pct"] is not None else (f"ROA {s['roa_pct']:.0f}%" if s.get("roa_pct") is not None else "ROE -")
        gm_str = f"{s['gross_margin_pct']:.0f}%" if s["gross_margin_pct"] is not None else "-"
        fcf_str = f"{s['fcf_margin_pct']:.0f}%" if s["fcf_margin_pct"] is not None else "-"
        rsi_str = f"{s['rsi']:.1f}" if s["rsi"] is not None else "-"
        rsi_col = "#1d8f34" if (s["rsi"] is not None and s["rsi"] <= 35) else "#d70015" if (s["rsi"] is not None and s["rsi"] >= 70) else "#1d1d1f"
        dd_col = "#1d8f34" if s["dd_pct"] <= -15 else "#0071e3" if s["dd_pct"] <= -8 else "#6e6e73"
        pe_disp = s.get("forward_pe") or s.get("trailing_pe")
        pe_str = f"{pe_disp:.1f}x" if (pe_disp is not None and pe_disp > 0) else "-"
        peg_val = s.get("peg")
        peg_str = f"{peg_val:.2f}" if peg_val is not None else "-"
        peg_col = "#15803d" if (peg_val is not None and peg_val <= 1.5) else "#1d4ed8" if (peg_val is not None and peg_val <= 2.2) else "#b91c1c" if (peg_val is not None and peg_val > 2.5) else "#57534e"
        eveb = s.get("ev_ebitda")
        eveb_str = f"{eveb:.1f}x" if eveb is not None else "-"
        eveb_col = "#15803d" if (eveb is not None and eveb <= 22.0) else "#1d1d1f" if (eveb is not None and eveb <= 32.0) else "#b91c1c"
        rdcf = s.get("reverse_dcf_g")
        rdcf_str = f"{rdcf:+.1f}%" if rdcf is not None else "-"
        rdcf_col = "#15803d" if s.get("reverse_dcf_pass") else "#b91c1c" if (rdcf is not None and rdcf >= 25.0) else "#57534e"
        fair_p = s.get("dcf_fair_price")
        fair_up = s.get("dcf_upside_pct")
        fair_str = f"${fair_p:,.1f}" if fair_p is not None else "-"
        if fair_up is not None:
            up_str = f"{fair_up:+.1f}%"
            up_col = "#15803d" if fair_up >= 15.0 else "#1d4ed8" if fair_up >= 0.0 else "#b91c1c"
        else:
            up_str = "-"
            up_col = "#78716c"

        mcap_str = format_mcap_usd(s.get("mcap_usd"))
        rows.append(
            f'<tr style="border-bottom:1px solid rgba(0,0,0,0.06);">'
            f'<td style="padding:10px 8px; min-width:145px; max-width:175px; white-space:normal;"><b style="color:#1d1d1f; font-size:0.86rem;">{s["name_kr"]}</b> <span class="ticker-badge" style="font-size:0.68rem;">{s["symbol"]}</span> <span style="font-size:0.69rem; font-weight:600; color:#57534e; font-variant-numeric:tabular-nums;">{mcap_str}</span><div style="font-size:0.70rem; color:#6e6e73; margin-top:2px; line-height:1.3;">{s["moat_type"]} · 점유율 약 {s["market_share_pct"]}%</div></td>'
            f'<td style="padding:10px 6px; text-align:right; white-space:nowrap; font-variant-numeric:tabular-nums;"><b style="color:{fwd_r_col};">3Y {fwd_r_str}</b> · <span style="color:{fwd_e_col}; font-size:0.71rem; font-weight:600;">EPS {fwd_e_str}</span><div style="font-size:0.70rem; color:{rev_col}; font-weight:600;">과거 CAGR {rev_str}</div></td>'
            f'<td style="padding:10px 6px; text-align:right; white-space:nowrap; color:{op_col}; font-weight:600; font-variant-numeric:tabular-nums;">{op_str.replace(" (", "<br/><span style=\'font-size:0.70rem; font-weight:500; color:#6e6e73;\'>(").replace(")", ")</span>")}</td>'
            f'<td style="padding:10px 6px; text-align:center; white-space:nowrap; font-size:0.73rem; color:#6e6e73; font-variant-numeric:tabular-nums;">{roe_str}<br/>GM {gm_str} · FCF {fcf_str}</td>'
            f'<td style="padding:10px 6px; text-align:right; white-space:nowrap; color:#1d1d1f; font-weight:600; font-variant-numeric:tabular-nums;">${s["price"]:,.2f}<div style="font-size:0.70rem; color:{dd_col};">고점 {s["dd_pct"]:.1f}%</div></td>'
            f'<td style="padding:10px 6px; text-align:right; white-space:nowrap; font-variant-numeric:tabular-nums;"><b style="color:#1d1d1f;">{fair_str}</b><div style="font-size:0.70rem; font-weight:600; color:{up_col};">괴리 {up_str}</div></td>'
            f'<td style="padding:10px 6px; text-align:center; white-space:nowrap; font-variant-numeric:tabular-nums;"><span style="color:{rsi_col}; font-weight:600;">RSI {rsi_str}</span><div style="font-size:0.70rem; color:#78716c;">PER {pe_str} · <b style="color:{peg_col};">PEG {peg_str}</b></div></td>'
            f'<td style="padding:10px 6px; text-align:center; white-space:nowrap; font-variant-numeric:tabular-nums;"><b style="color:{eveb_col};">{eveb_str}</b><div style="font-size:0.70rem; color:#78716c;">요구 <b style="color:{rdcf_col};">{rdcf_str}</b></div></td>'
            f'<td style="padding:10px 6px; text-align:center; white-space:nowrap; font-weight:700; color:#1d1d1f; font-variant-numeric:tabular-nums;">{s["moat_score"]}점</td>'
            f'<td style="padding:10px 8px; text-align:center; min-width:108px; white-space:normal;"><span style="display:inline-block; padding:3px 9px; border-radius:999px; font-size:0.71rem; font-weight:700; background:{sc}16; color:{sc}; white-space:nowrap;">{s["signal"]}</span><div style="font-size:0.69rem; color:#86868b; margin-top:3px; line-height:1.25;">{s["buy_reasons"][0]}</div></td>'
            f'</tr>'
        )

    return _compact_html(f"""
    <div class="glass-card" style="padding:16px 14px;">
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px; flex-wrap:wrap; gap:6px; padding:0 4px;">
        <span style="font-weight:700; font-size:0.96rem; color:#1d1d1f;">글로벌 독점 · 과독점 스크리너</span>
        <span style="font-size:0.74rem; color:#86868b;">매수 신호 우선 → 해자 · 버핏 점수 순 · 적정가 할인율 10% 기준 · 향후 3년 예상(매출·EPS 평균)</span>
      </div>
      <div style="overflow-x:auto; -webkit-overflow-scrolling:touch;">
        <table style="width:100%; border-collapse:collapse; font-size:0.80rem;">
          <thead>
            <tr style="border-bottom:1px solid rgba(0,0,0,0.10); color:#86868b; font-size:0.71rem; font-weight:600; line-height:1.25;">
              <th style="padding:8px 8px; text-align:left;">기업 · 독점 분야</th>
              <th style="padding:8px 6px; text-align:right; white-space:nowrap;">성장률<br/>(3Y · 과거)</th>
              <th style="padding:8px 6px; text-align:right; white-space:nowrap;">영업이익률<br/>(연속)</th>
              <th style="padding:8px 6px; text-align:center; white-space:nowrap;">버핏 3대 지표</th>
              <th style="padding:8px 6px; text-align:right; white-space:nowrap;">현재가<br/>낙폭</th>
              <th style="padding:8px 6px; text-align:right; white-space:nowrap;">적정가<br/>괴리</th>
              <th style="padding:8px 6px; text-align:center; white-space:nowrap;">RSI · PER<br/>PEG</th>
              <th style="padding:8px 6px; text-align:center; white-space:nowrap;">EV/EBITDA<br/>리버스DCF</th>
              <th style="padding:8px 6px; text-align:center; white-space:nowrap;">해자</th>
              <th style="padding:8px 8px; text-align:center; white-space:nowrap;">실시간 신호</th>
            </tr>
          </thead>
          <tbody>
            {"".join(rows)}
          </tbody>
        </table>
      </div>
    </div>
    """)


def render_stock_deep_dive_html(s: dict) -> str:
    """Render minimalist Apple-style 8-criterion Monopoly & Warren Buffett scorecard."""
    items = []
    passed_cnt = sum(1 for c in s["checklist"] if c["passed"])
    for c in s["checklist"]:
        if c["passed"]:
            badge = '<span style="color:#1d8f34; font-weight:600;">✅ 충족</span>'
            bg = "#f5f5f7"
        else:
            badge = '<span style="color:#c96a00; font-weight:600;">⚠️ 점검 필요</span>'
            bg = "#fbfbfd"
        items.append(
            f'<div style="background:{bg}; border:1px solid rgba(0,0,0,0.06); border-radius:14px; padding:14px 16px;">'
            f'<div style="display:flex; justify-content:space-between; align-items:center; gap:6px;">'
            f'<span style="font-size:0.82rem; font-weight:600; color:#1d1d1f;">{c["title"]}</span>'
            f'<span style="font-size:0.74rem; white-space:nowrap; flex-shrink:0;">{badge}</span>'
            f'</div>'
            f'<div style="display:flex; justify-content:space-between; align-items:baseline; gap:8px; margin:8px 0 4px 0;">'
            f'<span style="font-size:1.15rem; font-weight:700; color:#1d1d1f; white-space:nowrap; font-variant-numeric:tabular-nums;">{c["value"]}</span>'
            f'<span style="font-size:0.72rem; color:#86868b; text-align:right;">기준 {c["rule"]}</span>'
            f'</div>'
            f'<div style="font-size:0.76rem; color:#6e6e73; line-height:1.48;">{c["note"]}</div>'
            f'</div>'
        )

    sc = _apple_signal_color(s["signal_color"])
    reasons_str = " · ".join(s["buy_reasons"])
    return _compact_html(f"""
    <div class="agent-panel" style="margin-top:12px;">
      <div class="agent-header">
        <div>
          <div style="font-size:0.75rem; color:#6e6e73; font-weight:600; letter-spacing:0.02em; text-transform:uppercase;">Wide-Moat Scorecard · {s['symbol']}</div>
          <div style="font-size:1.3rem; font-weight:700; color:#1d1d1f; margin-top:3px; letter-spacing:-0.025em;">{s['name_kr']} ({s['symbol']}) · ${s['price']:,.2f} <span style="font-size:0.9rem; color:#c96a00; font-weight:600;">고점 대비 {s['dd_pct']:.1f}%</span></div>
          <div style="font-size:0.84rem; color:#6e6e73; margin-top:4px;">{reasons_str}</div>
        </div>
        <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap;">
          <div class="agent-stance" style="background:#f5f5f7; color:#1d1d1f;">12대 기준 {passed_cnt}/{len(s['checklist'])} 충족 · {s['moat_score']}점</div>
          <div class="agent-stance" style="background:{sc}16; color:{sc};">{s['signal']}</div>
        </div>
      </div>
      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(250px, 1fr)); gap:12px; margin-top:12px;">
        {"".join(items)}
      </div>
    </div>
    """)


def build_stock_revenue_10y_chart(s: dict) -> go.Figure:
    """Full-width Apple Studio Light 10Y actual + 3Y consensus estimate USD Revenue & Operating Margin chart."""
    fin_curr = s.get("fin_curr") or _KNOWN_FIN_CURRENCY.get(s["symbol"], "USD")
    ann_10y, src_label = get_10y_annual_rows_usd(s["symbol"], s["annual_rows"], fin_curr=fin_curr)

    est_3y: list[dict] = []
    if ann_10y:
        last_row = ann_10y[-1]
        m_last = re.search(r"\d{4}", str(last_row["year"]))
        last_yr_int = int(m_last.group()) if m_last else 2025
        pre_est = [r for r in (s.get("fwd_3y_rows") or []) if int(r.get("year_int", 0)) > last_yr_int]
        if len(pre_est) >= 2:
            est_3y = pre_est
        else:
            est_3y = _fetch_forward_3y_estimates(
                s["symbol"],
                last_year_str=str(last_row["year"]),
                last_rev_usd=float(last_row["revenue_usd"]),
                last_opm_pct=last_row.get("op_margin_pct"),
                fin_curr=fin_curr,
            )

    all_rows = ann_10y + est_3y
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    max_rev_b = max([r["revenue_usd"] / 1e9 for r in all_rows], default=10.0)
    left_y_max = max_rev_b * 1.48
    opm_vals = [r["op_margin_pct"] for r in all_rows if r.get("op_margin_pct") is not None]
    right_y_min = min(0.0, min(opm_vals, default=0.0) * 1.35)
    right_y_max = max(75.0, max(opm_vals + [30.0]) * 1.26)
    opm_span = max(right_y_max - right_y_min, 1.0)

    def _opm_pos(opm_v, bar_ratio):
        opm_ratio = ((opm_v - right_y_min) / opm_span) if opm_v is not None else 0.5
        return "bottom center" if (opm_v is not None and (bar_ratio - 0.10) <= opm_ratio < bar_ratio) else "top center"

    all_years = [r["year"] for r in all_rows]

    if ann_10y:
        years = [r["year"] for r in ann_10y]
        revs_b = [r["revenue_usd"] / 1e9 for r in ann_10y]
        opms = [r["op_margin_pct"] for r in ann_10y]
        bar_texts, bar_positions, yoy_hover, opm_positions = [], [], [], []
        for idx, v in enumerate(revs_b):
            bar_ratio = (v / left_y_max) if left_y_max > 0 else 0.0
            place_inside = bar_ratio >= 0.18
            bar_positions.append("inside" if place_inside else "outside")

            if idx > 0 and revs_b[idx - 1] > 0:
                yoy = (v / revs_b[idx - 1] - 1.0) * 100.0
                if place_inside:
                    yoy_col = "#bbf7d0" if yoy >= 20.0 else "#dbeafe" if yoy >= 0.0 else "#fecaca"
                else:
                    yoy_col = "#15803d" if yoy >= 20.0 else "#0071e3" if yoy >= 0.0 else "#b91c1c"
                bar_texts.append(f"<b>${v:.1f}B</b><br><span style='color:{yoy_col};'>({yoy:+.1f}%)</span>")
                yoy_hover.append(f"{yoy:+.1f}%")
            else:
                bar_texts.append(f"<b>${v:.1f}B</b>")
                yoy_hover.append("기준연도")

            opm_positions.append(_opm_pos(opms[idx], bar_ratio))

        fig.add_trace(
            go.Bar(
                x=years,
                y=revs_b,
                name="매출 ($B · 실적)",
                marker_color="#0071e3",
                text=bar_texts,
                textposition=bar_positions,
                insidetextanchor="end",
                insidetextfont=dict(color="#ffffff", size=10),
                outsidetextfont=dict(color="#1d1d1f", size=10),
                constraintext="none",
                customdata=yoy_hover,
                hovertemplate="<b>$%{y:,.1f}B</b> · 전년 대비 <b>%{customdata}</b><extra>실적 매출</extra>",
            ),
            secondary_y=False,
        )
        fig.add_trace(
            go.Scatter(
                x=years,
                y=opms,
                name="영업이익률 (% · 실적)",
                mode="lines+markers+text",
                line=dict(color="#1d8f34", width=2.4),
                marker=dict(size=7, color="#1d8f34"),
                text=[f"<b>{v:.1f}%</b>" if v is not None else "" for v in opms],
                textposition=opm_positions,
                textfont=dict(color="#15803d", size=10),
                hovertemplate="<b>%{y:.1f}%</b><extra>실적 영업이익률</extra>",
            ),
            secondary_y=True,
        )

    if est_3y and ann_10y:
        est_years = [r["year"] for r in est_3y]
        est_revs_b = [r["revenue_usd"] / 1e9 for r in est_3y]
        est_opms = [r["op_margin_pct"] for r in est_3y]
        prev_b = ann_10y[-1]["revenue_usd"] / 1e9

        est_texts, est_positions, est_hover = [], [], []
        for idx, (v, erow) in enumerate(zip(est_revs_b, est_3y)):
            bar_ratio = (v / left_y_max) if left_y_max > 0 else 0.0
            place_inside = bar_ratio >= 0.22
            est_positions.append("inside" if place_inside else "outside")
            base_v = prev_b if idx == 0 else est_revs_b[idx - 1]
            yoy = ((v / base_v) - 1.0) * 100.0 if base_v > 0 else 0.0
            yoy_col = "#047857" if yoy >= 20.0 else "#0369a1" if yoy >= 0.0 else "#b91c1c"
            est_texts.append(f"<b>${v:.1f}B</b><br><span style='color:{yoy_col};'>({yoy:+.1f}%)</span>")
            est_hover.append([f"{yoy:+.1f}%", erow["kind"]])

        fig.add_vrect(
            x0=len(ann_10y) - 0.5,
            x1=len(all_rows) - 0.5,
            fillcolor="rgba(14, 165, 233, 0.055)",
            line_width=0,
        )
        fig.add_vline(
            x=len(ann_10y) - 0.5,
            line_dash="dash",
            line_width=1.4,
            line_color="#0284c7",
            annotation_text=" 향후 3년 예상(E) →",
            annotation_position="top left",
            annotation_font=dict(color="#0369a1", size=11),
        )
        fig.add_trace(
            go.Bar(
                x=est_years,
                y=est_revs_b,
                name="매출 ($B · 예상 E)",
                marker=dict(
                    color="rgba(56, 189, 248, 0.26)",
                    line=dict(color="#0284c7", width=1.8),
                    pattern=dict(shape="/", fgcolor="rgba(2, 132, 199, 0.35)", solidity=0.25),
                ),
                text=est_texts,
                textposition=est_positions,
                insidetextanchor="end",
                insidetextfont=dict(color="#0c4a6e", size=10),
                outsidetextfont=dict(color="#0369a1", size=10),
                constraintext="none",
                customdata=est_hover,
                hovertemplate="<b>$%{y:,.1f}B</b> · 전년 대비 <b>%{customdata[0]}</b><br>출처: %{customdata[1]}<extra>예상 매출 (E)</extra>",
            ),
            secondary_y=False,
        )

        # Bridge dotted line from last actual OPM to 3Y projected OPM
        bridge_x = [ann_10y[-1]["year"]] + est_years
        bridge_y = [ann_10y[-1]["op_margin_pct"]] + est_opms
        bridge_pos = ["top center"]
        for v_b, r_val in zip(est_opms, est_revs_b):
            bridge_pos.append(_opm_pos(v_b, (r_val / left_y_max) if left_y_max > 0 else 0.0))
        bridge_txt = [""] + [f"<b>{v:.1f}%</b>" if v is not None else "" for v in est_opms]

        fig.add_trace(
            go.Scatter(
                x=bridge_x,
                y=bridge_y,
                name="영업이익률 (% · 예상)",
                mode="lines+markers+text",
                line=dict(color="#16a34a", width=2.2, dash="dot"),
                marker=dict(size=7, color="#ffffff", line=dict(color="#16a34a", width=2.2)),
                text=bridge_txt,
                textposition=bridge_pos,
                textfont=dict(color="#15803d", size=10),
                hovertemplate="<b>%{y:.1f}%</b><extra>예상 영업이익률 (E)</extra>",
            ),
            secondary_y=True,
        )

    if all_rows:
        fig.add_hline(
            y=20.0,
            line_dash="dot",
            line_color="rgba(201, 106, 0, 0.55)",
            annotation_text=" 20% 기준",
            annotation_position="top left",
            annotation_font=dict(color="#c96a00", size=10),
            secondary_y=True,
        )

    n_yrs = len(ann_10y)
    n_est = len(est_3y)
    fig.update_yaxes(
        range=[0, left_y_max],
        tickprefix="$",
        ticksuffix="B",
        automargin=True,
        gridcolor="rgba(0,0,0,0.06)",
        tickfont=dict(color="#6e6e73", size=11),
        secondary_y=False,
    )
    fig.update_yaxes(
        range=[right_y_min, right_y_max],
        ticksuffix="%",
        automargin=True,
        gridcolor="rgba(0,0,0,0.03)",
        tickfont=dict(color="#1d8f34", size=11),
        secondary_y=True,
    )
    fig.update_xaxes(
        type="category",
        categoryorder="array",
        categoryarray=all_years,
        automargin=True,
        gridcolor="rgba(0,0,0,0.04)",
        tickfont=dict(color="#6e6e73", size=11),
    )
    est_tag = f" + 향후 {n_est}년 컨센서스(E)" if n_est > 0 else ""
    src_full = f"{src_label} · Nasdaq Consensus" if n_est >= 3 else src_label
    fig.update_layout(
        barmode="overlay",
        title=dict(
            text=f"<b>{s['symbol']} 최근 {n_yrs}년 실적{est_tag} 매출 (USD $B · YoY %) & 영업이익률 (%)</b>  <span style='font-size:11px; color:#86868b;'>{src_full}</span>",
            font=dict(color="#1d1d1f", size=14),
            x=0.0,
            xanchor="left",
        ),
        height=440,
        margin=dict(l=54, r=58, t=82, b=34),
        paper_bgcolor="#faf9f6",
        plot_bgcolor="#f5f2ec",
        font=dict(color="#1d1d1f", family="-apple-system, BlinkMacSystemFont, Pretendard, sans-serif", size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1.0, bgcolor="rgba(255,255,255,0)", font=dict(color="#6e6e73", size=11)),
        hovermode="x unified",
        hoverlabel=dict(bgcolor="#ffffff", bordercolor="#d2d2d7", font=dict(color="#1d1d1f", size=12)),
    )
    return fig


def build_stock_candle_oscillator_chart(s: dict, chart_style: str = "캔들") -> go.Figure:
    """Full-width 3-panel individual stock chart: 1Y Candlestick (or Line) + MA50/200, RSI/MFI, and Trailing PER."""
    sub = s["hist"].tail(252)
    rsi_now = s.get("rsi")
    mfi_now = s.get("mfi")
    rsi_txt = f"{rsi_now:.1f}" if rsi_now is not None else "-"
    mfi_txt = f"{mfi_now:.1f}" if mfi_now is not None else "-"

    per_s, cur_pe = _compute_daily_per_series(s, sub)
    fwd_pe = s.get("forward_pe")
    has_per = per_s is not None and not per_s.dropna().empty

    if has_per:
        avg_pe = float(per_s.dropna().mean())
        pe_title = (
            f"{s['symbol']} Trailing PER {cur_pe:.1f}x · 1년 평균 {avg_pe:.1f}x"
            + (f" · Forward PER {fwd_pe:.1f}x" if (fwd_pe is not None and fwd_pe > 0) else "")
        )
        fig = make_subplots(
            rows=3,
            cols=1,
            shared_xaxes=True,
            vertical_spacing=0.065,
            row_heights=[0.50, 0.25, 0.25],
            subplot_titles=(
                f"{s['symbol']} 최근 1년 주가 ({chart_style}) · 50일선 · 200일선 (고점 대비 {s['dd_pct']:.1f}%)",
                f"{s['symbol']} RSI(14) {rsi_txt} · MFI(14) {mfi_txt}  (과매도 ≤30 / 과열 ≥70)",
                pe_title,
            ),
        )
    else:
        fig = make_subplots(
            rows=2,
            cols=1,
            shared_xaxes=True,
            vertical_spacing=0.08,
            row_heights=[0.66, 0.34],
            subplot_titles=(
                f"{s['symbol']} 최근 1년 주가 ({chart_style}) · 50일선 · 200일선 (고점 대비 {s['dd_pct']:.1f}%)",
                f"{s['symbol']} RSI(14) {rsi_txt} · MFI(14) {mfi_txt}  (과매도 ≤30 / 과열 ≥70)",
            ),
        )

    y_min = float(sub["Low"].min()) * 0.95
    y_max = max(float(sub["High"].max()), float(s["high_2y"])) * 1.04

    if chart_style == "캔들":
        fig.add_trace(
            go.Candlestick(
                x=sub.index,
                open=sub["Open"],
                high=sub["High"],
                low=sub["Low"],
                close=sub["Close"],
                name="주가 (캔들)",
                increasing_line_color="#1d8f34",
                increasing_fillcolor="#1d8f34",
                decreasing_line_color="#d70015",
                decreasing_fillcolor="#d70015",
            ),
            row=1,
            col=1,
        )
    else:
        fig.add_trace(
            go.Scatter(
                x=sub.index,
                y=sub["Close"],
                name="종가 ($)",
                line=dict(color="#1d1d1f", width=2.2),
                hovertemplate="$%{y:,.2f}<extra>종가</extra>",
            ),
            row=1,
            col=1,
        )

    if "MA_50" in sub.columns:
        fig.add_trace(
            go.Scatter(
                x=sub.index,
                y=sub["MA_50"],
                name="50일선",
                line=dict(color="#0071e3", width=1.4),
                hovertemplate="$%{y:,.2f}<extra>MA50</extra>",
            ),
            row=1,
            col=1,
        )
    fig.add_trace(
        go.Scatter(
            x=sub.index,
            y=sub["MA_200"],
            name="200일선",
            line=dict(color="#ff9500", width=1.6, dash="dash"),
            hovertemplate="$%{y:,.2f}<extra>MA200</extra>",
        ),
        row=1,
        col=1,
    )
    fig.add_hline(
        y=s["high_2y"],
        line_dash="dash",
        line_width=1.1,
        line_color="rgba(29,29,31,0.35)",
        annotation_text=f" 2년 고점 ${s['high_2y']:,.1f}",
        annotation_position="top left",
        annotation_font=dict(color="#6e6e73", size=11),
        row=1,
        col=1,
    )

    # Row 2: RSI(14) & MFI(14)
    fig.add_hrect(y0=0, y1=30, fillcolor="rgba(29,143,52,0.08)", line_width=0, row=2, col=1)
    fig.add_hrect(y0=70, y1=100, fillcolor="rgba(215,0,21,0.07)", line_width=0, row=2, col=1)
    fig.add_hline(y=30, line_dash="dot", line_color="rgba(29,143,52,0.65)", line_width=1.1, row=2, col=1)
    fig.add_hline(y=70, line_dash="dot", line_color="rgba(215,0,21,0.55)", line_width=1.1, row=2, col=1)

    if "RSI_14" in sub.columns:
        fig.add_trace(
            go.Scatter(
                x=sub.index,
                y=sub["RSI_14"],
                name="RSI (14)",
                line=dict(color="#6366f1", width=2.0),
                hovertemplate="%{y:.1f}<extra>RSI(14)</extra>",
            ),
            row=2,
            col=1,
        )
    if "MFI_14" in sub.columns:
        fig.add_trace(
            go.Scatter(
                x=sub.index,
                y=sub["MFI_14"],
                name="MFI (14)",
                line=dict(color="#0d9488", width=1.9),
                hovertemplate="%{y:.1f}<extra>MFI(14)</extra>",
            ),
            row=2,
            col=1,
        )

    # Row 3: Daily Trailing PER + 1Y Average + Forward PER reference
    if has_per:
        avg_pe = float(per_s.dropna().mean())
        pe_min = float(per_s.dropna().min())
        pe_max = float(per_s.dropna().max())
        if fwd_pe is not None and 0 < fwd_pe <= 250.0:
            pe_min = min(pe_min, fwd_pe)
            pe_max = max(pe_max, fwd_pe)
        pad = max((pe_max - pe_min) * 0.16, 2.0)

        fig.add_trace(
            go.Scatter(
                x=sub.index,
                y=per_s,
                name="Trailing PER (배)",
                line=dict(color="#d97706", width=2.1),
                hovertemplate="<b>%{y:.1f}x</b><extra>Trailing PER</extra>",
            ),
            row=3,
            col=1,
        )
        fig.add_hline(
            y=avg_pe,
            line_dash="dash",
            line_color="rgba(87,83,78,0.65)",
            line_width=1.2,
            annotation_text=f" 1년 평균 {avg_pe:.1f}x",
            annotation_position="top left",
            annotation_font=dict(color="#57534e", size=10),
            row=3,
            col=1,
        )
        if fwd_pe is not None and 0 < fwd_pe <= 250.0:
            fig.add_hline(
                y=fwd_pe,
                line_dash="dot",
                line_color="rgba(0,113,227,0.75)",
                line_width=1.3,
                annotation_text=f"Fwd PER {fwd_pe:.1f}x ",
                annotation_position="bottom right",
                annotation_font=dict(color="#0071e3", size=10),
                row=3,
                col=1,
            )
        fig.update_yaxes(
            range=[max(0.0, pe_min - pad), pe_max + pad],
            ticksuffix="x",
            side="right",
            automargin=True,
            gridcolor="rgba(0,0,0,0.06)",
            tickfont=dict(color="#b45309", size=10),
            row=3,
            col=1,
        )

    x_span = max((sub.index[-1] - sub.index[0]).days, 10)
    x_range = [sub.index[0] - pd.Timedelta(days=5), sub.index[-1] + pd.Timedelta(days=max(7, int(x_span * 0.05)))]

    fig.update_yaxes(range=[y_min, y_max], tickprefix="$", side="right", automargin=True, gridcolor="rgba(0,0,0,0.06)", tickfont=dict(color="#6e6e73", size=11), row=1, col=1)
    fig.update_yaxes(range=[0, 100], tickvals=[20, 30, 50, 70, 80], side="right", automargin=True, gridcolor="rgba(0,0,0,0.06)", tickfont=dict(color="#6e6e73", size=10), row=2, col=1)
    fig.update_xaxes(range=x_range, rangeslider_visible=False, automargin=True, gridcolor="rgba(0,0,0,0.04)", tickfont=dict(color="#6e6e73", size=11))

    for ann_obj in fig.layout.annotations:
        if ann_obj.font is None or ann_obj.font.color is None:
            ann_obj.font = dict(color="#1d1d1f", size=13)

    fig.update_layout(
        height=720 if has_per else 550,
        margin=dict(l=40, r=68, t=68, b=30),
        paper_bgcolor="#faf9f6",
        plot_bgcolor="#f5f2ec",
        font=dict(color="#1d1d1f", family="-apple-system, BlinkMacSystemFont, Pretendard, sans-serif", size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.03, xanchor="left", x=0.0, bgcolor="rgba(255,255,255,0)", font=dict(color="#6e6e73", size=11)),
        hovermode="x unified",
        hoverlabel=dict(bgcolor="#ffffff", bordercolor="#d2d2d7", font=dict(color="#1d1d1f", size=12)),
    )
    return fig


def build_stock_financial_chart(s: dict) -> go.Figure:
    """Backwards-compatible alias returning the 10-year revenue & operating margin chart."""
    return build_stock_revenue_10y_chart(s)
