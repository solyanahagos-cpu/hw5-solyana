# shipment-date-normalizer

A reusable AI skill that takes messy, real-world shipment and logistics date inputs, normalizes them to a standard format, calculates business days between events, and flags delays.

## What It Does

Given raw shipment data with inconsistent date formats and timezones, this skill:
- Parses any common date format (e.g. `03/12/25 5PM EST`, `2025-03-20 09:00 UTC`, `March 25th, 2025`)
- Converts all timestamps to EST for consistent comparison
- Calculates business days between departure, arrival, customs, and delivery
- Flags delays when transit exceeds the expected 5-day window
- Produces a clean, structured shipment timeline report

## Why I Chose It

In logistics and shipping work, dates arrive in every imaginable format from different systems, carriers, and regions. A language model alone cannot reliably parse inconsistent date strings, convert timezones correctly, or count business days — these require deterministic code. The Python script is genuinely load-bearing: it handles all parsing, conversion, and calculation while the agent interprets the results and communicates them clearly.

## How to Use It

Prompt your agent with something like:

> "Normalize these shipment dates and tell me if there were any delays"

Then paste your raw shipment data, for example:
Shipment ID: 12345
Departure: 03/12/25 5PM EST
Arrival: 2025-03-20 09:00 UTC
Customs Clearance: March 25th, 2025

The agent will save the input and invoke:

```bash
python .agents/skills/shipment-date-normalizer/scripts/normalize_shipment.py shipment_input.txt
```

You can also run it directly with the built-in sample:

```bash
python .agents/skills/shipment-date-normalizer/scripts/normalize_shipment.py --sample
```

## What the Script Does

`normalize_shipment.py` handles all the deterministic work:
- Tries dozens of date format patterns to parse any input
- Extracts timezone abbreviations and maps them to full timezone names
- Converts all datetimes to EST using Python's `zoneinfo` module
- Counts business days (Monday–Friday) between events
- Compares transit time against the expected 5-day threshold
- Formats everything into a structured timeline report with delay warnings

## What Worked Well

- The multi-format date parser handles surprisingly messy real-world input
- Timezone conversion is automatic and accurate
- Delay flagging gives instant actionable insight
- The script gracefully handles missing fields and shows warnings for unparseable dates

## Limitations

- Business day calculations do not account for public holidays
- All times are normalized to EST — other output timezones not yet supported
- Requires `tzdata` package on Windows (`pip install tzdata`)
- Very exotic date formats may not be recognized

## Video Walkthrough

https://youtu.be/kMES4PJgvoI