#!/usr/bin/env python3
"""Command-line interface for the Elder Futhark transliterator.

Usage:
    python cli.py Microsoft Apple        # transliterate the arguments
    echo "cast the bones" | python cli.py   # or read from stdin
    python cli.py --legend Odin          # also print the rune legend
"""
from __future__ import annotations

import argparse
import sys

from futhark import transliterate, annotate


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")   # runes need UTF-8 on legacy consoles
    except Exception:
        pass

    parser = argparse.ArgumentParser(description="Render English text in the Elder Futhark, by sound.")
    parser.add_argument("words", nargs="*", help="text to transliterate (omit to read stdin)")
    parser.add_argument("--legend", action="store_true", help="also print the rune -> name legend")
    args = parser.parse_args(argv)

    text = " ".join(args.words) if args.words else sys.stdin.read().strip()
    if not text:
        parser.print_help()
        return 1

    if args.legend:
        result = annotate(text)
        print(result["runes"])
        print("\nlegend:")
        for rune, name in result["legend"].items():
            print(f"  {rune}  {name}")
    else:
        print(transliterate(text))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
