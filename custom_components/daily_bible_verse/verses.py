"""Berean Standard Bible verse pool and no-repeat-in-a-year selection.

This module intentionally has no Home Assistant imports so the verse pool
and the selection algorithm can be unit-tested with plain Python.

Selection guarantee
-------------------
For each calendar year the whole pool is placed in a deterministic,
seeded permutation.  The verse for a date is ``permutation[day_of_year - 1]``.
A permutation contains every verse exactly once, so no verse can repeat
within the same calendar year.  The permutation is generated with a small
self-contained SplitMix64 PRNG (seeded from SHA-256 of the year) instead of
``random.shuffle`` so the sequence does not depend on the Python version's
``random`` implementation details.

Verse pool
----------
The bundled ``verses.tsv`` is the complete BSB text in Bible order
(31,086 verses with text; see ``scripts/build_verses.py``).  At load time
the pool is reduced to verses that can stand alone as a daily verse:

* verses with no text in the source are skipped,
* a verse whose text is identical to an earlier verse (e.g. parallel
  passages in Chronicles) is skipped, keeping the first reference, so the
  verse *text* itself cannot repeat either, and
* verses that are fragments cut off mid-sentence by the verse division --
  i.e. they do not end in terminal punctuation such as ``.``, ``?`` or
  ``!`` -- are skipped.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path

DATA_FILE = Path(__file__).parent / "verses.tsv"

_REFERENCE_RE = re.compile(r"^(?P<book>.+) (?P<chapter>\d+):(?P<verse>\d+)$")

# Characters a complete sentence/verse can end with (allowing a closing
# quote/bracket after the punctuation, e.g. ``... earth."``).
_TERMINAL_PUNCTUATION = frozenset('.?!"\u201d\u2019)]}')


@dataclass(frozen=True, slots=True)
class BibleVerse:
    """A single BSB verse."""

    reference: str
    text: str
    book: str
    chapter: int
    verse: int

    @classmethod
    def from_reference_and_text(cls, reference: str, text: str) -> BibleVerse:
        """Create a verse, parsing book/chapter/verse out of the reference."""
        match = _REFERENCE_RE.match(reference)
        if match is None:
            raise ValueError(f"Cannot parse Bible reference: {reference!r}")
        return cls(
            reference=reference,
            text=text,
            book=match.group("book"),
            chapter=int(match.group("chapter")),
            verse=int(match.group("verse")),
        )


def _is_complete_verse(text: str) -> bool:
    """Return True if *text* ends like a complete sentence, not a fragment."""
    return bool(text) and text[-1] in _TERMINAL_PUNCTUATION


def load_verse_pool(path: Path = DATA_FILE) -> tuple[BibleVerse, ...]:
    """Load the bundled BSB text and return the daily-verse pool.

    The file is tab-separated ``reference<TAB>text`` lines in Bible order.
    Duplicates (by text) and mid-sentence fragments are removed, see the
    module docstring.
    """
    pool: list[BibleVerse] = []
    seen_texts: set[str] = set()

    for line in path.read_text(encoding="utf-8").splitlines():
        reference, separator, text = line.partition("\t")
        if not separator:
            continue
        reference = reference.strip()
        # Normalise any run of whitespace inside the verse text to one space.
        text = " ".join(text.split())
        if not reference or not text:
            continue
        if text in seen_texts:
            continue
        if not _is_complete_verse(text):
            continue
        seen_texts.add(text)
        pool.append(BibleVerse.from_reference_and_text(reference, text))

    if not pool:
        raise ValueError(f"No Bible verses found in {path}")
    return tuple(pool)


_MASK64 = (1 << 64) - 1


class _SplitMix64:
    """Minimal deterministic 64-bit PRNG (SplitMix64)."""

    def __init__(self, seed: int) -> None:
        self._state = seed & _MASK64

    def next_u64(self) -> int:
        self._state = (self._state + 0x9E3779B97F4A7C15) & _MASK64
        z = self._state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & _MASK64
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & _MASK64
        return z ^ (z >> 31)

    def randbelow(self, n: int) -> int:
        """Uniform integer in ``range(n)`` using rejection sampling."""
        if n <= 0:
            raise ValueError("n must be positive")
        # Largest multiple of n that fits in 64 bits; rejecting values
        # at/above it avoids modulo bias.
        limit = ((1 << 64) // n) * n
        while True:
            value = self.next_u64()
            if value < limit:
                return value % n


def yearly_order(pool_size: int, year: int) -> list[int]:
    """Return the deterministic permutation of ``range(pool_size)`` for *year*."""
    seed = int.from_bytes(
        hashlib.sha256(f"daily-bible-verse:{year}".encode()).digest()[:8],
        "big",
    )
    rng = _SplitMix64(seed)
    order = list(range(pool_size))
    # Fisher-Yates shuffle driven by the seeded PRNG.
    for i in range(pool_size - 1, 0, -1):
        j = rng.randbelow(i + 1)
        order[i], order[j] = order[j], order[i]
    return order


class DailyVerseSelector:
    """Selects the verse for a date, caching the current year's order."""

    def __init__(self, pool: tuple[BibleVerse, ...]) -> None:
        if not pool:
            raise ValueError("Verse pool must not be empty")
        self._pool = pool
        self._cached_year: int | None = None
        self._cached_order: list[int] = []

    @property
    def pool(self) -> tuple[BibleVerse, ...]:
        return self._pool

    def verse_for_date(self, day: date) -> BibleVerse:
        """Return the verse for *day*; no repeats within its calendar year."""
        if day.year != self._cached_year:
            self._cached_order = yearly_order(len(self._pool), day.year)
            self._cached_year = day.year
        day_of_year = day.timetuple().tm_yday  # 1..365 (366 in a leap year)
        return self._pool[self._cached_order[day_of_year - 1]]


def verse_for_date(pool: tuple[BibleVerse, ...], day: date) -> BibleVerse:
    """Convenience one-shot version of :meth:`DailyVerseSelector.verse_for_date`."""
    return DailyVerseSelector(pool).verse_for_date(day)
