"""Dunchon 2-dong Moa Town & Life Apt 101-401 Dedicated Feasibility/Status/News Module.

Updated with Official Document:
- 둔촌2동모아주택2구역 가로주택정비사업조합 제6차 대의원회 회의자료 (2026.12.09 개최 / 2026.12.01 시행)
  * 제1호 안건: 라이프주택 관리지역 추가 편입 (관리계획 변경안, 대의원회 논의 → 2027.01.16 임시총회 상정 예정)
  * 제2호 안건: 구역계 변경 및 사업시행계획 변경 (추정비례율 131.33% → 141.85%, 일반분양수입 3배 확대)
  * 제7호 안건: 2027.01.16 임시총회 — 수의계약 시공사 ㈜대우건설 선정 및 관리계획 변경 의결 예정
"""

from __future__ import annotations

import base64
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import quote
import xml.etree.ElementTree as ET

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

from realestate.data_fetcher import fetch_molit_apt_rents, fetch_molit_apt_trades


def _compact(html: str) -> str:
    return "\n".join(line.strip() for line in html.splitlines() if line.strip())


# ==============================================================================
# 1. Personalized Profile: Dunchon-dong Life Apartment 101-dong 401-ho
# ==============================================================================
LIFE_APT_PROFILE = {
    "apt_name": "둔촌동 라이프아파트",
    "unit_label": "101동 401호",
    "address": "서울시 강동구 둔촌동 544 · 544-1 일원 (풍성로65길 29)",
    "lot_no": "둔촌동 544 외 (다필지 합산)",
    "lawd_cd": "11740",
    "build_year": 1993,
    "build_month": 3,
    "age_years": 33,
    "households": 78,
    "max_floors": 12,
    "total_land_m2": 3662.0,
    "exclu_m2": 84.65,
    "supply_py": 28.0,
    "land_share_m2": 44.0,
    "land_share_py": 13.30,
    "land_official_per_m2_won": 8_384_000,
    "land_official_per_py_man": 2771.6,
    "land_official_total_eok": 3.69,
    "official_price_2026_eok": 5.50,
    "official_price_range_str": "5.31억 ~ 5.74억",
    "far_pct": 201,
    "bcr_pct": 24,
    "my_buy_price_eok": 12.50,
    "latest_price_eok": 12.50,
    "latest_range_str": "12.0억 ~ 12.7억 (2026.10~11 실거래)",
    "prev_year_eok": 8.18,
    "est_jeonse_eok": 5.50,
    "nearby_foreon_eok": 27.80,
}

# Official Feasibility Comparison from 6th Delegate Meeting (2026.12.09)
DELEGATE_MEETING_SUMMARY = {
    "doc_title": "둔촌2동모아주택2구역 제6차 대의원회 회의자료 (2026.12.01 시행)",
    "delegate_date": "2026년 12월 9일(수) 오후 6시",
    "general_meeting_date": "2027년 1월 16일(토)",
    "builder_candidate": "㈜대우건설 (수의계약 선정 총회 상정)",
    "trust_company": "신영부동산신탁㈜ (2026.10.14 강동구 제2026-182호 사업대행 고시)",
    "appraisers": "㈜하나감정평가법인 · ㈜미래새한감정평가법인 (2026.09.05 선정)",
    "architect": "㈜종합건축사사무소 에이에이 (2026.09.05 선정)",
    "life_status_badge": "🔥 라이프주택 편입: 제6차 대의원회 논의 단계 (2026.12.09 → 2027.01.16 총회 상정 예정)",
    "area_total_before_m2": 65326.84,
    "area_total_after_m2": 71068.59,
    "area_total_inc_m2": 5741.75,
    "z2_area_after_manage_m2": 23300.00,  # 관리계획 변경안 2구역 면적 (라이프 포함 확대)
    "prop_rate_before": 131.33,
    "prop_rate_after": 141.85,
    "const_cost_py_man": 840,             # 변경안 공식 건축시설공사비 평당 840만원
    "official_gen_py_man": 5700,          # 변경안 공식 추정 일반분양가 (59형 기준 평당 5,700만원)
    "official_mem_ratio_pct": 70.0,       # 변경안 공식 조합원분양가 = 일반분양의 약 70% (30% 할인)
}

FEASIBILITY_COMPARE_ROWS: list[tuple[str, str, str, str]] = [
    ("모아타운 전체 관리지역", "65,326.84㎡", "71,068.59㎡", "+5,741.75㎡ (라이프주택 추가 편입)"),
    ("구역면적 / 대지면적 (2구역)", "15,593㎡ / 14,729㎡", "16,751㎡ / 16,323㎡", "+1,158㎡ (관리계획 최종 23,300㎡ 확대)"),
    ("최고 층수 / 건폐율", "지하3~지상 31층 / 27.47%", "지하3~지상 35층 / 18.30%", "+4층 상향 · 건폐율 -9.17%p 쾌적성↑"),
    ("용적률 / 세대당 주차", "299.95% / 1.40대 (704대)", "299.98% / 1.40대 (783대)", "법정상한 300% 풀활용 · +79대"),
    ("신축 세대수 (임대 포함)", "503세대 (임대 139세대)", "559세대 (임대 113세대)", "총 +56세대 · 임대 -26세대 대폭 감축"),
    ("조합·일반 분양 세대수", "364세대 (84형 148·59형 182)", "446세대 (59형 208·74형 60·84형 96)", "분양물량 +82세대 (+22.5%) 수익성 급증"),
    ("일반분양 매각수입 (추정)", "871.5억 원", "2,617.1억 원", "+1,745.5억 원 (약 3.0배 폭증!)"),
    ("총 수입금액 (추정)", "4,742.5억 원", "5,871.7억 원", "+1,129.2억 원 (평당 5,700만 · 조합원 70%)"),
    ("총 정비사업비 (추정)", "2,326.0억 원", "2,843.3억 원", "평당 공사비 840만 · 신탁44억·예비비80억 반영"),
    ("종전자산 추산액", "1,840.0억 원", "2,134.8억 원", "+294.9억 (편입 필지 포함)"),
    ("🏆 공식 추정 비례율", "131.33%", "141.85%", "+10.52%p 대폭 상승 (분담금 경감)"),
]

LIFE_PRICE_HISTORY: list[tuple[str, float, str]] = [
    ("2021-09", 9.60, "2021 상승장 전고점대"),
    ("2022-11", 7.60, "2022 고금리 조정기"),
    ("2023-08", 7.90, "특례보금자리 반등"),
    ("2024-06", 8.05, "모아타운 고시 후 횡보"),
    ("2025-01", 8.18, "28평형 10층 실거래 (8.18억)"),
    ("2025-06", 8.45, "10층 실거래 (8.45억)"),
    ("2025-11", 9.80, "조합인가·통합 기대 반영"),
    ("2026-04", 11.10, "전 구역 조합설립 완료"),
    ("2026-10", 12.50, "전용 84㎡ 12.0~12.7억 신고가 · 내 매수"),
]

# Unified Dunchon 2-dong Moa Town Roadmap updated with exact Dec 2026 ~ Jan 2027 milestones
UNIFIED_MOATOWN_STAGES: list[dict] = [
    {"step": "1단계", "name": "관리계획 고시 · 조합인가", "date": "2023.12 ~ 2026.03", "state": "done", "note": "서울시 고시 제2023-605호 · 1·2·3구역 조합설립 완료"},
    {"step": "2단계", "name": "설계·감평·신탁사 확정", "date": "2026.09 ~ 2026.10", "state": "done", "note": "에이에이 설계 · 하나/미래새한 감평 · 신영부동산신탁 고시"},
    {"step": "3단계", "name": "제6차 대의원회 (현재)", "date": "2026.12.09", "state": "current", "note": "🔥 라이프주택 편입 관리계획 변경 논의 · 교통/경관·CM 선정"},
    {"step": "4단계", "name": "시공자 선정 임시총회", "date": "2027.01.16 예정", "state": "current", "note": "㈜대우건설 수의계약 선정 & 관리계획 변경(라이프 편입) 의결"},
    {"step": "5단계", "name": "사업시행인가 · 감정평가", "date": "예상 2027 ~ 2028", "state": "pending", "note": "통합 건축심의 · 종전자산 감정평가(하나/미래새한) · 분양신청"},
    {"step": "6단계", "name": "관리처분 · 착공 · 입주", "date": "예상 2028 ~ 2033", "state": "pending", "note": "3개 구역 동시 수행(CM 84개월 기준) · ~2,000세대 브랜드 타운"},
]

TOHEOJE_INFO = {
    "status": "지정 유지 중 (서울시 25개 전 자치구 아파트 일괄 지정)",
    "expiry_date": date(2026, 12, 31),
    "residence_rule": "허가일(잔금/입주 가능일)로부터 4개월 내 전입 + 2년 실거주 의무 (갭투자 불가)",
    "moatown_pinpoint": "모아타운 구역 내 지목 '도로(사도)' 등 지분 쪼개기 방지 핀셋 토허제 병행",
    "cutoff_b": "2022년 1월 20일 (B구역 권리산정기준일)",
    "cutoff_a": "2023년 11월 2일 (A구역·확대구역 권리산정기준일)",
    "owner_action": "연말(2026.12.31) 정부·서울시 연장/해제 발표 + 2027.01.16 대우건설·라이프 편입 총회가 연속 촉매제",
}

CURATED_ARTICLES: dict[str, list[dict]] = {
    "moatown": [
        {
            "title": "[공식 회의자료] 2026.12.09 제6차 대의원회 개최 — 라이프 편입 관리계획 변경 & 2027.01.16 대우건설 시공사 선정 총회 상정",
            "source": "둔촌2동모아주택2구역 조합 공식",
            "date": "2026-12-01",
            "tag": "공식문서",
            "summary": "신영부동산신탁 사업대행 고시(10/14) · 자금차입 승인(11/6) 완료. 12/9 대의원회서 라이프주택 편입 관리계획 변경 논의 후 2027.01.16 ㈜대우건설 수의계약 선정 임시총회 개최 예정.",
            "url": "https://search.naver.com/search.naver?where=news&query=" + quote("둔촌2동 모아타운 대우건설 신영부동산신탁"),
        },
        {
            "title": "[공식 사업성] 구역계 변경으로 분양세대 +82세대 · 일반분양수입 3배(2,617억) · 추정비례율 141.85% 상향",
            "source": "제6차 대의원회 회의자료 p.10~17",
            "date": "2026-12-01",
            "tag": "사업성핵심",
            "summary": "최고 35층·건폐율 18.3%·임대 26세대 감축으로 사업성 대폭 개선. 평당 공사비 840만·일반분양 5,700만(조합원 70%) 기준 추정비례율 131.33% → 141.85%.",
            "url": "https://search.naver.com/search.naver?where=news&query=" + quote("둔촌동 77-41 모아타운 비례율"),
        },
        {
            "title": "둔촌2동 모아타운 3개 구역 동시 CM 추진(84개월) · 분담금 절감 & 브랜드 유치 인센티브 명시",
            "source": "제6차 대의원회 회의자료 p.18~28",
            "date": "2026-12-01",
            "tag": "통합시너지",
            "summary": "12/10 건설사업관리(CM) 입찰공고 예정. 3개 구역 동시 수행 및 조합원 분담금 절감·공사비 검증(QS)을 핵심 과업으로 명시.",
            "url": "https://search.naver.com/search.naver?where=news&query=" + quote("둔촌2동 모아타운 통합 추진"),
        },
    ],
    "life_apt": [
        {
            "title": "[공식 안건 제1호] 인접 '라이프주택' 모아타운 관리지역 추가 편입(+5,741.75㎡) 대의원회 논의 단계",
            "source": "제6차 대의원회 회의자료 p.6~8",
            "date": "2026-12-01",
            "tag": "편입추진",
            "summary": "라이프주택 편입으로 전체 관리지역 65,327㎡ → 71,069㎡ 확대(2구역 최종 23,300㎡). '규모의 경제' 실현으로 세대수 증가·단위 공사비 절감·조합원 분담금 경감 명시.",
            "url": "https://search.naver.com/search.naver?where=news&query=" + quote("둔촌동 라이프아파트 모아타운 편입"),
        },
        {
            "title": "둔촌동 라이프아파트 101동(전용 84㎡), 2025년 8억대 → 2026년 하반기 12.0~12.7억 신고가",
            "source": "국토부 실거래 · KB시세 종합",
            "date": "2026-10",
            "tag": "시세급등",
            "summary": "다필지 합산 대지지분 약 13.3평(44㎡) · 2026 개별공시지가 838.4만/㎡ · 공동주택 공시가 5.31~5.74억. 모아타운 편입·대우건설 기대감 반영.",
            "url": "https://search.naver.com/search.naver?where=news&query=" + quote("둔촌동 라이프 아파트 실거래가"),
        },
        {
            "title": "라이프아파트 편입 후속 관문: 12/9 대의원회 → 1/16 임시총회 상정 → 서울시·강동구 관리계획 변경 고시",
            "source": "정비사업 일정 분석",
            "date": "2026-12-04",
            "tag": "체크포인트",
            "summary": "현재 대의원회 논의 단계로, 2027.01.16 임시총회 가결 이후 강동구청·서울시 소규모주택정비 관리계획 변경 승인 및 라이프 소유주 조합설립 동의 절차가 핵심 마일스톤.",
            "url": "https://search.naver.com/search.naver?where=news&query=" + quote("모아타운 관리계획 변경 편입 절차"),
        },
    ],
    "toheoje": [
        {
            "title": "서울 25개 전 자치구 아파트 토지거래허가구역, 2026년 12월 31일 만료 앞두고 연장·해제 임박",
            "source": "서울시 · 경제언론 종합",
            "date": "2026-12",
            "tag": "연말 만료",
            "summary": "강동구 둔촌동 아파트 포함 서울 전역 아파트 토허제 법정 기한이 2026.12.31 도래. 연말 정부·서울시 최종 결론 예정.",
            "url": "https://search.naver.com/search.naver?where=news&query=" + quote("서울 강동구 토지거래허가구역 2026년 12월"),
        },
        {
            "title": "둔촌동 77-41 모아타운 권리산정기준일: B구역 2022.01.20 / A·확대구역 2023.11.02",
            "source": "강동구청 고시",
            "date": "2024-01",
            "tag": "권리산정일",
            "summary": "1993년 준공 구분등기 라이프 101동 401호는 지분쪼개기 대상은 아니나, 관리계획 변경(라이프 편입) 고시 시 세부 조건 재확인 필요.",
            "url": "https://search.naver.com/search.naver?where=news&query=" + quote("둔촌동 77-41 권리산정기준일"),
        },
    ],
}


# ==============================================================================
# 2. Valuation & Presale Engine (59㎡ / 74㎡ / 84㎡ — Official Meeting Numbers)
# ==============================================================================
def compute_life_101_401_valuation(
    buy_price_eok: float = 12.50,
    official_price_eok: float = 5.50,
    land_share_py: float = 13.30,
    land_unit_man: float = 7200.0,
    bldg_val_eok: float = 0.85,
    appraisal_mode: str = "대지지분+건물 합산 (기준안)",
    custom_appraisal_eok: float = 10.40,
    prop_rate_pct: float = 115.0,
    gen_py_price_man: float = 5700.0,
    member_discount_pct: float = 30.0,
    post_84_eok: float = 24.0,
) -> dict:
    """Estimate 101-401 appraisal, rights value, general/member presale prices (59/74/84㎡) & margin."""
    est_by_official = official_price_eok * 1.35
    est_by_land = (land_share_py * land_unit_man / 10_000.0) + bldg_val_eok
    est_by_market_74 = buy_price_eok * 0.74

    if "공시가격" in appraisal_mode:
        appraisal_eok = est_by_official
    elif "시세 74%" in appraisal_mode:
        appraisal_eok = est_by_market_74
    elif "직접" in appraisal_mode:
        appraisal_eok = custom_appraisal_eok
    else:
        appraisal_eok = est_by_land

    rights_eok = appraisal_eok * (prop_rate_pct / 100.0)
    member_py_man = gen_py_price_man * (1.0 - member_discount_pct / 100.0)

    # Exact supply areas from Page 14 (변경안 평형별 면적표):
    # 59형: 공급 82.43㎡ (24.94평), 74형: 공급 101.86㎡ (30.81평), 84형: 공급 115.96㎡ (35.08평)
    post_74_eok = round(post_84_eok * 0.88, 1)
    post_59_eok = round(post_84_eok * 0.76, 1)

    plans = []
    for label, supply_py, units_cnt, post_mkt in [
        ("전용 59㎡ (공급 24.9평)", 24.94, 208, post_59_eok),
        ("전용 74㎡ (공급 30.8평)", 30.81, 60, post_74_eok),
        ("전용 84㎡ (공급 35.1평 · 국평)", 35.08, 96, post_84_eok),
    ]:
        gen_price_eok = (gen_py_price_man * supply_py) / 10_000.0
        mem_price_eok = (member_py_man * supply_py) / 10_000.0
        extra_contrib_eok = mem_price_eok - rights_eok
        total_cost_eok = buy_price_eok + extra_contrib_eok
        est_profit_eok = post_mkt - total_cost_eok
        est_roi_pct = (est_profit_eok / total_cost_eok * 100.0) if total_cost_eok > 0 else 0.0

        plans.append(
            {
                "type": label,
                "supply_py": supply_py,
                "units_cnt": units_cnt,
                "gen_price_eok": gen_price_eok,
                "mem_price_eok": mem_price_eok,
                "rights_eok": rights_eok,
                "extra_contrib_eok": extra_contrib_eok,
                "total_cost_eok": total_cost_eok,
                "post_mkt_eok": post_mkt,
                "est_profit_eok": est_profit_eok,
                "est_roi_pct": est_roi_pct,
            }
        )

    return {
        "buy_price_eok": buy_price_eok,
        "land_share_py": land_share_py,
        "land_share_m2": land_share_py * 3.3058,
        "appraisal_eok": appraisal_eok,
        "est_by_official": est_by_official,
        "est_by_land": est_by_land,
        "est_by_market_75": est_by_market_74,
        "prop_rate_pct": prop_rate_pct,
        "rights_eok": rights_eok,
        "premium_p_eok": buy_price_eok - rights_eok,
        "gen_py_price_man": gen_py_price_man,
        "member_py_man": member_py_man,
        "member_discount_pct": member_discount_pct,
        "plans": plans,
    }


# ==============================================================================
# 3. Live Google News RSS Fetcher + MOLIT Live Life Apt Trades
# ==============================================================================
@st.cache_data(ttl=1800, show_spinner=False)
def fetch_google_news_rss(query: str, max_items: int = 6) -> list[dict]:
    url = f"https://news.google.com/rss/search?q={quote(query)}&hl=ko&gl=KR&ceid=KR:ko"
    headers = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"}
    try:
        resp = requests.get(url, headers=headers, timeout=6)
        if resp.status_code != 200:
            return []
        root = ET.fromstring(resp.text)
        items = []
        for el in root.findall(".//item")[:max_items]:
            title = (el.findtext("title") or "").strip()
            link = (el.findtext("link") or "").strip()
            pub_raw = (el.findtext("pubDate") or "").strip()
            src_el = el.find("source")
            source = (src_el.text or "Google 뉴스").strip() if src_el is not None else "Google 뉴스"
            pub_fmt = pub_raw[:16]
            try:
                dt = parsedate_to_datetime(pub_raw).astimezone(timezone(timedelta(hours=9)))
                pub_fmt = dt.strftime("%Y-%m-%d")
            except Exception:
                pass
            if title and link:
                items.append(
                    {"title": title, "source": source, "date": pub_fmt, "tag": "실시간 뉴스", "summary": "", "url": link}
                )
        return items
    except Exception:
        return []


@st.cache_data(ttl=1800, show_spinner=False)
def fetch_life_apt_live_trades(molit_key: str) -> dict:
    if not molit_key.strip():
        return {"is_live": False, "trades": pd.DataFrame(), "rents": pd.DataFrame()}

    tdf = fetch_molit_apt_trades(molit_key, "11740", months=12)
    rdf = fetch_molit_apt_rents(molit_key, "11740", months=12)

    life_t = pd.DataFrame()
    if not tdf.empty:
        mask = tdf["apt_name"].str.contains("라이프", na=False) & tdf["dong"].str.contains("둔촌", na=False)
        life_t = tdf[mask].copy()
        if life_t.empty:
            life_t = tdf[tdf["apt_name"].str.contains("라이프", na=False)].copy()

    life_r = pd.DataFrame()
    if not rdf.empty:
        life_r = rdf[rdf["apt_name"].str.contains("라이프", na=False)].copy()

    return {"is_live": not life_t.empty, "trades": life_t, "rents": life_r}


# ==============================================================================
# 4. Apple Titanium Light UI Renderers & Charts
# ==============================================================================
def render_moatown_hero(live_price: float, buy_price: float, is_live_tx: bool) -> str:
    today_kst = datetime.now(timezone(timedelta(hours=9))).date()
    d_toh = (TOHEOJE_INFO["expiry_date"] - today_kst).days
    dday_toh = f"D-{d_toh}" if d_toh > 0 else ("D-DAY" if d_toh == 0 else f"만료 +{abs(d_toh)}일")
    d_del = (date(2026, 12, 9) - today_kst).days
    dday_del = f"D-{d_del}" if d_del > 0 else ("오늘 개최!" if d_del == 0 else "개최 완료")

    pnl_eok = live_price - buy_price
    pnl_col = "#4ade80" if pnl_eok >= 0 else "#fca5a5"
    tx_badge = "국토부 LIVE" if is_live_tx else "2026 하반기 실거래"

    return _compact(f"""
    <div class="hero-wrap">
      <div>
        <div style="font-size:0.73rem; letter-spacing:0.09em; color:#d4a359; font-weight:700;">DUNCHON 2-DONG MOATOWN (제6차 대의원회 반영) × LIFE APT 101-401</div>
        <div style="font-size:1.52rem; font-weight:800; letter-spacing:-0.03em; margin-top:4px;">둔촌2동 통합 모아타운 &amp; 라이프아파트 101동 401호</div>
        <div style="font-size:0.82rem; color:#d6d3d1; margin-top:4px;">
          {LIFE_APT_PROFILE['address']} · 전용 {LIFE_APT_PROFILE['exclu_m2']:.2f}㎡ · 대지지분 <b>약 44㎡(13.3평)</b> · 시공사 <b>㈜대우건설</b> 추진 · 추정비례율 <b>141.85%</b>
        </div>
      </div>
      <div style="display:flex; gap:9px; flex-wrap:wrap;">
        <div style="background:rgba(21,128,61,0.28); border:1px solid rgba(74,222,128,0.38); border-radius:14px; padding:10px 14px;">
          <div style="font-size:0.69rem; color:#bbf7d0;">라이프 편입 · 6차 대의원회 (12/9)</div>
          <div style="font-size:1.15rem; font-weight:800; color:#f0fdf4; font-variant-numeric:tabular-nums;">대의원 논의 단계 <span style="font-size:0.76rem; color:#86efac;">({dday_del})</span></div>
        </div>
        <div style="background:rgba(255,255,255,0.08); border:1px solid rgba(255,255,255,0.12); border-radius:14px; padding:10px 14px;">
          <div style="font-size:0.69rem; color:#a8a29e;">내 매수가 vs 시세 ({tx_badge})</div>
          <div style="font-size:1.15rem; font-weight:800; font-variant-numeric:tabular-nums;">
            {buy_price:.2f}억 <span style="font-size:0.77rem; color:{pnl_col};">→ {live_price:.2f}억 ({pnl_eok:+.2f}억)</span>
          </div>
        </div>
        <div style="background:rgba(185,28,28,0.28); border:1px solid rgba(248,113,113,0.35); border-radius:14px; padding:10px 14px;">
          <div style="font-size:0.69rem; color:#fecaca;">강동구 토허제 (2026.12.31)</div>
          <div style="font-size:1.15rem; font-weight:800; color:#fef2f2; font-variant-numeric:tabular-nums;">{dday_toh} <span style="font-size:0.73rem; color:#fecaca;">연말 발표</span></div>
        </div>
      </div>
    </div>
    """)


def render_official_feasibility_panel() -> str:
    """Highlight official business feasibility numbers from the 2026.12.09 6th Delegate Meeting."""
    d = DELEGATE_MEETING_SUMMARY
    rows_html = []
    for k, before, after, delta in FEASIBILITY_COMPARE_ROWS:
        is_hl = "비례율" in k or "일반분양" in k or "관리지역" in k
        bg = "rgba(21,128,61,0.05)" if is_hl else "transparent"
        dcol = "#15803d" if ("+" in delta or "상향" in delta or "풀활용" in delta) else "#1d4ed8"
        rows_html.append(
            f'<tr style="background:{bg}; border-bottom:1px solid rgba(28,25,23,0.07);">'
            f'<td style="padding:10px 10px; font-weight:700; color:#1c1917;">{k}</td>'
            f'<td style="padding:10px 8px; text-align:right; color:#78716c; font-variant-numeric:tabular-nums;">{before}</td>'
            f'<td style="padding:10px 8px; text-align:right; font-weight:800; color:#1c1917; font-variant-numeric:tabular-nums;">{after}</td>'
            f'<td style="padding:10px 10px; font-weight:700; color:{dcol}; font-size:0.79rem;">{delta}</td>'
            f'</tr>'
        )

    return _compact(f"""
    <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:13px; margin:8px 0 14px 0;">
      <div class="glass-card" style="padding:16px 18px;">
        <div class="card-kicker"><span>공식 추정 비례율 (변경안)</span><span class="ticker-badge" style="color:#15803d; background:rgba(21,128,61,0.12);">+10.52%p ↑</span></div>
        <div style="font-size:1.78rem; font-weight:900; color:#15803d; margin:6px 0 2px 0; font-variant-numeric:tabular-nums;">141.85%</div>
        <div style="font-size:0.75rem; color:#57534e;">기존 131.33% → 141.85% (공사비 평당 840만 반영)</div>
      </div>
      <div class="glass-card" style="padding:16px 18px;">
        <div class="card-kicker"><span>일반분양 수입 폭증</span><span class="ticker-badge" style="color:#1d4ed8; background:rgba(29,78,216,0.12);">3.0배 확대</span></div>
        <div style="font-size:1.78rem; font-weight:900; color:#1d4ed8; margin:6px 0 2px 0; font-variant-numeric:tabular-nums;">2,617억</div>
        <div style="font-size:0.75rem; color:#57534e;">기존 872억 → 2,617억 · 분양세대 364→446세대 (+82)</div>
      </div>
      <div class="glass-card" style="padding:16px 18px;">
        <div class="card-kicker"><span>조합 공식 적용 분양가</span><span class="ticker-badge">조합원 70%</span></div>
        <div style="font-size:1.5rem; font-weight:900; color:#1c1917; margin:7px 0 3px 0; font-variant-numeric:tabular-nums;">평당 5,700만</div>
        <div style="font-size:0.75rem; color:#57534e;">일반 59형 14.2억·84형 20.0억 / 조합원 평당 3,990만</div>
      </div>
      <div class="glass-card" style="padding:16px 18px;">
        <div class="card-kicker"><span>확정·예정 핵심 파트너</span><span class="ticker-badge" style="color:#b08338; background:rgba(176,131,56,0.14);">2027.01.16 총회</span></div>
        <div style="font-size:1.32rem; font-weight:900; color:#1c1917; margin:7px 0 3px 0;">㈜대우건설 · 신영신탁</div>
        <div style="font-size:0.75rem; color:#57534e;">하나·미래새한 감평 / 에이에이 설계 / CM 3개구역 동시</div>
      </div>
    </div>
    <div class="glass-card" style="padding:20px 22px; overflow-x:auto; margin-bottom:16px;">
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px; flex-wrap:wrap; gap:8px;">
        <span style="font-weight:800; font-size:0.98rem; color:#1c1917;">📊 공식 회의자료 사업성 핵심 비교 (기존안 → 변경안)</span>
        <span style="font-size:0.73rem; color:#57534e; font-weight:600;">출처: {d['doc_title']}</span>
      </div>
      <table style="width:100%; border-collapse:collapse; font-size:0.83rem;">
        <thead>
          <tr style="border-bottom:1px solid rgba(28,25,23,0.12); color:#78716c; font-size:0.74rem; font-weight:600;">
            <th style="padding:8px 10px; text-align:left;">사업성 항목</th>
            <th style="padding:8px 8px; text-align:right;">기존 계획(안)</th>
            <th style="padding:8px 8px; text-align:right;">변경 계획(안)</th>
            <th style="padding:8px 10px; text-align:left;">사업성 개선 포인트</th>
          </tr>
        </thead>
        <tbody>{"".join(rows_html)}</tbody>
      </table>
      <div style="margin-top:12px; padding:11px 14px; border-radius:12px; background:#f2efe9; font-size:0.79rem; color:#44403c; line-height:1.55;">
        <b style="color:#1c1917;">💡 사업성 핵심 요약 (라이프 보유자 관점):</b>
        ① <b>라이프주택 추가 편입(+5,742㎡)은 현재 2026.12.09 제6차 대의원회 논의 단계</b>이며, 통과 시 <b>2027.01.16 임시총회(㈜대우건설 수의계약 선정과 동시 상정)</b>로 이어집니다.
        ② 구역 정형화·임대 축소(-26세대)·층수 상향(31→35층)으로 <b>일반분양 수입이 3배(2,617억) 급증</b>하며 추정비례율이 <b>141.85%</b>까지 뛰었고, 라이프 편입 완료 시 <b>단위 공사비 절감 + 분담금 추가 경감</b>이 공식 제안사유로 명시되었습니다.
        ③ 단, 공식안의 일반분양가(평당 5,700만)·조합원 70%·공사비(평당 840만)는 향후 관리처분 시 변동될 수 있으므로 아래 계산기에서 <b>공식안(141.85%) vs 보수적 실전안(110~115%)</b>을 꼭 비교해 보세요.
      </div>
    </div>
    """)


@st.cache_data(show_spinner=False)
def _load_image_data_uri(img_path_str: str) -> str:
    p = Path(img_path_str)
    if not p.exists():
        return ""
    mime = "image/jpeg" if p.suffix.lower() in {".jpg", ".jpeg"} else "image/png"
    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def render_embedded_image_card(img_path: Path, caption: str, alt: str = "도면") -> str:
    """Render an image via inline base64 HTML inside a Titanium glass-card (version-proof on Streamlit Cloud)."""
    uri = _load_image_data_uri(str(img_path))
    if not uri:
        return ""
    return _compact(f"""
    <div class="glass-card" style="padding:12px 14px; margin:6px 0 12px 0;">
      <img src="{uri}" alt="{alt}" style="width:100%; height:auto; display:block; border-radius:10px; border:1px solid rgba(28,25,23,0.08);" />
      <div style="font-size:0.75rem; color:#57534e; margin-top:8px; text-align:center; font-weight:600;">{caption}</div>
    </div>
    """)


def render_royal_84_summary_panel() -> str:
    """Render concise 3-card royal building & view ranking for 84m2 units from PDF p.16."""
    return _compact("""
    <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(260px, 1fr)); gap:13px; margin:10px 0 12px 0;">
      <div class="glass-card" style="padding:16px 18px; border:1.5px solid rgba(220,38,38,0.34);">
        <div class="card-kicker"><span style="color:#dc2626; font-weight:800;">🥇 1순위 로얄동 · 203동 남측</span><span class="ticker-badge" style="color:#dc2626; background:rgba(220,38,38,0.12);">35F · 34세대</span></div>
        <div style="font-size:1.12rem; font-weight:900; color:#1c1917; margin:6px 0 4px 0;">정남향 15F↑ · 올림픽공원뷰 30~35F</div>
        <div style="font-size:0.76rem; color:#44403c; line-height:1.5;">
          앞동 <b>205동(12F)</b> 넘어 <b>15층↑</b> 정남 채광 확보. 단, 남서쪽 <b>204동(29F)</b> 간섭을 완전히 넘기는 <b>30~35층</b>이 올림픽공원·포레온 진짜 슈퍼 로얄층!
        </div>
      </div>
      <div class="glass-card" style="padding:16px 18px; border:1px solid rgba(29,78,216,0.28);">
        <div class="card-kicker"><span style="color:#1d4ed8; font-weight:800;">🥈 2순위 · 201동 서측</span><span class="ticker-badge" style="color:#1d4ed8; background:rgba(29,78,216,0.12);">29F · 28세대</span></div>
        <div style="font-size:1.12rem; font-weight:900; color:#1c1917; margin:6px 0 4px 0;">판상형 정남향 · 로얄층 18~28F</div>
        <div style="font-size:0.76rem; color:#44403c; line-height:1.5;">
          단지 중앙광장 및 <b>202동(14층 저층)</b> 너머 <b>16층 이상</b> 탁 트인 남향 조망. 단, 2~8층 저층은 지하주차장 출입구 소음 주의.
        </div>
      </div>
      <div class="glass-card" style="padding:16px 18px; border:1px solid rgba(180,83,9,0.28);">
        <div class="card-kicker"><span style="color:#b45309; font-weight:800;">🥉 3순위 · 203동 북측</span><span class="ticker-badge" style="color:#b45309; background:rgba(180,83,9,0.12);">35F · 34세대</span></div>
        <div style="font-size:1.12rem; font-weight:900; color:#1c1917; margin:6px 0 4px 0;">서향 시티뷰 · 로얄층 23~34F</div>
        <div style="font-size:0.76rem; color:#44403c; line-height:1.5;">
          서쪽 <b>올림픽파크서한포레스트(최고 20층)</b>를 넘기는 <b>23층↑ 초고층</b>에서 <b>올림픽공원 · 잠실 롯데타워 노을/야경 뷰</b> 특화.
        </div>
      </div>
    </div>
    <div style="padding:10px 14px; border-radius:12px; background:#f2efe9; font-size:0.78rem; color:#44403c; line-height:1.55; margin-bottom:14px;">
      <b style="color:#1c1917;">📌 도면 해석 체크포인트:</b>
      위 포인팅 도면은 제6차 대의원회 <b>제2호 안건 [변경(안)] 배치도(PDF p.16 · 최고 35층 · 559세대 · 84㎡ 96세대)</b> 원본 기준입니다.
      향후 <b>제1호 안건(라이프아파트 +5,742㎡ 추가 편입 → 2구역 23,300㎡)</b>이 최종 고시되면 우측 하단 <b>라이프아파트 부지(남동 최전면)</b>까지 통합 재설계되며, 그 자리에 새로운 최전면 84㎡ 슈퍼 로얄동이 추가될 수 있습니다.
    </div>
    """)


def render_unified_moatown_panel() -> str:
    steps_html = []
    for stp in UNIFIED_MOATOWN_STAGES:
        if stp["state"] == "done":
            bg, fg, icon = "rgba(21,128,61,0.12)", "#15803d", "✅ "
            border = "rgba(21,128,61,0.22)"
        elif stp["state"] == "current":
            bg, fg, icon = "rgba(29,78,216,0.14)", "#1d4ed8", "🔥 "
            border = "rgba(29,78,216,0.35)"
        else:
            bg, fg, icon = "#f2efe9", "#78716c", "⏳ "
            border = "rgba(28,25,23,0.08)"
        steps_html.append(
            f'<div style="background:{bg}; border:1px solid {border}; border-radius:14px; padding:12px 14px;">'
            f'<div style="display:flex; justify-content:space-between; font-size:0.72rem; font-weight:700; color:{fg};">'
            f'<span>{icon}{stp["step"]}</span><span>{stp["date"]}</span>'
            f'</div>'
            f'<div style="font-size:0.89rem; font-weight:800; color:#1c1917; margin:4px 0 3px 0;">{stp["name"]}</div>'
            f'<div style="font-size:0.74rem; color:#57534e; line-height:1.42;">{stp["note"]}</div>'
            f'</div>'
        )

    return _compact(f"""
    <div class="agent-panel" style="margin-bottom:16px;">
      <div class="agent-header">
        <div>
          <div style="font-size:0.74rem; color:#1d4ed8; font-weight:700; letter-spacing:0.06em;">UNIFIED MASTERPLAN · 둔촌2동 모아타운 통합 추진 (1·2·3구역 동시 수행)</div>
          <div style="font-size:1.06rem; font-weight:800; color:#1c1917; margin-top:4px;">{DELEGATE_MEETING_SUMMARY['life_status_badge']}</div>
          <div style="font-size:0.8rem; color:#57534e; margin-top:3px;">
            전체 관리지역 <b>71,068.59㎡</b> (+5,741.75㎡ 확대) · 시공사 <b>㈜대우건설</b> 선정 총회(2027.01.16) · CM 3개 구역 동시 수행(84개월 기준)
          </div>
        </div>
        <div class="agent-stance" style="background:rgba(21,128,61,0.14); color:#15803d;">대의원 논의 · 총회 임박</div>
      </div>
      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(180px, 1fr)); gap:10px; margin-top:14px;">
        {"".join(steps_html)}
      </div>
    </div>
    """)


def render_valuation_summary_cards(val: dict) -> str:
    p84 = val["plans"][2]
    p74 = val["plans"][1]
    p59 = val["plans"][0]
    p_col = "#15803d" if p84["est_profit_eok"] >= 0 else "#b91c1c"
    contrib_str = f"{p84['extra_contrib_eok']:+.2f}억" if p84["extra_contrib_eok"] >= 0 else f"{abs(p84['extra_contrib_eok']):.2f}억 환급"

    return _compact(f"""
    <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:13px; margin:10px 0 16px 0;">
      <div class="glass-card" style="padding:17px 19px;">
        <div class="card-kicker"><span>101동 401호 예상 감정평가액</span><span class="ticker-badge">대지 {val['land_share_m2']:.1f}㎡({val['land_share_py']:.2f}평)</span></div>
        <div style="font-size:1.72rem; font-weight:800; color:#1c1917; margin:6px 0 2px 0; font-variant-numeric:tabular-nums;">약 {val['appraisal_eok']:.2f}억</div>
        <div style="font-size:0.74rem; color:#57534e;">공시가×1.35 {val['est_by_official']:.2f}억 · 지분합산 {val['est_by_land']:.2f}억 · 시세74% {val['est_by_market_75']:.2f}억</div>
      </div>
      <div class="glass-card" style="padding:17px 19px;">
        <div class="card-kicker"><span>예상 권리가액 (비례율 {val['prop_rate_pct']:.1f}%)</span><span class="ticker-badge">실질 P {val['premium_p_eok']:+.2f}억</span></div>
        <div style="font-size:1.72rem; font-weight:800; color:#1d4ed8; margin:6px 0 2px 0; font-variant-numeric:tabular-nums;">약 {val['rights_eok']:.2f}억</div>
        <div style="font-size:0.74rem; color:#57534e;">감정가 {val['appraisal_eok']:.2f}억 × 비례율 {val['prop_rate_pct']:.1f}% (공식 변경안 141.85%)</div>
      </div>
      <div class="glass-card" style="padding:17px 19px;">
        <div class="card-kicker"><span>예상 분양가 (평당 {val['gen_py_price_man']:,.0f}만)</span><span class="ticker-badge">조합원 -{val['member_discount_pct']:.0f}%</span></div>
        <div style="font-size:1.15rem; font-weight:800; color:#1c1917; margin:7px 0 3px 0; font-variant-numeric:tabular-nums;">
          84㎡ 일반 {p84['gen_price_eok']:.1f}억 · 조합 {p84['mem_price_eok']:.1f}억
        </div>
        <div style="font-size:0.74rem; color:#57534e;">59㎡ 조합 <b>{p59['mem_price_eok']:.1f}억</b> · 74㎡ 조합 <b>{p74['mem_price_eok']:.1f}억</b></div>
      </div>
      <div class="glass-card" style="padding:17px 19px;">
        <div class="card-kicker"><span>84㎡ 총원가 &amp; 안전마진</span><span class="ticker-badge" style="color:{p_col}; background:{p_col}16;">분담금 {contrib_str}</span></div>
        <div style="font-size:1.68rem; font-weight:800; color:{p_col}; margin:6px 0 2px 0; font-variant-numeric:tabular-nums;">{p84['est_profit_eok']:+.2f}억 ({p84['est_roi_pct']:+.1f}%)</div>
        <div style="font-size:0.74rem; color:#57534e;">총원가 {p84['total_cost_eok']:.2f}억 vs 완공 시세 {p84['post_mkt_eok']:.1f}억 가정</div>
      </div>
    </div>
    """)


def render_presale_comparison_table(val: dict) -> str:
    rows = []
    for p in val["plans"]:
        pcol = "#15803d" if p["est_profit_eok"] >= 0 else "#b91c1c"
        contrib_lbl = (
            f"+{p['extra_contrib_eok']:.2f}억 납부"
            if p["extra_contrib_eok"] >= 0
            else f"-{abs(p['extra_contrib_eok']):.2f}억 환급"
        )
        contrib_col = "#b45309" if p["extra_contrib_eok"] >= 0 else "#15803d"
        rows.append(
            f'<tr style="border-bottom:1px solid rgba(28,25,23,0.07);">'
            f'<td style="padding:12px 10px; font-weight:800; color:#1c1917;">{p["type"]}<div style="font-size:0.71rem; color:#78716c; font-weight:500;">변경안 분양 {p["units_cnt"]}세대</div></td>'
            f'<td style="padding:12px 8px; text-align:right; color:#57534e; font-variant-numeric:tabular-nums;">{p["gen_price_eok"]:.2f}억</td>'
            f'<td style="padding:12px 8px; text-align:right; font-weight:700; color:#1d4ed8; font-variant-numeric:tabular-nums;">{p["mem_price_eok"]:.2f}억</td>'
            f'<td style="padding:12px 8px; text-align:right; color:#1c1917; font-variant-numeric:tabular-nums;">{p["rights_eok"]:.2f}억</td>'
            f'<td style="padding:12px 8px; text-align:right; font-weight:700; color:{contrib_col}; font-variant-numeric:tabular-nums;">{contrib_lbl}</td>'
            f'<td style="padding:12px 8px; text-align:right; font-weight:700; color:#1c1917; font-variant-numeric:tabular-nums;">{p["total_cost_eok"]:.2f}억</td>'
            f'<td style="padding:12px 8px; text-align:right; color:#57534e; font-variant-numeric:tabular-nums;">{p["post_mkt_eok"]:.1f}억</td>'
            f'<td style="padding:12px 8px; text-align:right; font-weight:800; color:{pcol}; font-variant-numeric:tabular-nums;">{p["est_profit_eok"]:+.2f}억 ({p["est_roi_pct"]:+.1f}%)</td>'
            f'</tr>'
        )
    return _compact(f"""
    <div class="glass-card" style="padding:20px 22px; overflow-x:auto; margin-bottom:14px;">
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px; flex-wrap:wrap; gap:8px;">
        <span style="font-weight:800; font-size:0.98rem; color:#1c1917;">🧮 라이프 101동 401호 · 59㎡ / 74㎡ / 84㎡ 분양가 &amp; 분담금 비교</span>
        <span style="font-size:0.74rem; color:#78716c;">공급면적: 제6차 대의원회 변경안 면적표 실측 반영 (59형 24.9평 · 74형 30.8평 · 84형 35.1평)</span>
      </div>
      <table style="width:100%; border-collapse:collapse; font-size:0.84rem;">
        <thead>
          <tr style="border-bottom:1px solid rgba(28,25,23,0.12); color:#78716c; font-size:0.74rem; font-weight:600;">
            <th style="padding:9px 10px; text-align:left;">신청 평형</th>
            <th style="padding:9px 8px; text-align:right;">예상 일반분양가</th>
            <th style="padding:9px 8px; text-align:right;">예상 조합원분양가</th>
            <th style="padding:9px 8px; text-align:right;">내 권리가액</th>
            <th style="padding:9px 8px; text-align:right;">예상 분담금/환급</th>
            <th style="padding:9px 8px; text-align:right;">총 투자원가</th>
            <th style="padding:9px 8px; text-align:right;">완공 예상시세</th>
            <th style="padding:9px 8px; text-align:right;">예상 안전마진</th>
          </tr>
        </thead>
        <tbody>{"".join(rows)}</tbody>
      </table>
      <div style="margin-top:12px; padding:11px 14px; border-radius:12px; background:#f2efe9; font-size:0.78rem; color:#57534e; line-height:1.55;">
        <b style="color:#1c1917;">💡 둔촌동 544·544-1 라이프아파트 101동 401호 공부 근거:</b>
        건축물대장 용적률 산정 연면적(<b>7,360.37㎡</b>) ÷ 용적률(<b>201%</b>) = 다필지 합산 대지 약 <b>3,662㎡</b> → 상가 제외 84㎡ 대지지분 약 <b>44㎡(13.3평)</b> ·
        2026년 <b>개별공시지가 838.4만/㎡</b> · <b>공동주택 공시가 5.31~5.74억</b>.
        감정평가법인(<b>하나·미래새한</b>) 선정이 이미 완료되었으며, 최종 분담금은 편입 고시 후 관리처분 단계에서 확정됩니다.
      </div>
    </div>
    """)


def render_conservative_stress_panel(
    buy_price_eok: float,
    official_price_eok: float,
    land_share_py: float,
    land_unit_man: float,
    appraisal_mode: str,
    custom_appraisal_eok: float,
    post_84_eok: float,
) -> str:
    """Side-by-side stress test comparing Official (141.85%) vs Conservative 2.5억 (115%) vs High-Cost 3.0억 (110%)."""
    scenarios = [
        (
            "조합 공식안 (낙관)",
            "공사비 840만/평 · 비례율 141.85%",
            "일반 5,700만 · 조합원 30%↓",
            141.85,
            5700.0,
            30.0,
            "#15803d",
            "rgba(21,128,61,0.10)",
            "rgba(21,128,61,0.28)",
            "제6차 대의원회",
        ),
        (
            "실전 보수안 (권장 버퍼)",
            "공사비 950만/평 · 비례율 115.0%",
            "일반 5,500만 · 조합원 25%↓",
            115.0,
            5500.0,
            25.0,
            "#b45309",
            "rgba(180,83,9,0.10)",
            "rgba(180,83,9,0.34)",
            "현실 자금계획",
        ),
        (
            "공사비 급등 스트레스",
            "공사비 1,000만+/평 · 비례율 110.0%",
            "일반 5,500만 · 조합원 25%↓",
            110.0,
            5500.0,
            25.0,
            "#b91c1c",
            "rgba(185,28,28,0.09)",
            "rgba(185,28,28,0.28)",
            "3억 버퍼 기준",
        ),
    ]

    cards_html = []
    for title, cost_sub, price_sub, prate, gpy, disc, accent, bg, bdr, badge in scenarios:
        res = compute_life_101_401_valuation(
            buy_price_eok=buy_price_eok,
            official_price_eok=official_price_eok,
            land_share_py=land_share_py,
            land_unit_man=land_unit_man,
            appraisal_mode=appraisal_mode,
            custom_appraisal_eok=custom_appraisal_eok,
            prop_rate_pct=prate,
            gen_py_price_man=gpy,
            member_discount_pct=disc,
            post_84_eok=post_84_eok,
        )
        p59, p74, p84 = res["plans"][0], res["plans"][1], res["plans"][2]

        def _fmt_contrib(x: float) -> str:
            return f"+{x:.2f}억 분담" if x > 0 else f"{x:.2f}억 환급"

        hl_style = f"border:1.5px solid {bdr};" if "권장" in title else f"border:1px solid {bdr};"
        cards_html.append(
            f'<div class="glass-card" style="padding:17px 19px; {hl_style}">'
            f'<div class="card-kicker">'
            f'<span style="color:#1c1917; font-weight:800;">{title}</span>'
            f'<span class="ticker-badge" style="color:{accent}; background:{bg};">{badge}</span>'
            f'</div>'
            f'<div style="font-size:0.74rem; color:#57534e; margin-top:4px;">{cost_sub} · {price_sub}</div>'
            f'<div style="margin:10px 0 8px 0; padding:10px 12px; border-radius:12px; background:{bg};">'
            f'<div style="font-size:0.71rem; color:#57534e; font-weight:700;">국평 84㎡ 신청 시 예상 분담금 · 총원가</div>'
            f'<div style="font-size:1.36rem; font-weight:900; color:{accent}; font-variant-numeric:tabular-nums; margin-top:2px;">{_fmt_contrib(p84["extra_contrib_eok"])}</div>'
            f'<div style="font-size:0.76rem; color:#1c1917; font-weight:700; margin-top:2px; font-variant-numeric:tabular-nums;">'
            f'총원가 {p84["total_cost_eok"]:.2f}억 · 완공시세 {p84["post_mkt_eok"]:.1f}억 → '
            f'<span style="color:#15803d;">{p84["est_profit_eok"]:+.2f}억 ({p84["est_roi_pct"]:+.0f}%)</span>'
            f'</div>'
            f'</div>'
            f'<div style="display:flex; justify-content:space-between; font-size:0.74rem; color:#57534e; padding-top:4px; border-top:1px solid rgba(28,25,23,0.08); font-variant-numeric:tabular-nums;">'
            f'<span>권리가액 <b>{res["rights_eok"]:.2f}억</b></span>'
            f'<span>59㎡ <b>{_fmt_contrib(p59["extra_contrib_eok"])}</b></span>'
            f'<span>74㎡ <b>{_fmt_contrib(p74["extra_contrib_eok"])}</b></span>'
            f'</div>'
            f'</div>'
        )

    return _compact(f"""
    <div style="margin:6px 0 16px 0;">
      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(270px, 1fr)); gap:13px;">
        {"".join(cards_html)}
      </div>
      <div style="margin-top:10px; padding:11px 15px; border-radius:12px; background:#f2efe9; font-size:0.79rem; color:#44403c; line-height:1.58;">
        <b style="color:#1c1917;">🛡️ 실전 자금계획 가이드 (공사비 상승 대비):</b>
        조합 공식안(공사비 840만/평 · 비례율 141.85%)은 84㎡도 소액 환급이지만, 실제 착공 시점 공사비가 <b>평당 950~1,000만 원대</b>로 올라 비례율이 <b>110~115%</b>까지 내려오면
        <b>84㎡ 기준 추가분담금 약 2.5~3.0억(총원가 15.0~15.5억)</b>이 발생합니다.
        그럼에도 완공 예상시세({post_84_eok:.1f}억) 대비 <b>+8.5~9.0억 수준의 안전마진</b>이 유지되므로, <b>분담금 현금 버퍼 2.5~3.0억 + 6~8년 보유 체력</b>을 기준으로 준비하시는 것이 가장 안전합니다.
      </div>
    </div>
    """)


def build_valuation_waterfall_chart(val: dict) -> go.Figure:
    plans = val["plans"]
    cats = ["전용 59㎡", "전용 74㎡", "전용 84㎡"]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=cats,
            y=[val["buy_price_eok"]] * 3,
            name="내 매수가 (12.5억)",
            marker_color="#18181b",
            text=[f"매수 {val['buy_price_eok']:.1f}억"] * 3,
            textposition="inside",
            textfont=dict(color="#faf9f6", size=11),
        )
    )
    fig.add_trace(
        go.Bar(
            x=cats,
            y=[max(0.0, p["extra_contrib_eok"]) for p in plans],
            name="예상 추가분담금",
            marker_color="#b45309",
            text=[f"+{p['extra_contrib_eok']:.1f}억" if p["extra_contrib_eok"] > 0 else "환급" for p in plans],
            textposition="inside",
            textfont=dict(color="#faf9f6", size=11),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=cats,
            y=[p["gen_price_eok"] for p in plans],
            mode="markers+text",
            name="예상 일반분양가",
            marker=dict(size=12, color="#1d4ed8", symbol="diamond"),
            text=[f"일반 {p['gen_price_eok']:.1f}억" for p in plans],
            textposition="bottom center",
            textfont=dict(color="#1d4ed8", size=10.5),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=cats,
            y=[p["post_mkt_eok"] for p in plans],
            mode="markers+text",
            name="완공 후 예상시세",
            marker=dict(size=14, color="#15803d", symbol="star"),
            text=[f"{p['post_mkt_eok']:.1f}억 ({p['est_profit_eok']:+.1f}억)" for p in plans],
            textposition="top center",
            textfont=dict(color="#15803d", size=11),
        )
    )
    max_y = max(p["post_mkt_eok"] for p in plans) * 1.18
    fig.update_layout(
        title=dict(text="라이프 101동 401호 · 평형별 총원가 vs 일반분양가 vs 완공시세", font=dict(size=14, color="#1c1917")),
        barmode="stack",
        height=390,
        margin=dict(l=42, r=52, t=64, b=34),
        yaxis=dict(range=[0, max_y], ticksuffix="억", gridcolor="rgba(0,0,0,0.06)"),
        paper_bgcolor="#faf9f6",
        plot_bgcolor="#f5f2ec",
        font=dict(color="#1c1917", family="-apple-system, BlinkMacSystemFont, Pretendard, sans-serif", size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0.0, bgcolor="rgba(250,249,246,0)"),
    )
    return fig


def render_toheoje_panel() -> str:
    return _compact(f"""
    <div class="agent-panel" style="margin-bottom:16px;">
      <div class="agent-header">
        <div>
          <div style="font-size:0.74rem; color:#b91c1c; font-weight:700; letter-spacing:0.06em;">LAND TRANSACTION PERMIT ZONE · 토지거래허가구역(토허제) &amp; 권리산정기준일</div>
          <div style="font-size:1.05rem; font-weight:700; color:#1c1917; margin-top:4px;">{TOHEOJE_INFO["status"]}</div>
        </div>
        <div class="agent-stance" style="background:rgba(185,28,28,0.12); color:#b91c1c;">만료기한 2026.12.31</div>
      </div>
      <div class="signal-grid">
        <div class="signal-item">
          <span class="signal-tag" style="background:#b91c1c18; color:#b91c1c;">실거주 의무 · 매매 규제</span><br/>
          {TOHEOJE_INFO["residence_rule"]}
        </div>
        <div class="signal-item">
          <span class="signal-tag" style="background:#b4530918; color:#b45309;">권리산정기준일 (둔촌 77-41)</span><br/>
          • <b>{TOHEOJE_INFO["cutoff_b"]}</b><br/>
          • <b>{TOHEOJE_INFO["cutoff_a"]}</b><br/>
          <span style="font-size:0.74rem; color:#78716c;">(1993년 준공 구분등기 라이프 101동 401호는 지분쪼개기 대상 아님 · 편입 변경 고시 시 조건 재확인)</span>
        </div>
        <div class="signal-item">
          <span class="signal-tag" style="background:#1d4ed818; color:#1d4ed8;">모아타운 핀셋 토허제</span><br/>
          {TOHEOJE_INFO["moatown_pinpoint"]}
        </div>
        <div class="signal-item">
          <span class="signal-tag" style="background:#15803d18; color:#15803d;">보유자 핵심 체크 (연말~1월)</span><br/>
          {TOHEOJE_INFO["owner_action"]}
        </div>
      </div>
    </div>
    """)


def build_life_apt_price_chart(buy_price_eok: float, live_trades: pd.DataFrame | None = None) -> go.Figure:
    hist_df = pd.DataFrame(LIFE_PRICE_HISTORY, columns=["ym", "price", "note"])
    hist_df["dt"] = pd.to_datetime(hist_df["ym"] + "-01")

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=hist_df["dt"],
            y=hist_df["price"],
            mode="lines+markers+text",
            name="라이프아파트 실거래 추이 (억)",
            line=dict(color="#18181b", width=2.6),
            marker=dict(size=8, color="#18181b"),
            text=[f"{v:.2f}억" for v in hist_df["price"]],
            textposition="top center",
            textfont=dict(size=10, color="#1c1917"),
            customdata=hist_df["note"],
            hovertemplate="%{x|%Y-%m}<br><b>%{y:.2f}억</b><br>%{customdata}<extra></extra>",
        )
    )

    if live_trades is not None and not live_trades.empty:
        lt = live_trades.copy()
        lt["dt"] = pd.to_datetime(lt["deal_date"], errors="coerce")
        lt = lt.dropna(subset=["dt"])
        if not lt.empty:
            fig.add_trace(
                go.Scatter(
                    x=lt["dt"],
                    y=lt["price_eok"],
                    mode="markers",
                    name="국토부 LIVE 실거래 건별",
                    marker=dict(size=10, color="#15803d", symbol="diamond", line=dict(color="#faf9f6", width=1.2)),
                    hovertemplate="<b>LIVE 실거래</b> %{x|%Y-%m-%d}<br>%{y:.2f}억<extra></extra>",
                )
            )

    fig.add_hline(
        y=buy_price_eok,
        line_dash="dash",
        line_width=1.8,
        line_color="#1d4ed8",
        annotation_text=f" 내 매수가 101-401 ({buy_price_eok:.2f}억)",
        annotation_position="bottom right",
        annotation_font=dict(color="#ffffff", size=11),
        annotation_bgcolor="#1d4ed8",
    )

    y_min = min(float(hist_df["price"].min()), buy_price_eok) - 1.2
    y_max = max(float(hist_df["price"].max()), buy_price_eok) + 1.8
    fig.update_yaxes(range=[max(4.0, y_min), y_max], ticksuffix="억", side="right", gridcolor="rgba(0,0,0,0.06)")
    fig.update_layout(
        title=dict(text="둔촌동 라이프아파트 실거래가 흐름 vs 내 매수가 12.5억 (2021~2026)", font=dict(size=14, color="#1c1917")),
        height=390,
        margin=dict(l=32, r=60, t=58, b=28),
        paper_bgcolor="#faf9f6",
        plot_bgcolor="#f5f2ec",
        font=dict(color="#1c1917", family="-apple-system, BlinkMacSystemFont, Pretendard, sans-serif", size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0.0, bgcolor="rgba(250,249,246,0)"),
        hovermode="closest",
    )
    return fig


def render_news_card_list(articles: list[dict], heading: str, search_query: str) -> str:
    naver_url = f"https://search.naver.com/search.naver?where=news&sort=1&query={quote(search_query)}"
    google_url = f"https://news.google.com/search?q={quote(search_query)}&hl=ko&gl=KR&ceid=KR:ko"

    rows = []
    for a in articles:
        tag = a.get("tag", "")
        if tag in ("실시간 뉴스", "공식문서", "사업성핵심", "편입추진"):
            t_bg, t_fg = "rgba(21,128,61,0.12)", "#15803d"
        else:
            t_bg, t_fg = "rgba(29,78,216,0.10)", "#1d4ed8"
        sum_html = f'<div style="font-size:0.78rem; color:#57534e; margin-top:4px; line-height:1.48;">{a["summary"]}</div>' if a.get("summary") else ""
        rows.append(
            f'<div style="padding:12px 0; border-bottom:1px solid rgba(28,25,23,0.07);">'
            f'<div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap;">'
            f'<span style="display:inline-block; padding:2px 8px; border-radius:999px; font-size:0.7rem; font-weight:700; background:{t_bg}; color:{t_fg};">{tag}</span>'
            f'<span style="font-size:0.72rem; color:#78716c;">{a["source"]} · {a["date"]}</span>'
            f'</div>'
            f'<div style="margin-top:5px;"><a href="{a["url"]}" target="_blank" style="color:#1c1917; font-weight:700; font-size:0.89rem; text-decoration:none;">{a["title"]} ↗</a></div>'
            f'{sum_html}'
            f'</div>'
        )

    return _compact(f"""
    <div class="glass-card" style="padding:18px 20px; height:100%;">
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px; flex-wrap:wrap; gap:6px;">
        <span style="font-weight:800; font-size:0.95rem; color:#1c1917;">{heading}</span>
        <span style="font-size:0.73rem;">
          <a href="{naver_url}" target="_blank" style="color:#15803d; font-weight:700; text-decoration:none; margin-right:8px;">네이버 최신뉴스 ↗</a>
          <a href="{google_url}" target="_blank" style="color:#1d4ed8; font-weight:700; text-decoration:none;">구글뉴스 ↗</a>
        </span>
      </div>
      {"".join(rows)}
    </div>
    """)
