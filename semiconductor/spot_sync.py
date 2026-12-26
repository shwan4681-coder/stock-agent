"""CLI script to append daily DRAMeXchange spot price snapshots to spot_price_history.json."""

from __future__ import annotations

import json
import sys

from semiconductor.semi_market import (
    SPOT_HISTORY_PATH,
    fetch_dramexchange_spot,
    load_spot_price_history,
    spot_to_history_record,
)


def main() -> int:
    spot = fetch_dramexchange_spot()
    rec = spot_to_history_record(spot)
    if not rec:
        print("ERROR: Failed to fetch DRAMeXchange spot snapshot.", file=sys.stderr)
        return 1

    hist = load_spot_price_history()
    by_date = {str(r.get("date", "")): r for r in hist if r.get("date")}
    by_date[rec["date"]] = rec
    merged = sorted(by_date.values(), key=lambda x: x["date"])[-730:]

    SPOT_HISTORY_PATH.write_text(
        json.dumps(merged, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Saved DRAMeXchange spot history ({len(merged)} days): {rec['date']} | DDR5=${rec['ddr5_16gb']} | NAND512=${rec['nand_512gb_tlc']} | DXI={rec['dxi']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
