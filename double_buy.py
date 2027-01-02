"""매수지수 70점 이상인 주에 2배로 사면 나아지는가 (내 전략 탭의 검증).

2배로 사려면 돈이 더 필요하므로, 그 돈의 출처에 따라 세 가지로 나눠 본다.
  A. 밖에서 새 돈을 더 넣는 경우    : 같은 금액을 매주 고르게 나눠 넣은 경우와 비교
  B. 매주 들어오는 돈은 같은 경우   : 평소에 일부를 떼어 현금(단기국채 이자)으로 모았다가 70점에 쓴다
  C. 모아둔 목돈을 나눠 사는 경우   : 50주 분할, 70점인 주에는 두 번 치를 산다. 남은 돈은 단기국채 이자
모두 QQQM 80 : QLD 20으로 사고 팔지 않는다. 점수는 매수 전날 값.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from ui_components import _compact_html

DOUBLE_REV = "db1"
SPLIT = np.array([0.8, 0.2])
LUMP_WEEKS = 50
YEAR = 365.25 / 7


def weekly_inputs(prices: pd.DataFrame, prev_scores: np.ndarray, week_start: np.ndarray, tbill_pct: pd.Series) -> dict:
    idx = prices.index[week_start]
    rate = tbill_pct.reindex(tbill_pct.index.union(idx)).ffill().reindex(idx).fillna(0.0).clip(lower=0).to_numpy(float) / 100.0
    return {"idx": idx, "P": prices.loc[week_start, ["QQQ", "QLD"]].to_numpy(float), "score": np.asarray(prev_scores, float)[week_start],
            "cash": (1.0 + rate) ** (1.0 / YEAR)}


def _irr(buys: np.ndarray, final: float) -> float:
    """매주 buys[k]를 넣고 마지막 주에 final이 됐을 때의 연환산 수익률."""
    lo, hi = -0.02, 0.05
    age = np.arange(len(buys) - 1, -1, -1)
    for _ in range(80):
        mid = (lo + hi) / 2.0
        lo, hi = (mid, hi) if float(np.sum(buys * (1.0 + mid) ** age)) < final else (lo, mid)
    return (1.0 + (lo + hi) / 2.0) ** YEAR - 1.0


def account(P: np.ndarray, buys: np.ndarray) -> dict:
    hold = (np.cumsum(buys[:, None] * SPLIT / P, axis=0) * P).sum(axis=1)
    inv = np.cumsum(buys)
    # 새로 넣은 돈이 하락을 가리지 않도록 매수 직전 값으로 낙폭을 잰다
    before = hold - buys
    peak = np.maximum.accumulate(hold)
    return {"final": float(hold[-1]), "invested": float(inv[-1]), "irr": _irr(buys, float(hold[-1])),
            "mdd": float(min((before[1:] / peak[:-1] - 1.0).min(), 0.0)), "worst": float((hold / inv - 1.0).min())}


def extra_money(d: dict, th: float = 70.0) -> dict:
    hot = d["score"] >= th
    n = len(hot)
    dbl = 1.0 + hot
    return {"plain": account(d["P"], np.ones(n)), "double": account(d["P"], dbl), "even": account(d["P"], np.full(n, dbl.mean()))}


def saved_money(d: dict, years: int, save: float, th: float = 70.0) -> dict:
    """모든 시작 주에 대해: 매주 1씩 들어올 때 save만큼 떼어 모았다가 70점인 주에 최대 1만큼 더 산다 ÷ 전부 바로 산다."""
    P, c, hot = d["P"], d["cash"], d["score"] >= th
    n = round(years * YEAR)
    s = np.arange(len(P) - n)
    if not len(s):
        return {}
    G = P[1:] / P[:-1]
    a, b, cash = np.zeros((len(s), 2)), np.zeros((len(s), 2)), np.zeros(len(s))
    for k in range(n):
        i = s + k
        cash += save
        more = np.where(hot[i], np.minimum(cash, 1.0), 0.0)
        cash = (cash - more) * c[i]
        a = (a + (1.0 - save + more)[:, None] * SPLIT) * G[i]
        b = (b + SPLIT) * G[i]
    r = (a.sum(axis=1) + cash) / b.sum(axis=1)
    return {"n": len(s), "win": float((r > 1).mean()), "median": float(np.median(r)), "worst": float(r.min()), "best": float(r.max())}


def lump_money(d: dict, years: int, th: float = 70.0) -> dict:
    """모든 시작 주에 대해: 목돈 1을 50주로 나눠 사기, 70점인 주에는 두 번 치 ÷ 매주 같은 금액."""
    P, c, hot = d["P"], d["cash"], d["score"] >= th
    n = round(years * YEAR)
    s = np.arange(len(P) - n)
    if not len(s):
        return {}
    G = P[1:] / P[:-1]
    unit = 1.0 / LUMP_WEEKS

    def run(double: bool) -> tuple[np.ndarray, np.ndarray]:
        hold, cash, done = np.zeros((len(s), 2)), np.ones(len(s)), np.full(len(s), n)
        left = np.ones(len(s))  # 아직 사지 않은 원금 (이자는 마지막에 함께 산다)
        for k in range(n):
            i = s + k
            want = np.minimum(left, unit * (1.0 + (hot[i] if double else 0.0)))
            last = (left - want) < 1e-9
            pay = np.where(last, cash, want)
            left = np.where(last, 0.0, left - want)
            done = np.where(last & (done == n), k + 1, done)
            hold = (hold + pay[:, None] * SPLIT) * G[i]
            cash = (cash - pay) * c[i]
        return hold.sum(axis=1) + cash, done

    plain, _ = run(False)
    dbl, weeks = run(True)
    r = dbl / plain
    hit = np.array([hot[i:i + LUMP_WEEKS].any() for i in s])
    out = {"n": len(s), "hit_rate": float(hit.mean())}
    for name, m in (("all", np.ones(len(s), bool)), ("hit", hit)):
        if m.any():
            out[name] = {"win": float((r[m] > 1 + 1e-9).mean()), "median": float(np.median(r[m])), "worst": float(r[m].min()),
                         "best": float(r[m].max()), "weeks": float(np.median(weeks[m]))}
    return out


def after_buy(d: dict, years: int, th: float = 70.0) -> dict:
    """70점인 주에 산 8:2가 years년 뒤 얼마나 올랐나, 아무 주와 비교."""
    P, n = d["P"], round(years * YEAR)
    f = (P[n:] / P[:-n]) @ SPLIT - 1.0
    hot = d["score"][: len(f)] >= th
    return {"hot": float(np.median(f[hot])) if hot.any() else None, "all": float(np.median(f)), "n": int(hot.sum())}


def episodes(d: dict, th: float = 70.0, gap: int = 13) -> list[tuple[str, int]]:
    """70점 이상인 주를 석 달 안에 이어지면 한 번으로 묶는다: (첫 주 연월, 주 수)."""
    out: list[list] = []
    last = -999
    for i in np.flatnonzero(d["score"] >= th):
        if i - last > gap:
            out.append([d["idx"][i].strftime("%Y.%m"), 0])
        out[-1][1] += 1
        last = i
    return [tuple(x) for x in out]


def analyze(d: dict) -> dict:
    hot = d["score"] >= 70
    return {
        "from": d["idx"][0].strftime("%Y.%m"), "to": d["idx"][-1].strftime("%Y.%m"), "weeks": len(hot), "hot": int(hot.sum()), "episodes": episodes(d),
        "A": extra_money(d),
        "B": {(y, s): saved_money(d, y, s) for y in (5, 10) for s in (0.05, 0.10, 0.20)},
        "C": {y: lump_money(d, y) for y in (1, 3, 5)},
        "after": {y: after_buy(d, y) for y in (1, 3, 5)},
        "th": {t: {"weeks": int((d["score"] >= t).sum()), "B10": saved_money(d, 10, 0.10, t).get("median"), "C3": (lump_money(d, 3, t).get("hit") or {}).get("median"),
                   "A": extra_money(d, t)["double"]["final"] / extra_money(d, t)["even"]["final"]} for t in (60, 65, 70, 75, 80)},
    }


@st.cache_data(ttl=21600, show_spinner=False)
def load_double_buy(mode: str, rev: str = DOUBLE_REV) -> dict:
    import leverage_strategy as ls

    prices = ls.load_strategy_prices(mode)
    return analyze(weekly_inputs(prices, ls._prev_scores(prices.index, ls.load_score_history()), ls._week_starts(prices.index), ls._history("^IRX", "1993-01-01")))


# ---------------------------------------------------------------- 화면
def _pct(x: float, plus: bool = True) -> str:
    return f"{x * 100:+.1f}%" if plus else f"{x * 100:.1f}%"


def _table(head: list[str], rows: list[list[str]]) -> str:
    th = "".join(f'<th style="padding:7px 8px; text-align:{"left" if i == 0 else "right"};">{h}</th>' for i, h in enumerate(head))
    tr = "".join("<tr>" + "".join(f'<td style="padding:8px; text-align:{"left" if i == 0 else "right"}; color:#1c1917;">{c}</td>' for i, c in enumerate(r)) + "</tr>" for r in rows)
    return f'<div style="overflow-x:auto;"><table style="width:100%; border-collapse:collapse; font-size:0.84rem;"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def render_double_buy_html(r: dict, weekly_man: int) -> str:
    def t(x: str) -> str:
        return f'<div style="font-weight:800; font-size:0.95rem; color:#1c1917; margin:16px 0 6px 0;">{x}</div>'

    a = r["A"]
    names = (("plain", "지금처럼 매주 같은 금액"), ("double", "70점인 주만 2배"), ("even", "2배와 같은 총액을 매주 고르게"))
    eok = lambda v: f"{v * weekly_man / 1e4:,.2f}억"
    html = f'<div style="font-size:0.82rem; color:#57534e;">{r["from"]} ~ {r["to"]} · 70점 이상이었던 주 {r["hot"]}번 (전체의 {r["hot"] / r["weeks"] * 100:.1f}%) · '
    html += f'뭉치로 세면 {len(r["episodes"])}번: ' + ", ".join(f"{m}({n}주)" for m, n in r["episodes"]) + "</div>"
    html += t("① 밖에서 새 돈을 더 넣는 경우") + _table(
        ["방법", "넣은 돈", "지금 금액", "연환산", "계좌 최대 하락"],
        [[n, eok(a[k]["invested"]), f"<b>{eok(a[k]['final'])}</b>", _pct(a[k]["irr"], False), f"{a[k]['mdd'] * 100:.0f}%"] for k, n in names])
    html += t("② 매주 들어오는 돈은 같고, 평소에 떼어 모았다가 70점에 쓰는 경우") + _table(
        ["평소에 떼어 두는 비율", "5년 뒤 (중간값)", "5년 이긴 비율", "10년 뒤 (중간값)", "10년 이긴 비율"],
        [[f"{s * 100:.0f}%"] + [x for y in (5, 10) for x in ((_pct(r["B"][(y, s)]["median"] - 1), f"{r['B'][(y, s)]['win'] * 100:.0f}%") if r["B"][(y, s)] else ("-", "-"))] for s in (0.05, 0.10, 0.20)])
    rows = []
    for y in (1, 3, 5):
        c = r["C"][y]
        if c and "hit" in c:
            h = c["hit"]
            rows.append([f"{y}년 뒤", _pct(h["median"] - 1), f"{h['win'] * 100:.0f}%", f"{_pct(h['worst'] - 1)} ~ {_pct(h['best'] - 1)}", f"{h['weeks']:.0f}주"])
    html += t("③ 목돈을 50주로 나눠 사다가 70점인 주만 2배로 사는 경우") + _table(["시점", "매주 같은 금액보다 (중간값)", "이긴 비율", "최악 ~ 최고", "다 사는 데"], rows)
    html += f'<div style="font-size:0.8rem; color:#57534e; margin-top:6px;">50주 안에 70점이 한 번이라도 나온 경우만 셌습니다 (전체 시작 시점의 {r["C"][1]["hit_rate"] * 100:.0f}%). 나머지는 두 방법의 결과가 같습니다.</div>'
    return _compact_html(f'<div class="glass-card" style="padding:18px 20px; margin-bottom:14px;">{html}</div>')
