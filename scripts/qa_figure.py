#!/usr/bin/env python3
"""Inspect an exported figure PDF: page size, fonts, text sizes."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figkit  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--min-pt", type=float, default=5.0)
    args = parser.parse_args()
    report = figkit.inspect_pdf(args.pdf, min_pt=args.min_pt)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if report["below_minimum"]:
        raise SystemExit(f"Text below {args.min_pt} pt")


if __name__ == "__main__":
    main()
