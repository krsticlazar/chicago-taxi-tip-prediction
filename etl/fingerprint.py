"""Print a file's byte count and SHA-256; run ``py etl/fingerprint.py [PATH]`` or ``--csv PATH`` (default: repository snapshot)."""

import argparse
import hashlib
import json
from pathlib import Path

from csv_input import DEFAULT_CSV


def fingerprint(path):
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            size += len(chunk)
            digest.update(chunk)
    return {"size_bytes": size, "sha256": digest.hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path)
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args()
    if args.path is not None and args.csv is not None:
        parser.error("Supply either PATH or --csv.")
    print(json.dumps(fingerprint(args.csv or args.path or DEFAULT_CSV)))


if __name__ == "__main__":
    main()
