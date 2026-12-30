"""Sanity checks before a downloaded file replaces the committed one.

A short or broken download must never wipe the dataset, so every file has a minimum size.
Usage: python3 scripts/validate.py <dir>
"""
import csv
import json
import sys
from pathlib import Path

# file -> minimum number of entries
MIN = {
    "disposable-email-mx.txt": 20,
    "disposable-email-mx.json": 20,
    "role-prefixes.txt": 20,
    "role-prefixes.json": 20,
    "smtp-bounce-codes.json": 10,
    "enhanced-status-codes.json": 4,
    "bounce-signatures.json": 3,
    "spf-services.json": 30,
    "spf-services.csv": 30,
    "dkim-services.json": 15,
}


def count(path: Path) -> int:
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".txt":
        return len([line for line in text.splitlines() if line.strip()])
    if path.suffix == ".csv":
        return max(0, len(list(csv.reader(text.splitlines()))) - 1)
    data = json.loads(text)
    if isinstance(data, list):
        return len(data)
    for key in ("hosts", "services", "strong"):
        if key in data:
            return len(data[key])
    return len(data)


def main(folder: str) -> None:
    files = sorted(Path(folder).iterdir())
    if not files:
        sys.exit("nothing downloaded")
    for f in files:
        need = MIN.get(f.name)
        if need is None:
            sys.exit(f"unexpected file: {f.name}")
        n = count(f)
        if n < need:
            sys.exit(f"{f.name}: only {n} entries (expected at least {need}); not updating")
        print(f"{f.name}: {n} entries")


if __name__ == "__main__":
    main(sys.argv[1])
