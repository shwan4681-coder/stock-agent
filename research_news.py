"""Daily Truefriend / GlobalMonitor Einfomax US market research PDF collector,
Gemini 2.5 Flash deep multimodal summarizer (with structured PDF fallback),
and Streamlit luxury UI renderer.
"""

from __future__ import annotations

import argparse
import base64
from datetime import datetime, timedelta, timezone
import html
import io
import json
import os
import re
import tempfile
import time
from typing import Any

from pypdf import PdfReader
import requests

RESEARCH_REV = "r2_tables_and_charts"

TRUEFRIEND_PAGE_URL = "https://www.truefriend.com/main/bond/research/_static/TF03cc030300.jsp"
EINFOMAX_LIST_URL = "https://globalmonitor.einfomax.co.kr/bizrpt/reportlist"
EINFOMAX_PDF_URL = "https://rreport.einfomax.co.kr/report/{secure_id}.pdf"
EINFOMAX_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Referer": "https://globalmonitor.einfomax.co.kr/ht_usa.html",
    "Origin": "https://globalmonitor.einfomax.co.kr",
    "Content-Type": "application/json;charset=UTF-8",
}

REPORT_CATEGORIES = {
    "usa_all": {"lscCd": 700, "sscCd": "524910,521090,523050,523070"},
    "usa_economy": {"lscCd": 130, "sscCd": "523050,523070"},
}

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "research_news.json")
GEMINI_MODEL = "gemini-3.5-flash-lite"
GEMINI_FALLBACK_MODELS = ("gemini-3.5-flash-lite", "gemini-3.1-flash-lite")
GEMINI_MAX_INLINE_PDF_BYTES = 12 * 1024 * 1024
GEMINI_MAX_TEXT_CHARS = 60000
MAX_STORED_REPORTS = 45
VISUALS_REV = 3  # 표·차트 정리 방식이 바뀌면 올린다: 최근 리포트부터 다시 만든다
MAX_DAILY_BRIEFINGS = 5

KST = timezone(timedelta(hours=9))

ALLOWED_SENTIMENTS = ("강세", "약세", "혼조", "중립")
ALLOWED_CATEGORIES = ("미국시황", "매크로·경제", "채권·금리", "개별종목", "산업·테마")

BOILERPLATE_MARKERS = (
    "compliance notice",
    "본 조사분석자료는",
    "조사분석자료는 유가증권",
    "기관투자자 또는 제 3 자",
    "기관투자자 또는 제3자",
    "외부의 부당한 압력",
    "무단으로 인용",
    "법적 분쟁에서 증거",
    "어떠한 책임도 지지",
    "정확성이나 완전성을 보장할 수 없",
    "투자자 자신의 판단과 책임",
    "고지사항",
    "투자의견 및 목표주가 변경내역",
    "투자의견 안내",
    "재배포 할 수 없",
    "복제 및 배포",
    "copyright",
    "all rights reserved",
    "disclaimer",
    "본 자료에 게재된 내용",
    "본 자료는 고객의 투자",
    "동 자료에 게시된 내용",
    "당사는 동 자료를",
    "작성되었음을 확인합니다",
    "담당 애널리스트",
    "이 자료는 금융투자",
    "투자판단의 최종 책임",
    "해외상품지원파트",
    "tel:",
    "fax:",
    "e-mail",
    "@truefriend.com",
    "@kiwoom.com",
    "@db-fi.com",
)


def _now_kst_str() -> str:
    return datetime.now(KST).strftime("%Y-%m-%d %H:%M KST")


def _clean_html_text(raw: str) -> str:
    text = re.sub(r"<[^>]+>", "", raw or "")
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def _parse_official_bullets(summary_html: str, summary_plain: str = "") -> list[str]:
    source = summary_html or summary_plain or ""
    parts = re.split(r"<br\s*/?>|\r?\n", source, flags=re.I)
    bullets: list[str] = []
    for part in parts:
        cleaned = _clean_html_text(part)
        cleaned = re.sub(r"^[-•·▪▸▶■□◆◇*\u2022\uf09f\uf0a7]+\s*", "", cleaned).strip()
        if len(cleaned) >= 6:
            bullets.append(cleaned)
    if not bullets and summary_plain:
        fallback = _clean_html_text(summary_plain)
        for seg in re.split(r"(?<=[.!?다요])\s+(?=-|\S)", fallback):
            seg = re.sub(r"^[-•·▪▸▶■□◆◇*]+\s*", "", seg).strip()
            if len(seg) >= 8:
                bullets.append(seg)
    return bullets


def _format_write_time(raw_time: str) -> str:
    t = re.sub(r"\D", "", str(raw_time or ""))
    if len(t) >= 4:
        return f"{t[:2]}:{t[2:4]}"
    return ""


def _safe_int(value: Any, default: int = 1) -> int:
    try:
        v = int(str(value).strip())
        return v if v > 0 else default
    except (TypeError, ValueError):
        return default


def _default_store() -> dict[str, Any]:
    return {
        "schema_rev": RESEARCH_REV,
        "updated_at_kst": "",
        "source_url": TRUEFRIEND_PAGE_URL,
        "ai_enabled": False,
        "reports": [],
        "daily_briefings": {},
    }


def _atomic_write_json(path: str, payload: dict[str, Any]) -> None:
    folder = os.path.dirname(os.path.abspath(path)) or "."
    os.makedirs(folder, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(prefix=".research_news_", suffix=".tmp", dir=folder)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2)
        os.replace(tmp_path, path)
    except Exception:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def _report_key(r: dict[str, Any]) -> str:
    """리포트 고유 번호. secureId(주소)는 사이트가 날마다 바꾸므로 구분에 쓰면 같은 리포트가 매일 새로 쌓인다."""
    return str(r.get("rpt_id") or r.get("secure_id") or "")


def _dedupe_reports(reports: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """같은 리포트는 한 건만: 표·차트까지 정리한 것 > AI 요약 > 발췌, 같으면 최근 것."""
    best: dict[str, dict[str, Any]] = {}

    def rank(r: dict[str, Any]) -> tuple:
        return ("visuals" in r, r.get("ai_mode") == "gemini", str(r.get("summarized_at_kst") or ""))

    for r in reports:
        k = _report_key(r)
        if k and (k not in best or rank(r) > rank(best[k])):
            best[k] = r
    return sorted(best.values(), key=lambda r: (r.get("write_date", ""), r.get("raw_time", "")), reverse=True)


def load_research_news(path: str = DATA_FILE) -> dict[str, Any]:
    """Safely load cached research_news.json; return empty default if missing or corrupt."""
    if not os.path.exists(path):
        return _default_store()
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, dict):
            return _default_store()
        data.setdefault("schema_rev", RESEARCH_REV)
        data.setdefault("updated_at_kst", "")
        data.setdefault("source_url", TRUEFRIEND_PAGE_URL)
        data.setdefault("ai_enabled", False)
        if not isinstance(data.get("reports"), list):
            data["reports"] = []
        data["reports"] = _dedupe_reports(data["reports"])
        if not isinstance(data.get("daily_briefings"), dict):
            data["daily_briefings"] = {}
        return data
    except Exception:
        return _default_store()


# ---------------------------------------------------------------- Fetchers
def fetch_report_list(days: int = 14, page_per_item: int = 30) -> list[dict[str, Any]]:
    """Fetch deduplicated US research reports from both usa_all and usa_economy."""
    today = datetime.now(KST)
    start_date = (today - timedelta(days=max(1, days))).strftime("%Y-%m-%d")
    end_date = today.strftime("%Y-%m-%d")

    merged: dict[str, dict[str, Any]] = {}
    errors: list[str] = []

    for cat_key, cfg in REPORT_CATEGORIES.items():
        payload = {
            "targetPeriodCheck": False,
            "page": 1,
            "pagePerItem": page_per_item,
            "sortType": "latest",
            "lscCd": cfg["lscCd"],
            "targetPeriodDate": None,
            "sscCd": cfg["sscCd"],
            "authSscCd": 0,
            "cmd": "rl_011",
            "startDate": start_date,
            "searchItem": "title",
            "endDate": end_date,
            "searchStr": "",
            "authLscCd": 0,
        }
        try:
            resp = requests.post(
                EINFOMAX_LIST_URL,
                json=payload,
                headers=EINFOMAX_HEADERS,
                timeout=20,
            )
            resp.raise_for_status()
            rows = resp.json().get("reportlist") or []
        except Exception as exc:
            errors.append(f"{cat_key}: {exc}")
            continue

        for row in rows:
            secure_id = str(row.get("secureId") or "").strip()
            rpt_id = str(row.get("rptId") or "").strip()
            dedup_key = rpt_id or secure_id
            if not dedup_key:
                continue

            if dedup_key in merged:
                if cat_key not in merged[dedup_key]["source_categories"]:
                    merged[dedup_key]["source_categories"].append(cat_key)
                continue

            summary_html = str(row.get("summaryHtml") or "")
            summary_plain = str(row.get("summary") or "")
            merged[dedup_key] = {
                "secure_id": secure_id,
                "rpt_id": rpt_id,
                "write_date": str(row.get("writeDate") or "").strip(),
                "write_time": _format_write_time(row.get("writeTime") or ""),
                "raw_time": str(row.get("writeTime") or ""),
                "broker": str(row.get("auth") or "").strip() or "증권사",
                "writer": str(row.get("writer") or "").strip(),
                "title": _clean_html_text(str(row.get("title") or "")),
                "summary_title": _clean_html_text(str(row.get("summarytitle") or "")),
                "page_count": _safe_int(row.get("pagecount"), 1),
                "pdf_url": EINFOMAX_PDF_URL.format(secure_id=secure_id) if secure_id else "",
                "official_summary_bullets": _parse_official_bullets(summary_html, summary_plain),
                "rpt_cls_cd": list(row.get("rptClsCd") or []),
                "source_categories": [cat_key],
            }

    if not merged and errors:
        raise RuntimeError("리포트 목록 조회 실패: " + " | ".join(errors))

    reports = list(merged.values())
    reports.sort(key=lambda r: (r.get("write_date", ""), r.get("raw_time", "")), reverse=True)
    return reports


def download_report_pdf(secure_id: str, timeout: int = 25) -> bytes:
    """Download report PDF bytes and verify %PDF magic header."""
    if not secure_id:
        raise ValueError("secure_id가 비어 있습니다.")
    url = EINFOMAX_PDF_URL.format(secure_id=secure_id)
    resp = requests.get(
        url,
        headers={
            "User-Agent": EINFOMAX_HEADERS["User-Agent"],
            "Referer": EINFOMAX_HEADERS["Referer"],
        },
        timeout=timeout,
    )
    resp.raise_for_status()
    content = resp.content
    if not content.startswith(b"%PDF"):
        raise ValueError(f"유효한 PDF 응답이 아닙니다 ({url}, {len(content)} bytes).")
    return content


def _is_boilerplate_line(line: str) -> bool:
    low = line.lower().strip()
    if not low:
        return True
    for marker in BOILERPLATE_MARKERS:
        if marker in low:
            return True
    if re.fullmatch(r"[\d\s\-/.:|·•]+", line.strip()):
        return True
    return False


def _clean_pdf_text(raw_text: str) -> str:
    text = (raw_text or "").replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\x00", " ").replace("\uf09f", "· ").replace("\uf0a7", "· ").replace("\uf06e", "· ")
    # Remove weird private-use control chars while preserving Korean, ASCII, symbols, currency
    text = re.sub(r"[\u200b-\u200f\u202a-\u202e\ufeff]", "", text)
    # Fix ASCII hyphenated line breaks like "inves-\ntors" -> "investors"
    text = re.sub(r"([A-Za-z])-\n([A-Za-z])", r"\1\2", text)

    lines_out: list[str] = []
    seen_short: dict[str, int] = {}
    for raw_line in text.split("\n"):
        line = re.sub(r"[ \t\u00a0]+", " ", raw_line).strip()
        if not line:
            if lines_out and lines_out[-1] != "":
                lines_out.append("")
            continue
        if _is_boilerplate_line(line):
            continue
        if re.fullmatch(r"<?출처[:\s].*>?", line):
            continue
        # Drop exact repeated headers/footers appearing 3+ times across pages
        if len(line) <= 60:
            seen_short[line] = seen_short.get(line, 0) + 1
            if seen_short[line] >= 3:
                continue
        lines_out.append(line)

    # Collapse consecutive blanks
    joined = "\n".join(lines_out)
    joined = re.sub(r"\n{3,}", "\n\n", joined).strip()
    return joined


def _raw_pdf_text(pdf_bytes: bytes | None) -> str:
    """숫자 대조용: 아무 줄도 지우지 않은 PDF 글자."""
    try:
        return "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(pdf_bytes or b"")).pages)
    except Exception:
        return ""


def extract_pdf_text(pdf_bytes: bytes, max_pages: int = 25) -> str:
    """Extract and clean readable text from PDF bytes using pypdf."""
    reader = PdfReader(io.BytesIO(pdf_bytes))
    chunks: list[str] = []
    for idx, page in enumerate(reader.pages[:max_pages]):
        try:
            page_txt = page.extract_text() or ""
        except Exception:
            page_txt = ""
        if page_txt.strip():
            chunks.append(page_txt)
    return _clean_pdf_text("\n\n".join(chunks))


# ------------------------------------------------------- Classification & Extraction
def infer_category(meta: dict[str, Any]) -> str:
    title = (meta.get("title") or "").lower()
    src_cats = set(meta.get("source_categories") or [])
    if re.search(r"채권|bond|금리|연준|fed|국채|rmp|fomc|통화정책", title):
        if "채권" in title or "bond" in title or "국채" in title or "금리차" in title:
            return "채권·금리"
    if re.search(r"\((?:nas|nys|amx|nyse|nasdaq):[a-z.]+\)|\([a-z]{1,5}\.us\)|개별종목|실적\s*코멘트|기업분석", title):
        return "개별종목"
    if re.search(r"macro|매크로|경제|물가|cpi|ppi|pce|고용|환율|달러|fomc|gdp|economy", title):
        return "매크로·경제"
    if re.search(r"global market insight|morning express|시황|미국주식\s*weekly|큠틴|마감|market\s+daily", title):
        return "미국시황"
    if re.search(r"반도체|ai\s|산업|섹터|테마|규제|투자사이클|에너지|바이오|자동차|etf|빅테크|전력|우주", title):
        return "산업·테마"
    if "usa_economy" in src_cats:
        return "매크로·경제"
    return "미국시황"


def infer_sentiment(text: str) -> str:
    t = (text or "").lower()
    bull_hits = len(
        re.findall(
            r"상승\s*마감|일제\s*상승|강세|호재|상회|반등|회복|긍정적|개선|매수세|완화|연장|신고가|랠리|돌파|확대",
            t,
        )
    )
    bear_hits = len(
        re.findall(
            r"하락\s*마감|일제\s*하락|약세|급락|악재|하회|부진|리스크|우려|강등|둔화|긴축|수출\s*통제|수출\s*규제|매도세|충격|위축",
            t,
        )
    )
    if "혼조" in t or (bull_hits >= 2 and bear_hits >= 2):
        return "혼조"
    if bull_hits > bear_hits and bull_hits >= 1:
        return "강세"
    if bear_hits > bull_hits and bear_hits >= 1:
        return "약세"
    return "중립"


def _extract_tickers(text: str) -> list[str]:
    found: list[str] = []
    seen: set[str] = set()
    stop = {"US", "USA", "CEO", "CFO", "AI", "ETF", "FED", "FOMC", "CPI", "PPI", "PCE", "GDP", "WTI", "USD", "KRW", "YOY", "QOQ", "MOM", "EPS", "PER", "PBR", "ROE", "BPS", "RMP", "DOW", "S", "P", "NAS", "NYS", "NYSE", "AMX", "CFA", "RA"}
    for m in re.finditer(r"(?:NAS|NYS|NYSE|NASDAQ|AMX):([A-Z]{1,5})\b", text or ""):
        tk = m.group(1)
        if tk not in seen and tk not in stop:
            seen.add(tk)
            found.append(tk)
    for m in re.finditer(r"\b([A-Z]{2,5})\.US\b", text or ""):
        tk = m.group(1)
        if tk not in seen and tk not in stop:
            seen.add(tk)
            found.append(tk)
    for m in re.finditer(r"\(([A-Z]{2,5})(?:,\s*[+-]?\d)", text or ""):
        tk = m.group(1)
        if tk not in seen and tk not in stop:
            seen.add(tk)
            found.append(tk)
    return found[:8]


def _extract_key_metrics(text: str) -> list[str]:
    metrics: list[str] = []
    seen: set[str] = set()

    patterns = [
        # Index or ticker with move: NASDAQ (25,028/+282/+1.14%) or NVDA, +4.36%
        r"(?:NASDAQ|S&P\s*500|S&P500|DOW|FTSE100|DAX|CAC40)\s*\([^)]{3,35}\)",
        r"[A-Z]{2,5}\s*,\s*[+-]?\d+(?:\.\d+)?%",
        # Price/rate with percent or unit
        r"(?:WTI|유가|국채|금리|환율|달러|목표주가|현재주가)[^.,\n]{0,28}?(?:\$?\d[\d,]*(?:\.\d+)?%|\$[\d,]+(?:\.\d+)?|[\d.]+\s*bp)",
    ]
    for pat in patterns:
        for m in re.finditer(pat, text or ""):
            item = re.sub(r"\s+", " ", m.group(0)).strip(" ,;·•")
            if 4 <= len(item) <= 46 and item not in seen:
                seen.add(item)
                metrics.append(item)
            if len(metrics) >= 6:
                return metrics
    return metrics


def _build_pdf_excerpt_bullets(pdf_text: str, official_bullets: list[str], max_chars: int = 3600, max_bullets: int = 16) -> list[str]:
    """Turn cleaned PDF text into substantive, readable bullets skipping cover/compliance noise."""
    if not pdf_text:
        return []

    official_norm = [re.sub(r"\s+", "", b)[:32] for b in official_bullets]

    # Normalize hard wraps into readable lines/paragraphs
    paragraphs: list[str] = []
    buf: list[str] = []
    for raw_line in pdf_text.split("\n"):
        line = raw_line.strip()
        if not line:
            if buf:
                paragraphs.append(" ".join(buf))
                buf = []
            continue
        # Detect bullet or section starter
        is_bullet = bool(re.match(r"^[•·▪▸▶■□◆◇\-]\s+|^\d+[.)]\s+|^▶|^■", line))
        if is_bullet:
            if buf:
                paragraphs.append(" ".join(buf))
                buf = []
            buf.append(line)
        else:
            buf.append(line)
            # Flush if sentence ends cleanly and buffer is already substantial
            if len(" ".join(buf)) >= 140 and line[-1] in ".?!다요%)" :
                paragraphs.append(" ".join(buf))
                buf = []
    if buf:
        paragraphs.append(" ".join(buf))

    bullets: list[str] = []
    total_chars = 0
    seen_prefix: set[str] = set()
    for para in paragraphs:
        cleaned = re.sub(r"^[•·▪▸▶■□◆◇\-\u2022]+\s*", "", para).strip()
        cleaned = re.sub(r"\s+", " ", cleaned)
        # Skip short labels, pure tables of tickers/dates, and duplicates of official summary
        if len(cleaned) < 28:
            continue
        ko_count = sum(1 for ch in cleaned if "\uac00" <= ch <= "\ud7a3")
        if ko_count < 6:
            continue
        if cleaned.startswith("Stock Data") or cleaned.startswith("Earnings & Valuation"):
            continue
        norm_head = re.sub(r"\s+", "", cleaned)[:32]
        if norm_head in seen_prefix:
            continue
        if any(on and (on in re.sub(r"\s+", "", cleaned) or norm_head in on) for on in official_norm):
            continue
        if len(cleaned) > 360:
            cleaned = cleaned[:357].rsplit(" ", 1)[0] + "…"
        seen_prefix.add(norm_head)
        bullets.append(cleaned)
        total_chars += len(cleaned)
        if len(bullets) >= max_bullets or total_chars >= max_chars:
            break
    return bullets


def build_structured_fallback_summary(meta: dict[str, Any], pdf_text: str) -> dict[str, Any]:
    """Create a rich, uniform summary schema without calling an external LLM."""
    official_bullets = list(meta.get("official_summary_bullets") or [])
    combined_for_meta = " ".join([meta.get("title", "")] + official_bullets + [pdf_text[:2500]])
    excerpt_bullets = _build_pdf_excerpt_bullets(pdf_text, official_bullets)

    sections: list[dict[str, Any]] = []
    if official_bullets:
        sections.append({
            "heading": "증권사 공식 핵심 요약",
            "bullets": official_bullets,
        })
    if excerpt_bullets:
        sections.append({
            "heading": "PDF 본문 주요 내용 발췌",
            "bullets": excerpt_bullets,
        })
    if not sections:
        sections.append({
            "heading": "요약 안내",
            "bullets": ["본 PDF는 텍스트 레이어가 제한적입니다. 아래 '원문 PDF 열기' 버튼이나 Gemini AI 심층 요약을 이용해 주세요."],
        })

    headline = official_bullets[0] if official_bullets else meta.get("title", "리서치 리포트")
    if len(headline) > 130:
        headline = headline[:127].rsplit(" ", 1)[0] + "…"

    return {
        "ai_mode": "fallback",
        "ai_model": "",
        "ai_error": "",
        "headline": headline,
        "sentiment": infer_sentiment(" ".join([meta.get("title", "")] + official_bullets)),
        "category": infer_category(meta),
        "key_metrics": _extract_key_metrics(combined_for_meta),
        "tickers": _extract_tickers(combined_for_meta),
        "detailed_sections": sections,
        "investment_implications": [],
        "risks": [],
    }


# ----------------------------------------------------------- Gemini AI Summarizer
def _strip_json_fences(raw: str) -> str:
    txt = (raw or "").strip()
    if txt.startswith("```"):
        txt = re.sub(r"^```(?:json)?\s*", "", txt, flags=re.I)
        txt = re.sub(r"\s*```$", "", txt)
    start = txt.find("{")
    end = txt.rfind("}")
    if start != -1 and end != -1 and end > start:
        txt = txt[start : end + 1]
    return txt.strip()


def _call_gemini_json(api_key: str, parts: list[dict[str, Any]], max_output_tokens: int = 8192) -> tuple[dict[str, Any], str]:
    """Call Gemini REST API with JSON output, fallback models, and backoff on 429/503."""
    last_err: Exception | None = None
    for model_name in GEMINI_FALLBACK_MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key.strip()}"
        payload = {
            "contents": [{"parts": parts}],
            "generationConfig": {
                "responseMimeType": "application/json",
                "temperature": 0.2,
                "maxOutputTokens": max_output_tokens,
            },
        }
        for attempt in range(3):
            try:
                resp = requests.post(url, json=payload, timeout=90)
                if resp.status_code in (429, 500, 503):
                    last_err = RuntimeError(f"Gemini API 오류 ({model_name}, {resp.status_code}): {resp.text[:240]}")
                    if attempt < 2:
                        time.sleep(2.5 * (2 ** attempt))
                        continue
                    break
                if resp.status_code == 404:
                    last_err = RuntimeError(f"Gemini 모델 없음 ({model_name}, 404): {resp.text[:200]}")
                    break  # try next fallback model immediately
                if resp.status_code != 200:
                    raise RuntimeError(f"Gemini API 오류 ({model_name}, {resp.status_code}): {resp.text[:240]}")
                body = resp.json()
                candidates = body.get("candidates") or []
                if not candidates:
                    raise RuntimeError(f"Gemini 응답에 candidates가 없습니다 ({model_name}).")
                text = "".join(
                    str(p.get("text") or "")
                    for p in (candidates[0].get("content", {}).get("parts") or [])
                )
                cleaned = _strip_json_fences(text)
                parsed = json.loads(cleaned)
                if not isinstance(parsed, dict):
                    raise ValueError("Gemini JSON 응답이 객체(dict)가 아닙니다.")
                return parsed, model_name
            except requests.RequestException as exc:
                last_err = exc
                if attempt < 2:
                    time.sleep(2.0 * (2 ** attempt))
                    continue
            except (json.JSONDecodeError, ValueError) as exc:
                last_err = exc
                if attempt < 1:
                    time.sleep(1.5)
                    continue
                break
    raise RuntimeError(str(last_err or "Gemini 호출 실패"))


def _normalize_visuals(raw: Any) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for v in raw if isinstance(raw, list) else []:
        if not isinstance(v, dict):
            continue
        title, meaning = str(v.get("title") or "").strip(), str(v.get("meaning") or "").strip()
        points = [str(x).strip() for x in (v.get("points") or []) if str(x).strip()][:3] if isinstance(v.get("points"), list) else []
        cols = [str(c).strip() for c in v["columns"]][:5] if isinstance(v.get("columns"), list) else []
        rows = []
        for row in v["rows"] if cols and isinstance(v.get("rows"), list) else []:
            if isinstance(row, list) and any(str(c or "").strip() for c in row):
                cells = ["" if c is None else str(c).strip() for c in row][: len(cols)]
                rows.append(cells + [""] * (len(cols) - len(cells)))
        if not title or not (meaning or points or rows):
            continue
        out.append({
            "kind": "표" if "표" in str(v.get("kind") or "") else "차트",
            "title": title,
            "page": _safe_int(v.get("page"), 0),
            "meaning": meaning,
            "points": points,
            "columns": cols if rows else [],
            "rows": rows[:6],
        })
    return out[:6]


def _normalize_ai_summary(parsed: dict[str, Any], meta: dict[str, Any], model_name: str = GEMINI_MODEL) -> dict[str, Any]:
    sentiment = str(parsed.get("sentiment") or "중립").strip()
    if sentiment not in ALLOWED_SENTIMENTS:
        sentiment = "중립"
    category = str(parsed.get("category") or infer_category(meta)).strip()
    if category not in ALLOWED_CATEGORIES:
        category = infer_category(meta)

    sections: list[dict[str, Any]] = []
    for sec in parsed.get("detailed_sections") or []:
        if not isinstance(sec, dict):
            continue
        heading = str(sec.get("heading") or "").strip()
        bullets = [str(b).strip() for b in (sec.get("bullets") or []) if str(b).strip()]
        if heading and bullets:
            sections.append({"heading": heading, "bullets": bullets})
    if not sections:
        raise ValueError("Gemini 요약 결과에 detailed_sections가 비어 있습니다.")

    headline = str(parsed.get("headline") or meta.get("title") or "").strip()
    key_metrics = [str(m).strip() for m in (parsed.get("key_metrics") or []) if str(m).strip()][:8]
    tickers = [str(t).strip() for t in (parsed.get("tickers") or []) if str(t).strip()][:10]
    implications = [str(x).strip() for x in (parsed.get("investment_implications") or []) if str(x).strip()][:6]
    risks = [str(x).strip() for x in (parsed.get("risks") or []) if str(x).strip()][:5]

    return {
        "ai_mode": "gemini",
        "ai_model": model_name,
        "ai_error": "",
        "headline": headline,
        "sentiment": sentiment,
        "category": category,
        "key_metrics": key_metrics,
        "tickers": tickers,
        "detailed_sections": sections,
        "visuals": _normalize_visuals(parsed.get("visuals")),
        "investment_implications": implications,
        "risks": risks,
    }


def summarize_pdf_with_gemini(
    api_key: str,
    meta: dict[str, Any],
    pdf_bytes: bytes | None,
    pdf_text: str,
) -> dict[str, Any]:
    """Deeply summarize a broker research PDF with Gemini 2.5 Flash (inline PDF preferred)."""
    pages = _safe_int(meta.get("page_count"), 1)
    if pages <= 2:
        depth_guide = "1~2쪽 분량의 데일리/단신 리포트이므로, 빠짐없이 2~4개 섹션, 각 섹션당 3~6개의 구체적 불릿으로 모든 지수·종목·정책·원자재·환율 수치를 정리하세요."
    elif pages <= 8:
        depth_guide = "중편 리포트이므로, 핵심 논거·데이터·표/차트 해석을 담아 4~5개 섹션, 각 섹션당 3~6개의 충실한 불릿으로 상세히 정리하세요."
    else:
        depth_guide = "심층 리포트이므로, 전체 구조와 핵심 표/차트 수치·전망·결론을 체계적으로 담아 5~7개 섹션, 각 섹션당 4~6개의 심도 있는 불릿으로 충분히 길고 정확하게 정리하세요."

    prompt = (
        "당신은 월스트리트 및 국내 대형 증권사 리서치센터 수석 애널리스트입니다.\n"
        "아래 미국주식·매크로 증권사 리서치 리포트 PDF(및 메타데이터)를 꼼꼼히 읽고, "
        "투자자가 원문을 열지 않아도 중요한 내용과 수치를 정확히 파악할 수 있도록 **충분히 길고 깊이 있게** 한국어로 정리하세요.\n\n"
        "중요 원칙:\n"
        "1. 절대로 3줄짜리 피상적인 요약으로 줄이지 마세요. 핵심 사실, 정확한 숫자(%, $, bp, 목표주가, 컨센서스, 날짜), 인과관계, 시장 반응, 표·차트의 핵심 시사점, 기업·섹터별 촉매, 애널리스트 결론, 리스크 요인을 모두 빠짐없이 담아야 합니다.\n"
        "2. PDF에 없는 내용을 지어내거나 추측하지 말고, 반드시 리포트 본문·표·차트에 근거해 작성하세요. (불확실한 수치는 언급하지 마세요.)\n"
        "3. 표와 차트는 본문과 별도로 visuals에 정리하세요. 중요한 순서로 최대 6개를 고르고, 각각 무엇을 보여 주는지와 투자자가 읽어야 할 결론을 쉬운 말로 설명하세요. "
        "표는 핵심 열(최대 5개)과 핵심 행(최대 6개)만 추려 columns와 rows에 넣으세요. "
        "차트는 숫자가 글자로 적혀 있는 값만 points에 적고, 선이나 막대의 높이를 눈대중으로 읽은 숫자는 절대 쓰지 말고 방향(상승·하락·고점 등)만 설명하세요. "
        "추세는 처음부터 끝까지 모든 구간이 그럴 때만 '꾸준히', '안정적'이라고 쓰고, 중간에 꺾이면 '2025년에 줄었다가 이후 늘어남'처럼 실제 모양대로 쓰세요. 차트는 본문이 그 차트를 두고 말한 내용을 중심으로 쓰고, 기간은 쓰지 마세요. 원문의 낱말(주문, 거래액, 매출 등)을 바꿔 쓰지 마세요. "
        "표나 차트가 없으면 visuals는 빈 배열로 두세요.\n"
        "4. 컴플라이언스 고지사항/면책문구/담당자 연락처는 제외하세요.\n"
        f"5. 분량 가이드: {depth_guide}\n\n"
        f"[메타데이터]\n"
        f"- 증권사: {meta.get('broker', '')}\n"
        f"- 작성일: {meta.get('write_date', '')} {meta.get('write_time', '')}\n"
        f"- 제목: {meta.get('title', '')}\n"
        f"- 페이지 수: {pages}p\n"
        f"- 공식 3줄 참고요약: {' / '.join(meta.get('official_summary_bullets') or [])}\n\n"
        "아래 JSON 스키마로만 정확히 응답하세요:\n"
        "{\n"
        '  "headline": "핵심 결론을 담은 명확한 한 문장 헤드라인",\n'
        '  "sentiment": "강세 | 약세 | 혼조 | 중립 중 정확히 하나",\n'
        '  "category": "미국시황 | 매크로·경제 | 채권·금리 | 개별종목 | 산업·테마 중 정확히 하나",\n'
        '  "key_metrics": ["주요 지수/금리/유가/종목 등락률·목표주가 등 핵심 수치 4~6개"],\n'
        '  "tickers": ["언급된 주요 미국 티커 또는 기업명 최대 8개"],\n'
        '  "detailed_sections": [\n'
        '    {"heading": "구체적인 소제목", "bullets": ["정확한 수치와 맥락이 담긴 상세 문장 1", "..."]}\n'
        "  ],\n"
        '  "visuals": [\n'
        '    {"kind": "표 | 차트 중 하나", "title": "표·차트 제목", "page": 1, "meaning": "무엇을 보여 주고 왜 중요한지 1~2문장", '
        '"points": ["눈에 띄는 점 1~3개"], "columns": ["표일 때만: 열 이름"], "rows": [["표일 때만: 칸 값"]]}\n'
        "  ],\n"
        '  "investment_implications": ["투자자가 주목해야 할 구체적 시사점·체크포인트 2~4개"],\n'
        '  "risks": ["리포트가 지적한 핵심 리스크/주의사항 1~3개"]\n'
        "}"
    )

    parts: list[dict[str, Any]] = []
    if pdf_bytes and len(pdf_bytes) <= GEMINI_MAX_INLINE_PDF_BYTES:
        parts.append({
            "inline_data": {
                "mime_type": "application/pdf",
                "data": base64.b64encode(pdf_bytes).decode("ascii"),
            }
        })
        parts.append({"text": prompt})
    else:
        body_text = (pdf_text or "").strip()
        if not body_text:
            body_text = "\n".join(meta.get("official_summary_bullets") or [])
        parts.append({"text": prompt + "\n\n[리포트 추출 본문]\n" + body_text[:GEMINI_MAX_TEXT_CHARS]})

    parsed, used_model = _call_gemini_json(api_key, parts, max_output_tokens=16384)
    summary = _normalize_ai_summary(parsed, meta, model_name=used_model)
    summary["visuals_rev"] = VISUALS_REV
    if not summary["visuals"] and "inline_data" in parts[0]:
        try:
            summary["visuals"] = find_visuals_with_gemini(api_key, parts[0])
            summary["visuals_rechecked"] = True
        except Exception as exc:  # 본문 요약은 이미 성공했으므로 그대로 쓰고, 다음 수집 때 다시 찾는다
            summary["visuals_rev"] = 0
            print(f"  [VISUALS RETRY LATER] {meta.get('title', '')[:45]} | {str(exc)[:100]}", flush=True)
    summary["visuals"] = verify_visuals(summary["visuals"], _raw_pdf_text(pdf_bytes) or pdf_text)
    return summary


_NUM = re.compile(r"\(?[-−–▲▼+]?\$?\d[\d,]*(?:\.\d+)?\)?")


def _num_key(tok: str) -> str:
    """숫자 비교용: 쉼표·기호를 떼고 음수는 -로 통일 ((4), −4, -4 → -4)."""
    neg = tok.startswith("(") and tok.endswith(")") or any(c in tok for c in "-−–▼")
    digits = re.sub(r"[^\d.]", "", tok).strip(".")
    return ("-" if neg else "") + digits


def _patterns(vec: list[str], stream: list[str]) -> set[tuple]:
    """vec(빈칸은 "")의 숫자들이 원문의 한 줄쯤 되는 구간에 순서대로 나올 때, 각 숫자의 간격 모양을 모두 찾는다."""
    want = [(i, t) for i, t in enumerate(vec) if t]
    span = len(vec) + 12
    found: set[tuple] = set()

    def walk(k: int, pos: list[int]) -> None:
        if len(found) > 200:
            return
        if k == len(want):
            found.add(tuple(p - pos[0] for p in pos))
            return
        for p in range(pos[-1] + 1, min(len(stream), pos[0] + span)):
            if stream[p] == want[k][1]:
                walk(k + 1, pos + [p])

    for start, tok in enumerate(stream):
        if tok == want[0][1]:
            walk(1, [start])
    return found


def _table_matches(rows: list[list[str]], stream: list[str]) -> bool:
    """원문에서 같은 줄의 숫자들이 모든 줄에서 똑같은 간격으로 놓여 있어야 통과. 칸이 하나라도 밀리면 간격이 어긋난다.
    원문과 행·열을 바꿔 정리한 표도 허용하며, 숫자가 빠진 칸이 있는 줄은 그 줄만의 간격으로 확인한다."""
    cells = [[(_num_key(m.group()) if (m := _NUM.search(c)) else "") for c in row[1:]] for row in rows]
    for vectors in (cells, [list(c) for c in zip(*cells)]):
        vectors = [v for v in vectors if sum(bool(c) for c in v) >= 2]
        if not vectors or sum(bool(c) for v in vectors for c in v) < sum(bool(c) for r in cells for c in r):
            continue
        common: dict[tuple, set[tuple]] = {}
        ok = True
        for v in vectors:
            shape = tuple(bool(c) for c in v)
            pats = _patterns(v, stream)
            common[shape] = common[shape] & pats if shape in common else pats
            if not common[shape]:
                ok = False
                break
        if ok:
            return True
    return False


def _points_inside_table(v: dict[str, Any]) -> list[str]:
    """표 설명은 화면에 보이는 그 표의 숫자만 쓴 것만 남긴다 (다른 표의 숫자와 섞이는 것을 막음). 숨긴 표는 숫자 설명도 숨긴다."""
    shown = [c for row in [v["columns"], *v["rows"]] for c in row] if v.get("checked") else []
    inside = {_num_key(m.group()).lstrip("-") for c in shown for m in _NUM.finditer(c)}
    nums = lambda p: [k for m in _NUM.finditer(p) if not re.fullmatch(r"(19|20)\d\d", k := _num_key(m.group()).lstrip("-"))]
    return [p for p in v["points"] if all(k in inside for k in nums(p))]


def verify_visuals(visuals: list[dict[str, Any]], pdf_text: str) -> list[dict[str, Any]]:
    """AI가 옮긴 숫자를 PDF에서 직접 뽑은 글자와 대조한다. 안 맞는 표는 숨기고, 원문에 없는 숫자가 든 설명은 지운다."""
    stream = [_num_key(m.group()) for m in _NUM.finditer(pdf_text or "")]
    known = {t.lstrip("-") for t in stream}
    out = []
    for v in visuals:
        v = dict(v)
        v["points"] = [p for p in v["points"] if all(_num_key(m.group()).lstrip("-") in known for m in _NUM.finditer(p))]
        if v["rows"]:
            v["checked"] = _table_matches(v["rows"], stream)
            v["points"] = _points_inside_table(v)
            if not v["checked"]:
                v["rows"], v["columns"] = [], []
        if v["points"] or v["rows"] or v["meaning"]:
            out.append(v)
    return out


def find_visuals_with_gemini(api_key: str, pdf_part: dict[str, Any]) -> list[dict[str, Any]]:
    """본문 요약에서 표·차트가 하나도 나오지 않았을 때, 표·차트만 다시 찾는다."""
    prompt = (
        "이 증권사 리포트 PDF의 모든 쪽을 처음부터 끝까지 살펴 표와 차트(그래프)를 찾아 한국어로 정리하세요. 본문 요약은 필요 없습니다.\n"
        "중요한 순서로 최대 6개를 고르고, 무엇을 보여 주는지와 투자자가 읽어야 할 결론을 쉬운 말로 설명하세요. "
        "표는 핵심 열(최대 5개)과 핵심 행(최대 6개)만 columns와 rows에 넣으세요. "
        "차트는 숫자가 글자로 적혀 있는 값만 points에 적고, 눈대중으로 읽은 숫자는 절대 쓰지 마세요. "
        "추세는 처음부터 끝까지 모든 구간이 그럴 때만 '꾸준히', '안정적'이라고 쓰고, 중간에 꺾이면 '2025년에 줄었다가 이후 늘어남'처럼 실제 모양대로 쓰세요. 차트는 본문이 그 차트를 두고 말한 내용을 중심으로 쓰고, 기간은 쓰지 마세요. 원문의 낱말(주문, 거래액, 매출 등)을 바꿔 쓰지 마세요. "
        "증권사 투자의견 비율, 목표주가 변동 내역, 고지사항 표는 제외하세요. 정말로 없으면 빈 배열로 답하세요.\n"
        '{"visuals": [{"kind": "표 | 차트 중 하나", "title": "제목", "page": 1, "meaning": "1~2문장", "points": ["1~3개"], "columns": ["표일 때만"], "rows": [["표일 때만"]]}]}'
    )
    parsed, _model = _call_gemini_json(api_key, [pdf_part, {"text": prompt}], max_output_tokens=8192)
    return _normalize_visuals(parsed.get("visuals"))


# ----------------------------------------------------------- Daily Synthesis
def _briefing_ids(day_reports: list[dict[str, Any]]) -> list[str]:
    """종합 브리핑을 다시 만들지 판단하는 표식. 표·차트가 새로 정리되면 값이 달라져 브리핑도 다시 만든다."""
    return sorted(_report_key(r) + (f"+v{len(r['visuals'])}" if "visuals" in r else "") for r in day_reports)


def _build_daily_fallback(date_str: str, day_reports: list[dict[str, Any]]) -> dict[str, Any]:
    brokers = sorted({r.get("broker", "") for r in day_reports if r.get("broker")})
    sentiments = [r.get("sentiment", "중립") for r in day_reports]
    if sentiments.count("혼조") > 0 or ("강세" in sentiments and "약세" in sentiments):
        tone = "혼조"
    elif sentiments.count("강세") > sentiments.count("약세"):
        tone = "강세"
    elif sentiments.count("약세") > sentiments.count("강세"):
        tone = "약세"
    else:
        tone = "중립"

    headlines = [
        f"[{r.get('broker', '')}] {r.get('title', '')} — {r.get('headline', '')}"
        for r in day_reports
    ]
    key_themes: list[str] = []
    for r in day_reports:
        for sec in r.get("detailed_sections") or []:
            if "공식" in sec.get("heading", "") or "하이라이트" in sec.get("heading", "") or not key_themes:
                for b in sec.get("bullets") or []:
                    tag = f"[{r.get('broker', '')}] {b}"
                    if tag not in key_themes:
                        key_themes.append(tag)
                    if len(key_themes) >= 8:
                        break
            if len(key_themes) >= 8:
                break
        if len(key_themes) >= 8:
            break

    ticker_moves: list[str] = []
    for r in day_reports:
        for m in r.get("key_metrics") or []:
            if m not in ticker_moves:
                ticker_moves.append(m)
            if len(ticker_moves) >= 6:
                break

    overview = (
        f"{date_str}에 발간된 증권사 리포트 {len(day_reports)}건({', '.join(brokers)})을 취합했습니다. "
        + " / ".join(headlines[:3])
    )
    return {
        "date": date_str,
        "ai_mode": "fallback",
        "title": f"{date_str} 미국 증시·매크로 리포트 종합 ({len(day_reports)}건)",
        "market_tone": tone,
        "overview": overview,
        "key_themes": key_themes[:8],
        "sector_stock_moves": ticker_moves[:6],
        "watch_next": [],
        "source_count": len(day_reports),
        "brokers": brokers,
        "report_ids": _briefing_ids(day_reports),
    }


def synthesize_daily_briefing(
    date_str: str,
    day_reports: list[dict[str, Any]],
    api_key: str = "",
) -> dict[str, Any]:
    """Combine all reports for one date into a rich unified daily briefing."""
    if not day_reports:
        return {}
    if not api_key.strip():
        return _build_daily_fallback(date_str, day_reports)

    brokers = sorted({r.get("broker", "") for r in day_reports if r.get("broker")})
    digest_blocks: list[str] = []
    for r in day_reports:
        sec_txt = []
        for s in (r.get("detailed_sections") or [])[:5]:
            bullets = " / ".join(str(b) for b in (s.get("bullets") or [])[:5])
            sec_txt.append(f"  - {s.get('heading', '')}: {bullets}")
        for v in (r.get("visuals") or [])[:4]:
            sec_txt.append(f"  - [{v['kind']}] {v['title']}: {v['meaning']} {' / '.join(v['points'])}")
        digest_blocks.append(
            f"### [{r.get('broker', '')}] {r.get('title', '')} (성향: {r.get('sentiment', '')}, 분류: {r.get('category', '')})\n"
            f"- 헤드라인: {r.get('headline', '')}\n"
            f"- 핵심 수치: {', '.join(r.get('key_metrics') or [])}\n"
            + "\n".join(sec_txt)
        )

    prompt = (
        f"아래는 {date_str}에 발간된 국내 증권사 미국주식·매크로 리서치 리포트 {len(day_reports)}건의 요약입니다.\n"
        "이 리포트들을 하나로 통합하여 투자자가 오늘의 시장 판도를 완벽하게 이해할 수 있는 **충실하고 정확한 종합 시황 브리핑**을 작성하세요.\n"
        "수치·이벤트·종목 등락률·서로 다른 증권사의 공통 시각과 차이를 구체적으로 녹여내고, 과장하거나 없는 사실을 지어내지 마세요.\n\n"
        + "\n\n".join(digest_blocks)
        + "\n\n아래 JSON 스키마로만 정확히 응답하세요:\n"
        "{\n"
        f'  "title": "{date_str} 미국 증시 종합 시황 브리핑 제목",\n'
        '  "market_tone": "강세 | 약세 | 혼조 | 중립 중 정확히 하나",\n'
        '  "overview": "전체 시장 흐름을 깊이 있게 정리한 2~3문단 (줄바꿈으로 문단 구분)",\n'
        '  "key_themes": ["핵심 테마/지수/매크로 이슈 4~6개 (정확한 수치 포함)"],\n'
        '  "sector_stock_moves": ["주목할 섹터 및 개별 종목 움직임·이유 3~6개"],\n'
        '  "watch_next": ["향후 확인해야 할 경제지표·이벤트·리스크 2~4개"]\n'
        "}"
    )

    try:
        parsed, used_model = _call_gemini_json(api_key, [{"text": prompt}], max_output_tokens=6144)
        tone = str(parsed.get("market_tone") or "중립").strip()
        if tone not in ALLOWED_SENTIMENTS:
            tone = "중립"
        overview = str(parsed.get("overview") or "").strip()
        if not overview:
            return _build_daily_fallback(date_str, day_reports)
        return {
            "date": date_str,
            "ai_mode": "gemini",
            "ai_model": used_model,
            "title": str(parsed.get("title") or f"{date_str} 미국 증시 종합 시황 브리핑").strip(),
            "market_tone": tone,
            "overview": overview,
            "key_themes": [str(x).strip() for x in (parsed.get("key_themes") or []) if str(x).strip()][:8],
            "sector_stock_moves": [str(x).strip() for x in (parsed.get("sector_stock_moves") or []) if str(x).strip()][:8],
            "watch_next": [str(x).strip() for x in (parsed.get("watch_next") or []) if str(x).strip()][:5],
            "source_count": len(day_reports),
            "brokers": brokers,
            "report_ids": _briefing_ids(day_reports),
        }
    except Exception:
        return _build_daily_fallback(date_str, day_reports)


# ----------------------------------------------------------- Incremental Pipeline
def _merge_report(meta: dict[str, Any], summary: dict[str, Any]) -> dict[str, Any]:
    return {
        "secure_id": meta.get("secure_id", ""),
        "rpt_id": meta.get("rpt_id", ""),
        "write_date": meta.get("write_date", ""),
        "write_time": meta.get("write_time", ""),
        "raw_time": meta.get("raw_time", ""),
        "broker": meta.get("broker", ""),
        "writer": meta.get("writer", ""),
        "title": meta.get("title", ""),
        "page_count": _safe_int(meta.get("page_count"), 1),
        "pdf_url": meta.get("pdf_url", ""),
        "official_summary_bullets": list(meta.get("official_summary_bullets") or []),
        "source_categories": list(meta.get("source_categories") or []),
        "summarized_at_kst": _now_kst_str(),
        **summary,
    }


def _rebuild_daily_briefings(
    reports: list[dict[str, Any]],
    existing_briefings: dict[str, Any],
    api_key: str,
    max_dates: int = MAX_DAILY_BRIEFINGS,
) -> dict[str, Any]:
    by_date: dict[str, list[dict[str, Any]]] = {}
    for r in reports:
        d = r.get("write_date", "")
        if d:
            by_date.setdefault(d, []).append(r)

    top_dates = sorted(by_date.keys(), reverse=True)[:max_dates]
    new_briefings: dict[str, Any] = {}
    for d in top_dates:
        day_reports = by_date[d]
        day_ids = _briefing_ids(day_reports)
        prev = existing_briefings.get(d)
        prev_ids = sorted((prev or {}).get("report_ids") or [])
        prev_is_ai = (prev or {}).get("ai_mode") == "gemini"
        # Reuse cached Gemini daily briefing if the exact same reports are present
        if prev and prev_is_ai and prev_ids == day_ids:
            new_briefings[d] = prev
            continue
        # Reuse cached fallback if no API key and report set unchanged
        if prev and not api_key.strip() and prev_ids == day_ids:
            new_briefings[d] = prev
            continue
        new_briefings[d] = synthesize_daily_briefing(d, day_reports, api_key=api_key)
        if api_key.strip() and new_briefings[d].get("ai_mode") == "gemini":
            time.sleep(1.5)
    return new_briefings


def update_research_news(
    days: int = 14,
    max_reports: int = 20,
    api_key: str = "",
    max_ai_calls: int = 12,
    force_resummarize_fallback: bool = True,
    path: str = DATA_FILE,
) -> dict[str, Any]:
    """Fetch new reports, summarize incrementally (Gemini PDF preferred), save atomically."""
    api_key = (api_key or "").strip()
    store = load_research_news(path)
    existing_by_id = {_report_key(r): r for r in (store.get("reports") or []) if _report_key(r)}
    existing_briefings = dict(store.get("daily_briefings") or {})

    latest_list = fetch_report_list(days=days, page_per_item=max(30, max_reports))
    targets = latest_list[:max_reports]
    # 처음 보는 리포트부터 처리하고, 남는 횟수로 표·차트가 아직 정리되지 않은 예전 요약을 새로 만든다
    targets.sort(key=lambda m: _report_key(m) in existing_by_id)

    ai_calls_used = 0
    for meta in targets:
        sid, key = meta.get("secure_id", ""), _report_key(meta)
        if not sid:
            continue
        cached = existing_by_id.get(key)
        if cached:  # 사이트가 주소를 바꾸므로 원문 링크는 항상 최신으로
            cached["secure_id"], cached["pdf_url"] = sid, meta.get("pdf_url", "")
        # Keep finished Gemini summaries (with tables/charts) untouched to save quota
        if cached and cached.get("ai_mode") == "gemini" and cached.get("visuals_rev") == VISUALS_REV:
            continue
        # Keep existing fallback if no API key or no upgrade requested
        if cached and (not api_key or not force_resummarize_fallback or ai_calls_used >= max_ai_calls):
            continue

        pdf_bytes: bytes | None = None
        pdf_text = ""
        try:
            pdf_bytes = download_report_pdf(sid)
            pdf_text = extract_pdf_text(pdf_bytes)
        except Exception as exc:
            pdf_text = ""
            download_err = str(exc)
        else:
            download_err = ""

        summary: dict[str, Any]
        if api_key and ai_calls_used < max_ai_calls:
            try:
                summary = summarize_pdf_with_gemini(api_key, meta, pdf_bytes, pdf_text)
                ai_calls_used += 1
                print(f"  [AI OK] {meta.get('write_date')} {meta.get('broker')} | {meta.get('title', '')[:45]} ({summary.get('ai_model')}) 표 {sum(1 for v in summary['visuals'] if v.get('checked'))}개 일치, {sum(1 for v in summary['visuals'] if v.get('checked') is False)}개 숨김", flush=True)
                time.sleep(1.5)
            except Exception as exc:
                if cached and cached.get("ai_mode") == "gemini":  # 다시 만들다 실패하면 기존 AI 요약을 지킨다
                    print(f"  [AI KEEP] {meta.get('title', '')[:45]} | {str(exc)[:120]}", flush=True)
                    ai_calls_used += 1
                    continue
                summary = build_structured_fallback_summary(meta, pdf_text)
                summary["ai_error"] = str(exc)[:220]
                print(f"  [AI FALLBACK] {meta.get('write_date')} {meta.get('broker')} | {summary['ai_error'][:120]}", flush=True)
        else:
            summary = build_structured_fallback_summary(meta, pdf_text)
            if download_err:
                summary["ai_error"] = f"PDF 다운로드 참고: {download_err[:160]}"

        existing_by_id[key] = _merge_report(meta, summary)

    all_reports = list(existing_by_id.values())
    all_reports.sort(key=lambda r: (r.get("write_date", ""), r.get("raw_time", "")), reverse=True)
    all_reports = all_reports[:MAX_STORED_REPORTS]

    new_briefings = _rebuild_daily_briefings(all_reports, existing_briefings, api_key=api_key)
    ai_count = sum(1 for r in all_reports if r.get("ai_mode") == "gemini")

    updated = {
        "schema_rev": RESEARCH_REV,
        "updated_at_kst": _now_kst_str(),
        "source_url": TRUEFRIEND_PAGE_URL,
        "ai_enabled": bool(api_key) or ai_count > 0,
        "reports": all_reports,
        "daily_briefings": new_briefings,
    }
    _atomic_write_json(path, updated)
    return updated


def summarize_single_report_live(
    secure_id: str,
    api_key: str,
    path: str = DATA_FILE,
) -> dict[str, Any]:
    """On-demand deep AI summarization for a single cached report from the Streamlit UI."""
    api_key = (api_key or "").strip()
    if not api_key:
        raise ValueError("Gemini API Key가 필요합니다.")
    store = load_research_news(path)
    reports = list(store.get("reports") or [])
    target_idx = next((i for i, r in enumerate(reports) if r.get("secure_id") == secure_id), -1)
    if target_idx < 0:
        raise ValueError("해당 리포트를 찾을 수 없습니다.")

    meta = reports[target_idx]
    pdf_bytes = download_report_pdf(secure_id)
    pdf_text = extract_pdf_text(pdf_bytes)
    summary = summarize_pdf_with_gemini(api_key, meta, pdf_bytes, pdf_text)
    reports[target_idx] = _merge_report(meta, summary)

    target_date = meta.get("write_date", "")
    briefings = dict(store.get("daily_briefings") or {})
    if target_date:
        day_reports = [r for r in reports if r.get("write_date") == target_date]
        briefings[target_date] = synthesize_daily_briefing(target_date, day_reports, api_key=api_key)

    store["reports"] = reports
    store["daily_briefings"] = briefings
    store["ai_enabled"] = True
    store["updated_at_kst"] = _now_kst_str()
    _atomic_write_json(path, store)
    return store


# ----------------------------------------------------------- Streamlit UI
def _sentiment_style(sentiment: str) -> tuple[str, str]:
    s = (sentiment or "중립").strip()
    if s == "강세":
        return "#15803d", "rgba(21,128,61,0.11)"
    if s == "약세":
        return "#b91c1c", "rgba(185,28,28,0.11)"
    if s == "혼조":
        return "#b45309", "rgba(180,83,9,0.12)"
    return "#57534e", "rgba(87,83,78,0.11)"


def _esc(val: Any) -> str:
    return html.escape(str(val if val is not None else ""))


def _render_daily_briefing_html(brief: dict[str, Any]) -> str:
    if not brief:
        return ""
    tone = str(brief.get("market_tone") or "중립")
    tone_color, tone_bg = _sentiment_style(tone)
    is_ai = brief.get("ai_mode") == "gemini"
    mode_badge = (
        '<span style="font-size:0.72rem;font-weight:700;color:#b08338;background:rgba(176,131,56,0.14);padding:3px 9px;border-radius:999px;">✨ Gemini 종합 분석</span>'
        if is_ai
        else '<span style="font-size:0.72rem;font-weight:700;color:#57534e;background:rgba(28,25,23,0.08);padding:3px 9px;border-radius:999px;">📄 리포트 통합 요약</span>'
    )
    brokers_txt = ", ".join(_esc(b) for b in (brief.get("brokers") or []))
    overview_paras = [
        f'<p style="margin:0 0 8px 0;line-height:1.68;color:#292524;font-size:0.94rem;">{_esc(p.strip())}</p>'
        for p in str(brief.get("overview") or "").split("\n")
        if p.strip()
    ]

    themes_html = ""
    if brief.get("key_themes"):
        items = "".join(
            f'<li style="margin-bottom:6px;line-height:1.6;color:#292524;font-size:0.9rem;">{_esc(it)}</li>'
            for it in brief["key_themes"]
        )
        themes_html = (
            '<div style="margin-top:14px;">'
            '<div style="font-size:0.82rem;font-weight:800;color:#1c1917;margin-bottom:6px;letter-spacing:-0.01em;">🔑 핵심 시장 테마 · 주요 수치</div>'
            f'<ul style="margin:0;padding-left:18px;">{items}</ul></div>'
        )

    moves_html = ""
    if brief.get("sector_stock_moves"):
        items = "".join(
            f'<li style="margin-bottom:5px;line-height:1.58;color:#292524;font-size:0.89rem;">{_esc(it)}</li>'
            for it in brief["sector_stock_moves"]
        )
        moves_html = (
            '<div style="margin-top:14px;">'
            '<div style="font-size:0.82rem;font-weight:800;color:#1c1917;margin-bottom:6px;">📈 주요 섹터 · 종목 움직임</div>'
            f'<ul style="margin:0;padding-left:18px;">{items}</ul></div>'
        )

    watch_html = ""
    if brief.get("watch_next"):
        items = "".join(
            f'<li style="margin-bottom:5px;line-height:1.58;color:#44403c;font-size:0.88rem;">{_esc(it)}</li>'
            for it in brief["watch_next"]
        )
        watch_html = (
            '<div style="margin-top:14px;background:#f2efe9;border-radius:12px;padding:12px 14px;border:1px solid rgba(28,25,23,0.07);">'
            '<div style="font-size:0.81rem;font-weight:800;color:#1c1917;margin-bottom:5px;">👀 다음 체크포인트</div>'
            f'<ul style="margin:0;padding-left:18px;">{items}</ul></div>'
        )

    return (
        '<div style="background:#faf9f6;border:1px solid rgba(28,25,23,0.11);border-left:5px solid #18181b;'
        'border-radius:18px;padding:22px 24px;margin:10px 0 22px 0;box-shadow:0 6px 22px rgba(28,25,23,0.06);">'
        '<div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;margin-bottom:10px;">'
        '<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">'
        f'<span style="font-size:0.74rem;font-weight:800;color:{tone_color};background:{tone_bg};padding:3px 10px;border-radius:999px;">시장 톤 · {_esc(tone)}</span>'
        f'{mode_badge}'
        f'<span style="font-size:0.76rem;color:#78716c;font-weight:600;">리포트 {int(brief.get("source_count") or 0)}건 · {brokers_txt}</span>'
        '</div>'
        f'<span style="font-size:0.78rem;font-weight:700;color:#78716c;">{_esc(brief.get("date", ""))}</span>'
        '</div>'
        f'<div style="font-size:1.2rem;font-weight:800;color:#1c1917;letter-spacing:-0.02em;margin-bottom:10px;line-height:1.35;">{_esc(brief.get("title", ""))}</div>'
        f'{"".join(overview_paras)}'
        f'{themes_html}{moves_html}{watch_html}'
        '</div>'
    )


def _render_visuals_html(visuals: list[dict[str, Any]]) -> str:
    """리포트 안의 표와 차트를 풀어 쓴 칸."""
    blocks = []
    for v in visuals or []:
        page = f' <span style="font-size:0.74rem;color:#57534e;font-weight:600;">{int(v["page"])}쪽</span>' if v.get("page") else ""
        table = ""
        if v.get("rows"):
            head = "".join(f'<th style="padding:6px 9px;text-align:{"left" if i == 0 else "right"};white-space:nowrap;">{_esc(c)}</th>' for i, c in enumerate(v["columns"]))
            body = "".join(
                "<tr>" + "".join(f'<td style="padding:6px 9px;text-align:{"left" if i == 0 else "right"};color:#1c1917;">{_esc(c)}</td>' for i, c in enumerate(row)) + "</tr>"
                for row in v["rows"]
            )
            table = f'<div style="overflow-x:auto;margin:8px 0 4px 0;"><table style="width:100%;border-collapse:collapse;font-size:0.84rem;"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'
        note = ""
        if v.get("checked") is False:
            note = '<div style="font-size:0.8rem;color:#57534e;margin-top:5px;">표의 숫자가 원문과 맞는지 확인되지 않아 숨겼습니다. 원문 PDF에서 봐 주세요.</div>'
        elif v.get("checked"):
            note = '<div style="font-size:0.78rem;color:#15803d;">✔ 원문 숫자와 대조함</div>'
        points = "".join(f'<li style="margin-bottom:4px;line-height:1.6;color:#292524;font-size:0.88rem;">{_esc(x)}</li>' for x in v.get("points") or [])
        blocks.append(
            '<div style="margin-top:9px;background:#ffffff;border:2px solid #231f1b;border-radius:11px 14px 10px 13px;padding:11px 14px;">'
            f'<div style="font-size:0.9rem;font-weight:800;color:#1c1917;">{"📋" if v.get("kind") == "표" else "📈"} {_esc(v.get("title", ""))}{page}</div>'
            f'<div style="font-size:0.88rem;line-height:1.6;color:#292524;margin-top:4px;">{_esc(v.get("meaning", ""))}</div>'
            f'{table}{note}' + (f'<ul style="margin:6px 0 0 0;padding-left:18px;">{points}</ul>' if points else "") + "</div>"
        )
    if not blocks:
        return ""
    return f'<div style="margin-top:16px;font-size:0.95rem;font-weight:800;color:#1c1917;">📊 표·차트 정리 ({len(blocks)}개)</div>' + "".join(blocks)


def _render_report_body_html(report: dict[str, Any]) -> str:
    s_color, s_bg = _sentiment_style(report.get("sentiment", "중립"))
    is_ai = report.get("ai_mode") == "gemini"
    ai_badge = (
        '<span style="font-size:0.72rem;font-weight:700;color:#b08338;background:rgba(176,131,56,0.14);padding:2px 9px;border-radius:999px;">✨ Gemini PDF 심층요약</span>'
        if is_ai
        else '<span style="font-size:0.72rem;font-weight:700;color:#57534e;background:rgba(28,25,23,0.07);padding:2px 9px;border-radius:999px;">📄 PDF 원문 발췌</span>'
    )

    dt_label = f"{report.get('write_date', '')} {report.get('write_time', '')}".strip()
    writer = str(report.get("writer") or "").strip()
    meta_right = f"{_esc(dt_label)} · {int(report.get('page_count') or 1)}p"
    if writer:
        meta_right += f" · {_esc(writer)}"

    metrics_html = ""
    if report.get("key_metrics"):
        pills = "".join(
            f'<span style="display:inline-block;font-size:0.76rem;font-weight:700;color:#1c1917;'
            f'background:#f2efe9;border:1px solid rgba(28,25,23,0.1);border-radius:8px;padding:3px 9px;margin:0 5px 5px 0;">{_esc(m)}</span>'
            for m in report["key_metrics"]
        )
        metrics_html = f'<div style="margin:10px 0 6px 0;">{pills}</div>'

    tickers_html = ""
    if report.get("tickers"):
        tpills = "".join(
            f'<span style="display:inline-block;font-size:0.72rem;font-weight:700;color:#1e40af;'
            f'background:rgba(30,64,175,0.08);border-radius:999px;padding:2px 8px;margin:0 4px 4px 0;">${_esc(t)}</span>'
            for t in report["tickers"]
        )
        tickers_html = f'<div style="margin-bottom:10px;">{tpills}</div>'

    sections_html_parts: list[str] = []
    for sec in report.get("detailed_sections") or []:
        heading = _esc(sec.get("heading", ""))
        bullets = "".join(
            f'<li style="margin-bottom:6px;line-height:1.64;color:#292524;font-size:0.9rem;">{_esc(b)}</li>'
            for b in (sec.get("bullets") or [])
        )
        sections_html_parts.append(
            '<div style="margin-top:12px;">'
            f'<div style="font-size:0.86rem;font-weight:800;color:#1c1917;margin-bottom:6px;border-bottom:1px solid rgba(28,25,23,0.07);padding-bottom:4px;">{heading}</div>'
            f'<ul style="margin:0;padding-left:18px;">{bullets}</ul>'
            '</div>'
        )

    implications_html = ""
    if report.get("investment_implications"):
        items = "".join(
            f'<li style="margin-bottom:5px;line-height:1.6;color:#14532d;font-size:0.88rem;">{_esc(x)}</li>'
            for x in report["investment_implications"]
        )
        implications_html = (
            '<div style="margin-top:14px;background:rgba(21,128,61,0.06);border:1px solid rgba(21,128,61,0.18);border-radius:12px;padding:11px 14px;">'
            '<div style="font-size:0.82rem;font-weight:800;color:#15803d;margin-bottom:5px;">🎯 투자 시사점 · 체크포인트</div>'
            f'<ul style="margin:0;padding-left:18px;">{items}</ul></div>'
        )

    risks_html = ""
    if report.get("risks"):
        items = "".join(
            f'<li style="margin-bottom:5px;line-height:1.6;color:#7f1d1d;font-size:0.88rem;">{_esc(x)}</li>'
            for x in report["risks"]
        )
        risks_html = (
            '<div style="margin-top:10px;background:rgba(185,28,28,0.05);border:1px solid rgba(185,28,28,0.16);border-radius:12px;padding:11px 14px;">'
            '<div style="font-size:0.82rem;font-weight:800;color:#b91c1c;margin-bottom:5px;">⚠️ 주요 리스크 요인</div>'
            f'<ul style="margin:0;padding-left:18px;">{items}</ul></div>'
        )

    err_note = ""
    if report.get("ai_error") and not is_ai:
        err_note = (
            f'<div style="margin-top:8px;font-size:0.75rem;color:#9a3412;">'
            f'참고: {_esc(report.get("ai_error"))}</div>'
        )

    return (
        '<div style="padding:2px 2px 6px 2px;">'
        '<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px;margin-bottom:8px;">'
        '<div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">'
        f'<span style="font-size:0.72rem;font-weight:800;color:#faf9f6;background:#18181b;padding:2px 9px;border-radius:999px;">{_esc(report.get("broker", ""))}</span>'
        f'<span style="font-size:0.72rem;font-weight:700;color:#1c1917;background:rgba(28,25,23,0.07);padding:2px 9px;border-radius:999px;">{_esc(report.get("category", ""))}</span>'
        f'<span style="font-size:0.72rem;font-weight:800;color:{s_color};background:{s_bg};padding:2px 9px;border-radius:999px;">{_esc(report.get("sentiment", "중립"))}</span>'
        f'{ai_badge}'
        '</div>'
        f'<span style="font-size:0.76rem;color:#78716c;font-weight:600;">{meta_right}</span>'
        '</div>'
        f'<div style="font-size:1.03rem;font-weight:800;color:#1c1917;line-height:1.4;margin-bottom:4px;">{_esc(report.get("headline", ""))}</div>'
        f'{metrics_html}{tickers_html}'
        f'{"".join(sections_html_parts)}'
        f'{_render_visuals_html(report.get("visuals") or [])}'
        f'{implications_html}{risks_html}{err_note}'
        '</div>'
    )


def render_research_news_page(gemini_key: str = "") -> None:
    """Render the 📰 시황뉴스 tab inside the Streamlit dashboard."""
    import streamlit as st

    effective_key = (gemini_key or "").strip()
    store = load_research_news()
    reports: list[dict[str, Any]] = list(store.get("reports") or [])
    briefings: dict[str, Any] = dict(store.get("daily_briefings") or {})
    updated_at = store.get("updated_at_kst") or "아직 수집 기록 없음"
    ai_count = sum(1 for r in reports if r.get("ai_mode") == "gemini")
    fallback_count = len(reports) - ai_count
    visual_count = sum(len(r.get("visuals") or []) for r in reports)

    # Hero Header
    st.markdown(
        '<div class="hero-wrap">'
        '<div>'
        '<div class="hero-title">📰 시황 최신 뉴스 · 증권사 리포트 심층 브리핑</div>'
        '<div class="hero-sub">한국투자증권·연합인포맥스 미국주식 리서치 PDF 매일 자동 수집 &amp; Gemini AI 심층 요약</div>'
        '</div>'
        '<div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;">'
        f'<span style="font-size:0.76rem;font-weight:600;color:#e7e5e4;background:rgba(255,255,255,0.1);padding:5px 12px;border-radius:999px;">🕒 {_esc(updated_at)}</span>'
        f'<span style="font-size:0.76rem;font-weight:700;color:#faf9f6;background:rgba(176,131,56,0.32);padding:5px 12px;border-radius:999px;">저장 {len(reports)}건 · AI 심층 {ai_count}건 · 표·차트 {visual_count}개</span>'
        '</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    if fallback_count > 0:
        st.info(
            f"AI가 리포트 PDF 전문(표·차트 포함)을 매일 읽고 요약합니다. {len(reports)}건 중 {fallback_count}건은 "
            "아직 AI가 읽지 못해 본문 일부만 보여 드리며, 다음 자동 수집 때 다시 시도합니다."
        )

    # Filter & Refresh Toolbar
    avail_dates = sorted({r.get("write_date", "") for r in reports if r.get("write_date")}, reverse=True)
    avail_brokers = sorted({r.get("broker", "") for r in reports if r.get("broker")})

    fc1, fc2, fc3, fc4, fc5 = st.columns([1.15, 1.1, 1.1, 1.65, 1.25], vertical_alignment="bottom")
    with fc1:
        sel_date = st.selectbox("날짜", options=["전체 날짜"] + avail_dates, index=0, key="rn_date_filter")
    with fc2:
        sel_cat = st.selectbox("분류", options=["전체"] + list(ALLOWED_CATEGORIES), index=0, key="rn_cat_filter")
    with fc3:
        sel_broker = st.selectbox("증권사", options=["전체 증권사"] + avail_brokers, index=0, key="rn_broker_filter")
    with fc4:
        search_q = st.text_input("검색", placeholder="제목 · 내용 · 티커 (예: NVDA, 연준)", key="rn_search_q")
    with fc5:
        if st.button("🔄 지금 최신 리포트 수집", type="primary", width="stretch", key="rn_refresh_btn"):
            spinner_msg = (
                "최신 리서치 PDF 수집 및 Gemini AI 심층 요약 중..."
                if effective_key
                else "최신 리서치 PDF 수집 및 본문 추출 중..."
            )
            with st.spinner(spinner_msg):
                try:
                    update_research_news(
                        days=10,
                        max_reports=15,
                        api_key=effective_key,
                        max_ai_calls=6,
                    )
                    st.rerun()
                except Exception as exc:
                    st.error(f"리포트 수집 실패: {exc}")

    # Daily Combined Briefing Card
    target_brief_date = sel_date if (sel_date != "전체 날짜" and sel_date in briefings) else (avail_dates[0] if avail_dates else "")
    if target_brief_date and briefings.get(target_brief_date):
        st.markdown('<div class="section-title">🌅 종합 시황 브리핑</div>', unsafe_allow_html=True)
        st.markdown(_render_daily_briefing_html(briefings[target_brief_date]), unsafe_allow_html=True)

    # Filter report feed
    filtered: list[dict[str, Any]] = []
    q_low = (search_q or "").strip().lower()
    for r in reports:
        if sel_date != "전체 날짜" and r.get("write_date") != sel_date:
            continue
        if sel_cat != "전체" and r.get("category") != sel_cat:
            continue
        if sel_broker != "전체 증권사" and r.get("broker") != sel_broker:
            continue
        if q_low:
            hay = " ".join([
                r.get("title", ""),
                r.get("headline", ""),
                r.get("broker", ""),
                " ".join(r.get("tickers") or []),
                " ".join(r.get("key_metrics") or []),
                " ".join(b for s in (r.get("detailed_sections") or []) for b in (s.get("bullets") or [])),
                " ".join(f"{v['title']} {v['meaning']} {' '.join(v['points'])}" for v in (r.get("visuals") or [])),
            ]).lower()
            if q_low not in hay:
                continue
        filtered.append(r)

    st.markdown(
        f'<div class="section-title">📚 리포트별 상세 요약 ({len(filtered)}건)</div>',
        unsafe_allow_html=True,
    )

    if not filtered:
        st.info("조건에 맞는 리포트가 없습니다. 필터를 조정하거나 '지금 최신 리포트 수집' 버튼을 눌러 주세요.")
        return

    for idx, report in enumerate(filtered):
        sid = report.get("secure_id", f"idx_{idx}")
        ai_tag = "✨AI" if report.get("ai_mode") == "gemini" else "📄PDF"
        exp_label = (
            f"[{report.get('write_date', '')}] {report.get('broker', '')} · "
            f"{report.get('title', '')} ({report.get('page_count', 1)}p · {ai_tag})"
        )
        with st.expander(exp_label, expanded=(idx < 3)):
            st.markdown(_render_report_body_html(report), unsafe_allow_html=True)
            btn_c1, btn_c2, _ = st.columns([1.2, 1.8, 3.0])
            with btn_c1:
                if report.get("pdf_url"):
                    st.link_button("📄 원문 PDF 열기", report["pdf_url"], width="stretch")
            with btn_c2:
                if report.get("ai_mode") != "gemini" and effective_key and report.get("secure_id"):
                    if st.button("✨ 이 리포트 AI 심층 요약 실행", key=f"rn_ai_{sid}", width="stretch"):
                        with st.spinner("Gemini가 PDF 전문을 읽고 심층 요약 중..."):
                            try:
                                summarize_single_report_live(report["secure_id"], effective_key)
                                st.rerun()
                            except Exception as exc:
                                st.error(f"AI 요약 실패: {exc}")

    st.caption(
        f"원문 출처: [한국투자증권 해외주식 리서치리포트]({TRUEFRIEND_PAGE_URL}) (연합인포맥스 제공) · "
        "저작권 보호를 위해 원문 전문 대신 개인 참고용 요약과 원문 PDF 직접 링크를 제공합니다."
    )


# ----------------------------------------------------------- CLI Runner
def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch & summarize Truefriend/Einfomax US research PDFs.")
    parser.add_argument("--days", type=int, default=14, help="Lookback days to query (default: 14)")
    parser.add_argument("--max-reports", type=int, default=20, help="Maximum newest reports to process (default: 20)")
    parser.add_argument("--max-ai-calls", type=int, default=12, help="Maximum Gemini API calls per run (default: 12)")
    args = parser.parse_args()

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    print(
        f"[research_news] start days={args.days} max_reports={args.max_reports} "
        f"max_ai_calls={args.max_ai_calls} gemini={'ON' if api_key else 'OFF (fallback)'}"
    )
    result = update_research_news(
        days=args.days,
        max_reports=args.max_reports,
        api_key=api_key,
        max_ai_calls=args.max_ai_calls,
    )
    reports = result.get("reports") or []
    ai_cnt = sum(1 for r in reports if r.get("ai_mode") == "gemini")
    print(
        f"[research_news] done total={len(reports)} ai={ai_cnt} "
        f"briefings={len(result.get('daily_briefings') or {})} updated={result.get('updated_at_kst')}"
    )


if __name__ == "__main__":
    main()
