"""Sensors for Daily Bible Verse.

Two sensors are created:

* ``sensor.daily_bible_verse`` -- state is the verse text
* ``sensor.daily_bible_verse_reference`` -- state is e.g. ``Genesis 1:1``

Both carry the other value (and book/chapter/verse, date and pool size)
as attributes so dashboard cards and templates only need one lookup.
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, TRANSLATION_ABBREVIATION, TRANSLATION_NAME
from .coordinator import DailyBibleVerseCoordinator, DailyVerseData


class _DailyBibleVerseSensorBase(
    CoordinatorEntity[DailyBibleVerseCoordinator], SensorEntity
):
    """Shared behaviour for the two Daily Bible Verse sensors."""

    _attr_has_entity_name = False

    def __init__(self, coordinator: DailyBibleVerseCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, DOMAIN)},
            name="Daily BSB Bible Verse",
            manufacturer="Berean Bible Translation Committee",
            model=f"{TRANSLATION_NAME} ({TRANSLATION_ABBREVIATION})",
        )
        # Preserve the established entity IDs across Home Assistant versions.
        # Older HA uses _attr_suggested_object_id (set by subclasses); newer
        # HA derives the suggested object ID from entity_id itself when it
        # is set before the entity is added, and otherwise prefixes the
        # device name. Setting both keeps sensor.daily_bible_verse and
        # sensor.daily_bible_verse_reference stable.
        suggested = getattr(self, "_attr_suggested_object_id", None)
        if suggested:
            self.entity_id = f"sensor.{suggested}"

    @property
    def _data(self) -> DailyVerseData | None:
        return self.coordinator.data

    def _common_attributes(self) -> dict[str, Any]:
        data = self._data
        if data is None:
            return {}
        verse = data.verse
        return {
            "reference": verse.reference,
            "verse_text": verse.text,
            "book": verse.book,
            "chapter": verse.chapter,
            "verse": verse.verse,
            "translation": f"{TRANSLATION_NAME} ({TRANSLATION_ABBREVIATION})",
            "date": data.date.isoformat(),
            "day_of_year": data.day_of_year,
            "pool_size": data.pool_size,
        }


class DailyBibleVerseSensor(_DailyBibleVerseSensorBase):
    """Sensor whose state is today's verse text."""

    _attr_name = "Daily Bible Verse"
    _attr_suggested_object_id = "daily_bible_verse"
    _attr_unique_id = f"{DOMAIN}_verse"
    _attr_icon = "mdi-book-open-variant"

    @property
    def native_value(self) -> str | None:
        data = self._data
        return data.verse.text if data is not None else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return self._common_attributes()


class DailyBibleVerseReferenceSensor(_DailyBibleVerseSensorBase):
    """Sensor whose state is where today's verse comes from."""

    _attr_name = "Daily Bible Verse Reference"
    _attr_suggested_object_id = "daily_bible_verse_reference"
    _attr_unique_id = f"{DOMAIN}_reference"
    _attr_icon = "mdi-book-open-page-variant"

    @property
    def native_value(self) -> str | None:
        data = self._data
        return data.verse.reference if data is not None else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return self._common_attributes()


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Daily Bible Verse sensors from a config entry."""
    coordinator: DailyBibleVerseCoordinator = entry.runtime_data
    async_add_entities(
        [
            DailyBibleVerseSensor(coordinator),
            DailyBibleVerseReferenceSensor(coordinator),
        ]
    )
