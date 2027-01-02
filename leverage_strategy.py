"""⚖️ 내 전략 tab: weekly QQQM 80 : QLD 20 auto-buy plan + backtests.

Rule (buy only, never sell, no weight tracking):
  - every week, whatever the buy index says -> 80% QQQM + 20% QLD, all done by the broker's recurring auto-buy
  - buy-index score >= 70 -> phone alert to pick individual stocks with spare cash; the 8:2 auto-buy keeps running
s8 replaced the s7 rule (QLD only at 70+, QQQM otherwise) so that nothing has to be switched by hand. Over 2007~2026 the two
came out about the same: 21.7% vs 22.0% a year, account drawdown -49% vs -48%. The s7 rule stays as a backtest comparison.
Backtests buy on the first trading day of each week and use QQQ prices for the 1x leg (QQQM tracks the same index, launched 2020-10).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf

from ui_components import _compact_html

STRATEGY_REV = "s9_double_check"

ASSETS = ("QQQ", "QLD", "USD")
LABEL = {"QQQ": "QQQM", "QLD": "QLD", "USD": "USD"}
ASSET_NAMES = {"QQQ": "QQQM · 나스닥100 1배", "QLD": "QLD · 나스닥100 2배", "USD": "USD · 반도체 2배"}
ASSET_COLORS = {"QQQ": "#1d4ed8", "QLD": "#7c3aed", "USD": "#c2410c"}
DATA_MODES = {"실제 ETF (2007~)": "actual", "지수로 재현 (1994~, 닷컴 붕괴 포함)": "synthetic"}
REBAL_MODES = {
    "안 함 (팔지 않음)": "none",
    "상한선: QLD·USD가 목표 +15%p 넘으면 복원": "cap",
    "1년에 한 번 복원": "annual",
}
CAP_EXTRA = 0.15

WEEKS_PER_YEAR = 365.25 / 7

MY_NAME = "내 전략 (매주 8:2)"
MY_SPLIT = (0.8, 0.2, 0.0)  # QQQM, QLD, USD: the same every week, whatever the index says
STOCK_ALERT_SCORE = 70  # at or above this the phone alert says it is time to pick individual stocks (strong_buy_alert.py)

OLD_NAME = "70점 전환 (이전 전략)"
FEAR_THRESHOLD = 70  # previous rule, comparison only: QLD in weeks scoring 70+, QQQM otherwise
FEAR_SPLIT = (0.0, 1.0, 0.0)  # QQQM, QLD, USD
CUSTOM_NAME = "다른 비율"

# Reconstruction cost model: L x (index + dividend) - (L-1) x T-bill - fund fee.
# Checked against actual funds: 2x NDX vs QLD +0.5%p/yr, 3x NDX vs TQQQ +0.8%p/yr,
# 2x SOX vs USD -2.4%p/yr (USD tracks a different semiconductor index).
DIV_NDX, DIV_SOX = 0.007, 0.010
FEE_1X, FEE_LEV = 0.0020, 0.0095

STRAT_COLORS = {MY_NAME: "#15803d", "QQQM 100%": "#1d4ed8", OLD_NAME: "#be185d", CUSTOM_NAME: "#7c3aed", "QLD 100%": "#a855f7", "USD 100%": "#c2410c"}

CHART_LAYOUT = dict(
    paper_bgcolor="#faf9f6",
    plot_bgcolor="#f5f2ec",
    font=dict(color="#1c1917", family="-apple-system, BlinkMacSystemFont, Pretendard, sans-serif", size=12),
    hoverlabel=dict(bgcolor="#faf9f6", bordercolor="#d6d3d1", font=dict(color="#1c1917", size=12)),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0.0, bgcolor="rgba(250,249,246,0)", font=dict(color="#57534e", size=12)),
    margin=dict(l=10, r=10, t=64, b=10),
    hovermode="x unified",
)


# ---------------------------------------------------------------- data
def _history(symbol: str, start: str) -> pd.Series:
    s = yf.Ticker(symbol).history(start=start, interval="1d", auto_adjust=True)["Close"].dropna()
    if getattr(s.index, "tz", None) is not None:
        s.index = s.index.tz_localize(None)
    s.index = pd.to_datetime(s.index).normalize()
    return s[~s.index.duplicated()].astype(float)


def _synthetic(index_px: pd.Series, lev: float, div: float, tbill_pct: pd.Series) -> pd.Series:
    r = index_px.pct_change().fillna(0.0)
    cash = tbill_pct.reindex(tbill_pct.index.union(index_px.index)).ffill().reindex(index_px.index).fillna(3.0) / 100.0 / 252.0
    if lev <= 1.0:
        growth = 1.0 + r + div / 252.0 - FEE_1X / 252.0
    else:
        growth = 1.0 + lev * (r + div / 252.0) - (lev - 1.0) * cash - FEE_LEV / 252.0
    return growth.cumprod()


@st.cache_data(ttl=21600, show_spinner=False)
def load_strategy_prices(mode: str = "actual", rev: str = STRATEGY_REV) -> pd.DataFrame:
    """Daily total-return price paths for QQQ / QLD / USD (actual ETFs or index reconstruction)."""
    if mode == "actual":
        return pd.DataFrame({sym: _history(sym, "2007-01-01") for sym in ASSETS}).dropna()
    ndx = _history("^NDX", "1993-01-01")
    sox = _history("^SOX", "1993-01-01")
    irx = _history("^IRX", "1993-01-01")
    common = ndx.index.intersection(sox.index)
    ndx, sox = ndx.reindex(common), sox.reindex(common)
    df = pd.DataFrame(
        {
            "QQQ": _synthetic(ndx, 1.0, DIV_NDX, irx),
            "QLD": _synthetic(ndx, 2.0, DIV_NDX, irx),
            "USD": _synthetic(sox, 2.0, DIV_SOX, irx),
        }
    )
    return df.loc["1994-06-01":].dropna()


@st.cache_data(ttl=3600, show_spinner=False)
def load_score_history(rev: str = STRATEGY_REV) -> pd.Series:
    """Daily v3 buy-index score history (NASDAQ Composite based, same model as the live index)."""
    from backtest_view import run_buy_index_backtest

    return run_buy_index_backtest("nq_55y")["df"]["Score"].astype(float)


def _prev_scores(idx: pd.DatetimeIndex, score: pd.Series) -> np.ndarray:
    """Score known before each trading day's purchase (previous trading day's value)."""
    s = score.reindex(score.index.union(idx)).ffill().reindex(idx)
    return s.shift(1).bfill().to_numpy(dtype=float)


# ---------------------------------------------------------------- rules
def plan_weekly_buy(weekly: float) -> np.ndarray:
    """This week's purchase in won, one value per asset."""
    return np.asarray(MY_SPLIT, dtype=float) * weekly


def _index_buy_weights(scores: np.ndarray, split: tuple[float, float, float] = FEAR_SPLIT) -> np.ndarray:
    """Previous rule, one row per score: `split` at 70+, QQQM otherwise."""
    fear = np.asarray(scores, dtype=float) >= FEAR_THRESHOLD
    w = np.zeros((len(fear), 3))
    w[~fear, 0] = 1.0
    w[fear] = split
    return w


# ---------------------------------------------------------------- simulation
def _week_starts(idx: pd.DatetimeIndex) -> np.ndarray:
    """True on the first trading day of each Monday-Sunday week (the weekly buy day)."""
    per = idx.to_period("W-SUN")
    return np.r_[True, per[1:] != per[:-1]]


def _buy_only_result(idx: pd.DatetimeIndex, px: np.ndarray, buy: np.ndarray, ws: np.ndarray, weekly: float, note: str) -> dict:
    """Buy-only path in closed form: units = running sum of (amount / price); nothing is ever sold."""
    hold = np.cumsum(buy / px, axis=0) * px
    tot = hold.sum(axis=1)
    return {"value": pd.Series(tot, index=idx), "invested": pd.Series(np.cumsum(ws) * weekly, index=idx),
            "weights": pd.DataFrame(hold / tot[:, None], index=idx, columns=list(ASSETS)), "note": note}


def simulate_fixed(prices: pd.DataFrame, weights: tuple[float, float, float], rebalance: str, weekly: float) -> dict:
    """Buy `weekly` on the first trading day of each week split by target weights; rebalance per rule."""
    w = np.asarray(weights, dtype=float)
    w = w / w.sum()
    px = prices[list(ASSETS)].to_numpy(dtype=float)
    idx = prices.index
    ws = _week_starts(idx)
    if rebalance == "none":
        return _buy_only_result(idx, px, np.where(ws[:, None], weekly * w, 0.0), ws, weekly, "매도 0회")
    new_year = np.zeros(len(idx), dtype=bool)
    new_year[ws] = ~idx.year[ws].duplicated()  # first buy of each calendar year
    lev = np.array([False, True, True])
    units = np.zeros(3)
    invested = 0.0
    values, inv, wts = np.empty(len(idx)), np.empty(len(idx)), np.empty((len(idx), 3))
    n_rebal = 0
    started = False
    for i in range(len(idx)):
        p = px[i]
        if ws[i]:
            units += weekly * w / p
            invested += weekly
            hold = units * p
            tot = hold.sum()
            need = (rebalance == "annual" and new_year[i] and started) or (
                rebalance == "cap" and bool(np.any((hold / tot - w)[lev] > CAP_EXTRA))
            )
            if need:
                units = w * tot / p
                n_rebal += 1
            started = True
        hold = units * p
        tot = hold.sum()
        values[i], inv[i], wts[i] = tot, invested, hold / tot
    return {"value": pd.Series(values, index=idx), "invested": pd.Series(inv, index=idx),
            "weights": pd.DataFrame(wts, index=idx, columns=list(ASSETS)), "note": f"리밸런싱 {n_rebal}회"}


def simulate_index(prices: pd.DataFrame, score_prev: np.ndarray, weekly: float, split: tuple[float, float, float] = FEAR_SPLIT) -> dict:
    """Previous rule, buy-only: QQQM normally, `split` (QQQM, QLD, USD) in weeks scoring >= 70."""
    px = prices[list(ASSETS)].to_numpy(dtype=float)
    idx = prices.index
    ws = _week_starts(idx)
    buy = np.where(ws[:, None], weekly * _index_buy_weights(score_prev, split), 0.0)
    fear = int((ws & (np.asarray(score_prev, dtype=float) >= FEAR_THRESHOLD)).sum())
    return _buy_only_result(idx, px, buy, ws, weekly, f"QLD로 바꾼 주 {fear}번 · 매도 0회")


def _irr(buy_dates: pd.DatetimeIndex, amount: float, final: float, end) -> float:
    t = np.array([(d - buy_dates[0]).days / 365.25 for d in buy_dates] + [(end - buy_dates[0]).days / 365.25])
    f = np.array([-amount] * len(buy_dates) + [final])
    lo, hi = -0.99, 5.0
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if np.sum(f / (1.0 + mid) ** t) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def _weekly_irr(n_weeks: int, final: np.ndarray) -> np.ndarray:
    """Annualized IRR per window: 1 unit bought at each of `n_weeks` week starts, valued one week after the last buy."""
    lo, hi = np.full(final.shape, -0.05), np.full(final.shape, 0.05)
    for _ in range(60):
        mid = (lo + hi) / 2.0
        r = np.where(np.abs(mid) < 1e-10, 1e-10, mid)
        high = (1.0 + r) * ((1.0 + r) ** n_weeks - 1.0) / r > final
        hi, lo = np.where(high, mid, hi), np.where(high, lo, mid)
    return (1.0 + (lo + hi) / 2.0) ** WEEKS_PER_YEAR - 1.0


def summarize(sim: dict, weekly: float) -> dict:
    v, inv = sim["value"], sim["invested"]
    final, invested = float(v.iloc[-1]), float(inv.iloc[-1])
    return {
        "final": final,
        "invested": invested,
        "multiple": final / invested,
        "irr": _irr(v.index[_week_starts(v.index)], weekly, final, v.index[-1]),
        "mdd": float((v / v.cummax() - 1.0).min()),
        "worst_vs_invested": float((v / inv - 1.0).min()),
        "from_peak": float(v.iloc[-1] / v.max() - 1.0),
        "lev_now": float(sim["weights"].iloc[-1][["QLD", "USD"]].sum()),
        "note": sim["note"],
    }


@st.cache_data(ttl=21600, show_spinner=False)
def run_strategies(mode: str, start_year: int, specs: tuple, weekly: float, rev: str = STRATEGY_REV) -> dict:
    """specs: ((name, "index", fear split) | (name, "fixed", (weights, rebalance)), ...).

    The split is an argument (not a global) so a rule change also changes the cache key.
    """
    prices = load_strategy_prices(mode).loc[f"{start_year}-01-01":]
    out = {}
    for name, kind, params in specs:
        if kind == "index":
            sim = simulate_index(prices, _prev_scores(prices.index, load_score_history()), weekly, params)
        else:
            sim = simulate_fixed(prices, params[0], params[1], weekly)
        out[name] = {"sim": sim, "stats": summarize(sim, weekly)}
    return out


@st.cache_data(ttl=21600, show_spinner=False)
def rolling_window_stats(mode: str, specs: tuple, years: int, rev: str = STRATEGY_REV) -> dict:
    """Weekly DCA over every `years`-long window (start each week): final wealth vs QQQM 100%."""
    prices = load_strategy_prices(mode)
    ws = _week_starts(prices.index)
    wp = prices.loc[ws, list(ASSETS)]
    P = wp.to_numpy(dtype=float)
    n_w = round(years * WEEKS_PER_YEAR)
    n_win = len(P) - n_w
    if n_win <= 0:
        return {}
    G = P[1:] / P[:-1]
    new_year = ~wp.index.year.duplicated()  # first buy of each calendar year
    need_score = any(kind == "index" for _, kind, _ in specs)
    sc = _prev_scores(prices.index, load_score_history())[ws] if need_score else None
    lev = np.array([False, True, True])
    starts = np.arange(n_win)

    def buy_only_finals(wm: np.ndarray) -> np.ndarray:
        # final_i = sum_a P[i+n, a] * sum_{k<n} wm[i+k, a] / P[i+k, a]  (closed form via prefix sums; nothing is sold)
        s = np.vstack([np.zeros((1, 3)), np.cumsum(wm / P, axis=0)])
        return (P[starts + n_w] * (s[starts + n_w] - s[starts])).sum(axis=1)

    def rebalanced_finals(w: np.ndarray, rule: str) -> np.ndarray:
        hold = np.zeros((n_win, 3))  # all windows side by side, one week per step
        for k in range(n_w):
            hold = hold + w
            tot = hold.sum(axis=1, keepdims=True)
            if rule == "annual":
                need = new_year[starts + k] & (k > 0)
            else:
                need = ((hold / tot - w)[:, lev] > CAP_EXTRA).any(axis=1)
            hold = np.where(need[:, None], w * tot, hold) * G[starts + k]
        return hold.sum(axis=1)

    def finals(kind: str, params) -> np.ndarray:
        if kind == "index":
            return buy_only_finals(_index_buy_weights(sc, params))
        w = np.asarray(params[0], dtype=float)
        w = w / w.sum()
        if params[1] == "none":
            return buy_only_finals(np.broadcast_to(w, P.shape))
        return rebalanced_finals(w, params[1])

    base = finals("fixed", ((1.0, 0.0, 0.0), "none"))
    base_irr = _weekly_irr(n_w, base)
    out = {"n": n_win}
    for name, kind, params in specs:
        if name == "QQQM 100%":
            continue
        vals = finals(kind, params)
        ratio = vals / base
        out[name] = {"win": float(np.mean(ratio > 1.0005)), "median": float(np.median(ratio)),
                     "worst": float(ratio.min()), "best": float(ratio.max()),
                     "irr_diff": float(np.median(_weekly_irr(n_w, vals) - base_irr))}
    return out


# ---------------------------------------------------------------- rendering helpers
def _won(x: float) -> str:
    if abs(x) >= 1e8:
        return f"{x / 1e8:,.2f}억"
    return f"{x / 1e4:,.0f}만"


def _buy_won(x: float) -> str:
    """Purchase amount: in 만원 when it is a whole number, otherwise in won."""
    won = round(x)
    return f"{won // 10_000:,}만원" if won % 10_000 == 0 else f"{won:,}원"


def _split_text(split: tuple[float, float, float]) -> str:
    return " · ".join(f"{LABEL[a]} {split[k] * 100:.0f}%" for k, a in enumerate(ASSETS) if split[k] > 0)


def render_rule_card() -> str:
    rows = [
        ("매주 (증권사 자동매수)", _split_text(MY_SPLIT), "#15803d"),
        (f"매수지수 {STOCK_ALERT_SCORE}점 이상 (휴대폰 알림)", "여윳돈으로 개별 주식 담기", "#7c3aed"),
    ]
    body = "".join(
        f'<tr style="border-bottom:1px solid rgba(28,25,23,0.07);"><td style="padding:9px 8px; font-weight:600; color:#1c1917;">{a}</td>'
        f'<td style="padding:9px 8px; font-weight:700; color:{c};">{b}</td></tr>'
        for a, b, c in rows
    )
    return _compact_html(
        '<div class="glass-card" style="padding:18px 20px; margin-bottom:14px;">'
        '<div style="font-weight:800; font-size:0.98rem; color:#1c1917; margin-bottom:4px;">🎯 내 전략 (매주 8:2 자동매수 · 매도 없음)</div>'
        '<div style="font-size:0.8rem; color:#57534e; margin-bottom:10px;">매주 같은 금액을 자동매수로 걸어두면 됩니다. 매수지수가 몇 점이든 비율은 그대로 두고, 산 것은 팔지 않습니다.</div>'
        '<table style="width:100%; border-collapse:collapse; font-size:0.86rem;">'
        '<thead><tr style="border-bottom:1px solid rgba(28,25,23,0.12); color:#78716c; font-size:0.75rem;">'
        '<th style="padding:7px 8px; text-align:left;">언제</th><th style="padding:7px 8px; text-align:left;">살 것</th></tr></thead>'
        f'<tbody>{body}</tbody></table></div>'
    )


def render_status_card(score: float, grade: str, color: str, buy: np.ndarray, weekly_man: int, live: bool) -> str:
    buys = " · ".join(f"<b>{LABEL[a]}</b> {_buy_won(buy[k])}" for k, a in enumerate(ASSETS) if buy[k] > 0.5)
    if score >= STOCK_ALERT_SCORE:
        headline = f"{STOCK_ALERT_SCORE}점 이상 · 지금은 <b>개별 주식을 담을 때</b>입니다"
        sub = "여윳돈으로 삽니다. 후보는 👑 주식발굴 탭에서 확인하세요. QQQM · QLD 자동매수는 그대로 둡니다."
    else:
        headline = "이번 주도 <b>8:2 그대로</b> 삽니다"
        sub = f"개별 주식 알림까지 {STOCK_ALERT_SCORE - score:.0f}점 남음 — {STOCK_ALERT_SCORE}점 이상이 되면 휴대폰으로 알려드립니다."
    src = "실시간 매수지수" if live else "직접 입력한 점수"
    return _compact_html(
        f'<div class="glass-card" style="padding:18px 22px; margin:6px 0 14px 0; border-left:5px solid {color};">'
        f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">'
        f'<div><div style="font-size:0.75rem; font-weight:700; color:#78716c;">📍 지금 상태 ({src})</div>'
        f'<div style="font-size:1.6rem; font-weight:800; color:{color}; font-variant-numeric:tabular-nums;">{score:.0f}점 <span style="font-size:0.95rem;">{grade}</span></div></div>'
        f'<div style="text-align:right;"><div style="font-size:0.75rem; font-weight:700; color:#78716c;">이번 주 {weekly_man:,}만원 매수</div>'
        f'<div style="font-size:1.0rem; color:#1c1917;">{buys}</div></div></div>'
        f'<div style="font-size:0.95rem; color:#1c1917; margin-top:10px;">{headline}</div>'
        f'<div style="font-size:0.8rem; color:#57534e; margin-top:3px;">{sub}</div></div>'
    )


# ---------------------------------------------------------------- tax reference (shown collapsed at the bottom of the page)
# Korean tax rules as of 2026-12; re-check when the tax law changes.
TAX_RULES_ASOF = "2026년 12월"


def _isa_extend_vs_cycle(r: float, years: int = 20, contrib_years: int = 5) -> tuple[float, float, float]:
    """After-tax wealth (만원) of 2,000/yr for `contrib_years` years: one extended ISA vs 3-year cycles into 연금저축.

    ISA 일반형: 200 tax-free then 9.9% on the account's whole-period gain. Transfer within 60 days adds 10% (max 300) to
    the credit base (13.2% refund, reinvested). Pension: uncredited principal tax-free, the rest at 5.5% or 16.5%.
    """
    free, isa_tax, credit = 200.0, 0.099, 0.132
    isa = isa_c = 0.0
    for y in range(years):
        if y < contrib_years:
            isa += 2000.0
            isa_c += 2000.0
        isa *= 1.0 + r
    extend = isa - isa_tax * max(0.0, isa - isa_c - free)

    def cycle(pen_tax: float) -> float:
        isa = isa_c = pen = pen_free = 0.0
        for y in range(years):
            if y < contrib_years:
                isa += 2000.0
                isa_c += 2000.0
            isa *= 1.0 + r
            pen *= 1.0 + r
            if ((y + 1) % 3 == 0 or y == years - 1) and isa > 0:
                proceeds = isa - isa_tax * max(0.0, isa - isa_c - free)
                base = min(0.1 * proceeds, 300.0)
                pen += proceeds + base * credit
                pen_free += proceeds - base + base * credit
                isa = isa_c = 0.0
        return pen - pen_tax * (pen - pen_free)

    return extend, cycle(0.055), cycle(0.165)


def render_isa_compare_html() -> str:
    rows = []
    for r in (0.07, 0.10, 0.13):
        ext, lo, hi = _isa_extend_vs_cycle(r)
        rows.append(
            '<tr style="border-bottom:1px solid rgba(28,25,23,0.07); font-variant-numeric:tabular-nums;">'
            f'<td style="padding:8px 6px; color:#57534e;">연 {r * 100:.0f}%</td>'
            f'<td style="padding:8px 6px; text-align:right; white-space:nowrap; font-weight:800; color:#1d4ed8;">{ext / 1e4:.2f}억</td>'
            f'<td style="padding:8px 6px; text-align:right; white-space:nowrap;">{lo / 1e4:.2f}억 <span style="color:#15803d; font-size:0.74rem;">({(lo / ext - 1) * 100:+.1f}%)</span></td>'
            f'<td style="padding:8px 6px; text-align:right; white-space:nowrap;">{hi / 1e4:.2f}억 <span style="color:#b91c1c; font-size:0.74rem;">({(hi / ext - 1) * 100:+.1f}%)</span></td></tr>'
        )
    head = "".join(
        f'<th style="padding:7px 6px; text-align:{"left" if i == 0 else "right"};">{h}</th>'
        for i, h in enumerate(["나스닥 수익률", "계속 연장", "3년 해지 · 연금세 5.5%", "3년 해지 · 연금세 16.5%"])
    )
    return _compact_html(
        '<div style="font-size:0.8rem; color:#57534e; margin-bottom:6px;">1억(연 2,000만원 × 5년)을 20년 굴린 뒤 세후 금액 · '
        '3년 해지는 만기마다 연금저축으로 옮기는 경우</div>'
        '<div style="overflow-x:auto;"><table style="width:100%; border-collapse:collapse; font-size:0.83rem;">'
        f'<thead><tr style="border-bottom:1px solid rgba(28,25,23,0.12); color:#78716c; font-size:0.74rem;">{head}</tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>'
        '<div style="font-size:0.8rem; color:#1c1917; margin-top:10px; line-height:1.55;">'
        '• 중간에 해지하며 9.9%를 먼저 내는 손해는 −1% 안팎으로 작아요.<br>'
        '• 승부는 연금으로 옮긴 돈을 나중에 꺼낼 때 세율이에요. 연금 900을 꾸준히 넣으면 연 1,500만원 저율 구간을 넘기 쉬워 '
        '<b>16.5% 쪽이 현실적</b> → <b>ISA는 계속 연장</b>이 유리해요.</div>'
    )


def render_tax_rules_html() -> str:
    rules = [
        ("세액공제", "연금저축 600 + IRP 합쳐 연 900만원까지 · 13.2% (총급여 5,500만원 이하 16.5%) · 납입은 연 1,800만원까지"),
        ("살 수 있는 것", "연금 · ISA는 국내 상장 ETF만 (QQQM 같은 해외 상장 ✕) · 연금은 레버리지 · 인버스 ✕"),
        ("IRP 70%", "나스닥 ETF 같은 위험자산은 70%까지 · 나스닥이 올라 70%를 넘으면 새 돈은 채권혼합형으로 (팔 필요는 없음)"),
        ("연금 꺼낼 때", "55세 이후 연금으로 나눠 받으면 3.3~5.5% · 과세분이 연 1,500만원을 넘으면 16.5% 분리과세(또는 종합과세) · 55세 전은 16.5%"),
        ("ISA", "3년 이상 유지 · 연 2,000만원 · 총 1억 (안 쓴 한도는 이월) · 이익 200만원(서민형 400만원) 비과세, 넘는 이익 9.9%"),
        ("ISA → 연금", "만기 60일 안에 옮기면 세액공제 한도 +300만원 (2027년부터 직전 2년 사용분 차감) · 옮긴 원금은 언제든 비과세 인출"),
        ("직투", "양도세 22% (연 250만원 공제) · 매년 12월 이익 250만원만큼 팔고 바로 다시 사면 최대 연 55만원 절세 · 국내 상장 해외 ETF를 일반 계좌에서 팔면 15.4%에 금융소득 종합과세 대상"),
        ("2027년 예정", "만 15~34세 IRP 공제율 소득 무관 16.5% · '생산적 금융 ISA' 신설 (국내 투자 대상, 나스닥 ETF는 해당 없음)"),
    ]
    items = "".join(
        '<div style="display:flex; gap:10px; padding:7px 0; border-bottom:1px solid rgba(28,25,23,0.06);">'
        f'<span style="flex:0 0 84px; font-size:0.76rem; font-weight:800; color:#1c1917;">{k}</span>'
        f'<span style="font-size:0.79rem; color:#44403c; line-height:1.5;">{v}</span></div>'
        for k, v in rules
    )
    return _compact_html(
        f'<div>{items}<div style="font-size:0.72rem; color:#78716c; margin-top:8px;">{TAX_RULES_ASOF} 세법 기준 · 세법이 바뀌면 다시 확인하세요.</div></div>'
    )


def render_kpi_cards(my: dict, base: dict) -> str:
    s, b = my["stats"], base["stats"]
    vs = s["final"] / b["final"]
    vs_col = "#15803d" if vs >= 1 else "#b91c1c"
    cards = [
        ("최종 평가금액", _won(s["final"]), f"넣은 돈 {_won(s['invested'])} · {s['multiple']:.1f}배", "#1c1917"),
        ("연환산 수익률 (IRR)", f"{s['irr'] * 100:.1f}%", f"QQQM 100% {b['irr'] * 100:.1f}%", "#1d4ed8"),
        ("계좌 최대 하락", f"{s['mdd'] * 100:.0f}%", f"원금 대비 최악 {s['worst_vs_invested'] * 100:+.0f}%", "#b91c1c"),
        ("QQQM 100% 대비", f"{vs:.2f}배", f"지금 레버리지 비중 {s['lev_now'] * 100:.0f}%", vs_col),
    ]
    items = "".join(
        f'<div class="glass-card" style="padding:15px 18px;">'
        f'<div style="font-size:0.75rem; font-weight:700; color:#78716c;">{t}</div>'
        f'<div style="font-size:1.45rem; font-weight:700; color:{c}; margin:5px 0 2px 0; font-variant-numeric:tabular-nums;">{v}</div>'
        f'<div style="font-size:0.76rem; color:#57534e;">{sub}</div></div>'
        for t, v, sub, c in cards
    )
    return _compact_html(
        f'<div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(190px, 1fr)); gap:12px; margin:8px 0 14px 0;">{items}</div>'
    )


def render_stats_table(results: dict) -> str:
    head = "".join(
        f'<th style="padding:9px 8px; text-align:{"left" if i == 0 else "right"};">{h}</th>'
        for i, h in enumerate(["전략", "최종 / 넣은 돈", "연환산", "계좌 최대 하락", "원금 대비 최악", "지금 고점 대비", "비고"])
    )
    rows = []
    for name, res in results.items():
        s = res["stats"]
        rows.append(
            '<tr style="border-bottom:1px solid rgba(28,25,23,0.07); font-variant-numeric:tabular-nums;">'
            f'<td style="padding:10px 8px; font-weight:{800 if name == MY_NAME else 600}; color:#1c1917;">{name}</td>'
            f'<td style="padding:10px 8px; text-align:right;"><b>{_won(s["final"])}</b> / {_won(s["invested"])} <span style="color:#78716c;">({s["multiple"]:.1f}배)</span></td>'
            f'<td style="padding:10px 8px; text-align:right; font-weight:700; color:#1d4ed8;">{s["irr"] * 100:.1f}%</td>'
            f'<td style="padding:10px 8px; text-align:right; color:#b91c1c;">{s["mdd"] * 100:.0f}%</td>'
            f'<td style="padding:10px 8px; text-align:right; color:#b91c1c;">{s["worst_vs_invested"] * 100:+.0f}%</td>'
            f'<td style="padding:10px 8px; text-align:right;">{s["from_peak"] * 100:.0f}%</td>'
            f'<td style="padding:10px 8px; text-align:right; color:#78716c; font-size:0.76rem;">{s["note"]}</td>'
            "</tr>"
        )
    return _compact_html(
        '<div class="glass-card" style="padding:18px 20px; overflow-x:auto; margin-bottom:14px;">'
        '<table style="width:100%; border-collapse:collapse; font-size:0.83rem;">'
        f'<thead><tr style="border-bottom:1px solid rgba(28,25,23,0.12); color:#78716c; font-size:0.74rem;">{head}</tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>'
    )


def render_rolling_table(r10: dict, r5: dict, names: list[str]) -> str:
    def cell(r: dict, name: str) -> str:
        if not r or name not in r:
            return '<td style="padding:10px 8px; text-align:right; color:#a8a29e;">-</td>' * 2
        x = r[name]
        return (
            f'<td style="padding:10px 8px; text-align:right; font-weight:700; color:{"#15803d" if x["win"] >= 0.5 else "#b91c1c"};">{x["win"] * 100:.0f}%</td>'
            f'<td style="padding:10px 8px; text-align:right;">{x["median"]:.2f}배 <span style="color:#78716c; font-size:0.74rem;">({x["worst"]:.2f}~{x["best"]:.2f})</span>'
            f'<br><span style="font-size:0.74rem; font-weight:700; color:{"#15803d" if x.get("irr_diff", 0.0) >= 0 else "#b91c1c"};">연 {x.get("irr_diff", 0.0) * 100:+.1f}%p</span></td>'
        )

    rows = "".join(
        f'<tr style="border-bottom:1px solid rgba(28,25,23,0.07); font-variant-numeric:tabular-nums;">'
        f'<td style="padding:10px 8px; font-weight:{800 if n == MY_NAME else 600}; color:#1c1917;">{n}</td>{cell(r10, n)}{cell(r5, n)}</tr>'
        for n in names
    )
    n10 = r10.get("n", 0) if r10 else 0
    n5 = r5.get("n", 0) if r5 else 0
    return _compact_html(
        '<div class="glass-card" style="padding:18px 20px; overflow-x:auto; margin-bottom:14px;">'
        '<div style="font-weight:700; font-size:0.92rem; color:#1c1917; margin-bottom:8px;">🎲 시작 시점을 바꿔 가며 적립했을 때 QQQM 100%를 이긴 비율</div>'
        '<table style="width:100%; border-collapse:collapse; font-size:0.83rem;">'
        '<thead><tr style="border-bottom:1px solid rgba(28,25,23,0.12); color:#78716c; font-size:0.74rem;">'
        '<th style="padding:8px; text-align:left;">전략</th>'
        f'<th style="padding:8px; text-align:right;">10년 구간 승률 ({n10}개)</th><th style="padding:8px; text-align:right;">QQQM 대비 (중앙값, 최악~최고)<br>연환산 차이 (중앙값)</th>'
        f'<th style="padding:8px; text-align:right;">5년 구간 승률 ({n5}개)</th><th style="padding:8px; text-align:right;">QQQM 대비 (중앙값, 최악~최고)<br>연환산 차이 (중앙값)</th>'
        f'</tr></thead><tbody>{rows}</tbody></table>'
        '<div style="font-size:0.76rem; color:#57534e; margin-top:8px;">전체 기간 수익률은 시작 시점 운에 크게 좌우됩니다 (예: 2008년 금융위기 바닥에서 시작). '
        '기대치는 이 표의 구간 중앙값으로 잡는 편이 현실적입니다.</div></div>'
    )


def _chart_sample(obj: pd.Series | pd.DataFrame, how: str = "last"):
    """Thin daily series for charts only (weekly up to ~12 years, monthly beyond); stats always use daily data."""
    per = obj.index.to_period("W-FRI" if len(obj) <= 3000 else "M")
    edge = np.r_[per[1:] != per[:-1], True]
    if how == "min":  # keep each period's trough so drawdown bottoms are not cut off
        out = obj.groupby(per).min()
        out.index = obj.index[edge]
        return out
    return obj[edge]


def _xs(index: pd.DatetimeIndex) -> list[str]:
    return list(index.strftime("%Y-%m-%d"))


def build_value_chart(results: dict, log_scale: bool = True) -> go.Figure:
    fig = go.Figure()
    first = next(iter(results.values()))
    inv = _chart_sample(first["sim"]["invested"] / 1e4)
    fig.add_trace(go.Scatter(x=_xs(inv.index), y=inv.round(1).to_numpy(), name="넣은 돈", line=dict(color="#a8a29e", width=1.6, dash="dot"),
                             hovertemplate="넣은 돈 %{y:,.0f}만원<extra></extra>"))
    for name, res in results.items():
        v = _chart_sample(res["sim"]["value"] / 1e4)
        fig.add_trace(go.Scatter(x=_xs(v.index), y=v.round(1).to_numpy(), name=name,
                                 line=dict(color=STRAT_COLORS.get(name, "#57534e"), width=3.0 if name == MY_NAME else 1.8),
                                 hovertemplate=f"{name}: %{{y:,.0f}}만원<extra></extra>"))
    fig.update_layout(title=dict(text="계좌 평가금액 추이 (매주 적립)", font=dict(size=14)), height=430, **CHART_LAYOUT)
    fig.update_yaxes(type="log" if log_scale else "linear", title="만원", tickformat=",.0f", gridcolor="rgba(0,0,0,0.06)", side="right")
    fig.update_xaxes(gridcolor="rgba(0,0,0,0.04)")
    return fig


def build_drawdown_chart(results: dict) -> go.Figure:
    fig = go.Figure()
    for name, res in results.items():
        v = res["sim"]["value"]
        dd = _chart_sample((v / v.cummax() - 1.0) * 100.0, how="min")
        is_my = name == MY_NAME
        fig.add_trace(go.Scatter(x=_xs(dd.index), y=dd.round(2).to_numpy(), name=name,
                                 line=dict(color=STRAT_COLORS.get(name, "#57534e"), width=2.4 if is_my else 1.4),
                                 fill="tozeroy" if is_my else None, fillcolor="rgba(21,128,61,0.10)" if is_my else None,
                                 hovertemplate=f"{name}: %{{y:.1f}}%<extra></extra>"))
    fig.update_layout(title=dict(text="계좌 고점 대비 하락 (%)", font=dict(size=14)), height=320, **CHART_LAYOUT)
    fig.update_yaxes(ticksuffix="%", gridcolor="rgba(0,0,0,0.06)", side="right")
    fig.update_xaxes(gridcolor="rgba(0,0,0,0.04)")
    return fig


def build_weights_chart(my: dict) -> go.Figure:
    wts = _chart_sample(my["sim"]["weights"]) * 100.0
    fig = go.Figure()
    for a in ASSETS:
        if wts[a].max() <= 0:
            continue
        fig.add_trace(go.Scatter(x=_xs(wts.index), y=wts[a].round(1).to_numpy(), name=ASSET_NAMES[a], stackgroup="w", mode="lines",
                                 line=dict(width=0.6, color=ASSET_COLORS[a]), hovertemplate=f"{LABEL[a]}: %{{y:.1f}}%<extra></extra>"))
    fig.update_layout(title=dict(text="내 전략 계좌 비중 변화 (8:2로 사고 팔지 않음)", font=dict(size=14)), height=300, **CHART_LAYOUT)
    fig.update_yaxes(range=[0, 100], ticksuffix="%", gridcolor="rgba(0,0,0,0.06)", side="right")
    return fig


# ---------------------------------------------------------------- page
def render_leverage_strategy_page(buy_idx: dict | None = None) -> None:
    st.markdown('<div class="section-title" style="margin-top:8px;">⚖️ 내 전략 · QQQM · QLD 매주 8:2로 모으기</div>', unsafe_allow_html=True)
    st.markdown(render_rule_card(), unsafe_allow_html=True)

    # ---------- 1. live status & this week's purchase
    st.markdown('<div class="section-title" style="font-size:1.05rem;">📍 지금 상태 · 이번 주 매수 안내</div>', unsafe_allow_html=True)
    live = bool(buy_idx) and buy_idx.get("score") is not None
    m1, _ = st.columns([1.0, 3.0], gap="medium")
    with m1:
        weekly_man = st.number_input("주 적립금 (만원)", min_value=1, max_value=25_000, value=25, step=5, key="ls_weekly")
    if live:
        score, grade, color = float(buy_idx["score"]), str(buy_idx.get("grade", "")), str(buy_idx.get("color", "#1c1917"))
    else:
        st.info("실시간 매수지수를 불러오지 못해 점수를 직접 입력받습니다.")
        score = float(st.number_input("매수지수 점수 직접 입력", min_value=0, max_value=100, value=50, step=1, key="ls_manual_score"))
        grade, color = "", "#1c1917"
    weekly = float(weekly_man) * 10_000.0
    st.markdown(render_status_card(score, grade, color, plan_weekly_buy(weekly), int(weekly_man), live), unsafe_allow_html=True)
    st.caption("증권사 자동 매수(주식 모으기)에 QQQM과 QLD를 위 금액대로 매주 걸어두면 됩니다. 매수지수는 개별 주식을 담을 때만 봅니다.")

    # ---------- 2. backtest
    st.markdown('<div class="section-title" style="font-size:1.05rem;">🧪 이 전략을 과거에 했다면 (백테스트)</div>', unsafe_allow_html=True)
    b1, b2 = st.columns([1.6, 2.4], gap="medium")
    with b1:
        data_label = st.radio("데이터 기간", list(DATA_MODES.keys()), horizontal=True, key="ls_data_mode")
    mode = DATA_MODES[data_label]
    with b2:
        extra = st.multiselect("추가 비교", [OLD_NAME, CUSTOM_NAME, "QLD 100%", "USD 100%"], default=[OLD_NAME], key="ls_compare")

    try:
        with st.spinner("가격 · 매수지수 기록을 불러오는 중..."):
            prices = load_strategy_prices(mode)
            if OLD_NAME in extra:
                load_score_history()
    except Exception as exc:
        st.warning(f"백테스트 데이터를 불러오지 못했습니다: {exc}")
        return
    if prices.empty:
        st.warning("가격 데이터가 비어 있습니다. 잠시 후 다시 시도해 주세요.")
        return

    years = sorted(set(prices.index.year))
    start_opts = years[: max(1, len(years) - 1)]
    start_year = st.select_slider("적립 시작 연도", options=start_opts, value=start_opts[0], key=f"ls_start_{mode}")

    notes = ["70점 전환은 매수 전날 점수 기준"] if OLD_NAME in extra else []
    specs = [(MY_NAME, "fixed", (MY_SPLIT, "none")), ("QQQM 100%", "fixed", ((1.0, 0.0, 0.0), "none"))]
    if OLD_NAME in extra:
        specs.append((OLD_NAME, "index", FEAR_SPLIT))
    if CUSTOM_NAME in extra:
        with st.expander("⚙️ 다른 비율 설정 (기본: QQQM 70 · QLD 30, 팔지 않음)", expanded=True):
            f1, f2, f3 = st.columns([1.0, 1.0, 1.6], gap="medium")
            with f1:
                fq = st.slider("QLD 비율 (%)", 0, 100, 30, 5, key="ls_mix_qld")
            with f2:
                fu = st.slider("USD 비율 (%)", 0, 100, 0, 5, key="ls_mix_usd")
            with f3:
                rb_label = st.selectbox("리밸런싱 규칙", list(REBAL_MODES.keys()), index=0, key="ls_mix_rebal")
        if fq + fu > 100:
            st.error("다른 비율: QLD와 USD의 합이 100%를 넘었습니다.")
        else:
            mix = ((100 - fq - fu) / 100.0, fq / 100.0, fu / 100.0)
            specs.append((CUSTOM_NAME, "fixed", (mix, REBAL_MODES[rb_label])))
            notes.append(f"다른 비율 = {_split_text(mix)}")
    if "QLD 100%" in extra:
        specs.append(("QLD 100%", "fixed", ((0.0, 1.0, 0.0), "none")))
    if "USD 100%" in extra:
        specs.append(("USD 100%", "fixed", ((0.0, 0.0, 1.0), "none")))

    with st.spinner("적립식 백테스트 계산 중..."):
        results = run_strategies(mode, int(start_year), tuple(specs), weekly)
    my, base = results[MY_NAME], results["QQQM 100%"]
    first_day, last_day = my["sim"]["value"].index[0], my["sim"]["value"].index[-1]
    period = " · ".join([f"기간 {first_day:%Y.%m} ~ {last_day:%Y.%m}", f"매주 {weekly_man:,}만원", *notes])
    st.markdown(f'<div style="font-size:0.8rem; color:#57534e; margin:2px 0 4px 0;">{period}</div>', unsafe_allow_html=True)
    st.markdown(render_kpi_cards(my, base), unsafe_allow_html=True)
    st.markdown(render_stats_table(results), unsafe_allow_html=True)

    log_scale = st.toggle("로그 스케일", value=True, key="ls_log")
    st.plotly_chart(build_value_chart(results, log_scale=log_scale), width="stretch", theme=None)
    st.plotly_chart(build_drawdown_chart(results), width="stretch", theme=None)
    st.plotly_chart(build_weights_chart(my), width="stretch", theme=None)

    with st.spinner("시작 시점별 승률 계산 중..."):
        r10 = rolling_window_stats(mode, tuple(specs), 10)
        r5 = rolling_window_stats(mode, tuple(specs), 5)
    st.markdown(render_rolling_table(r10, r5, [n for n, _, _ in specs if n != "QQQM 100%"]), unsafe_allow_html=True)

    if st.toggle(f"🧪 매수지수 {STOCK_ALERT_SCORE}점인 주에 2배로 사면? (검증 결과 보기)", value=False, key="ls_double"):
        import double_buy

        try:
            with st.spinner("70점 2배 매수를 과거 모든 시작 시점에 대입하는 중..."):
                st.markdown(double_buy.render_double_buy_html(double_buy.load_double_buy(mode), int(weekly_man)), unsafe_allow_html=True)
        except Exception as exc:
            st.warning(f"검증 결과를 계산하지 못했습니다: {exc}")

    st.caption(
        "· 매주 첫 거래일에 산 것으로 계산합니다. 1배 자산은 QQQ 가격입니다 (QQQM은 같은 지수를 추종하며 2020년 출시, 보수 0.15%). 배당 재투자 포함 · 세금 · 환율 · 수수료 미반영. "
        "· 재현 데이터는 나스닥100 · 필라델피아 반도체 지수를 비용 모델로 만든 값입니다 (실제 대비 오차: QLD 연 +0.5%p, USD 연 −2.4%p). "
        "· 70점 전환에 쓰는 매수지수는 최근 10년 데이터를 보고 만든 공식이라 그 전략의 2007~ 결과는 다소 유리하게 나올 수 있습니다. 과거 성과는 미래를 보장하지 않습니다."
    )

    # ---------- 3. reference only (연금저축 · IRP 납입은 따로 운용)
    st.markdown('<div class="section-title" style="font-size:1.05rem;">📎 참고 · 계좌별 세금 규칙</div>', unsafe_allow_html=True)
    ex1, ex2 = st.columns(2, gap="medium")
    with ex1:
        with st.expander(f"📌 꼭 알아둘 세금 규칙 ({TAX_RULES_ASOF} 기준)", expanded=False):
            st.markdown(render_tax_rules_html(), unsafe_allow_html=True)
    with ex2:
        with st.expander("📊 ISA: 계속 연장 vs 3년마다 해지 (20년 세후)", expanded=False):
            st.markdown(render_isa_compare_html(), unsafe_allow_html=True)
