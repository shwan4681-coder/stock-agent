"""Standalone Strong-Buy Alert Scanner & iPhone ntfy Push Sender.

Monitors two Strong-Buy triggers automatically on GitHub Actions:
  1) Market-Wide Buy Recommendation Index >= 75/100 (Fear & Greed <= 10, NASDAQ RSI <= 30, MFI <= 20, DD <= -20%)
  2) Curated Wide-Moat Monopoly 30 stocks triggering '🟢 강력 매수 관심' (Moat >= 80 & Buy Points >= 55)

Sends a native iPhone push notification via ntfy.sh ONLY when:
  - A Strong-Buy signal is newly detected today (or a new stock enters Strong Buy during US market hours), OR
  - --force is passed for manual test execution.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import sys

import requests

from agent_analyzer import compute_market_buy_index
from daily_report import collect_market_snapshot
from monopoly_screener import MONOPOLY_UNIVERSE, analyze_single_stock

MARKET_STRONG_BUY_THRESHOLD = 85
EXTREME_FEAR_THRESHOLD = 25.0
STATE_FILE = Path(".alert_state/last_alert.json")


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

    fg_badge = "😱 극단적 공포 (Extreme Fear)" if extreme_fear_triggered else fg["kr_label"]
    rev_item = buy_idx["items"][-1] if buy_idx.get("items") else {"value": "N/A", "pts": 0}
    disp200 = nq.get("disp_ma200_pct", 0.0)
    lines = [
        f"⏱ {now_s}",
        f"📊 M1 매수지수: {score}/100점 ({buy_idx['grade']})",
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
        if len(strong_stocks) > 8:
            lines.append(f"  … 외 {len(strong_stocks) - 8}종목 더 있음")

    return title, "\n".join(lines), priority, tags


def main() -> int:
    parser = argparse.ArgumentParser(description="Strong-Buy Alert Scanner -> iPhone ntfy push")
    parser.add_argument("--dry-run", action="store_true", help="Print alert message without sending push")
    parser.add_argument("--force", action="store_true", help="Force send notification even if already alerted today")
    args = parser.parse_args()

    print("1/2) Collecting live US market indicators...")
    snapshot, _ = collect_market_snapshot()
    buy_idx = compute_market_buy_index(snapshot)
    fg = snapshot["fear_greed"]
    market_strong = buy_idx["score"] >= MARKET_STRONG_BUY_THRESHOLD
    extreme_fear = (
        float(fg["score"]) <= EXTREME_FEAR_THRESHOLD
        or "extreme fear" in str(fg.get("rating", "")).lower()
    )
    print(
        f"     Market Buy Index: {buy_idx['score']}/100 ({buy_idx['grade']}) | "
        f"strong={market_strong} | F&G={fg['score']:.1f} ({fg['rating']}) extreme_fear={extreme_fear}"
    )

    print("2/2) Scanning 30 Wide-Moat Monopoly stocks...")
    strong_stocks = scan_strong_buy_stocks()
    strong_syms = [s["symbol"] for s in strong_stocks]
    print(f"     Strong Buy stocks ({len(strong_syms)}): {strong_syms}")

    today = _today_kst()
    prev = load_alert_state()
    same_day = prev.get("date_kst") == today
    prev_market_alerted = bool(prev.get("market_alerted")) if same_day else False
    prev_ef_alerted = bool(prev.get("extreme_fear_alerted")) if same_day else False
    prev_syms = set(prev.get("alerted_tickers", [])) if same_day else set()

    new_market_trigger = market_strong and not prev_market_alerted
    new_ef_trigger = extreme_fear and not prev_ef_alerted
    new_tickers = [sym for sym in strong_syms if sym not in prev_syms]

    should_notify = args.force or new_market_trigger or new_ef_trigger or bool(new_tickers)

    if not should_notify:
        print("No new Strong-Buy or Extreme Fear signals to alert today. Exiting quietly (zero spam).")
        return 0

    if not market_strong and not extreme_fear and not strong_stocks:
        title = f"📊 [테스트] 현재 강력 매수·극단적 공포 신호 없음 (시장 {buy_idx['score']}점)"
        message = (
            f"⏱ {_now_kst_str()}\n"
            f"• 공탐지수: {fg['score']:.1f} ({fg['kr_label']})\n"
            f"• 시장 매수지수: {buy_idx['score']}/100점 ({buy_idx['grade']})\n"
            f"• 독점주 30 중 강력 매수 종목: 0개\n"
            f"조건 충족 시 자동으로 푸시 알림이 발송됩니다."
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
        )

    print("\n--- ALERT PREVIEW ---")
    print(title)
    print(message)
    print("---------------------\n")

    if args.dry_run:
        print("[DRY RUN] Push skipped.")
        return 0

    topic = os.environ.get("NTFY_TOPIC", "").strip()
    dashboard_url = os.environ.get("DASHBOARD_URL", "").strip()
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
            "market_alerted": prev_market_alerted or market_strong,
            "extreme_fear_alerted": prev_ef_alerted or extreme_fear,
            "alerted_tickers": sorted(prev_syms.union(strong_syms)),
            "last_sent_kst": _now_kst_str(),
        }
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
