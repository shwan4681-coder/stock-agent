"""Render entry point for the embedded Semiconductor & DRAM Engineering Lab inside US Stock Agent."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import importlib

import streamlit as st
import streamlit.components.v1 as components

import semiconductor.dram_3d_viewer as _dram_3d_mod
if getattr(_dram_3d_mod, "VIEWER_3D_REV", "") != "s12_cell_and_peri_3d_cad":
    importlib.reload(_dram_3d_mod)
from semiconductor.dram_3d_viewer import build_dram_3d_cad_html

import semiconductor.process_flow as _proc_flow_mod
if getattr(_proc_flow_mod, "FLOW_REV", "") != "s15_public_sources":
    importlib.reload(_proc_flow_mod)
from semiconductor.process_flow import (
    DRAM_PROCESS_STEPS,
    render_beginner_zero_base_guide_html,
    render_cell_vs_peri_guide_html,
    render_defect_matrix_html,
    render_full_dram_cutaway_html,
    render_glossary_html,
    render_layer_by_layer_story_html,
    render_newsroom_8step_overview_html,
    render_nextgen_roadmap_html,
    render_nit_deep_dive_html,
    render_process_step_cards_html,
    render_skhynix_5dept_master_html,
    render_skhynix_term_compare_html,
)

import semiconductor.process_easy as _proc_easy_mod
if getattr(_proc_easy_mod, "EASY_REV", "") != "e1_public_sources":
    importlib.reload(_proc_easy_mod)
from semiconductor.process_easy import (
    EASY_NAV,
    nav_to_step,
    render_easy_detail_html,
    render_easy_overview_html,
    render_easy_sources_html,
    render_easy_step_html,
)

import semiconductor.elec_basics as _elec_mod
if getattr(_elec_mod, "ELEC_REV", "") != "b1_basics_vbb":
    importlib.reload(_elec_mod)
from semiconductor.elec_basics import (
    ELEC_TOPICS,
    render_elec_topic_html,
    render_vbb_html,
    render_vbb_why_html,
)

import semiconductor.semi_news as _semi_news_mod
if getattr(_semi_news_mod, "SEMI_NEWS_REV", "") != "s5_skhynix_newsroom_terms":
    importlib.reload(_semi_news_mod)
from semiconductor.semi_news import (
    fetch_semi_trend_news,
    render_semi_news_cards_html,
    render_tech_trend_cards_html,
)

import semiconductor.semi_market as _semi_mkt_mod
if getattr(_semi_mkt_mod, "SEMI_MKT_REV", "") != "s5_readable_typography":
    importlib.reload(_semi_mkt_mod)
from semiconductor.semi_market import (
    build_main_spot_stock_chart,
    build_semi_relative_chart,
    build_spot_range_chart,
    fetch_dramexchange_spot,
    fetch_semi_ecosystem_stocks,
    load_spot_price_history,
    render_semi_stocks_table_html,
    render_spot_kpi_cards_html,
    render_spot_table_html,
)

import semiconductor.ke_furnace_guide as _ke_guide_mod
if getattr(_ke_guide_mod, "KE_GUIDE_REV", "") != "k2_readable_typography":
    importlib.reload(_ke_guide_mod)
from semiconductor.ke_furnace_guide import (
    render_ke_hardware_manual_html,
    render_ke_kpi_strip_html,
    render_ke_pi_cards_html,
    render_ke_quixace_cutaway_html,
    render_ke_recipe_sequence_html,
)

SEMI_APP_REV = "s22_easy_process_flow"


def render_semiconductor_app() -> None:
    """Render the dedicated DRAM 3D CAD, Process Flow, and Live Memory Spot Market workbench."""
    kst_now = datetime.now(timezone(timedelta(hours=9))).strftime("%Y-%m-%d %H:%M KST")

    # Wide desktop container + boosted readable typography across ALL Semiconductor tabs
    st.markdown(
        """
        <style>
        .block-container {
          max-width: min(1880px, 96vw) !important;
          padding-left: 1.6rem !important;
          padding-right: 1.6rem !important;
        }
        div[data-testid="stCaptionContainer"] p {
          font-size: 0.92rem !important;
          line-height: 1.55 !important;
          color: #44403c !important;
        }
        div[data-testid="stRadio"] label p,
        div[data-testid="stCheckbox"] label p {
          font-size: 0.95rem !important;
          font-weight: 600 !important;
        }
        div[data-testid="stButtonGroup"] button[aria-checked="true"] {
          background: #18181b !important;
          color: #ffffff !important;
        }
        div[data-testid="stButtonGroup"] button[aria-checked="true"] p {
          color: #ffffff !important;
        }
        div[data-testid="stTextInput"] input {
          font-size: 0.94rem !important;
        }
        div[data-testid="stMarkdownContainer"] span:has(> img),
        div[data-testid="stImage"] {
          width: 100% !important;
          max-width: 100% !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="hero-wrap">
          <div>
            <div style="font-size:0.72rem; font-weight:700; letter-spacing:0.12em; text-transform:uppercase; color:#38bdf8; margin-bottom:4px;">SEMICONDUCTOR ENGINEERING TERMINAL</div>
            <div class="hero-title">DRAM 3D CAD &amp; Memory Lab</div>
            <div class="hero-sub">SK하이닉스 1cnm 6F² BG 3D 뷰어 · 공정 Flow · KE QUIXACE-II 퍼니스 매뉴얼/공정개선 · 현물가</div>
          </div>
          <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap;">
            <div class="live-pill">
              <span class="pulse-dot"></span>
              {kst_now}
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_options = [
        "🧊 3D DRAM 구조 (CAD)",
        "⚙️ DRAM Process Flow",
        "⚡ 전기 기초",
        "🔥 KE 퍼니스 · 공정개선",
        "💹 현물가 · 반도체 업황",
        "📰 최신 반도체 동향",
    ]
    active_tab = st.segmented_control(
        "반도체 메뉴",
        options=tab_options,
        default="🧊 3D DRAM 구조 (CAD)",
        selection_mode="single",
        label_visibility="collapsed",
        width="stretch",
        key="semi_nav_tabs",
    )
    if not active_tab:
        active_tab = "🧊 3D DRAM 구조 (CAD)"

    # ==========================================================================
    # TAB 1: 3D CAD Interactive DRAM Viewer
    # ==========================================================================
    if active_tab == "🧊 3D DRAM 구조 (CAD)":
        st.markdown(
            """
            <style>
            .block-container {
              max-width: 98vw !important;
              padding-left: 1.2rem !important;
              padding-right: 1.2rem !important;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )
        hdr_l, hdr_r = st.columns([2.8, 1.8], vertical_alignment="center")
        with hdr_l:
            st.caption(
                "우측 상단 **`⛶ 전체화면 / ↗ 새 창`**으로 모니터 가득 볼 수 있고, **`🔥 NIT/POLY · 💎 NIT · 🟣 POLY`** 버튼으로 "
                "**Furnace(LP-CVD) 막질만 즉시 하이라이트**할 수 있습니다. (3D 부품 · 레이어 · 회로도 어디든 클릭 연동)"
            )
        with hdr_r:
            cad_size_lbl = st.radio(
                "뷰어 크기",
                options=["대형 (1080px)", "초대형 (1350px)", "극대 (1600px)"],
                index=0,
                horizontal=True,
                label_visibility="collapsed",
                key="semi_cad_height",
            )
        cad_h = 1600 if "1600" in cad_size_lbl else (1350 if "1350" in cad_size_lbl else 1080)
        components.html(build_dram_3d_cad_html(height_px=cad_h), height=cad_h + 10, scrolling=False)

        with st.expander("🎓 3분 만에 이해하는 DRAM 원리 (기계공학·물탱크 비유 입문 가이드)", expanded=False):
            st.markdown(
                "#### 1️⃣ 전기 용어 ↔ 기계/유체 1:1 번역표\n"
                "| 전기/반도체 용어 | 기계·유체 비유 | 쉬운 설명 |\n"
                "| :--- | :--- | :--- |\n"
                "| **전압 (`V`, `VDD`, `V_PP`)** | **수압 (압력)** | 전자를 밀어내는 힘. 높을수록 세게 밀고, 음전압(`-`)은 당겨서 잠금 |\n"
                "| **전류 (`I`)** | **유량 (물의 흐름)** | 단위 시간당 흘러가는 전하의 양 |\n"
                "| **저항 (`R`)** | **배관 마찰 손실** | 선이 가늘거나 이음새가 거칠면 저항↑ → 신호 지연·발열 |\n"
                "| **커패시터 (`1C`, `SN`)** | **물탱크** | 물(전하)이 가득 차면 `1`, 비면 `0`으로 기억하는 그릇 |\n"
                "| **트랜지스터 (`1T`, `ACT`)** | **수동 개폐 밸브** | 신호가 올 때만 물탱크 입구를 열어주는 스위치 |\n"
                "| **누설전류 (`I_off`, `GIDL`)** | **잠근 밸브 틈새 누수** | 밸브를 잠가도 미세하게 새는 물 → 빨리 새면 데이터 증발 |\n"
                "| **기생용량 (`C_BL`, `C_WL-BL`)** | **배관 속 쓸데없는 물 부피** | 배관이 머금는 불필요한 용량 → 클수록 물탱크 수위 신호가 묻힘 |\n\n"
                "#### 2️⃣ DRAM이 `읽고 · 쓰고 · 유지`하는 3단계\n"
                "- **쓰기 (Write)**: 밸브 손잡이(`BG`)를 돌리고, 수도관(`BL`)으로 물을 가득 넣으면(`1`) 또는 빼면(`0`) 물탱크(`SN`)에 저장됩니다.\n"
                "- **읽기 (Read)**: 수도관(`BL`)을 절반 수압(`VDD/2`)으로 맞춘 뒤 밸브(`BG`)를 열면, 물탱크 물이 퍼지며 수위가 아주 살짝 변합니다(`ΔV`). 끝단의 정밀 압력계(`Sense Amp`)가 이 미세 변화를 키워 `1`인지 `0`인지 읽습니다.\n"
                "- **재충전 (Refresh, `tREF`)**: 아무리 잘 잠가도 나노 밸브는 틈새로 물이 샙니다. 그래서 0.03~0.06초(`32~64ms`)마다 물탱크를 읽고 다시 채워줍니다. *(전원을 끄면 물이 다 빠져 지워지는 ‘휘발성 메모리’)*\n\n"
                "#### 3️⃣ 3D 뷰어 좌측(Cell) + 우측(Peri) 색깔별 부품 안내\n"
                "- **좌측 `CELL 영역` (6F² 데이터 저장 단지)** vs **우측 `PERI 영역` (센스앰프 · SWD · HKMG 제어회로)**: 상단 **`🏢 페리(Peri) 확대`** 버튼이나 좌측 **`페리(Peri)만`** 필터로 단독 관찰 가능!\n"
                "- **회색 바닥 (`SUB` + 페리 `N-Well / P-Well`)**: 셀과 페리가 함께 올라간 실리콘 기판 및 CMOS 우물\n"
                "- **좌측 파란 대각선 알약 (`Cell ACT`)** vs **우측 넓은 직사각형 (`Peri NMOS/PMOS ACT`)**: 6F² 셀 밸브 vs 고출력 센스앰프·드라이버 액티브\n"
                "- **좌측 땅속 노란 매립 바 (`BG · Word Line`)** vs **우측 지상 핑크-시안 타워 (`Peri HKMG Gate`)**: 셀은 누설 방어용 땅속 게이트, 페리는 `GBL` 단계에서 셀 비트라인과 동시 형성되는 초고속·저전력 지상 `HKMG(High-k Metal Gate)`!\n"
                "- **노란 배선 (`Step 6 M0 · 페리 S/D·센스앰프·SWD 배선`) + 연보라 (`SNLP`)**: 60층 커패시터 짓기 직전에 셀 비트라인을 페리 센스앰프에 꽂고 페리 S/D를 먼저 배선!\n"
                "- **초록 60층 타워 (`SN + ZAZ + 3단 Supporter + PL`)**: **좌측 셀 영역에만 솟아오름** (우측 페리 위에는 커패시터가 없어 큰 높이차 발생!)\n"
                "- **은색 깊은 기둥 (`Peri 깊은 MC`) + 주황 구리 배선 (`MLM: M1 내부배선 · M2+ 외부공급전원`)**: 낮은 페리 `M0`에서 옥상까지 길게 뽑아 올려 셀·페리를 통합 마무리!"
            )

    # ==========================================================================
    # TAB 2: DRAM Process Flow (쉬운 단계별 보기 + 참고자료)
    # ==========================================================================
    elif active_tab == "⚙️ DRAM Process Flow":
        flow_view = st.segmented_control(
            "보기 선택",
            options=["🐣 한 단계씩 보기", "📚 참고자료"],
            default="🐣 한 단계씩 보기",
            selection_mode="single",
            label_visibility="collapsed",
            width="stretch",
            key="semi_flow_view",
        ) or "🐣 한 단계씩 보기"

        if flow_view == "🐣 한 단계씩 보기":
            step_label = st.segmented_control(
                "공정 단계",
                options=EASY_NAV,
                default=EASY_NAV[0],
                selection_mode="single",
                label_visibility="collapsed",
                width="stretch",
                key="semi_easy_step",
            )
            easy_step = nav_to_step(step_label)
            if easy_step is None:
                st.markdown(render_easy_overview_html(), unsafe_allow_html=True)
                st.caption("위에서 단계를 하나씩 눌러 보세요. 같은 그림이 단계마다 조금씩 완성됩니다.")
            else:
                st.markdown(render_easy_step_html(easy_step), unsafe_allow_html=True)
                with st.expander("더 깊이 보기 · 용어, NIT/POLY, 불량", expanded=False):
                    st.markdown(render_easy_detail_html(easy_step), unsafe_allow_html=True)
                st.markdown(render_easy_sources_html(easy_step), unsafe_allow_html=True)
        else:
            ref_view = st.selectbox(
                "참고자료 선택",
                options=[
                    "용어 사전",
                    "SK하이닉스 용어와 일반 용어 비교",
                    "기초 · 셀, 페리, 6F²",
                    "셀과 페리 비교",
                    "전체 단면도",
                    "8단계 상세",
                    "17개 층 상세",
                    "NIT 막질 정리",
                    "불량과 대책",
                    "5개 기술담당",
                    "차세대 기술",
                    "공개 출처 모음",
                ],
                index=0,
                key="semi_flow_ref",
            )
            st.caption("세부 재료와 구조는 공개 특허와 일반 자료를 바탕으로 한 설명이며, 실제 양산 조건과 다를 수 있습니다.")
            if ref_view == "용어 사전":
                g_kw = st.text_input(
                    "용어 검색",
                    placeholder="🔍 약어 또는 설명 검색 (예: SAC, HARC, ZAZ, Row Hammer)",
                    label_visibility="collapsed",
                    key="semi_glossary_kw",
                )
                st.markdown(render_glossary_html(g_kw), unsafe_allow_html=True)
            elif ref_view == "SK하이닉스 용어와 일반 용어 비교":
                st.markdown(render_skhynix_term_compare_html(), unsafe_allow_html=True)
            elif ref_view == "기초 · 셀, 페리, 6F²":
                st.markdown(render_beginner_zero_base_guide_html(), unsafe_allow_html=True)
            elif ref_view == "셀과 페리 비교":
                st.markdown(render_cell_vs_peri_guide_html(), unsafe_allow_html=True)
            elif ref_view == "전체 단면도":
                st.markdown(render_newsroom_8step_overview_html(), unsafe_allow_html=True)
                st.markdown(render_full_dram_cutaway_html(), unsafe_allow_html=True)
            elif ref_view == "8단계 상세":
                fc1, fc2 = st.columns([2.5, 1.2], gap="small")
                with fc1:
                    phase_filter = st.radio(
                        "공정 구간 필터",
                        options=["전체", "🔥 NIT/POLY가 쓰이는 단계", "Front", "Middle", "End", "PKG"],
                        index=0,
                        horizontal=True,
                        label_visibility="collapsed",
                        key="semi_phase_filter",
                    )
                with fc2:
                    flow_kw = st.text_input(
                        "공정·불량 검색",
                        placeholder="🔍 키워드 검색 (예: ISO, BG, BLC, GBL, SNC, M0, SN, MLM, APC)",
                        label_visibility="collapsed",
                        key="semi_flow_kw",
                    ).strip().lower()

                filtered_steps = [
                    s for s in DRAM_PROCESS_STEPS
                    if (
                        phase_filter == "전체"
                        or (phase_filter == "🔥 NIT/POLY가 쓰이는 단계" and bool(s.get("furnace_roles")))
                        or s["phase"] == phase_filter
                    )
                    and (
                        not flow_kw
                        or flow_kw in s["code"].lower()
                        or flow_kw in s["title"].lower()
                        or flow_kw in s["materials"].lower()
                        or flow_kw in s["defects"].lower()
                        or flow_kw in s.get("furnace_note", "").lower()
                        or flow_kw in " ".join(s["sub_steps"]).lower()
                    )
                ]
                st.markdown(render_process_step_cards_html(filtered_steps), unsafe_allow_html=True)
            elif ref_view == "17개 층 상세":
                fl1, fl2 = st.columns([1.8, 1.4], gap="small", vertical_alignment="center")
                with fl1:
                    floor_filter = st.radio(
                        "층 필터",
                        options=["전체 17개 층 순서대로 보기", "🔥 NIT · POLY가 쓰이는 층만 보기"],
                        index=0,
                        horizontal=True,
                        label_visibility="collapsed",
                        key="semi_story_only_furnace_radio",
                    )
                with fl2:
                    floor_kw = st.text_input(
                        "층별 키워드 검색",
                        placeholder="🔍 층·약어 검색 (예: M0, 페리, GBL, 분리막, Bridge, Supporter)",
                        label_visibility="collapsed",
                        key="semi_floor_kw",
                    )
                only_f = "NIT" in floor_filter
                st.markdown(
                    render_layer_by_layer_story_html(only_furnace=only_f, keyword=floor_kw),
                    unsafe_allow_html=True,
                )
            elif ref_view == "NIT 막질 정리":
                st.markdown(render_nit_deep_dive_html(), unsafe_allow_html=True)
            elif ref_view == "불량과 대책":
                st.markdown(render_defect_matrix_html(), unsafe_allow_html=True)
            elif ref_view == "5개 기술담당":
                st.markdown(render_skhynix_5dept_master_html(), unsafe_allow_html=True)
            elif ref_view == "차세대 기술":
                st.markdown(render_nextgen_roadmap_html(), unsafe_allow_html=True)
            else:
                st.markdown(render_easy_sources_html(), unsafe_allow_html=True)

    # ==========================================================================
    # TAB 2.2: 전기 기초 (비전공자용)
    # ==========================================================================
    elif active_tab == "⚡ 전기 기초":
        elec_topic = st.segmented_control(
            "전기 기초 주제",
            options=ELEC_TOPICS,
            default=ELEC_TOPICS[0],
            selection_mode="single",
            label_visibility="collapsed",
            width="stretch",
            key="semi_elec_topic",
        ) or ELEC_TOPICS[0]
        if elec_topic == "6 VBB":
            vbb_mag = st.slider(
                "바닥 전압(VBB)을 0V에서 얼마나 낮출까요?",
                min_value=0.0,
                max_value=1.2,
                value=0.6,
                step=0.1,
                format="-%.1f V",
                key="semi_vbb_mag",
            )
            st.markdown(render_vbb_html(vbb_mag), unsafe_allow_html=True)
            st.markdown(render_vbb_why_html(), unsafe_allow_html=True)
        else:
            st.markdown(render_elec_topic_html(ELEC_TOPICS.index(elec_topic)), unsafe_allow_html=True)

    # ==========================================================================
    # TAB 2.5: Kokusai Electric (KE) QUIXACE-II / AdvancedAce Manual & PI Guide
    # ==========================================================================
    elif active_tab == "🔥 KE 퍼니스 · 공정개선":
        st.caption(
            "SK하이닉스 NIT / POLY 엔지니어 주력 장비인 **고쿠사이 일렉트릭(KE) `QUIXACE-II` / `AdvancedAce` (300mm Large-Batch 100~150매급)** "
            "하드웨어·레시피 운전 매뉴얼과 **현업 공정개선(PI · 산포 · 막질 · 파티클 · TPT) 10대 실무 아이템**입니다."
        )
        st.markdown(render_ke_kpi_strip_html(), unsafe_allow_html=True)
        st.markdown(render_ke_quixace_cutaway_html(), unsafe_allow_html=True)

        ke_view = st.radio(
            "KE 섹션 선택",
            options=["전체 보기", "📘 하드웨어 · 9단계 Recipe 매뉴얼", "🚀 공정개선 (PI) 10대 아이템"],
            index=0,
            horizontal=True,
            label_visibility="collapsed",
            key="ke_sec_view",
        )

        if ke_view in ("전체 보기", "📘 하드웨어 · 9단계 Recipe 매뉴얼"):
            st.markdown(render_ke_hardware_manual_html(), unsafe_allow_html=True)
            st.markdown(render_ke_recipe_sequence_html(), unsafe_allow_html=True)

        if ke_view in ("전체 보기", "🚀 공정개선 (PI) 10대 아이템"):
            st.markdown(
                '<div class="section-title" style="font-size:1.05rem; margin-top:10px;">🚀 NIT / POLY 공정개선 (PI) 10대 실무 아이템 — 산포 · 막질 · 파티클 · 생산성</div>',
                unsafe_allow_html=True,
            )
            p1, p2 = st.columns([2.6, 1.2], gap="small")
            with p1:
                pi_cat = st.radio(
                    "개선 분야 필터",
                    options=[
                        "전체",
                        "🎯 산포 개선 (W2W/WIW)",
                        "💎 막질·수율 (WER/Gap-fill/Stress)",
                        "🛡️ 파티클·PM 연장",
                        "⚡ 생산성 (QTAT/TPT)",
                    ],
                    index=0,
                    horizontal=True,
                    label_visibility="collapsed",
                    key="ke_pi_cat",
                )
            with p2:
                pi_kw = st.text_input(
                    "아이템 키워드 검색",
                    placeholder="🔍 검색 (예: WER, NH4Cl, ClF3, Injector, Seam, Rc)",
                    label_visibility="collapsed",
                    key="ke_pi_kw",
                )
            st.markdown(render_ke_pi_cards_html(category=pi_cat, keyword=pi_kw), unsafe_allow_html=True)

    # ==========================================================================
    # TAB 3: Live DRAMeXchange Spot Prices & Memory/WFE Peer Stocks
    # ==========================================================================
    elif active_tab == "💹 현물가 · 반도체 업황":
        sc1, sc2 = st.columns([3.8, 1.2], vertical_alignment="center")
        with sc1:
            st.caption("실시간 **DRAMeXchange** 공개 현물가(DDR5 · DDR4 · 모듈 · NAND 웨이퍼)와 글로벌 메모리·핵심 장비주 흐름을 한눈에 비교합니다.")
        with sc2:
            if st.button("🔄 현물가 갱신", width="stretch", key="semi_refresh_btn"):
                fetch_dramexchange_spot.clear()
                fetch_semi_ecosystem_stocks.clear()
                st.rerun()

        with st.spinner("DRAMeXchange 최신 현물가 및 반도체 장비주 데이터를 불러오는 중..."):
            spot = fetch_dramexchange_spot()
            stocks = fetch_semi_ecosystem_stocks()

        if spot.get("ok"):
            upd_txt = spot.get("last_update") or spot.get("dxi_date") or "-"
            st.caption(f"🟢 **DRAMeXchange LIVE** · 기준 시각: `{upd_txt}` (30분 캐시 · USD)")
            st.markdown(render_spot_kpi_cards_html(spot), unsafe_allow_html=True)

            # Main Flagship Stock-Style Price & Drawdown Charts
            hist = load_spot_price_history()
            st.caption(
                f"📈 **대표 메모리 현물가 주가형 차트** — `2025.08~2026.12.14`: TrendForce 공개 기준점 · "
                f"`2026.12.24~`: DRAMeXchange 매일 20:30 KST 자동 수집 LIVE (누적 `{max(len(hist), 1)}일` · 초록 점=실시간 LIVE, 수직 막대=당일 저가~고가 범위)"
            )
            t_ddr5, t_ddr4, t_nand, t_dxi = st.tabs([
                "💾 DDR5 16Gb (메인)",
                "⚡ DDR4 16Gb",
                "📦 NAND 512Gb TLC",
                "📊 DXI 지수",
            ])
            for tab_obj, pkey in (
                (t_ddr5, "ddr5_16gb"),
                (t_ddr4, "ddr4_16gb"),
                (t_nand, "nand_512gb_tlc"),
                (t_dxi, "dxi"),
            ):
                with tab_obj:
                    main_fig = build_main_spot_stock_chart(pkey, hist, live_spot=spot)
                    if main_fig is not None:
                        st.plotly_chart(main_fig, width="stretch", theme=None)
                    else:
                        st.info("차트 데이터를 일시적으로 불러오지 못했습니다.")

            with st.expander("📋 전 품목 당일 현물가 비교 차트 & 상세 수치표 (DRAM · 모듈 · NAND · GDDR)", expanded=False):
                cat_lbl = st.radio(
                    "현물가 차트 분류",
                    options=["DRAM 칩 현물가", "NAND 웨이퍼·칩", "DRAM 모듈·GDDR"],
                    index=0,
                    horizontal=True,
                    label_visibility="collapsed",
                    key="semi_spot_cat",
                )
                cat_key = "nand" if "NAND" in cat_lbl else "module" if "모듈" in cat_lbl else "dram"
                range_fig = build_spot_range_chart(spot, category=cat_key)
                if range_fig is not None:
                    st.plotly_chart(range_fig, width="stretch", theme=None)

                col_l, col_r = st.columns(2, gap="medium")
                with col_l:
                    st.markdown(
                        render_spot_table_html("💾 DRAM 칩 현물가 (Daily Spot)", spot.get("dram_spot", []), "DRAMeXchange Session Avg"),
                        unsafe_allow_html=True,
                    )
                    if spot.get("module_spot"):
                        st.markdown(
                            render_spot_table_html("🧩 DRAM 모듈 현물가 (UDIMM/RDIMM)", spot.get("module_spot", []), "Weekly Spot"),
                            unsafe_allow_html=True,
                        )
                with col_r:
                    st.markdown(
                        render_spot_table_html("📦 NAND 플래시 웨이퍼 현물가", spot.get("nand_wafer", []), "Weekly Spot"),
                        unsafe_allow_html=True,
                    )
                    if spot.get("gddr_spot"):
                        st.markdown(
                            render_spot_table_html("🎮 GDDR 그래픽 메모리 현물가", spot.get("gddr_spot", []), "Weekly Spot"),
                            unsafe_allow_html=True,
                        )
                    if spot.get("nand_chip"):
                        st.markdown(
                            render_spot_table_html("📀 SLC/MLC 낸드 칩 현물가", spot.get("nand_chip", []), "Daily Spot"),
                            unsafe_allow_html=True,
                        )
        else:
            st.warning("DRAMeXchange 공개 현물가 페이지를 일시적으로 불러오지 못했습니다. 아래 바로가기 링크로 확인하거나 잠시 후 다시 시도해 주세요.")

        st.markdown(
            """
            <div style="display:flex; gap:8px; flex-wrap:wrap; margin:4px 0 14px 0;">
              <a href="https://www.dramexchange.com/" target="_blank" rel="noopener noreferrer" style="display:inline-flex; align-items:center; gap:5px; padding:5px 12px; border-radius:8px; font-size:0.78rem; font-weight:700; color:#1e40af; background:rgba(30,64,175,0.08); border:1px solid rgba(30,64,175,0.22); text-decoration:none;">📊 DRAMeXchange 원문 ↗</a>
              <a href="https://www.trendforce.com/price/dram/dram_spot" target="_blank" rel="noopener noreferrer" style="display:inline-flex; align-items:center; gap:5px; padding:5px 12px; border-radius:8px; font-size:0.78rem; font-weight:700; color:#15803d; background:rgba(21,128,61,0.08); border:1px solid rgba(21,128,61,0.22); text-decoration:none;">📈 TrendForce 현물·고정가 ↗</a>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(render_semi_stocks_table_html(stocks.get("rows", [])), unsafe_allow_html=True)
        rel_fig = build_semi_relative_chart(stocks)
        if rel_fig is not None:
            st.plotly_chart(rel_fig, width="stretch", theme=None)

    # ==========================================================================
    # TAB 4: Latest Semiconductor Tech Trends & Live News Feed
    # ==========================================================================
    elif active_tab == "📰 최신 반도체 동향":
        st.markdown(render_tech_trend_cards_html(), unsafe_allow_html=True)

        nc1, nc2, nc3 = st.columns([2.2, 1.5, 0.9], vertical_alignment="center")
        with nc1:
            news_cat = st.radio(
                "뉴스 카테고리",
                options=["전체", "💾 DRAM·HBM", "🔬 미세공정·패키징", "🌐 글로벌·AI 칩"],
                index=0,
                horizontal=True,
                label_visibility="collapsed",
                key="semi_news_cat",
            )
        with nc2:
            news_kw = st.text_input(
                "뉴스 검색",
                placeholder="🔍 키워드 검색 (예: HBM4, 하이브리드, 1c, TSMC)",
                label_visibility="collapsed",
                key="semi_news_kw",
            ).strip().lower()
        with nc3:
            if st.button("🔄 뉴스 갱신", width="stretch", key="semi_news_refresh"):
                fetch_semi_trend_news.clear()
                st.rerun()

        with st.spinner("최신 반도체 · DRAM · HBM 뉴스를 불러오는 중..."):
            all_news = fetch_semi_trend_news()

        filtered_news = [
            a for a in all_news
            if (news_cat == "전체" or a["category"] == news_cat)
            and (
                not news_kw
                or news_kw in a["title"].lower()
                or news_kw in a["publisher"].lower()
            )
        ]
        st.caption(f"🟢 **Google News RSS LIVE** (30분 캐시) · 총 **{len(filtered_news)}건** 표시")
        st.markdown(render_semi_news_cards_html(filtered_news), unsafe_allow_html=True)

    st.caption(
        "데이터 출처: DRAMeXchange (공개 현물가) · Yahoo Finance (메모리·파운드리·장비주) | "
        "3D DRAM 모델은 학습·복습용 표준 6F² BCAT 구조 개념 모델입니다."
    )
