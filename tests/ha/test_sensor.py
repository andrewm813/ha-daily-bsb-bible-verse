"""Integration tests; run with pytest-homeassistant-custom-component."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from homeassistant.config_entries import SOURCE_USER
from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)

from custom_components.daily_bible_verse.const import DOMAIN


async def test_sensors_created_with_expected_entity_ids(hass: HomeAssistant) -> None:
    """The two sensors appear as sensor.daily_bible_verse(_reference)."""
    entry = MockConfigEntry(domain=DOMAIN, title="Daily BSB Bible Verse", data={})
    entry.add_to_hass(hass)

    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    verse_state = hass.states.get("sensor.daily_bible_verse")
    reference_state = hass.states.get("sensor.daily_bible_verse_reference")
    assert verse_state is not None
    assert reference_state is not None
    assert verse_state.state not in (None, "", STATE_UNAVAILABLE)
    assert reference_state.state not in (None, "", STATE_UNAVAILABLE)

    # The two sensors describe the same verse from both sides.
    assert reference_state.state == verse_state.attributes["reference"]
    assert verse_state.state == reference_state.attributes["verse_text"]
    assert reference_state.attributes["translation"] == "Berean Standard Bible (BSB)"
    assert reference_state.state.endswith(
        f"{reference_state.attributes['chapter']}:{reference_state.attributes['verse']}"
    )
    for attributes in (verse_state.attributes, reference_state.attributes):
        assert attributes["book"]
        assert attributes["date"]
        assert attributes["pool_size"] > 366

    # Both entities belong to one device.
    entity_registry = er.async_get(hass)
    device_registry = dr.async_get(hass)
    verse_entity = entity_registry.async_get("sensor.daily_bible_verse")
    reference_entity = entity_registry.async_get("sensor.daily_bible_verse_reference")
    assert verse_entity is not None
    assert reference_entity is not None
    assert verse_entity.device_id is not None
    assert verse_entity.device_id == reference_entity.device_id
    device = device_registry.async_get(verse_entity.device_id)
    assert device is not None
    assert device.name == "Daily BSB Bible Verse"

    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()


async def test_config_flow_creates_single_entry(hass: HomeAssistant) -> None:
    """The user flow creates one entry and refuses a second one."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert result["type"] == FlowResultType.FORM

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], user_input={}
    )
    assert result["type"] == FlowResultType.CREATE_ENTRY
    assert result["title"] == "Daily BSB Bible Verse"

    await hass.async_block_till_done()

    second = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert second["type"] == FlowResultType.ABORT
    assert second["reason"] == "single_instance_allowed"


async def test_verse_changes_at_local_midnight(
    hass: HomeAssistant, freezer: Any
) -> None:
    """At midnight the coordinator refreshes and both sensors change."""
    # Build the instants in Home Assistant's local time zone (whatever the
    # test runner is configured with), not UTC: the integration rolls over
    # at local midnight.
    local_tz = dt_util.now().tzinfo
    freezer.move_to(datetime(2026, 12, 8, 23, 59, tzinfo=local_tz))
    entry = MockConfigEntry(domain=DOMAIN, title="Daily BSB Bible Verse", data={})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    reference_state = hass.states.get("sensor.daily_bible_verse_reference")
    assert reference_state is not None
    assert reference_state.attributes["date"] == "2026-12-08"
    # Frozen vector for the bundled BSB pool (see tests/test_verses.py).
    assert reference_state.state == "Matthew 10:10"

    # Fire the time change first (PHACC compares the target against the
    # frozen clock to decide which timers are due). The midnight callback
    # refreshes for the date carried by the event, so the sensors roll over
    # to the new local day even though the frozen clock has not moved yet.
    after_midnight = datetime(2026, 12, 9, 0, 0, 5, tzinfo=local_tz)
    async_fire_time_changed(hass, after_midnight)
    freezer.move_to(after_midnight)
    await hass.async_block_till_done()

    reference_state = hass.states.get("sensor.daily_bible_verse_reference")
    verse_state = hass.states.get("sensor.daily_bible_verse")
    assert reference_state is not None
    assert verse_state is not None
    assert reference_state.attributes["date"] == "2026-12-09"
    assert reference_state.state == "Numbers 30:2"
    assert verse_state.attributes["reference"] == "Numbers 30:2"

    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
