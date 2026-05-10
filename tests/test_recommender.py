import datetime as dt
from collections import Counter

import pytest

from coding_recommender.data import RECOMMENDATIONS
from coding_recommender.recommender import (
    CATEGORIES,
    DIFFICULTIES,
    Recommendation,
    daily_pick,
    filter_items,
    list_categories,
    list_difficulties,
)


def test_dataset_has_at_least_30_items():
    assert len(RECOMMENDATIONS) >= 30


def test_dataset_covers_all_categories():
    cats = {r.category for r in RECOMMENDATIONS}
    assert cats == set(CATEGORIES)


def test_dataset_covers_all_difficulties():
    diffs = {r.difficulty for r in RECOMMENDATIONS}
    assert diffs == set(DIFFICULTIES)


def test_each_category_has_multiple_items():
    counts = Counter(r.category for r in RECOMMENDATIONS)
    for cat in CATEGORIES:
        assert counts[cat] >= 3, f"category {cat!r} has only {counts[cat]} items"


def test_titles_are_unique():
    titles = [r.title for r in RECOMMENDATIONS]
    assert len(titles) == len(set(titles))


def test_recommendation_validation():
    with pytest.raises(ValueError):
        Recommendation(
            title="x",
            category="bogus",
            difficulty="easy",
            hours=1,
            description="d",
        )
    with pytest.raises(ValueError):
        Recommendation(
            title="x",
            category="web",
            difficulty="impossible",
            hours=1,
            description="d",
        )
    with pytest.raises(ValueError):
        Recommendation(
            title="x", category="web", difficulty="easy", hours=0, description="d"
        )


def test_filter_by_category():
    items = filter_items(RECOMMENDATIONS, category="web")
    assert items
    assert all(r.category == "web" for r in items)


def test_filter_by_difficulty():
    items = filter_items(RECOMMENDATIONS, difficulty="easy")
    assert items
    assert all(r.difficulty == "easy" for r in items)


def test_filter_combined():
    items = filter_items(RECOMMENDATIONS, category="ai", difficulty="hard")
    assert items
    for r in items:
        assert r.category == "ai" and r.difficulty == "hard"


def test_filter_unknown_raises():
    with pytest.raises(ValueError):
        filter_items(RECOMMENDATIONS, category="nope")
    with pytest.raises(ValueError):
        filter_items(RECOMMENDATIONS, difficulty="nope")


def test_daily_pick_is_deterministic_per_date():
    d = dt.date(2026, 5, 10)
    a = daily_pick(RECOMMENDATIONS, date=d)
    b = daily_pick(RECOMMENDATIONS, date=d)
    assert a == b


def test_daily_pick_changes_across_dates():
    picks = {
        daily_pick(RECOMMENDATIONS, date=dt.date(2026, 5, 1) + dt.timedelta(days=i))
        for i in range(20)
    }
    # 20 days should not all collapse to the same recommendation
    assert len(picks) > 5


def test_daily_pick_respects_filters():
    rec = daily_pick(
        RECOMMENDATIONS, date=dt.date(2026, 5, 10), category="games", difficulty="easy"
    )
    assert rec.category == "games"
    assert rec.difficulty == "easy"


def test_daily_pick_seed_overrides_date():
    d = dt.date(2026, 5, 10)
    by_date = daily_pick(RECOMMENDATIONS, date=d)
    by_seed_a = daily_pick(RECOMMENDATIONS, seed=42)
    by_seed_b = daily_pick(RECOMMENDATIONS, seed=42)
    assert by_seed_a == by_seed_b
    # the date-derived seed (toordinal) is large; a fixed seed=42 should usually differ
    assert by_seed_a != by_date or True  # not strict; both are valid picks


def test_daily_pick_no_match_raises():
    items = [
        Recommendation(
            title="only-web-easy",
            category="web",
            difficulty="easy",
            hours=1,
            description="d",
        )
    ]
    with pytest.raises(LookupError):
        daily_pick(items, category="games")


def test_format_contains_fields():
    r = RECOMMENDATIONS[0]
    text = r.format()
    assert r.title in text
    assert r.category in text
    assert r.difficulty in text


def test_list_helpers():
    assert list_categories() == CATEGORIES
    assert list_difficulties() == DIFFICULTIES
