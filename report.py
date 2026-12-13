import csv
import math
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path


NUMERIC = ("spend", "impressions", "clicks", "conversions", "revenue")


def load(path):
    """Load campaign rows from a CSV file, treating blank/invalid metrics as zero."""
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        required = {"date", "campaign", *NUMERIC}
        missing = required.difference(reader.fieldnames or ())
        if missing:
            raise ValueError(f"CSV is missing required columns: {', '.join(sorted(missing))}")
        for line, row in enumerate(reader, start=2):
            try:
                day = date.fromisoformat(row["date"].strip())
            except (AttributeError, ValueError):
                raise ValueError(f"Invalid date on CSV line {line}: {row.get('date', '')!r}") from None
            item = {"date": day, "campaign": (row.get("campaign") or "").strip()}
            if not item["campaign"]:
                raise ValueError(f"Campaign name is blank on CSV line {line}")
            for key in NUMERIC:
                try:
                    item[key] = float(row.get(key, "") or 0)
                except ValueError:
                    item[key] = 0.0
            rows.append(item)
    if not rows:
        raise ValueError("CSV contains no campaign rows")
    return rows


def kpis(rows):
    spend = sum(row["spend"] for row in rows)
    impressions = sum(row["impressions"] for row in rows)
    clicks = sum(row["clicks"] for row in rows)
    conversions = sum(row["conversions"] for row in rows)
    revenue = sum(row["revenue"] for row in rows)
    return {
        "spend": spend,
        "ctr_pct": clicks / impressions * 100 if impressions else 0.0,
        "cpc": spend / clicks if clicks else math.nan,
        "cpa": spend / conversions if conversions else math.nan,
        "roas": revenue / spend if spend else 0.0,
    }


def grouped_kpis(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["campaign"]].append(row)
    return {name: kpis(group) for name, group in groups.items()}


def build_report(rows):
    end = max(row["date"] for row in rows)
    last = [row for row in rows if end - timedelta(days=7) < row["date"] <= end]
    prev = [row for row in rows if end - timedelta(days=14) < row["date"] <= end - timedelta(days=7)]
    current = grouped_kpis(last)
    previous = grouped_kpis(prev)

    flags = []
    for name, row in current.items():
        old = previous.get(name)
        if old and old["ctr_pct"] > 0 and row["ctr_pct"] < old["ctr_pct"] * 0.8:
            flags.append(f"**{name}**: CTR fell from {old['ctr_pct']:.2f}% to {row['ctr_pct']:.2f}% week-on-week.")
        if row["spend"] > 0 and math.isnan(row["cpa"]):
            flags.append(f"**{name}**: spent {row['spend']:,.0f} with zero conversions this week.")
        elif row["spend"] > 0 and row["roas"] < 1:
            flags.append(f"**{name}**: ROAS is {row['roas']:.2f}, so revenue is below spend.")

    lines = [
        f"# Weekly Campaign Report (week ending {end:%d %b %Y})",
        "",
        "## KPIs by campaign",
        "",
        "| Campaign | Spend | CTR % | CPC | CPA | ROAS |",
        "|---|---|---|---|---|---|",
    ]
    for name, row in current.items():
        cpc = "n/a" if math.isnan(row["cpc"]) else f"{row['cpc']:.2f}"
        cpa = "n/a" if math.isnan(row["cpa"]) else f"{row['cpa']:.2f}"
        lines.append(f"| {name} | {row['spend']:,.0f} | {row['ctr_pct']:.2f} | {cpc} | {cpa} | {row['roas']:.2f} |")

    lines += ["", "## Flags", ""]
    lines += [f"- {flag}" for flag in flags] if flags else ["No issues flagged this week."]
    return "\n".join(lines)


if __name__ == "__main__":
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("campaigns.csv")
    output_path = Path("weekly_report.md")
    try:
        report = build_report(load(input_path))
        output_path.write_text(report, encoding="utf-8")
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        raise SystemExit(1)
    print(report)
    print(f"\nSaved report to {output_path.resolve()}")
