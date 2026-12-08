"""Print bounded JSON aggregates; run with ``py etl/audit_data.py [--csv PATH]`` (default: repository snapshot)."""

import argparse
import csv
import json
import statistics
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation
from functools import lru_cache
from pathlib import Path

from csv_input import DEFAULT_CSV, data_rows, read_header
from profile_column import numeric_value


TIMESTAMPS = ("Trip Start Timestamp", "Trip End Timestamp")
TIMESTAMP_FORMATS = ("%m/%d/%Y %I:%M:%S %p", "%m/%d/%Y %H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S")
MONEY = ("Fare", "Tips", "Tolls", "Extras", "Trip Total")
MISSING_OVERLAP = ("Fare", "Tips", "Trip Total")
CATEGORY_CODES = ("Pickup Census Tract", "Dropoff Census Tract", "Pickup Community Area", "Dropoff Community Area")
NUMERIC = (
    "Trip Seconds", "Trip Miles", *CATEGORY_CODES, *MONEY,
    "Pickup Centroid Latitude", "Pickup Centroid Longitude",
    "Dropoff Centroid Latitude", "Dropoff Centroid Longitude",
)
TEXT = (
    "Trip ID", "Taxi ID", "Payment Type", "Company", "Pickup Centroid Location", "Dropoff Centroid  Location",
)
PAYMENTS = (
    "Cash", "Credit Card", "Dispute", "Mobile", "No Charge", "Pcard", "Prcard", "Prepaid", "Unknown",
)


@lru_cache(maxsize=32768)
def timestamp(value):
    for pattern in TIMESTAMP_FORMATS:
        try:
            return datetime.strptime(value, pattern), pattern
        except ValueError:
            continue
    return None, "unparsed"


@lru_cache(maxsize=32768)
def money(value):
    try:
        number = Decimal(value.replace("$", "").replace(",", ""))
    except InvalidOperation:
        return None
    return number if number.is_finite() else None


def cutoff_counts(card_days, known_target_days):
    days = sorted(card_days)
    if len(days) < 2:
        return None
    total = sum(card_days.values())
    before = 0
    candidates = []
    for day in days[:-1]:
        before += card_days[day]
        # A gap between populated days gives the same split at each midnight in it.
        candidates.append((abs(5 * (total - before) - total), day + timedelta(days=1), before))
    _, cutoff, before = min(candidates)
    known_before = sum(count for day, count in known_target_days.items() if day < cutoff)
    return {
        "cutoff_local": f"{cutoff.isoformat()}T00:00:00",
        "before": before,
        "at_or_after": total - before,
        "known_target_before": known_before,
        "known_target_at_or_after": sum(known_target_days.values()) - known_before,
    }


def audit(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source, strict=True)
        header = read_header(reader)
        if set(header) != set((*TIMESTAMPS, *NUMERIC, *TEXT)):
            raise ValueError("Expected the 23 Chicago taxi trip fields.")

        distinct = [set() for _ in header]
        nulls = Counter()
        formats = {column: Counter() for column in TIMESTAMPS}
        missing_sets = Counter()
        payments = Counter()
        tips_by_payment = defaultdict(Counter)
        comparable = mismatches = row_count = 0
        card_days = Counter()
        known_target_days = Counter()
        card_quality = dict.fromkeys(("missing_start", "unparsed_start", "missing_tips", "unparsed_tips", "missing_taxi_id"), 0)

        for raw_row in data_rows(reader, len(header)):
            row_count += 1
            row = dict(zip(header, map(str.strip, raw_row)))
            for index, (column, value) in enumerate(row.items()):
                if value:
                    distinct[index].add(value)
                else:
                    nulls[column] += 1

            missing_sets[tuple(column for column in MISSING_OVERLAP if not row[column])] += 1
            for column in TIMESTAMPS:
                if row[column]:
                    formats[column][timestamp(row[column])[1]] += 1
            fare, tips, tolls, extras, total = (money(row[column]) for column in MONEY)
            if None not in (fare, tips, tolls, extras, total):
                comparable += 1
                mismatches += abs(total - (fare + tips + tolls + extras)) > Decimal("0.01")

            payment = row["Payment Type"]
            payment = payment if payment in PAYMENTS else "other (unlisted)" if payment else "missing"
            payments[payment] += 1
            tips_by_payment[payment][tips if tips is not None else ("unparsed" if row["Tips"] else "missing")] += 1

            if payment == "Credit Card":
                start, _ = timestamp(row[TIMESTAMPS[0]])
                card_quality["missing_start"] += not row[TIMESTAMPS[0]]
                card_quality["unparsed_start"] += bool(row[TIMESTAMPS[0]]) and start is None
                card_quality["missing_tips"] += not row["Tips"]
                card_quality["unparsed_tips"] += bool(row["Tips"]) and tips is None
                card_quality["missing_taxi_id"] += not row["Taxi ID"]
                if start is not None:
                    card_days[start.date()] += 1
                    if tips is not None:
                        known_target_days[start.date()] += 1

    columns = {}
    for column, values in zip(header, distinct):
        profile = {"null_count": nulls[column], "distinct_count": len(values)}
        if column in TIMESTAMPS:
            parsed = [timestamp(value) for value in values]
            dates = [date for date, _ in parsed if date is not None]
            profile.update(
                kind="local timestamp",
                nonblank_rows_by_parse_format=dict(sorted(formats[column].items())),
                min_local=min(dates).isoformat() if dates else None,
                max_local=max(dates).isoformat() if dates else None,
            )
        elif column in NUMERIC:
            numbers = [number for value in values if (number := numeric_value(value)) is not None]
            profile.update(
                kind="numeric category code" if column in CATEGORY_CODES else "numeric",
                distinct_numeric_parse_failures=len(values) - len(numbers),
                distinct_noninteger_values=sum(not number.is_integer() for number in numbers),
                distinct_with_currency_or_comma=sum("$" in value or "," in value for value in values),
            )
            if column not in CATEGORY_CODES:
                profile.update(min=min(numbers, default=None), max=max(numbers, default=None))
        else:
            profile["kind"] = "text"
        columns[column] = profile

    payment_profiles = {}
    for payment, counts in sorted(tips_by_payment.items()):
        missing = counts.pop("missing", 0)
        unparsed = counts.pop("unparsed", 0)
        values = [float(value) for value in counts.elements()]
        payment_profiles[payment] = {
            "row_count": payments[payment], "missing_tips": missing,
            "nonmissing_tips": payments[payment] - missing, "unparsed_tips": unparsed,
            "zero_tips": counts[0], "mean_tips": statistics.fmean(values) if values else None,
            "median_tips": statistics.median(values) if values else None,
        }

    return {
        "row_count": row_count,
        "columns": columns,
        "payments": payment_profiles,
        "blank_money_fields": {
            " + ".join(missing) or "none": count for missing, count in sorted(missing_sets.items())
        },
        "trip_total_check": {"comparable_rows": comparable, "off_by_more_than_one_cent": mismatches},
        "card_quality": card_quality,
        "card_time_split": cutoff_counts(card_days, known_target_days),
    }


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Blank cells are null. Distinct counts exclude blanks. Unknown payment labels are grouped. "
        "The cutoff uses all parsed card start times and chooses the earliest midnight on a tie.",
    )
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    args = parser.parse_args()
    try:
        result = audit(args.csv)
    except (csv.Error, ValueError, OSError, ArithmeticError):
        parser.error("Could not audit the CSV. Check that it is readable and matches the expected schema.")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
