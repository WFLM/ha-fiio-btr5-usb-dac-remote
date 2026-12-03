from __future__ import annotations

from datetime import timedelta

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import gaia
from .const import DOMAIN
from .entity import Btr5Entity

SCAN_INTERVAL = timedelta(seconds=3)

_CONNECTION_STATUS_ONE_TIME = "one_time"
_CONNECTION_STATUS_OPTIONS = [
    _CONNECTION_STATUS_ONE_TIME,
    gaia.PersistentConnection.STATUS_DISCONNECTED,
    gaia.PersistentConnection.STATUS_CONNECTING,
    gaia.PersistentConnection.STATUS_CONNECTED,
]


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    entity_registry = er.async_get(hass)
    legacy_battery_entity_id = entity_registry.async_get_entity_id(
        "sensor", DOMAIN, f"{entry.entry_id}_battery"
    )
    if legacy_battery_entity_id is not None:
        entity_registry.async_remove(legacy_battery_entity_id)

    async_add_entities([Btr5ConnectionStatusSensor(entry, hass.data[DOMAIN][entry.entry_id])])


class Btr5ConnectionStatusSensor(Btr5Entity, SensorEntity):
    """Stay Connected's connection state, polled: see PersistentConnection."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = _CONNECTION_STATUS_OPTIONS
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_icon = "mdi:bluetooth-transfer"
    _attr_translation_key = "connection_status"

    def __init__(self, entry: ConfigEntry, data: dict) -> None:
        super().__init__(entry, "connection_status", "Connection Status")
        # Kept after the entry unloads, when hass.data no longer has it.
        self._data = data

    @property
    def native_value(self) -> str:
        persistent = self._data.get("persistent")
        # Stopped: Stay Connected is off, and the link is about to close.
        if persistent is None or persistent.stopped:
            return _CONNECTION_STATUS_ONE_TIME
        return persistent.status
