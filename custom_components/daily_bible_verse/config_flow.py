"""Config flow for Daily BSB Bible Verse.

There is nothing to configure: the bundled Berean Standard Bible text is
used offline, one verse is chosen per local date, and only a single
config entry (one pair of sensors) is allowed.
"""

from __future__ import annotations

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

from .const import DOMAIN


class DailyBibleVerseConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Daily Bible Verse."""

    VERSION = 1

    async def async_step_user(self, user_input: dict | None = None) -> ConfigFlowResult:
        """Handle the initial step: confirm adding the two sensors."""
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")

        if user_input is not None:
            return self.async_create_entry(title="Daily BSB Bible Verse", data={})

        return self.async_show_form(step_id="user", data_schema=vol.Schema({}))
