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

SEMI_NEWS_REV = "s5_skhynix_newsroom_terms"

SEMI_TECH_TRENDS: list[dict] = [
    {
        "tag": "Middle · SNC 미세화",
        "color": "#7e22ce",
        "title": "1cnm DRAM & SNC1 / SNC2 2단 분할 콘택",
        "summary": "배관 구멍이 11~12nm급으로 너무 좁아지자, 쇠파이프(금속) 하나만 꽂으면 실리콘이 손상돼 물(데이터)이 새고, 실리콘 파이프(Poly)만 꽂으면 마찰 저항이 너무 커졌습니다. 그래서 하부는 완충관(SNC1: Poly/SiP), 상부는 매끈한 금속관(SNC2: W/Mo)으로 나눈 2단 구조가 표준이 됐습니다.",
    },
    {
        "tag": "Middle · GBL 소재 전환",
        "color": "#b91c1c",
        "title": "GBL(Peri Gate + Cell BL) 금속 교체 (W → Mo·Ru) & NAN Air-Gap",
        "summary": "텅스텐(W) 배관은 벽면 녹 방지 코팅(TiN) 두께가 고정돼 있어, 관이 얇아질수록 실제 물 흐르는 구멍이 급격히 좁아집니다(저항 폭증). 방지 코팅이 거의 필요 없는 신소재 몰리브덴(Mo)·루테늄(Ru)을 쓰고, 배관 옆에 빈 공기층(Air-Gap)을 넣어 옆 배관과의 간섭까지 줄이고 있습니다.",
    },
    {
        "tag": "차세대 셀 구조",
        "color": "#15803d",
        "title": "단층 한계 돌파 — 4F² VG (SK하이닉스 수직 게이트 · 타사 VCT) & 3D DRAM",
        "summary": "지금까지는 단층 주택(6F²)을 억지로 쪼개 왔지만 이제 물리적 한계에 다다랐습니다. SK하이닉스의 차세대 해법은 누워있던 밸브를 수직으로 세우는 ‘4F² VG (Vertical Gate)’ 플랫폼(Back Gate·BLS·PUC 결합, 타사명 4F² VCT)이며, 더 나아가 셀을 아파트처럼 쌓는 ‘3D DRAM’으로 진화합니다.",
    },
    {
        "tag": "AI 메모리 · HBM",
        "color": "#1d4ed8",
        "title": "HBM4 (데이터 고속도로 2배 · 맞춤형 바닥 칩)",
        "summary": "AI GPU가 연산 속도를 못 따라가는 메모리 병목을 깨기 위해, 데이터가 드나드는 차선을 HBM3E(1024차선) → HBM4(2048차선)로 2배 넓혔습니다. 맨 아래층(Base Die)도 TSMC 같은 파운드리 로직 공정으로 만들어 고객 맞춤형 제어 기능을 넣는 추세입니다.",
    },
    {
        "tag": "후공정 · 본딩",
        "color": "#b45309",
        "title": "Advanced MR-MUF vs Cu Hybrid Bonding",
        "summary": "DRAM 칩을 16장 이상 높이 쌓으면 사이에 넣던 미세 납땜 볼(Micro-Bump) 두께와 발열이 발목을 잡습니다. 볼 없이 구리 면끼리 원자 단위로 직접 맞붙이는 ‘하이브리드 본딩’과, 방열·수율이 검증된 SK하이닉스의 ‘고도화 MR-MUF’ 중 무엇을 언제 적용할지가 최대 승부처입니다.",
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
        f'<div style="background:#ffffff; border:1px solid {t["color"]}2a; border-left:4px solid {t["color"]}; border-radius:12px; padding:14px 16px;">'
        f'<span style="font-size:0.80rem; font-weight:800; color:{t["color"]}; background:{t["color"]}14; padding:3px 9px; border-radius:999px;">{t["tag"]}</span>'
        f'<div style="font-size:1.04rem; font-weight:800; color:#1c1917; margin:7px 0 6px 0; line-height:1.4;">{t["title"]}</div>'
        f'<div style="font-size:0.93rem; color:#44403c; line-height:1.62;">{t["summary"]}</div>'
        f'</div>'
        for t in SEMI_TECH_TRENDS
    ]
    return _compact(f"""
    <div class="glass-card" style="padding:20px 22px; margin:8px 0 16px 0;">
      <div style="font-weight:800; font-size:1.14rem; color:#1c1917; margin-bottom:12px;">🧠 2026 DRAM · HBM 핵심 기술 트렌드 브리핑</div>
      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(300px, 1fr)); gap:13px;">
        {"".join(cards)}
      </div>
    </div>
    """)


def render_semi_news_cards_html(articles: list[dict]) -> str:
    if not articles:
        return '<div class="glass-card" style="padding:18px; font-size:0.95rem; color:#57534e;">표시할 최신 기사가 없습니다.</div>'

    rows = []
    for a in articles:
        col = a["cat_color"]
        rows.append(
            f'<a href="{a["link"]}" target="_blank" rel="noopener noreferrer" style="display:block; text-decoration:none; padding:13px 16px; border-bottom:1px solid rgba(28,25,23,0.08); color:inherit;">'
            f'<div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; margin-bottom:4px;">'
            f'<span style="font-size:0.80rem; font-weight:800; color:{col}; background:{col}14; padding:2px 9px; border-radius:999px;">{a["category"]}</span>'
            f'<span style="font-size:0.84rem; color:#78716c; font-variant-numeric:tabular-nums;">{a["publisher"]} · {a["pub_kst"]}</span>'
            f'</div>'
            f'<div style="font-size:1.00rem; font-weight:700; color:#1c1917; line-height:1.48;">{a["title"]} <span style="color:#1e40af; font-size:0.88rem;">↗</span></div>'
            f'</a>'
        )
    return _compact(f"""
    <div class="glass-card" style="padding:10px 14px; margin-top:6px;">
      {"".join(rows)}
    </div>
    """)
