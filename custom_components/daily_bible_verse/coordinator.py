"""Coordinator that serves the verse for the current local date."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import date

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util

from .verses import BibleVerse, DailyVerseSelector, load_verse_pool


@dataclass(frozen=True, slots=True)
class DailyVerseData:
    """The verse selected for one local date."""

    verse: BibleVerse
    date: date
    pool_size: int

    @property
    def day_of_year(self) -> int:
        return self.date.timetuple().tm_yday


class DailyBibleVerseCoordinator(DataUpdateCoordinator[DailyVerseData]):
    """Computes today's verse from the bundled BSB text.

    The data is deterministic for a given date (see ``verses.py``), so the
    coordinator only needs to refresh at local midnight; ``__init__``
    schedules that refresh.
    """

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass,
            logger=logging.getLogger(__name__),
            name="Daily BSB Bible Verse",
            config_entry=entry,
        )
        self._selector: DailyVerseSelector | None = None

    async def _ensure_selector(self) -> DailyVerseSelector:
        if self._selector is None:
            pool = await self.hass.async_add_executor_job(load_verse_pool)
            self._selector = DailyVerseSelector(pool)
        return self._selector

    @staticmethod
    def _data_for_date(selector: DailyVerseSelector, day: date) -> DailyVerseData:
        return DailyVerseData(
            verse=selector.verse_for_date(day),
            date=day,
            pool_size=len(selector.pool),
        )

    async def _async_update_data(self) -> DailyVerseData:
        selector = await self._ensure_selector()
        return self._data_for_date(selector, dt_util.now().date())

    async def async_update_for_date(self, day: date) -> None:
        """Refresh the sensors with the verse for *day* (local midnight)."""
        selector = await self._ensure_selector()
        self.async_set_updated_data(self._data_for_date(selector, day))
