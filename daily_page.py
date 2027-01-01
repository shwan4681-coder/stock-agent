"""☀️ DAILY: 하루에 한 번 보고 끝내는 첫 화면.

① 오늘 할 일 ② 달라진 것 ③ 시장 ④ 강한 곳·약한 곳 ⑤ 뉴스 ⑥ 일정 ⑦ 관심(반도체·모아타운).
새 숫자를 만들지 않고 다른 탭과 같은 기준을 쓴다.
"""

from __future__ import annotations

import csv
import json
import re
from datetime import date, datetime, time as dtime, timedelta
from html import escape
from pathlib import Path
from typing import Callable
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st
import yfinance as yf

import year_review as yr
from leader_timing import STATE_LABEL, THEMES
from market_leaders import ALL_BAROMETER_ETFS
from ui_components import _compact_html

DAILY_REV = "d6_two_stacks"
ROOT = Path(__file__).parent
KST, ET = ZoneInfo("Asia/Seoul"), ZoneInfo("America/New_York")
WD = "월화수목금토일"
STOCK_SCORE = 70  # 내 전략 탭과 같은 기준: 이 점수부터 여윳돈으로 개별 주식

# ---------------------------------------------------------------- 제목을 누르면 가는 곳
# (제목 오른쪽에 보이는 이름, 주식·부동산·반도체, 그 화면에서 미리 골라 둘 메뉴)
_LEADERS = {"nav_page": "👑 주식발굴", "discovery_view_mode": "🔥 월가 주도주 랭킹"}
TARGETS: dict[str, tuple[str, str, dict[str, str]]] = {
    "strategy": ("내 전략", "stock", {"nav_page": "⚖️ 내 전략"}),
    "market": ("시장현황", "stock", {"nav_page": "📊 시장현황"}),
    "macro": ("거시지표", "stock", {"nav_page": "🌍 거시지표"}),
    "leaders": ("주도주", "stock", {**_LEADERS, "leader_page": "🔥 지금 주도주"}),
    "year": ("1년 수익률", "stock", {**_LEADERS, "leader_page": "📆 1년 수익률 정리"}),
    "news": ("시황뉴스", "stock", {"nav_page": "📰 시황뉴스"}),
    "semi": ("반도체 업황", "semi", {"semi_nav_tabs": "💹 현물가 · 반도체 업황"}),
    "moatown": ("부동산 모아타운", "realestate", {"re_nav_tabs": "🏗️ 모아타운"}),
    "calendar": ("전체 일정", "", {}),
}

# ---------------------------------------------------------------- 일정 (해마다 갱신)
# FOMC: 연준 2026-11-12 수정 일정(10월 회의는 금리 결정 없음). CPI·고용: 미 노동통계국. 금통위: 한국은행 2026-10-29 발표.
FOMC = ["2027-01-27", "2027-03-17", "2027-04-28", "2027-06-09", "2027-07-28", "2027-09-15", "2027-11-17"]
CPI = ["2027-01-13", "2027-02-11", "2027-03-10", "2027-04-13", "2027-05-12", "2027-06-10", "2027-07-14", "2027-08-11",
       "2027-09-14", "2027-10-14", "2027-11-10", "2027-12-10"]
JOBS = ["2027-01-08", "2027-02-05", "2027-03-05", "2027-04-02", "2027-05-07", "2027-06-04", "2027-07-02", "2027-08-06",
        "2027-09-03", "2027-10-08", "2027-11-05", "2027-12-03"]
BOK = ["2027-01-14", "2027-02-25", "2027-04-09", "2027-05-27", "2027-07-15", "2027-08-26", "2027-10-15", "2027-11-25"]
US_HOLIDAYS = ["2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18", "2027-07-05", "2027-09-06",
               "2027-11-25", "2027-12-24"]

MARKET = [
    ("^GSPC", "S&P 500", "idx"), ("^IXIC", "나스닥", "idx"), ("QQQM", "QQQM", "usd"), ("QLD", "QLD (2배)", "usd"),
    ("^VIX", "공포지수 VIX", "inv"), ("^TNX", "미국 10년 금리", "rate"), ("KRW=X", "달러/원", "krw"), ("^KS11", "코스피", "idx"),
]
SEMI = [("SOXX", "반도체 ETF"), ("000660.KS", "SK하이닉스"), ("005930.KS", "삼성전자"), ("MU", "마이크론")]


@st.cache_data(ttl=300, show_spinner=False)
def scan_daily(rev: str = DAILY_REV) -> dict[str, dict]:
    """첫 화면에 필요한 시세만 한 번에 받는다: 종목별 마지막 값과 직전 거래일 대비 변화."""
    _ = rev
    syms = sorted({s for s, *_r in MARKET} | {s for s, _n in SEMI} | {s for s, _n in yr.BIG_TECH} | set(THEMES))
    close = yf.download(syms, period="1mo", interval="1d", auto_adjust=False, progress=False)["Close"]
    out = {}
    for s in syms:
        c = close[s].dropna() if s in close.columns else pd.Series(dtype=float)
        if len(c) < 2 or c.iloc[-2] <= 0:
            continue
        out[s] = {
            "price": float(c.iloc[-1]), "prev": float(c.iloc[-2]), "date": c.index[-1].date(),
            "chg": float(c.iloc[-1] / c.iloc[-2] - 1.0) * 100.0,
            "week": float(c.iloc[-1] / c.iloc[max(0, len(c) - 6)] - 1.0) * 100.0,
        }
    if "^IXIC" not in out:
        raise ValueError("지수 시세를 받지 못했습니다")
    return out


# ---------------------------------------------------------------- 저장 파일
def _json(path: str) -> dict:
    try:
        return json.loads((ROOT / path).read_text(encoding="utf-8"))
    except Exception:
        return {}


def score_history(before: date) -> list[tuple[str, int]]:
    """봇이 매일 남긴 매수지수 기록 중 이번 거래일 이전 것."""
    try:
        with (ROOT / "signal_history.csv").open(encoding="utf-8") as f:
            rows = list(csv.reader(f))
        out = {}
        for r in rows[1:]:
            if len(r) > 3 and r[0] < before.isoformat():
                out[r[0]] = int(float(r[3]))
        return sorted(out.items())
    except Exception:
        return []


def latest_news() -> dict:
    briefs = _json("research_news.json").get("daily_briefings") or {}
    return briefs[max(briefs)] if briefs else {}


def moatown() -> dict:
    """모아타운 최근 소식 2건과 일정만 첫 화면에 보인다 (사용자 결정). 탭 안의 자료와 개인 자산 내용은 계속 비밀번호로 잠근다."""
    return _json("realestate/moatown_cafe_news.json").get("latest_summary") or {}


# ---------------------------------------------------------------- 일정
def is_trading_day(d: date) -> bool:
    return d.weekday() < 5 and d.isoformat() not in US_HOLIDAYS


def session_note(now: datetime, last: date) -> str:
    """마지막 거래일과 다음 개장을 한국 시간으로."""
    et = now.astimezone(ET)
    if last == et.date() and et.time() < dtime(16, 0):
        return f"미국장 {last.month}/{last.day}({WD[last.weekday()]}) 장중"
    d = et.date()
    while not (is_trading_day(d) and datetime.combine(d, dtime(9, 30), ET) > now):
        d += timedelta(days=1)
    nxt = datetime.combine(d, dtime(9, 30), ET).astimezone(KST)
    when = "오늘 밤" if nxt.date() == now.astimezone(KST).date() else f"{nxt.month}/{nxt.day}({WD[nxt.weekday()]})"
    return f"미국장 {last.month}/{last.day}({WD[last.weekday()]}) 마감 기준 · 다음 개장 {when} {nxt:%H:%M}"


def upcoming(now: datetime, limit: int = 5, days: int = 45) -> list[dict]:
    """한국 시간 기준 다가오는 일정."""
    ev = []

    def us(d: str, t: dtime, name: str, why: str, icon: str) -> None:
        ev.append((datetime.combine(date.fromisoformat(d), t, ET).astimezone(KST), name, why, icon, True))

    for d in FOMC:
        us(d, dtime(14, 0), "미국 기준금리 발표 (FOMC)", "금리가 시장 예상과 다르면 크게 흔들림", "🏦")
    for d in CPI:
        us(d, dtime(8, 30), "미국 물가 (CPI)", "높으면 금리 인상 걱정이 커짐", "🛒")
    for d in JOBS:
        us(d, dtime(8, 30), "미국 고용보고서", "경기가 식는지 과열인지 확인", "👷")
    for d in BOK:
        ev.append((datetime.combine(date.fromisoformat(d), dtime(10, 0), KST), "한국은행 기준금리", "대출금리와 집값에 영향", "🇰🇷", True))
    for d in US_HOLIDAYS:
        ev.append((datetime.combine(date.fromisoformat(d), dtime(22, 0), KST), "미국 증시 휴장", "이날은 매수 체결 안 됨", "🛌", False))
    for line in moatown().get("upcoming_dates") or []:
        m = re.search(r"(\d{4})년\s*(\d{1,2})월\s*(\d{1,2})일", str(line))
        if m:
            what = str(line).split("): ", 1)[-1] if "): " in str(line) else str(line)[m.end():].lstrip(" :")
            what = re.sub(r"\s*\(장소:.*?\)|\s*\([^)]*도착분\)", "", what).strip()
            try:
                ev.append((datetime(int(m[1]), int(m[2]), int(m[3]), 10, 0, tzinfo=KST), "모아타운", what, "🏘️", False))
            except ValueError:
                pass
    today = now.astimezone(KST).date()
    out = []
    for when, name, why, icon, timed in sorted(ev, key=lambda e: e[0]):
        left = (when.date() - today).days
        if (when > now or (not timed and left >= 0)) and left <= days:
            out.append({"when": when, "name": name, "why": why, "icon": icon, "left": left, "timed": timed})
    return out[:limit]


# ---------------------------------------------------------------- 달라진 것
def find_changes(score: int, prev_score: int | None, q: dict, nasdaq: dict, timing: dict | None, events: list[dict]) -> list[tuple[str, str, str]]:
    """평소와 다른 일만 고른다. 중요한 순서. (아이콘, 내용, 관련 탭)"""
    out: list[tuple[str, str, str]] = []
    if score >= STOCK_SCORE:
        new = prev_score is not None and prev_score < STOCK_SCORE
        out.append(("🚨", f"매수지수 {score}점{' 진입' if new else ''}. 여윳돈으로 개별 주식을 담는 구간입니다", "market"))
    elif prev_score is not None and prev_score >= STOCK_SCORE:
        out.append(("🔕", f"매수지수가 {STOCK_SCORE}점 아래로 내려왔습니다 ({prev_score} → {score}점)", "market"))
    elif prev_score is not None and abs(score - prev_score) >= 8:
        out.append(("🌡️", f"매수지수가 하루에 {score - prev_score:+d}점 움직였습니다 ({prev_score} → {score}점)", "market"))

    def chg(s: str) -> float:
        return q.get(s, {}).get("chg", 0.0)

    ix = chg("^IXIC")
    if abs(ix) >= 2.0:
        out.append(("📉" if ix < 0 else "📈", f"나스닥이 하루에 {ix:+.1f}% 크게 움직였습니다", "market"))
    df = nasdaq.get("df")
    try:
        c = df["Close"].dropna()
        ma = c.rolling(200).mean()
        now_up, was_up = c.iloc[-1] >= ma.iloc[-1], c.iloc[-2] >= ma.iloc[-2]
        if now_up != was_up:
            out.append(("📏", "나스닥이 200일 평균선 " + ("위로 올라왔습니다" if now_up else "아래로 내려갔습니다"), "market"))
        peak = c.cummax()
        dd, dd0 = (c.iloc[-1] / peak.iloc[-1] - 1) * 100, (c.iloc[-2] / peak.iloc[-2] - 1) * 100
        for lv in (-30, -20, -10):
            if dd <= lv < dd0:
                out.append(("🕳️", f"나스닥이 고점보다 {abs(lv)}% 넘게 내려왔습니다 ({dd:.1f}%)", "market"))
                break
    except Exception:
        pass
    v = q.get("^VIX")
    if v and (v["price"] >= 30 > v["prev"] or v["chg"] >= 15):
        out.append(("😨", f"공포지수가 {v['price']:.1f}로 {v['chg']:+.0f}% 뛰었습니다", "macro"))
    t = q.get("^TNX")
    if t and abs(t["price"] - t["prev"]) >= 0.10:
        out.append(("🏦", f"미국 10년 금리가 하루에 {t['price'] - t['prev']:+.2f}%p 움직였습니다", "macro"))
    if abs(chg("KRW=X")) >= 1.0:
        out.append(("💱", f"달러/원 환율이 {chg('KRW=X'):+.1f}% 움직였습니다", "macro"))
    if abs(chg("000660.KS")) >= 5.0:
        out.append(("💾", f"SK하이닉스가 {chg('000660.KS'):+.1f}% 움직였습니다", "semi"))
    if timing:
        for etf, d in timing.get("now", {}).items():
            if d["days"] <= 3 and d["rank"] <= 5:
                out.append(("🆕", f"3개월 주도 TOP 5에 새로 들어온 테마: {ALL_BAROMETER_ETFS[etf]['name_kr']}", "leaders"))
    for e in events:
        if e["left"] <= 1 and e["timed"]:
            out.append((e["icon"], f"{'오늘' if e['left'] == 0 else '내일'} {e['when']:%H:%M} {e['name']}", "calendar"))
    return out[:5]


# ---------------------------------------------------------------- 화면
CSS = """
<style>
[class*="st-key-dycard_"] { background:#fff3d1; border:3px solid #231f1b; border-radius:16px 12px 18px 11px; padding:8px 13px 13px; box-shadow:4px 4px 0 rgba(35,31,27,0.13); gap:0 !important; height:100%; }
[class*="st-key-dybtn_"] { border-bottom:3px solid #231f1b; margin-bottom:11px; width:100% !important; }
[class*="st-key-dybtn_"] button { width:100% !important; min-height:0 !important; display:flex !important; justify-content:space-between !important; align-items:center !important; gap:8px; background:transparent !important; border:0 !important; box-shadow:none !important; padding:5px 4px 7px !important; border-radius:8px !important; color:#231f1b !important; cursor:pointer; }
[class*="st-key-dybtn_"] button > div { width:auto !important; flex:0 1 auto !important; }
[class*="st-key-dybtn_"] button p { font-family:'Jua','Pretendard',sans-serif !important; font-size:21px !important; font-weight:400 !important; line-height:1.2 !important; margin:0 !important; text-align:left; }
[class*="st-key-dybtn_"] button::after { font-family:'Jua','Pretendard',sans-serif; font-size:13px; color:#57503f; background:rgba(35,31,27,0.08); border-radius:999px; padding:3px 10px; white-space:nowrap; }
[class*="st-key-dybtn_"] button:hover { background:#ffe7a8 !important; }
[class*="st-key-dybtn_"] button:hover::after { background:#231f1b; color:#fff; }
[class*="st-key-dybtn_"] button:focus-visible { outline:3px solid #3467eb !important; }
[class*="st-key-dycard_"] .yr-panel { overflow-x:auto; }
/* 같은 줄의 두 카드는 높이를 맞추고, 흰 칸이 남는 높이를 채운다 */
[data-testid="stColumn"]:has([class*="st-key-dycard_"]) > [data-testid="stVerticalBlock"] { height:100%; }
[data-testid="stColumn"]:has([class*="st-key-dycard_"]) > [data-testid="stVerticalBlock"] > div { flex:1 1 auto; }
[class*="st-key-dycard_"] > [data-testid="stElementContainer"]:last-child { flex:1 1 auto; display:flex; flex-direction:column; }
[class*="st-key-dycard_"] [data-testid="stMarkdown"], [class*="st-key-dycard_"] [data-testid="stMarkdown"] > div, [class*="st-key-dycard_"] [data-testid="stMarkdownContainer"] { flex:1 1 auto; display:flex; flex-direction:column; margin-bottom:0 !important; }
[class*="st-key-dycard_"] .yr-wrap { flex:1 1 auto; display:flex; flex-direction:column; }
.dy-top { display:flex; justify-content:space-between; align-items:flex-end; flex-wrap:wrap; gap:6px; margin:4px 2px 12px; }
.dy-top b { font-size:28px; font-weight:400; color:#1c1917; }
.dy-top span { font-size:14px; color:#57503f; }
.dy-act { display:flex; gap:14px; align-items:center; flex-wrap:wrap; }
.dy-score { text-align:center; min-width:112px; border-radius:14px; padding:10px 12px; color:#fff; }
.dy-score b { display:block; font-size:42px; font-weight:400; line-height:1.05; }
.dy-score span { font-size:13px; }
.dy-do { flex:1; min-width:200px; }
.dy-do b { display:block; font-size:22px; font-weight:400; color:#1c1917; line-height:1.3; }
.dy-do span { display:block; font-size:14px; color:#57503f; line-height:1.5; margin-top:3px; }
.dy-spark { display:flex; align-items:flex-end; gap:5px; height:64px; margin-top:12px; border-bottom:3px solid #231f1b; }
.dy-spark div { flex:1; text-align:center; font-size:12px; color:#57503f; display:flex; flex-direction:column; justify-content:flex-end; }
.dy-spark i { display:block; border-radius:5px 5px 0 0; background:#d8cfbd; margin-top:2px; }
.dy-li { display:flex; gap:9px; align-items:flex-start; padding:8px 2px; border-bottom:1px dashed rgba(35,31,27,0.22); font-size:16px; color:#1c1917; line-height:1.42; }
.dy-li:last-child { border-bottom:0; }
.dy-li small { display:block; font-size:13px; color:#6b6252; line-height:1.45; }
.dy-li em { font-style:normal; margin-left:auto; white-space:nowrap; }
.dy-tiles { display:grid; grid-template-columns:repeat(4,1fr); gap:9px; }
.dy-tile { border-radius:11px; padding:9px 10px; background:#f7f5f1; }
.dy-tile.u { background:#e3f5e8; } .dy-tile.d { background:#fde8e8; }
.dy-tile p { margin:0; font-size:13px; color:#57503f; white-space:nowrap; }
.dy-tile b { display:block; font-size:19px; font-weight:400; color:#1c1917; }
.dy-tile span { font-size:15px; }
.dy-up { color:#12803c; } .dy-dn { color:#cf2a2a; } .dy-ev { color:#57503f; }
.dy-dd { min-width:52px; text-align:center; background:#231f1b; color:#fff; border-radius:8px; padding:3px 6px; font-size:14px; }
.dy-dd.h { background:#cf2a2a; }
.dy-calm { text-align:center; padding:22px 6px; font-size:19px; color:#1c1917; line-height:1.5; }
.dy-calm small { display:block; font-size:14px; color:#6b6252; }
.dy-two { display:grid; grid-template-columns:1fr 1fr; gap:12px; }
.dy-two h5 { font-size:15px; font-weight:400; color:#57503f; margin:0 0 2px; padding:0; }
@media (max-width:640px) {
  .dy-tiles { grid-template-columns:repeat(2,1fr); }
  .dy-li { font-size:15px; } .dy-top b { font-size:23px; }
}
</style>
"""


def _c(v: float) -> str:
    return "dy-up" if v > 0.04 else "dy-dn" if v < -0.04 else "dy-ev"


def _action(score: int, color: str, hist: list[tuple[str, int]], last: date) -> str:
    if score >= 85:
        do, sub = "개별 주식을 적극적으로 담을 때", "여윳돈으로 나눠서 사세요. QQQM·QLD 자동매수는 그대로 둡니다."
    elif score >= STOCK_SCORE:
        do, sub = "개별 주식을 담을 때", "여윳돈으로 나눠서 사세요. QQQM·QLD 자동매수는 그대로 둡니다."
    else:
        do, sub = "할 일 없음. 8:2 자동매수 그대로", f"개별 주식은 기다리기. {STOCK_SCORE}점까지 {STOCK_SCORE - score}점 남았습니다."
    bars = [*hist[-6:], (last.isoformat(), score)]
    spark = "".join(
        f'<div>{s}<i style="height:{max(3, s * 0.42):.0f}px;{f" background:{color};" if i == len(bars) - 1 else ""}"></i></div>'
        for i, (_d, s) in enumerate(bars)
    )
    label = " ".join(
        f'<span style="flex:1; text-align:center;">{int(d[5:7])}/{int(d[8:10])}</span>' for d, _s in bars
    )
    return (
        f'<div class="dy-act"><div class="dy-score" style="background:{color};"><span>매수지수</span><b>{score}</b><span>/ 100</span></div>'
        f'<div class="dy-do"><b>{do}</b><span>{sub}</span></div></div>'
        f'<div class="dy-spark">{spark}</div><div style="display:flex; gap:5px; font-size:12px; color:#78716c; margin-top:3px;">{label}</div>'
    )


def _market(q: dict, fg: dict) -> str:
    tiles = []
    for s, name, kind in MARKET:
        d = q.get(s)
        if not d:
            continue
        p, ch = d["price"], d["chg"]
        val = {"usd": f"${p:,.2f}", "rate": f"{p:.2f}%", "krw": f"{p:,.0f}원", "inv": f"{p:.1f}"}.get(kind, f"{p:,.0f}")
        mark = f"{p - d['prev']:+.2f}%p" if kind == "rate" else f"{ch:+.1f}%"
        # 공포지수·금리·환율은 오르는 것이 좋은 일이 아니라서 색을 칠하지 않는다
        tone = "" if kind in ("inv", "rate", "krw") else (" u" if ch > 0.04 else " d" if ch < -0.04 else "")
        cls = "dy-ev" if kind in ("inv", "rate", "krw") else _c(ch)
        tiles.append(f'<div class="dy-tile{tone}"><p>{escape(name)}</p><b>{val}</b><span class="{cls}">{mark}</span></div>')
    try:
        fear = f'<div style="font-size:14px; color:#57503f; margin-top:9px;">공포·탐욕 지수 {float(fg["score"]):.0f}점 ({escape(str(fg.get("kr_label") or _fg_word(float(fg["score"]))))}) · 0에 가까울수록 공포</div>'
    except Exception:
        fear = ""
    return f'<div class="dy-tiles">{"".join(tiles)}</div>{fear}'


def _fg_word(v: float) -> str:
    return "극단적 공포" if v < 25 else "공포" if v < 45 else "중립" if v < 55 else "탐욕" if v < 75 else "극단적 탐욕"


def _themes(q: dict, timing: dict | None) -> str:
    rows = sorted(((ALL_BAROMETER_ETFS[e]["name_kr"], q[e]["chg"]) for e in THEMES if e in q), key=lambda r: -r[1])

    def li(items: list[tuple[str, float]]) -> str:
        return "".join(f'<div class="dy-li">{escape(n)}<em class="{_c(v)}">{v:+.1f}%</em></div>' for n, v in items)

    html = f'<div class="dy-two"><div><h5>🔥 오늘 강한 곳</h5>{li(rows[:4])}</div><div><h5>🧊 오늘 약한 곳</h5>{li(rows[::-1][:4])}</div></div>'
    lead = sorted((d["rank"], e, d) for e, d in ((timing or {}).get("now") or {}).items() if d["rank"] <= 1)
    if lead:
        _r, e, d = lead[0]
        state = STATE_LABEL.get(d["state"], ("",))[0]
        html += (
            f'<div style="font-size:15px; background:#fff3d1; border-radius:9px; padding:8px 11px; margin-top:10px; color:#1c1917;">'
            f'👑 3개월 주도 1위는 {ALL_BAROMETER_ETFS[e]["name_kr"]} ({d["days"] / 21:.1f}개월째, {state})</div>'
        )
    return html


def _clip(text: str, n: int) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= n else text[:n].rsplit(" ", 1)[0] + "…"


NEWS_LINES = 5


def pick_news(b: dict) -> list[tuple[str, str]]:
    """시장 소식 3줄 + 종목 소식 2줄. 지수 등락은 ③ 시장 칸과 겹치므로 뒤로 미루고, 한쪽이 모자라면 다른 쪽으로 채운다."""
    themes = [("📰", str(t)) for t in b.get("key_themes") or []]
    themes.sort(key=lambda x: "3대 지수" in x[1].partition(":")[0])
    stocks = [("🏢", str(t)) for t in b.get("sector_stock_moves") or []]
    n_stock = min(2, len(stocks))
    n_theme = min(NEWS_LINES - n_stock, len(themes))
    return themes[:n_theme] + stocks[: NEWS_LINES - n_theme]


def _news(b: dict) -> str:
    items = []
    for icon, t in pick_news(b):
        head, _sep, body = t.partition(":")
        if not body:
            head, body = _clip(head, 34), head
        items.append(f'<div class="dy-li"><span>{icon}</span><div>{escape(head.strip())}<small>{escape(_clip(body, 130))}</small></div></div>')
    if not items:
        return '<div class="dy-calm">아직 오늘 뉴스 정리가 없습니다</div>'
    watch = [_clip(str(w), 70) for w in (b.get("watch_next") or [])[:1]]
    if watch:
        items.append(f'<div class="dy-li"><span>👀</span><div>지켜볼 것<small>{escape(watch[0])}</small></div></div>')
    return "".join(items)


def _events(events: list[dict]) -> str:
    if not events:
        return '<div class="dy-calm">45일 안에 등록된 일정이 없습니다</div>'
    out = []
    for e in events:
        w = e["when"]
        dd = "오늘" if e["left"] == 0 else f"D-{e['left']}"
        hm = f" {w:%H:%M}" if e["timed"] else ""
        out.append(
            f'<div class="dy-li"><span class="dy-dd{" h" if e["left"] <= 1 else ""}">{dd}</span><div>{e["icon"]} {escape(e["name"])}'
            f'<small>{w.month}/{w.day}({WD[w.weekday()]}){hm} · {escape(_clip(e["why"], 46))}</small></div></div>'
        )
    return "".join(out)


def _semi(q: dict) -> str:
    half = [
        "".join(f'<div class="dy-li">{n}<em class="{_c(q[s]["chg"])}">{q[s]["chg"]:+.1f}%</em></div>' for s, n in part if s in q)
        for part in (SEMI[:2], SEMI[2:])
    ]
    return f'<div class="dy-two"><div>{half[0]}</div><div>{half[1]}</div></div>'


def _moa(moa: dict) -> str:
    out = ""
    for line in reversed((moa.get("recent_milestones") or [])[-2:]):
        when, _sep, what = str(line).partition(":")
        if what:
            out += f'<div class="dy-li"><div>{escape(_clip(what, 60))}<small>{escape(when.strip())}</small></div></div>'
    return out or '<div class="dy-li">새 소식 없음</div>'


@st.dialog("📅 다가오는 일정 전체", width="large")
def _calendar_dialog() -> None:
    events = upcoming(datetime.now(KST), limit=100, days=370)
    st.markdown(f'{yr.CSS}{CSS}<div class="yr-wrap">{_events(events)}</div>', unsafe_allow_html=True)
    st.caption("한국 시간 기준 · 출처: 미국 연준, 미국 노동통계국, 한국은행, 모아타운 카페. 일정은 바뀔 수 있습니다.")


def _card(n: int, title: str, target: str, body: str, go: Callable[[str], None]) -> None:
    """제목이 버튼인 포스터. 누르면 관련 탭이 열린다."""
    with st.container(key=f"dycard_{n}"):
        if target == "calendar":
            if st.button(title, key=f"dybtn_{n}", width="stretch"):
                _calendar_dialog()
        else:
            st.button(title, key=f"dybtn_{n}", width="stretch", on_click=go, args=(target,))
        st.markdown(_compact_html(f'<div class="yr-wrap"><div class="yr-panel">{body}</div></div>'), unsafe_allow_html=True)


def render_daily_page(q: dict, idx: dict, data: dict, timing: dict | None, now: datetime, go: Callable[[str], None]) -> None:
    last = q["^IXIC"]["date"]
    score = int(round(float(idx["score"])))
    hist = score_history(last)
    events = upcoming(now)
    changes = find_changes(score, hist[-1][1] if hist else None, q, data.get("nasdaq_comp") or data["nasdaq"], timing, events)
    change_html = (
        "".join(f'<div class="dy-li"><span>{i}</span><div>{escape(t)}</div></div>' for i, t, _g in changes)
        or '<div class="dy-calm">😌 평소와 다른 일이 없습니다<small>하던 대로 하시면 됩니다</small></div>'
    )
    news = latest_news()
    news_day = str(news.get("date", ""))[5:]
    tech = sorted(({"symbol": s, "name": n, "ret": q[s]["chg"], "sub": None} for s, n in yr.BIG_TECH if s in q), key=lambda r: -r["ret"])
    today = now.astimezone(KST)
    cards = [
        ("① 오늘 할 일", "strategy", _action(score, idx["color"], hist, last)),
        ("② 달라진 것", changes[0][2] if changes else "market", change_html),
        ("③ 시장은 어땠나", "market", _market(q, data.get("fear_greed") or {})),
        ("④ 어디가 강했나", "leaders", _themes(q, timing)),
        ("⑤ 빅테크", "year", yr._columns(tech, height=150, up="#12a150")),
        ("⑥ 반도체", "semi", _semi(q)),
        ("⑦ 다가오는 일정", "calendar", _events(events)),
        (f"⑧ 뉴스 5줄 ({news_day})" if news_day else "⑧ 뉴스 5줄", "news", _news(news)),
        ("⑨ 모아타운", "moatown", _moa(moatown())),
    ]
    tags = "".join(f'.st-key-dybtn_{n} button::after {{ content:"{TARGETS[t][0]} ›"; }}' for n, (_h, t, _b) in enumerate(cards, 1))
    st.markdown(
        yr.CSS + CSS + f"<style>{tags}</style>"
        + f'<div class="yr-wrap"><div class="dy-top"><b>☀️ {today.month}월 {today.day}일 {WD[today.weekday()]}요일</b>'
        + f"<span>{session_note(now, last)}</span></div></div>",
        unsafe_allow_html=True,
    )
    for left in (1, 3):
        for col, n in zip(st.columns(2, gap="medium"), (left, left + 1)):
            with col:
                _card(n, *cards[n - 1], go)
    # 뉴스가 길어서 아래쪽은 줄을 맞추지 않고 두 기둥으로 쌓는다 (짧은 칸이 억지로 늘어나지 않게)
    for col, stack in zip(st.columns(2, gap="medium"), ((5, 6, 7), (8, 9))):
        with col:
            for n in stack:
                _card(n, *cards[n - 1], go)
