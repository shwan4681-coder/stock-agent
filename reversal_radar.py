"""Wall Street 30-Year Veteran Market Reversal Radar.

Zero-API-key live institutional bottom & trend-reversal indicators:
  1) VIX Term Structure (VIX / VIX3M backwardation & normalization)
  2) High-Yield Credit Smart Money (HYG / IEF ratio + CNN Junk Bond Spread)
  3) Market Breadth Washout & Thrust (S&P 11-Sector MA50 breadth + RSP/SPY + NYSE McClellan)
  4) NYSE 52-Week High-Low Net Strength & Low-Contraction Divergence
  5) CBOE 5-Day Equity Put/Call Ratio (capitulation hedging exhaustion)
  6) Macro Trigger Peak-Out (DXY Dollar + US 10Y Treasury Yield + Safe-Haven Rotation)
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import requests
import streamlit as st
import yfinance as yf

from ui_components import _compact_html

RADAR_REV = "r1_reversal_radar"

CNN_FG_URL = "https://production.dataviz.cnn.io/index/fearandgreed/graphdata"
CNN_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://edition.cnn.com/markets/fear-and-greed",
}

SP_SECTOR_ETFS = ["XLK", "XLF", "XLV", "XLY", "XLC", "XLI", "XLP", "XLE", "XLU", "XLRE", "XLB"]
CORE_RADAR_TICKERS = ["^VIX", "^VIX3M", "HYG", "IEF", "RSP", "SPY", "DX-Y.NYB", "^TNX"]


def _cnn_series(section: dict | None) -> pd.Series:
    if not section or not isinstance(section, dict):
        return pd.Series(dtype=float)
    pts = section.get("data") or []
    if not pts:
        return pd.Series(dtype=float)
    dates = []
    vals = []
    for p in pts:
        x = p.get("x")
        y = p.get("y")
        if x is not None and y is not None:
            try:
                dates.append(pd.to_datetime(int(x), unit="ms"))
                vals.append(float(y))
            except Exception:
                continue
    if not dates:
        return pd.Series(dtype=float)
    s = pd.Series(vals, index=pd.DatetimeIndex(dates)).sort_index()
    return s[~s.index.duplicated(keep="last")]


@st.cache_data(ttl=900, show_spinner=False)
def load_reversal_radar_data() -> dict:
    """Fetch all live Wall Street reversal indicators in 1 CNN call + 1 batched Yahoo download (~1.5s)."""
    # 1. CNN institutional sub-indicators (Put/Call, 52W High-Low, McClellan Breadth, Junk Bond, Safe Haven)
    cnn_raw: dict = {}
    try:
        r = requests.get(CNN_FG_URL, headers=CNN_HEADERS, timeout=10)
        if r.status_code == 200:
            cnn_raw = r.json()
    except Exception:
        cnn_raw = {}

    put_call_s = _cnn_series(cnn_raw.get("put_call_options"))
    strength_s = _cnn_series(cnn_raw.get("stock_price_strength"))
    breadth_s = _cnn_series(cnn_raw.get("stock_price_breadth"))
    junk_s = _cnn_series(cnn_raw.get("junk_bond_demand"))
    safe_haven_s = _cnn_series(cnn_raw.get("safe_haven_demand"))

    # 2. Single batched Yahoo Finance download for core ratios + 11 S&P 500 sectors
    all_tickers = CORE_RADAR_TICKERS + SP_SECTOR_ETFS
    df = yf.download(all_tickers, period="6mo", interval="1d", auto_adjust=False, progress=False)
    closes = df["Close"] if isinstance(df.columns, pd.MultiIndex) else df
    if getattr(closes.index, "tz", None) is not None:
        closes.index = closes.index.tz_localize(None)

    def _col(sym: str) -> pd.Series:
        if sym in closes.columns:
            return closes[sym].dropna()
        return pd.Series(dtype=float)

    vix_s = _col("^VIX")
    vix3m_s = _col("^VIX3M")
    hyg_s = _col("HYG")
    ief_s = _col("IEF")
    rsp_s = _col("RSP")
    spy_s = _col("SPY")
    dxy_s = _col("DX-Y.NYB")
    tnx_s = _col("^TNX")

    # ---- Indicator 1: VIX / VIX3M Term Structure ----
    vix_df = pd.concat([vix_s.rename("vix"), vix3m_s.rename("vix3m")], axis=1).dropna()
    vix_ratio_s = (vix_df["vix"] / vix_df["vix3m"]) if not vix_df.empty else pd.Series(dtype=float)
    vix_ratio_now = float(vix_ratio_s.iloc[-1]) if not vix_ratio_s.empty else None
    vix_ratio_10d_max = float(vix_ratio_s.tail(10).max()) if len(vix_ratio_s) >= 2 else vix_ratio_now
    vix_now = float(vix_df["vix"].iloc[-1]) if not vix_df.empty else None
    vix3m_now = float(vix_df["vix3m"].iloc[-1]) if not vix_df.empty else None

    vix_panic = vix_ratio_now is not None and vix_ratio_now >= 1.03
    vix_unwound = (
        vix_ratio_now is not None
        and vix_ratio_10d_max is not None
        and vix_ratio_10d_max >= 1.03
        and vix_ratio_now < 1.00
    )
    if vix_unwound:
        vix_status, vix_col = "🟢 역전 해소 반전!", "#15803d"
        vix_note = f"최근 10일 내 백워데이션({vix_ratio_10d_max:.2f}) 찍고 1.0 하회 — 단기 바닥 반전 유력"
    elif vix_panic:
        vix_status, vix_col = "🚨 백워데이션 투매", "#b91c1c"
        vix_note = f"단기 VIX({vix_now:.1f}) > 3개월 VIX3M({vix3m_now:.1f}) — 기관 패닉·항복 구간 진입"
    elif vix_ratio_now is not None and vix_ratio_now >= 0.95:
        vix_status, vix_col = "🟡 경계 · 변동성 확대", "#b45309"
        vix_note = f"VIX {vix_now:.1f} / VIX3M {vix3m_now:.1f} — 역전(1.0) 근접 여부 주시"
    else:
        vix_status, vix_col = "⚪ 콘탱고 정상", "#57534e"
        vix_note = (
            f"VIX {vix_now:.1f} / VIX3M {vix3m_now:.1f} — 패닉 없는 정상 곡선"
            if (vix_now and vix3m_now)
            else "데이터 수신 대기"
        )

    # ---- Indicator 2: High-Yield Credit (HYG / IEF + CNN Junk Spread) ----
    cred_df = pd.concat([hyg_s.rename("hyg"), ief_s.rename("ief"), spy_s.rename("spy")], axis=1).dropna()
    hyg_ief_s = (cred_df["hyg"] / cred_df["ief"]) if not cred_df.empty else pd.Series(dtype=float)
    hyg_ief_ma20 = hyg_ief_s.rolling(20).mean() if len(hyg_ief_s) >= 20 else pd.Series(dtype=float)
    hyg_ief_now = float(hyg_ief_s.iloc[-1]) if not hyg_ief_s.empty else None
    hyg_ief_ma20_now = float(hyg_ief_ma20.dropna().iloc[-1]) if not hyg_ief_ma20.dropna().empty else None
    hyg_ief_5d_chg = (
        float((hyg_ief_s.iloc[-1] / hyg_ief_s.iloc[-6] - 1.0) * 100.0) if len(hyg_ief_s) >= 6 else 0.0
    )
    spy_5d_chg = (
        float((cred_df["spy"].iloc[-1] / cred_df["spy"].iloc[-6] - 1.0) * 100.0) if len(cred_df) >= 6 else 0.0
    )
    junk_spread_now = float(junk_s.iloc[-1]) if not junk_s.empty else None

    credit_divergence = hyg_ief_5d_chg > 0.35 and spy_5d_chg < -0.5
    credit_healthy = hyg_ief_now is not None and hyg_ief_ma20_now is not None and hyg_ief_now >= hyg_ief_ma20_now
    if credit_divergence:
        cred_status, cred_col = "🟢 신용 선행 반등 (다이버전스)", "#15803d"
        cred_note = f"주가 하락({spy_5d_chg:+.1f}%) 속 HYG/IEF 먼저 반등({hyg_ief_5d_chg:+.2f}%) — 스마트머니 복귀 신호"
    elif credit_healthy:
        cred_status, cred_col = "🔵 신용 안정 · 위험선호", "#1d4ed8"
        cred_note = (
            f"HYG/IEF 20일선 상회"
            + (f" · 정크본드 스프레드 {junk_spread_now:.2f}%p" if junk_spread_now is not None else "")
        )
    else:
        cred_status, cred_col = "🟠 신용 경계 · 약세", "#c2410c"
        cred_note = (
            f"HYG/IEF 20일선 하회 ({hyg_ief_5d_chg:+.2f}% / 5일)"
            + (f" · 정크 스프레드 {junk_spread_now:.2f}%p" if junk_spread_now is not None else "")
        )

    # ---- Indicator 3: Market Breadth (11 S&P Sectors > MA50 + RSP/SPY + NYSE McClellan) ----
    sectors_above_ma50 = 0
    sectors_valid = 0
    for sec in SP_SECTOR_ETFS:
        s_sec = _col(sec)
        if len(s_sec) >= 50:
            sectors_valid += 1
            if float(s_sec.iloc[-1]) >= float(s_sec.rolling(50).mean().iloc[-1]):
                sectors_above_ma50 += 1

    rsp_spy_df = pd.concat([rsp_s.rename("rsp"), spy_s.rename("spy")], axis=1).dropna()
    rsp_spy_s = (rsp_spy_df["rsp"] / rsp_spy_df["spy"]) if not rsp_spy_df.empty else pd.Series(dtype=float)
    rsp_spy_5d = float((rsp_spy_s.iloc[-1] / rsp_spy_s.iloc[-6] - 1.0) * 100.0) if len(rsp_spy_s) >= 6 else 0.0
    mcclellan_now = float(breadth_s.iloc[-1]) if not breadth_s.empty else None
    mcclellan_prev5 = float(breadth_s.iloc[-6]) if len(breadth_s) >= 6 else mcclellan_now
    mcclellan_turning_up = (
        mcclellan_now is not None and mcclellan_prev5 is not None and mcclellan_now > mcclellan_prev5
    )

    breadth_washout = (sectors_valid >= 8 and sectors_above_ma50 <= 3) or (
        mcclellan_now is not None and mcclellan_now <= 0
    )
    breadth_thrust = (rsp_spy_5d >= 0.6 and mcclellan_turning_up)
    if breadth_washout:
        br_status, br_col = "🚨 시장 폭 침체 (세척 구간)", "#15803d"
        br_note = f"50일선 상회 섹터 {sectors_above_ma50}/{sectors_valid}개 · 맥클렐란 {mcclellan_now:,.0f}" if mcclellan_now is not None else f"50일선 상회 섹터 {sectors_above_ma50}/{sectors_valid}개"
    elif breadth_thrust:
        br_status, br_col = "🟢 확산 반전 (동일가중 강세)", "#15803d"
        br_note = f"동일가중 RSP/SPY 5일 {rsp_spy_5d:+.2f}% · 50일선 위 섹터 {sectors_above_ma50}/{sectors_valid}개"
    else:
        br_status, br_col = "🟡 혼조 · 선별 장세", "#b45309"
        br_note = (
            f"50일선 상회 섹터 {sectors_above_ma50}/{sectors_valid}개 · RSP/SPY 5일 {rsp_spy_5d:+.2f}%"
            + (f" · 맥클렐란 {mcclellan_now:,.0f}" if mcclellan_now is not None else "")
        )

    # ---- Indicator 4: NYSE 52-Week High-Low Net Strength & Contraction Divergence ----
    str_now = float(strength_s.iloc[-1]) if not strength_s.empty else None
    str_20d_min = float(strength_s.tail(20).min()) if len(strength_s) >= 5 else str_now
    lows_extreme = str_now is not None and str_now <= -4.0
    lows_improving = (
        str_now is not None
        and str_20d_min is not None
        and str_20d_min <= -4.0
        and str_now > str_20d_min + 1.5
    )
    if lows_improving:
        hl_status, hl_col = "🟢 신저가 급감 (바닥 다이버전스)", "#15803d"
        hl_note = f"최근 20일 최저({str_20d_min:+.1f}%) 대비 신저가 매물 뚜렷이 감소 ({str_now:+.1f}%)"
    elif lows_extreme:
        hl_status, hl_col = "🚨 신저가 속출 (과매도 투매)", "#b91c1c"
        hl_note = f"NYSE 52주 신고가-신저가 순비율 {str_now:+.1f}% — 개별주 매도 압력 극심"
    elif str_now is not None and str_now >= 3.0:
        hl_status, hl_col = "🔵 신고가 우세 (강세)", "#1d4ed8"
        hl_note = f"NYSE 52주 신고가 우위 ({str_now:+.1f}%) — 추세 건강"
    else:
        hl_status, hl_col = "⚪ 중립 구간", "#57534e"
        hl_note = f"NYSE 52주 신고가-신저가 순비율 {str_now:+.1f}%" if str_now is not None else "데이터 수신 대기"

    # ---- Indicator 5: CBOE 5-Day Equity Put/Call Ratio ----
    pc_now = float(put_call_s.iloc[-1]) if not put_call_s.empty else None
    pc_capitulation = pc_now is not None and pc_now >= 0.90
    if pc_capitulation:
        pc_status, pc_col = "🟢 풋옵션 과매수 (항복 반등)", "#15803d"
        pc_note = f"5일 평균 풋/콜 {pc_now:.2f} — 하락 헤지 포화 상태로 숏커버 반등 유력"
    elif pc_now is not None and pc_now >= 0.78:
        pc_status, pc_col = "🟡 경계 · 헤지 증가", "#b45309"
        pc_note = f"5일 평균 풋/콜 {pc_now:.2f} — 방어 심리 증가 (0.90↑ 시 투매 정점)"
    elif pc_now is not None and pc_now <= 0.62:
        pc_status, pc_col = "🔴 콜옵션 과열 (낙관)", "#b91c1c"
        pc_note = f"5일 평균 풋/콜 {pc_now:.2f} — 단기 낙관 쏠림, 눌림 유의"
    else:
        pc_status, pc_col = "⚪ 균형 구간", "#57534e"
        pc_note = f"5일 평균 풋/콜 {pc_now:.2f} (0.90↑ 공포 항복 / 0.62↓ 과열)" if pc_now is not None else "데이터 수신 대기"

    # ---- Indicator 6: Macro Peak-Out (DXY + US 10Y Treasury Yield + Safe-Haven Rotation) ----
    dxy_now = float(dxy_s.iloc[-1]) if not dxy_s.empty else None
    dxy_ma20 = float(dxy_s.rolling(20).mean().iloc[-1]) if len(dxy_s) >= 20 else dxy_now
    tnx_now = float(tnx_s.iloc[-1]) if not tnx_s.empty else None
    tnx_ma20 = float(tnx_s.rolling(20).mean().iloc[-1]) if len(tnx_s) >= 20 else tnx_now
    sh_now = float(safe_haven_s.iloc[-1]) if not safe_haven_s.empty else None

    dxy_cooling = dxy_now is not None and dxy_ma20 is not None and dxy_now < dxy_ma20
    tnx_cooling = tnx_now is not None and tnx_ma20 is not None and tnx_now < tnx_ma20
    macro_peakout = dxy_cooling and tnx_cooling
    if macro_peakout:
        mac_status, mac_col = "🟢 달러·금리 동반 피크아웃", "#15803d"
        mac_note = f"DXY({dxy_now:.1f}) · 10년물({tnx_now:.2f}%) 모두 20일선 하회 — 성장주 반전 우호"
    elif dxy_cooling or tnx_cooling:
        which = "달러(DXY)" if dxy_cooling else "10년물 금리"
        mac_status, mac_col = f"🟡 {which} 진정 시작", "#b45309"
        mac_note = f"DXY {dxy_now:.1f} · 10년물 {tnx_now:.2f}% — 나머지 축 꺾임 확인 필요"
    else:
        mac_status, mac_col = "🔴 달러·금리 동반 압박", "#b91c1c"
        mac_note = (
            f"DXY {dxy_now:.1f} · 10년물 {tnx_now:.2f}% 모두 20일선 상회 — 밸류에이션 압박 지속"
            if (dxy_now and tnx_now)
            else "데이터 수신 대기"
        )

    # ---- Veteran 2-Stage Synthesis ----
    # Stage 1: Capitulation / Fear Washout (max 3)
    stage1_hits = []
    if vix_panic or vix_unwound:
        stage1_hits.append("VIX 백워데이션")
    if breadth_washout or lows_extreme:
        stage1_hits.append("시장폭/신저가 세척")
    if pc_capitulation or (sh_now is not None and sh_now <= -5.0):
        stage1_hits.append("풋옵션/안전자산 쏠림")

    # Stage 2: Reversal Confirmation (max 3)
    stage2_hits = []
    if vix_unwound:
        stage2_hits.append("VIX 역전 해소")
    if credit_divergence or credit_healthy:
        stage2_hits.append("HYG/IEF 신용 지지")
    if macro_peakout or lows_improving or breadth_thrust:
        stage2_hits.append("금리·신저가·확산 반전")

    s1_cnt = len(stage1_hits)
    s2_cnt = len(stage2_hits)

    if s1_cnt >= 2 and s2_cnt >= 2:
        regime_title = "🟢 1단계 투매 후 2단계 진짜 반전 포착"
        regime_color = "#15803d"
        regime_desc = "공포 세척 이후 신용·변동성·내부 지표가 돌아서고 있습니다. 30년 경험상 가짜 반등이 아닌 본격 비중 확대 구간에 가장 가깝습니다."
    elif s1_cnt >= 2 and s2_cnt <= 1:
        regime_title = "🟡 1단계 공포·투매 진행 중 (2단계 반전 대기)"
        regime_color = "#b45309"
        regime_desc = "내부 매도 압력이 깊어져 1차 분할 관심권이지만, VIX 역전 해소·HYG/IEF 반등·금리 피크아웃 중 최소 2개 확인 전까지는 공격적 추격을 자제하세요."
    elif s1_cnt == 1 and s2_cnt >= 2:
        regime_title = "🔵 조정 마무리 · 회복 시도 구간"
        regime_color = "#1d4ed8"
        regime_desc = "일부 과매도·신저가 세척이 나타나며 신용과 거시 여건이 받쳐주고 있습니다. 우량 독점주 중심의 점진적 분할 매수가 유리한 자리입니다."
    elif s1_cnt == 0 and (pc_now is not None and pc_now <= 0.65):
        regime_title = "🔴 공포 부재 · 단기 낙관 주의"
        regime_color = "#b91c1c"
        regime_desc = "투매나 헤지 쏠림이 전혀 없는 구간입니다. 신규 공격 매수보다 기존 보유 유지 및 현금 비중 관리가 우선입니다."
    else:
        regime_title = "⚪ 중립 · 방향성 탐색 구간"
        regime_color = "#57534e"
        regime_desc = "뚜렷한 항복 투매(1단계)나 극단적 과열이 아닌 중간 지대입니다. 6대 기관 지표가 한쪽으로 기울기를 기다리세요."

    cards = [
        {
            "num": "1",
            "title": "VIX 기간구조 (VIX ÷ VIX3M)",
            "value": f"{vix_ratio_now:.2f}" if vix_ratio_now is not None else "N/A",
            "rule": "≥1.03 투매 → <1.0 반전",
            "status": vix_status,
            "color": vix_col,
            "note": vix_note,
        },
        {
            "num": "2",
            "title": "하이일드 신용 (HYG ÷ IEF)",
            "value": f"{hyg_ief_now:.3f}" if hyg_ief_now is not None else "N/A",
            "rule": "20일선 상회 · 선행 반등",
            "status": cred_status,
            "color": cred_col,
            "note": cred_note,
        },
        {
            "num": "3",
            "title": "시장 폭 · 확산 (S&P 11섹터)",
            "value": f"{sectors_above_ma50}/{sectors_valid} 섹터",
            "rule": "≤3 세척 · RSP/SPY 확산",
            "status": br_status,
            "color": br_col,
            "note": br_note,
        },
        {
            "num": "4",
            "title": "NYSE 52주 신고가–신저가",
            "value": f"{str_now:+.1f}%" if str_now is not None else "N/A",
            "rule": "≤-4% 투매 · 급감 반전",
            "status": hl_status,
            "color": hl_col,
            "note": hl_note,
        },
        {
            "num": "5",
            "title": "CBOE 5일 Put/Call 비율",
            "value": f"{pc_now:.2f}" if pc_now is not None else "N/A",
            "rule": "≥0.90 항복 / ≤0.62 과열",
            "status": pc_status,
            "color": pc_col,
            "note": pc_note,
        },
        {
            "num": "6",
            "title": "거시 압박 (달러 DXY · 10년금리)",
            "value": f"{dxy_now:.1f} · {tnx_now:.2f}%" if (dxy_now and tnx_now) else "N/A",
            "rule": "동반 20일선 하회 반전",
            "status": mac_status,
            "color": mac_col,
            "note": mac_note,
        },
    ]

    return {
        "regime_title": regime_title,
        "regime_color": regime_color,
        "regime_desc": regime_desc,
        "stage1_cnt": s1_cnt,
        "stage1_hits": stage1_hits,
        "stage2_cnt": s2_cnt,
        "stage2_hits": stage2_hits,
        "cards": cards,
        "series": {
            "vix_ratio": vix_ratio_s,
            "hyg_ief": hyg_ief_s,
            "hyg_ief_ma20": hyg_ief_ma20,
            "put_call": put_call_s,
            "strength": strength_s,
            "dxy": dxy_s,
            "tnx": tnx_s,
        },
    }


def render_reversal_radar_html(radar: dict) -> str:
    """Render 2-stage Wall Street Veteran Banner + 6-card institutional indicator grid."""
    rc = radar["regime_color"]
    s1_txt = ", ".join(radar["stage1_hits"]) if radar["stage1_hits"] else "해당 없음"
    s2_txt = ", ".join(radar["stage2_hits"]) if radar["stage2_hits"] else "해당 없음"

    cards_html = []
    for c in radar["cards"]:
        cc = c["color"]
        cards_html.append(
            f'<div style="background:#f5f2ec; border:1px solid rgba(28,25,23,0.08); border-radius:16px; padding:15px 16px;">'
            f'<div style="display:flex; justify-content:space-between; align-items:center; gap:6px;">'
            f'<span style="font-size:0.78rem; font-weight:700; color:#44403c;">{c["num"]}. {c["title"]}</span>'
            f'<span style="font-size:0.71rem; font-weight:700; color:{cc}; background:{cc}14; padding:2px 8px; border-radius:999px; white-space:nowrap;">{c["status"]}</span>'
            f'</div>'
            f'<div style="display:flex; justify-content:space-between; align-items:baseline; gap:8px; margin:9px 0 5px 0;">'
            f'<span style="font-size:1.32rem; font-weight:800; color:#1c1917; white-space:nowrap; font-variant-numeric:tabular-nums;">{c["value"]}</span>'
            f'<span style="font-size:0.70rem; color:#78716c; text-align:right;">기준 {c["rule"]}</span>'
            f'</div>'
            f'<div style="font-size:0.76rem; color:#57534e; line-height:1.45;">{c["note"]}</div>'
            f'</div>'
        )

    return _compact_html(f"""
    <div class="glass-card" style="padding:20px 22px; margin-top:8px;">
      <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:12px; padding-bottom:14px; border-bottom:1px solid rgba(28,25,23,0.08);">
        <div>
          <div style="font-size:0.73rem; font-weight:700; letter-spacing:0.06em; text-transform:uppercase; color:#78716c;">Wall Street Reversal Radar · 2-Stage Bottom Engine</div>
          <div style="font-size:1.22rem; font-weight:800; color:{rc}; margin-top:3px; letter-spacing:-0.02em;">{radar['regime_title']}</div>
          <div style="font-size:0.84rem; color:#57534e; margin-top:4px; line-height:1.5;">{radar['regime_desc']}</div>
        </div>
        <div style="display:flex; gap:10px; flex-wrap:wrap;">
          <div style="background:#f5f2ec; border:1px solid rgba(28,25,23,0.08); border-radius:12px; padding:8px 13px;">
            <div style="font-size:0.70rem; font-weight:700; color:#78716c;">1단계 · 투매 세척</div>
            <div style="font-size:1.02rem; font-weight:800; color:#1c1917;">{radar['stage1_cnt']}/3 충족</div>
            <div style="font-size:0.70rem; color:#57534e;">{s1_txt}</div>
          </div>
          <div style="background:#f5f2ec; border:1px solid rgba(28,25,23,0.08); border-radius:12px; padding:8px 13px;">
            <div style="font-size:0.70rem; font-weight:700; color:#78716c;">2단계 · 반전 확인</div>
            <div style="font-size:1.02rem; font-weight:800; color:#1c1917;">{radar['stage2_cnt']}/3 충족</div>
            <div style="font-size:0.70rem; color:#57534e;">{s2_txt}</div>
          </div>
        </div>
      </div>
      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(290px, 1fr)); gap:12px; margin-top:14px;">
        {"".join(cards_html)}
      </div>
    </div>
    """)


def build_reversal_radar_charts(radar: dict) -> go.Figure:
    """2x2 Apple Studio Light institutional reversal dashboard chart."""
    ser = radar["series"]
    fig = make_subplots(
        rows=2,
        cols=2,
        horizontal_spacing=0.10,
        vertical_spacing=0.16,
        specs=[
            [{"secondary_y": False}, {"secondary_y": False}],
            [{"secondary_y": True}, {"secondary_y": True}],
        ],
        subplot_titles=(
            "① VIX / VIX3M 기간구조 (1.0↑ 백워데이션 투매)",
            "② 하이일드 신용 스마트머니 (HYG ÷ IEF · 20일선)",
            "③ CBOE 5일 Put/Call & NYSE 52주 신고가–신저가",
            "④ 거시 압박: 달러(DXY) & 미국 10년물 금리 (%)",
        ),
    )

    # (1,1) VIX / VIX3M
    vr = ser["vix_ratio"]
    if not vr.empty:
        fig.add_trace(
            go.Scatter(
                x=vr.index,
                y=vr,
                name="VIX/VIX3M",
                line=dict(color="#1c1917", width=2.1),
                hovertemplate="%{y:.3f}<extra>VIX/VIX3M</extra>",
            ),
            row=1,
            col=1,
        )
        fig.add_hline(y=1.0, line_dash="dash", line_color="#b91c1c", line_width=1.3, annotation_text=" 1.0 역전선", annotation_position="top left", annotation_font=dict(color="#b91c1c", size=10), row=1, col=1)
        vmin, vmax = float(vr.min()), float(vr.max())
        fig.update_yaxes(range=[min(0.75, vmin * 0.96), max(1.08, vmax * 1.06)], row=1, col=1)

    # (1,2) HYG / IEF
    hi = ser["hyg_ief"]
    hi20 = ser["hyg_ief_ma20"]
    if not hi.empty:
        fig.add_trace(
            go.Scatter(
                x=hi.index,
                y=hi,
                name="HYG/IEF",
                line=dict(color="#0071e3", width=2.1),
                hovertemplate="%{y:.4f}<extra>HYG/IEF</extra>",
            ),
            row=1,
            col=2,
        )
        if not hi20.dropna().empty:
            fig.add_trace(
                go.Scatter(
                    x=hi20.index,
                    y=hi20,
                    name="HYG/IEF 20일선",
                    line=dict(color="#ff9500", width=1.4, dash="dash"),
                    hovertemplate="%{y:.4f}<extra>20일선</extra>",
                ),
                row=1,
                col=2,
            )
        hmin, hmax = float(hi.min()), float(hi.max())
        hpad = max((hmax - hmin) * 0.14, 0.005)
        fig.update_yaxes(range=[hmin - hpad, hmax + hpad], row=1, col=2)

    # (2,1) Put/Call (left) + 52W High-Low Net Strength (right)
    pc = ser["put_call"].tail(130)
    st_s = ser["strength"].tail(130)
    if not pc.empty:
        fig.add_trace(
            go.Scatter(
                x=pc.index,
                y=pc,
                name="Put/Call (5D)",
                line=dict(color="#6366f1", width=2.0),
                hovertemplate="%{y:.2f}<extra>Put/Call</extra>",
            ),
            row=2,
            col=1,
            secondary_y=False,
        )
        fig.add_hline(y=0.90, line_dash="dot", line_color="rgba(21,128,61,0.7)", line_width=1.1, row=2, col=1, secondary_y=False)
        fig.update_yaxes(range=[max(0.4, float(pc.min()) * 0.92), max(0.98, float(pc.max()) * 1.06)], row=2, col=1, secondary_y=False)
    if not st_s.empty:
        fig.add_trace(
            go.Scatter(
                x=st_s.index,
                y=st_s,
                name="52주 신고-신저(%)",
                line=dict(color="#0d9488", width=1.8),
                hovertemplate="%{y:+.1f}%<extra>52주 순비율</extra>",
            ),
            row=2,
            col=1,
            secondary_y=True,
        )
        fig.update_yaxes(ticksuffix="%", row=2, col=1, secondary_y=True)

    # (2,2) DXY (left) + 10Y Treasury Yield (right)
    dxy = ser["dxy"]
    tnx = ser["tnx"]
    if not dxy.empty:
        fig.add_trace(
            go.Scatter(
                x=dxy.index,
                y=dxy,
                name="달러(DXY)",
                line=dict(color="#44403c", width=2.0),
                hovertemplate="%{y:.2f}<extra>DXY</extra>",
            ),
            row=2,
            col=2,
            secondary_y=False,
        )
        dmin, dmax = float(dxy.min()), float(dxy.max())
        dpad = max((dmax - dmin) * 0.14, 0.5)
        fig.update_yaxes(range=[dmin - dpad, dmax + dpad], row=2, col=2, secondary_y=False)
    if not tnx.empty:
        fig.add_trace(
            go.Scatter(
                x=tnx.index,
                y=tnx,
                name="미국 10년 금리(%)",
                line=dict(color="#d97706", width=2.0),
                hovertemplate="%{y:.2f}%<extra>10Y 금리</extra>",
            ),
            row=2,
            col=2,
            secondary_y=True,
        )
        tmin, tmax = float(tnx.min()), float(tnx.max())
        tpad = max((tmax - tmin) * 0.14, 0.08)
        fig.update_yaxes(range=[tmin - tpad, tmax + tpad], ticksuffix="%", row=2, col=2, secondary_y=True)

    fig.update_xaxes(automargin=True, gridcolor="rgba(0,0,0,0.04)", tickfont=dict(color="#6e6e73", size=10))
    fig.update_yaxes(automargin=True, gridcolor="rgba(0,0,0,0.05)", tickfont=dict(color="#6e6e73", size=10))
    for ann_obj in fig.layout.annotations:
        if ann_obj.font is None or ann_obj.font.color is None:
            ann_obj.font = dict(color="#1d1d1f", size=12)

    fig.update_layout(
        height=620,
        margin=dict(l=46, r=52, t=68, b=34),
        paper_bgcolor="#faf9f6",
        plot_bgcolor="#f5f2ec",
        font=dict(color="#1d1d1f", family="-apple-system, BlinkMacSystemFont, Pretendard, sans-serif", size=11),
        legend=dict(orientation="h", yanchor="bottom", y=1.04, xanchor="left", x=0.0, bgcolor="rgba(255,255,255,0)", font=dict(color="#6e6e73", size=10)),
        hovermode="x unified",
        hoverlabel=dict(bgcolor="#ffffff", bordercolor="#d2d2d7", font=dict(color="#1d1d1f", size=11)),
    )
    return fig
