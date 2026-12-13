# Campaign Performance Reporter

A Python script that turns a weekly ad-campaign export into a KPI report and flags performance problems.

Repository: [github.com/learningwithshaun/campaign-performance-reporter](https://github.com/learningwithshaun/campaign-performance-reporter)

## What it does

- Calculates CTR, CPC, CPA and ROAS for each campaign over the last 7 days
- Compares CTR with the previous 7 days and flags drops of more than 20%
- Flags campaigns that spend with zero conversions, or that return less revenue than they spend
- Writes the results to `weekly_report.md`

## Requirements

- Python 3.8+

## Usage

```bash
python report.py campaigns.csv
```

The input CSV needs these columns: `date, campaign, platform, spend, impressions, clicks, conversions, revenue`. A sample file is included.

## Sample output

```text
# Weekly Campaign Report (week ending 10 Dec 2026)

## KPIs by campaign

| Campaign | Spend | CTR % | CPC | CPA | ROAS |
|---|---|---|---|---|---|
| Summer Sale | 1,000 | 1.93 | 1.30 | 25.64 | 3.10 |
| Brand Awareness | 600 | 0.36 | 6.67 | n/a | 0.00 |

## Flags

- **Brand Awareness**: CTR fell from 0.62% to 0.36% week-on-week.
- **Brand Awareness**: spent 600 with zero conversions this week.

Saved report to C:\Users\amand\campaign-performance-reporter\weekly_report.md
```

## Limitations

- Expects a standard CSV layout. It doesn't connect to ad platform APIs yet.
- Uses fixed thresholds (a 20% CTR drop).

## Next steps

- Add an LLM step to write a plain-English summary for clients
- Connect to the Google Ads and Meta APIs
- Schedule the script to run weekly
