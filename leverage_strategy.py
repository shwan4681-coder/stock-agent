"""QQQ · QLD · USD monthly-DCA strategy backtest tab (actual ETFs 2007~ / index reconstruction 1994~)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf

from ui_components import _compact_html

STRATEGY_REV = "s1_qqq_qld_usd"

ASSETS = ("QQQ", "QLD", "USD")
ASSET_NAMES = {"QQQ": "QQQ · 나스닥100 1배", "QLD": "QLD · 나스닥100 2배", "USD": "USD · 반도체 2배"}
ASSET_COLORS = {"QQQ": "#1d4ed8", "QLD": "#7c3aed", "USD": "#c2410c"}
DATA_MODES = {"실제 ETF (2007~)": "actual", "지수로 재현 (1994~, 닷컴 붕괴 포함)": "synthetic"}
REBAL_MODES = {
    "상한선: QLD·USD가 목표 +15%p 넘으면 복원": "cap",
    "1년에 한 번 복원": "annual",
    "안 함 (존버)": "none",
}
CAP_EXTRA = 0.15

# Reconstruction cost model: L x (index + dividend) - (L-1) x T-bill - fund fee.
# Checked against actual funds: 2x NDX vs QLD +0.5%p/yr, 3x NDX vs TQQQ +0.8%p/yr,
# 2x SOX vs USD -2.4%p/yr (USD tracks a different semiconductor index).
DIV_NDX, DIV_SOX = 0.007, 0.010
FEE_1X, FEE_LEV = 0.0020, 0.0095

STRAT_COLORS = ["#1d4ed8", "#7c3aed", "#15803d", "#a855f7", "#c2410c"]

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


# ---------------------------------------------------------------- simulation
def _month_starts(idx: pd.DatetimeIndex) -> np.ndarray:
    per = idx.to_period("M")
    return np.r_[True, per[1:] != per[:-1]]


def simulate_dca(prices: pd.DataFrame, weights: tuple[float, float, float], rebalance: str, monthly: float) -> dict:
    """Buy `monthly` on the first trading day of each month split by target weights; rebalance per rule."""
    w = np.asarray(weights, dtype=float)
    w = w / w.sum()
    px = prices[list(ASSETS)].to_numpy(dtype=float)
    idx = prices.index
    ms = _month_starts(idx)
    jan = ms & (idx.month == 1)
    lev = np.array([False, True, True])
    units = np.zeros(3)
    invested = 0.0
    values = np.empty(len(idx))
    inv = np.empty(len(idx))
    wts = np.empty((len(idx), 3))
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
        values[i] = tot
        inv[i] = invested
        wts[i] = hold / tot
    return {
        "value": pd.Series(values, index=idx),
        "invested": pd.Series(inv, index=idx),
        "weights": pd.DataFrame(wts, index=idx, columns=list(ASSETS)),
        "n_rebal": n_rebal,
    }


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
        "n_rebal": int(sim["n_rebal"]),
    }


@st.cache_data(ttl=21600, show_spinner=False)
def run_strategies(mode: str, start_year: int, specs: tuple, rebalance: str, monthly: float, rev: str = STRATEGY_REV) -> dict:
    prices = load_strategy_prices(mode).loc[f"{start_year}-01-01":]
    out = {}
    for name, weights in specs:
        sim = simulate_dca(prices, weights, rebalance, monthly)
        out[name] = {"sim": sim, "stats": summarize(sim, monthly), "weights": weights}
    return out


@st.cache_data(ttl=21600, show_spinner=False)
def rolling_window_stats(mode: str, specs: tuple, rebalance: str, years: int, rev: str = STRATEGY_REV) -> dict:
    """Monthly-DCA over every `years`-long window (start each month): final wealth vs QQQ 100%."""
    prices = load_strategy_prices(mode)
    mp = prices.loc[_month_starts(prices.index), list(ASSETS)]
    M = mp.to_numpy(dtype=float)
    G = M[1:] / M[:-1]
    jan = np.asarray(mp.index.month == 1)[:-1]
    n_m = years * 12
    n_win = len(G) - n_m + 1
    if n_win <= 0:
        return {}
    lev = np.array([False, True, True])

    def dca(w: np.ndarray, i: int) -> float:
        hold = np.zeros(3)
        for k in range(n_m):
            hold = hold + w
            tot = hold.sum()
            if (rebalance == "annual" and jan[i + k] and k > 0) or (
                rebalance == "cap" and np.any((hold / tot - w)[lev] > CAP_EXTRA)
            ):
                hold = w * tot
            hold = hold * G[i + k]
        return float(hold.sum())

    base = np.array([dca(np.array([1.0, 0.0, 0.0]), i) for i in range(n_win)])
    out = {"n": n_win, "first": mp.index[0], "last_start": mp.index[n_win - 1]}
    for name, weights in specs:
        w = np.asarray(weights, dtype=float)
        w = w / w.sum()
        ratio = np.array([dca(w, i) for i in range(n_win)]) / base
        out[name] = {
            "win": float(np.mean(ratio > 1.0005)),
            "median": float(np.median(ratio)),
            "worst": float(ratio.min()),
            "best": float(ratio.max()),
        }
    return out


def plan_monthly_buy(holdings: tuple[float, float, float], weights: tuple[float, float, float], monthly: float) -> dict:
    """Split this month's contribution toward target weights without selling; flag cap breaches."""
    cur = np.asarray(holdings, dtype=float)
    w = np.asarray(weights, dtype=float)
    w = w / w.sum()
    gap = np.clip(w * (cur.sum() + monthly) - cur, 0.0, None)
    if gap.sum() >= monthly and gap.sum() > 0:
        buy = gap / gap.sum() * monthly
    else:
        buy = gap + (monthly - gap.sum()) * w
    after = cur + buy
    cur_w = cur / cur.sum() if cur.sum() > 0 else w
    breach = [(ASSETS[k], cur_w[k], w[k]) for k in (1, 2) if cur_w[k] - w[k] > CAP_EXTRA]
    trim = {ASSETS[k]: (cur_w[k] - w[k]) * cur.sum() for k in (1, 2) if cur_w[k] - w[k] > CAP_EXTRA}
    return {"buy": buy, "after_w": after / after.sum(), "cur_w": cur_w, "breach": breach, "trim": trim}


# ---------------------------------------------------------------- rendering helpers
def _won(x: float) -> str:
    if abs(x) >= 1e8:
        return f"{x / 1e8:,.2f}억"
    return f"{x / 1e4:,.0f}만"


def render_kpi_cards(my: dict, base: dict) -> str:
    s, b = my["stats"], base["stats"]
    vs = s["final"] / b["final"]
    vs_col = "#15803d" if vs >= 1 else "#b91c1c"
    cards = [
        ("최종 평가금액", _won(s["final"]), f"넣은 돈 {_won(s['invested'])} · {s['multiple']:.1f}배", "#1c1917"),
        ("연환산 수익률 (IRR)", f"{s['irr'] * 100:.1f}%", f"QQQ 100% {b['irr'] * 100:.1f}%", "#1d4ed8"),
        ("계좌 최대 하락", f"{s['mdd'] * 100:.0f}%", f"원금 대비 최악 {s['worst_vs_invested'] * 100:+.0f}%", "#b91c1c"),
        ("QQQ 100% 대비", f"{vs:.2f}배", f"지금 고점 대비 {s['from_peak'] * 100:.0f}%", vs_col),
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
        for i, h in enumerate(["전략", "최종 / 넣은 돈", "연환산", "계좌 최대 하락", "원금 대비 최악", "지금 고점 대비", "리밸런싱"])
    )
    rows = []
    for name, res in results.items():
        s = res["stats"]
        rows.append(
            '<tr style="border-bottom:1px solid rgba(28,25,23,0.07); font-variant-numeric:tabular-nums;">'
            f'<td style="padding:10px 8px; font-weight:600; color:#1c1917;">{name}</td>'
            f'<td style="padding:10px 8px; text-align:right;"><b>{_won(s["final"])}</b> / {_won(s["invested"])} <span style="color:#78716c;">({s["multiple"]:.1f}배)</span></td>'
            f'<td style="padding:10px 8px; text-align:right; font-weight:700; color:#1d4ed8;">{s["irr"] * 100:.1f}%</td>'
            f'<td style="padding:10px 8px; text-align:right; color:#b91c1c;">{s["mdd"] * 100:.0f}%</td>'
            f'<td style="padding:10px 8px; text-align:right; color:#b91c1c;">{s["worst_vs_invested"] * 100:+.0f}%</td>'
            f'<td style="padding:10px 8px; text-align:right;">{s["from_peak"] * 100:.0f}%</td>'
            f'<td style="padding:10px 8px; text-align:right; color:#78716c;">{s["n_rebal"]}회</td>'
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
            f'<td style="padding:10px 8px; text-align:right;">{x["median"]:.2f}배 <span style="color:#78716c; font-size:0.74rem;">({x["worst"]:.2f}~{x["best"]:.2f})</span></td>'
        )

    rows = "".join(
        f'<tr style="border-bottom:1px solid rgba(28,25,23,0.07); font-variant-numeric:tabular-nums;">'
        f'<td style="padding:10px 8px; font-weight:600; color:#1c1917;">{n}</td>{cell(r10, n)}{cell(r5, n)}</tr>'
        for n in names
    )
    n10 = r10.get("n", 0) if r10 else 0
    n5 = r5.get("n", 0) if r5 else 0
    return _compact_html(
        '<div class="glass-card" style="padding:18px 20px; overflow-x:auto; margin-bottom:14px;">'
        '<div style="font-weight:700; font-size:0.92rem; color:#1c1917; margin-bottom:8px;">🎲 시작 시점을 바꿔 가며 적립했을 때 QQQ 100%를 이긴 비율</div>'
        '<table style="width:100%; border-collapse:collapse; font-size:0.83rem;">'
        '<thead><tr style="border-bottom:1px solid rgba(28,25,23,0.12); color:#78716c; font-size:0.74rem;">'
        '<th style="padding:8px; text-align:left;">전략</th>'
        f'<th style="padding:8px; text-align:right;">10년 구간 승률 ({n10}개)</th><th style="padding:8px; text-align:right;">QQQ 대비 (중앙값, 최악~최고)</th>'
        f'<th style="padding:8px; text-align:right;">5년 구간 승률 ({n5}개)</th><th style="padding:8px; text-align:right;">QQQ 대비 (중앙값, 최악~최고)</th>'
        f'</tr></thead><tbody>{rows}</tbody></table></div>'
    )


def build_value_chart(results: dict, log_scale: bool = True) -> go.Figure:
    fig = go.Figure()
    first = next(iter(results.values()))
    inv = first["sim"]["invested"] / 1e4
    fig.add_trace(
        go.Scatter(
            x=inv.index, y=inv.values, name="넣은 돈", line=dict(color="#a8a29e", width=1.6, dash="dot"),
            hovertemplate="넣은 돈 %{y:,.0f}만원<extra></extra>",
        )
    )
    for k, (name, res) in enumerate(results.items()):
        v = res["sim"]["value"] / 1e4
        is_my = name.startswith("내 전략")
        fig.add_trace(
            go.Scatter(
                x=v.index, y=v.values, name=name,
                line=dict(color=STRAT_COLORS[k % len(STRAT_COLORS)], width=3.0 if is_my else 1.8),
                hovertemplate=f"{name}: %{{y:,.0f}}만원<extra></extra>",
            )
        )
    fig.update_layout(title=dict(text="계좌 평가금액 추이 (매달 적립)", font=dict(size=14)), height=430, **CHART_LAYOUT)
    fig.update_yaxes(type="log" if log_scale else "linear", title="만원", tickformat=",.0f", gridcolor="rgba(0,0,0,0.06)", side="right")
    fig.update_xaxes(gridcolor="rgba(0,0,0,0.04)")
    return fig


def build_drawdown_chart(results: dict) -> go.Figure:
    fig = go.Figure()
    for k, (name, res) in enumerate(results.items()):
        v = res["sim"]["value"]
        dd = (v / v.cummax() - 1.0) * 100.0
        is_my = name.startswith("내 전략")
        fig.add_trace(
            go.Scatter(
                x=dd.index, y=dd.values, name=name,
                line=dict(color=STRAT_COLORS[k % len(STRAT_COLORS)], width=2.4 if is_my else 1.4),
                fill="tozeroy" if is_my else None,
                fillcolor="rgba(21,128,61,0.10)" if is_my else None,
                hovertemplate=f"{name}: %{{y:.1f}}%<extra></extra>",
            )
        )
    fig.update_layout(title=dict(text="계좌 고점 대비 하락 (%)", font=dict(size=14)), height=320, **CHART_LAYOUT)
    fig.update_yaxes(ticksuffix="%", gridcolor="rgba(0,0,0,0.06)", side="right")
    fig.update_xaxes(gridcolor="rgba(0,0,0,0.04)")
    return fig


def build_weights_chart(my: dict) -> go.Figure:
    wts = my["sim"]["weights"].resample("W").last().dropna() * 100.0
    fig = go.Figure()
    for a in ASSETS:
        if wts[a].max() <= 0:
            continue
        fig.add_trace(
            go.Scatter(
                x=wts.index, y=wts[a], name=ASSET_NAMES[a], stackgroup="w", mode="lines",
                line=dict(width=0.6, color=ASSET_COLORS[a]), hovertemplate=f"{a}: %{{y:.1f}}%<extra></extra>",
            )
        )
    fig.update_layout(title=dict(text="내 전략 비중 변화 (리밸런싱 규칙 적용)", font=dict(size=14)), height=300, **CHART_LAYOUT)
    fig.update_yaxes(range=[0, 100], ticksuffix="%", gridcolor="rgba(0,0,0,0.06)", side="right")
    return fig


# ---------------------------------------------------------------- page
def render_leverage_strategy_page() -> None:
    st.markdown('<div class="section-title" style="margin-top:8px;">⚖️ QQQ · QLD · USD 적립식 전략 백테스트</div>', unsafe_allow_html=True)
    st.caption(
        "매달 같은 금액을 QQQ(나스닥100 1배) · QLD(나스닥100 2배) · USD(반도체 2배)에 나눠 적립했을 때의 결과입니다. "
        "배당 재투자 포함 · 세금 · 환율 · 매매수수료 미반영."
    )

    c1, c2, c3 = st.columns([1.5, 0.9, 1.6], gap="medium")
    with c1:
        data_label = st.radio("데이터 기간", list(DATA_MODES.keys()), horizontal=True, key="ls_data_mode")
    with c2:
        monthly_man = st.number_input("월 적립금 (만원)", min_value=10, max_value=100_000, value=100, step=10, key="ls_monthly")
    with c3:
        rebal_label = st.selectbox("리밸런싱 규칙", list(REBAL_MODES.keys()), index=0, key="ls_rebal")
    mode, rebalance = DATA_MODES[data_label], REBAL_MODES[rebal_label]
    monthly = float(monthly_man) * 10_000.0

    w1, w2, w3 = st.columns([1.2, 1.2, 1.0], gap="medium")
    with w1:
        qld_pct = st.slider("QLD 비중 (%)", min_value=0, max_value=60, value=10, step=5, key="ls_qld")
    with w2:
        usd_pct = st.slider("USD 비중 (%)", min_value=0, max_value=60, value=10, step=5, key="ls_usd")
    qqq_pct = 100 - qld_pct - usd_pct
    with w3:
        st.markdown(
            f'<div class="glass-card" style="padding:12px 16px; margin-top:4px;"><div style="font-size:0.74rem; color:#78716c; font-weight:700;">QQQ 비중 (자동)</div>'
            f'<div style="font-size:1.35rem; font-weight:700; color:{"#1d4ed8" if qqq_pct >= 0 else "#b91c1c"};">{qqq_pct}%</div></div>',
            unsafe_allow_html=True,
        )
    if qqq_pct < 0:
        st.error("QLD와 USD 비중의 합이 100%를 넘었습니다. 비중을 줄여 주세요.")
        return

    try:
        with st.spinner("QQQ · QLD · USD 가격 데이터를 불러오는 중..."):
            prices = load_strategy_prices(mode)
    except Exception as exc:
        st.warning(f"가격 데이터를 불러오지 못했습니다: {exc}")
        return
    if prices.empty:
        st.warning("가격 데이터가 비어 있습니다. 잠시 후 다시 시도해 주세요.")
        return

    years = sorted(set(prices.index.year))
    start_opts = years[: max(1, len(years) - 1)]
    sc1, sc2 = st.columns([3.0, 1.0], gap="medium")
    with sc1:
        start_year = st.select_slider("적립 시작 연도", options=start_opts, value=start_opts[0], key=f"ls_start_{mode}")
    with sc2:
        extra = st.multiselect("추가 비교", ["QLD 100%", "USD 100%"], default=[], key="ls_extra")

    my_w = (qqq_pct / 100.0, qld_pct / 100.0, usd_pct / 100.0)
    my_name = f"내 전략 (QQQ {qqq_pct} : QLD {qld_pct} : USD {usd_pct})"
    specs = [(my_name, my_w)]
    for name, w in (("QQQ 100%", (1.0, 0.0, 0.0)), ("QQQ 90 : QLD 10", (0.9, 0.1, 0.0)), ("QLD 100%", (0.0, 1.0, 0.0)), ("USD 100%", (0.0, 0.0, 1.0))):
        if name in ("QLD 100%", "USD 100%") and name not in extra:
            continue
        if not np.allclose(w, my_w):
            specs.append((name, w))
    order = ["QQQ 100%", "QQQ 90 : QLD 10", my_name, "QLD 100%", "USD 100%"]
    specs = sorted(specs, key=lambda x: order.index(x[0]))
    base_name = "QQQ 100%" if any(n == "QQQ 100%" for n, _ in specs) else my_name

    with st.spinner("적립식 백테스트 계산 중..."):
        results = run_strategies(mode, int(start_year), tuple(specs), rebalance, monthly)
    my = results[my_name]
    base = results[base_name]

    first_day, last_day = my["sim"]["value"].index[0], my["sim"]["value"].index[-1]
    st.markdown(
        f'<div style="font-size:0.8rem; color:#57534e; margin:2px 0 4px 0;">기간 {first_day:%Y.%m} ~ {last_day:%Y.%m} · 매달 {monthly_man:,}만원 · {rebal_label}</div>',
        unsafe_allow_html=True,
    )
    st.markdown(render_kpi_cards(my, base), unsafe_allow_html=True)
    st.markdown(render_stats_table(results), unsafe_allow_html=True)

    log_scale = st.toggle("로그 스케일", value=True, key="ls_log")
    st.plotly_chart(build_value_chart(results, log_scale=log_scale), width="stretch", theme=None)
    st.plotly_chart(build_drawdown_chart(results), width="stretch", theme=None)
    if qld_pct + usd_pct > 0:
        st.plotly_chart(build_weights_chart(my), width="stretch", theme=None)

    with st.spinner("시작 시점별 승률 계산 중..."):
        r10 = rolling_window_stats(mode, tuple(specs), rebalance, 10)
        r5 = rolling_window_stats(mode, tuple(specs), rebalance, 5)
    st.markdown(render_rolling_table(r10, r5, [n for n, _ in specs if n != "QQQ 100%"]), unsafe_allow_html=True)

    with st.expander("🧾 이번 달 매수 안내 (팔지 않고 적립금으로 비율 맞추기)", expanded=False):
        h1, h2, h3 = st.columns(3, gap="medium")
        with h1:
            hq = st.number_input("보유 QQQ 평가액 (만원)", min_value=0, value=0, step=10, key="ls_hold_qqq")
        with h2:
            hl = st.number_input("보유 QLD 평가액 (만원)", min_value=0, value=0, step=10, key="ls_hold_qld")
        with h3:
            hu = st.number_input("보유 USD 평가액 (만원)", min_value=0, value=0, step=10, key="ls_hold_usd")
        plan = plan_monthly_buy((hq * 1e4, hl * 1e4, hu * 1e4), my_w, monthly)
        buy_txt = " · ".join(f"<b>{a}</b> {plan['buy'][k] / 1e4:,.0f}만원" for k, a in enumerate(ASSETS) if plan["buy"][k] > 0.5)
        after_txt = " : ".join(f"{a} {plan['after_w'][k] * 100:.0f}" for k, a in enumerate(ASSETS))
        st.markdown(
            f'<div class="glass-card" style="padding:14px 18px;">이번 달 {monthly_man:,}만원 매수: {buy_txt}<br>'
            f'<span style="font-size:0.8rem; color:#57534e;">매수 후 비중 {after_txt} (목표 {qqq_pct} : {qld_pct} : {usd_pct})</span></div>',
            unsafe_allow_html=True,
        )
        for a, cw, tw in plan["breach"]:
            st.warning(
                f"{a} 비중 {cw * 100:.0f}%가 목표 {tw * 100:.0f}% + 15%p를 넘었습니다. "
                f"상한선 규칙: {a} 약 {plan['trim'][a] / 1e4:,.0f}만원을 팔아 목표 비율로 되돌리세요 (매도 차익 연 250만원 초과분은 양도세 22%)."
            )

    st.caption(
        "· 재현 데이터는 나스닥100 · 필라델피아 반도체 지수를 비용 모델(레버리지 × 지수 − 차입이자 − 보수 0.95%)로 만든 값입니다. "
        "실제 대비 오차: QLD 연 +0.5%p, USD 연 −2.4%p (USD는 다른 반도체 지수를 추종). "
        "· 과거 성과는 미래 수익을 보장하지 않으며, 레버리지 ETF는 장기 하락장에서 원금 대부분을 잃을 수 있습니다."
    )
