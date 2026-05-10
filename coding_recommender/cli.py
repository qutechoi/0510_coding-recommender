"""Command-line interface for the coding recommendation bot."""

from __future__ import annotations

import argparse
import datetime as _dt
import sys
from typing import List, Optional, Sequence

from coding_recommender.data import RECOMMENDATIONS
from coding_recommender.recommender import (
    CATEGORIES,
    DIFFICULTIES,
    Recommendation,
    daily_pick,
    filter_items,
)


def _parse_date(value: str) -> _dt.date:
    try:
        return _dt.datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            f"invalid date {value!r}, expected YYYY-MM-DD"
        ) from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="coding-recommender",
        description="Today's Coding Recommendation Bot — pick a coding project to work on.",
    )
    sub = parser.add_subparsers(dest="command")

    today = sub.add_parser(
        "today",
        help="Show today's recommendation (deterministic for the date).",
    )
    today.add_argument("--date", type=_parse_date, help="Override date (YYYY-MM-DD).")
    today.add_argument("--seed", type=int, help="Override seed (takes precedence over date).")
    today.add_argument("--category", choices=CATEGORIES, help="Filter by category.")
    today.add_argument("--difficulty", choices=DIFFICULTIES, help="Filter by difficulty.")

    random_cmd = sub.add_parser(
        "random",
        help="Show a random recommendation (non-deterministic).",
    )
    random_cmd.add_argument("--seed", type=int, help="Optional seed for reproducibility.")
    random_cmd.add_argument("--category", choices=CATEGORIES, help="Filter by category.")
    random_cmd.add_argument(
        "--difficulty", choices=DIFFICULTIES, help="Filter by difficulty."
    )

    list_cmd = sub.add_parser("list", help="List all recommendations matching filters.")
    list_cmd.add_argument("--category", choices=CATEGORIES, help="Filter by category.")
    list_cmd.add_argument(
        "--difficulty", choices=DIFFICULTIES, help="Filter by difficulty."
    )

    sub.add_parser("categories", help="List available categories.")
    sub.add_parser("difficulties", help="List available difficulties.")
    sub.add_parser("count", help="Print the total number of recommendations.")

    return parser


def _print_one(rec: Recommendation) -> None:
    print(rec.format())


def _print_many(recs: List[Recommendation]) -> None:
    if not recs:
        print("(no recommendations match the filters)")
        return
    for i, rec in enumerate(recs, 1):
        print(f"[{i:>2}] {rec.title}  —  {rec.category}/{rec.difficulty}  (~{rec.hours}h)")
        print(f"     {rec.description}")


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command in (None, "today"):
        date = getattr(args, "date", None)
        seed = getattr(args, "seed", None)
        category = getattr(args, "category", None)
        difficulty = getattr(args, "difficulty", None)
        try:
            rec = daily_pick(
                RECOMMENDATIONS,
                date=date,
                seed=seed,
                category=category,
                difficulty=difficulty,
            )
        except LookupError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        header_date = (date or _dt.date.today()).isoformat()
        print(f"Today's coding recommendation ({header_date}):\n")
        _print_one(rec)
        return 0

    if args.command == "random":
        import random as _random

        seed = args.seed if args.seed is not None else _random.randrange(2**31)
        try:
            rec = daily_pick(
                RECOMMENDATIONS,
                seed=seed,
                category=args.category,
                difficulty=args.difficulty,
            )
        except LookupError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        print(f"Random recommendation (seed={seed}):\n")
        _print_one(rec)
        return 0

    if args.command == "list":
        recs = filter_items(
            RECOMMENDATIONS, category=args.category, difficulty=args.difficulty
        )
        _print_many(recs)
        return 0

    if args.command == "categories":
        for c in CATEGORIES:
            print(c)
        return 0

    if args.command == "difficulties":
        for d in DIFFICULTIES:
            print(d)
        return 0

    if args.command == "count":
        print(len(RECOMMENDATIONS))
        return 0

    parser.error(f"unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    sys.exit(main())
