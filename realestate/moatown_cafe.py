"""Dunchon 2-dong Moatown Naver Cafe (dunchonmoatown2) public post monitor,
Gemini multimodal PDF/official-document-image deep summarizer,
iPhone ntfy push notifier, and Streamlit luxury UI renderer.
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

MOATOWN_CAFE_REV = "m_cafe_v1"

CAFE_ID = 31143115
CAFE_SLUG = "dunchonmoatown2"
CAFE_HOME_URL = f"https://cafe.naver.com/{CAFE_SLUG}"
CAFE_ARTICLE_URL = f"https://cafe.naver.com/{CAFE_SLUG}/{{article_id}}"
LIST_API_URL = "https://apis.naver.com/cafe-web/cafe2/ArticleListV2dot1.json"
DETAIL_API_URL = f"https://apis.naver.com/cafe-web/cafe-articleapi/v2.1/cafes/{CAFE_ID}/articles/{{article_id}}"

HTTP_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Referer": CAFE_HOME_URL,
    "Accept-Language": "ko-KR,ko;q=0.9,en;q=0.8",
}

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "moatown_cafe_news.json")
GEMINI_FALLBACK_MODELS = ("gemini-3.5-flash-lite", "gemini-3.1-flash-lite")
GEMINI_MAX_INLINE_PDF_BYTES = 12 * 1024 * 1024
MAX_DOWNLOAD_PDF_BYTES = 20 * 1024 * 1024
MAX_INLINE_IMAGE_BYTES = 4 * 1024 * 1024
MAX_INLINE_IMAGES = 5
MAX_PDF_PAGES = 35
GEMINI_MAX_TEXT_CHARS = 60000
MAX_STORED_ARTICLES = 60

DASHBOARD_RE_URL = "https://stock-agent-seokhwan.streamlit.app/?mode=realestate"
KST = timezone(timedelta(hours=9))

ALLOWED_IMPORTANCE = ("핵심", "주요", "참고")
ALLOWED_DOC_TYPES = ("회의자료·의사록", "구청·공문서", "고시·공고", "계약·용역", "일반공지")


def _now_kst_str() -> str:
    return datetime.now(KST).strftime("%Y-%m-%d %H:%M KST")


def _epoch_to_kst(raw_ts: Any) -> tuple[str, str]:
    try:
        ts = float(raw_ts)
    except (TypeError, ValueError):
        return "", ""
    if ts <= 0:
        return "", ""
    if ts > 1e11:  # milliseconds
        ts /= 1000.0
    dt = datetime.fromtimestamp(ts, tz=KST)
    return dt.strftime("%Y/%m/%d"), dt.strftime("%H:%M")


def _clean_html_text(raw_html: str) -> str:
    text = re.sub(r"<br\s*/?>|</p>|</div>|</li>|</tr>", "\n", raw_html or "", flags=re.I)
    text = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", " ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    lines: list[str] = []
    for ln in text.splitlines():
        cleaned = re.sub(r"[ \t\u00a0]+", " ", ln).strip()
        if cleaned:
            lines.append(cleaned)
    return "\n".join(lines)


def _infer_doc_type(menu_name: str, subject: str) -> str:
    txt = f"{menu_name} {subject}".lower()
    if any(k in txt for k in ("의사록", "회의자료", "대의원", "이사회", "총회", "회의록")):
        return "회의자료·의사록"
    if any(k in txt for k in ("공문", "강동구청", "서울시", "보완", "접수", "신고", "수신", "발신", "발송")):
        return "구청·공문서"
    if any(k in txt for k in ("고시", "공고", "입찰", "선정공고")):
        return "고시·공고"
    if any(k in txt for k in ("계약", "용역")):
        return "계약·용역"
    return "일반공지"


def _default_store() -> dict[str, Any]:
    return {
        "schema_rev": MOATOWN_CAFE_REV,
        "cafe_id": CAFE_ID,
        "cafe_url": CAFE_HOME_URL,
        "updated_at_kst": "",
        "ai_enabled": False,
        "latest_summary": {},
        "articles": [],
    }


def _atomic_write_json(path: str, payload: dict[str, Any]) -> None:
    folder = os.path.dirname(os.path.abspath(path)) or "."
    os.makedirs(folder, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(prefix=".moatown_cafe_", suffix=".tmp", dir=folder)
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


def load_cafe_news(path: str = DATA_FILE) -> dict[str, Any]:
    if not os.path.exists(path):
        return _default_store()
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, dict):
            return _default_store()
        data.setdefault("schema_rev", MOATOWN_CAFE_REV)
        data.setdefault("cafe_id", CAFE_ID)
        data.setdefault("cafe_url", CAFE_HOME_URL)
        data.setdefault("updated_at_kst", "")
        data.setdefault("ai_enabled", False)
        if not isinstance(data.get("latest_summary"), dict):
            data["latest_summary"] = {}
        if not isinstance(data.get("articles"), list):
            data["articles"] = []
        return data
    except Exception:
        return _default_store()


# ------------------------------------------------------------ Naver Cafe Public APIs
def fetch_cafe_article_list(per_page: int = 20) -> list[dict[str, Any]]:
    params = {
        "search.clubid": str(CAFE_ID),
        "search.queryType": "lastArticle",
        "search.page": "1",
        "search.perPage": str(max(1, min(50, per_page))),
    }
    resp = requests.get(LIST_API_URL, params=params, headers=HTTP_HEADERS, timeout=20)
    resp.raise_for_status()
    rows = resp.json().get("message", {}).get("result", {}).get("articleList") or []

    items: list[dict[str, Any]] = []
    for row in rows:
        try:
            aid = int(row.get("articleId"))
        except (TypeError, ValueError):
            continue
        w_date, w_time = _epoch_to_kst(row.get("writeDateTimestamp") or row.get("writeDate"))
        menu_name = str(row.get("menuName") or "").strip()
        subject = html.unescape(str(row.get("subject") or "").strip())
        items.append({
            "article_id": aid,
            "menu_id": row.get("menuId"),
            "menu_name": menu_name,
            "subject": subject,
            "writer": str(row.get("writerNickname") or "").strip(),
            "write_date": w_date,
            "write_time": w_time,
            "is_open": bool(row.get("openArticle", False)),
            "has_file": bool(row.get("attachFile", False)),
            "has_image": bool(row.get("attachImage", False)),
            "cafe_url": CAFE_ARTICLE_URL.format(article_id=aid),
            "doc_type": _infer_doc_type(menu_name, subject),
        })
    items.sort(key=lambda x: x["article_id"], reverse=True)
    return items


def fetch_public_article_detail(article_id: int) -> dict[str, Any]:
    """Fetch public article body, PDF/file attachments, and document images (no auth bypass)."""
    url = DETAIL_API_URL.format(article_id=article_id)
    resp = requests.get(url, headers=HTTP_HEADERS, timeout=20)
    if resp.status_code in (401, 403):
        return {"accessible": False}
    resp.raise_for_status()
    res = resp.json().get("result") or {}
    art = res.get("article") or {}
    if not art.get("isReadable", True) or not art.get("isOpen", True):
        return {"accessible": False}

    content_html = str(art.get("contentHtml") or "")
    body_text = _clean_html_text(content_html)

    pdf_attaches: list[dict[str, Any]] = []
    other_attaches: list[dict[str, Any]] = []
    for att in res.get("attaches") or []:
        if not isinstance(att, dict):
            continue
        ext = str(att.get("extension") or "").lower().strip(".")
        a_url = str(att.get("url") or "").strip()
        a_name = str(att.get("fullName") or att.get("name") or "첨부파일").strip()
        a_size = int(att.get("size") or 0)
        entry = {"name": a_name, "url": a_url, "extension": ext, "size": a_size}
        if ext == "pdf" and a_url:
            pdf_attaches.append(entry)
        elif a_url:
            other_attaches.append(entry)

    # Extract content document images (deduplicated, excluding tiny icons/stickers)
    raw_imgs = re.findall(r'https://cafeptthumb-phinf\.pstatic\.net[^"\'\s<>)]+', content_html)
    image_urls: list[str] = []
    seen_img: set[str] = set()
    for img_url in raw_imgs:
        u = html.unescape(img_url)
        low = u.lower()
        if any(skip in low for skip in ("sticker", "profile", "icon", "f100_100", "c77_77")):
            continue
        base_key = u.split("?")[0]
        if base_key in seen_img:
            continue
        seen_img.add(base_key)
        image_urls.append(u)

    w_date, w_time = _epoch_to_kst(art.get("writeDate"))
    return {
        "accessible": True,
        "body_text": body_text,
        "pdf_attaches": pdf_attaches,
        "other_attaches": other_attaches,
        "image_urls": image_urls,
        "write_date": w_date,
        "write_time": w_time,
    }


def _download_pdf(url: str) -> bytes | None:
    try:
        resp = requests.get(url, headers=HTTP_HEADERS, timeout=30, stream=True)
        resp.raise_for_status()
        chunks: list[bytes] = []
        total = 0
        for chunk in resp.iter_content(chunk_size=65536):
            total += len(chunk)
            if total > MAX_DOWNLOAD_PDF_BYTES:
                return None
            chunks.append(chunk)
        data = b"".join(chunks)
        return data if data.startswith(b"%PDF") else None
    except Exception:
        return None


def _extract_pdf_text(pdf_bytes: bytes, max_pages: int = MAX_PDF_PAGES) -> str:
    try:
        reader = PdfReader(io.BytesIO(pdf_bytes))
        pages: list[str] = []
        for pg in reader.pages[:max_pages]:
            try:
                t = pg.extract_text() or ""
            except Exception:
                t = ""
            if t.strip():
                pages.append(t.strip())
        txt = "\n\n".join(pages)
        txt = re.sub(r"[ \t\u00a0]+", " ", txt)
        txt = re.sub(r"\n{3,}", "\n\n", txt).strip()
        return txt
    except Exception:
        return ""


def _download_images(image_urls: list[str], max_images: int = MAX_INLINE_IMAGES) -> list[tuple[str, bytes]]:
    out: list[tuple[str, bytes]] = []
    for u in image_urls[:max_images]:
        try:
            resp = requests.get(u, headers=HTTP_HEADERS, timeout=20)
            resp.raise_for_status()
            data = resp.content
            if not data or len(data) > MAX_INLINE_IMAGE_BYTES:
                continue
            ct = (resp.headers.get("Content-Type") or "").lower().split(";")[0].strip()
            if ct not in ("image/jpeg", "image/png", "image/webp"):
                if data.startswith(b"\xff\xd8"):
                    ct = "image/jpeg"
                elif data.startswith(b"\x89PNG"):
                    ct = "image/png"
                else:
                    continue
            out.append((ct, data))
        except Exception:
            continue
    return out


# ------------------------------------------------------------ Gemini REST Helpers
def _strip_json_fences(raw: str) -> str:
    txt = (raw or "").strip()
    if txt.startswith("```"):
        txt = re.sub(r"^```(?:json)?\s*", "", txt, flags=re.I)
        txt = re.sub(r"\s*```$", "", txt)
    s = txt.find("{")
    e = txt.rfind("}")
    if s != -1 and e != -1 and e > s:
        txt = txt[s : e + 1]
    return txt.strip()


def _call_gemini_json(api_key: str, parts: list[dict[str, Any]], max_output_tokens: int = 8192) -> tuple[dict[str, Any], str]:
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
                resp = requests.post(url, json=payload, timeout=110)
                if resp.status_code in (429, 500, 503):
                    last_err = RuntimeError(f"Gemini API 오류 ({model_name}, {resp.status_code}): {resp.text[:220]}")
                    if attempt < 2:
                        time.sleep(2.5 * (2 ** attempt))
                        continue
                    break
                if resp.status_code == 404:
                    last_err = RuntimeError(f"Gemini 모델 없음 ({model_name}, 404)")
                    break
                if resp.status_code != 200:
                    raise RuntimeError(f"Gemini API 오류 ({model_name}, {resp.status_code}): {resp.text[:220]}")
                body = resp.json()
                candidates = body.get("candidates") or []
                if not candidates:
                    raise RuntimeError(f"Gemini 응답에 candidates가 없습니다 ({model_name}).")
                text = "".join(
                    str(p.get("text") or "")
                    for p in (candidates[0].get("content", {}).get("parts") or [])
                )
                parsed = json.loads(_strip_json_fences(text))
                if not isinstance(parsed, dict):
                    raise ValueError("Gemini JSON 응답이 dict가 아닙니다.")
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


# ------------------------------------------------------------ Summarizers
def build_member_only_entry(meta: dict[str, Any]) -> dict[str, Any]:
    return {
        **meta,
        "ai_mode": "member_only",
        "ai_model": "",
        "ai_error": "",
        "importance": "참고",
        "headline": "조합원(카페 멤버) 전용 게시글 — 카페 로그인 후 원문 확인",
        "key_figures": [],
        "detailed_sections": [],
        "owner_checkpoints": [],
        "action_schedule": [],
        "pdf_attaches": [],
        "image_count": 0,
        "summarized_at_kst": _now_kst_str(),
    }


def build_cafe_fallback_summary(meta: dict[str, Any], detail: dict[str, Any], pdf_text: str) -> dict[str, Any]:
    sections: list[dict[str, Any]] = []
    body = (detail.get("body_text") or "").strip()
    if body:
        body_lines = [ln.strip() for ln in body.splitlines() if len(ln.strip()) >= 8][:10]
        if body_lines:
            sections.append({"heading": "게시글 본문 내용", "bullets": body_lines})

    if pdf_text:
        chunks: list[str] = []
        total = 0
        for raw_p in re.split(r"\n{2,}", pdf_text):
            p = re.sub(r"\s+", " ", raw_p).strip()
            if len(p) < 25:
                continue
            if len(p) > 360:
                p = p[:357].rsplit(" ", 1)[0] + "…"
            chunks.append(p)
            total += len(p)
            if len(chunks) >= 14 or total >= 3500:
                break
        if chunks:
            sections.append({"heading": "첨부 PDF 본문 주요 발췌", "bullets": chunks})

    if not sections:
        hint = (
            "스캔 이미지 공문서입니다. Gemini AI 요약을 실행하거나 카페 원문에서 이미지를 확인해 주세요."
            if detail.get("image_urls")
            else "상세 내용은 아래 카페 원문 링크에서 확인해 주세요."
        )
        sections.append({"heading": "요약 안내", "bullets": [hint]})

    pdf_attaches = detail.get("pdf_attaches") or []
    return {
        **meta,
        "ai_mode": "fallback",
        "ai_model": "",
        "ai_error": "",
        "importance": "주요" if meta.get("doc_type") in ("회의자료·의사록", "구청·공문서") else "참고",
        "headline": meta.get("subject", "카페 게시글"),
        "key_figures": [a["name"] for a in pdf_attaches[:3]],
        "detailed_sections": sections,
        "owner_checkpoints": [],
        "action_schedule": [],
        "pdf_attaches": pdf_attaches,
        "image_count": len(detail.get("image_urls") or []),
        "summarized_at_kst": _now_kst_str(),
    }


def summarize_cafe_article_with_gemini(
    api_key: str,
    meta: dict[str, Any],
    detail: dict[str, Any],
    pdf_bytes: bytes | None,
    pdf_text: str,
    images: list[tuple[str, bytes]],
) -> dict[str, Any]:
    pdf_attaches = detail.get("pdf_attaches") or []
    attach_names = ", ".join(a["name"] for a in pdf_attaches) or "없음"

    prompt = (
        "당신은 서울 모아타운(가로주택·소규모주택정비사업) 조합 실무 및 정비사업 분석 전문가입니다.\n"
        "아래 **둔촌2동 모아타운 2구역 정보 공유 카페**(라이프아파트 통합 편입 포함)의 공식 게시글, 첨부 PDF 회의자료, 또는 강동구청 발송·수신 공문 스캔 이미지를 꼼꼼히 읽고 "
        "조합원/예비 조합원이 원문을 열지 않아도 중요한 안건·수치·일정을 빠짐없이 파악할 수 있도록 **충분히 길고 정확하게** 한국어로 정리하세요.\n\n"
        "중요 원칙:\n"
        "1. 절대로 3줄짜리 피상적인 요약으로 줄이지 마세요. 각 안건(제1호, 제2호...), 핵심 수치(공사비, 차입금, 금리, 비례율, 면적, 세대수, 입찰금액/점수, 보증금), "
        "주요 날짜(총회·대의원회·투표일·접수일·제출기한), 강동구청/서울시 인허가 변경 및 보완 요청 사항, 조합원 영향 사항을 정확히 추출하세요.\n"
        "2. 문서/이미지에 실제로 적힌 사실만 작성하고, 흐릿하거나 확인되지 않은 내용은 추측하지 마세요.\n"
        "3. 단순 서명란/직인/페이지번호/반복 양식은 생략하세요.\n\n"
        f"[게시글 메타정보]\n"
        f"- 게시판: {meta.get('menu_name', '')}\n"
        f"- 제목: {meta.get('subject', '')}\n"
        f"- 작성일: {meta.get('write_date', '')} {meta.get('write_time', '')}\n"
        f"- 첨부 PDF: {attach_names}\n"
        f"- 첨부 이미지 수: {len(images)}장\n"
        f"- 본문 텍스트:\n{(detail.get('body_text') or '(본문 없음 — 첨부 PDF/이미지 참조)')[:8000]}\n\n"
        "아래 JSON 스키마로만 정확히 응답하세요:\n"
        "{\n"
        '  "headline": "핵심 결론을 담은 명확한 한 문장 헤드라인",\n'
        '  "importance": "핵심 | 주요 | 참고 중 하나 (총회/시공사/자금차입/구청 접수·인가/보완 등 중요 문서면 핵심)",\n'
        '  "doc_type": "회의자료·의사록 | 구청·공문서 | 고시·공고 | 계약·용역 | 일반공지 중 하나",\n'
        '  "key_figures": ["문서에 나온 핵심 수치·금액·세대수·날짜 3~6개"],\n'
        '  "detailed_sections": [\n'
        '    {"heading": "구체적인 소제목 (예: 제1호 안건 — ...)", "bullets": ["정확한 수치와 맥락이 담긴 상세 문장", "..."]}\n'
        "  ],\n"
        '  "owner_checkpoints": ["조합원·라이프아파트 소유주 관점의 핵심 체크포인트 2~4개"],\n'
        '  "action_schedule": ["다가오는 일정·투표·마감일 (없으면 빈 배열)"]\n'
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
    elif pdf_text:
        prompt += "\n\n[첨부 PDF 추출 본문]\n" + pdf_text[:GEMINI_MAX_TEXT_CHARS]

    for mime, img_bytes in images[:MAX_INLINE_IMAGES]:
        parts.append({
            "inline_data": {
                "mime_type": mime,
                "data": base64.b64encode(img_bytes).decode("ascii"),
            }
        })
    parts.append({"text": prompt})

    parsed, used_model = _call_gemini_json(api_key, parts, max_output_tokens=8192)
    importance = str(parsed.get("importance") or "주요").strip()
    if importance not in ALLOWED_IMPORTANCE:
        importance = "주요"
    doc_type = str(parsed.get("doc_type") or meta.get("doc_type") or "일반공지").strip()
    if doc_type not in ALLOWED_DOC_TYPES:
        doc_type = meta.get("doc_type") or "일반공지"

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

    return {
        **meta,
        "doc_type": doc_type,
        "ai_mode": "gemini",
        "ai_model": used_model,
        "ai_error": "",
        "importance": importance,
        "headline": str(parsed.get("headline") or meta.get("subject") or "").strip(),
        "key_figures": [str(x).strip() for x in (parsed.get("key_figures") or []) if str(x).strip()][:8],
        "detailed_sections": sections,
        "owner_checkpoints": [str(x).strip() for x in (parsed.get("owner_checkpoints") or []) if str(x).strip()][:6],
        "action_schedule": [str(x).strip() for x in (parsed.get("action_schedule") or []) if str(x).strip()][:6],
        "pdf_attaches": pdf_attaches,
        "image_count": len(images),
        "summarized_at_kst": _now_kst_str(),
    }


def _build_overview_fallback(public_articles: list[dict[str, Any]]) -> dict[str, Any]:
    top = public_articles[:6]
    if not top:
        return {}
    milestones = [
        f"[{a.get('write_date', '')}] {a.get('subject', '')} — {a.get('headline', '')}"
        for a in top
    ]
    return {
        "ai_mode": "fallback",
        "title": "둔촌2동 모아타운 2구역 최신 카페 공문 · 회의자료 동향",
        "updated_basis_date": top[0].get("write_date", ""),
        "overview": f"최근 공개 게시글 {len(top)}건의 회의자료·공문서를 모았습니다. 상세 내용은 아래 게시글 카드에서 확인하세요.",
        "recent_milestones": milestones,
        "upcoming_dates": [],
        "source_article_ids": [a["article_id"] for a in top],
    }


def synthesize_moatown_overview(articles: list[dict[str, Any]], api_key: str = "") -> dict[str, Any]:
    public = [a for a in articles if a.get("ai_mode") != "member_only"][:8]
    if not public:
        return {}
    if not api_key.strip():
        return _build_overview_fallback(public)

    digest: list[str] = []
    for a in public:
        secs = []
        for s in (a.get("detailed_sections") or [])[:4]:
            bs = " / ".join(str(b) for b in (s.get("bullets") or [])[:4])
            secs.append(f"  - {s.get('heading', '')}: {bs}")
        digest.append(
            f"### #{a['article_id']} [{a.get('write_date', '')}] ({a.get('doc_type', '')}) {a.get('subject', '')}\n"
            f"- 헤드라인: {a.get('headline', '')}\n"
            f"- 핵심 수치: {', '.join(a.get('key_figures') or [])}\n"
            f"- 일정: {', '.join(a.get('action_schedule') or [])}\n"
            + "\n".join(secs)
        )

    prompt = (
        f"아래는 둔촌2동 모아타운 2구역 공식 카페(dunchonmoatown2)의 최신 공개 자료 {len(public)}건 요약입니다.\n"
        "조합원 및 라이프아파트 소유주가 현재 사업이 어디까지 왔고 당장 무엇이 중요한지 한눈에 이해할 수 있도록 **정확하고 충실한 최신 추진 경과 종합 브리핑**을 작성하세요.\n\n"
        + "\n\n".join(digest)
        + "\n\n아래 JSON 스키마로만 정확히 응답하세요:\n"
        "{\n"
        '  "title": "현재 시점 기준 핵심 흐름을 담은 브리핑 제목",\n'
        '  "overview": "최근 핵심 변화(총회/대의원회/이사회/구청 접수/자금차입 등)를 2~3문단으로 깊이 있게 정리 (줄바꿈 구분)",\n'
        '  "recent_milestones": ["날짜 순 핵심 경과 4~6개 (정확한 수치 포함)"],\n'
        '  "upcoming_dates": ["향후 확인해야 할 주요 일정·투표·총회·기한 2~5개"]\n'
        "}"
    )

    try:
        parsed, used_model = _call_gemini_json(api_key, [{"text": prompt}], max_output_tokens=4096)
        overview = str(parsed.get("overview") or "").strip()
        if not overview:
            return _build_overview_fallback(public)
        return {
            "ai_mode": "gemini",
            "ai_model": used_model,
            "title": str(parsed.get("title") or "둔촌2동 모아타운 2구역 최신 추진 경과 종합").strip(),
            "updated_basis_date": public[0].get("write_date", ""),
            "overview": overview,
            "recent_milestones": [str(x).strip() for x in (parsed.get("recent_milestones") or []) if str(x).strip()][:8],
            "upcoming_dates": [str(x).strip() for x in (parsed.get("upcoming_dates") or []) if str(x).strip()][:6],
            "source_article_ids": [a["article_id"] for a in public],
        }
    except Exception:
        return _build_overview_fallback(public)


# ------------------------------------------------------------ ntfy Push
def send_moatown_ntfy_alert(
    topic: str,
    new_articles: list[dict[str, Any]],
    click_url: str = DASHBOARD_RE_URL,
    is_test: bool = False,
) -> None:
    if not topic.strip() or not new_articles:
        return
    prefix = "[테스트] " if is_test else ""
    if len(new_articles) == 1:
        a = new_articles[0]
        title = f"{prefix}🏗️ 모아타운 카페 새 글: {a.get('menu_name', '자료')}"
    else:
        title = f"{prefix}🏗️ 모아타운 카페 새 글 {len(new_articles)}건 등록"

    lines: list[str] = []
    for a in new_articles[:5]:
        tag = "멤버전용" if a.get("ai_mode") == "member_only" else a.get("importance", "주요")
        lines.append(f"• [{tag}] {a.get('subject', '')}")
        if a.get("ai_mode") != "member_only" and a.get("headline"):
            hl = a["headline"]
            lines.append(f"  → {hl[:110] + ('…' if len(hl) > 110 else '')}")
    if len(new_articles) > 5:
        lines.append(f"외 {len(new_articles) - 5}건 더 있음")
    lines.append("\n눌러서 부동산 모아타운 탭에서 상세 요약 확인")

    payload: dict[str, Any] = {
        "topic": topic.strip(),
        "title": title,
        "message": "\n".join(lines),
        "priority": 4,
        "tags": ["house", "memo"],
    }
    if click_url.strip():
        payload["click"] = click_url.strip()

    resp = requests.post("https://ntfy.sh", json=payload, timeout=15)
    resp.raise_for_status()


# ------------------------------------------------------------ Incremental Pipeline
def _process_single_article(
    meta: dict[str, Any],
    api_key: str,
    allow_ai: bool,
) -> tuple[dict[str, Any], bool]:
    """Return (processed_article_dict, used_ai_call)."""
    if not meta.get("is_open"):
        return build_member_only_entry(meta), False

    detail = fetch_public_article_detail(meta["article_id"])
    if not detail.get("accessible"):
        return build_member_only_entry(meta), False

    if detail.get("write_date"):
        meta = {**meta, "write_date": detail["write_date"], "write_time": detail.get("write_time", meta.get("write_time", ""))}

    pdf_bytes: bytes | None = None
    pdf_text = ""
    pdf_attaches = detail.get("pdf_attaches") or []
    if pdf_attaches:
        pdf_bytes = _download_pdf(pdf_attaches[0]["url"])
        if pdf_bytes:
            pdf_text = _extract_pdf_text(pdf_bytes)

    images: list[tuple[str, bytes]] = []
    if detail.get("image_urls") and (not pdf_bytes or len(detail.get("body_text") or "") < 200):
        images = _download_images(detail["image_urls"])

    if api_key and allow_ai:
        try:
            res = summarize_cafe_article_with_gemini(api_key, meta, detail, pdf_bytes, pdf_text, images)
            print(f"  [AI OK] #{meta['article_id']} {meta['subject'][:42]} ({res.get('ai_model')})", flush=True)
            time.sleep(1.5)
            return res, True
        except Exception as exc:
            fb = build_cafe_fallback_summary(meta, detail, pdf_text)
            fb["ai_error"] = str(exc)[:220]
            print(f"  [AI FALLBACK] #{meta['article_id']} {fb['ai_error'][:110]}", flush=True)
            return fb, True
    return build_cafe_fallback_summary(meta, detail, pdf_text), False


def update_cafe_news(
    max_articles: int = 15,
    api_key: str = "",
    max_ai_calls: int = 10,
    ntfy_topic: str = "",
    notify_new: bool = True,
    force_notify: bool = False,
    path: str = DATA_FILE,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    api_key = (api_key or "").strip()
    store = load_cafe_news(path)
    existing_by_id = {
        int(a["article_id"]): a
        for a in (store.get("articles") or [])
        if a.get("article_id") is not None
    }
    prev_max_id = max(existing_by_id.keys(), default=0)

    latest_list = fetch_cafe_article_list(per_page=max(15, max_articles))
    targets = latest_list[:max_articles]

    ai_calls_used = 0
    truly_new: list[dict[str, Any]] = []

    for meta in targets:
        aid = meta["article_id"]
        cached = existing_by_id.get(aid)
        if cached and cached.get("ai_mode") in ("gemini", "member_only"):
            continue
        if cached and (not api_key or ai_calls_used >= max_ai_calls):
            continue

        processed, used_ai = _process_single_article(meta, api_key=api_key, allow_ai=(ai_calls_used < max_ai_calls))
        if used_ai:
            ai_calls_used += 1
        existing_by_id[aid] = processed
        if prev_max_id > 0 and aid > prev_max_id:
            truly_new.append(processed)

    all_articles = sorted(existing_by_id.values(), key=lambda x: int(x.get("article_id") or 0), reverse=True)
    all_articles = all_articles[:MAX_STORED_ARTICLES]

    # Rebuild overview only if top public article set changed or upgrading fallback->gemini
    public_ids = [a["article_id"] for a in all_articles if a.get("ai_mode") != "member_only"][:8]
    prev_overview = store.get("latest_summary") or {}
    prev_ids = prev_overview.get("source_article_ids") or []
    need_overview = (
        not prev_overview
        or prev_ids != public_ids
        or (api_key and prev_overview.get("ai_mode") != "gemini")
    )
    latest_summary = synthesize_moatown_overview(all_articles, api_key=api_key) if need_overview else prev_overview

    ai_count = sum(1 for a in all_articles if a.get("ai_mode") == "gemini")
    updated = {
        "schema_rev": MOATOWN_CAFE_REV,
        "cafe_id": CAFE_ID,
        "cafe_url": CAFE_HOME_URL,
        "updated_at_kst": _now_kst_str(),
        "ai_enabled": bool(api_key) or ai_count > 0,
        "latest_summary": latest_summary,
        "articles": all_articles,
    }
    _atomic_write_json(path, updated)

    if ntfy_topic.strip():
        if notify_new and truly_new:
            send_moatown_ntfy_alert(ntfy_topic, sorted(truly_new, key=lambda x: x["article_id"], reverse=True))
            print(f"  [NTFY] sent alert for {len(truly_new)} new article(s).", flush=True)
        elif force_notify:
            sample = truly_new or all_articles[:2]
            send_moatown_ntfy_alert(ntfy_topic, sample, is_test=(not truly_new))
            print(f"  [NTFY] force-sent alert ({len(sample)} article(s)).", flush=True)

    return updated, truly_new


def summarize_single_cafe_article_live(article_id: int, api_key: str, path: str = DATA_FILE) -> dict[str, Any]:
    api_key = (api_key or "").strip()
    if not api_key:
        raise ValueError("Gemini API Key가 필요합니다.")
    store = load_cafe_news(path)
    articles = list(store.get("articles") or [])
    idx = next((i for i, a in enumerate(articles) if int(a.get("article_id") or 0) == int(article_id)), -1)
    if idx < 0:
        raise ValueError("해당 게시글을 찾을 수 없습니다.")
    processed, _ = _process_single_article(articles[idx], api_key=api_key, allow_ai=True)
    articles[idx] = processed
    store["articles"] = articles
    store["latest_summary"] = synthesize_moatown_overview(articles, api_key=api_key)
    store["ai_enabled"] = True
    store["updated_at_kst"] = _now_kst_str()
    _atomic_write_json(path, store)
    return store


# ------------------------------------------------------------ Streamlit UI
def _esc(val: Any) -> str:
    return html.escape(str(val if val is not None else ""))


def _imp_style(importance: str) -> tuple[str, str]:
    if importance == "핵심":
        return "#b91c1c", "rgba(185,28,28,0.11)"
    if importance == "주요":
        return "#b45309", "rgba(180,83,9,0.12)"
    return "#57534e", "rgba(87,83,78,0.10)"


def _render_overview_html(summary: dict[str, Any]) -> str:
    if not summary:
        return ""
    is_ai = summary.get("ai_mode") == "gemini"
    badge = (
        '<span style="font-size:0.72rem;font-weight:700;color:#b08338;background:rgba(176,131,56,0.14);padding:3px 9px;border-radius:999px;">✨ Gemini 종합 분석</span>'
        if is_ai
        else '<span style="font-size:0.72rem;font-weight:700;color:#57534e;background:rgba(28,25,23,0.08);padding:3px 9px;border-radius:999px;">📄 카페 통합 요약</span>'
    )
    paras = "".join(
        f'<p style="margin:0 0 8px 0;line-height:1.66;color:#292524;font-size:0.91rem;">{_esc(p.strip())}</p>'
        for p in str(summary.get("overview") or "").split("\n")
        if p.strip()
    )
    milestones_html = ""
    if summary.get("recent_milestones"):
        items = "".join(
            f'<li style="margin-bottom:5px;line-height:1.58;color:#292524;font-size:0.88rem;">{_esc(x)}</li>'
            for x in summary["recent_milestones"]
        )
        milestones_html = (
            '<div style="margin-top:12px;">'
            '<div style="font-size:0.82rem;font-weight:800;color:#1c1917;margin-bottom:5px;">📌 최근 핵심 경과</div>'
            f'<ul style="margin:0;padding-left:18px;">{items}</ul></div>'
        )
    upcoming_html = ""
    if summary.get("upcoming_dates"):
        items = "".join(
            f'<li style="margin-bottom:4px;line-height:1.56;color:#1e3a8a;font-size:0.86rem;">{_esc(x)}</li>'
            for x in summary["upcoming_dates"]
        )
        upcoming_html = (
            '<div style="margin-top:12px;background:rgba(30,64,175,0.06);border:1px solid rgba(30,64,175,0.16);border-radius:12px;padding:10px 14px;">'
            '<div style="font-size:0.81rem;font-weight:800;color:#1e40af;margin-bottom:4px;">📅 다가오는 주요 일정</div>'
            f'<ul style="margin:0;padding-left:18px;">{items}</ul></div>'
        )
    return (
        '<div style="background:#faf9f6;border:1px solid rgba(28,25,23,0.11);border-left:5px solid #b08338;'
        'border-radius:16px;padding:18px 20px;margin:8px 0 14px 0;box-shadow:0 4px 18px rgba(28,25,23,0.05);">'
        '<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px;margin-bottom:8px;">'
        f'<div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">{badge}'
        f'<span style="font-size:0.74rem;color:#78716c;font-weight:600;">최신 기준일: {_esc(summary.get("updated_basis_date", ""))}</span></div>'
        '</div>'
        f'<div style="font-size:1.08rem;font-weight:800;color:#1c1917;margin-bottom:8px;line-height:1.38;">{_esc(summary.get("title", ""))}</div>'
        f'{paras}{milestones_html}{upcoming_html}'
        '</div>'
    )


def _render_article_body_html(art: dict[str, Any]) -> str:
    mode = art.get("ai_mode", "fallback")
    imp = str(art.get("importance") or "참고")
    imp_color, imp_bg = _imp_style(imp)

    if mode == "gemini":
        mode_badge = '<span style="font-size:0.71rem;font-weight:700;color:#b08338;background:rgba(176,131,56,0.14);padding:2px 8px;border-radius:999px;">✨ Gemini 심층요약</span>'
    elif mode == "member_only":
        mode_badge = '<span style="font-size:0.71rem;font-weight:700;color:#6b7280;background:rgba(107,114,128,0.12);padding:2px 8px;border-radius:999px;">🔒 멤버 전용</span>'
    else:
        mode_badge = '<span style="font-size:0.71rem;font-weight:700;color:#57534e;background:rgba(28,25,23,0.08);padding:2px 8px;border-radius:999px;">📄 본문 발췌</span>'

    extra_tags = []
    if art.get("pdf_attaches"):
        extra_tags.append(f"PDF {len(art['pdf_attaches'])}")
    if art.get("image_count"):
        extra_tags.append(f"이미지 {art['image_count']}장")
    meta_right = f"{_esc(art.get('write_date', ''))} {_esc(art.get('write_time', ''))}".strip()
    if extra_tags:
        meta_right += " · " + " · ".join(_esc(x) for x in extra_tags)

    figs_html = ""
    if art.get("key_figures"):
        pills = "".join(
            f'<span style="display:inline-block;font-size:0.75rem;font-weight:700;color:#1c1917;'
            f'background:#f2efe9;border:1px solid rgba(28,25,23,0.1);border-radius:8px;padding:3px 8px;margin:0 4px 5px 0;">{_esc(f)}</span>'
            for f in art["key_figures"]
        )
        figs_html = f'<div style="margin:8px 0 6px 0;">{pills}</div>'

    secs_html = ""
    for sec in art.get("detailed_sections") or []:
        bullets = "".join(
            f'<li style="margin-bottom:5px;line-height:1.62;color:#292524;font-size:0.89rem;">{_esc(b)}</li>'
            for b in (sec.get("bullets") or [])
        )
        secs_html += (
            '<div style="margin-top:11px;">'
            f'<div style="font-size:0.84rem;font-weight:800;color:#1c1917;margin-bottom:5px;border-bottom:1px solid rgba(28,25,23,0.07);padding-bottom:3px;">{_esc(sec.get("heading", ""))}</div>'
            f'<ul style="margin:0;padding-left:18px;">{bullets}</ul></div>'
        )

    cp_html = ""
    if art.get("owner_checkpoints"):
        items = "".join(
            f'<li style="margin-bottom:4px;line-height:1.58;color:#14532d;font-size:0.87rem;">{_esc(x)}</li>'
            for x in art["owner_checkpoints"]
        )
        cp_html = (
            '<div style="margin-top:12px;background:rgba(21,128,61,0.06);border:1px solid rgba(21,128,61,0.18);border-radius:11px;padding:10px 13px;">'
            '<div style="font-size:0.8rem;font-weight:800;color:#15803d;margin-bottom:4px;">🎯 조합원 · 라이프 소유주 체크포인트</div>'
            f'<ul style="margin:0;padding-left:18px;">{items}</ul></div>'
        )

    sched_html = ""
    if art.get("action_schedule"):
        items = "".join(
            f'<li style="margin-bottom:4px;line-height:1.56;color:#1e3a8a;font-size:0.86rem;">{_esc(x)}</li>'
            for x in art["action_schedule"]
        )
        sched_html = (
            '<div style="margin-top:8px;background:rgba(30,64,175,0.06);border:1px solid rgba(30,64,175,0.16);border-radius:11px;padding:10px 13px;">'
            '<div style="font-size:0.8rem;font-weight:800;color:#1e40af;margin-bottom:4px;">📅 관련 일정 · 마감일</div>'
            f'<ul style="margin:0;padding-left:18px;">{items}</ul></div>'
        )

    err_html = ""
    if art.get("ai_error") and mode == "fallback":
        err_html = f'<div style="margin-top:6px;font-size:0.74rem;color:#9a3412;">참고: {_esc(art["ai_error"])}</div>'

    return (
        '<div style="padding:2px 2px 6px 2px;">'
        '<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px;margin-bottom:7px;">'
        '<div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">'
        f'<span style="font-size:0.71rem;font-weight:800;color:#faf9f6;background:#18181b;padding:2px 8px;border-radius:999px;">{_esc(art.get("menu_name", ""))}</span>'
        f'<span style="font-size:0.71rem;font-weight:800;color:{imp_color};background:{imp_bg};padding:2px 8px;border-radius:999px;">{_esc(imp)}</span>'
        f'{mode_badge}</div>'
        f'<span style="font-size:0.75rem;color:#78716c;font-weight:600;">{meta_right}</span>'
        '</div>'
        f'<div style="font-size:0.99rem;font-weight:800;color:#1c1917;line-height:1.4;margin-bottom:4px;">{_esc(art.get("headline", ""))}</div>'
        f'{figs_html}{secs_html}{cp_html}{sched_html}{err_html}'
        '</div>'
    )


def render_moatown_cafe_section(gemini_key: str = "") -> None:
    """Render the automated Naver Cafe briefing section inside the 🏗️ 모아타운 tab."""
    import streamlit as st

    effective_key = (gemini_key or "").strip()
    store = load_cafe_news()
    articles: list[dict[str, Any]] = list(store.get("articles") or [])
    summary = store.get("latest_summary") or {}
    updated_at = store.get("updated_at_kst") or "아직 수집 기록 없음"
    ai_cnt = sum(1 for a in articles if a.get("ai_mode") == "gemini")

    st.markdown(
        '<div class="section-title" style="margin-top:8px;">☕ 둔촌2구역 공식 카페 최신 자료 자동 브리핑 (PDF·공문서 AI 분석 · ntfy 알림)</div>',
        unsafe_allow_html=True,
    )
    h1, h2, h3 = st.columns([3.0, 1.0, 1.2], vertical_alignment="center")
    with h1:
        st.caption(f"🕒 최근 동기화: {updated_at} · 저장 {len(articles)}건 (AI 심층 {ai_cnt}건) · 평일/주말 매일 09:10 · 14:10 · 19:10 자동 확인")
    with h2:
        st.link_button("☕ 카페 열기", CAFE_HOME_URL, width="stretch")
    with h3:
        if st.button("🔄 새 글 확인", type="primary", width="stretch", key="moa_cafe_refresh"):
            with st.spinner("카페 최신 게시글 및 첨부 PDF·공문 확인 중..."):
                try:
                    update_cafe_news(
                        max_articles=12,
                        api_key=effective_key,
                        max_ai_calls=5,
                        notify_new=False,
                    )
                    st.rerun()
                except Exception as exc:
                    st.error(f"카페 조회 실패: {exc}")

    if summary:
        st.markdown(_render_overview_html(summary), unsafe_allow_html=True)

    fc1, fc2, fc3 = st.columns([1.2, 1.2, 1.8])
    with fc1:
        sel_type = st.selectbox("문서 유형", ["전체"] + list(ALLOWED_DOC_TYPES), index=0, key="moa_cafe_type")
    with fc2:
        sel_vis = st.selectbox("공개 여부", ["전체", "공개·요약본", "멤버전용"], index=0, key="moa_cafe_vis")
    with fc3:
        q = st.text_input("카페 자료 검색", placeholder="예: 대의원, 자금차입, 강동구청, 대우", key="moa_cafe_q")

    filtered: list[dict[str, Any]] = []
    q_low = (q or "").strip().lower()
    for a in articles:
        if sel_type != "전체" and a.get("doc_type") != sel_type:
            continue
        if sel_vis == "공개·요약본" and a.get("ai_mode") == "member_only":
            continue
        if sel_vis == "멤버전용" and a.get("ai_mode") != "member_only":
            continue
        if q_low:
            hay = " ".join([
                a.get("subject", ""),
                a.get("headline", ""),
                a.get("menu_name", ""),
                " ".join(a.get("key_figures") or []),
                " ".join(b for s in (a.get("detailed_sections") or []) for b in (s.get("bullets") or [])),
            ]).lower()
            if q_low not in hay:
                continue
        filtered.append(a)

    if not filtered:
        st.info("조건에 맞는 카페 게시글이 없습니다.")
        return

    for idx, art in enumerate(filtered):
        aid = art.get("article_id", idx)
        mode = art.get("ai_mode", "fallback")
        tag = "✨AI" if mode == "gemini" else ("🔒멤버" if mode == "member_only" else "📄발췌")
        label = f"[{art.get('write_date', '')}] ({art.get('menu_name', '')}) {art.get('subject', '')} · {tag}"
        with st.expander(label, expanded=(idx < 2 and mode != "member_only")):
            st.markdown(_render_article_body_html(art), unsafe_allow_html=True)
            bc1, bc2, bc3, _ = st.columns([1.2, 1.3, 1.6, 1.9])
            with bc1:
                if art.get("cafe_url"):
                    st.link_button("☕ 카페 원문", art["cafe_url"], width="stretch")
            with bc2:
                pdfs = art.get("pdf_attaches") or []
                if pdfs and pdfs[0].get("url"):
                    st.link_button("📄 첨부 PDF", pdfs[0]["url"], width="stretch")
            with bc3:
                if mode == "fallback" and effective_key:
                    if st.button("✨ AI 심층 요약", key=f"moa_cafe_ai_{aid}", width="stretch"):
                        with st.spinner("Gemini가 PDF·공문 이미지를 분석 중..."):
                            try:
                                summarize_single_cafe_article_live(aid, effective_key)
                                st.rerun()
                            except Exception as exc:
                                st.error(f"AI 요약 실패: {exc}")


# ------------------------------------------------------------ CLI Runner
def main() -> None:
    parser = argparse.ArgumentParser(description="Monitor Dunchon Moatown 2 Naver Cafe and summarize new posts.")
    parser.add_argument("--max-articles", type=int, default=15)
    parser.add_argument("--max-ai-calls", type=int, default=8)
    parser.add_argument("--no-notify", action="store_true")
    parser.add_argument("--force-notify", action="store_true")
    args = parser.parse_args()

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    ntfy_topic = os.environ.get("NTFY_TOPIC", "").strip()
    print(
        f"[moatown_cafe] start max_articles={args.max_articles} max_ai_calls={args.max_ai_calls} "
        f"gemini={'ON' if api_key else 'OFF'} ntfy={'ON' if ntfy_topic else 'OFF'} notify={not args.no_notify}",
        flush=True,
    )
    updated, new_items = update_cafe_news(
        max_articles=args.max_articles,
        api_key=api_key,
        max_ai_calls=args.max_ai_calls,
        ntfy_topic=ntfy_topic,
        notify_new=(not args.no_notify),
        force_notify=args.force_notify,
    )
    arts = updated.get("articles") or []
    ai_cnt = sum(1 for a in arts if a.get("ai_mode") == "gemini")
    mem_cnt = sum(1 for a in arts if a.get("ai_mode") == "member_only")
    print(
        f"[moatown_cafe] done total={len(arts)} ai={ai_cnt} member_only={mem_cnt} "
        f"new={len(new_items)} updated={updated.get('updated_at_kst')}",
        flush=True,
    )


if __name__ == "__main__":
    main()
