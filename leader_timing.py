"""주도 테마가 언제부터 주도했는지 · 지금 살 타이밍인지 계산하고, 같은 규칙을 과거에 적용해 검증한다.

모든 판정은 그날까지의 종가만 쓰고, 매수·매도는 다음 거래일 종가로 계산한다(미래 정보 사용 없음).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st
import yfinance as yf

from market_leaders import ALL_BAROMETER_ETFS
from ui_components import _compact_html

TIMING_REV = "t1_since_and_timing"

TOP_N = 5          # 앱의 TOP 5와 같은 기준
GAP = 10           # 이 거래일 수 이하로 잠깐 밀린 것은 같은 주도 기간으로 본다
LOOKBACK = 63      # 3개월
MIN_THEMES = 9     # 비교할 테마가 이보다 적은 옛날은 제외
HOT_PCT = 0.90     # 50일선과의 거리가 최근 3년 중 상위 10%면 과열

THEMES = [e for e, i in ALL_BAROMETER_ETFS.items() if i["rankable"]]

STATE_LABEL = {
    "pullback": ("🟢 눌림", "#15803d", "주도 중이고 20일선 근처까지 쉬어 간 자리"),
    "trend": ("🔵 추세 진행", "#1d4ed8", "주도 중이고 과열은 아닌 자리"),
    "hot": ("🟠 과열", "#b45309", "50일선에서 평소보다 훨씬 멀어진 자리"),
    "exit": ("🔴 추세 이탈", "#b91c1c", "50일선 아래로 내려온 자리"),
}


def _states(close: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """날짜×종목 상태표와 20일선·50일선."""
    ma20 = close.rolling(20).mean()
    ma50 = close.rolling(50).mean()
    dist = close / ma50 - 1.0
    hot = dist.rolling(756, min_periods=200).rank(pct=True) >= HOT_PCT
    state = pd.DataFrame("trend", index=close.index, columns=close.columns)
    state = state.mask(close <= ma20 * 1.01, "pullback")
    state = state.mask(hot & (dist > 0), "hot")
    state = state.mask(close < ma50, "exit")
    return state.where(ma50.notna()), ma20, ma50


def _episodes(member: np.ndarray) -> list[tuple[int, int, bool]]:
    """(시작, 마지막 주도일, 진행 중 여부). GAP 이하의 짧은 이탈은 이어 붙인다."""
    days = np.flatnonzero(member)
    if len(days) == 0:
        return []
    cut = np.flatnonzero(np.diff(days) > GAP + 1)
    starts = np.r_[days[0], days[cut + 1]]
    ends = np.r_[days[cut], days[-1]]
    last = len(member) - 1
    return [(int(s), int(e), bool(last - e <= GAP)) for s, e in zip(starts, ends)]


def _summary(rows: list[tuple[float, float, float]]) -> dict | None:
    """(수익률, QQQ 대비 초과, 보유일) 목록 요약."""
    if not rows:
        return None
    a = np.array(rows, dtype=float)
    return {
        "n": len(a),
        "ret": float(a[:, 0].mean() * 100),
        "ex": float(a[:, 1].mean() * 100),
        "ex_med": float(np.median(a[:, 1]) * 100),
        "win": float((a[:, 1] > 0).mean() * 100),
        "hold": float(a[:, 2].mean() / 21),
    }


def analyze(close: pd.DataFrame, adj: pd.DataFrame) -> dict:
    """close: 순위·이평선용 종가, adj: 수익률용 배당 반영 종가."""
    themes = [t for t in THEMES if t in close.columns]
    px = close[themes]
    ret3 = px / px.shift(LOOKBACK) - 1.0
    enough = ret3.notna().sum(axis=1) >= MIN_THEMES
    rank = ret3.rank(axis=1, ascending=False).where(enough, axis=0)
    member = rank <= TOP_N
    state, ma20, ma50 = _states(px)

    q = adj["QQQ"].to_numpy(float)
    n = len(px)
    finished: list[int] = []
    now: dict[str, dict] = {}
    trades: dict[str, list] = {"immediate": [], "pullback": [], "confirm": []}
    by_state: dict[str, dict[int, list]] = {s: {63: [], 126: []} for s in STATE_LABEL}

    first = int(np.argmax(enough.to_numpy())) if enough.any() else 0
    for t in themes:
        m = member[t].to_numpy(bool)
        s = state[t].to_numpy(object)
        a = adj[t].to_numpy(float)
        eps = _episodes(m)
        below = (s == "exit")
        for start, end, live in eps:
            # 데이터 시작부터 이미 주도 중이던 구간은 시작일을 모르므로 통계에서 뺀다
            if not live and start > first:
                finished.append(end - start + 1)
            if live:
                now[t] = {
                    "since": px.index[start],
                    "days": n - start,
                    "gain": float(px[t].iloc[-1] / px[t].iloc[start] - 1.0) * 100,
                }
            if start <= first:
                continue
            out_day = end + GAP + 1  # TOP5 이탈이 확정되는 날
            entries = {"immediate": start}
            inside = range(start, min(end, n - 1) + 1)
            entries["pullback"] = next((i for i in inside if s[i] == "pullback" and m[i]), None)
            c = start + 21
            entries["confirm"] = c if c <= end and m[c] and not below[c] else None
            for rule, sig in entries.items():
                if sig is None:
                    continue
                buy = sig + 1
                sell_sig = next(
                    (i for i in range(buy + 2, min(out_day, n - 1) + 1) if below[i] and below[i - 1] and below[i - 2]),
                    out_day,
                )
                sell = sell_sig + 1
                if sell >= n:
                    continue
                r, b = a[sell] / a[buy] - 1, q[sell] / q[buy] - 1
                if np.isfinite(r) and np.isfinite(b):
                    trades[rule].append((r, r - b, sell - buy))
        for i in range(first, n, 5):  # 일주일 간격
            if not m[i] or not isinstance(s[i], str):
                continue
            for h in (63, 126):
                j = i + 1 + h
                if j < n:
                    r, b = a[j] / a[i + 1] - 1, q[j] / q[i + 1] - 1
                    if np.isfinite(r) and np.isfinite(b):
                        by_state[s[i]][h].append((r, r - b, h))

    fin = np.array(sorted(finished), dtype=float)
    for t, d in now.items():
        longer = fin[fin >= d["days"]]
        d["survived_n"] = int(len(longer))
        d["remain"] = float(np.median(longer - d["days"]) / 21) if len(longer) >= 8 else None
        last = px[t].iloc[-1]
        d.update(
            rank=float(rank[t].iloc[-1]),
            state=state[t].iloc[-1],
            price=float(last),
            ma20=float(ma20[t].iloc[-1]),
            ma50=float(ma50[t].iloc[-1]),
        )
    month = fin[fin >= 21]
    return {
        "asof": px.index[-1],
        "start": px.index[first],
        "now": now,
        "life": {
            "n": int(len(fin)),
            "med": float(np.median(fin) / 21) if len(fin) else 0.0,
            "p75": float(np.percentile(fin, 75) / 21) if len(fin) else 0.0,
            "p90": float(np.percentile(fin, 90) / 21) if len(fin) else 0.0,
            "n_month": int(len(month)),
            "med_month": float(np.median(month) / 21) if len(month) else 0.0,
        },
        "trades": {k: _summary(v) for k, v in trades.items()},
        "states": {k: {h: _summary(v) for h, v in d.items()} for k, d in by_state.items()},
    }


def _closes(tickers: list[str], **kw) -> tuple[pd.DataFrame, pd.DataFrame]:
    raw = yf.download(tickers, interval="1d", auto_adjust=False, progress=False, **kw)
    close, adj = raw["Close"], raw["Adj Close"]
    if getattr(close.index, "tz", None) is not None:
        close.index = close.index.tz_localize(None)
        adj.index = adj.index.tz_localize(None)
    return close, adj


@st.cache_data(ttl=21600, show_spinner=False)
def scan_leader_timing(rev: str = TIMING_REV) -> dict:
    _ = rev
    close, adj = _closes(sorted(set(THEMES + ["QQQ"])), start="2006-01-01")
    ok = close["QQQ"].notna() & adj["QQQ"].notna()
    close, adj = close[ok].ffill(limit=3), adj[ok].ffill(limit=3)
    if len(close) < 400:
        raise ValueError("시세가 충분히 내려오지 않았습니다")
    return analyze(close, adj)


@st.cache_data(ttl=3600, show_spinner=False)
def scan_stock_timing(symbols: tuple[str, ...], rev: str = TIMING_REV) -> dict:
    """대장주의 현재 자리만 계산한다(과거 검증 없음)."""
    _ = rev
    close, _adj = _closes(list(symbols), period="4y")
    out = {}
    for sym in symbols:
        c = close[sym].dropna() if sym in close.columns else pd.Series(dtype=float)
        if len(c) < 60:
            continue
        state, ma20, ma50 = _states(c.to_frame(sym))
        out[sym] = {
            "state": state[sym].iloc[-1],
            "price": float(c.iloc[-1]),
            "ma20": float(ma20[sym].iloc[-1]),
            "ma50": float(ma50[sym].iloc[-1]),
        }
    return out


def _badge(state: str) -> str:
    label, col, _ = STATE_LABEL[state]
    return f'<span style="font-size:0.74rem; font-weight:800; color:{col}; background:{col}14; padding:3px 9px; border-radius:999px; white-space:nowrap;">{label}</span>'


def _table(head: list[str], rows: list[list[str]]) -> str:
    th = "".join(f'<th style="text-align:left; padding:7px 9px; font-size:0.72rem; color:#57534e; border-bottom:1px solid rgba(28,25,23,0.15); white-space:nowrap;">{h}</th>' for h in head)
    tr = "".join(
        "<tr>" + "".join(f'<td style="padding:8px 9px; font-size:0.79rem; color:#1c1917; border-bottom:1px solid rgba(28,25,23,0.07); font-variant-numeric:tabular-nums;">{c}</td>' for c in r) + "</tr>"
        for r in rows
    )
    return f'<div style="overflow-x:auto;"><table style="width:100%; border-collapse:collapse;"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def _pct(v: float) -> str:
    return f'<b style="color:{"#15803d" if v >= 0 else "#b91c1c"};">{v:+.1f}%</b>'


def _pp(v: float) -> str:
    return f'<b style="color:{"#15803d" if v >= 0 else "#b91c1c"};">{v:+.1f}%p</b>'


def render_timing_html(data: dict, leader_data: dict, stocks: dict) -> str:
    """주도 시작일 · 지금 자리 · 대장주 자리."""
    top = leader_data.get("sectors", [])[:TOP_N]
    rows, stock_rows = [], []
    for i, sec in enumerate(top, 1):
        d = data["now"].get(sec["etf"])
        name = f'<b>{i}위 {sec["name_kr"]}</b> <span style="color:#78716c;">{sec["etf"]}</span>'
        if d is None or not isinstance(d["state"], str):
            rows.append([name, "오늘 새로 진입", "-", "-", "-", "-"])
        else:
            rows.append([
                name,
                f'{d["since"]:%Y-%m-%d}<br/><span style="color:#78716c;">약 {d["days"] / 21:.1f}개월째</span>',
                _pct(d["gain"]),
                _badge(d["state"]),
                f'${d["ma20"]:,.2f}<br/><span style="color:#78716c;">지금보다 {(d["ma20"] / d["price"] - 1) * 100:+.1f}%</span>',
                f'${d["ma50"]:,.2f}<br/><span style="color:#78716c;">지금보다 {(d["ma50"] / d["price"] - 1) * 100:+.1f}%</span>',
            ])
        for s in sec.get("top_stocks", [])[:3]:
            x = stocks.get(s["symbol"])
            if x and isinstance(x["state"], str):
                stock_rows.append([
                    f'<b>{s["name_kr"]}</b> <span style="color:#78716c;">{s["symbol"]} · {sec["name_kr"]}</span>',
                    _badge(x["state"]),
                    f'${x["price"]:,.2f}',
                    f'${x["ma20"]:,.2f} <span style="color:#78716c;">({(x["ma20"] / x["price"] - 1) * 100:+.1f}%)</span>',
                    f'${x["ma50"]:,.2f} <span style="color:#78716c;">({(x["ma50"] / x["price"] - 1) * 100:+.1f}%)</span>',
                ])
    legend = " · ".join(f"<b>{v[0]}</b> {v[2]}" for v in STATE_LABEL.values())
    stock_html = (
        '<div style="font-size:0.84rem; font-weight:800; color:#1c1917; margin:16px 0 4px 0;">대장주는 지금 어떤 자리인가</div>'
        + _table(["종목", "지금 자리", "현재가", "20일선", "50일선"], stock_rows)
        if stock_rows else ""
    )
    return _compact_html(f"""
    <div class="glass-card" style="padding:18px 20px; margin:8px 0 14px 0;">
      <div style="font-size:0.96rem; font-weight:800; color:#1c1917;">⏱️ 언제부터 주도했나 · 지금 어떤 자리인가</div>
      <div style="font-size:0.76rem; color:#78716c; margin:3px 0 8px 0;">3개월 수익률 TOP 5에 들어온 날부터 셉니다. {GAP}거래일 이내로 잠깐 밀린 것은 이어진 것으로 봅니다. ({data["asof"]:%Y-%m-%d} 종가)</div>
      {_table(["주도 테마", "주도 시작", "시작 후 상승", "지금 자리", "20일선 (눌림 기준)", "50일선 (이탈 기준)"], rows)}
      <div style="font-size:0.74rem; color:#57534e; line-height:1.7; margin-top:9px;">{legend}</div>
      {stock_html}
    </div>
    """)


def render_evidence_html(data: dict) -> str:
    """주도 기간 통계와 매수 규칙의 과거 성적."""
    life = data["life"]
    names = {
        "immediate": "TOP 5 진입하면 바로 매수",
        "pullback": "진입 후 첫 눌림에 매수",
        "confirm": "한 달 유지되는지 보고 매수",
    }
    t_rows = [
        [f"<b>{names[k]}</b>", f'{v["n"]}번', f'{v["hold"]:.1f}개월', _pct(v["ret"]), _pp(v["ex"]), _pp(v["ex_med"]), f'{v["win"]:.0f}%']
        for k, v in data["trades"].items() if v
    ]
    s_rows = []
    for k, (label, _c, _d) in STATE_LABEL.items():
        a, b = data["states"][k][63], data["states"][k][126]
        if a and b:
            s_rows.append([_badge(k), f'{a["n"]:,}', _pp(a["ex"]), f'{a["win"]:.0f}%', _pp(b["ex"]), f'{b["win"]:.0f}%'])
    good = [names[k] for k, v in data["trades"].items() if v and v["ex"] > 0 and v["ex_med"] > 0 and v["win"] >= 50]
    verdict = (
        f"과거에 평균·중간값·승률 모두 QQQ를 앞선 규칙: <b>{', '.join(good)}</b>. 앞으로도 그렇다는 뜻은 아닙니다."
        if good
        else "<b>세 규칙 모두 평균·중간값·승률을 함께 놓고 보면 QQQ를 꾸준히 이기지 못했습니다.</b> 주도 테마는 QQQM 적립을 대신하기보다 소액으로만 쓰는 편이 맞습니다."
    )
    return _compact_html(f"""
    <div class="glass-card" style="padding:18px 20px; margin:8px 0 14px 0;">
      <div style="font-size:0.96rem; font-weight:800; color:#1c1917;">🧪 이 타이밍 규칙, 과거에 통했나 ({data["start"]:%Y}년부터)</div>
      <div style="font-size:0.80rem; color:#292524; line-height:1.7; background:rgba(28,25,23,0.04); border-radius:10px; padding:10px 13px; margin:9px 0 12px 0;">{verdict}</div>
      <div style="font-size:0.82rem; font-weight:800; color:#1c1917;">① 주도는 보통 얼마나 갔나</div>
      <div style="font-size:0.79rem; color:#292524; line-height:1.7; margin:3px 0 12px 0;">끝난 주도 기간 {life["n"]}번의 중간값 <b>{life["med"]:.1f}개월</b>, 4번 중 1번은 <b>{life["p75"]:.1f}개월</b> 이상, 10번 중 1번은 <b>{life["p90"]:.1f}개월</b> 이상. 한 달 이상 이어진 {life["n_month"]}번만 보면 중간값 <b>{life["med_month"]:.1f}개월</b>.</div>
      <div style="font-size:0.82rem; font-weight:800; color:#1c1917;">② 언제 사는 게 나았나 (TOP 5 이탈 또는 50일선 아래 3일이면 매도)</div>
      {_table(["매수 규칙", "횟수", "평균 보유", "평균 수익", "QQQ 대비 평균", "QQQ 대비 중간값", "QQQ를 이긴 비율"], t_rows)}
      <div style="font-size:0.82rem; font-weight:800; color:#1c1917; margin-top:14px;">③ 지금 같은 자리에서 샀다면 (TOP 5 안에서, QQQ 대비)</div>
      {_table(["자리", "표본(주)", "3개월 뒤", "이긴 비율", "6개월 뒤", "이긴 비율"], s_rows)}
      <div style="font-size:0.73rem; color:#78716c; line-height:1.65; margin-top:9px;">세금·수수료·환율은 뺐습니다. ③은 기간이 서로 겹쳐 실제 독립 표본은 훨씬 적습니다. 테마 목록은 지금 기준으로 고른 것이라 과거 성적이 실제보다 좋게 나올 수 있습니다. 개별 종목은 같은 이유로 왜곡이 더 커서 검증하지 않았습니다.</div>
    </div>
    """)
