---
name: shipment-date-normalizer
description: Parses messy, inconsistent shipment and logistics date inputs, normalizes them to a standard format, converts timezones to EST, calculates business days between events, and flags delays based on expected thresholds. Use this skill when the user provides raw shipment data with inconsistent date formats and wants a clean structured timeline report.
---

## When to Use This Skill

Use this skill when the user asks things like:
- "Normalize these shipment dates for me"
- "How many business days did this shipment take?"
- "Was this delivery delayed?"
- "Convert these logistics timestamps to a standard format"
- "Give me a timeline report for this shipment"

## When NOT to Use This Skill

- Do not use if no dates are present in the input
- Do not use for flight or passenger travel itineraries
- Do not attempt to fetch live tracking data from carriers
- Do not modify or rewrite the user's source data files

## Inputs

A free-form text block containing any combination of:
- `Shipment ID` — optional identifier
- `Departure` — date/time of shipment departure
- `Arrival` — date/time of arrival at destination
- `Customs Clearance` — date/time customs was cleared
- `Delivery` — final delivery date/time

Dates can be in any common format, for example:
- `03/12/25 5PM EST`
- `2025-03-20 09:00 UTC`
- `March 25th, 2025`

## Step-by-Step Instructions

1. Ask the user to paste their raw shipment data, or accept it directly if already provided.
2. Save the input to a temporary file called `shipment_input.txt` in the current directory.
3. Run the script:

```bash
python .agents/skills/shipment-date-normalizer/scripts/normalize_shipment.py shipment_input.txt
```

4. Read the script output carefully.
5. Present the structured timeline report to the user.
6. Add a brief plain-English summary: whether the shipment was on time, what caused any delays, and what the total end-to-end time was.

## Expected Output Format

The script produces a structured report including:
- Normalized dates in EST
- Transit time in business days
- Customs delay in business days
- Last-mile delivery time if provided
- Delay warnings if thresholds are exceeded

## Important Limitations

- The script normalizes to EST by default
- Business day calculations do not account for public holidays
- If a date cannot be parsed, a warning is shown but other dates are still processed
- The expected transit threshold is 5 business days (configurable in the script)