"""US Market Stock Agent — Sleek Streamlit + HTML/CSS Real-time Dashboard."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import importlib
import os
import pandas as pd
import requests
import streamlit as st
import streamlit.components.v1 as components
from streamlit_autorefresh import st_autorefresh

import indicators
if getattr(indicators, "IND_REV", "") != "m3_slim_ind_v2":
    importlib.reload(indicators)
import agent_analyzer
if getattr(agent_analyzer, "AGENT_REV", "") != "m3_slim_v2":
    importlib.reload(agent_analyzer)
from agent_analyzer import (
    ask_gemini_agent,
    compute_market_buy_index,
    generate_agent_briefing,
)
import backtest_view
if getattr(backtest_view, "BACKTEST_REV", "") != "m3_slim_bt_v3_light":
    importlib.reload(backtest_view)
from backtest_view import (
    BACKTEST_MODES,
    build_backtest_signal_chart,
    render_backtest_tables_html,
    render_century_highlight_strip,
    run_buy_index_backtest,
)
import crash_history
if getattr(crash_history, "CRASH_REV", "") != "crash_days_v6":
    importlib.reload(crash_history)
from crash_history import (
    CRASH_EVENTS,
    build_crash_drawdown_chart,
    build_recovery_duration_chart,
    render_crash_history_table,
    render_history_summary_cards,
)
import data_fetcher
if getattr(data_fetcher, "FETCHER_REV", "") != "m3_slim_v5_treasury":
    importlib.reload(data_fetcher)
from data_fetcher import fetch_treasury_chart_data, load_all_market_data
import dca_calculator
if getattr(dca_calculator, "DCA_REV", "") != "m3_slim_dca_v3":
    importlib.reload(dca_calculator)
from dca_calculator import (
    STRATEGIES,
    build_dca_chart,
    build_dca_plan,
    compute_weights,
    render_dca_summary_cards,
    render_dca_table_html,
    render_ladder_70_30_card,
    render_m2_multiplier_card,
)
from macro_dashboard import (
    MACRO_CATALOG,
    build_macro_trend_chart,
    load_macro_dashboard_data,
    render_macro_category_grid,
    render_macro_regime_banner,
)
import market_leaders
if getattr(market_leaders, "LEADERS_REV", "") != "r5_theme_barometer_qqq_spy":
    importlib.reload(market_leaders)
from market_leaders import (
    render_sector_leaders_html,
    render_theme_barometer_html,
    scan_wall_street_leaders,
)
import leader_timing
if getattr(leader_timing, "TIMING_REV", "") != "t1_since_and_timing":
    importlib.reload(leader_timing)
import monopoly_screener
if getattr(monopoly_screener, "MODULE_REV", "") != "r18_shared_table":
    importlib.reload(monopoly_screener)
from monopoly_screener import (
    SCREENER_SCHEMA_V,
    analyze_custom_ticker_cached,
    build_stock_candle_oscillator_chart,
    build_stock_revenue_10y_chart,
    fetch_us_marketcap_top50,
    format_mcap_usd,
    recompute_valuation_at_rate,
    render_monopoly_summary_cards,
    render_monopoly_table_html,
    render_stock_deep_dive_html,
    scan_monopoly_universe,
)
import year_review
if getattr(year_review, "REVIEW_REV", "") != "y4_fixed_px":
    importlib.reload(year_review)
import reversal_radar
if getattr(reversal_radar, "RADAR_REV", "") != "r4_dxy_ma20":
    importlib.reload(reversal_radar)
from reversal_radar import (
    build_reversal_radar_charts,
    load_reversal_radar_data,
    render_reversal_radar_html,
)
import policy_rates
if getattr(policy_rates, "POLICY_REV", "") != "r8_nyfed_quarterly":
    importlib.reload(policy_rates)
from policy_rates import (
    build_fomc_dotplot_chart,
    build_us_kr_rate_trend_chart,
    load_policy_rates_and_dotplot,
    render_policy_rates_summary_html,
)
import leverage_strategy
if getattr(leverage_strategy, "STRATEGY_REV", "") != "s8_weekly_8to2":
    importlib.reload(leverage_strategy)
from leverage_strategy import render_leverage_strategy_page
import daily_page
if getattr(daily_page, "DAILY_REV", "") != "d4_moatown_preview":
    importlib.reload(daily_page)
import swr_cache
if getattr(swr_cache, "SWR_REV", "") != "swr_v2":
    importlib.reload(swr_cache)
import moat_fund
if getattr(moat_fund, "FUND_REV", "") != "f1_moat_holdings":
    importlib.reload(moat_fund)
import research_news
if getattr(research_news, "RESEARCH_REV", "") != "r1_truefriend_pdf_v1":
    importlib.reload(research_news)
from research_news import render_research_news_page
import ui_components
import theme

if getattr(theme, "THEME_REV", "") != "th1_daily_everywhere":
    importlib.reload(theme)
if getattr(ui_components, "UI_REV", "") != "m3_slim_ui_v11":
    importlib.reload(ui_components)
from ui_components import (
    CUSTOM_CSS,
    build_fear_greed_history_chart,
    build_nasdaq_chart,
    build_sp500_drawdown_chart,
    build_treasury_chart,
    render_agent_briefing_html,
    render_drawdown_comparison_html,
    render_fear_greed_card,
    render_hero_html,
    render_index_kpi_card,
    render_market_buy_index_card,
    render_oscillator_card,
    render_top_brand_bar,
)

st.set_page_config(
    page_title="US Stock & Seoul Real Estate Agent",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
st.markdown(theme.THEME_CSS, unsafe_allow_html=True)


# ---------------- Persistent Visitor Counter (Abacus API + Session Dedup + Memory Fallback) ----------------
@st.cache_resource
def _get_fallback_visitor_store() -> dict:
    return {"total": 0, "days": {}, "api_total": None, "api_days": {}}


@st.cache_resource
def _visitor_pool() -> ThreadPoolExecutor:
    return ThreadPoolExecutor(max_workers=2, thread_name_prefix="visitor-hit")


def _abacus_call(action: str, key: str) -> int | None:
    try:
        r = requests.get(
            f"https://abacus.jasoncameron.dev/{action}/seokhwan-stock-agent/{key}",
            timeout=8,
            headers={"User-Agent": "StockAgent/1.0"},
        )
        if r.status_code == 200:
            val = r.json().get("value")
            if isinstance(val, int) and val >= 0:
                return val
    except Exception:
        pass
    return None


def _hit_visitor_api(store: dict, today_key: str) -> None:
    """Background: record the visit on the shared counter (the API often takes 2~5s) without blocking the page."""
    day_val = _abacus_call("hit", f"day-{today_key}")
    total_val = _abacus_call("hit", "total")
    if day_val is not None:
        store.setdefault("api_days", {})[today_key] = day_val
    if total_val is not None:
        store["api_total"] = total_val


def _track_and_get_visitors() -> tuple[int, int]:
    """Count unique browser session once per KST day and return (today_visitors, total_visitors)."""
    today_key = datetime.now(timezone(timedelta(hours=9))).strftime("%Y%m%d")
    store = _get_fallback_visitor_store()

    if st.session_state.get("visitor_counted_day") != today_key:
        store["total"] += 1
        store["days"][today_key] = store["days"].get(today_key, 0) + 1
        _visitor_pool().submit(_hit_visitor_api, store, today_key)
        st.session_state["visitor_counted_day"] = today_key

    api_today = store.get("api_days", {}).get(today_key)
    api_total = store.get("api_total")
    today_cnt = api_today if api_today is not None else store["days"].get(today_key, 1)
    total_cnt = api_total if api_total is not None else max(store["total"], 1)
    return today_cnt, total_cnt


today_visitors, total_visitors = _track_and_get_visitors()

# ---------------- Top Brand Bar + Top-Right Domain Switcher (주식 ⇄ 부동산 ⇄ 반도체) ----------------
if "app_domain" not in st.session_state:
    qp_mode = str(st.query_params.get("mode", "stock")).lower()
    if qp_mode in ("realestate", "re", "seoul"):
        st.session_state["app_domain"] = "realestate"
    elif qp_mode in ("semi", "dram", "semiconductor"):
        st.session_state["app_domain"] = "semi"
    else:
        st.session_state["app_domain"] = "stock"

cur_domain = st.session_state["app_domain"]
is_re_mode = cur_domain == "realestate"
is_semi_mode = cur_domain == "semi"
brand_title = (
    "SEOUL REAL ESTATE AGENT"
    if is_re_mode
    else "DRAM & SEMICONDUCTOR LAB"
    if is_semi_mode
    else "US STOCK AGENT"
)

tb_left, tb_right = st.columns([3.8, 2.2], vertical_alignment="center")
with tb_left:
    st.markdown(
        f'<div style="display:flex; align-items:center; gap:8px; padding:2px 4px; flex-wrap:wrap;">'
        f'<span style="font-size:0.8rem; font-weight:800; letter-spacing:0.1em; text-transform:uppercase; color:#57534e;">{brand_title}</span>'
        f'<span style="font-size:0.75rem; font-weight:600; color:#57534e; background:rgba(28,25,23,0.06); padding:3px 11px; border-radius:999px;">제작자 : <b style="color:#1c1917;">seokhwan</b></span>'
        f'<span style="font-size:0.74rem; font-weight:600; color:#57534e; background:rgba(28,25,23,0.05); border:1px solid rgba(28,25,23,0.08); padding:3px 11px; border-radius:999px; font-variant-numeric:tabular-nums;">👀 오늘 <b style="color:#1c1917;">{today_visitors:,}</b> · 누적 <b style="color:#1c1917;">{total_visitors:,}</b></span>'
        f'</div>',
        unsafe_allow_html=True,
    )
with tb_right:
    sw1, sw2, sw3 = st.columns(3, gap="small")
    with sw1:
        if st.button("📈 주식", type="primary" if cur_domain == "stock" else "secondary", width="stretch", key="top_sw_stock"):
            st.session_state["app_domain"] = "stock"
            st.query_params["mode"] = "stock"
            st.rerun()
    with sw2:
        if st.button("🏛️ 부동산", type="primary" if is_re_mode else "secondary", width="stretch", key="top_sw_re"):
            st.session_state["app_domain"] = "realestate"
            st.query_params["mode"] = "realestate"
            st.rerun()
    with sw3:
        if st.button("💾 반도체", type="primary" if is_semi_mode else "secondary", width="stretch", key="top_sw_semi"):
            st.session_state["app_domain"] = "semi"
            st.query_params["mode"] = "semi"
            st.rerun()

# DAILY에서 카드 제목을 눌러 왔을 때만: 아래쪽에서 눌렀어도 새 화면은 맨 위부터 보여 준다
if "scroll_top" in st.session_state:
    components.html(
        f"""<script>/* {st.session_state.pop("scroll_top")} */
        const top0 = () => window.parent.document.querySelectorAll('[data-testid="stMain"], section.main').forEach(e => e.scrollTo(0, 0));
        top0(); [150, 500, 1200].forEach(t => setTimeout(top0, t));</script>""",
        height=0,
    )

if is_re_mode:
    from realestate.re_app import render_seoul_realestate_app

    render_seoul_realestate_app()
    st.stop()

if is_semi_mode:
    import semiconductor.semi_app as _semi_app_mod

    if getattr(_semi_app_mod, "SEMI_APP_REV", "") != "s23_original_flow_plus_notes":
        importlib.reload(_semi_app_mod)
    _semi_app_mod.render_semiconductor_app()
    st.stop()

# ---------------- Sidebar Controls ----------------
with st.sidebar:
    st.markdown("### ⚙️ 설정")

    nasdaq_choice = st.radio(
        "나스닥 기준 지수",
        options=["NASDAQ 종합 (^IXIC)", "NASDAQ 100 (^NDX)"],
        index=0,
    )
    nasdaq_symbol = "^IXIC" if "^IXIC" in nasdaq_choice else "^NDX"

    period_map = {
        "3개월": 63,
        "6개월": 126,
        "1년": 252,
        "2년": 504,
        "5년 (전체)": 0,
    }
    period_label = st.select_slider(
        "차트 조회 기간",
        options=list(period_map.keys()),
        value="1년",
    )
    lookback_days = period_map[period_label]

    refresh_map = {
        "끄기 (수동)": 0,
        "1분마다 자동 갱신": 60_000,
        "5분마다 자동 갱신": 300_000,
    }
    refresh_choice = st.selectbox(
        "자동 새로고침 (DAILY · 시장현황 화면에서만)",
        options=list(refresh_map.keys()),
        index=2,
    )
    refresh_ms = refresh_map[refresh_choice]

    if st.button("🔄 지금 새로고침", width="stretch"):
        st.cache_data.clear()
        swr_cache.clear()
        st.rerun()

    st.divider()
    st.markdown("### 🤖 AI 질의응답 (선택)")
    st.caption(
        "기본 정량 브리핑은 API 키 없이 동작합니다. "
        "추가 자연어 질문을 원하시면 Google AI Studio 무료 Gemini API 키를 입력하세요."
    )
    gemini_key = st.text_input("Gemini API Key", type="password", placeholder="AIza...")
    effective_gemini_key = gemini_key.strip()
    if not effective_gemini_key:
        try:
            effective_gemini_key = str(st.secrets.get("GEMINI_API_KEY", "") or "").strip()
        except Exception:
            effective_gemini_key = ""
    if not effective_gemini_key:
        effective_gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()

    st.divider()
    st.caption("데이터 출처: Yahoo Finance · CNN Fear & Greed · 한국투자증권·연합인포맥스 리서치")

# ---------------- Load Real-Time Data ----------------
with st.spinner("실시간 미국 증시 데이터를 불러오는 중..."):
    try:
        # Instant after the first load: a background loop keeps it ~1 minute fresh while anyone is using the app.
        data = swr_cache.get(load_all_market_data, ttl=60, keep_warm=660, max_stale=600, nasdaq_symbol=nasdaq_symbol)
    except Exception as exc:
        st.error(f"실시간 데이터를 불러오는 중 오류가 발생했습니다: {exc}")
        st.stop()

sp500 = data["sp500"]
nasdaq = data["nasdaq"]
fg = data["fear_greed"]
vix = data["vix"]
market_buy_idx = compute_market_buy_index(data)
briefing = generate_agent_briefing(data, buy_idx=market_buy_idx)


def _show_freshness(fn, **kw) -> None:
    """When an older scan is shown instantly while a fresh one loads in the background, say so (no spinner wait)."""
    age_s, busy = swr_cache.age(fn, **kw)
    if age_s is not None and (busy or age_s > 600):
        mins = age_s / 60.0
        when = f"{max(1, round(mins))}분" if mins < 90 else f"{round(mins / 60)}시간"
        msg = f"🕒 {when} 전 결과를 바로 보여드려요"
        st.caption(msg + (" · 최신 데이터로 백그라운드 갱신 중 (다음 클릭 때 반영)" if busy else ""))


def _warm_slow_pages() -> None:
    """Fill the slow page loaders in the background, one at a time (gentle on Yahoo), before anyone opens them."""
    jobs = (
        (leader_timing.scan_leader_timing, (), {"rev": leader_timing.TIMING_REV}, 21600),
        (scan_monopoly_universe, (), {"schema_v": SCREENER_SCHEMA_V}, 1800),
        (scan_wall_street_leaders, (), {"rev": "r5_theme_barometer_qqq_spy"}, 1800),
        (fetch_us_marketcap_top50, (), {"mcap_v": "v2_dynamic"}, 1800),
        (load_macro_dashboard_data, (), {}, 180),
        (run_buy_index_backtest, ("nq_55y",), {}, 3600),
        (moat_fund.scan_moat_fund, (), {"rev": moat_fund.FUND_REV}, moat_fund.SCAN_TTL),
    )
    for fn, args, kw, ttl in jobs:
        try:
            swr_cache.get(fn, *args, ttl=ttl, wait_refresh=True, **kw)
        except Exception:
            pass
    try:  # the 내 전략 tab calls these st.cache_data loaders directly; calling them here fills those caches
        leverage_strategy.load_strategy_prices("actual")
        leverage_strategy.load_score_history()
    except Exception:
        pass


swr_cache.warm("slow_pages", _warm_slow_pages, every=1500)

kst_now = datetime.now(timezone(timedelta(hours=9))).strftime("%Y-%m-%d %H:%M:%S KST")

# ---------------- Lazy Navigation ----------------
nav_options = ["☀️ DAILY", "📊 시장현황", "📰 시황뉴스", "👑 주식발굴", "🌍 거시지표", "📜 폭락사건", "🧮 분할매수", "⚖️ 내 전략"]
if "nav_page" not in st.session_state:
    st.session_state["nav_page"] = "☀️ DAILY"
active_page = st.segmented_control(
    "메뉴",
    options=nav_options,
    key="nav_page",
    selection_mode="single",
    label_visibility="collapsed",
    width="stretch",
)
if not active_page:
    active_page = "☀️ DAILY"


def _go_daily(target: str) -> None:
    """DAILY 카드 제목을 누르면 관련 탭을 연다(새로고침 없음)."""
    _label, domain, state = daily_page.TARGETS[target]
    for k, v in state.items():
        st.session_state[k] = v
    if domain != st.session_state.get("app_domain"):
        st.session_state["app_domain"] = domain
        st.query_params["mode"] = domain
    st.session_state["scroll_top"] = st.session_state.get("scroll_seq", 0) + 1
    st.session_state["scroll_seq"] = st.session_state["scroll_top"]


# Auto-refresh only where live prices matter; other pages are static analyses and rerendering them every minute is pure load.
if refresh_ms > 0 and active_page in ("☀️ DAILY", "📊 시장현황"):
    st_autorefresh(interval=refresh_ms, key="market_autorefresh")

if active_page == "☀️ DAILY":
    try:
        daily_quotes = swr_cache.get(daily_page.scan_daily, ttl=300, max_stale=1800, rev=daily_page.DAILY_REV)
        # 주도 테마 계산은 오래 걸려서 이미 계산된 것이 있을 때만 쓴다(없으면 뒤에서 준비)
        timing_ready, _busy = swr_cache.age(leader_timing.scan_leader_timing, rev=leader_timing.TIMING_REV)
        daily_timing = (
            swr_cache.get(leader_timing.scan_leader_timing, ttl=21600, rev=leader_timing.TIMING_REV) if timing_ready is not None else None
        )
        daily_page.render_daily_page(daily_quotes, market_buy_idx, data, daily_timing, datetime.now(timezone.utc), _go_daily)
    except Exception:
        st.info("DAILY에 필요한 시세를 지금 받지 못했습니다. 잠시 뒤 다시 열어 주세요. 다른 메뉴는 그대로 쓸 수 있습니다.")

elif active_page == "📊 시장현황":
    # ---------------- 1. Hero Header + Market Buy Recommendation Index ----------------
    st.markdown(render_hero_html(kst_now, vix.get("price"), vix.get("change_pct", 0.0)), unsafe_allow_html=True)
    st.markdown(render_market_buy_index_card(market_buy_idx), unsafe_allow_html=True)

    # ---------------- 2. Core 3-Column Overview (S&P 500 · NASDAQ · Fear & Greed) ----------------
    col1, col2, col3 = st.columns([1, 1, 1], gap="medium")
    with col1:
        st.markdown(render_index_kpi_card(sp500), unsafe_allow_html=True)
    with col2:
        st.markdown(render_index_kpi_card(nasdaq), unsafe_allow_html=True)
    with col3:
        st.markdown(render_fear_greed_card(fg), unsafe_allow_html=True)

    # ---------------- 3. NASDAQ RSI & MFI Spotlight ----------------
    st.markdown('<div class="section-title">⚡ 나스닥 모멘텀 및 자금흐름</div>', unsafe_allow_html=True)
    osc_c1, osc_c2 = st.columns(2, gap="medium")
    with osc_c1:
        st.markdown(
            render_oscillator_card("RSI", nasdaq.get("rsi"), nasdaq.get("rsi_delta", 0.0), nasdaq["name"]),
            unsafe_allow_html=True,
        )
    with osc_c2:
        st.markdown(
            render_oscillator_card("MFI", nasdaq.get("mfi"), nasdaq.get("mfi_delta", 0.0), nasdaq["name"]),
            unsafe_allow_html=True,
        )

    # ---------------- 4. Drawdown From High Comparison ----------------
    st.markdown('<div class="section-title">📉 고점 대비 낙폭 비교</div>', unsafe_allow_html=True)
    st.markdown(
        render_drawdown_comparison_html([data["sp500"], data["nasdaq_comp"], data["nasdaq_100"]]),
        unsafe_allow_html=True,
    )

    # ---------------- 5. Market Briefing ----------------
    st.markdown('<div class="section-title">🤖 시장 종합 진단</div>', unsafe_allow_html=True)
    st.markdown(render_agent_briefing_html(briefing), unsafe_allow_html=True)

    # Optional Gemini interactive Q&A
    with st.expander("💬 현재 시장 지표에 대해 질문하기 (Gemini API 연결 시)", expanded=False):
        user_q = st.text_input(
            "질문 입력",
            placeholder="예: 지금 나스닥 RSI와 공포지수 기준으로 분할 매수 시작해도 될까?",
        )
        if st.button("질문하기", type="primary"):
            if not effective_gemini_key:
                st.info("왼쪽 사이드바에서 무료 Gemini API Key를 입력하면 실시간 데이터 기반으로 답변합니다.")
            elif not user_q.strip():
                st.warning("질문 내용을 입력해 주세요.")
            else:
                with st.spinner("실시간 지표 기반으로 분석 중..."):
                    try:
                        answer = ask_gemini_agent(effective_gemini_key, user_q, data, briefing)
                        st.markdown(answer)
                    except Exception as exc:
                        st.error(f"AI 응답 오류: {exc}")

    # ---------------- 5.5 Wall Street 30-Year Veteran Reversal Radar ----------------
    st.markdown('<div class="section-title">🧭 월가 바닥 · 반등 감지기</div>', unsafe_allow_html=True)
    st.caption(
        "가짜 반등인지 진짜 바닥 반등인지 가려주는 6가지 핵심 지표 · "
        "단기 공포 · 채권 큰손 · 업종 건강도 · 1년 최저가 종목 · 하락 베팅 · 달러/금리"
    )
    try:
        radar_data = swr_cache.get(load_reversal_radar_data, ttl=900, max_stale=3600, radar_v="r4_dxy_ma20")
        st.markdown(render_reversal_radar_html(radar_data), unsafe_allow_html=True)
        with st.expander("📖 초보자용 쉬운 해설 보기 (각 지표가 무슨 뜻인가요?)", expanded=False):
            st.markdown(
                "- **1단계(충분히 떨어졌나?) + 2단계(진짜 반등 시작됐나?)**: 둘 다 2개 이상 켜지면 가짜 반등일 확률이 낮아져 **2~3회 분할 매수**하기 가장 좋은 구간입니다.\n"
                "- **① 단기 공포 역전**: 당장 내일이 3개월 뒤보다 무서워지면 `1.0` 위로 치솟고, **다시 `1.0` 아래로 내려오면** 공포 고비를 넘긴 반등 신호입니다.\n"
                "- **② 채권 큰손 심리**: 채권 큰손들이 안심하면 위험한 회사채를 다시 사면서 이 선이 **20일선 위로 올라옵니다**.\n"
                "- **③ 전체 업종 건강도**: 미국 11개 산업 중 **3개 이하만 살아남으면 바닥권**, 전 종목이 골고루 오르면 건강한 반등입니다.\n"
                "- **④ 1년 최저가 종목 비율**: 폭락장엔 `-4%` 아래로 떨어졌다가, **최저가 찍는 주식이 줄며 숫자가 올라오면** 바닥을 다지는 신호입니다.\n"
                "- **⑤ 하락 베팅 비율 (풋 ÷ 콜)**: `0.90` 이상이면 다들 하락에 베팅해 더 팔 사람이 적은 바닥권, `0.62` 이하면 단기 과열입니다.\n"
                "- **⑥ 달러 · 미국 10년 금리**: 미국 주식을 누르는 두 개의 천장입니다. **둘 다 20일선 아래로 꺾이면** 기술주에 큰 호재입니다."
            )
        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        st.plotly_chart(build_reversal_radar_charts(radar_data), width="stretch", theme=None)
    except Exception as exc:
        st.warning(f"월가 바닥·반등 감지기 로딩 중 일시 오류: {exc}")

    # ---------------- 5.8 US & Korea Policy Rate Trend + FOMC Dot Plot ----------------
    st.markdown('<div class="section-title">🏦 한·미 기준금리 추이 &amp; 분기별 금리 전망 (선물 · 점도표)</div>', unsafe_allow_html=True)
    st.caption(
        "연준 공식 점도표(SEP)는 위원들의 점이 각 해 연말(Q4)에만 찍힙니다. 3개월 간격으로 보이도록 "
        "분기 사이는 현재 금리 → 연말 중앙값을 직선으로 이은 보간값(주황 점선)으로, 시장 예상은 CME 연방기금·SOFR 선물(청록 실선)로 보여드립니다."
    )
    try:
        policy_data = swr_cache.get(load_policy_rates_and_dotplot, ttl=3600, max_stale=43200, policy_v="r8_nyfed_quarterly")
        st.markdown(render_policy_rates_summary_html(policy_data), unsafe_allow_html=True)
        pr_c1, pr_c2 = st.columns([1.22, 1.0], gap="medium")
        with pr_c1:
            rate_span = st.radio(
                "금리 추이 조회 구간",
                options=["최근 5년", "최근 8년 (2018~)", "2008~현재 (전체)"],
                index=1,
                horizontal=True,
                label_visibility="collapsed",
            )
            st.plotly_chart(
                build_us_kr_rate_trend_chart(policy_data, span_label=rate_span),
                width="stretch",
                theme=None,
            )
        with pr_c2:
            dot_span = st.radio(
                "점도표 전망 기간",
                options=["1년 (5분기)", "2년 (9분기)", "3년 (13분기)", "4년 (장기포함)"],
                index=1,
                horizontal=True,
                label_visibility="collapsed",
            )
            dot_years = 1 if "1년" in dot_span else (2 if "2년" in dot_span else (3 if "3년" in dot_span else 4))
            dot_fig = build_fomc_dotplot_chart(policy_data, max_years=dot_years)
            if dot_fig is not None:
                st.plotly_chart(dot_fig, width="stretch", theme=None)
            else:
                st.info("연준 FOMC 점도표 데이터를 일시적으로 불러오지 못했습니다.")
    except Exception as exc:
        st.warning(f"기준금리 · 점도표 로딩 중 일시 오류: {exc}")

    # ---------------- 6. Detailed Interactive Charts ----------------
    st.markdown('<div class="section-title">📈 상세 차트</div>', unsafe_allow_html=True)
    tab_nq, tab_sp, tab_tr, tab_fg = st.tabs([
        f"🚀 {nasdaq['name']}",
        "🏛️ S&P 500",
        "🏦 미국 국채",
        "😱 공포·탐욕",
    ])

    with tab_nq:
        nq_ctrl1, nq_ctrl2 = st.columns([1.4, 2.6])
        with nq_ctrl1:
            nq_chart_style = st.radio(
                "나스닥 차트 스타일",
                options=["캔들 차트", "라인 차트"],
                index=0,
                horizontal=True,
                label_visibility="collapsed",
            )
        with nq_ctrl2:
            st.caption("💡 보라 원은 개별 주식 담을 때(70~84점), 초록 원은 강력 매수(85점↑) 타점입니다. 우측 축에서 현재가·RSI·MFI를 확인하고 드래그로 확대할 수 있습니다.")
        st.plotly_chart(
            build_nasdaq_chart(nasdaq, lookback_days=lookback_days, chart_style=nq_chart_style),
            width="stretch",
            theme=None,
        )

    with tab_sp:
        sp_ctrl1, sp_ctrl2 = st.columns([1.4, 2.6])
        with sp_ctrl1:
            sp_chart_style = st.radio(
                "S&P 500 차트 스타일",
                options=["캔들 차트", "라인 차트"],
                index=0,
                horizontal=True,
                label_visibility="collapsed",
            )
        with sp_ctrl2:
            st.caption("💡 보라 원은 개별 주식 담을 때(70~84점), 초록 원은 강력 매수(85점↑) 타점이며, 하단에서 고점 대비 -10%/-20% 낙폭 추이를 확인합니다.")
        st.plotly_chart(
            build_sp500_drawdown_chart(sp500, lookback_days=lookback_days, chart_style=sp_chart_style),
            width="stretch",
            theme=None,
        )

    with tab_tr:
        tr_ctrl1, tr_ctrl2 = st.columns([1.8, 2.2])
        with tr_ctrl1:
            tr_mode_lbl = st.radio(
                "미국 국채 차트 모드",
                options=["미국 10년물 금리 (^TNX · 월가 메인)", "20년+ 국채 ETF (TLT · 가격)"],
                index=0,
                horizontal=True,
                label_visibility="collapsed",
            )
        with tr_ctrl2:
            st.caption("💡 월가 핵심 벤치마크는 **10년물 금리(^TNX)**이며, 금리 베팅(채권 가격)은 **20년+ TLT**로 봅니다. 범례 클릭으로 30년물도 켤 수 있습니다.")
        tr_data = fetch_treasury_chart_data(period="10y")
        tr_mode = "10Y" if "10년물" in tr_mode_lbl else "TLT"
        tr_fig = build_treasury_chart(tr_data, lookback_days=lookback_days, mode=tr_mode)
        if tr_fig is not None:
            st.plotly_chart(tr_fig, width="stretch", theme=None)
        else:
            st.info("미국 국채 데이터를 일시적으로 불러오지 못했습니다.")

    with tab_fg:
        fg_fig = build_fear_greed_history_chart(fg)
        if fg_fig is not None:
            st.plotly_chart(fg_fig, width="stretch", theme=None)
        else:
            st.info("공포·탐욕 히스토리 데이터를 일시적으로 불러오지 못했습니다.")

elif active_page == "🧮 분할매수":
    st.markdown(
        '<div class="section-title" style="margin-top:8px;">🧮 고점 대비 분할 매수 계산기</div>',
        unsafe_allow_html=True,
    )
    st.caption(
        "평소 월 정기 적립금(1배)은 깎지 않고 그대로 유지하면서 70점↑·85점↑ 바닥 경보 때 여윳돈을 얼마나 추가 투입할지 안내하고, 고점 대비 -5% 하락 구간별 분할 매수 금액과 예상 평단가도 함께 계산합니다."
    )

    # Control Row 0: Score-Based Monthly Buy Amount Guide
    m_c1, m_c2 = st.columns([0.8, 1.4], gap="medium")
    with m_c1:
        currency_label = st.radio("통화", options=["원화 (₩)", "달러 ($)"], horizontal=True)
        currency = "KRW" if "원화" in currency_label else "USD"
    with m_c2:
        if currency == "KRW":
            monthly_man = st.number_input(
                "평소 매달 투자하는 금액 (만원 단위 · 1배 기준)",
                min_value=5,
                max_value=500_000,
                value=100,
                step=10,
                help="예: 100만원 입력 → 평소(0~69점)엔 깎지 않고 100만원 그대로 적립, 70점↑ 여윳돈 보태 200만원, 85점↑ 여윳돈 집중 300만원",
            )
            monthly_base = float(monthly_man) * 10_000.0
        else:
            monthly_base = float(
                st.number_input(
                    "평소 매달 투자하는 금액 (USD $ · 1배 기준)",
                    min_value=50,
                    max_value=1_000_000,
                    value=1_000,
                    step=100,
                )
            )
    st.markdown(render_m2_multiplier_card(market_buy_idx, monthly_base, currency), unsafe_allow_html=True)

    # Control Row 1: Benchmark, Seed Money
    c_asset, c_seed = st.columns([1.3, 1.4], gap="medium")
    with c_asset:
        dca_target = st.selectbox(
            "기준 지수 / 종목",
            options=[
                "NASDAQ 종합 (^IXIC) · 실시간",
                "NASDAQ 100 (^NDX) · 실시간",
                "S&P 500 (^GSPC) · 실시간",
                "직접 입력 (QQQ / 개별 종목)",
            ],
            index=0,
        )

    with c_seed:
        if currency == "KRW":
            seed_man = st.number_input(
                "보유 시드머니 (만원 단위)",
                min_value=10,
                max_value=1_000_000,
                value=1_000,
                step=100,
                help="예: 1,000 입력 시 1,000만원 (₩10,000,000)",
            )
            seed_amount = float(seed_man) * 10_000.0
        else:
            seed_amount = float(
                st.number_input(
                    "보유 시드머니 (USD $)",
                    min_value=100,
                    max_value=10_000_000,
                    value=10_000,
                    step=1_000,
                )
            )

    # Resolve ATH & Current price from live data or manual input
    cycle_min_low = None
    if "^IXIC" in dca_target:
        ref_idx = data["nasdaq_comp"]
        ath_price = ref_idx["ath_price"]
        cur_price = ref_idx["price"]
        asset_badge = "NASDAQ ^IXIC"
        if ref_idx.get("df") is not None and ref_idx.get("ath_date") is not None:
            cycle_min_low = float(ref_idx["df"].loc[ref_idx["ath_date"] :, "Low"].min())
    elif "^NDX" in dca_target:
        ref_idx = data["nasdaq_100"]
        ath_price = ref_idx["ath_price"]
        cur_price = ref_idx["price"]
        asset_badge = "NASDAQ 100 ^NDX"
        if ref_idx.get("df") is not None and ref_idx.get("ath_date") is not None:
            cycle_min_low = float(ref_idx["df"].loc[ref_idx["ath_date"] :, "Low"].min())
    elif "^GSPC" in dca_target:
        ref_idx = data["sp500"]
        ath_price = ref_idx["ath_price"]
        cur_price = ref_idx["price"]
        asset_badge = "S&P 500 ^GSPC"
        if ref_idx.get("df") is not None and ref_idx.get("ath_date") is not None:
            cycle_min_low = float(ref_idx["df"].loc[ref_idx["ath_date"] :, "Low"].min())
    else:
        m1, m2 = st.columns(2, gap="medium")
        with m1:
            ath_price = float(st.number_input("전고점 가격 입력", min_value=0.01, value=500.0, step=10.0))
        with m2:
            cur_price = float(st.number_input("현재 가격 입력", min_value=0.01, value=420.0, step=10.0))
        asset_badge = "직접 입력"
        cycle_min_low = cur_price

    st.markdown(
        render_ladder_70_30_card(seed_amount, ath_price, cur_price, cycle_min_low, asset_badge, currency),
        unsafe_allow_html=True,
    )

    # Control Row 2: Strategy + Drawdown settings
    s_col1, s_col2, s_col3 = st.columns([2.0, 1.0, 1.0], gap="medium")
    with s_col1:
        strategy_options = list(STRATEGIES.keys()) + ["직접 비중 입력 (%)"]
        strategy_name = st.selectbox("분할 매수 비중 전략", options=strategy_options, index=0)
    with s_col2:
        step_pct = st.selectbox("하락 간격", options=[5, 3, 10], index=0, format_func=lambda x: f"-{x}% 마다")
    with s_col3:
        max_dd_pct = st.selectbox(
            "최대 하락 가정",
            options=[20, 25, 30, 35, 40, 50],
            index=2,
            format_func=lambda x: f"최대 -{x}%",
        )

    levels = list(range(step_pct, max_dd_pct + 1, step_pct))
    custom_weights = None
    if strategy_name == "직접 비중 입력 (%)":
        st.caption("각 낙폭 구간에 배분할 비중(%)을 입력하세요. 합계가 100%가 아니어도 자동으로 비율에 맞춰 정규화됩니다.")
        default_w = compute_weights(levels, "pyramid")
        w_cols = st.columns(min(len(levels), 6))
        custom_weights = []
        for idx_i, (lvl, dw) in enumerate(zip(levels, default_w)):
            with w_cols[idx_i % len(w_cols)]:
                val = st.number_input(
                    f"-{lvl}% 비중",
                    min_value=0.0,
                    max_value=100.0,
                    value=round(dw, 1),
                    step=5.0,
                    key=f"dca_w_{step_pct}_{max_dd_pct}_{lvl}",
                )
                custom_weights.append(float(val))
        strategy_mode = "custom"
    else:
        st.caption(STRATEGIES[strategy_name]["desc"])
        strategy_mode = STRATEGIES[strategy_name]["mode"]

    plan = build_dca_plan(
        seed_amount=seed_amount,
        ath_price=ath_price,
        current_price=cur_price,
        step_pct=step_pct,
        max_dd_pct=max_dd_pct,
        strategy_mode=strategy_mode,
        custom_weights=custom_weights,
    )

    # 1. Summary KPI cards
    st.markdown(render_dca_summary_cards(plan, currency=currency, asset_label=asset_badge), unsafe_allow_html=True)

    # 2. Schedule HTML table
    st.markdown(render_dca_table_html(plan, currency=currency), unsafe_allow_html=True)

    # 3. Interactive bar + average cost curve chart
    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)
    st.plotly_chart(build_dca_chart(plan, currency=currency), width="stretch", theme=None)

elif active_page == "👑 주식발굴":
    def _render_stock_full_analysis(target_stock: dict, key_prefix: str) -> None:
        """Render interactive DCF simulator + 12-criterion scorecard + 10Y revenue + 3-panel Candle/RSI/MFI/PER."""
        sim_c1, sim_c2 = st.columns([2.2, 1.4], gap="medium")
        with sim_c1:
            mc_badge = format_mcap_usd(target_stock.get("mcap_usd"))
            st.markdown(
                f'<div style="font-size:1.05rem; font-weight:700; color:#1d1d1f; margin-top:6px;">'
                f'{target_stock["name_kr"]} ({target_stock["symbol"]}) · 시가총액 {mc_badge}</div>'
                f'<div style="font-size:0.78rem; color:#78716c; margin-top:2px;">'
                f'할인율 슬라이더를 조절하면 리버스 DCF 요구성장률과 보수적 적정 주가가 즉시 바뀝니다.</div>',
                unsafe_allow_html=True,
            )
        with sim_c2:
            disc_rate = st.slider(
                "DCF 요구수익률 (할인율 %)",
                min_value=8.0,
                max_value=12.0,
                value=10.0,
                step=0.5,
                key=f"{key_prefix}_disc_rate",
                help="보수적일수록 높은 할인율(10~11%)을 적용합니다.",
            )

        sim = recompute_valuation_at_rate(target_stock, discount_rate_pct=disc_rate)
        if sim["implied_g"] is not None and sim["fair_price"] is not None:
            up_col = "#15803d" if sim["upside_pct"] >= 0 else "#b91c1c"
            st.markdown(
                f'<div class="glass-card" style="padding:15px 20px; margin:6px 0 12px 0; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px;">'
                f'<div><span style="font-size:0.75rem; font-weight:700; color:#78716c;">할인율 {disc_rate:.1f}% 기준 리버스 DCF · 버핏 적정주가</span>'
                f'<div style="font-size:0.84rem; color:#57534e; margin-top:2px;">{target_stock["dcf_note_suffix"]} · 영구성장률 3.0% 가정</div></div>'
                f'<div style="display:flex; gap:18px; flex-wrap:wrap; font-variant-numeric:tabular-nums;">'
                f'<div><span style="font-size:0.72rem; color:#78716c;">시장 요구 성장률</span><div style="font-size:1.15rem; font-weight:700; color:#1d4ed8;">연 {sim["implied_g"]:+.1f}%</div></div>'
                f'<div><span style="font-size:0.72rem; color:#78716c;">보수적 적정 주가</span><div style="font-size:1.15rem; font-weight:700; color:#1c1917;">${sim["fair_price"]:,.1f}</div></div>'
                f'<div><span style="font-size:0.72rem; color:#78716c;">안전마진(괴리)</span><div style="font-size:1.15rem; font-weight:700; color:{up_col};">{sim["upside_pct"]:+.1f}%</div></div>'
                f'</div></div>',
                unsafe_allow_html=True,
            )

        st.markdown(render_stock_deep_dive_html(target_stock), unsafe_allow_html=True)
        st.plotly_chart(build_stock_revenue_10y_chart(target_stock), width="stretch", theme=None)

        st_c1, st_c2 = st.columns([3.5, 1.0])
        with st_c2:
            stock_chart_style = st.radio(
                "종목 차트 유형",
                options=["캔들", "선"],
                index=0,
                horizontal=True,
                key=f"{key_prefix}_chart_style",
                label_visibility="collapsed",
            )
        st.plotly_chart(
            build_stock_candle_oscillator_chart(target_stock, chart_style=stock_chart_style),
            width="stretch",
            theme=None,
        )

    st.markdown(
        '<div class="section-title" style="margin-top:8px;">👑 독점주 · 넓은 해자 펀드 · 월가 주도주 · 시가총액 TOP 50</div>',
        unsafe_allow_html=True,
    )
    st.caption(
        "독점주 30 스크리너 · 모닝스타 넓은 해자 펀드 보유 종목 · 월가 주도주(상대강도·신고가·정배열·하락방어) · 미국 시가총액 TOP 50 — "
        "원하는 종목을 클릭하면 12대 기준 · 리버스 DCF · 10년 매출 · 캔들/RSI/MFI/PER을 즉시 분석합니다."
    )

    if "discovery_view_mode" not in st.session_state:
        st.session_state["discovery_view_mode"] = "👑 독점주 30 스크리너"
    discovery_mode = st.segmented_control(
        "주식발굴 보기 모드",
        options=["👑 독점주 30 스크리너", "🏰 모닝스타 넓은 해자", "🔥 월가 주도주 랭킹", "🏆 미국 시가총액 TOP 50"],
        key="discovery_view_mode",
        label_visibility="collapsed",
        width="stretch",
    ) or "👑 독점주 30 스크리너"

    if discovery_mode == "👑 독점주 30 스크리너":
        with st.spinner("글로벌 독점·해자 우량주 30종목의 실시간 재무제표와 밸류에이션을 스캔하는 중..."):
            monopoly_stocks = swr_cache.get(scan_monopoly_universe, ttl=1800, max_stale=21600, schema_v=SCREENER_SCHEMA_V)
            if monopoly_stocks and "moat" not in monopoly_stocks[0]:
                swr_cache.clear(scan_monopoly_universe)
                scan_monopoly_universe.clear()
                monopoly_stocks = swr_cache.get(scan_monopoly_universe, ttl=1800, max_stale=21600, schema_v=SCREENER_SCHEMA_V)
        _show_freshness(scan_monopoly_universe, schema_v=SCREENER_SCHEMA_V)

        st.markdown(render_monopoly_summary_cards(monopoly_stocks), unsafe_allow_html=True)

        with st.expander("📖 독점 점수는 어떻게 매기나요? (쉬운 설명)", expanded=False):
            st.markdown(
                "- **생각**: 가격을 스스로 정할 수 있는 회사는 높은 이익을 오래 지킵니다. 그래서 반짝 호황이 아니라 **최근 10년** 동안 이익이 높았는지를 봅니다.\n"
                "- **점수 (100점)**: 해마다 네 가지를 채점해 10년 평균을 냅니다. **영업이익률** 20% 이상(35점) · **총이익률** 55% 이상(22점) · **현금흐름 마진** 20% 이상(22점) · **ROIC** 20% 이상(21점). "
                "총이익률 40%, 현금흐름과 ROIC 15%를 넘으면 그해 점수의 80%를 받습니다. ROIC는 사업에 들어간 돈 대비 세후 영업이익입니다.\n"
                "- **참고만 하는 것**: 매출 성장률 · 부채 · 점유율 · 경영진은 점수에 넣지 않습니다.\n"
                "- **신호**: 🟢 강력 매수는 독점 점수 80점 이상이고, 많이 빠졌고(매수 포인트 55점 이상), **현재가가 적정가보다 쌀 때**만 켜집니다. 🔵 분할 매수는 72점 · 32점 이상, 🟡 눌림 대기는 70점 이상입니다.\n"
                "- **⚠️ 경고**: 고점 대비 50% 이상 하락, 최근 분기 매출 감소, 영업이익률 4%p 이상 하락 중 하나라도 있으면 표시합니다. 점수는 깎지 않지만 사기 전에 이유를 확인하세요.\n"
                "- **약점**: 최근에 강해진 회사(예: 넷플릭스)는 점수가 늦게 오르고, 규제처럼 이제 막 시작된 위험은 점수에 보이지 않습니다."
            )

        f_col1, f_col2, f_col3 = st.columns([2.8, 1.0, 0.7], gap="small")
        with f_col1:
            mono_filter = st.radio(
                "조건 필터",
                options=[
                    f"전체 ({len(monopoly_stocks)}종목)",
                    "🏆 시가총액 순",
                    "🟢 강력 매수만",
                    "🔵 매수·분할매수",
                    "리버스 DCF 저평가",
                    "PEG 1.5 이하",
                    "매출 CAGR 20%↑",
                ],
                horizontal=True,
                label_visibility="collapsed",
            )
        with f_col2:
            sectors = ["전체 섹터"] + sorted({s["sector"] for s in monopoly_stocks})
            sel_sector = st.selectbox("섹터 필터", options=sectors, index=0, label_visibility="collapsed")
        with f_col3:
            if st.button("🔄 새로고침", width="stretch"):
                swr_cache.clear(scan_monopoly_universe)
                scan_monopoly_universe.clear()
                st.rerun()

        filtered_stocks = list(monopoly_stocks)
        if sel_sector != "전체 섹터":
            filtered_stocks = [s for s in filtered_stocks if s["sector"] == sel_sector]
        if "시가총액 순" in mono_filter:
            filtered_stocks.sort(key=lambda s: s.get("mcap_usd") or 0.0, reverse=True)
        elif "강력 매수만" in mono_filter:
            filtered_stocks = [s for s in filtered_stocks if s["signal_code"] == "strong_buy"]
        elif "매수·분할매수" in mono_filter:
            filtered_stocks = [s for s in filtered_stocks if s["signal_code"] in ("strong_buy", "accumulate")]
        elif "리버스 DCF" in mono_filter:
            filtered_stocks = [s for s in filtered_stocks if s.get("reverse_dcf_pass")]
        elif "PEG 1.5" in mono_filter:
            filtered_stocks = [s for s in filtered_stocks if s.get("peg") is not None and 0 < s["peg"] <= 1.5]
        elif "CAGR 20%" in mono_filter:
            filtered_stocks = [s for s in filtered_stocks if s["rev_cagr_pct"] is not None and s["rev_cagr_pct"] >= 20.0]

        st.markdown(render_monopoly_table_html(filtered_stocks), unsafe_allow_html=True)

        # Deep Dive for selected curated stock
        if monopoly_stocks:
            st.markdown('<div class="section-title">🔍 종목별 12대 기준 상세 진단 &amp; 리버스 DCF 시뮬레이터</div>', unsafe_allow_html=True)
            stock_labels = [
                f"{s['name_kr']} ({s['symbol']}) · 시총 {format_mcap_usd(s.get('mcap_usd'))} · {s['signal']} · {s['moat_score']}점"
                for s in monopoly_stocks
            ]
            sel_label = st.selectbox("상세 분석할 기업 선택", options=stock_labels, index=0)
            sel_stock = monopoly_stocks[stock_labels.index(sel_label)]
            _render_stock_full_analysis(sel_stock, key_prefix=f"curated_{sel_stock['symbol']}")

    elif discovery_mode == "🏰 모닝스타 넓은 해자":
        moat_fund.render_moat_fund_view(show_detail=_render_stock_full_analysis, show_freshness=_show_freshness)

    elif discovery_mode == "🔥 월가 주도주 랭킹" and st.segmented_control(
        "주도주 화면",
        options=["🔥 지금 주도주", "📆 1년 수익률 정리"],
        default="🔥 지금 주도주",
        key="leader_page",
        label_visibility="collapsed",
        width="stretch",
    ) == "📆 1년 수익률 정리":
        review_period = st.segmented_control(
            "비교 기간",
            options=year_review.period_options(),
            format_func=year_review.period_label,
            default=year_review.ROLLING,
            key="review_period",
            label_visibility="collapsed",
        )
        if review_period is None:
            review_period = year_review.ROLLING
        try:
            with st.spinner("S&P 500 전체 종목의 1년 수익률을 계산하는 중... (처음에는 1분쯤 걸릴 수 있습니다)"):
                review_data = swr_cache.get(year_review.scan_year_review, review_period, ttl=3600, max_stale=43200, rev=year_review.REVIEW_REV)
            st.markdown(year_review.render_year_review_html(review_data), unsafe_allow_html=True)
            with st.expander("📎 더 보기: 내 전략 ETF · 섹터 ETF · 세계 지수 · 금/코인/환율", expanded=False):
                st.markdown(year_review.render_more_html(review_data), unsafe_allow_html=True)
        except Exception:
            st.info("1년 수익률 계산에 필요한 시세를 지금 받지 못했습니다. 잠시 뒤 다시 열어 주세요.")

    elif discovery_mode == "🔥 월가 주도주 랭킹":
        with st.spinner("30개 세부 테마 ETF 바로미터와 110여 개 미국 대표 종목의 주도력을 실시간 계산하는 중..."):
            leader_data = swr_cache.get(scan_wall_street_leaders, ttl=1800, max_stale=21600, rev="r5_theme_barometer_qqq_spy")
        _show_freshness(scan_wall_street_leaders, rev="r5_theme_barometer_qqq_spy")

        baro_c1, baro_c2 = st.columns([2.6, 1.4], vertical_alignment="center")
        with baro_c1:
            baro_mode_lbl = st.segmented_control(
                "테마 바로미터 기준",
                options=[
                    "🔥 3개월 주도 수익률 (초록=주도)",
                    "📉 52주 고점 대비 낙폭 (캡쳐 방식)",
                    "⚡ 1개월 단기 반등력",
                ],
                default="🔥 3개월 주도 수익률 (초록=주도)",
                key="theme_barometer_metric_mode",
                label_visibility="collapsed",
            ) or "🔥 3개월 주도 수익률 (초록=주도)"
        with baro_c2:
            st.caption("💡 각 박스 안에서도 가장 강한 테마가 자동으로 맨 위에 올라옵니다.")

        baro_metric_key = (
            "dd_52w"
            if "52주" in baro_mode_lbl
            else "ret_1m"
            if "1개월" in baro_mode_lbl
            else "ret_3m"
        )
        st.markdown(render_theme_barometer_html(leader_data, metric_mode=baro_metric_key), unsafe_allow_html=True)
        st.markdown(render_sector_leaders_html(leader_data), unsafe_allow_html=True)

        try:
            with st.spinner("주도 시작일과 매수 타이밍을 2006년부터의 시세로 계산하는 중..."):
                timing_data = swr_cache.get(leader_timing.scan_leader_timing, ttl=21600, max_stale=86400, rev=leader_timing.TIMING_REV)
                timing_syms = tuple(sorted({x["symbol"] for t in leader_data.get("sectors", [])[:5] for x in t.get("top_stocks", [])[:3]}))
                timing_stocks = (
                    swr_cache.get(leader_timing.scan_stock_timing, timing_syms, ttl=3600, max_stale=21600, rev=leader_timing.TIMING_REV)
                    if timing_syms
                    else {}
                )
            st.markdown(leader_timing.render_timing_html(timing_data, leader_data, timing_stocks), unsafe_allow_html=True)
            st.markdown(leader_timing.render_evidence_html(timing_data), unsafe_allow_html=True)
        except Exception:
            st.info("주도 기간·타이밍 계산에 필요한 시세를 지금 받지 못했습니다. 잠시 뒤 다시 열어 주세요.")

        with st.expander("📖 월가 주도주 점수는 어떻게 매기나요? (쉬운 설명)", expanded=False):
            st.markdown(
                "- **① 지수 대비 상대강도 RS (40점)**: 최근 1개월 반짝 급등이 아니라 **3개월(40%) · 6개월(25%) · 9개월(20%) · 12개월(15%)** 동안 S&P 500보다 얼마나 더 강했는지 1~99점으로 순위를 매깁니다.\n"
                "- **② 52주 신고가 근접 (25점)**: 1년 최고가 대비 **`-15%` 이내**에서 버티는 종목에 높은 점수를 줍니다. (반토막 난 종목은 주도주가 아닌 반등 후보)\n"
                "- **③ 정배열 추세 (20점)**: **`현재가 > 50일선 > 200일선`** 정배열이면 만점.\n"
                "- **④ 하락장 방어력 & 거래량 (15점)**: S&P 500이 크게 빠진 날 덜 빠졌는지(10점) + 오르는 날 거래량이 더 터졌는지(5점)."
            )

        ld_f1, ld_f2, ld_f3 = st.columns([2.1, 1.3, 0.7], gap="small")
        with ld_f1:
            ld_filter = st.radio(
                "주도주 필터",
                options=["전체 랭킹", "🔥 핵심 주도주만", "⚡ 선도주 이상 (64점↑)"],
                horizontal=True,
                label_visibility="collapsed",
                key="leader_grade_filter",
            )
        with ld_f2:
            # Sort sub-themes by average leader_score descending so leading themes appear first in dropdown!
            theme_Buckets: dict[str, list[int]] = {}
            for r in leader_data["leaders"]:
                theme_Buckets.setdefault(r["sector"], []).append(r["leader_score"])
            sorted_themes = sorted(
                theme_Buckets.keys(),
                key=lambda k: -(sum(theme_Buckets[k]) / max(1, len(theme_Buckets[k]))),
            )
            ld_sectors = ["전체 세부 테마"] + sorted_themes
            sel_ld_sector = st.selectbox("주도주 세부 테마 필터", options=ld_sectors, index=0, label_visibility="collapsed")
        with ld_f3:
            if st.button("🔄 주도주 갱신", width="stretch"):
                swr_cache.clear(scan_wall_street_leaders)
                scan_wall_street_leaders.clear()
                st.rerun()

        view_leaders = list(leader_data["leaders"])
        if sel_ld_sector != "전체 세부 테마":
            view_leaders = [r for r in view_leaders if r["sector"] == sel_ld_sector]
        if "핵심 주도주" in ld_filter:
            view_leaders = [r for r in view_leaders if r["grade_code"] == "leader"]
        elif "선도주 이상" in ld_filter:
            view_leaders = [r for r in view_leaders if r["grade_code"] in ("leader", "strong")]

        st.caption("👇 표에서 **원하는 주도주 행**을 클릭하면 아래에 12대 기준 · 리버스 DCF · 10년 매출 · 캔들/RSI/MFI/PER 분석이 바로 열립니다. (세부 테마 드롭다운도 현재 강한 테마 순으로 정렬되어 있습니다)")
        if view_leaders:
            df_leaders = pd.DataFrame(
                [
                    {
                        "순위": f"{r['rank']}위",
                        "티커": r["symbol"],
                        "기업명": r["name_kr"],
                        "세부 테마": r["sector"],
                        "주도 등급": r["grade"],
                        "주도점수": f"{r['leader_score']}점",
                        "RS 강도": f"{r['rs_rating']}/99",
                        "3개월 수익": f"{r['ret_3m']:+.1f}%",
                        "1개월 수익": f"{r['ret_1m']:+.1f}%",
                        "52주 고점 대비": f"{r['dd_52w']:.1f}%",
                        "추세": r["trend_label"],
                        "하락장 방어": r["def_label"],
                        "현재가": f"${r['price']:,.2f}",
                    }
                    for r in view_leaders
                ]
            )
            ld_event = st.dataframe(
                df_leaders,
                width="stretch",
                height=440,
                hide_index=True,
                on_select="rerun",
                selection_mode="single-row",
                key="wallstreet_leaders_table",
            )
            picked_ld = ld_event.selection.rows if (ld_event and hasattr(ld_event, "selection")) else []
            if picked_ld:
                st.session_state["leader_selected_sym"] = view_leaders[picked_ld[0]]["symbol"]

            active_ld_sym = st.session_state.get("leader_selected_sym")
            if active_ld_sym:
                st.markdown(
                    f'<div class="section-title">🔍 선택한 주도주 심층 분석 · {active_ld_sym}</div>',
                    unsafe_allow_html=True,
                )
                with st.spinner(f"{active_ld_sym} 12대 기준 · 10년 매출 · 캔들/RSI/MFI/PER 분석 중..."):
                    try:
                        ld_stock = analyze_custom_ticker_cached(active_ld_sym)
                        _render_stock_full_analysis(ld_stock, key_prefix=f"leader_{active_ld_sym}")
                    except Exception as exc:
                        st.error(f"{active_ld_sym} 분석 실패: {exc}")
            else:
                st.info("👆 위 월가 주도주 랭킹 표에서 궁금한 기업을 클릭하면 실시간 심층 분석이 바로 열립니다.")
        else:
            st.info("선택한 조건에 해당하는 주도주가 없습니다. 필터를 '전체 랭킹'으로 바꿔 보세요.")

    else:
        # 🏆 미국 시가총액 TOP 50 (클릭해서 바로 분석)
        with st.spinner("Yahoo Finance 실시간 스크리너에서 미국 시가총액 TOP 50을 불러오는 중..."):
            top50_rows = swr_cache.get(fetch_us_marketcap_top50, ttl=1800, max_stale=21600, mcap_v="v2_dynamic")
        _show_freshness(fetch_us_marketcap_top50, mcap_v="v2_dynamic")

        mc_f1, mc_f2, mc_f3 = st.columns([2.2, 1.2, 0.8], gap="small")
        with mc_f1:
            st.caption("👇 표에서 **원하는 종목 행(왼쪽 체크박스/행)**을 클릭하면 아래에서 바로 12대 기준 · 리버스 DCF · 10년 매출 · 캔들/RSI/MFI/PER을 분석합니다.")
        with mc_f2:
            mcap_sectors = ["전체 섹터"] + sorted({r["sector"] for r in top50_rows})
            sel_mcap_sector = st.selectbox("시총 섹터 필터", options=mcap_sectors, index=0, label_visibility="collapsed")
        with mc_f3:
            if st.button("🔄 시총 갱신", width="stretch"):
                swr_cache.clear(fetch_us_marketcap_top50)
                fetch_us_marketcap_top50.clear()
                st.rerun()

        view_top50 = top50_rows if sel_mcap_sector == "전체 섹터" else [r for r in top50_rows if r["sector"] == sel_mcap_sector]
        if view_top50:
            df_top50 = pd.DataFrame(
                [
                    {
                        "순위": f"{r['rank']}위",
                        "티커": r["symbol"],
                        "기업명": r["name_kr"],
                        "섹터": r["sector"],
                        "시가총액": r["mcap_str"],
                        "현재가": f"${r['price']:,.2f}",
                        "일간 등락": f"{r['chg_pct']:+.2f}%",
                        "독점주 30": "👑 포함" if r["in_monopoly"] else "-",
                    }
                    for r in view_top50
                ]
            )
            sel_event = st.dataframe(
                df_top50,
                width="stretch",
                height=440,
                hide_index=True,
                on_select="rerun",
                selection_mode="single-row",
                key="us_mcap_top50_table",
            )

            picked_rows = sel_event.selection.rows if (sel_event and hasattr(sel_event, "selection")) else []
            if picked_rows:
                clicked_sym = view_top50[picked_rows[0]]["symbol"]
                st.session_state["mcap_selected_sym"] = clicked_sym

            active_mcap_sym = st.session_state.get("mcap_selected_sym")
            if active_mcap_sym:
                st.markdown(
                    f'<div class="section-title">🔍 선택한 시가총액 종목 분석 · {active_mcap_sym}</div>',
                    unsafe_allow_html=True,
                )
                with st.spinner(f"{active_mcap_sym} 12대 기준 · 10년 매출 · 캔들/RSI/MFI/PER 분석 중..."):
                    try:
                        mcap_stock = analyze_custom_ticker_cached(active_mcap_sym)
                        _render_stock_full_analysis(mcap_stock, key_prefix=f"mcap_{active_mcap_sym}")
                    except Exception as exc:
                        st.error(f"{active_mcap_sym} 분석 실패: {exc}")
            else:
                st.info("👆 위 미국 시가총액 TOP 50 표에서 궁금한 기업을 클릭하면 실시간 심층 분석(12대 기준 · 리버스 DCF · 10년 매출 · 캔들/RSI/MFI/PER)이 바로 나타납니다.")

    # Custom US stock analyzer (available in both modes)
    with st.expander("🔎 목록에 없는 미국 종목 직접 분석하기 (예: PLTR, NFLX, LLY, COST, AAPL)", expanded=False):
        cc1, cc2 = st.columns([3.0, 1.0])
        with cc1:
            custom_sym = st.text_input("미국 티커 입력", value="PLTR", placeholder="예: AAPL, LLY, COST").strip().upper()
        with cc2:
            st.markdown("<div style='height:27px;'></div>", unsafe_allow_html=True)
            run_custom = st.button("종목 분석", type="primary", width="stretch")

        if run_custom and custom_sym:
            with st.spinner(f"{custom_sym} 재무제표 및 매수 신호 분석 중..."):
                try:
                    c_stock = analyze_custom_ticker_cached(custom_sym)
                    _render_stock_full_analysis(c_stock, key_prefix=f"custom_{custom_sym}")
                except Exception as exc:
                    st.error(f"분석 실패: {exc}")

elif active_page == "🌍 거시지표":
    st.markdown(
        '<div class="section-title" style="margin-top:8px;">🌍 글로벌 핵심 거시 지표</div>',
        unsafe_allow_html=True,
    )
    st.caption(
        "원/달러 환율 · 달러 인덱스(DXY) · 미국 10년물 국채(금리 & 가격) · WTI 유가 · 금 · 구리 · "
        "비트코인 · 이더리움 · 필라델피아 반도체(SOX) · 코스피 실시간 추적"
    )

    with st.spinner("글로벌 거시 지표 15종을 불러오는 중..."):
        macro_data = swr_cache.get(load_macro_dashboard_data, ttl=180, max_stale=1800)

    st.markdown(render_macro_regime_banner(macro_data), unsafe_allow_html=True)

    # Render grouped cards in catalog category order
    seen_cats: list[str] = []
    for m in MACRO_CATALOG:
        if m["category"] not in seen_cats:
            seen_cats.append(m["category"])

    for cat in seen_cats:
        cat_items = [macro_data[m["symbol"]] for m in MACRO_CATALOG if m["category"] == cat and m["symbol"] in macro_data]
        if not cat_items:
            continue
        st.markdown(f'<div class="section-title" style="font-size:1.05rem;">{cat}</div>', unsafe_allow_html=True)
        st.markdown(render_macro_category_grid(cat_items), unsafe_allow_html=True)

    # Interactive 1-year trend chart for any macro indicator
    available_items = [macro_data[m["symbol"]] for m in MACRO_CATALOG if m["symbol"] in macro_data]
    if available_items:
        st.markdown('<div class="section-title">📈 거시 지표 1년 상세 차트</div>', unsafe_allow_html=True)
        mc1, mc2 = st.columns([2.2, 1.4], gap="medium")
        with mc1:
            macro_labels = [f"{it['name']} ({it['symbol']})" for it in available_items]
            sel_macro_lbl = st.selectbox("차트로 볼 거시 지표 선택", options=macro_labels, index=0)
            sel_macro = available_items[macro_labels.index(sel_macro_lbl)]
        with mc2:
            st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
            macro_chart_style = st.radio(
                "거시 차트 스타일",
                options=["캔들 차트", "라인 차트"],
                index=0,
                horizontal=True,
                label_visibility="collapsed",
            )
        st.plotly_chart(
            build_macro_trend_chart(sel_macro, chart_style=macro_chart_style),
            width="stretch",
            theme=None,
        )

elif active_page == "📜 폭락사건":
    st.markdown(
        '<div class="section-title" style="margin-top:8px;">📜 미국 증시 역대 조정 · 폭락 &amp; 회복기간 아카이브</div>',
        unsafe_allow_html=True,
    )
    st.caption(
        "1973년 오일쇼크부터 2025년 관세 쇼크까지 S&P 500과 나스닥의 고점 대비 최대 낙폭, "
        "저점에서 전고점 돌파까지 걸린 회복 기간, 그리고 현재 실시간 낙폭의 위치를 비교합니다."
    )

    sp_dd_now = data["sp500"]["dd_ath_pct"]
    nq_dd_now = data["nasdaq_comp"]["dd_ath_pct"]

    st.markdown(
        render_history_summary_cards(sp_dd_now, nq_dd_now, data["sp500"], data["nasdaq_comp"]),
        unsafe_allow_html=True,
    )

    hist_filter = st.radio(
        "사건 규모 필터",
        options=["전체 사건 (11건)", "조정 · 일반 약세장 (-14% ~ -25%)", "대형 폭락장 (-30% 이상)"],
        horizontal=True,
        label_visibility="collapsed",
    )
    if "조정 · 일반" in hist_filter:
        shown_events = [e for e in CRASH_EVENTS if e["sp_dd"] > -30.0]
    elif "대형 폭락" in hist_filter:
        shown_events = [e for e in CRASH_EVENTS if e["sp_dd"] <= -30.0]
    else:
        shown_events = CRASH_EVENTS

    st.markdown(
        render_crash_history_table(shown_events, sp_dd_now, nq_dd_now, data["sp500"], data["nasdaq_comp"]),
        unsafe_allow_html=True,
    )

    st.markdown('<div class="section-title">📊 역대 낙폭 &amp; 회복기간 시각화</div>', unsafe_allow_html=True)
    st.plotly_chart(
        build_crash_drawdown_chart(shown_events, sp_dd_now, nq_dd_now),
        width="stretch",
        theme=None,
    )

    excl_dotcom = st.checkbox(
        "닷컴버블 나스닥(150개월) 제외하고 최근 회복기간 비교 자세히 보기",
        value=False,
    )
    st.plotly_chart(
        build_recovery_duration_chart(shown_events, exclude_dotcom=excl_dotcom),
        width="stretch",
        theme=None,
    )

    st.markdown(
        '<div class="section-title">🧪 현 시황 매수 추천 지수 초장기 백테스트 (10년 · 나스닥 55년 · S&amp;P 500 98년)</div>',
        unsafe_allow_html=True,
    )
    st.caption(
        "중복을 제거한 5대 핵심 지표(공포·탐욕, RSI·MFI 통합, VIX 변동성·기간구조, 고점 낙폭·200일선, 월가 반전확인) 매수 추천 지수를 "
        "최근 10년, 나스닥 설립 이후 55년(1971~), S&P 500 98년(1928 대공황~) 실제 데이터로 검증한 결과입니다."
    )
    st.markdown(render_century_highlight_strip(), unsafe_allow_html=True)

    bt_mode_label = st.radio(
        "백테스트 기간 및 지수 선택",
        options=list(BACKTEST_MODES.keys()),
        index=1,
        horizontal=True,
        label_visibility="collapsed",
    )
    with st.spinner(f"{bt_mode_label} 백테스트 데이터를 계산하는 중..."):
        bt_res = swr_cache.get(run_buy_index_backtest, BACKTEST_MODES[bt_mode_label], ttl=3600, max_stale=86400)
    st.plotly_chart(build_backtest_signal_chart(bt_res), width="stretch", theme=None)
    st.markdown(render_backtest_tables_html(bt_res), unsafe_allow_html=True)

elif active_page == "📰 시황뉴스":
    render_research_news_page(effective_gemini_key)

elif active_page == "⚖️ 내 전략":
    render_leverage_strategy_page(market_buy_idx)

st.caption(
    f"데이터 소스: Yahoo Finance ({sp500['symbol']}, {nasdaq['symbol']}) · {fg['source']} · 한국투자증권·연합인포맥스 리서치 | "
    "본 대시보드는 정보 제공 목적이며 투자 판단의 책임은 본인에게 있습니다."
)
