"""Print notebook sources and tagged report text; run ``py etl/notebook_report.py NOTEBOOK.ipynb`` (notebook path required)."""

import argparse
import json
import sys
import unicodedata
from pathlib import Path


def clean_text(value):
    if isinstance(value, list) and all(isinstance(line, str) for line in value):
        value = "".join(value)
    if not isinstance(value, str):
        return ""
    return "".join(
        character for character in value
        if character in "\n\t" or unicodedata.category(character) not in {"Cc", "Cf", "Cs"}
    )


def notebook_report(path):
    notebook = json.loads(path.read_text(encoding="utf-8-sig"))
    for cell in notebook["cells"]:
        yield clean_text(cell.get("source"))
        tags = cell.get("metadata", {}).get("tags", [])
        if cell.get("cell_type") != "code" or not isinstance(tags, list) or "report" not in tags:
            continue
        for output in cell.get("outputs", []):
            kind = output.get("output_type")
            if kind == "stream" and output.get("name") == "stdout":
                yield clean_text(output.get("text"))
            elif kind in {"display_data", "execute_result"}:
                yield clean_text(output.get("data", {}).get("text/plain"))


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Use the report tag for aggregate text only. Accepted outputs are stdout and text/plain. "
        "Error outputs, stderr, other MIME entries and control characters are omitted. Stdout uses UTF-8.",
    )
    parser.add_argument("notebook", type=Path)
    args = parser.parse_args()
    try:
        sections = list(notebook_report(args.notebook))
    except (OSError, ValueError, AttributeError, KeyError, TypeError):
        parser.error("Could not read the notebook. Check that it is a valid .ipynb file.")
    sys.stdout.reconfigure(encoding="utf-8")
    for section in sections:
        if section:
            print(section.rstrip("\n"))


if __name__ == "__main__":
    main()
