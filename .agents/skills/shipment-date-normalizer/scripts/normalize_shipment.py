#!/usr/bin/env python3
"""
normalize_shipment.py
Parses messy shipment date inputs, normalizes formats, converts timezones,
calculates business days, and flags delays.

Usage:
    python normalize_shipment.py <input_file.txt>
    python normalize_shipment.py --sample
"""

import sys
import re
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo

# ── Timezone aliases ──────────────────────────────────────────────
TZ_ALIASES = {
    "EST": "America/New_York",
    "EDT": "America/New_York",
    "CST": "America/Chicago",
    "CDT": "America/Chicago",
    "MST": "America/Denver",
    "MDT": "America/Denver",
    "PST": "America/Los_Angeles",
    "PDT": "America/Los_Angeles",
    "UTC": "UTC",
    "GMT": "UTC",
    "CET": "Europe/Paris",
    "IST": "Asia/Kolkata",
}

# ── Date format patterns to try ───────────────────────────────────
DATE_FORMATS = [
    "%m/%d/%y %I%p",          # 03/12/25 5PM
    "%m/%d/%y %I:%M%p",       # 03/12/25 5:00PM
    "%m/%d/%y %H:%M",         # 03/12/25 17:00
    "%Y-%m-%d %H:%M %Z",      # 2025-03-20 09:00 UTC
    "%Y-%m-%d %H:%M",         # 2025-03-20 09:00
    "%Y-%m-%d",               # 2025-03-20
    "%B %d, %Y",              # March 25, 2025
    "%B %dst, %Y",            # March 1st, 2025
    "%B %dnd, %Y",            # March 2nd, 2025
    "%B %drd, %Y",            # March 3rd, 2025
    "%B %dth, %Y",            # March 4th, 2025
    "%d %B %Y",               # 25 March 2025
    "%b %d, %Y",              # Mar 25, 2025
    "%m-%d-%Y",               # 03-25-2025
]

EXPECTED_TRANSIT_DAYS = 5  # flag if transit exceeds this many business days


def strip_ordinal(text):
    """Remove ordinal suffixes: 1st -> 1, 2nd -> 2, etc."""
    return re.sub(r"(\d+)(st|nd|rd|th)", r"\1", text)


def extract_tz(text):
    """Pull a timezone abbreviation out of a string."""
    match = re.search(r"\b(EST|EDT|CST|CDT|MST|MDT|PST|PDT|UTC|GMT|CET|IST)\b", text, re.IGNORECASE)
    if match:
        return match.group(1).upper()
    return "UTC"


def parse_date(raw):
    """Try every known format and return a timezone-aware datetime in EST."""
    raw = raw.strip()
    tz_abbr = extract_tz(raw)
    tz_name = TZ_ALIASES.get(tz_abbr, "UTC")

    # Clean the string for parsing
    cleaned = re.sub(r"\b(EST|EDT|CST|CDT|MST|MDT|PST|PDT|UTC|GMT|CET|IST)\b", "", raw, flags=re.IGNORECASE).strip()
    cleaned = strip_ordinal(cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned)

    for fmt in DATE_FORMATS:
        try:
            naive = datetime.strptime(cleaned, fmt)
            aware = naive.replace(tzinfo=ZoneInfo(tz_name))
            return aware.astimezone(ZoneInfo("America/New_York"))
        except ValueError:
            continue

    raise ValueError(f"Could not parse date: '{raw}'")


def business_days_between(start, end):
    """Count weekdays (Mon-Fri) between two dates."""
    start_date = start.date() if hasattr(start, "date") else start
    end_date = end.date() if hasattr(end, "date") else end
    if end_date < start_date:
        start_date, end_date = end_date, start_date
    count = 0
    current = start_date
    while current < end_date:
        if current.weekday() < 5:  # Mon=0, Fri=4
            count += 1
        current += timedelta(days=1)
    return count


def parse_input(text):
    """Extract shipment fields from free-form text."""
    fields = {}
    patterns = {
        "shipment_id": r"Shipment\s*ID\s*[:\-]?\s*(.+)",
        "departure":   r"Departure\s*[:\-]?\s*(.+)",
        "arrival":     r"Arrival\s*[:\-]?\s*(.+)",
        "customs":     r"Customs\s*Clearance\s*[:\-]?\s*(.+)",
        "delivery":    r"Delivery\s*[:\-]?\s*(.+)",
    }
    for key, pattern in patterns.items():
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            fields[key] = match.group(1).strip()
    return fields


def format_report(fields, parsed):
    """Build the final structured timeline report."""
    lines = []
    lines.append("=" * 54)
    lines.append("  SHIPMENT TIMELINE REPORT")
    if "shipment_id" in fields:
        lines.append(f"  Shipment ID: {fields['shipment_id']}")
    lines.append("=" * 54)

    fmt = "%Y-%m-%d %H:%M %Z"

    if "departure" in parsed:
        lines.append(f"  Departure (normalized):          {parsed['departure'].strftime(fmt)}")
    if "arrival" in parsed:
        lines.append(f"  Arrival (normalized):            {parsed['arrival'].strftime(fmt)}")
    if "customs" in parsed:
        lines.append(f"  Customs Clearance (normalized):  {parsed['customs'].strftime(fmt)}")
    if "delivery" in parsed:
        lines.append(f"  Delivery (normalized):           {parsed['delivery'].strftime(fmt)}")

    lines.append("")
    lines.append("  ── Transit Analysis ──")

    if "departure" in parsed and "arrival" in parsed:
        transit = business_days_between(parsed["departure"], parsed["arrival"])
        lines.append(f"  Transit Time:     {transit} business days")
        if transit > EXPECTED_TRANSIT_DAYS:
            lines.append(f"  ⚠️  DELAY: Transit exceeded expected {EXPECTED_TRANSIT_DAYS}-day window by {transit - EXPECTED_TRANSIT_DAYS} day(s)")
        else:
            lines.append(f"  ✅ On time (within {EXPECTED_TRANSIT_DAYS}-day window)")

    if "arrival" in parsed and "customs" in parsed:
        customs_delay = business_days_between(parsed["arrival"], parsed["customs"])
        lines.append(f"  Customs Delay:    {customs_delay} business days")
        if customs_delay > 3:
            lines.append(f"  ⚠️  DELAY: Customs clearance took longer than expected")

    if "customs" in parsed and "delivery" in parsed:
        last_mile = business_days_between(parsed["customs"], parsed["delivery"])
        lines.append(f"  Last-Mile:        {last_mile} business days")

    lines.append("=" * 54)
    return "\n".join(lines)


SAMPLE_INPUT = """Shipment ID: 12345
Departure: 03/12/25 5PM EST
Arrival: 2025-03-20 09:00 UTC
Customs Clearance: March 25th, 2025
"""


def main():
    if len(sys.argv) < 2 or sys.argv[1] == "--sample":
        raw = SAMPLE_INPUT
        print("[ Running on built-in sample input ]\n")
    else:
        with open(sys.argv[1], "r") as f:
            raw = f.read()

    fields = parse_input(raw)
    if not fields:
        print("ERROR: No recognizable shipment fields found in input.")
        sys.exit(1)

    parsed = {}
    errors = []
    for key in ["departure", "arrival", "customs", "delivery"]:
        if key in fields:
            try:
                parsed[key] = parse_date(fields[key])
            except ValueError as e:
                errors.append(str(e))

    print(format_report(fields, parsed))

    if errors:
        print("\n  ── Parse Warnings ──")
        for e in errors:
            print(f"  ⚠️  {e}")


if __name__ == "__main__":
    main()