"""
Layer 3: Score Intent

Reads signals.csv (Layer 2 output) and computes a ranked intent score per brand.

Grading logic (per HR guidance):
    - Each signal_type is assigned a Grade (1 = highest priority, 5 = lowest)
    - Each signal is time-boxed based on how recent it is:
        <= 90 days   -> full weight   (multiplier 1.0)
        91-180 days  -> half weight   (multiplier 0.5)
        > 180 days   -> excluded      (multiplier 0.0)
        unknown/n/a  -> excluded      (multiplier 0.0)

Score per row = grade_points * recency_multiplier
Score per brand = sum of all its row scores

This keeps the logic fully transparent and explainable — every brand's final score can be traced back to which 
signals counted, and why.
"""

import csv
import re
from datetime import datetime
from collections import defaultdict

TODAY = datetime(2026, 7, 31)  # run date; update if re-running later

# Grade definitions (per HR guidance: assign a grade to each intent signal type)
# Higher points = stronger/more direct intent signal.
GRADE_POINTS = {
    "pain": 5,      # Grade 1 - direct evidence of unresolved post-purchase pain
    "stack": 4,     # Grade 2 - confirmed use of a named competitor
    "org": 3,       # Grade 3 - new CX/Ops/CTO hire (vendor re-evaluation window)
    "hiring": 2,    # Grade 4 - open Returns/Logistics/CX roles
    "growth": 1,    # Grade 5 - funding/expansion (weak alone, multiplier w/ others)
    "other": 0,     # informational only (e.g. "no returns accepted", "no signal found")
}

MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}


def estimate_days_ago(date_str: str) -> int | None:
    """Best-effort parse of the messy approx_date column into 'days ago'.
    Returns None if it can't be confidently estimated (treated as excluded)."""
    s = date_str.strip().lower()

    if s in ("n/a", "", "unknown"):
        return None

    if "week" in s:
        m = re.search(r"(\d+)\s*week", s)
        if m:
            return int(m.group(1)) * 7
        return 30  # vague "weeks ago" fallback

    if s in ("recent", "current", "ongoing"):
        return 30  # treat as recent/active by default

    # matches things like "jan-feb 2026", "jul 2026", "2026"
    month_match = re.search(r"([a-z]{3})[a-z]*\s*-?\s*([a-z]{3})?[a-z]*\s*(\d{4})", s)
    if month_match:
        mon_str = month_match.group(1)[:3]
        year = int(month_match.group(3))
        if mon_str in MONTHS:
            approx_date = datetime(year, MONTHS[mon_str], 15)
            return (TODAY - approx_date).days

    year_only = re.search(r"^(\d{4})$", s)
    if year_only:
        # only a year given -> assume mid-year, lower confidence
        approx_date = datetime(int(year_only.group(1)), 6, 15)
        return (TODAY - approx_date).days

    return None  # couldn't parse -> excluded, not guessed


def recency_multiplier(days_ago):
    if days_ago is None:
        return 0.0, "excluded (date unknown/unparseable)"
    if days_ago <= 90:
        return 1.0, f"full weight ({days_ago}d ago, <=90d)"
    if days_ago <= 180:
        return 0.5, f"half weight ({days_ago}d ago, 91-180d)"
    return 0.0, f"excluded ({days_ago}d ago, >180d)"


def score_signals(path):
    brand_rows = defaultdict(list)
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            brand_rows[row["brand"]].append(row)

    results = []
    for brand, rows in brand_rows.items():
        total_score = 0.0
        row_details = []
        for row in rows:
            grade_pts = GRADE_POINTS.get(row["signal_type"], 0)
            days_ago = estimate_days_ago(row["approx_date"])
            mult, mult_reason = recency_multiplier(days_ago)
            row_score = round(grade_pts * mult, 2)
            total_score += row_score
            row_details.append({
                "signal_type": row["signal_type"],
                "grade_points": grade_pts,
                "recency_reason": mult_reason,
                "row_score": row_score,
                "evidence_summary": row["evidence_summary"],
            })
        results.append({
            "brand": brand,
            "total_score": round(total_score, 2),
            "num_signals_counted": sum(1 for r in row_details if r["row_score"] > 0),
            "num_signals_total": len(row_details),
            "details": row_details,
        })

    results.sort(key=lambda x: x["total_score"], reverse=True)
    return results


def print_report(results):
    print(f"{'Rank':<5}{'Brand':<20}{'Score':<8}{'Signals (counted/total)'}")
    print("-" * 65)
    for i, r in enumerate(results, 1):
        print(f"{i:<5}{r['brand']:<20}{r['total_score']:<8}{r['num_signals_counted']}/{r['num_signals_total']}")


def write_ranked_csv(results, out_path):
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["rank", "brand", "intent_score", "signals_counted", "signals_total", "top_reason"])
        for i, r in enumerate(results, 1):
            # pick the single highest-scoring signal as the "top reason" explanation
            scored = [d for d in r["details"] if d["row_score"] > 0]
            top = max(scored, key=lambda d: d["row_score"]) if scored else None
            top_reason = top["evidence_summary"][:140] + "..." if top else "No signals within time-box window"
            writer.writerow([i, r["brand"], r["total_score"], r["num_signals_counted"], r["num_signals_total"], top_reason])


if __name__ == "__main__":
    results = score_signals("signals.csv")
    print_report(results)
    write_ranked_csv(results, "scored_accounts.csv")
    print("\nWrote ranked results to scored_accounts.csv")
