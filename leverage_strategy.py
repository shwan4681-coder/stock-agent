"""⚖️ 내 전략 tab: buy-index–driven QQQM · QLD · USD monthly buying plan + backtests.

Rule (buy only, never sell, no weight tracking):
  - buy-index score < 70  -> this month's contribution 100% QQQM
  - buy-index score >= 70 -> QQQM / QLD / USD one third each
The former 50% leverage cap was dropped in s3: it needed holdings input and changed no backtest result.
Backtests use QQQ prices for the 1x leg (QQQM tracks the same index, launched 2020-10).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf

from ui_components import _compact_html

STRATEGY_REV = "s5_accounts"

ASSETS = ("QQQ", "QLD", "USD")
LABEL = {"QQQ": "QQQM", "QLD": "QLD", "USD": "USD"}
ASSET_NAMES = {"QQQ": "QQQM · 나스닥100 1배", "QLD": "QLD · 나스닥100 2배", "USD": "USD · 반도체 2배"}
ASSET_COLORS = {"QQQ": "#1d4ed8", "QLD": "#7c3aed", "USD": "#c2410c"}
DATA_MODES = {"실제 ETF (2007~)": "actual", "지수로 재현 (1994~, 닷컴 붕괴 포함)": "synthetic"}
REBAL_MODES = {
    "상한선: QLD·USD가 목표 +15%p 넘으면 복원": "cap",
    "1년에 한 번 복원": "annual",
    "안 함 (존버)": "none",
}
CAP_EXTRA = 0.15

FEAR_THRESHOLD = 70
FEAR_SPLIT = (1 / 3, 1 / 3, 1 / 3)
MY_NAME = "내 매수지수 전략"

# Reconstruction cost model: L x (index + dividend) - (L-1) x T-bill - fund fee.
# Checked against actual funds: 2x NDX vs QLD +0.5%p/yr, 3x NDX vs TQQQ +0.8%p/yr,
# 2x SOX vs USD -2.4%p/yr (USD tracks a different semiconductor index).
DIV_NDX, DIV_SOX = 0.007, 0.010
FEE_1X, FEE_LEV = 0.0020, 0.0095

STRAT_COLORS = {MY_NAME: "#15803d", "QQQM 100%": "#1d4ed8", "고정 비중": "#7c3aed", "QLD 100%": "#a855f7", "USD 100%": "#c2410c"}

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
def index_rule_weights(score: float) -> tuple[np.ndarray, str]:
    """Return this month's purchase split and which rule applied."""
    if score >= FEAR_THRESHOLD:
        return np.asarray(FEAR_SPLIT, dtype=float), "fear"
    return np.array([1.0, 0.0, 0.0]), "normal"


def plan_index_buy(score: float, monthly: float) -> dict:
    w, rule = index_rule_weights(score)
    return {"rule": rule, "buy": w * monthly}


def _index_buy_weights(scores: np.ndarray) -> np.ndarray:
    """Vectorized index_rule_weights: one row of this month's split per score."""
    fear = np.asarray(scores, dtype=float) >= FEAR_THRESHOLD
    w = np.zeros((len(fear), 3))
    w[~fear, 0] = 1.0
    w[fear] = FEAR_SPLIT
    return w


# ---------------------------------------------------------------- simulation
def _month_starts(idx: pd.DatetimeIndex) -> np.ndarray:
    per = idx.to_period("M")
    return np.r_[True, per[1:] != per[:-1]]


def _buy_only_result(idx: pd.DatetimeIndex, px: np.ndarray, buy: np.ndarray, ms: np.ndarray, monthly: float, note: str) -> dict:
    """Buy-only path in closed form: units = running sum of (amount / price); nothing is ever sold."""
    hold = np.cumsum(buy / px, axis=0) * px
    tot = hold.sum(axis=1)
    return {"value": pd.Series(tot, index=idx), "invested": pd.Series(np.cumsum(ms) * monthly, index=idx),
            "weights": pd.DataFrame(hold / tot[:, None], index=idx, columns=list(ASSETS)), "note": note}


def simulate_fixed(prices: pd.DataFrame, weights: tuple[float, float, float], rebalance: str, monthly: float) -> dict:
    """Buy `monthly` on the first trading day of each month split by target weights; rebalance per rule."""
    w = np.asarray(weights, dtype=float)
    w = w / w.sum()
    px = prices[list(ASSETS)].to_numpy(dtype=float)
    idx = prices.index
    ms = _month_starts(idx)
    if rebalance == "none":
        return _buy_only_result(idx, px, np.where(ms[:, None], monthly * w, 0.0), ms, monthly, "리밸런싱 0회")
    jan = ms & (idx.month == 1)
    lev = np.array([False, True, True])
    units = np.zeros(3)
    invested = 0.0
    values, inv, wts = np.empty(len(idx)), np.empty(len(idx)), np.empty((len(idx), 3))
    n_rebal = 0
    started = False
    for i in range(len(idx)):
        p = px[i]
        if ms[i]:
            units += monthly * w / p
            invested += monthly
            hold = units * p
            tot = hold.sum()
            need = (rebalance == "annual" and jan[i] and started) or (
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


def simulate_index(prices: pd.DataFrame, score_prev: np.ndarray, monthly: float) -> dict:
    """Buy-only: QQQM normally, one-third each into QQQM/QLD/USD in months scoring >= 70."""
    px = prices[list(ASSETS)].to_numpy(dtype=float)
    idx = prices.index
    ms = _month_starts(idx)
    buy = np.where(ms[:, None], monthly * _index_buy_weights(score_prev), 0.0)
    fear = int((ms & (np.asarray(score_prev, dtype=float) >= FEAR_THRESHOLD)).sum())
    return _buy_only_result(idx, px, buy, ms, monthly, f"공포 매수 {fear}달 · 매도 0회")


def _irr(month_dates: pd.DatetimeIndex, monthly: float, final: float, end) -> float:
    t = np.array([(d - month_dates[0]).days / 365.25 for d in month_dates] + [(end - month_dates[0]).days / 365.25])
    f = np.array([-monthly] * len(month_dates) + [final])
    lo, hi = -0.99, 5.0
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if np.sum(f / (1.0 + mid) ** t) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def _monthly_irr(n_months: int, final: np.ndarray) -> np.ndarray:
    """Annualized IRR per window: 1 unit bought at each of `n_months` month starts, valued one month after the last buy."""
    pw = np.arange(n_months, 0, -1, dtype=float)
    lo, hi = np.full(final.shape, -0.5), np.full(final.shape, 0.5)
    for _ in range(60):
        mid = (lo + hi) / 2.0
        high = ((1.0 + mid[:, None]) ** pw).sum(axis=1) > final
        hi, lo = np.where(high, mid, hi), np.where(high, lo, mid)
    return (1.0 + (lo + hi) / 2.0) ** 12 - 1.0


def summarize(sim: dict, monthly: float) -> dict:
    v, inv = sim["value"], sim["invested"]
    final, invested = float(v.iloc[-1]), float(inv.iloc[-1])
    return {
        "final": final,
        "invested": invested,
        "multiple": final / invested,
        "irr": _irr(v.index[_month_starts(v.index)], monthly, final, v.index[-1]),
        "mdd": float((v / v.cummax() - 1.0).min()),
        "worst_vs_invested": float((v / inv - 1.0).min()),
        "from_peak": float(v.iloc[-1] / v.max() - 1.0),
        "lev_now": float(sim["weights"].iloc[-1][["QLD", "USD"]].sum()),
        "note": sim["note"],
    }


@st.cache_data(ttl=21600, show_spinner=False)
def run_strategies(mode: str, start_year: int, specs: tuple, monthly: float, rev: str = STRATEGY_REV) -> dict:
    """specs: ((name, "index", None) | (name, "fixed", (weights, rebalance)), ...)."""
    prices = load_strategy_prices(mode).loc[f"{start_year}-01-01":]
    out = {}
    for name, kind, params in specs:
        if kind == "index":
            sim = simulate_index(prices, _prev_scores(prices.index, load_score_history()), monthly)
        else:
            sim = simulate_fixed(prices, params[0], params[1], monthly)
        out[name] = {"sim": sim, "stats": summarize(sim, monthly)}
    return out


@st.cache_data(ttl=21600, show_spinner=False)
def rolling_window_stats(mode: str, specs: tuple, years: int, rev: str = STRATEGY_REV) -> dict:
    """Monthly DCA over every `years`-long window (start each month): final wealth vs QQQM 100%."""
    prices = load_strategy_prices(mode)
    ms = _month_starts(prices.index)
    mp = prices.loc[ms, list(ASSETS)]
    M = mp.to_numpy(dtype=float)
    G = M[1:] / M[:-1]
    jan = np.asarray(mp.index.month == 1)[:-1]
    need_score = any(kind == "index" for _, kind, _ in specs)
    sc = _prev_scores(prices.index, load_score_history())[ms] if need_score else None
    n_m = years * 12
    n_win = len(G) - n_m + 1
    if n_win <= 0:
        return {}
    lev = np.array([False, True, True])
    starts = np.arange(n_win)

    def buy_only_finals(wm: np.ndarray) -> np.ndarray:
        # final_i = sum_a M[i+n, a] * sum_{k<n} wm[i+k, a] / M[i+k, a]  (closed form via prefix sums; nothing is sold)
        s = np.vstack([np.zeros((1, 3)), np.cumsum(wm / M, axis=0)])
        return (M[starts + n_m] * (s[starts + n_m] - s[starts])).sum(axis=1)

    def run_rebalanced(w: np.ndarray, rule: str, i: int) -> float:
        hold = np.zeros(3)
        for k in range(n_m):
            hold = hold + w
            tot = hold.sum()
            if (rule == "annual" and jan[i + k] and k > 0) or (rule == "cap" and np.any((hold / tot - w)[lev] > CAP_EXTRA)):
                hold = w * tot
            hold = hold * G[i + k]
        return float(hold.sum())

    def finals(kind: str, params) -> np.ndarray:
        if kind == "index":
            return buy_only_finals(_index_buy_weights(sc))
        w = np.asarray(params[0], dtype=float)
        w = w / w.sum()
        if params[1] == "none":
            return buy_only_finals(np.broadcast_to(w, M.shape))
        return np.array([run_rebalanced(w, params[1], i) for i in range(n_win)])

    base = finals("fixed", ((1.0, 0.0, 0.0), "none"))
    base_irr = _monthly_irr(n_m, base)
    out = {"n": n_win}
    for name, kind, params in specs:
        if name == "QQQM 100%":
            continue
        vals = finals(kind, params)
        ratio = vals / base
        out[name] = {"win": float(np.mean(ratio > 1.0005)), "median": float(np.median(ratio)),
                     "worst": float(ratio.min()), "best": float(ratio.max()),
                     "irr_diff": float(np.median(_monthly_irr(n_m, vals) - base_irr))}
    return out


# ---------------------------------------------------------------- rendering helpers
def _won(x: float) -> str:
    if abs(x) >= 1e8:
        return f"{x / 1e8:,.2f}억"
    return f"{x / 1e4:,.0f}만"


def render_rule_card() -> str:
    rows = [
        ("70점 미만 (평소)", "나스닥100 1배 100%", "#1d4ed8"),
        ("70점 이상 (공포 · 매수 추천)", "1배 ⅓ · QLD ⅓ · USD ⅓", "#15803d"),
    ]
    body = "".join(
        f'<tr style="border-bottom:1px solid rgba(28,25,23,0.07);"><td style="padding:9px 8px; font-weight:600; color:#1c1917;">{a}</td>'
        f'<td style="padding:9px 8px; font-weight:700; color:{c};">{b}</td></tr>'
        for a, b, c in rows
    )
    return _compact_html(
        '<div class="glass-card" style="padding:18px 20px; margin-bottom:14px;">'
        '<div style="font-weight:800; font-size:0.98rem; color:#1c1917; margin-bottom:4px;">🎯 내 매수지수 전략 (매수만 · 매도 없음)</div>'
        '<div style="font-size:0.8rem; color:#57534e; margin-bottom:10px;">매달 같은 날 매수지수만 확인하고, 아래 표대로 그 달 적립금을 삽니다. 산 것은 팔지 않고, 비중 확인 · 리밸런싱도 하지 않습니다.</div>'
        '<table style="width:100%; border-collapse:collapse; font-size:0.86rem;">'
        '<thead><tr style="border-bottom:1px solid rgba(28,25,23,0.12); color:#78716c; font-size:0.75rem;">'
        '<th style="padding:7px 8px; text-align:left;">매수지수</th><th style="padding:7px 8px; text-align:left;">이번 달 적립금으로 살 것</th></tr></thead>'
        f'<tbody>{body}</tbody></table>'
        '<div style="font-size:0.78rem; color:#57534e; margin-top:10px;">💡 <b>1배</b>는 세금 혜택 계좌부터 채웁니다 '
        '(연금저축 → IRP → ISA는 TIGER 미국나스닥100, 나머지는 직투 QQQM). <b>QLD · USD</b>는 직투에서만 살 수 있어요.</div></div>'
    )


def render_status_card(score: float, grade: str, color: str, plan: dict, monthly_man: int, live: bool) -> str:
    rule = plan["rule"]
    headline = {
        "normal": "이번 달은 <b>나스닥100 1배만</b> 삽니다",
        "fear": "공포 구간 · 이번 달은 <b>1배 · QLD · USD 3등분</b>",
    }[rule]
    short = {"QQQ": "1배", "QLD": "QLD", "USD": "USD"}
    buys = " · ".join(f"<b>{short[a]}</b> {plan['buy'][k] / 1e4:,.0f}만원" for k, a in enumerate(ASSETS) if plan["buy"][k] > 0.5)
    gap = FEAR_THRESHOLD - score
    sub = (
        f"70점까지 {gap:.0f}점 남음 — 70점 이상이 되는 달에 QLD·USD를 함께 삽니다."
        if rule == "normal"
        else "70점 이상인 동안 매달 3등분으로 삽니다. 팔지 않습니다."
    )
    src = "실시간 매수지수" if live else "직접 입력한 점수"
    return _compact_html(
        f'<div class="glass-card" style="padding:18px 22px; margin:6px 0 14px 0; border-left:5px solid {color};">'
        f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">'
        f'<div><div style="font-size:0.75rem; font-weight:700; color:#78716c;">📍 지금 상태 ({src})</div>'
        f'<div style="font-size:1.6rem; font-weight:800; color:{color}; font-variant-numeric:tabular-nums;">{score:.0f}점 <span style="font-size:0.95rem;">{grade}</span></div></div>'
        f'<div style="text-align:right;"><div style="font-size:0.75rem; font-weight:700; color:#78716c;">이번 달 {monthly_man:,}만원 매수</div>'
        f'<div style="font-size:1.0rem; color:#1c1917;">{buys}</div></div></div>'
        f'<div style="font-size:0.95rem; color:#1c1917; margin-top:10px;">{headline}</div>'
        f'<div style="font-size:0.8rem; color:#57534e; margin-top:3px;">{sub}</div></div>'
    )


# ---------------------------------------------------------------- accounts (where to buy: tax-advantaged first)
# Korean tax rules as of 2026-12; re-check when the tax law changes.
TAX_RULES_ASOF = "2026년 12월"
DOMESTIC_NDX = "TIGER 미국나스닥100"
IRP_RISKY_MAX = 0.70
ACCOUNT_CAPS = (  # priority order for the 1x leg; monthly cap = annual limit / 12 (원)
    ("pension", "연금저축", 600 * 10_000 / 12),
    ("irp", "IRP", 300 * 10_000 / 12),
    ("isa", "ISA", 2_000 * 10_000 / 12),
)
ACCT_COLORS = {
    "pension": ("#15803d", "rgba(21,128,61,0.09)"),
    "irp": ("#0f766e", "rgba(15,118,110,0.09)"),
    "isa": ("#1d4ed8", "rgba(29,78,216,0.09)"),
    "direct": ("#c2410c", "rgba(194,65,12,0.09)"),
}


def _man(x: float) -> str:
    v = x / 1e4
    return f"{v:,.0f}" if abs(v - round(v)) < 0.05 else f"{v:,.1f}"


def plan_account_buys(score: float, monthly: float, isa_full: bool = False) -> dict:
    """Split this month's buy across accounts without changing the strategy's asset mix.

    The 1x Nasdaq-100 leg fills 연금저축 → IRP → ISA first (each up to its annual limit / 12); leveraged QLD/USD
    can only be held in a direct overseas account (직투), so they always go there.
    """
    w, rule = index_rule_weights(score)
    left = monthly * w[0]
    rows = []
    for key, name, cap in ACCOUNT_CAPS:
        if key == "isa" and isa_full:
            continue
        amt = min(left, cap)
        left -= amt
        if amt <= 0.5:
            continue
        items = ([(DOMESTIC_NDX, amt * IRP_RISKY_MAX), ("채권혼합형 ETF", amt * (1 - IRP_RISKY_MAX))]
                 if key == "irp" else [(DOMESTIC_NDX, amt)])
        rows.append({"key": key, "name": name, "amount": amt, "items": items})
    direct = [(LABEL[a], amt) for a, amt in (("QQQ", left), ("QLD", monthly * w[1]), ("USD", monthly * w[2])) if amt > 0.5]
    if direct:
        rows.append({"key": "direct", "name": "직투", "amount": sum(a for _, a in direct), "items": direct})
    return {"rule": rule, "rows": rows}


def render_account_plan_card(ap: dict, monthly_man: int) -> str:
    fear = ap["rule"] == "fear"
    rows = []
    for r in ap["rows"]:
        fg, bg = ACCT_COLORS[r["key"]]
        items = " · ".join(f"{nm} <b>{_man(a)}만</b>" for nm, a in r["items"])
        rows.append(
            '<div style="display:flex; align-items:center; gap:12px; padding:10px 2px; border-top:1px solid rgba(28,25,23,0.07); flex-wrap:wrap;">'
            f'<span style="min-width:76px; text-align:center; font-size:0.78rem; font-weight:800; color:{fg}; background:{bg}; padding:4px 10px; border-radius:999px;">{r["name"]}</span>'
            f'<span style="flex:1 1 220px; font-size:0.86rem; color:#1c1917;">{items}</span>'
            f'<span style="font-size:0.95rem; font-weight:800; color:#1c1917; font-variant-numeric:tabular-nums;">{_man(r["amount"])}만원</span></div>'
        )
    note = (
        "공포 달이라 그 달 금액의 ⅔(QLD·USD)는 직투에서 삽니다. 이번 달 덜 넣은 연금 · ISA 몫은 연말까지 남은 달에 채우면 "
        "세액공제와 한도는 그대로예요."
        if fear else
        "매달 같은 금액이라 계좌별 자동이체 · 자동매수로 걸어두면 끝입니다. 연금저축 · IRP 세액공제는 1년 납입 합계 기준이에요."
    )
    tag_fg, tag_bg = ("#15803d", "rgba(21,128,61,0.10)") if fear else ("#57534e", "rgba(28,25,23,0.06)")
    return _compact_html(
        '<div class="glass-card" style="height:auto; padding:16px 20px 12px 20px; margin:4px 0 12px 0;">'
        '<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:6px;">'
        f'<div style="font-weight:800; font-size:0.96rem; color:#1c1917;">🧾 이번 달 {monthly_man:,}만원 · 계좌별로 이렇게 사세요</div>'
        f'<span style="font-size:0.74rem; font-weight:700; color:{tag_fg}; background:{tag_bg}; padding:3px 10px; border-radius:999px;">'
        f'{"공포 달 (70점 이상)" if fear else "평소 달"}</span></div>'
        f'{"".join(rows)}'
        f'<div style="font-size:0.76rem; color:#57534e; margin-top:6px;">{note}</div></div>'
    )


def render_account_guide() -> str:
    tiles = [
        ("pension", "① 연금저축", "연 600만원 · 월 50", f"{DOMESTIC_NDX} 100%", "연 79~99만원 환급",
         "세액공제 13.2% (총급여 5,500만원 이하 16.5%)",
         ["레버리지 · 해외 상장 ETF는 못 삼", "55세 이후 연금으로 나눠 받으면 3.3~5.5%", "55세 전에 빼면 16.5%"]),
        ("irp", "② IRP", "연 300만원 · 월 25", "나스닥100 70% + 채권혼합형 30%", "연 40~50만원 환급",
         "연금저축과 합쳐 900만원까지 세액공제",
         ["위험자산은 70%까지 (채권혼합형은 안전자산)", "중도인출은 법정 사유만", "2027년~ 만 15~34세는 소득 무관 16.5%"]),
        ("isa", "③ ISA", "연 2,000만원 · 총 1억", f"{DOMESTIC_NDX} · 계속 연장", "이익 200만원 비과세",
         "넘는 이익은 9.9% 분리과세 (서민형 400만원)",
         ["3년 이상 유지해야 혜택", "해지 말고 만기마다 연장 (아래 비교)", "1억을 다 채운 뒤 새 돈은 직투로"]),
        ("direct", "④ 직투", "나머지 전부", "QQQM + 70점 이상 달 QLD · USD", "양도세 22%",
         "연 250만원 공제 · 다른 소득과 합산 안 함",
         ["레버리지는 여기서만", "매년 12월 이익 250만원만큼 팔고 바로 재매수", "→ 최대 연 55만원 절세"]),
    ]
    cards = []
    for key, title, badge, buy, big, sub, bullets in tiles:
        fg, bg = ACCT_COLORS[key]
        lis = "".join(f'<li style="margin:2px 0;">{b}</li>' for b in bullets)
        cards.append(
            f'<div class="glass-card" style="height:auto; padding:15px 16px 12px 16px; border-top:4px solid {fg};">'
            '<div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap;">'
            f'<span style="font-weight:800; font-size:0.97rem; color:#1c1917;">{title}</span>'
            f'<span style="font-size:0.72rem; font-weight:700; color:{fg}; background:{bg}; padding:2px 9px; border-radius:999px;">{badge}</span></div>'
            f'<div style="font-size:0.84rem; font-weight:700; color:#1c1917; margin-top:9px;">{buy}</div>'
            f'<div style="font-size:1.28rem; font-weight:800; color:{fg}; margin-top:7px; letter-spacing:-0.01em;">{big}</div>'
            f'<div style="font-size:0.75rem; color:#57534e; margin-top:1px;">{sub}</div>'
            f'<ul style="font-size:0.76rem; color:#57534e; margin:9px 0 0 0; padding-left:17px; line-height:1.5;">{lis}</ul></div>'
        )
    return _compact_html(
        '<div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(225px, 1fr)); gap:12px; margin:2px 0 12px 0;">'
        f'{"".join(cards)}</div>'
    )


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
        ("직투", "양도세 22% (연 250만원 공제) · 국내 상장 해외 ETF를 일반 계좌에서 팔면 15.4%에 금융소득 종합과세 대상"),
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
    fig.update_layout(title=dict(text="계좌 평가금액 추이 (매달 적립)", font=dict(size=14)), height=430, **CHART_LAYOUT)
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
    fig.update_layout(title=dict(text="내 매수지수 전략 비중 변화 (매도 없음)", font=dict(size=14)), height=300, **CHART_LAYOUT)
    fig.update_yaxes(range=[0, 100], ticksuffix="%", gridcolor="rgba(0,0,0,0.06)", side="right")
    return fig


# ---------------------------------------------------------------- page
def render_leverage_strategy_page(buy_idx: dict | None = None) -> None:
    st.markdown('<div class="section-title" style="margin-top:8px;">⚖️ 내 전략 · 매수지수로 QQQM · QLD · USD 모으기</div>', unsafe_allow_html=True)
    st.markdown(render_rule_card(), unsafe_allow_html=True)

    # ---------- 1. live status & this month's purchase
    st.markdown('<div class="section-title" style="font-size:1.05rem;">📍 지금 상태 · 이번 달 매수 안내</div>', unsafe_allow_html=True)
    live = bool(buy_idx) and buy_idx.get("score") is not None
    m1, _ = st.columns([1.0, 3.0], gap="medium")
    with m1:
        monthly_man = st.number_input("월 적립금 (만원)", min_value=10, max_value=100_000, value=100, step=10, key="ls_monthly")
    if live:
        score, grade, color = float(buy_idx["score"]), str(buy_idx.get("grade", "")), str(buy_idx.get("color", "#1c1917"))
    else:
        st.info("실시간 매수지수를 불러오지 못해 점수를 직접 입력받습니다.")
        score = float(st.number_input("매수지수 점수 직접 입력", min_value=0, max_value=100, value=50, step=1, key="ls_manual_score"))
        grade, color = "", "#1c1917"
    monthly = float(monthly_man) * 10_000.0
    plan = plan_index_buy(score, monthly)
    st.markdown(render_status_card(score, grade, color, plan, int(monthly_man), live), unsafe_allow_html=True)
    st.caption("점수는 매수하는 날 기준으로 확인하세요. 평소엔 계좌별 자동이체 · 자동매수로 아래 금액대로 사고, 70점 이상인 달에만 직투에서 QLD · USD를 직접 사면 됩니다.")

    # ---------- 1b. where to buy: tax-advantaged accounts first
    st.markdown('<div class="section-title" style="font-size:1.05rem;">🏦 계좌별로 나눠 사기 · 세금 혜택 순서</div>', unsafe_allow_html=True)
    isa_full = st.checkbox("ISA 1억을 이미 다 채웠어요 (ISA 몫은 직투로)", value=False, key="ls_isa_full")
    st.markdown(render_account_plan_card(plan_account_buys(score, monthly, isa_full), int(monthly_man)), unsafe_allow_html=True)
    st.markdown(render_account_guide(), unsafe_allow_html=True)
    ex1, ex2 = st.columns(2, gap="medium")
    with ex1:
        with st.expander("📊 ISA: 계속 연장 vs 3년마다 해지 (20년 세후)", expanded=False):
            st.markdown(render_isa_compare_html(), unsafe_allow_html=True)
    with ex2:
        with st.expander(f"📌 꼭 알아둘 세금 규칙 ({TAX_RULES_ASOF} 기준)", expanded=False):
            st.markdown(render_tax_rules_html(), unsafe_allow_html=True)

    # ---------- 2. backtest
    st.markdown('<div class="section-title" style="font-size:1.05rem;">🧪 이 전략을 과거에 했다면 (백테스트)</div>', unsafe_allow_html=True)
    b1, b2 = st.columns([1.6, 2.4], gap="medium")
    with b1:
        data_label = st.radio("데이터 기간", list(DATA_MODES.keys()), horizontal=True, key="ls_data_mode")
    mode = DATA_MODES[data_label]
    with b2:
        extra = st.multiselect("추가 비교", ["고정 비중", "QLD 100%", "USD 100%"], default=["고정 비중"], key="ls_extra")

    try:
        with st.spinner("가격 · 매수지수 기록을 불러오는 중..."):
            prices = load_strategy_prices(mode)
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

    fixed_w, fixed_rb, fixed_lbl = (0.8, 0.1, 0.1), "cap", "고정 비중"
    if "고정 비중" in extra:
        with st.expander("⚙️ 고정 비중 비교 설정 (기본: QQQM 80 · QLD 10 · USD 10, 25% 상한)", expanded=False):
            f1, f2, f3 = st.columns([1.0, 1.0, 1.6], gap="medium")
            with f1:
                fq = st.slider("QLD 비중 (%)", 0, 60, 10, 5, key="ls_fix_qld")
            with f2:
                fu = st.slider("USD 비중 (%)", 0, 60, 10, 5, key="ls_fix_usd")
            with f3:
                rb_label = st.selectbox("리밸런싱 규칙", list(REBAL_MODES.keys()), index=0, key="ls_fix_rebal")
        if fq + fu > 100:
            st.error("고정 비중: QLD와 USD 비중의 합이 100%를 넘었습니다.")
            extra = [x for x in extra if x != "고정 비중"]
        else:
            fixed_w, fixed_rb = ((100 - fq - fu) / 100.0, fq / 100.0, fu / 100.0), REBAL_MODES[rb_label]
            fixed_lbl = f"고정 비중 (QQQM {100 - fq - fu} : QLD {fq} : USD {fu})"

    specs = [(MY_NAME, "index", None), ("QQQM 100%", "fixed", ((1.0, 0.0, 0.0), "none"))]
    if "고정 비중" in extra:
        specs.append(("고정 비중", "fixed", (fixed_w, fixed_rb)))
    if "QLD 100%" in extra:
        specs.append(("QLD 100%", "fixed", ((0.0, 1.0, 0.0), "none")))
    if "USD 100%" in extra:
        specs.append(("USD 100%", "fixed", ((0.0, 0.0, 1.0), "none")))

    with st.spinner("적립식 백테스트 계산 중..."):
        results = run_strategies(mode, int(start_year), tuple(specs), monthly)
    my, base = results[MY_NAME], results["QQQM 100%"]
    first_day, last_day = my["sim"]["value"].index[0], my["sim"]["value"].index[-1]
    st.markdown(
        f'<div style="font-size:0.8rem; color:#57534e; margin:2px 0 4px 0;">기간 {first_day:%Y.%m} ~ {last_day:%Y.%m} · 매달 {monthly_man:,}만원 · '
        f'{"고정 비중 = " + fixed_lbl if "고정 비중" in extra else "매수지수는 매수 전날 점수 기준"}</div>',
        unsafe_allow_html=True,
    )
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

    st.caption(
        "· 백테스트의 1배 자산은 QQQ 가격입니다 (QQQM은 같은 지수를 추종하며 2020년 출시, 보수 0.15%). 배당 재투자 포함 · 세금 · 환율 · 수수료 미반영. "
        "· 재현 데이터는 나스닥100 · 필라델피아 반도체 지수를 비용 모델로 만든 값입니다 (실제 대비 오차: QLD 연 +0.5%p, USD 연 −2.4%p). "
        "· 매수지수는 최근 10년 데이터를 보고 만든 공식이라 2007~ 결과는 다소 유리하게 나올 수 있습니다. 과거 성과는 미래를 보장하지 않습니다."
    )
