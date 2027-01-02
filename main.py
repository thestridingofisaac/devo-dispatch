"""
main.py — CLI entry point for Devo Dispatch draft generator.

Usage:
    python main.py [--date YYYY-MM-DD] [--output PATH] [--no-open]

    --date    Sunday to generate for (default: next Sunday)
    --output  Output file path (default: dispatch_YYYY-MM-DD.html in cwd)
    --no-open Don't open the finished page in the browser
"""

import argparse
import sys
import webbrowser
from datetime import date, timedelta
from pathlib import Path

from generator.draft import generate_draft


def next_sunday(from_date: date = None) -> date:
    """Return the next Sunday on or after from_date (defaults to today)."""
    d = from_date or date.today()
    days_ahead = (6 - d.weekday()) % 7  # weekday(): Mon=0, Sun=6
    if days_ahead == 0:
        return d
    return d + timedelta(days=days_ahead)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate a Devo Dispatch post, ready to paste into Substack, for a given Sunday."
    )
    parser.add_argument(
        "--date",
        metavar="YYYY-MM-DD",
        help="Sunday to generate for (default: next Sunday)",
    )
    parser.add_argument(
        "--output",
        metavar="PATH",
        help="Output file path (default: dispatch_YYYY-MM-DD.html in current directory)",
    )
    parser.add_argument(
        "--no-open",
        action="store_true",
        help="Don't open the finished page in the browser",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    # --- Resolve target date ---
    if args.date:
        try:
            target = date.fromisoformat(args.date)
        except ValueError:
            print(f"Error: '{args.date}' is not a valid date. Use YYYY-MM-DD format.", file=sys.stderr)
            sys.exit(1)
        if target.weekday() != 6:
            print(
                f"Warning: {target} is not a Sunday "
                f"(it is a {target.strftime('%A')}). Proceeding anyway.",
                file=sys.stderr,
            )
    else:
        target = next_sunday()
        print(f"No date specified — generating for next Sunday: {target}")

    # --- Resolve output path ---
    if args.output:
        output_path = Path(args.output)
    else:
        output_path = Path(f"dispatch_{target}.html")

    # --- Generate ---
    print(f"Generating draft for {target}…")
    try:
        draft = generate_draft(target)
    except Exception as e:
        print(f"Error generating draft: {e}", file=sys.stderr)
        sys.exit(1)

    output_path.write_text(draft, encoding="utf-8")
    print(f"Draft written to: {output_path.resolve()}")
    if not args.no_open:
        webbrowser.open(output_path.resolve().as_uri())


if __name__ == "__main__":
    main()
