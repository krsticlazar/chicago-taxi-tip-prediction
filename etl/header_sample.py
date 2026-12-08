"""Print the header and a seeded random sample (default 0 rows, maximum 20); use ``--n 0`` for header only.

Run ``py etl/header_sample.py [--n N] [--csv PATH] [--seed N]`` (default CSV: repository snapshot).
"""

import argparse
import csv
import json
from pathlib import Path
from random import Random

from csv_input import DEFAULT_CSV, data_rows, read_header


MAX_SAMPLE_SIZE = 20


def header_sample(path, size, seed):
    if not 0 <= size <= MAX_SAMPLE_SIZE:
        raise ValueError(f"Sample size must be between 0 and {MAX_SAMPLE_SIZE}.")
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source, strict=True)
        header = read_header(reader)
        sample = []
        if size:
            random = Random(seed)
            for index, row in enumerate(data_rows(reader, len(header))):
                if index < size:
                    sample.append(row)
                else:
                    slot = random.randrange(index + 1)
                    if slot < size:
                        sample[slot] = row
    return {"column_count": len(header), "header": header, "sample": sample}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    parser.add_argument("--n", type=int, default=0, help="sample size, use 0 for header only (default: 0)")
    parser.add_argument("--seed", type=int, default=42, help="random seed (default: 42)")
    args = parser.parse_args()
    try:
        result = header_sample(args.csv, args.n, args.seed)
    except (ValueError, csv.Error) as error:
        parser.error(str(error))
    print(json.dumps(result))


if __name__ == "__main__":
    main()
