"""Standalone Strong-Buy Alert Scanner & iPhone ntfy Push Sender.

Monitors three Strong-Buy / Strategy triggers automatically on GitHub Actions:
  1) Market-Wide Buy Recommendation Index >= 85/100 (urgent strong buy)
  2) Buy index at 70/100: time to pick individual stocks (the weekly QQQM/QLD 8:2 auto-buy never changes), plus a note when it drops back
  3) Curated Monopoly 30 stocks triggering '🟢 강력 매수 관심' (10-year monopoly score >= 80, buy points >= 55, price at or below fair value)

Sends a native iPhone push notification via ntfy.sh ONLY when:
  - A regime transition or Strong-Buy signal is newly detected (plus 7-day reminder while active), OR
  - --force is passed for manual test execution.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import sys

import requests

from agent_analyzer import compute_market_buy_index
from daily_report import collect_market_snapshot
from indicators import MODEL_FREEZE_ID
from monopoly_screener import MONOPOLY_UNIVERSE, analyze_single_stock

MARKET_STRONG_BUY_THRESHOLD = 85
STOCK_PICK_THRESHOLD = 70  # individual-stock alert; saved state and widget keep the older key name "leverage_active"
EXTREME_FEAR_THRESHOLD = 25.0
STATE_FILE = Path(".alert_state/last_alert.json")
WIDGET_FILE = Path(__file__).resolve().parent / "widget_signal.json"
SIGNAL_LOG_FILE = Path(__file__).resolve().parent / "signal_history.csv"
DEFAULT_DASHBOARD_URL = "https://stock-agent-seokhwan.streamlit.app/"


def _today_kst() -> str:
    return datetime.now(timezone(timedelta(hours=9))).strftime("%Y-%m-%d")


def _now_kst_str() -> str:
    return datetime.now(timezone(timedelta(hours=9))).strftime("%m/%d %H:%M KST")


def load_alert_state() -> dict:
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def save_alert_state(state: dict) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def scan_strong_buy_stocks() -> list[dict]:
    """Scan all 30 wide-moat monopoly stocks and return those with 'strong_buy' signal."""
    results = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        futs = {pool.submit(analyze_single_stock, sym): sym for sym in MONOPOLY_UNIVERSE}
        for fut in as_completed(futs, timeout=90):
            try:
                res = fut.result(timeout=25)
                if res.get("signal_code") == "strong_buy":
                    results.append(res)
            except Exception:
                continue
    results.sort(key=lambda x: (-x["moat_score"], -x["buy_points"]))
    return results


def build_widget_payload(
    snapshot: dict,
    buy_idx: dict,
    strong_stocks: list[dict],
    dashboard_url: str = "",
) -> dict:
    """Build compact JSON payload consumed by the iPhone Scriptable iOS widget."""
    nq = snapshot["nasdaq"]
    sp = snapshot["sp500"]
    fg = snapshot["fear_greed"]
    now_kst = datetime.now(timezone(timedelta(hours=9)))

    existing_url = ""
    if not dashboard_url and WIDGET_FILE.exists():
        try:
            existing_url = str(json.loads(WIDGET_FILE.read_text(encoding="utf-8")).get("dashboard_url", "")).strip()
        except Exception:
            existing_url = ""

    items = buy_idx.get("items") or []
    rev_item = items[-1] if items else {"value": "N/A", "pts": 0}
    short_names = ["공탐", "RSI·MFI", "VIX·3M", "낙폭·200", "반전확인"]
    compact_items = [
        {
            "label": short_names[i] if i < len(short_names) else it["label"],
            "val": it["value"],
            "pts": int(it["pts"]),
            "max": int(it.get("max_pts", 20)),
            "met": bool(it["met"]),
        }
        for i, it in enumerate(items)
    ]

    top_stocks = [
        {
            "sym": s["symbol"],
            "name": s["name_kr"],
            "price": round(float(s["price"]), 2),
            "chg_pct": round(float(s.get("chg_pct", 0.0)), 2),
            "dd_pct": round(float(s["dd_pct"]), 1),
            "upside_pct": round(float(s["dcf_upside_pct"]), 1) if s.get("dcf_upside_pct") is not None else None,
            "moat": int(s["moat_score"]),
        }
        for s in strong_stocks[:8]
    ]

    return {
        "updated_kst": now_kst.strftime("%m/%d %H:%M KST"),
        "updated_iso": now_kst.isoformat(timespec="seconds"),
        "m1": {
            "model_id": buy_idx.get("model_id", MODEL_FREEZE_ID),
            "score": int(buy_idx["score"]),
            "grade": buy_idx["grade"],
            "en_grade": buy_idx["en_grade"],
            "color": buy_idx["color"],
            "multiplier": buy_idx.get("multiplier", 1.0),
            "multiplier_short": buy_idx.get("multiplier_short", "1.0x"),
            "met_count": int(buy_idx["met_count"]),
            "total_pillars": len(items),
            "market_strong": bool(buy_idx["score"] >= MARKET_STRONG_BUY_THRESHOLD),
            "leverage_active": bool(buy_idx["score"] >= STOCK_PICK_THRESHOLD),
            "reversal_label": str(rev_item["value"]),
            "reversal_pts": int(rev_item["pts"]),
            "items": compact_items,
        },
        "market": {
            "fear_greed": round(float(fg["score"]), 1),
            "fear_greed_label": fg["kr_label"],
            "extreme_fear": bool(
                float(fg["score"]) <= EXTREME_FEAR_THRESHOLD
                or "extreme fear" in str(fg.get("rating", "")).lower()
            ),
            "nasdaq_price": round(float(nq["price"]), 2),
            "nasdaq_chg_pct": round(float(nq.get("change_pct", 0.0)), 2),
            "nasdaq_dd_pct": round(float(nq["dd_ath_pct"]), 1),
            "nasdaq_rsi": round(float(nq["rsi"]), 1) if nq.get("rsi") is not None else None,
            "nasdaq_mfi": round(float(nq["mfi"]), 1) if nq.get("mfi") is not None else None,
            "nasdaq_disp200_pct": round(float(nq.get("disp_ma200_pct", 0.0)), 1),
            "sp500_price": round(float(sp["price"]), 2),
            "sp500_dd_pct": round(float(sp["dd_ath_pct"]), 1),
        },
        "strong_buy_count": len(strong_stocks),
        "strong_buy_top": top_stocks,
        "dashboard_url": dashboard_url.strip() or existing_url or DEFAULT_DASHBOARD_URL,
    }


def save_widget_payload(payload: dict) -> None:
    WIDGET_FILE.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


SIGNAL_LOG_COLS = [
    "us_date",
    "logged_kst",
    "model_id",
    "score",
    "grade",
    "multiplier",
    "fg",
    "rsi",
    "mfi",
    "vix",
    "vix_ratio",
    "dd_pct",
    "disp200_pct",
    "rev_pts",
    "rev_label",
    "nq_close",
    "sp_close",
]


def append_signal_history(snapshot: dict, buy_idx: dict) -> int:
    """Append or update today's US trading-date row in signal_history.csv for prospective OOS tracking."""
    nq = snapshot["nasdaq"]
    sp = snapshot["sp500"]
    fg = snapshot["fear_greed"]
    rev = snapshot.get("reversal") or {}
    vix_val = rev.get("vix_price") if rev.get("vix_price") is not None else (snapshot.get("vix") or {}).get("price")
    vix_ratio = rev.get("vix_ratio")
    last_dt = nq.get("last_date")
    us_date = last_dt.strftime("%Y-%m-%d") if hasattr(last_dt, "strftime") else _today_kst()
    rev_item = buy_idx["items"][-1] if buy_idx.get("items") else {"value": "반전 대기", "pts": 0}

    new_row = {
        "us_date": us_date,
        "logged_kst": datetime.now(timezone(timedelta(hours=9))).isoformat(timespec="seconds"),
        "model_id": buy_idx.get("model_id", MODEL_FREEZE_ID),
        "score": int(buy_idx["score"]),
        "grade": buy_idx["en_grade"],
        "multiplier": buy_idx.get("multiplier_short", "1.0x"),
        "fg": f"{float(fg['score']):.2f}",
        "rsi": f"{float(nq['rsi']):.2f}" if nq.get("rsi") is not None else "",
        "mfi": f"{float(nq['mfi']):.2f}" if nq.get("mfi") is not None else "",
        "vix": f"{float(vix_val):.2f}" if vix_val is not None else "",
        "vix_ratio": f"{float(vix_ratio):.4f}" if vix_ratio is not None else "",
        "dd_pct": f"{float(nq['dd_ath_pct']):.2f}",
        "disp200_pct": f"{float(nq.get('disp_ma200_pct', 0.0)):.2f}",
        "rev_pts": int(rev_item["pts"]),
        "rev_label": str(rev_item["value"]),
        "nq_close": f"{float(nq['price']):.2f}",
        "sp_close": f"{float(sp['price']):.2f}",
    }

    rows: list[dict] = []
    if SIGNAL_LOG_FILE.exists():
        try:
            with SIGNAL_LOG_FILE.open("r", encoding="utf-8", newline="") as f:
                rows = list(csv.DictReader(f))
        except Exception:
            rows = []

    updated = False
    for i, r in enumerate(rows):
        if r.get("us_date") == us_date:
            rows[i] = new_row
            updated = True
            break
    if not updated:
        rows.append(new_row)
    rows.sort(key=lambda r: r.get("us_date", ""))

    with SIGNAL_LOG_FILE.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=SIGNAL_LOG_COLS)
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def send_ntfy_push(
    topic: str,
    title: str,
    message: str,
    priority: int = 4,
    tags: list[str] | None = None,
    click_url: str = "",
) -> None:
    payload: dict = {
        "topic": topic.strip(),
        "title": title,
        "message": message,
        "priority": priority,
        "tags": tags or ["rotating_light", "chart_with_upwards_trend"],
    }
    if click_url.strip():
        payload["click"] = click_url.strip()

    resp = requests.post("https://ntfy.sh", json=payload, timeout=15)
    resp.raise_for_status()


def build_alert_payload(
    snapshot: dict,
    buy_idx: dict,
    strong_stocks: list[dict],
    new_tickers: list[str],
    market_triggered: bool,
    extreme_fear_triggered: bool,
    pick_active: bool = False,
    pick_off: bool = False,
) -> tuple[str, str, int, list[str]]:
    nq = snapshot["nasdaq"]
    fg = snapshot["fear_greed"]
    score = buy_idx["score"]
    fg_val = float(fg["score"])
    now_s = _now_kst_str()

    if market_triggered and extreme_fear_triggered:
        title = f"🚨 [긴급] 극단적 공포({fg_val:.1f}) + 매수지수 {score}점!"
        priority = 5
        tags = ["rotating_light", "scream", "chart_with_upwards_trend"]
    elif market_triggered and strong_stocks:
        title = f"🚨 [긴급] 미국증시 매수지수 {score}점 + 강력매수 {len(strong_stocks)}종목!"
        priority = 5
        tags = ["rotating_light", "green_circle", "chart_with_upwards_trend"]
    elif market_triggered:
        title = f"🚨 [긴급] 미국증시 강력 매수 구간 진입 ({score}/100점)!"
        priority = 5
        tags = ["rotating_light", "chart_with_upwards_trend"]
    elif pick_active and extreme_fear_triggered:
        title = f"🛒 [개별 주식 담을 때] 매수지수 {score}점 + 극단적 공포({fg_val:.1f})!"
        priority = 5
        tags = ["shopping_cart", "scream", "chart_with_upwards_trend"]
    elif pick_active:
        title = f"🛒 [개별 주식 담을 때] 매수지수 {score}점 (70점 이상)"
        priority = 5
        tags = ["shopping_cart", "chart_with_upwards_trend"]
    elif pick_off:
        title = f"⚪ [개별 주식 신호 끝] 매수지수 {score}점 (70점 아래로 내려옴)"
        priority = 3
        tags = ["white_circle"]
    elif extreme_fear_triggered and strong_stocks:
        title = f"😱 [Extreme Fear {fg_val:.1f}] 극단적 공포 + 강력매수 {len(strong_stocks)}종목!"
        priority = 5
        tags = ["scream", "green_circle", "chart_with_upwards_trend"]
    elif extreme_fear_triggered:
        title = f"😱 [Extreme Fear] 공포·탐욕 지수 {fg_val:.1f} (극단적 공포 진입)!"
        priority = 5
        tags = ["scream", "chart_with_upwards_trend"]
    else:
        top_syms = ", ".join([s["symbol"] for s in strong_stocks[:3]])
        extra = f" 외 {len(strong_stocks) - 3}" if len(strong_stocks) > 3 else ""
        title = f"🟢 [강력 매수] 독점주 {len(strong_stocks)}종목 ({top_syms}{extra})"
        priority = 4
        tags = ["green_circle", "chart_with_upwards_trend"]

    if pick_active:
        strategy_line = "🛒 지금은 여윳돈으로 개별 주식 담을 때 · QQQM·QLD 8:2 자동매수는 그대로"
    elif pick_off:
        strategy_line = "⚪ 개별 주식 담기 신호 끝 · QQQM·QLD 8:2 자동매수는 그대로"
    else:
        strategy_line = "⚖️ 내 전략: QQQM·QLD 8:2 자동매수 그대로 (70점 이상이면 개별 주식 알림)"

    fg_badge = "😱 극단적 공포 (Extreme Fear)" if extreme_fear_triggered else fg["kr_label"]
    rev_item = buy_idx["items"][-1] if buy_idx.get("items") else {"value": "N/A", "pts": 0}
    disp200 = nq.get("disp_ma200_pct", 0.0)
    lines = [
        f"⏱ {now_s}",
        f"📊 미국증시 매수지수 v3: {score}/100점 ({buy_idx['grade']} · {buy_idx.get('multiplier_short', '정기 1배 유지')})",
        strategy_line,
        f"• 공탐지수: {fg_val:.1f} ({fg_badge}) · 전일 {fg.get('previous_close', fg_val):.1f}",
        f"• 나스닥 RSI {nq['rsi']:.1f} · MFI {nq['mfi']:.1f} · 낙폭 {nq['dd_ath_pct']:.1f}% · 200선 {disp200:+.1f}%",
        f"• 월가 반전확인: {rev_item['value']} ({rev_item['pts']}/20점)",
    ]

    if strong_stocks:
        lines.append("")
        if new_tickers and len(new_tickers) < len(strong_stocks):
            lines.append(f"🆕 신규 진입: {', '.join(new_tickers)}")
        lines.append(f"👑 강력 매수 독점주 ({len(strong_stocks)}종목):")
        for s in strong_stocks[:8]:
            fwd_pe = f"PER {s['forward_pe']:.1f}x" if s.get("forward_pe") else ""
            rdcf = f"요구 {s['reverse_dcf_g']:+.0f}%" if s.get("reverse_dcf_g") is not None else ""
            fair = f"적정 ${s['dcf_fair_price']:,.0f}" if s.get("dcf_fair_price") else ""
            meta = " · ".join([p for p in [fwd_pe, rdcf, fair] if p])
            star = "🆕 " if s["symbol"] in new_tickers else "• "
            name_lbl = s["name_kr"] if s["symbol"] in s["name_kr"] else f"{s['name_kr']}({s['symbol']})"
            lines.append(
                f"{star}{name_lbl} ${s['price']:,.1f} ({s['dd_pct']:.1f}%) | {meta}"
            )
            if s.get("warnings"):
                lines.append(f"   ⚠️ {' · '.join(w['short'] for w in s['warnings'])} → 사기 전에 이유 확인")
        if len(strong_stocks) > 8:
            lines.append(f"  … 외 {len(strong_stocks) - 8}종목 더 있음")
    elif pick_active:
        lines += ["", "👑 지금 '강력 매수' 조건에 든 독점주는 없어요. 앱의 주식발굴 탭에서 후보를 확인하세요."]

    return title, "\n".join(lines), priority, tags


def main() -> int:
    parser = argparse.ArgumentParser(description="Strong-Buy Alert Scanner -> iPhone ntfy push")
    parser.add_argument("--dry-run", action="store_true", help="Print alert message without sending push")
    parser.add_argument("--force", action="store_true", help="Force send notification even if already alerted today")
    parser.add_argument("--widget-only", action="store_true", help="Update widget_signal.json without sending push")
    parser.add_argument("--sample-70", action="store_true", help="Send a sample 74pt individual-stock alert without touching state or logs")
    args = parser.parse_args()

    dashboard_url = os.environ.get("DASHBOARD_URL", "").strip() or DEFAULT_DASHBOARD_URL

    if args.sample_70:
        sample_snap = {
            "nasdaq": {"rsi": 31.8, "mfi": 24.5, "dd_ath_pct": -15.4, "disp_ma200_pct": -6.2},
            "fear_greed": {"score": 26.4, "kr_label": "공포", "previous_close": 31.2},
        }
        sample_idx = {
            "score": 74,
            "grade": "적극 분할매수",
            "multiplier_short": "2배 구간",
            "items": [{"value": "VIX 피크아웃", "pts": 15}],
        }
        title, message, priority, tags = build_alert_payload(
            snapshot=sample_snap,
            buy_idx=sample_idx,
            strong_stocks=[],
            new_tickers=[],
            market_triggered=False,
            extreme_fear_triggered=False,
            pick_active=True,
            pick_off=False,
        )
        title = f"[샘플] {title}"
        message += (
            "\n\n※ 실제 매수지수가 아닌 미리보기 샘플입니다. (상태/기록 미변경)"
            "\n※ 실제 알림에는 그때 '강력 매수' 조건에 든 종목 목록이 함께 옵니다."
            "\n※ 70점 아래로 내려오면: ⚪ [개별 주식 신호 끝] 매수지수 66점 (70점 아래로 내려옴)"
        )
        print("\n--- SAMPLE 70+ ALERT PREVIEW ---")
        print(title)
        print(message)
        print("--------------------------------\n")
        if args.dry_run:
            print("[DRY RUN] Sample push skipped.")
            return 0
        topic = os.environ.get("NTFY_TOPIC", "").strip()
        if not topic:
            print("ERROR: NTFY_TOPIC environment variable is not set.", file=sys.stderr)
            return 1
        send_ntfy_push(
            topic=topic,
            title=title,
            message=message,
            priority=priority,
            tags=tags,
            click_url=dashboard_url,
        )
        print(f"Push notification sent successfully to ntfy topic '{topic[:6]}***'! (sample-70)")
        return 0

    print("1/2) Collecting live US market indicators...")
    snapshot, _ = collect_market_snapshot()
    buy_idx = compute_market_buy_index(snapshot)
    fg = snapshot["fear_greed"]
    market_strong = buy_idx["score"] >= MARKET_STRONG_BUY_THRESHOLD
    pick_active = buy_idx["score"] >= STOCK_PICK_THRESHOLD
    fg_is_fallback = bool(fg.get("is_fallback", False))
    extreme_fear = (not fg_is_fallback) and (
        float(fg["score"]) <= EXTREME_FEAR_THRESHOLD
        or "extreme fear" in str(fg.get("rating", "")).lower()
    )
    print(
        f"     Market Buy Index: {buy_idx['score']}/100 ({buy_idx['grade']}) | "
        f"strong={market_strong} | stock_pick_70={pick_active} | F&G={fg['score']:.1f} ({fg['rating']}) extreme_fear={extreme_fear}"
    )

    print("2/2) Scanning 30 Wide-Moat Monopoly stocks...")
    strong_stocks = scan_strong_buy_stocks()
    strong_syms = [s["symbol"] for s in strong_stocks]
    print(f"     Strong Buy stocks ({len(strong_syms)}): {strong_syms}")

    widget_payload = build_widget_payload(snapshot, buy_idx, strong_stocks, dashboard_url=dashboard_url)
    save_widget_payload(widget_payload)
    n_logged = append_signal_history(snapshot, buy_idx)
    print(f"     Updated {WIDGET_FILE} & {SIGNAL_LOG_FILE} ({n_logged} days logged, M2={buy_idx['score']}, StrongBuy={len(strong_stocks)})")

    if args.widget_only:
        print("[WIDGET ONLY] Push skipped.")
        return 0

    today = _today_kst()
    prev = load_alert_state()

    def _days_since(date_str: str | None) -> int:
        if not date_str:
            return 999
        try:
            d0 = datetime.strptime(date_str, "%Y-%m-%d").date()
            d1 = datetime.strptime(today, "%Y-%m-%d").date()
            return (d1 - d0).days
        except Exception:
            return 999

    prev_market_active = bool(prev.get("market_active", False))
    prev_pick_active = bool(prev.get("leverage_active", False))
    prev_ef_active = bool(prev.get("ef_active", False))
    prev_active_syms = set(prev.get("active_tickers", prev.get("alerted_tickers", [])))

    # Fire on fresh regime entry (False -> True) OR once per 7 days while regime persists (prevents daily spam)
    new_market_trigger = market_strong and ((not prev_market_active) or _days_since(prev.get("last_market_alert_date")) >= 7)
    new_pick_on = pick_active and ((not prev_pick_active) or _days_since(prev.get("last_leverage_alert_date")) >= 7)
    new_pick_off = (not pick_active) and prev_pick_active
    new_ef_trigger = extreme_fear and ((not prev_ef_active) or _days_since(prev.get("last_ef_alert_date")) >= 7)
    new_tickers = [sym for sym in strong_syms if sym not in prev_active_syms]

    should_notify = args.force or new_market_trigger or new_pick_on or new_pick_off or new_ef_trigger or bool(new_tickers)

    if not should_notify:
        # Still persist current active regime so future transitions are tracked accurately
        save_alert_state(
            {
                "date_kst": today,
                "market_active": market_strong,
                "leverage_active": pick_active,
                "ef_active": extreme_fear,
                "active_tickers": sorted(strong_syms),
                "last_market_alert_date": prev.get("last_market_alert_date") if market_strong else None,
                "last_leverage_alert_date": prev.get("last_leverage_alert_date") if pick_active else None,
                "last_ef_alert_date": prev.get("last_ef_alert_date") if extreme_fear else None,
                "last_sent_kst": prev.get("last_sent_kst", ""),
            }
        )
        print("No new Strong-Buy, 70pt stock-pick, or Extreme Fear transitions today. Exiting quietly (zero daily spam).")
        return 0

    if not market_strong and not pick_active and not new_pick_off and not extreme_fear and not strong_stocks:
        title = f"📊 [테스트] 매수지수 {buy_idx['score']}점 — 70점 개별 주식 알림 켜져 있음"
        message = (
            f"⏱ {_now_kst_str()}\n"
            f"• 공탐지수: {fg['score']:.1f} ({fg['kr_label']})\n"
            f"• 시장 매수지수: {buy_idx['score']}/100점 ({buy_idx['grade']})\n"
            f"• ⚖️ 내 전략: QQQM·QLD 8:2 매주 자동매수 (점수와 상관없이 그대로)\n"
            f"• 🛒 70점 이상이 되면 개별 주식 담을 때라고 알려드려요\n"
            f"• 독점주 30 중 강력 매수 종목: 0개"
        )
        priority = 3
        tags = ["white_check_mark"]
    else:
        title, message, priority, tags = build_alert_payload(
            snapshot=snapshot,
            buy_idx=buy_idx,
            strong_stocks=strong_stocks,
            new_tickers=new_tickers,
            market_triggered=market_strong,
            extreme_fear_triggered=extreme_fear,
            pick_active=pick_active,
            pick_off=new_pick_off,
        )

    print("\n--- ALERT PREVIEW ---")
    print(title)
    print(message)
    print("---------------------\n")

    if args.dry_run:
        print("[DRY RUN] Push skipped.")
        return 0

    topic = os.environ.get("NTFY_TOPIC", "").strip()
    if not topic:
        print("ERROR: NTFY_TOPIC environment variable is not set.", file=sys.stderr)
        return 1

    send_ntfy_push(
        topic=topic,
        title=title,
        message=message,
        priority=priority,
        tags=tags,
        click_url=dashboard_url,
    )
    print(f"Push notification sent successfully to ntfy topic '{topic[:6]}***'!")

    save_alert_state(
        {
            "date_kst": today,
            "market_active": market_strong,
            "leverage_active": pick_active,
            "ef_active": extreme_fear,
            "active_tickers": sorted(strong_syms),
            "last_market_alert_date": today if new_market_trigger else prev.get("last_market_alert_date"),
            "last_leverage_alert_date": today if new_pick_on else (prev.get("last_leverage_alert_date") if pick_active else None),
            "last_ef_alert_date": today if new_ef_trigger else prev.get("last_ef_alert_date"),
            "last_sent_kst": _now_kst_str(),
        }
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
