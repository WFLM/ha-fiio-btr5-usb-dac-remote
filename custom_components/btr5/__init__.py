from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers.event import async_track_time_interval

from . import gaia
from .const import BATTERY_POLL_INTERVAL_MINUTES, DEFAULT_TIMEOUT, DOMAIN

_LOGGER = logging.getLogger(__name__)

PLATFORMS = ["button", "number", "sensor", "switch"]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    hass.data.setdefault(DOMAIN, {})
    data = hass.data[DOMAIN][entry.entry_id] = {"lock": asyncio.Lock()}

    # Home Assistant doesn't unload entries when it stops, so a retry loop
    # is ended here.
    @callback
    def _stop_reconnecting(_event: Event) -> None:
        if (persistent := data.get("persistent")) is not None:
            persistent.stop()

    async def _async_check_connection(_now: datetime) -> None:
        """Read the battery over the Stay Connected link, if it's on."""
        async with data["lock"]:
            if (persistent := data.get("persistent")) is None:
                return
            try:
                await hass.async_add_executor_job(
                    gaia.read_battery_over_held_link, persistent, DEFAULT_TIMEOUT
                )
            except gaia.GaiaError as exc:
                # Usually the BTR5 is off or out of range: not worth an error.
                _LOGGER.debug("BTR5 %s connection check failed: %s", entry.data["mac"], exc)

    entry.async_on_unload(hass.bus.async_listen(EVENT_HOMEASSISTANT_STOP, _stop_reconnecting))
    entry.async_on_unload(
        async_track_time_interval(
            hass,
            _async_check_connection,
            timedelta(minutes=BATTERY_POLL_INTERVAL_MINUTES),
            cancel_on_shutdown=True,
        )
    )
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok
