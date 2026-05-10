"""Core recommendation logic."""

from __future__ import annotations

import datetime as _dt
import random
from dataclasses import dataclass, field
from typing import Iterable, List, Optional, Sequence, Tuple

CATEGORIES: Tuple[str, ...] = ("automation", "web", "ai", "data", "games", "tooling")
DIFFICULTIES: Tuple[str, ...] = ("easy", "medium", "hard")


@dataclass(frozen=True)
class Recommendation:
    title: str
    category: str
    difficulty: str
    hours: int
    description: str
    tags: Tuple[str, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        if self.category not in CATEGORIES:
            raise ValueError(f"unknown category: {self.category!r}")
        if self.difficulty not in DIFFICULTIES:
            raise ValueError(f"unknown difficulty: {self.difficulty!r}")
        if self.hours <= 0:
            raise ValueError("hours must be positive")

    def format(self) -> str:
        tags = f"  [{', '.join(self.tags)}]" if self.tags else ""
        return (
            f"{self.title}\n"
            f"  category   : {self.category}\n"
            f"  difficulty : {self.difficulty}\n"
            f"  est. hours : {self.hours}\n"
            f"  about      : {self.description}{tags}"
        )


def list_categories() -> Tuple[str, ...]:
    return CATEGORIES


def list_difficulties() -> Tuple[str, ...]:
    return DIFFICULTIES


def filter_items(
    items: Iterable[Recommendation],
    *,
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
) -> List[Recommendation]:
    """Return items matching the (optional) category and difficulty filters."""
    if category is not None and category not in CATEGORIES:
        raise ValueError(f"unknown category: {category!r}")
    if difficulty is not None and difficulty not in DIFFICULTIES:
        raise ValueError(f"unknown difficulty: {difficulty!r}")

    result: List[Recommendation] = []
    for item in items:
        if category is not None and item.category != category:
            continue
        if difficulty is not None and item.difficulty != difficulty:
            continue
        result.append(item)
    return result


def _date_seed(date: _dt.date) -> int:
    return date.toordinal()


def daily_pick(
    items: Sequence[Recommendation],
    *,
    date: Optional[_dt.date] = None,
    seed: Optional[int] = None,
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
) -> Recommendation:
    """Pick a single recommendation deterministically.

    - If ``seed`` is given, use it directly.
    - Otherwise, derive a seed from ``date`` (defaulting to today). Same date and
      same filters yield the same pick — perfect for "today's recommendation."
    """
    pool = filter_items(items, category=category, difficulty=difficulty)
    if not pool:
        raise LookupError("no recommendations match the given filters")

    if seed is None:
        the_date = date or _dt.date.today()
        seed = _date_seed(the_date)

    rng = random.Random(seed)
    sorted_pool = sorted(pool, key=lambda r: (r.category, r.difficulty, r.title))
    return rng.choice(sorted_pool)
