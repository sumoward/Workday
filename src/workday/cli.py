"""Command-line interface for the word ladder solver."""

import argparse
import logging
import sys
from collections.abc import Sequence
from pathlib import Path

from .solver import find_ladder, load_dictionary

logger = logging.getLogger(__name__)


def _print_result(result: str) -> None:
    try:
        print(result)
    except UnicodeEncodeError:
        encoding = sys.stdout.encoding or "ascii"
        print(result.encode(encoding, errors="backslashreplace").decode(encoding))


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="workday",
        description="Find a shortest word ladder using a text dictionary.",
    )
    parser.add_argument("dictionary", type=Path, help="path to a file with one word per line")
    parser.add_argument("start", help="starting word")
    parser.add_argument("end", help="ending word")
    parser.add_argument(
        "--encoding",
        choices=("utf-8", "latin-1"),
        default="utf-8",
        help="dictionary encoding (default: %(default)s)",
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="log dictionary details")
    args = parser.parse_args(argv)
    logging.basicConfig(
        level=logging.INFO if args.verbose else logging.WARNING,
        format="%(levelname)s: %(message)s",
    )

    try:
        words = load_dictionary(args.dictionary, encoding=args.encoding)
    except (OSError, UnicodeError) as error:
        parser.error(f"could not read dictionary {args.dictionary}: {error}")

    logger.info("Loaded %d unique words from %s", len(words), args.dictionary)
    try:
        ladder = find_ladder(words, args.start, args.end)
    except ValueError as error:
        parser.error(str(error))

    if ladder is None:
        _print_result(f"No path found from {args.start!r} to {args.end!r}.")
        return 1
    _print_result(" -> ".join(ladder))
    return 0
