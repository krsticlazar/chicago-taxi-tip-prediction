"""Import ``DEFAULT_CSV``, ``read_header`` and ``data_rows`` in local ETL scripts; this helper has no CLI."""

import csv
from pathlib import Path


DEFAULT_CSV = Path(__file__).resolve().parents[1] / "data" / "Taxi_Trips_-_2024_20240408.csv"


def read_header(reader):
    header = next(reader, [])
    if not header or any(not name.strip() for name in header) or len(header) != len(set(header)):
        raise csv.Error("Expected a nonempty CSV header with unique column names.")
    return header


def data_rows(reader, column_count):
    for row in reader:
        if len(row) != column_count:
            raise csv.Error(f"Unexpected field count at CSV line {reader.line_num}.")
        yield row
