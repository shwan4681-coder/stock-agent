"""Monopoly (pricing power) score: do high profits last?

Idea: a company that sets its own prices keeps earning high margins for many years, not only during a boom.
Each fiscal year is graded on four profit measures, and the grades are averaged over the last ten years:
  operating margin 35 points, gross margin 22, free cash flow margin 22, ROIC 21.
Growth, debt, market share and management are shown in the app for reference but do not enter the score.

Where the years come from: moat_history.json for the 30 curated stocks and the wide-moat fund's holdings (SEC annual
filings, gaps filled from Yahoo Finance), and live Yahoo Finance statements for any newer year. Reading old years from a
file keeps the score identical on every run, so a failed download cannot flip a signal and send a wrong phone alert.
The file never has to be refreshed for new years; `python moat_quality.py --missing` adds stocks that are new to either
list, and without the option it is rebuilt from scratch.
"""

from __future__ import annotations

import json
import math
from datetime import date
from pathlib import Path

import pandas as pd

MOAT_REV = "q1_pricing_power_10y"
HISTORY_FILE = Path(__file__).with_name("moat_history.json")
WINDOW_YEARS = 10
MIN_YEARS = 3
NO_CAPITAL = 999.0  # ROIC stand-in when the business ties up almost no capital and still earns a profit

# points: weight in the 100-point score | full / most: yearly level for a full or 80% grade | low: grade below that
ITEMS: dict[str, dict] = {
    "op": {"label": "영업이익률", "points": 35, "full": 20.0, "most": None, "low": 3 / 16},
    "gm": {"label": "총이익률", "points": 22, "full": 55.0, "most": 40.0, "low": 0.3},
    "fcf": {"label": "현금흐름 마진", "points": 22, "full": 20.0, "most": 15.0, "low": 0.3},
    "roic": {"label": "ROIC", "points": 21, "full": 20.0, "most": 15.0, "low": 0.3},
}

# Warning lines (labels only, never a deduction)
WARN_DRAWDOWN_PCT = -50.0
WARN_MARGIN_DROP_PP = -4.0


def _num(val) -> float | None:
    try:
        f = float(val)
    except (TypeError, ValueError):
        return None
    return None if (math.isnan(f) or math.isinf(f)) else f


def pass_line(key: str) -> float:
    """Yearly level that counts as a pass in the app ("10년 중 9년")."""
    it = ITEMS[key]
    return it["most"] if it["most"] is not None else it["full"]


def _grade(key: str, val: float) -> float:
    it = ITEMS[key]
    if val >= it["full"]:
        return 1.0
    if it["most"] is not None and val >= it["most"]:
        return 0.8
    return it["low"]


def _roic(op: float | None, equity: float | None, debt: float, cash: float, goodwill: float, revenue: float) -> float | None:
    """After-tax operating profit on the capital the business itself uses (spare cash and goodwill left out)."""
    if op is None or equity is None:
        return None
    capital = equity + debt - cash - goodwill
    if capital <= 0.02 * revenue:
        return NO_CAPITAL if op > 0 else -NO_CAPITAL
    return op * 0.79 / capital * 100.0


def score_years(rows: list[dict]) -> dict:
    """Average the yearly grades of the last ten fiscal years. Figures a company does not report are left out."""
    used = sorted(rows, key=lambda r: r["fy"])[-WINDOW_YEARS:]
    items: dict[str, dict] = {}
    got = possible = 0.0
    for key, it in ITEMS.items():
        vals = [v for v in (_num(r.get(key)) for r in used) if v is not None]
        if not vals:
            items[key] = {"years": 0, "passed": 0, "avg": None, "latest": None, "points": None, "max": it["points"]}
            continue
        pts = it["points"] * sum(_grade(key, v) for v in vals) / len(vals)
        got += pts
        possible += it["points"]
        items[key] = {
            "years": len(vals),
            "passed": sum(1 for v in vals if v >= pass_line(key)),
            "avg": sum(max(-100.0, min(100.0, v)) for v in vals) / len(vals),
            "latest": vals[-1],
            "points": pts,
            "max": it["points"],
        }
    years = len(used)
    # No gross margin in any year means a bank or insurer: these four measures say nothing about its pricing power
    enough = items["op"]["years"] >= MIN_YEARS and items["gm"]["years"] > 0
    return {
        "score": int(round(got / possible * 100.0)) if enough else None,
        "years": years,
        "first_fy": used[0]["fy"] if used else None,
        "last_fy": used[-1]["fy"] if used else None,
        "items": items,
    }


def load_history() -> dict[str, list[dict]]:
    try:
        return json.loads(HISTORY_FILE.read_text(encoding="utf-8")).get("stocks", {})
    except (OSError, ValueError):
        return {}


def merge_years(base: list[dict], extra: list[dict]) -> list[dict]:
    """Add newer or missing fiscal years from `extra` and fill gaps in `base`; figures already in `base` win."""
    out = [dict(r) for r in base]
    for e in extra:
        d = date.fromisoformat(e["fy"])
        same = next((r for r in out if abs((date.fromisoformat(r["fy"]) - d).days) <= 20), None)
        if same is None:
            out.append(dict(e))
            continue
        for key in ITEMS:
            if same.get(key) is None and e.get(key) is not None:
                same[key] = e[key]
    return sorted(out, key=lambda r: r["fy"])


# ---------------------------------------------------------------- Yahoo Finance annual statements
def yahoo_year_rows(inc: pd.DataFrame | None, bs: pd.DataFrame | None, cf: pd.DataFrame | None) -> list[dict]:
    def pick(df: pd.DataFrame | None, col, names: list[str]) -> float | None:
        if df is None or df.empty or col not in df.columns:
            return None
        for n in names:
            if n in df.index:
                v = _num(df.at[n, col])
                if v is not None:
                    return v
        return None

    rows = []
    for col in [] if inc is None or inc.empty else inc.columns:
        rev = pick(inc, col, ["Total Revenue", "Operating Revenue", "Revenue"])
        if not rev or rev <= 0:
            continue
        op = pick(inc, col, ["Operating Income", "Total Operating Income As Reported", "EBIT"])
        gp = pick(inc, col, ["Gross Profit"])
        if gp is None:
            cost = pick(inc, col, ["Cost Of Revenue", "Reconciled Cost Of Revenue"])
            gp = rev - cost if cost is not None else None
        fcf = pick(cf, col, ["Free Cash Flow"])
        debt_parts = [pick(bs, col, ["Long Term Debt"]), pick(bs, col, ["Current Debt"])]
        debt = sum(p for p in debt_parts if p) if any(p is not None for p in debt_parts) else (pick(bs, col, ["Total Debt"]) or 0.0)
        roic = _roic(
            op,
            pick(bs, col, ["Stockholders Equity", "Common Stock Equity"]),
            debt,
            pick(bs, col, ["Cash Cash Equivalents And Short Term Investments", "Cash And Cash Equivalents"]) or 0.0,
            pick(bs, col, ["Goodwill And Other Intangible Assets", "Goodwill"]) or 0.0,
            rev,
        )
        rows.append(_row(str(col)[:10], rev, op, gp, fcf, roic))
    return rows


def _row(fy: str, rev: float, op: float | None, gp: float | None, fcf: float | None, roic: float | None) -> dict:
    pct = lambda v: round(v / rev * 100.0, 2) if v is not None else None
    return {"fy": fy, "op": pct(op), "gm": pct(gp), "fcf": pct(fcf), "roic": round(roic, 2) if roic is not None else None}


# ---------------------------------------------------------------- SEC annual filings
_FORMS = {"10-K", "10-K/A", "10-KT", "20-F", "20-F/A"}
_FLOW_TAGS = {
    "rev": ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet", "RevenueFromContractWithCustomerIncludingAssessedTax", "Revenue", "SalesRevenueGoodsNet", "RevenuesNetOfInterestExpense"],
    "op": ["OperatingIncomeLoss", "ProfitLossFromOperatingActivities", "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest", "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments"],
    "gp": ["GrossProfit"],
    "cost": ["CostOfRevenue", "CostOfGoodsAndServicesSold", "CostOfGoodsSold", "CostOfGoodsAndServiceExcludingDepreciationDepletionAndAmortization", "CostOfSales"],
    "cfo": ["NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations", "CashFlowsFromUsedInOperatingActivities"],
    "capex": ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets", "PaymentsToAcquireOtherPropertyPlantAndEquipment", "PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities"],
}
_POINT_TAGS = {
    "equity": ["StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest", "Equity"],
    "ltd": ["LongTermDebtNoncurrent", "LongTermDebtAndCapitalLeaseObligations", "LongTermDebt", "ConvertibleLongTermNotesPayable", "ConvertibleDebtNoncurrent", "LongtermBorrowings", "NoncurrentPortionOfNoncurrentBondsIssued"],
    "std": ["DebtCurrent", "LongTermDebtCurrent", "LongTermDebtAndCapitalLeaseObligationsCurrent", "ShorttermBorrowings"],
    "cash": ["CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents", "CashAndCashEquivalents"],
    "sti": ["ShortTermInvestments", "MarketableSecuritiesCurrent", "AvailableForSaleSecuritiesDebtSecuritiesCurrent", "AvailableForSaleSecuritiesCurrent"],
    "goodwill": ["Goodwill"],
    "intangible": ["IntangibleAssetsNetExcludingGoodwill", "FiniteLivedIntangibleAssetsNet"],
}


def _sec_series(facts: dict, tags: list[str], flow: bool) -> dict[date, float]:
    """{period end: value} from annual filings. Earlier tags win, then the figure as first reported."""
    found: dict[str, dict[date, float]] = {}
    for tag in tags:
        for unit, entries in facts.get(tag, {}).get("units", {}).items():
            if unit not in ("USD", "EUR", "TWD", "GBP", "JPY", "CNY", "KRW"):
                continue
            for e in entries:
                if e.get("form") not in _FORMS or e.get("val") is None:
                    continue
                end = date.fromisoformat(e["end"])
                if flow and not (e.get("start") and 340 <= (end - date.fromisoformat(e["start"])).days <= 385):
                    continue
                found.setdefault(unit, {}).setdefault(end, float(e["val"]))
    if not found:
        return {}
    local = [u for u in found if u != "USD"]  # a foreign filer repeats some figures in USD; keep its own currency
    return found[max(local, key=lambda u: len(found[u]))] if local else found["USD"]


def sec_year_rows(companyfacts: dict) -> list[dict]:
    """Yearly margins and ROIC from one SEC companyfacts document."""
    facts = {**companyfacts.get("ifrs-full", {}), **companyfacts.get("us-gaap", {})}
    data = {k: _sec_series(facts, t, True) for k, t in _FLOW_TAGS.items()}
    data |= {k: _sec_series(facts, t, False) for k, t in _POINT_TAGS.items()}

    def near(key: str, day: date) -> float | None:
        return next((v for d, v in data[key].items() if abs((d - day).days) <= 6), None)

    rows, prev = [], None
    for end in sorted(data["rev"]):
        rev = data["rev"][end]
        if rev <= 0 or (prev and (end - prev).days < 300):
            continue
        prev = end
        op, gp, cost, cfo, capex = (near(k, end) for k in ("op", "gp", "cost", "cfo", "capex"))
        if gp is None and cost is not None:
            gp = rev - cost
        debt, cash = (near("ltd", end) or 0.0) + (near("std", end) or 0.0), (near("cash", end) or 0.0) + (near("sti", end) or 0.0)
        goodwill = (near("goodwill", end) or 0.0) + (near("intangible", end) or 0.0)
        if op is None:
            continue
        rows.append(_row(end.isoformat(), rev, op, gp, cfo - capex if cfo is not None and capex is not None else None, _roic(op, near("equity", end), debt, cash, goodwill, rev)))
    return rows


# ---------------------------------------------------------------- Warnings (labels only)
def latest_quarter_change(q_inc: pd.DataFrame | None, revenue_growth: float | None = None) -> dict:
    """Newest quarter against the same quarter a year earlier. A figure that is not published yet stays None."""
    out: dict = {"quarter": None, "rev_yoy_pct": None, "margin_quarter": None, "margin_chg_pp": None}

    def series(names: list[str]) -> dict[date, float]:
        for n in names:
            if q_inc is not None and not q_inc.empty and n in q_inc.index:
                vals = {date.fromisoformat(str(c)[:10]): _num(v) for c, v in q_inc.loc[n].items()}
                return {d: v for d, v in vals.items() if v is not None}
        return {}

    def year_ago(day: date, pool: dict[date, float]) -> date | None:
        return next((d for d in pool if abs((day - d).days - 365) <= 20), None)

    rev, op = series(["Total Revenue", "Operating Revenue"]), series(["Operating Income", "Total Operating Income As Reported"])
    if rev:
        last = max(rev)
        before = year_ago(last, rev)
        if before and rev[before] > 0:
            out["quarter"], out["rev_yoy_pct"] = last.isoformat(), (rev[last] / rev[before] - 1.0) * 100.0
        for day in sorted(set(rev) & set(op), reverse=True):
            before = year_ago(day, op)
            if before and rev.get(before) and rev[day] > 0:
                out["margin_quarter"] = day.isoformat()
                out["margin_chg_pp"] = (op[day] / rev[day] - op[before] / rev[before]) * 100.0
                break
    if out["rev_yoy_pct"] is None and _num(revenue_growth) is not None:
        out["rev_yoy_pct"] = float(revenue_growth) * 100.0
    return out


def build_warnings(dd_pct: float, quarter: dict) -> list[dict]:
    """Things to look up before buying. `short` goes in the table and phone alert, `text` in the detail view."""
    out = []
    if dd_pct <= WARN_DRAWDOWN_PCT:
        out.append({"short": f"고점 대비 {dd_pct:.0f}%", "text": f"2년 고점보다 {abs(dd_pct):.0f}% 빠졌습니다."})
    rev, chg = quarter.get("rev_yoy_pct"), quarter.get("margin_chg_pp")
    if rev is not None and rev <= -0.5:
        out.append({"short": f"분기 매출 {rev:.0f}%", "text": f"최근 분기 매출이 1년 전보다 {abs(rev):.1f}% 줄었습니다."})
    if chg is not None and chg <= WARN_MARGIN_DROP_PP:
        out.append({"short": f"분기 이익률 {chg:.0f}%p", "text": f"최근 분기 영업이익률이 1년 전보다 {abs(chg):.1f}%p 낮아졌습니다."})
    return out


# ---------------------------------------------------------------- Rebuild moat_history.json
def rebuild(facts_dirs: list[str], missing_only: bool = False) -> None:
    """Write moat_history.json for both stock lists. Uses saved companyfacts files when given, else asks the SEC."""
    from moat_fund import load_saved
    from monopoly_screener import MONOPOLY_UNIVERSE, _SEC_HEADERS, _load_sec_cik_map
    import requests
    import yfinance as yf

    stocks: dict[str, list[dict]] = load_history() if missing_only else {}
    for sym in dict.fromkeys([*MONOPOLY_UNIVERSE, *(h["symbol"] for h in load_saved()["stocks"])]):
        if sym in stocks:
            continue
        local = next((p for d in facts_dirs if (p := Path(d) / f"{sym}.json").exists()), None)
        if local:
            doc = json.loads(local.read_text(encoding="utf-8"))
        else:
            url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{_load_sec_cik_map()[sym]}.json"
            resp = requests.get(url, headers=_SEC_HEADERS, timeout=60)
            if resp.status_code == 404:  # newly listed, no annual filing yet
                doc = {"facts": {}}
            else:
                resp.raise_for_status()
                doc = resp.json()
        t = yf.Ticker(sym)
        rows = merge_years(sec_year_rows(doc["facts"]), yahoo_year_rows(t.income_stmt, t.balance_sheet, t.cashflow))[-WINDOW_YEARS:]
        print(sym, len(rows), "years, last", rows[-1]["fy"] if rows else "-", "score", score_years(rows)["score"])
        if len(rows) >= MIN_YEARS:  # a newly listed company is looked up live until it has filed enough years
            stocks[sym] = rows
    lines = [f'    {json.dumps(s)}: [\n' + ",\n".join(f"      {json.dumps(r)}" for r in rows) + "\n    ]" for s, rows in stocks.items()]
    head = {"built": date.today().isoformat(), "source": "SEC EDGAR annual filings (10-K, 20-F); figures missing there come from Yahoo Finance", "units": "percent of revenue; roic = percent of capital used, 999 = almost no capital needed"}
    HISTORY_FILE.write_text("{\n" + "".join(f"  {json.dumps(k)}: {json.dumps(v)},\n" for k, v in head.items()) + '  "stocks": {\n' + ",\n".join(lines) + "\n  }\n}\n", encoding="utf-8")


if __name__ == "__main__":
    import sys

    rebuild([a for a in sys.argv[1:] if a != "--missing"], missing_only="--missing" in sys.argv)
