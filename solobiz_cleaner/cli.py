"""CLI entrypoint for SoloBiz Bill Cleaner."""

from __future__ import annotations

import argparse
import dataclasses
import json
from pathlib import Path

from solobiz_cleaner.parser import clean_bill_csv


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="solobiz-cleaner",
        description="Offline WeChat/Alipay/Generic CSV bill cleaner & deduplicator.",
    )
    parser.add_argument("--input", "-i", type=Path, required=True, help="Input CSV file")
    parser.add_argument("--output", "-o", type=Path, required=True, help="Output cleaned CSV file")
    parser.add_argument("--rules", "-r", type=Path, default=None, help="Optional custom rules JSON")
    args = parser.parse_args(argv)

    summary = clean_bill_csv(args.input, args.output, rules_path=args.rules)
    print(json.dumps(dataclasses.asdict(summary), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
