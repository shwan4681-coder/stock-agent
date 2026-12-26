"""CLI sync script to fetch live MOLIT apartment sales trades into molit_live_cache.json."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import sys
import requests

import pandas as pd

from realestate.apt_screener import (
    MOLIT_LIVE_CACHE_PATH,
    SEOUL_LANDMARK_UNIVERSE,
    match_complex_trades,
)
from realestate.data_fetcher import MOLIT_TRADE_URL, SEOUL_DISTRICTS, fetch_molit_apt_trades


def _resolve_molit_key() -> str:
    for name in ("DATA_GO_KR_API_KEY", "MOLIT_API_KEY", "PUBLIC_DATA_API_KEY"):
        val = os.getenv(name, "").strip()
        if val:
            return val
    # Optional fallback for local runs using .streamlit/secrets.toml
    secrets_path = Path(__file__).resolve().parent.parent / ".streamlit" / "secrets.toml"
    if secrets_path.exists():
        try:
            import tomllib

            data = tomllib.loads(secrets_path.read_text(encoding="utf-8"))
            for name in ("DATA_GO_KR_API_KEY", "MOLIT_API_KEY", "PUBLIC_DATA_API_KEY"):
                val = str(data.get(name, "") or "").strip()
                if val:
                    return val
        except Exception:
            pass
    return ""


def sync_molit_trades(months: int = 6) -> dict:
    molit_key = _resolve_molit_key()
    if not molit_key:
        raise RuntimeError("Missing DATA_GO_KR_API_KEY environment variable.")

    # Quick diagnostic probe (never prints the secret key)
    try:
        probe_ym = datetime.now(timezone(timedelta(hours=9))).strftime("%Y%m")
        pr = requests.get(
            MOLIT_TRADE_URL,
            params={"serviceKey": molit_key, "LAWD_CD": "11710", "DEAL_YMD": probe_ym, "pageNo": 1, "numOfRows": 1},
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=10,
        )
        print(f"Probe HTTP {pr.status_code}, len={len(pr.text)}, body_head={pr.text[:180].replace(chr(10), ' ')}")
    except Exception as exc:
        print(f"Probe ERROR: {type(exc).__name__}: {exc}")

    unique_districts = sorted({x["district"] for x in SEOUL_LANDMARK_UNIVERSE if x["district"] in SEOUL_DISTRICTS})
    trades_by_dist: dict[str, pd.DataFrame] = {}

    def _fetch_dist(dist: str) -> tuple[str, pd.DataFrame]:
        cd = SEOUL_DISTRICTS[dist]["code"]
        return dist, fetch_molit_apt_trades(molit_key, cd, months=months)

    with ThreadPoolExecutor(max_workers=8) as pool:
        futs = [pool.submit(_fetch_dist, d) for d in unique_districts]
        for fut in as_completed(futs):
            dist, df = fut.result()
            trades_by_dist[dist] = df

    # Fetch 12 months for Gangdong-gu (11740) to refresh Dunchon Life Apt in the Moatown tab
    gangdong_12m = fetch_molit_apt_trades(molit_key, "11740", months=12)
    life_trades: list[dict] = []
    if not gangdong_12m.empty:
        mask = gangdong_12m["apt_name"].str.contains("라이프", na=False) & gangdong_12m["dong"].str.contains("둔촌", na=False)
        sub_life = gangdong_12m[mask].copy()
        if sub_life.empty:
            sub_life = gangdong_12m[gangdong_12m["apt_name"].str.contains("라이프", na=False)].copy()
        for _, row in sub_life.head(20).iterrows():
            life_trades.append(
                {
                    "apt_name": str(row["apt_name"]),
                    "dong": str(row["dong"]),
                    "price_eok": float(row["price_eok"]),
                    "area_m2": float(row["area_m2"]),
                    "floor": str(row["floor"]),
                    "deal_date": str(row["deal_date"]),
                    "build_year": int(row["build_year"]) if pd.notna(row["build_year"]) else None,
                }
            )

    complexes: dict[str, dict] = {}
    for item in SEOUL_LANDMARK_UNIVERSE:
        tdf = trades_by_dist.get(item["district"])
        sub = match_complex_trades(tdf, item)
        if sub.empty:
            continue
        latest = sub.iloc[0]
        complexes[item["apt_name"]] = {
            "price_eok": round(float(latest["price_eok"]), 2),
            "peak_6m_eok": round(float(sub["price_eok"].max()), 2),
            "area_m2": round(float(latest["area_m2"]), 2),
            "floor": str(latest["floor"]),
            "deal_date": str(latest["deal_date"]),
            "recent_tx_cnt": int(len(sub)),
            "molit_apt_name": str(latest["apt_name"]),
            "dong": str(latest["dong"]),
        }

    matched_count = len(complexes)
    total_count = len(SEOUL_LANDMARK_UNIVERSE)
    if matched_count == 0:
        raise RuntimeError("MOLIT sync matched 0 complexes; refusing to overwrite existing cache.")

    kst_now = datetime.now(timezone(timedelta(hours=9))).strftime("%Y-%m-%d %H:%M KST")
    payload = {
        "updated_at_kst": kst_now,
        "months_window": int(months),
        "matched_count": matched_count,
        "total_count": total_count,
        "complexes": complexes,
        "life_apt_trades": life_trades,
    }
    MOLIT_LIVE_CACHE_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Synced MOLIT live sales cache: {matched_count}/{total_count} complexes, {len(life_trades)} Life Apt trades ({kst_now})")
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description="Refresh Seoul MOLIT apartment sales live cache.")
    parser.add_argument("--months", type=int, default=6, help="Number of recent months to fetch per district")
    args = parser.parse_args()
    try:
        sync_molit_trades(months=args.months)
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
