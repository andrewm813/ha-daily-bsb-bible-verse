"""Tests for the verse pool / no-repeat selection (no Home Assistant needed).

Run with:  python3 -m pytest tests/test_verses.py
"""

from __future__ import annotations

import importlib.util
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
VERSES_MODULE_PATH = REPO_ROOT / "custom_components" / "daily_bible_verse" / "verses.py"

_spec = importlib.util.spec_from_file_location(
    "daily_bible_verse_verses", VERSES_MODULE_PATH
)
assert _spec is not None and _spec.loader is not None
verses = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = verses
_spec.loader.exec_module(verses)


def make_pool(size: int) -> tuple:
    return tuple(
        verses.BibleVerse.from_reference_and_text(
            f"Book {i + 1}:1", f"Verse number {i}."
        )
        for i in range(size)
    )


def test_parse_reference():
    verse = verses.BibleVerse.from_reference_and_text("1 Samuel 2:3", "Text.")
    assert (verse.book, verse.chapter, verse.verse) == ("1 Samuel", 2, 3)

    verse = verses.BibleVerse.from_reference_and_text("Psalm 119:101", "Text.")
    assert (verse.book, verse.chapter, verse.verse) == ("Psalm", 119, 101)

    with pytest.raises(ValueError):
        verses.BibleVerse.from_reference_and_text("Not a reference", "Text.")


def test_load_pool_filters_blanks_duplicates_and_fragments(tmp_path):
    data = tmp_path / "verses.tsv"
    data.write_text(
        "Genesis 1:1\tIn the beginning God created the heavens and the earth.\n"
        "Genesis 1:2\tNow the earth was formless and void.\n"
        # Duplicate text (parallel passage): keep only the first reference.
        "Example 1:1\tIn the beginning God created the heavens and the earth.\n"
        # Fragment cut off mid-sentence: excluded.
        "Genesis 2:10\tThere it branched into four headwaters:\n"
        # Blank in the source text: excluded.
        "Matthew 17:21\t\n"
        "John 11:35\tJesus wept.\n",
        encoding="utf-8",
    )
    pool = verses.load_verse_pool(data)
    assert [verse.reference for verse in pool] == [
        "Genesis 1:1",
        "Genesis 1:2",
        "John 11:35",
    ]


def test_yearly_order_is_a_permutation_and_stable():
    # Frozen vectors lock the PRNG/shuffle so an upgrade can never silently
    # reshuffle a year that is already in progress.
    assert verses.yearly_order(10, 2026) == [4, 9, 2, 5, 7, 0, 1, 8, 6, 3]
    assert verses.yearly_order(10, 2027) == [5, 1, 3, 4, 6, 0, 9, 8, 7, 2]
    for year in (2024, 2026, 2100):
        order = verses.yearly_order(400, year)
        assert sorted(order) == list(range(400))
        assert verses.yearly_order(400, year) == order


def test_no_repeat_within_calendar_year_including_leap_year():
    selector = verses.DailyVerseSelector(make_pool(500))
    for year, days in ((2026, 365), (2027, 365), (2028, 366)):
        start = date(year, 1, 1)
        references = [
            selector.verse_for_date(start + timedelta(days=offset)).reference
            for offset in range(days)
        ]
        assert len(set(references)) == days


def test_selector_is_deterministic_across_instances():
    pool = make_pool(500)
    day = date(2026, 12, 8)
    assert verses.DailyVerseSelector(pool).verse_for_date(day) == (
        verses.DailyVerseSelector(pool).verse_for_date(day)
    )


def test_bundled_bsb_pool_properties():
    pool = verses.load_verse_pool()
    # The complete-verse BSB pool is tens of thousands of verses, far more
    # than the 366 days a leap year can request.
    assert len(pool) > 366
    assert len(pool) == 26887
    # No repeated reference and no repeated text.
    assert len({verse.reference for verse in pool}) == len(pool)
    assert len({verse.text for verse in pool}) == len(pool)
    # Every pooled verse is a complete sentence.
    assert all(verse.text[-1] in '.?!"”’)]}' for verse in pool)
    # Spot-check the start/end of the canon and a famous short verse.
    references = {verse.reference for verse in pool}
    assert "Genesis 1:1" in references
    assert "Revelation 22:21" in references
    assert "John 11:35" in references
    # A mid-sentence fragment from Genesis is not pooled.
    assert "Genesis 1:17" not in references


def test_bundled_pool_never_repeats_in_a_year():
    selector = verses.DailyVerseSelector(verses.load_verse_pool())
    for year, days in ((2026, 365), (2028, 366)):
        start = date(year, 1, 1)
        references = [
            selector.verse_for_date(start + timedelta(days=offset)).reference
            for offset in range(days)
        ]
        assert len(set(references)) == days
