"""Dunchon 2-dong Moa Town & Life Apt 101-401 Dedicated Feasibility/Status/News Module.

Updated with Official Documents:
1) 제8차 조합 이사회 회의자료 (2026.12.21 개최 / 2026.12.21 시행)
   - 경과보고: 2026.12.09 제6차 대의원회 완료 → 2026.12.15 강동구청 모아타운 관리계획 변경(안) 정식 접수 공문 발송!
     (+ 사업성 보정계수 개략 산정용 구역 내 세입자 전수조사 완료)
   - 제1호 안건: ㈜대우건설 사업참여 제안서 정식 제출(2026.12.18)
     * 총 공사비 2,806.68억 원 (평당 880만 원, 연면적 105,434.95㎡ 기준, VAT별도, 기성불) — 조합원 특별제공품목 35종 전액 포함
     * 정림건축(JUNGLIM) 대안설계 2BL 621세대 (49㎡ 88 · 59㎡ 275 · 74㎡ 50 · 84㎡ 208세대!) + 라이프 부지 통합 반영 + 201동 스카이커뮤니티(29F)
     * 1·2·3구역 통합 1,620세대 · 입찰보증금 100억 · 사업비 대여 2,552억 · 기본이주비 LTV 40% + 추가이주비 589억(통합 1,531억)
     * 조합원 분담금·환급금: 입주시 100% 납부(계약금 10%·중도금 30%·잔금 60% 수요자 금융조달로 입주 시 일괄 납부)
     * 공사기간: 철거 8개월 이내 + 실착공 후 45개월 이내 / 분양시점: 착공신고필증 교부 후 3개월 내
   - 제2호 안건: 정관 변경(구역면적 16,750.90㎡ 반영 · 사업방해 제명 근거 신설 · 미계약/미신청 매도청구 명확화)
   - 제3호 안건: 건설사업관리(CM) 입찰 개찰(12/18, 7개사 참여) — 기호1번 ㈜종합건축사사무소 에이에이 74.81점(12.57억) 압도적 1위
   - 제4·5호 안건: 임·대의원 보궐선출(감사 1·대의원 2) 및 사전 부재자투표(2027.01.08 10:00~20:00) → 2027.01.16 시공사 선정 임시총회
2) 제6차 대의원회 회의자료 (2026.12.09 개최 / 2026.12.01 시행)
   - 라이프주택 추가 편입(+5,741.75㎡, 전체 71,068.59㎡, 2구역 23,300㎡) 및 개략 사업성(추정비례율 141.85%)
"""

from __future__ import annotations

import base64
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import html as _html
from pathlib import Path
from urllib.parse import quote
import xml.etree.ElementTree as ET

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st
import streamlit.components.v1 as components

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
    "latest_range_str": "12.0억 ~ 12.7억 (2026 하반기 실거래)",
    "prev_year_eok": 8.18,
    "est_jeonse_eok": 5.50,
    "nearby_foreon_eok": 29.00,
}

# Official 8th Board Meeting (2026.12.21) & Daewoo E&C Official Proposal (2026.12.18)
BOARD8_DAEWOO_PROPOSAL = {
    "board_doc_title": "둔촌2동모아주택2구역 제8차 조합 이사회 회의자료 (2026.12.21 개최)",
    "proposal_submit_date": "2026년 12월 18일 정식 제출",
    "plan_filing_date": "2026년 12월 15일 강동구청 관리계획 변경(안) 접수 완료",
    "absentee_vote_date": "2027년 1월 8일(금) 10:00~20:00 (조합사무실 기표소)",
    "general_meeting_date": "2027년 1월 16일(토) (시공사 선정 임시총회)",
    "builder": "㈜대우건설 (시공능력 5위 · 신용등급 A · 부채비율 266.5%)",
    "alt_architect": "㈜정림건축종합건축사사무소 (JUNGLIM ARCHITECTURE · 종합배치도 CG)",
    "cm_leader": "기호1번 ㈜종합건축사사무소 에이에이 (제안서 제외 74.81점 압도적 1위 · 12.57억)",
    "const_cost_py_man": 880,
    "total_const_eok": 2806.68,
    "gross_floor_m2": 105434.95,
    "unified_units": 1620,
    "z2_units_daewoo": 621,
    "z2_84_units_daewoo": 208,
    "biz_loan_eok": 2552,
    "extra_reloc_z2_eok": 589,
    "extra_reloc_total_eok": 1531,
    "payment_rule": "분담금 · 환급금 모두 입주시 100% (계약 10%·중도 30%·잔금 60% 수요자 금융조달)",
    "period_rule": "철거 착공신고 후 8개월 이내 + 실착공 후 45개월 이내 (기성불)",
}

DAEWOO_PROPOSAL_COMPARE_ROWS: list[tuple[str, str, str, str]] = [
    ("시공사 · 설계 파트너", "수의계약 우선협상 추진", "㈜대우건설 정식 제안 (12/18)", "정림건축 대안설계 · 시공능력 5위(신용 A)"),
    ("1·2·3구역 통합 규모", "3개 구역 동시 수행 추진", "총 1,620세대 (입찰보증금 100억)", "성산동 모아타운(보증금 50억) 대비 2배 보증"),
    ("2구역 세대수 · 84㎡ 비중", "559세대 (84㎡ 96세대 · 17.2%)", "621세대 (84㎡ 208세대 · 33.5%)", "+62세대 · 국평 84㎡ 2.17배 급증(39㎡ 폐지)"),
    ("라이프 편입 · 행정 현황", "12/9 제6차 대의원회 논의", "12/15 강동구청 관리계획 변경 접수", "대우 배치도(621세대)에 라이프 부지 통합 반영"),
    ("제안 공사비 (3.3㎡당)", "개략 추산 평당 840만 원", "정식 제안 평당 880만 원 (기성불)", "총 2,806.7억(VAT별도) · 35종 명품 풀옵션 포함"),
    ("조합원 분담금 납부 시점", "일반적 중도금 분납 구조", "입주시 100% 납부 (10:30:60 금융)", "착공~준공 기간 중 조합원 현금 부담 0원!"),
    ("이주비 · 사업비 금융 지원", "기본 이주비 위주", "LTV 40% + 추가이주비 589억 (통합 1,531억)", "사업비 대여 2,552억(직접 100억) · PF 최저금리"),
    ("공사기간 · 일반분양 시점", "CM 84개월 전체 과업", "철거 8개월 + 실착공 45개월 이내", "착공신고필증 교부 후 3개월 내 신속 일반분양"),
    ("특화 커뮤니티 · 조망 설계", "최고 35층 일반 배치", "201동 스카이커뮤니티(29F) · 더블조망", "일자산·올림픽공원 외부조망 + 중앙 대정원 내부조망"),
    ("물가변동(ESC) · 지질 기준", "표준 도급 기준", "입찰일(26.12.18)~실착공 건설공사비지수", "한국건설기술연구원 지수 연동 · 토사 100% 기준"),
]

DAEWOO_LUXURY_GROUPS: list[tuple[str, str, list[str]]] = [
    (
        "🇮🇹🇩🇪 유럽 하이엔드 마감재 (성산동 국산 대비 전면 수입급 업그레이드)",
        "#b45309",
        [
            "주방가구: 이탈리아 라마쿠치네 급",
            "거실 아트월: 이탈리아 이탈그라니티 급",
            "주방 상판·벽: 세라믹 이탈그라니티 급",
            "강마루: 독일 하로(HARO) 급",
            "싱크볼: 이탈리아 바라짜 급",
            "수전 4종(세면·욕조·레인·주방): 독일 한스그로헤 급",
            "전망형 시스템 창호: KCC 클렌체 급",
            "욕실·현관 타일: 외산 포세린 타일",
        ],
    ),
    (
        "📺 삼성 / LG 프리미엄 빌트인 풀가전 (총 공사비 전액 포함)",
        "#1d4ed8",
        [
            "시스템 에어컨 (거실 · 안방)",
            "빌트인 냉장고 (3컬럼 하이엔드)",
            "드럼세탁기 (20kg 이상)",
            "건조기 (17kg 이상)",
            "식기세탁기 (12인용)",
            "전기오븐 (삼성/LG) & 3구 인덕션",
            "의류관리기 (3벌 · 스타일러/에어드레서)",
            "침니형 렌지후드",
        ],
    ),
    (
        "🏠 프레스티지 생활 편의 & 수납 (총 35개 무상 품목)",
        "#15803d",
        [
            "지하 세대창고 (세대당 1개소 전용)",
            "거실 · 주방 우물천장",
            "3연동 현관중문 & 붙박이장",
            "안방 비데 일체형 양변기 (대림바스 급)",
            "공용 비데 분리형 양변기 · 최고급 세면기/욕조",
            "지문인식 PUSH & PULL 디지털 도어록",
            "10인치 IoT 터치 월패드 & 스마트 스위치",
            "음식물 탈수기 · 싱크 절수기 · 스마트 생활정보기",
        ],
    ),
]

# Official Feasibility Comparison from 6th Delegate Meeting (2026.12.09) + 8th Board Update
DELEGATE_MEETING_SUMMARY = {
    "doc_title": "제6차 대의원회(12.09) 사업성 분석 & 제8차 이사회(12.21) 경과 종합",
    "delegate_date": "2026년 12월 9일(수) 개최 완료",
    "board8_date": "2026년 12월 21일(월) 개최 완료",
    "general_meeting_date": "2027년 1월 16일(토) (사전투표 1월 8일)",
    "builder_candidate": "㈜대우건설 (12/18 제안서 제출 · 평당 880만 · 35종 특화)",
    "trust_company": "신영부동산신탁㈜ (2026.10.14 강동구 제2026-182호 사업대행 고시)",
    "appraisers": "㈜하나감정평가법인 · ㈜미래새한감정평가법인 (2026.09.05 선정)",
    "architect": "에이에이(조합설계 · CM 1순위 74.81점) + 정림건축(대우 대안설계)",
    "life_status_badge": "✅ 라이프주택 편입: 12/9 대의원회 통과 → 12/15 강동구청 관리계획 변경(안) 정식 접수 완료! (대우 621세대 배치도에 통합 반영)",
    "area_total_before_m2": 65326.84,
    "area_total_after_m2": 71068.59,
    "area_total_inc_m2": 5741.75,
    "z2_area_after_manage_m2": 23300.00,
    "prop_rate_before": 131.33,
    "prop_rate_after": 141.85,
    "const_cost_py_man": 880,
    "official_gen_py_man": 5700,
    "official_mem_ratio_pct": 70.0,
}

FEASIBILITY_COMPARE_ROWS: list[tuple[str, str, str, str]] = [
    ("모아타운 전체 관리지역", "65,326.84㎡", "71,068.59㎡", "+5,741.75㎡ (12/15 강동구청 변경안 정식 접수!)"),
    ("구역면적 (2구역 단계별)", "15,592.87㎡", "16,750.90㎡ → 최종 23,300㎡", "1차 정관반영(16,751㎡) + 라이프 통합(23,300㎡)"),
    ("건립 세대수 (2구역)", "기존 503 → 조합변경 559세대", "대우 제안 621세대 (통합 1,620세대)", "조합변경 대비 +62세대 추가 확대 (39㎡ 폐지)"),
    ("전용 84㎡ (국평) 세대수", "조합 변경안 96세대 (17.2%)", "대우 제안 208세대 (33.5%)", "84A 74·84B 106·84C 28 → 국평 배정여력 2.2배↑"),
    ("공사비 단가 (3.3㎡당)", "대의원회 개략 840만 원", "대우 정식제안 880만 원 (기성불)", "35종 유럽 하이엔드 마감·삼성/LG 풀가전 전액 포함"),
    ("일반분양 매각수입 (6차 기준)", "871.5억 원", "2,617.1억 원+", "약 3.0배 폭증 (대우 84㎡ 208세대 반영 시 추가 상향 여력)"),
    ("총 수입 / 총 사업비 (6차 기준)", "4,742.5억 / 2,326.0억", "5,871.7억 / 2,843.3억 (공사비 2,807억)", "일반분양 평당 5,700만 · 조합원 70% 기준"),
    ("조합원 분담금 납부 조건", "중도금 분할 납부", "입주시 100% 일괄 납부", "수요자 금융조달(10:30:60) · 이주비 LTV40%+추가 589억"),
    ("🏆 추정 비례율 (840만→880만)", "기존 131.33% → 변경 141.85%", "880만 반영 시 약 128% 내외 추정", "ESC 물가상승 감안 보수적 110~115% 기준 자금계획 권장"),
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

UNIFIED_MOATOWN_STAGES: list[dict] = [
    {"step": "1단계", "name": "관리계획 고시 · 조합인가", "date": "2023.12 ~ 2026.10", "state": "done", "note": "1·2·3구역 조합설립 · 조합원 274명 변경인가 · 신영신탁 대행 고시"},
    {"step": "2단계", "name": "6차 대의원회 · 구청 접수", "date": "2026.12.09 ~ 12.15", "state": "done", "note": "✅ 라이프 편입 관리계획 변경(안) 강동구청 정식 접수(12/15) · 세입자조사 완료"},
    {"step": "3단계", "name": "대우 제안접수 · 8차 이사회", "date": "2026.12.18 ~ 12.21", "state": "done", "note": "✅ 대우건설 제안서 제출(평당 880만·621세대·84㎡ 208세대) · CM 개찰(에이에이 1위)"},
    {"step": "4단계", "name": "부재자투표 · 시공사 총회", "date": "2027.01.08 / 01.16", "state": "current", "note": "🔥 1/8 사전투표 → 1/16 ㈜대우건설 선정·정관변경·보궐선출 임시총회"},
    {"step": "5단계", "name": "관리계획 고시 · 통합심의", "date": "예상 2027 ~ 2028", "state": "pending", "note": "라이프 편입 고시 · 사업성 보정계수 반영 · 통합 건축심의 · 감평(하나/미래새한)"},
    {"step": "6단계", "name": "관리처분 · 착공 · 입주", "date": "철거 8M + 착공 45M", "state": "pending", "note": "착공 후 3개월 내 일반분양 · 분담금 입주시 100% · 1,620세대 브랜드 타운"},
]

TOHEOJE_INFO = {
    "status": "지정 유지 중 (서울시 25개 전 자치구 아파트 일괄 지정)",
    "expiry_date": date(2026, 12, 31),
    "residence_rule": "허가일(잔금/입주 가능일)로부터 4개월 내 전입 + 2년 실거주 의무 (갭투자 불가)",
    "moatown_pinpoint": "모아타운 구역 내 지목 '도로(사도)' 등 지분 쪼개기 방지 핀셋 토허제 병행",
    "cutoff_b": "2022년 1월 20일 (B구역 권리산정기준일)",
    "cutoff_a": "2023년 11월 2일 (A구역·확대구역 권리산정기준일)",
    "owner_action": "12/31 토허제 연장·해제 발표 → 1/8 사전투표 → 1/16 대우건설 시공사 선정 총회까지 핵심 모멘텀 집중",
}

CURATED_ARTICLES: dict[str, list[dict]] = {
    "moatown": [
        {
            "title": "[제8차 이사회 공식] ㈜대우건설 입찰제안서 정식 제출(12/18) — 평당 880만 · 분담금 입주시 100% · 35종 외산 하이엔드 특화",
            "source": "둔촌2동모아주택2구역 제8차 이사회 자료 p.7~14",
            "date": "2026-12-21",
            "tag": "공식문서",
            "summary": "총 공사비 2,806.7억(평당 880만원, 기성불), 사업비 대여 2,552억, 추가이주비 589억(1~3구역 총 1,531억), 라마쿠치네·이탈그라니티·하로·한스그로헤·클렌체·삼성/LG 풀가전 35종 무상 포함.",
            "url": "https://search.naver.com/search.naver?where=news&query=" + quote("둔촌2동 모아타운 대우건설 수의계약"),
        },
        {
            "title": "[대안설계 공개] 대우건설·정림건축 2구역 621세대 배치도 — 전용 84㎡ 96→208세대(2.2배↑) & 201동 29층 스카이커뮤니티",
            "source": "제8차 이사회 회의자료 p.8~9",
            "date": "2026-12-21",
            "tag": "사업성핵심",
            "summary": "39㎡ 초소형 폐지 및 국평 84㎡ 208세대 대폭 확대. 일자산·올림픽공원 외부 열린 조망 + 단지 내부 대정원 더블 프리미엄 조망 설계 및 2027.01.08 부재자투표 · 01.16 선정 총회 확정.",
            "url": "https://search.naver.com/search.naver?where=news&query=" + quote("둔촌2동 모아타운 대우건설 정림건축"),
        },
        {
            "title": "[제8차 이사회 제3호] 건설사업관리(CM) 7개사 입찰 개찰 — ㈜종합건축사사무소 에이에이 74.81점(12.57억) 1위",
            "source": "제8차 이사회 회의자료 p.18~22",
            "date": "2026-12-21",
            "tag": "통합시너지",
            "summary": "12/18 누리장터 개찰 결과 에이에이가 제안서 제외 점수 74.81점(2위 49.39점)으로 압도적 선두. 정관 변경(사업방해 제명·매도청구 보완)도 총회 상정.",
            "url": "https://search.naver.com/search.naver?where=news&query=" + quote("둔촌2동 모아주택2구역"),
        },
    ],
    "life_apt": [
        {
            "title": "[경과보고 공식 확인] 2026.12.15 강동구청에 '둔촌2동 77-41 모아타운 관리계획 변경(안)' 정식 접수 완료!",
            "source": "제8차 이사회 회의자료 p.6 & p.44",
            "date": "2026-12-21",
            "tag": "편입추진",
            "summary": "12/9 대의원회 의결 직후 12/15 강동구청에 관리계획 변경(안) 정식 접수 공문 발송 완료. 대우건설 621세대 종합배치도에도 라이프아파트 부지가 통합 구역계로 선반영됨.",
            "url": "https://search.naver.com/search.naver?where=news&query=" + quote("둔촌동 라이프아파트 모아타운 편입"),
        },
        {
            "title": "[제8차 이사회 제6호] 관리계획 변경 접수 및 '사업성 보정계수' 산정 위한 세입자 전수조사 완료",
            "source": "제8차 이사회 회의자료 p.44~45",
            "date": "2026-12-21",
            "tag": "사업성핵심",
            "summary": "서울시 사업성 보정계수 적용을 통한 임대주택 감축·일반분양 확대 극대화를 위해 구역 내 주거·영업 세입자 기초 현황 전수조사 완료.",
            "url": "https://search.naver.com/search.naver?where=news&query=" + quote("서울시 모아타운 사업성 보정계수"),
        },
        {
            "title": "둔촌동 라이프아파트 101동(전용 84㎡ · 대지지분 13.3평), 2026 하반기 12.0~12.7억 신고가 흐름",
            "source": "국토부 실거래 · KB시세 종합",
            "date": "2026-12",
            "tag": "시세흐름",
            "summary": "대우건설 제안안에서 84㎡ 물량이 96→208세대로 2배 이상 늘어나고 분담금 입주시 100% 조건이 제시되면서 편입 완료 시 국평 배정 안정성 및 보유 여건 대폭 개선.",
            "url": "https://search.naver.com/search.naver?where=news&query=" + quote("둔촌동 라이프 아파트 실거래가"),
        },
    ],
    "toheoje": [
        {
            "title": "서울 25개 전 자치구 아파트 토지거래허가구역, 2026년 12월 31일 만료 코앞 — 연말 연장·해제 발표 임박",
            "source": "서울시 · 경제언론 종합",
            "date": "2026-12",
            "tag": "연말 만료",
            "summary": "강동구 둔촌동 아파트 포함 서울 전역 아파트 토허제 기한이 2026.12.31 도래. 9일 내 정부·서울시 연장 또는 선별 해제 결론 발표 예정.",
            "url": "https://search.naver.com/search.naver?where=news&query=" + quote("서울 강동구 토지거래허가구역 2026년 12월"),
        },
        {
            "title": "둔촌동 77-41 모아타운 권리산정기준일 및 정관 제40조 매도청구·현금청산 기준 명확화",
            "source": "강동구청 고시 · 제8차 이사회 p.17",
            "date": "2026-12-21",
            "tag": "권리산정일",
            "summary": "1993년 준공 구분등기 라이프 101동 401호는 지분쪼개기 대상 아님. 향후 편입 고시 및 분양신청 기한 내 신청·계약 절차만 철저히 준수하면 됨.",
            "url": "https://search.naver.com/search.naver?where=news&query=" + quote("둔촌동 77-41 권리산정기준일"),
        },
    ],
}


# ==============================================================================
# 2. Valuation & Presale Engine (59㎡ / 74㎡ / 84㎡ — Updated with Daewoo 621-unit counts)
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
    gen_py_price_man: float = 5500.0,
    member_discount_pct: float = 25.0,
    post_84_eok: float = 25.0,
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

    post_74_eok = round(post_84_eok * 0.88, 1)
    post_59_eok = round(post_84_eok * 0.76, 1)

    # Unit counts updated to Daewoo E&C 621-unit official proposal (59㎡: 275, 74㎡: 50, 84㎡: 208)
    plans = []
    for label, supply_py, units_cnt, post_mkt in [
        ("전용 59㎡ (공급 24.9평)", 24.94, 275, post_59_eok),
        ("전용 74㎡ (공급 30.8평)", 30.81, 50, post_74_eok),
        ("전용 84㎡ (공급 35.1평 · 국평)", 35.08, 208, post_84_eok),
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
        resp = requests.get(url, headers=headers, timeout=4)
        resp.raise_for_status()
        root = ET.fromstring(resp.content)
        items = []
        for item in root.findall("./channel/item")[:max_items]:
            raw_title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            pub_raw = (item.findtext("pubDate") or "").strip()
            src_el = item.find("source")
            source = (src_el.text.strip() if src_el is not None and src_el.text else "Google News")
            if " - " in raw_title and source in raw_title:
                title = raw_title.rsplit(" - ", 1)[0].strip()
            else:
                title = raw_title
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
    life_t = pd.DataFrame()
    if molit_key.strip():
        tdf = fetch_molit_apt_trades(molit_key, "11740", months=12)
        if not tdf.empty:
            mask = tdf["apt_name"].str.contains("라이프", na=False) & tdf["dong"].str.contains("둔촌", na=False)
            life_t = tdf[mask].copy()
            if life_t.empty:
                life_t = tdf[tdf["apt_name"].str.contains("라이프", na=False)].copy()

    if life_t.empty:
        # Fallback to pre-synced automated MOLIT live cache
        from realestate.apt_screener import load_molit_live_cache

        cached = load_molit_live_cache().get("life_apt_trades") or []
        if cached:
            life_t = pd.DataFrame(cached)

    return {"is_live": not life_t.empty, "trades": life_t, "rents": pd.DataFrame()}


# ==============================================================================
# 4. Apple Titanium Light UI Renderers & Charts
# ==============================================================================
def render_moatown_hero(live_price: float, buy_price: float, is_live_tx: bool) -> str:
    today_kst = datetime.now(timezone(timedelta(hours=9))).date()
    d_toh = (TOHEOJE_INFO["expiry_date"] - today_kst).days
    dday_toh = f"D-{d_toh}" if d_toh > 0 else ("D-DAY" if d_toh == 0 else f"만료 +{abs(d_toh)}일")
    d_gm = (date(2027, 1, 16) - today_kst).days
    dday_gm = f"D-{d_gm}" if d_gm > 0 else ("오늘 총회!" if d_gm == 0 else "총회 완료")

    pnl_eok = live_price - buy_price
    pnl_col = "#4ade80" if pnl_eok >= 0 else "#fca5a5"
    tx_badge = "국토부 LIVE" if is_live_tx else "2026 하반기 실거래"

    return _compact(f"""
    <div class="hero-wrap">
      <div>
        <div style="font-size:0.73rem; letter-spacing:0.09em; color:#d4a359; font-weight:700;">DUNCHON 2-DONG MOATOWN (제8차 이사회 · 대우건설 제안 반영) × LIFE APT 101-401</div>
        <div style="font-size:1.52rem; font-weight:800; letter-spacing:-0.03em; margin-top:4px;">둔촌2동 통합 모아타운 &amp; 라이프아파트 101동 401호</div>
        <div style="font-size:0.82rem; color:#d6d3d1; margin-top:4px;">
          {LIFE_APT_PROFILE['address']} · 대지지분 <b>약 44㎡(13.3평)</b> · <b>㈜대우건설</b> 평당 <b>880만</b>(35종 풀옵션·분담금 입주시 100%) · 2구역 <b>621세대(84㎡ 208세대)</b>
        </div>
      </div>
      <div style="display:flex; gap:9px; flex-wrap:wrap;">
        <div style="background:rgba(21,128,61,0.28); border:1px solid rgba(74,222,128,0.42); border-radius:14px; padding:10px 14px;">
          <div style="font-size:0.69rem; color:#bbf7d0;">라이프 편입 · 강동구청 (12/15)</div>
          <div style="font-size:1.12rem; font-weight:800; color:#f0fdf4;">관리계획 변경 접수완료 <span style="font-size:0.74rem; color:#86efac;">(대우배치 통합)</span></div>
        </div>
        <div style="background:rgba(29,78,216,0.30); border:1px solid rgba(147,197,253,0.40); border-radius:14px; padding:10px 14px;">
          <div style="font-size:0.69rem; color:#bfdbfe;">대우건설 선정 총회 (2027.01.16)</div>
          <div style="font-size:1.12rem; font-weight:800; color:#eff6ff; font-variant-numeric:tabular-nums;">{dday_gm} <span style="font-size:0.74rem; color:#93c5fd;">(1/8 부재자투표)</span></div>
        </div>
        <div style="background:rgba(255,255,255,0.08); border:1px solid rgba(255,255,255,0.12); border-radius:14px; padding:10px 14px;">
          <div style="font-size:0.69rem; color:#a8a29e;">내 매수가 vs 시세 ({tx_badge})</div>
          <div style="font-size:1.12rem; font-weight:800; font-variant-numeric:tabular-nums;">
            {buy_price:.2f}억 <span style="font-size:0.77rem; color:{pnl_col};">→ {live_price:.2f}억 ({pnl_eok:+.2f}억)</span>
          </div>
        </div>
        <div style="background:rgba(185,28,28,0.28); border:1px solid rgba(248,113,113,0.35); border-radius:14px; padding:10px 14px;">
          <div style="font-size:0.69rem; color:#fecaca;">강동구 토허제 (2026.12.31)</div>
          <div style="font-size:1.12rem; font-weight:800; color:#fef2f2; font-variant-numeric:tabular-nums;">{dday_toh} <span style="font-size:0.73rem; color:#fecaca;">연말 발표</span></div>
        </div>
      </div>
    </div>
    """)


def render_daewoo_proposal_panel() -> str:
    """Highlight Daewoo E&C's official Dec 18 bid proposal & 35 luxury items from the 8th Board Meeting."""
    b = BOARD8_DAEWOO_PROPOSAL
    rows_html = []
    for k, prev, cur, note in DAEWOO_PROPOSAL_COMPARE_ROWS:
        is_hl = any(t in k for t in ("공사비", "분담금", "84㎡", "라이프"))
        bg = "rgba(29,78,216,0.045)" if is_hl else "transparent"
        rows_html.append(
            f'<tr style="background:{bg}; border-bottom:1px solid rgba(28,25,23,0.07);">'
            f'<td style="padding:10px 10px; font-weight:800; color:#1c1917;">{k}</td>'
            f'<td style="padding:10px 8px; text-align:right; color:#78716c; font-size:0.8rem;">{prev}</td>'
            f'<td style="padding:10px 8px; text-align:right; font-weight:800; color:#1d4ed8; font-variant-numeric:tabular-nums;">{cur}</td>'
            f'<td style="padding:10px 10px; font-weight:700; color:#15803d; font-size:0.79rem;">{note}</td>'
            f'</tr>'
        )

    groups_html = []
    for g_title, accent, items in DAEWOO_LUXURY_GROUPS:
        pills = "".join(
            f'<span style="display:inline-block; padding:4px 9px; margin:3px 4px 3px 0; border-radius:8px; '
            f'background:#ffffff; border:1px solid rgba(28,25,23,0.10); font-size:0.75rem; font-weight:700; color:#1c1917;">✓ {it}</span>'
            for it in items
        )
        groups_html.append(
            f'<div style="padding:12px 14px; border-radius:12px; background:#f5f2ec; border-left:4px solid {accent}; margin-top:9px;">'
            f'<div style="font-size:0.81rem; font-weight:800; color:{accent}; margin-bottom:5px;">{g_title}</div>'
            f'<div>{pills}</div>'
            f'</div>'
        )

    return _compact(f"""
    <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:13px; margin:8px 0 14px 0;">
      <div class="glass-card" style="padding:16px 18px; border:1.5px solid rgba(29,78,216,0.28);">
        <div class="card-kicker"><span>대우건설 정식 제안 공사비</span><span class="ticker-badge" style="color:#1d4ed8; background:rgba(29,78,216,0.12);">기성불 · 35종 포함</span></div>
        <div style="font-size:1.72rem; font-weight:900; color:#1d4ed8; margin:6px 0 2px 0; font-variant-numeric:tabular-nums;">평당 880만</div>
        <div style="font-size:0.75rem; color:#57534e;">총 2,806.7억 (연면적 105,435㎡ · VAT별도)</div>
      </div>
      <div class="glass-card" style="padding:16px 18px; border:1.5px solid rgba(21,128,61,0.30);">
        <div class="card-kicker"><span>조합원 분담금 납부 조건</span><span class="ticker-badge" style="color:#15803d; background:rgba(21,128,61,0.12);">초특급 금융</span></div>
        <div style="font-size:1.58rem; font-weight:900; color:#15803d; margin:6px 0 2px 0;">입주시 100%</div>
        <div style="font-size:0.75rem; color:#57534e;">10%:30%:60% 수요자 금융 · 공사 중 현금부담 0원</div>
      </div>
      <div class="glass-card" style="padding:16px 18px; border:1.5px solid rgba(180,83,9,0.30);">
        <div class="card-kicker"><span>2구역 국평 84㎡ 세대수</span><span class="ticker-badge" style="color:#b45309; background:rgba(180,83,9,0.12);">2.17배 급증!</span></div>
        <div style="font-size:1.66rem; font-weight:900; color:#b45309; margin:6px 0 2px 0; font-variant-numeric:tabular-nums;">96 → 208세대</div>
        <div style="font-size:0.75rem; color:#57534e;">총 621세대(통합 1,620) · 라이프 부지 통합 배치</div>
      </div>
      <div class="glass-card" style="padding:16px 18px;">
        <div class="card-kicker"><span>이주비 · 사업비 · 총회 일정</span><span class="ticker-badge" style="color:#1c1917; background:rgba(28,25,23,0.09);">1/8 사전 · 1/16 총회</span></div>
        <div style="font-size:1.34rem; font-weight:900; color:#1c1917; margin:7px 0 3px 0; font-variant-numeric:tabular-nums;">추가이주비 1,531억</div>
        <div style="font-size:0.75rem; color:#57534e;">2구역 추가 589억(+LTV 40%) · 사업비 대여 2,552억</div>
      </div>
    </div>

    <div class="glass-card" style="padding:20px 22px; overflow-x:auto; margin-bottom:16px;">
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px; flex-wrap:wrap; gap:8px;">
        <span style="font-weight:800; font-size:0.98rem; color:#1c1917;">🏗️ 제8차 이사회 공개 · ㈜대우건설 입찰가격제안서 &amp; 대안설계 핵심 요약</span>
        <span style="font-size:0.73rem; color:#57534e; font-weight:600;">출처: {b['board_doc_title']} (p.7~14)</span>
      </div>
      <table style="width:100%; border-collapse:collapse; font-size:0.83rem;">
        <thead>
          <tr style="border-bottom:1px solid rgba(28,25,23,0.12); color:#78716c; font-size:0.74rem; font-weight:600;">
            <th style="padding:8px 10px; text-align:left;">핵심 항목</th>
            <th style="padding:8px 8px; text-align:right;">이전(6차 대의원회)</th>
            <th style="padding:8px 8px; text-align:right;">대우건설 정식 제안 (8차 이사회)</th>
            <th style="padding:8px 10px; text-align:left;">라이프 101-401 보유자 관점 수혜</th>
          </tr>
        </thead>
        <tbody>{"".join(rows_html)}</tbody>
      </table>

      <div style="margin-top:14px;">
        <div style="font-weight:800; font-size:0.9rem; color:#1c1917; margin-bottom:4px;">🎁 조합원 무상 특별제공품목 35종 (평당 880만 원 총 공사비에 전액 포함 · 써밋급 외산 스펙)</div>
        {"".join(groups_html)}
      </div>
    </div>
    """)


def render_official_feasibility_panel() -> str:
    """Highlight official business feasibility numbers across 6th Delegate & 8th Board Meetings."""
    d = DELEGATE_MEETING_SUMMARY
    rows_html = []
    for k, before, after, delta in FEASIBILITY_COMPARE_ROWS:
        is_hl = any(t in k for t in ("비례율", "84㎡", "관리지역", "분담금"))
        bg = "rgba(21,128,61,0.05)" if is_hl else "transparent"
        dcol = "#15803d" if ("+" in delta or "폭증" in delta or "접수" in delta or "2.2배" in delta) else "#1d4ed8"
        rows_html.append(
            f'<tr style="background:{bg}; border-bottom:1px solid rgba(28,25,23,0.07);">'
            f'<td style="padding:10px 10px; font-weight:700; color:#1c1917;">{k}</td>'
            f'<td style="padding:10px 8px; text-align:right; color:#78716c; font-variant-numeric:tabular-nums;">{before}</td>'
            f'<td style="padding:10px 8px; text-align:right; font-weight:800; color:#1c1917; font-variant-numeric:tabular-nums;">{after}</td>'
            f'<td style="padding:10px 10px; font-weight:700; color:{dcol}; font-size:0.79rem;">{delta}</td>'
            f'</tr>'
        )

    return _compact(f"""
    <div class="glass-card" style="padding:20px 22px; overflow-x:auto; margin-bottom:16px;">
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px; flex-wrap:wrap; gap:8px;">
        <span style="font-weight:800; font-size:0.98rem; color:#1c1917;">📊 조합 사업성 지표 &amp; 대우건설 제안 반영 종합 비교</span>
        <span style="font-size:0.73rem; color:#57534e; font-weight:600;">출처: {d['doc_title']}</span>
      </div>
      <table style="width:100%; border-collapse:collapse; font-size:0.83rem;">
        <thead>
          <tr style="border-bottom:1px solid rgba(28,25,23,0.12); color:#78716c; font-size:0.74rem; font-weight:600;">
            <th style="padding:8px 10px; text-align:left;">사업성 항목</th>
            <th style="padding:8px 8px; text-align:right;">기존 / 6차 변경안</th>
            <th style="padding:8px 8px; text-align:right;">8차 이사회 · 대우 제안 반영</th>
            <th style="padding:8px 10px; text-align:left;">사업성 핵심 포인트</th>
          </tr>
        </thead>
        <tbody>{"".join(rows_html)}</tbody>
      </table>
      <div style="margin-top:12px; padding:11px 14px; border-radius:12px; background:#f2efe9; font-size:0.79rem; color:#44403c; line-height:1.55;">
        <b style="color:#1c1917;">💡 제8차 이사회(12/21) 기준 라이프 101-401 핵심 체크:</b>
        ① <b>라이프 편입 진전:</b> 12/9 대의원회 통과 후 <b>2026.12.15 강동구청에 모아타운 관리계획 변경(안) 정식 접수</b>가 완료되었고, <b>사업성 보정계수</b> 산정을 위한 세입자 전수조사도 끝났습니다. 특히 대우건설·정림건축의 621세대 배치도에는 <b>이미 라이프 부지가 통합 반영</b>되어 있습니다.
        ② <b>국평 84㎡ 배정 안정성 급상승:</b> 기존 84㎡ 96세대에서 <b>대우 제안안 208세대로 2.17배 급증</b>하여, 라이프아파트 조합원이 편입된 뒤에도 전원 안정적으로 84㎡를 배정받을 수 있는 물량 여유가 확보되었습니다.
        ③ <b>공사비 &amp; 현금흐름:</b> 정식 제안 공사비가 <b>평당 880만 원(35종 유럽 명품 마감·풀가전 포함)</b>으로 900만 원 미만에서 방어되었고, <b>분담금 입주시 100% 납부</b> 조건 덕분에 착공~입주까지 약 4~5년간 추가 현금 납부 부담이 없습니다.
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


@st.dialog("🔍 도면 고해상도 확대 보기", width="large")
def _open_image_zoom_dialog(img_path_str: str, title: str, caption: str) -> None:
    """Interactive pan-and-zoom dialog (mouse wheel, drag, mobile pinch-zoom, 100~400%)."""
    p = Path(img_path_str)
    uri = _load_image_data_uri(img_path_str)
    if not uri or not p.exists():
        st.error("도면 이미지를 불러올 수 없습니다.")
        return

    safe_title = _html.escape(title)
    safe_caption = _html.escape(caption)
    viewer_html = f"""
    <!doctype html>
    <html lang="ko">
    <head>
      <meta charset="utf-8" />
      <style>
        * {{ box-sizing: border-box; }}
        html, body {{
          margin: 0; padding: 0; width: 100%; height: 100%; overflow: hidden;
          font-family: -apple-system, BlinkMacSystemFont, 'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif;
          background: #18181b; color: #faf9f6;
        }}
        .toolbar {{
          display: flex; align-items: center; justify-content: space-between; gap: 8px;
          padding: 8px 12px; background: #27272a; border-bottom: 1px solid rgba(255,255,255,0.1);
          flex-wrap: wrap;
        }}
        .tb-left {{ display: flex; align-items: center; gap: 5px; flex-wrap: wrap; }}
        .tb-title {{ font-size: 13px; font-weight: 700; color: #faf9f6; margin-right: 6px; }}
        .btn {{
          background: rgba(255,255,255,0.1); color: #faf9f6; border: 1px solid rgba(255,255,255,0.16);
          border-radius: 7px; padding: 4px 9px; font-size: 12px; font-weight: 700; cursor: pointer;
          transition: background 0.15s;
        }}
        .btn:hover {{ background: rgba(255,255,255,0.22); }}
        .btn.active {{ background: #b08338; border-color: #d4a853; color: #fff; }}
        .zoom-readout {{
          font-size: 12px; font-weight: 800; color: #fde68a; min-width: 44px; text-align: center;
          font-variant-numeric: tabular-nums;
        }}
        .hint {{ font-size: 11px; color: #a8a29e; }}
        .stage {{
          position: relative; width: 100%; height: calc(100% - 46px);
          overflow: hidden; background: #0f0f11; cursor: grab; touch-action: none;
          display: flex; align-items: center; justify-content: center;
        }}
        .stage.dragging {{ cursor: grabbing; }}
        #zoomImg {{
          max-width: 100%; max-height: 100%; user-select: none; -webkit-user-drag: none;
          transform-origin: center center; will-change: transform;
          box-shadow: 0 10px 30px rgba(0,0,0,0.45);
        }}
      </style>
    </head>
    <body>
      <div class="toolbar">
        <div class="tb-left">
          <span class="tb-title">{safe_title}</span>
          <button class="btn" onclick="stepZoom(-0.5)">−</button>
          <span class="zoom-readout" id="zPct">100%</span>
          <button class="btn" onclick="stepZoom(0.5)">＋</button>
          <button class="btn" onclick="setZoom(1)">100%</button>
          <button class="btn" onclick="setZoom(1.5)">150%</button>
          <button class="btn" onclick="setZoom(2)">200%</button>
          <button class="btn" onclick="setZoom(3)">300%</button>
          <button class="btn" onclick="setZoom(4)">400%</button>
          <button class="btn" onclick="resetView()">↺ 초기화</button>
        </div>
        <span class="hint">휠/핀치 확대 · 드래그 이동 · 더블클릭 확대</span>
      </div>
      <div class="stage" id="stage">
        <img id="zoomImg" src="{uri}" alt="{safe_title}" draggable="false" />
      </div>
      <script>
        const stage = document.getElementById('stage');
        const img = document.getElementById('zoomImg');
        const zPct = document.getElementById('zPct');
        let scale = 1, tx = 0, ty = 0;
        let dragging = false, startX = 0, startY = 0, startTx = 0, startTy = 0;
        let pinchDist0 = 0, pinchScale0 = 1;

        function clampScale(s) {{ return Math.min(4.5, Math.max(0.8, s)); }}
        function apply() {{
          img.style.transform = `translate(${{tx}}px, ${{ty}}px) scale(${{scale}})`;
          zPct.textContent = Math.round(scale * 100) + '%';
        }}
        function setZoom(s) {{
          scale = clampScale(s);
          if (scale <= 1.01) {{ tx = 0; ty = 0; }}
          apply();
        }}
        function stepZoom(d) {{ setZoom(scale + d); }}
        function resetView() {{ scale = 1; tx = 0; ty = 0; apply(); }}

        stage.addEventListener('wheel', (e) => {{
          e.preventDefault();
          const factor = e.deltaY < 0 ? 1.18 : 1 / 1.18;
          setZoom(scale * factor);
        }}, {{ passive: false }});

        stage.addEventListener('dblclick', () => {{
          if (scale > 1.2) resetView(); else setZoom(2.2);
        }});

        stage.addEventListener('mousedown', (e) => {{
          if (e.button !== 0) return;
          dragging = true;
          stage.classList.add('dragging');
          startX = e.clientX; startY = e.clientY;
          startTx = tx; startTy = ty;
        }});
        window.addEventListener('mousemove', (e) => {{
          if (!dragging) return;
          tx = startTx + (e.clientX - startX);
          ty = startTy + (e.clientY - startY);
          apply();
        }});
        window.addEventListener('mouseup', () => {{
          dragging = false;
          stage.classList.remove('dragging');
        }});

        stage.addEventListener('touchstart', (e) => {{
          if (e.touches.length === 2) {{
            dragging = false;
            const dx = e.touches[0].clientX - e.touches[1].clientX;
            const dy = e.touches[0].clientY - e.touches[1].clientY;
            pinchDist0 = Math.hypot(dx, dy);
            pinchScale0 = scale;
          }} else if (e.touches.length === 1) {{
            dragging = true;
            startX = e.touches[0].clientX; startY = e.touches[0].clientY;
            startTx = tx; startTy = ty;
          }}
        }}, {{ passive: false }});
        stage.addEventListener('touchmove', (e) => {{
          if (e.touches.length === 2 && pinchDist0 > 0) {{
            e.preventDefault();
            const dx = e.touches[0].clientX - e.touches[1].clientX;
            const dy = e.touches[0].clientY - e.touches[1].clientY;
            scale = clampScale(pinchScale0 * (Math.hypot(dx, dy) / pinchDist0));
            apply();
          }} else if (e.touches.length === 1 && dragging) {{
            e.preventDefault();
            tx = startTx + (e.touches[0].clientX - startX);
            ty = startTy + (e.touches[0].clientY - startY);
            apply();
          }}
        }}, {{ passive: false }});
        stage.addEventListener('touchend', () => {{ dragging = false; pinchDist0 = 0; }});
      </script>
    </body>
    </html>
    """
    components.html(viewer_html, height=620, scrolling=False)
    st.caption(safe_caption)
    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
    st.download_button(
        "⬇️ 원본 고해상도 이미지 저장",
        data=p.read_bytes(),
        file_name=p.name,
        mime=mime,
        width="stretch",
        key=f"dl_{p.stem}",
    )


def render_zoomable_image_card(
    img_path: Path,
    caption: str,
    alt: str = "도면",
    key: str = "img",
    dialog_title: str = "도면 고해상도 확대 보기",
) -> None:
    """Render an architectural image card with native crisp view + 400% pan/zoom modal button."""
    if not img_path.exists():
        return
    with st.container(border=True):
        st.image(str(img_path), width="stretch")
        st.markdown(
            f'<div style="font-size:0.76rem; color:#57534e; margin:2px 0 8px 0; text-align:center; font-weight:600;">{_html.escape(caption)}</div>',
            unsafe_allow_html=True,
        )
        btn_type = "primary" if key in ("daewoo_cg", "daewoo_207") else "secondary"
        if st.button(
            "🔍 고해상도 확대 · 드래그 보기 (최대 400%)",
            key=f"zoom_btn_{key}",
            type=btn_type,
            width="stretch",
        ):
            _open_image_zoom_dialog(str(img_path), dialog_title, caption)


def render_royal_84_summary_panel() -> str:
    """Render 3-card royal building & view summary for Daewoo + Junglim's 621-unit CG layout (PDF p.9~10)."""
    return _compact("""
    <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(260px, 1fr)); gap:13px; margin:10px 0 12px 0;">
      <div class="glass-card" style="padding:16px 18px; border:1.5px solid rgba(220,38,38,0.34);">
        <div class="card-kicker"><span style="color:#dc2626; font-weight:800;">🥇 공동 1순위 · 201동 (랜드마크)</span><span class="ticker-badge" style="color:#dc2626; background:rgba(220,38,38,0.12);">29F · 스카이커뮤니티</span></div>
        <div style="font-size:1.12rem; font-weight:900; color:#1c1917; margin:6px 0 4px 0;">84A/B/C 집중 · 로얄층 18~29F</div>
        <div style="font-size:0.76rem; color:#44403c; line-height:1.5;">
          최상층 <b>스카이커뮤니티(29F)</b>가 설치되는 대표 주동. 북동측 <b>오픈워터코트</b> 수공간 + 남동측 <b>일자산·중앙정원 더블 프리미엄 조망</b> 확보.
        </div>
      </div>
      <div class="glass-card" style="padding:16px 18px; border:1.5px solid rgba(29,78,216,0.34);">
        <div class="card-kicker"><span style="color:#1d4ed8; font-weight:800;">🥇 공동 1순위 · 207동 남측</span><span class="ticker-badge" style="color:#1d4ed8; background:rgba(29,78,216,0.12);">27F · 정남향 듀얼</span></div>
        <div style="font-size:1.12rem; font-weight:900; color:#1c1917; margin:6px 0 4px 0;">정남향 수경정원뷰 · 로얄층 16~27F</div>
        <div style="font-size:0.76rem; color:#44403c; line-height:1.5;">
          앞동 <b>206동이 13~15F 저층</b>으로 설계되어 <b>16층 이상</b>이면 정남향 영구 개방감 + 단지 중앙 <b>블루밍갤러리 수경정원 뷰</b>를 동시에 누리는 핵심 동.
        </div>
      </div>
      <div class="glass-card" style="padding:16px 18px; border:1px solid rgba(180,83,9,0.30);">
        <div class="card-kicker"><span style="color:#b45309; font-weight:800;">★ 라이프 통합 &amp; 84㎡ 208세대</span><span class="ticker-badge" style="color:#b45309; background:rgba(180,83,9,0.12);">96 → 208세대</span></div>
        <div style="font-size:1.12rem; font-weight:900; color:#1c1917; margin:6px 0 4px 0;">옛 라이프 부지 → 206·207동·주출입구</div>
        <div style="font-size:0.76rem; color:#44403c; line-height:1.5;">
          대우·정림건축 종합배치도(621세대)에 <b>이미 라이프아파트 부지가 통합 반영</b>되어 커브형 메인 문주와 206·207동이 배치되었으며, 39㎡ 폐지로 84㎡가 208세대로 확대됨.
        </div>
      </div>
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
          <div style="font-size:0.74rem; color:#1d4ed8; font-weight:700; letter-spacing:0.06em;">UNIFIED MASTERPLAN · 둔촌2동 모아타운 1·2·3구역 통합 1,620세대 (제8차 이사회 반영)</div>
          <div style="font-size:1.03rem; font-weight:800; color:#1c1917; margin-top:4px;">{DELEGATE_MEETING_SUMMARY['life_status_badge']}</div>
          <div style="font-size:0.8rem; color:#57534e; margin-top:3px;">
            전체 관리지역 <b>71,068.59㎡</b> · 대우건설 정식제안(<b>평당 880만 · 2구역 621세대 · 분담금 입주시 100%</b>) · <b>1/8 부재자투표 → 1/16 선정 총회</b>
          </div>
        </div>
        <div class="agent-stance" style="background:rgba(29,78,216,0.14); color:#1d4ed8;">12/15 구청접수 · 1/16 총회</div>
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
    contrib_str = f"{p84['extra_contrib_eok']:+.2f}억 (입주시)" if p84["extra_contrib_eok"] >= 0 else f"{abs(p84['extra_contrib_eok']):.2f}억 환급"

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
        <div style="font-size:0.74rem; color:#57534e;">감정가 {val['appraisal_eok']:.2f}억 × 비례율 {val['prop_rate_pct']:.1f}% (대우 880만 기준 ~128%)</div>
      </div>
      <div class="glass-card" style="padding:17px 19px;">
        <div class="card-kicker"><span>예상 분양가 (평당 {val['gen_py_price_man']:,.0f}만)</span><span class="ticker-badge">조합원 -{val['member_discount_pct']:.0f}%</span></div>
        <div style="font-size:1.15rem; font-weight:800; color:#1c1917; margin:7px 0 3px 0; font-variant-numeric:tabular-nums;">
          84㎡ 일반 {p84['gen_price_eok']:.1f}억 · 조합 {p84['mem_price_eok']:.1f}억
        </div>
        <div style="font-size:0.74rem; color:#57534e;">59㎡ 조합 <b>{p59['mem_price_eok']:.1f}억</b> · 74㎡ 조합 <b>{p74['mem_price_eok']:.1f}억</b></div>
      </div>
      <div class="glass-card" style="padding:17px 19px;">
        <div class="card-kicker"><span>84㎡ 총원가 &amp; 안전마진</span><span class="ticker-badge" style="color:{p_col}; background:{p_col}16;">{contrib_str}</span></div>
        <div style="font-size:1.68rem; font-weight:800; color:{p_col}; margin:6px 0 2px 0; font-variant-numeric:tabular-nums;">{p84['est_profit_eok']:+.2f}억 ({p84['est_roi_pct']:+.1f}%)</div>
        <div style="font-size:0.74rem; color:#57534e;">총원가 {p84['total_cost_eok']:.2f}억 vs 완공 시세 {p84['post_mkt_eok']:.1f}억 (포레온 현 29억)</div>
      </div>
    </div>
    """)


def render_presale_comparison_table(val: dict) -> str:
    rows = []
    for p in val["plans"]:
        pcol = "#15803d" if p["est_profit_eok"] >= 0 else "#b91c1c"
        contrib_lbl = (
            f"+{p['extra_contrib_eok']:.2f}억 (입주시 100%)"
            if p["extra_contrib_eok"] >= 0
            else f"-{abs(p['extra_contrib_eok']):.2f}억 환급 (입주시)"
        )
        contrib_col = "#b45309" if p["extra_contrib_eok"] >= 0 else "#15803d"
        rows.append(
            f'<tr style="border-bottom:1px solid rgba(28,25,23,0.07);">'
            f'<td style="padding:12px 10px; font-weight:800; color:#1c1917;">{p["type"]}<div style="font-size:0.71rem; color:#1d4ed8; font-weight:600;">대우 제안안 {p["units_cnt"]}세대</div></td>'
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
        <span style="font-weight:800; font-size:0.98rem; color:#1c1917;">🧮 라이프 101동 401호 · 59㎡ / 74㎡ / 84㎡ 분양가 &amp; 분담금 비교 (입주시 100% 납부 반영)</span>
        <span style="font-size:0.74rem; color:#78716c;">세대수: 대우건설 제안 621세대 반영 (59형 275 · 74형 50 · 84형 208세대) · 35종 풀옵션 무상 포함</span>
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
        <b style="color:#1c1917;">💡 둔촌동 544·544-1 라이프아파트 101동 401호 공부 &amp; 대우 제안 혜택:</b>
        다필지 합산 대지지분 약 <b>44㎡(13.3평)</b> · 2026 개별공시지가 <b>838.4만/㎡</b> · 공동주택 공시가 <b>5.31~5.74억</b>.
        대우건설 제안으로 <b>가전·외산 마감재 35종(수천만 원 상당 옵션비 절감)</b>이 기본 공사비에 포함되었고, <b>분담금 입주시 100% 납부 + 이주비 LTV 40% + 추가이주비</b>가 제공되어 보유 기간 현금흐름 부담이 대폭 완화되었습니다.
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
    """Side-by-side stress test anchored on Daewoo's 880만/평 bid + ESC inflation until groundbreaking."""
    scenarios = [
        (
            "대우 공식제안 기준 (880만/평)",
            "26.12 입찰가 880만 · 추정비례율 128%",
            "일반 5,700만 · 조합원 28%↓",
            128.0,
            5700.0,
            28.0,
            "#15803d",
            "rgba(21,128,61,0.10)",
            "rgba(21,128,61,0.28)",
            "제8차 이사회 제안",
        ),
        (
            "실전 보수안 (ESC 물가반영 · 권장)",
            "실착공 ~950만/평 · 비례율 115.0%",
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
            "착공 지연 · 고물가 스트레스",
            "실착공 1,000만+/평 · 비례율 110.0%",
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
            f'<div style="font-size:0.71rem; color:#57534e; font-weight:700;">국평 84㎡ 분담금 (입주시 100%) · 총원가</div>'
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
        <b style="color:#1c1917;">🛡️ 대우건설 880만/평 제안 반영 실전 가이드:</b>
        대우건설 정식 제안가가 <b>평당 880만 원(35종 명품 옵션 포함)</b>으로 제시되면서 현재 기준 84㎡ 예상 분담금은 <b>약 +1.05억</b> 수준이나,
        입찰마감일(2026.12.18)부터 실착공일까지 <b>건설공사비지수(ESC) 물가상승분(+8~14%)</b>이 반영될 것을 감안하면 <b>실전 보수안(+2.48억 ~ +3.00억)</b>을 버퍼로 잡는 것이 여전히 합리적입니다.
        특히 <b>분담금 입주시 100% 납부</b> 조건 덕분에 입주 시점 전세보증금이나 주담대로 유연하게 정산할 수 있습니다.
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
            name="예상 추가분담금 (입주시 100%)",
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
