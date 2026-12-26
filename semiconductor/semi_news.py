"""Curated 2026 DRAM/HBM Tech Trends & Live Google News RSS Feed."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta, timezone
from email.utils import parsedate_to_datetime
import re
from urllib.parse import quote
import xml.etree.ElementTree as ET

import requests
import streamlit as st

SEMI_NEWS_REV = "s1_semi_news_v1"

SEMI_TECH_TRENDS: list[dict] = [
    {
        "tag": "MOL · 콘택 미세화",
        "color": "#7e22ce",
        "title": "1c nm DRAM & SNC1 / SNC2 분할 콘택 표준화",
        "summary": "선폭이 11~12nm급으로 줄며 단일 SNC로는 접합 손상(tREF)과 저항(Rc)을 동시에 제어할 수 없게 되어, 하부 Poly-Si/SiP(SNC1) + 오믹 TiSi₂/TiN + 상부 W/Mo(SNC2) 2단 분할 구조가 핵심 표준으로 자리잡았습니다.",
    },
    {
        "tag": "배선 · 소재 전환",
        "color": "#b91c1c",
        "title": "BL / WL 저저항화 — W → Mo(몰리브덴)·Ru(루테늄) & Air-Gap",
        "summary": "텅스텐(W)은 TiN Barrier 두께 때문에 좁은 선폭에서 저항이 급증합니다. Barrier-less 증착이 가능한 Mo·Ru 도입과 유전율 k≈1.0 Air-Gap 스페이서로 R·C 지연을 동시 개선하고 있습니다.",
    },
    {
        "tag": "차세대 셀 구조",
        "color": "#15803d",
        "title": "6F² 한계 돌파 — 4F² VCT & 3D DRAM 경쟁 가속",
        "summary": "1d nm 이후 수직 채널 트랜지스터(4F² VCT)로 셀 면적을 ~33% 줄이고, 장기적으로 3D NAND식 적층형 3D DRAM 개발에 삼성·SK하이닉스·TSMC·CXMT까지 뛰어든 상황입니다.",
    },
    {
        "tag": "AI 메모리 · HBM",
        "color": "#1d4ed8",
        "title": "HBM4 (2048-bit I/O · Custom Base Die)",
        "summary": "HBM3E(1024-bit) 대비 I/O 폭을 2배로 넓힌 HBM4는 최하단 Base Die를 파운드리 로직 공정으로 제작해 AI 가속기와 고객 맞춤형(Custom) 통합을 가속합니다.",
    },
    {
        "tag": "후공정 · 본딩",
        "color": "#b45309",
        "title": "Advanced MR-MUF vs Cu Hybrid Bonding 전략 경쟁",
        "summary": "16단(16H) 이상 고적층 HBM에서는 범프 높이 한계와 방열 때문에 마이크로범프를 없앤 Cu-to-Cu 하이브리드 본딩과 고도화 MR-MUF 간 채택 시점·수율 경쟁이 핵심 관전 포인트입니다.",
    },
]

NEWS_QUERIES: list[tuple[str, str, str]] = [
    ("💾 DRAM·HBM", "#1d4ed8", "SK하이닉스 HBM4 OR DDR5 OR 1c D램"),
    ("🔬 미세공정·패키징", "#7e22ce", "반도체 하이브리드 본딩 OR MR-MUF OR EUV OR 3D D램 OR 4F2"),
    ("🌐 글로벌·AI 칩", "#15803d", "엔비디아 HBM OR TSMC CoWoS OR 마이크론 D램"),
]


def _compact(html: str) -> str:
    return "\n".join(line.strip() for line in html.splitlines() if line.strip())


def _fetch_single_feed(category: str, color: str, query: str) -> list[dict]:
    url = f"https://news.google.com/rss/search?q={quote(query)}&hl=ko&gl=KR&ceid=KR:ko"
    try:
        resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
        if resp.status_code != 200:
            return []
        root = ET.fromstring(resp.text)
    except Exception:
        return []

    kst = timezone(timedelta(hours=9))
    out: list[dict] = []
    for item in root.findall(".//item")[:22]:
        raw_title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        pub_raw = (item.findtext("pubDate") or "").strip()
        if not raw_title or not link:
            continue

        publisher = ""
        title = raw_title
        if " - " in raw_title:
            parts = raw_title.rsplit(" - ", 1)
            title, publisher = parts[0].strip(), parts[1].strip()

        ts = 0.0
        pub_kst = ""
        if pub_raw:
            try:
                dt = parsedate_to_datetime(pub_raw).astimezone(kst)
                ts = dt.timestamp()
                pub_kst = dt.strftime("%Y-%m-%d %H:%M")
            except Exception:
                pub_kst = pub_raw[:16]

        out.append(
            {
                "category": category,
                "cat_color": color,
                "title": title,
                "publisher": publisher or "뉴스",
                "link": link,
                "pub_kst": pub_kst,
                "ts": ts,
            }
        )
    return out


@st.cache_data(ttl=1800, show_spinner=False)
def fetch_semi_trend_news() -> list[dict]:
    """Fetch and deduplicate live Korean semiconductor/DRAM/HBM trend news via Google News RSS."""
    all_items: list[dict] = []
    with ThreadPoolExecutor(max_workers=3) as pool:
        futs = [pool.submit(_fetch_single_feed, cat, col, q) for cat, col, q in NEWS_QUERIES]
        for fut in futs:
            try:
                all_items.extend(fut.result(timeout=12))
            except Exception:
                continue

    seen: set[str] = set()
    deduped: list[dict] = []
    for it in sorted(all_items, key=lambda x: x["ts"], reverse=True):
        key = re.sub(r"[^0-9a-z가-힣]", "", it["title"].lower())[:42]
        if not key or key in seen:
            continue
        seen.add(key)
        deduped.append(it)
    return deduped[:45]


def render_tech_trend_cards_html() -> str:
    cards = [
        f'<div style="background:#ffffff; border:1px solid {t["color"]}2a; border-left:3.5px solid {t["color"]}; border-radius:11px; padding:11px 13px;">'
        f'<span style="font-size:0.65rem; font-weight:800; color:{t["color"]}; background:{t["color"]}14; padding:2px 7px; border-radius:999px;">{t["tag"]}</span>'
        f'<div style="font-size:0.88rem; font-weight:800; color:#1c1917; margin:5px 0 4px 0; line-height:1.35;">{t["title"]}</div>'
        f'<div style="font-size:0.75rem; color:#57534e; line-height:1.5;">{t["summary"]}</div>'
        f'</div>'
        for t in SEMI_TECH_TRENDS
    ]
    return _compact(f"""
    <div class="glass-card" style="padding:16px 18px; margin:6px 0 14px 0;">
      <div style="font-weight:800; font-size:0.96rem; color:#1c1917; margin-bottom:10px;">🧠 2026 DRAM · HBM 핵심 기술 트렌드 브리핑</div>
      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(260px, 1fr)); gap:10px;">
        {"".join(cards)}
      </div>
    </div>
    """)


def render_semi_news_cards_html(articles: list[dict]) -> str:
    if not articles:
        return '<div class="glass-card" style="padding:18px; color:#57534e;">표시할 최신 기사가 없습니다.</div>'

    rows = []
    for a in articles:
        col = a["cat_color"]
        rows.append(
            f'<a href="{a["link"]}" target="_blank" rel="noopener noreferrer" style="display:block; text-decoration:none; padding:11px 13px; border-bottom:1px solid rgba(28,25,23,0.07); color:inherit;">'
            f'<div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; margin-bottom:3px;">'
            f'<span style="font-size:0.67rem; font-weight:800; color:{col}; background:{col}14; padding:1px 7px; border-radius:999px;">{a["category"]}</span>'
            f'<span style="font-size:0.71rem; color:#78716c; font-variant-numeric:tabular-nums;">{a["publisher"]} · {a["pub_kst"]}</span>'
            f'</div>'
            f'<div style="font-size:0.88rem; font-weight:700; color:#1c1917; line-height:1.42;">{a["title"]} <span style="color:#1e40af; font-size:0.75rem;">↗</span></div>'
            f'</a>'
        )
    return _compact(f"""
    <div class="glass-card" style="padding:10px 14px; margin-top:6px;">
      {"".join(rows)}
    </div>
    """)
