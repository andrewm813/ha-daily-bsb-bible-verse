"""Daily BSB Bible Verse integration for Home Assistant.

Provides two sensors (Berean Standard Bible, BSB):

* ``sensor.daily_bible_verse`` -- the verse text for the current local date
* ``sensor.daily_bible_verse_reference`` -- where that verse comes from

The verse changes at local midnight (Home Assistant's configured time
zone) and never repeats within a calendar year; see ``verses.py``.
"""

from __future__ import annotations

from datetime import datetime

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.event import async_track_time_change

from .coordinator import DailyBibleVerseCoordinator

PLATFORMS: list[Platform] = [Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Daily Bible Verse from a config entry."""
    coordinator = DailyBibleVerseCoordinator(hass, entry)
    # Loads the bundled BSB text (in the executor) and selects today's verse.
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator

    async def _refresh_at_midnight(now: datetime) -> None:
        # Use the date from the midnight event itself rather than re-reading
        # the clock: Home Assistant may run this coroutine eagerly, and the
        # event time is by definition the new local day.
        await coordinator.async_update_for_date(now.date())

    entry.async_on_unload(
        async_track_time_change(hass, _refresh_at_midnight, hour=0, minute=0, second=0)
    )

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
