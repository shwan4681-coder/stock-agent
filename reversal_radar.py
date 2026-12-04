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

RADAR_REV = "r4_dxy_ma20"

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
def load_reversal_radar_data(radar_v: str = RADAR_REV) -> dict:
    """Fetch all live Wall Street reversal indicators in 1 CNN call + 1 batched Yahoo download (~1.5s)."""
    _ = radar_v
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
        vix_status, vix_col = "🟢 공포 고비 넘김 (반등 신호)", "#15803d"
        vix_note = f"최근 10일 내 단기 공포 역전({vix_ratio_10d_max:.2f}) 찍고 1.0 아래로 진정 — 바닥 반등 확률 높음"
    elif vix_panic:
        vix_status, vix_col = "🚨 단기 공포 폭증", "#b91c1c"
        vix_note = f"당장 내일 공포({vix_now:.1f})가 3개월 뒤({vix3m_now:.1f})보다 큼 — 무서워서 던지는 구간"
    elif vix_ratio_now is not None and vix_ratio_now >= 0.95:
        vix_status, vix_col = "🟡 긴장감 커지는 중", "#b45309"
        vix_note = f"당장 공포 {vix_now:.1f} / 3개월 공포 {vix3m_now:.1f} — 1.0 돌파 여부 주시"
    else:
        vix_status, vix_col = "⚪ 평온 (정상)", "#57534e"
        vix_note = (
            f"당장 공포 {vix_now:.1f} / 3개월 공포 {vix3m_now:.1f} — 공포 투매 없는 평상시 구간"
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
        cred_status, cred_col = "🟢 채권 큰손 먼저 매수!", "#15803d"
        cred_note = f"주가는 빠지는데({spy_5d_chg:+.1f}%) 회사채가 먼저 반등({hyg_ief_5d_chg:+.2f}%) — 큰손 복귀 신호"
    elif credit_healthy:
        cred_status, cred_col = "🔵 채권 시장 안심", "#1d4ed8"
        cred_note = (
            "회사채가 20일 평균선 위에서 안정적"
            + (f" · 부도위험 금리차 {junk_spread_now:.2f}%p" if junk_spread_now is not None else "")
        )
    else:
        cred_status, cred_col = "🟠 채권 큰손 경계 중", "#c2410c"
        cred_note = (
            f"회사채가 20일 평균선 아래 (5일 {hyg_ief_5d_chg:+.2f}%)"
            + (f" · 부도위험 금리차 {junk_spread_now:.2f}%p" if junk_spread_now is not None else "")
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
    tilt_txt = f"골고루 상승 ({rsp_spy_5d:+.2f}%)" if rsp_spy_5d >= 0 else f"대형주 쏠림 ({rsp_spy_5d:+.2f}%)"
    energy_txt = ""
    if mcclellan_now is not None:
        e_lbl = "양호" if mcclellan_now >= 300 else "보통" if mcclellan_now > 0 else "침체 바닥"
        energy_txt = f" · 매수체력 {e_lbl}({mcclellan_now:,.0f})"

    if breadth_washout:
        br_status, br_col = "🚨 업종 대부분 하락 (바닥권)", "#15803d"
        br_note = f"50일선 위 업종 {sectors_above_ma50}/{sectors_valid}개뿐 — 팔 사람 다 털린 바닥권{energy_txt}"
    elif breadth_thrust:
        br_status, br_col = "🟢 전 종목 골고루 반등!", "#15803d"
        br_note = f"50일선 위 업종 {sectors_above_ma50}/{sectors_valid}개 · {tilt_txt}{energy_txt}"
    else:
        br_status, br_col = "🟡 일부 업종만 오르는 중", "#b45309"
        br_note = f"50일선 위 업종 {sectors_above_ma50}/{sectors_valid}개 · {tilt_txt}{energy_txt}"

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
        hl_status, hl_col = "🟢 최저가 종목 줄어드는 중!", "#15803d"
        hl_note = f"최근 저점({str_20d_min:+.1f}%)보다 1년 최저가 종목이 확 줄어듦 ({str_now:+.1f}%) — 바닥 다지기"
    elif lows_extreme:
        hl_status, hl_col = "🚨 1년 최저가 종목 속출", "#b91c1c"
        hl_note = f"1년 최고가보다 최저가 종목이 훨씬 많음 ({str_now:+.1f}%) — 개별주 투매 심함"
    elif str_now is not None and str_now >= 3.0:
        hl_status, hl_col = "🔵 1년 최고가 종목 우세", "#1d4ed8"
        hl_note = f"1년 최고가 종목이 많음 ({str_now:+.1f}%) — 건강한 상승장"
    else:
        hl_status, hl_col = "⚪ 보통 수준", "#57534e"
        hl_note = f"1년 최고가–최저가 차이 {str_now:+.1f}% (0%보다 아래면 하락 종목 우세)" if str_now is not None else "데이터 수신 대기"

    # ---- Indicator 5: CBOE 5-Day Equity Put/Call Ratio ----
    pc_now = float(put_call_s.iloc[-1]) if not put_call_s.empty else None
    pc_capitulation = pc_now is not None and pc_now >= 0.90
    if pc_capitulation:
        pc_status, pc_col = "🟢 하락 베팅 포화 (반등 임박)", "#15803d"
        pc_note = f"최근 5일 평균 {pc_now:.2f} — 다들 하락에 걸어 더 팔 사람이 줄어든 반등 구간"
    elif pc_now is not None and pc_now >= 0.78:
        pc_status, pc_col = "🟡 하락 걱정 늘어나는 중", "#b45309"
        pc_note = f"최근 5일 평균 {pc_now:.2f} — 하락 대비 매수 증가 (0.90 넘으면 공포 정점)"
    elif pc_now is not None and pc_now <= 0.62:
        pc_status, pc_col = "🔴 상승 쏠림 (단기 과열)", "#b91c1c"
        pc_note = f"최근 5일 평균 {pc_now:.2f} — 다들 오른다고 흥분한 상태, 눌림 주의"
    else:
        pc_status, pc_col = "⚪ 균형 상태", "#57534e"
        pc_note = f"최근 5일 평균 {pc_now:.2f} (0.90↑ 공포 바닥 / 0.62↓ 과열)" if pc_now is not None else "데이터 수신 대기"

    # ---- Indicator 6: Macro Peak-Out (DXY + US 10Y Treasury Yield + Safe-Haven Rotation) ----
    dxy_now = float(dxy_s.iloc[-1]) if not dxy_s.empty else None
    dxy_ma20 = float(dxy_s.rolling(20).mean().iloc[-1]) if len(dxy_s) >= 20 else dxy_now
    tnx_now = float(tnx_s.iloc[-1]) if not tnx_s.empty else None
    tnx_ma20 = float(tnx_s.rolling(20).mean().iloc[-1]) if len(tnx_s) >= 20 else tnx_now
    sh_now = float(safe_haven_s.iloc[-1]) if not safe_haven_s.empty else None

    dxy_cooling = dxy_now is not None and dxy_ma20 is not None and dxy_now < dxy_ma20
    tnx_cooling = tnx_now is not None and tnx_ma20 is not None and tnx_now < tnx_ma20
    macro_peakout = dxy_cooling and tnx_cooling
    ma_detail = (
        f"달러 {dxy_now:.1f}(20일선 {dxy_ma20:.1f}) · 10년 금리 {tnx_now:.2f}%(20일선 {tnx_ma20:.2f}%)"
        if (dxy_now and dxy_ma20 and tnx_now and tnx_ma20)
        else ""
    )
    if macro_peakout:
        mac_status, mac_col = "🟢 달러·금리 둘 다 내려감!", "#15803d"
        mac_note = f"{ma_detail} — 둘 다 20일선 아래, 천장 열림"
    elif dxy_cooling or tnx_cooling:
        which = "달러" if dxy_cooling else "10년 금리"
        mac_status, mac_col = f"🟡 {which} 먼저 진정", "#b45309"
        mac_note = f"{ma_detail} — 나머지 하나도 20일선 아래면 호재"
    else:
        mac_status, mac_col = "🔴 달러·금리 둘 다 강세 압박", "#b91c1c"
        mac_note = (
            f"{ma_detail} — 둘 다 20일선 위, 기술주 부담"
            if ma_detail
            else "데이터 수신 대기"
        )

    # ---- Veteran 2-Stage Synthesis ----
    # Stage 1: Capitulation / Fear Washout (max 3)
    stage1_hits = []
    if vix_panic or vix_unwound:
        stage1_hits.append("단기 공포 역전")
    if breadth_washout or lows_extreme:
        stage1_hits.append("최저가 종목 급증")
    if pc_capitulation or (sh_now is not None and sh_now <= -5.0):
        stage1_hits.append("하락 베팅 쏠림")

    # Stage 2: Reversal Confirmation (max 3)
    stage2_hits = []
    if vix_unwound:
        stage2_hits.append("단기 공포 진정")
    if credit_divergence or credit_healthy:
        stage2_hits.append("채권 큰손 안심")
    if macro_peakout or lows_improving or breadth_thrust:
        stage2_hits.append("금리·최저가·업종 회복")

    s1_cnt = len(stage1_hits)
    s2_cnt = len(stage2_hits)

    if s1_cnt >= 2 and s2_cnt >= 2:
        regime_title = "🟢 충분히 떨어진 뒤 진짜 반등 신호 포착!"
        regime_color = "#15803d"
        regime_desc = "무서워서 던질 물량이 꽤 소화됐고, 공포 진정·채권 큰손·내부 지표도 돌아서고 있습니다. 가짜 반등일 가능성이 낮아 준비한 현금을 2~3번에 나눠 담기 좋은 자리입니다."
    elif s1_cnt >= 2 and s2_cnt <= 1:
        regime_title = "🟡 공포 하락 진행 중 (반등 확인 대기)"
        regime_color = "#b45309"
        regime_desc = "충분히 많이 떨어져 1차 소액 진입은 가능하지만, 아직 반등 확인 신호가 부족합니다. 몰빵하지 말고 2단계 반등 신호가 켜질 때까지 현금을 아껴두세요."
    elif s1_cnt == 1 and s2_cnt >= 2:
        regime_title = "🔵 조정 마무리 · 회복 시도 중"
        regime_color = "#1d4ed8"
        regime_desc = "일부 과매도가 나온 뒤 채권 시장과 내부 지표가 받쳐주고 있습니다. 우량 독점주나 지수 ETF를 천천히 분할 매수하기 무난한 자리입니다."
    elif s1_cnt == 0 and (pc_now is not None and pc_now <= 0.65):
        regime_title = "🔴 공포 없음 · 단기 과열 주의"
        regime_color = "#b91c1c"
        regime_desc = "시장에 경계심이 거의 없는 낙관 구간입니다. 따라 사지 말고 기존 보유 종목을 즐기면서 다음 조정 때 쓸 현금을 모아두세요."
    else:
        regime_title = "⚪ 평범한 중립 구간 (관망)"
        regime_color = "#57534e"
        regime_desc = "큰 폭락 바닥도, 심한 과열도 아닌 중간 지대입니다. 무리해서 매매하지 말고 신호가 뚜렷해질 때까지 지켜보세요."

    cards = [
        {
            "num": "1",
            "title": "단기 공포 역전 (VIX ÷ 3개월 VIX)",
            "value": f"{vix_ratio_now:.2f}" if vix_ratio_now is not None else "N/A",
            "rule": "1.03↑ 폭증 → 1.0↓ 반등",
            "status": vix_status,
            "color": vix_col,
            "note": vix_note,
            "guide": "당장 내일 공포 ÷ 3개월 뒤 공포입니다. 1.0 위로 치솟았다가 다시 1.0 아래로 내려오면 큰 공포 고비를 넘긴 반등 신호입니다.",
        },
        {
            "num": "2",
            "title": "채권 큰손 심리 (회사채 ÷ 국채)",
            "value": f"{hyg_ief_now:.3f}" if hyg_ief_now is not None else "N/A",
            "rule": "20일선 위면 안심",
            "status": cred_status,
            "color": cred_col,
            "note": cred_note,
            "guide": "채권 큰손들이 안심하면 위험한 회사채를 다시 삽니다. 20일선 위로 올라오거나 주가보다 먼저 반등하면 안심 신호입니다.",
        },
        {
            "num": "3",
            "title": "전체 업종 건강도 (미국 11개 업종)",
            "value": f"{sectors_above_ma50}/{sectors_valid} 업종",
            "rule": "3개↓ 바닥 · 골고루 상승",
            "status": br_status,
            "color": br_col,
            "note": br_note,
            "guide": "미국 11개 산업 중 몇 개가 버티는지 봅니다. 3개 이하로 무너지면 과매도 바닥, 전 종목이 골고루 오르면 건강한 반등입니다.",
        },
        {
            "num": "4",
            "title": "1년 최저가 종목 비율 (NYSE)",
            "value": f"{str_now:+.1f}%" if str_now is not None else "N/A",
            "rule": "-4%↓ 투매 · 올라오면 반등",
            "status": hl_status,
            "color": hl_col,
            "note": hl_note,
            "guide": "1년 최고가 종목 수에서 최저가 종목 수를 뺀 비율입니다. -4% 이하로 꺾였다가 다시 올라오면 개별주 바닥 다지기 신호입니다.",
        },
        {
            "num": "5",
            "title": "하락 베팅 비율 (풋 ÷ 콜)",
            "value": f"{pc_now:.2f}" if pc_now is not None else "N/A",
            "rule": "0.90↑ 바닥 / 0.62↓ 과열",
            "status": pc_status,
            "color": pc_col,
            "note": pc_note,
            "guide": "하락 보험(풋) ÷ 상승 베팅(콜) 비율입니다. 0.90 이상이면 다들 무서워해 반등 임박, 0.62 이하면 단기 과열 주의 구간입니다.",
        },
        {
            "num": "6",
            "title": "달러(DXY) · 미국 10년 금리",
            "value": f"{dxy_now:.1f} · {tnx_now:.2f}%" if (dxy_now and tnx_now) else "N/A",
            "rule": "둘 다 20일선 아래면 호재",
            "status": mac_status,
            "color": mac_col,
            "note": mac_note,
            "guide": "미국 주식을 짓누르는 두 개의 천장입니다. 달러와 10년 금리가 둘 다 20일선 아래로 꺾이면 기술주 반등에 큰 호재입니다.",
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
        guide_html = (
            f'<div style="font-size:0.73rem; color:#78716c; line-height:1.45; margin-top:7px; padding-top:7px; border-top:1px dashed rgba(28,25,23,0.10);">'
            f'💡 {c["guide"]}</div>'
            if c.get("guide")
            else ""
        )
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
            f'<div style="font-size:0.77rem; font-weight:600; color:#292524; line-height:1.45;">{c["note"]}</div>'
            f'{guide_html}'
            f'</div>'
        )

    return _compact_html(f"""
    <div class="glass-card" style="padding:20px 22px; margin-top:8px;">
      <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:12px; padding-bottom:14px; border-bottom:1px solid rgba(28,25,23,0.08);">
        <div>
          <div style="font-size:0.73rem; font-weight:700; letter-spacing:0.04em; color:#78716c;">월가 바닥 · 반등 감지기 (2단계 체크)</div>
          <div style="font-size:1.22rem; font-weight:800; color:{rc}; margin-top:3px; letter-spacing:-0.02em;">{radar['regime_title']}</div>
          <div style="font-size:0.84rem; color:#57534e; margin-top:4px; line-height:1.5;">{radar['regime_desc']}</div>
        </div>
        <div style="display:flex; gap:10px; flex-wrap:wrap;">
          <div style="background:#f5f2ec; border:1px solid rgba(28,25,23,0.08); border-radius:12px; padding:8px 13px;">
            <div style="font-size:0.70rem; font-weight:700; color:#78716c;">1단계 · 충분히 떨어졌나?</div>
            <div style="font-size:1.02rem; font-weight:800; color:#1c1917;">{radar['stage1_cnt']}/3 충족</div>
            <div style="font-size:0.70rem; color:#57534e;">{s1_txt}</div>
          </div>
          <div style="background:#f5f2ec; border:1px solid rgba(28,25,23,0.08); border-radius:12px; padding:8px 13px;">
            <div style="font-size:0.70rem; font-weight:700; color:#78716c;">2단계 · 진짜 반등 시작됐나?</div>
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
            "① 단기 공포 역전 (VIX ÷ 3개월 VIX · 1.0↑ 공포 폭증)",
            "② 채권 큰손 심리 (회사채 ÷ 국채 · 20일선 위면 안심)",
            "③ 하락 베팅 비율 (0.9↑ 바닥) & 1년 최저가 비율",
            "④ 달러(DXY) & 미국 10년 금리 · 20일선 (아래로 꺾이면 호재)",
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

    # (2,2) DXY (left) + 10Y Treasury Yield (right) with 20-day MAs
    dxy = ser["dxy"]
    tnx = ser["tnx"]
    if not dxy.empty:
        dxy_20 = dxy.rolling(20).mean()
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
        if not dxy_20.dropna().empty:
            fig.add_trace(
                go.Scatter(
                    x=dxy_20.index,
                    y=dxy_20,
                    name="DXY 20일선",
                    line=dict(color="#78716c", width=1.4, dash="dash"),
                    hovertemplate="%{y:.2f}<extra>DXY 20일선</extra>",
                ),
                row=2,
                col=2,
                secondary_y=False,
            )
        dmin, dmax = float(dxy.min()), float(dxy.max())
        dpad = max((dmax - dmin) * 0.14, 0.5)
        fig.update_yaxes(range=[dmin - dpad, dmax + dpad], row=2, col=2, secondary_y=False)
    if not tnx.empty:
        tnx_20 = tnx.rolling(20).mean()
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
        if not tnx_20.dropna().empty:
            fig.add_trace(
                go.Scatter(
                    x=tnx_20.index,
                    y=tnx_20,
                    name="10년 금리 20일선",
                    line=dict(color="#f59e0b", width=1.5, dash="dot"),
                    hovertemplate="%{y:.2f}%<extra>10Y 20일선</extra>",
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
