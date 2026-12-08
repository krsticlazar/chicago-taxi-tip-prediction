"""Print column aggregates; run ``py etl/profile_column.py --column NAME [--csv PATH]`` (default: repository snapshot)."""

import argparse
import csv
import json
import math
import statistics
from collections import Counter
from pathlib import Path

from csv_input import DEFAULT_CSV, data_rows, read_header


def numeric_value(value):
    try:
        number = float(value.replace("$", "").replace(",", ""))
    except ValueError:
        return None
    return number if math.isfinite(number) else None


def profile_column(path, column, kind="auto"):
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source, strict=True)
        header = read_header(reader)
        if column not in header:
            raise ValueError("Column name not found in the CSV header.")
        index = header.index(column)
        counts = Counter(row[index].strip() for row in data_rows(reader, len(header)))

    null_count = counts.pop("", 0)
    row_count = null_count + sum(counts.values())
    numbers = []
    parse_failures = 0
    for value, count in counts.items():
        number = numeric_value(value)
        if number is None:
            parse_failures += count
        else:
            numbers.extend([number] * count)

    numeric = kind == "numeric" or (kind == "auto" and bool(numbers) and parse_failures == 0)
    result = {
        "column": column,
        "kind": "numeric" if numeric else "categorical",
        "row_count": row_count,
        "null_count": null_count,
        "null_share": null_count / row_count if row_count else None,
        "distinct_count": len(counts),
        "numeric_parse_failures": parse_failures,
    }
    if numeric:
        quantiles = statistics.quantiles(numbers, n=100, method="inclusive") if len(numbers) > 1 else []
        only_number = numbers[0] if len(numbers) == 1 else None
        result.update(
            mean=statistics.mean(numbers) if numbers else None,
            std=statistics.pstdev(numbers) if numbers else None,
            min=min(numbers, default=None),
            quantiles={
                percentile: quantiles[percentile - 1] if quantiles else only_number
                for percentile in (1, 25, 50, 75, 99)
            },
            max=max(numbers, default=None),
            zero_count=numbers.count(0),
        )
    else:
        result["top_value_counts"] = counts.most_common(10)
    return result


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Blank cells are null. Numeric summaries use population standard deviation and inclusive percentiles.",
    )
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    parser.add_argument("--column", required=True)
    parser.add_argument(
        "--kind", choices=("auto", "numeric", "categorical"), default="auto",
        help="auto treats a column as numeric when every nonblank value parses",
    )
    args = parser.parse_args()
    try:
        result = profile_column(args.csv, args.column, args.kind)
    except (ValueError, csv.Error) as error:
        parser.error(str(error))
    print(json.dumps(result))


if __name__ == "__main__":
    main()
