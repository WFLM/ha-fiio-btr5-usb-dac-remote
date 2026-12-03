from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    DEFAULT_DEBOUNCE_SECONDS,
    DEFAULT_STEP_SIZE,
    MAX_DEBOUNCE_SECONDS,
    MAX_STEP_SIZE,
    MIN_DEBOUNCE_SECONDS,
    MIN_STEP_SIZE,
)
from .entity import Btr5Entity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([Btr5StepSizeNumber(entry), Btr5DebounceSecondsNumber(entry)])


class _Btr5ConfigNumber(Btr5Entity, NumberEntity):
    _attr_entity_category = EntityCategory.CONFIG
    _attr_mode = NumberMode.BOX

    _key: str
    _default: float

    def __init__(self, entry: ConfigEntry, name: str) -> None:
        super().__init__(entry, self._key, name)
        self._entry = entry

    @property
    def native_value(self) -> float:
        return self._entry.options.get(self._key, self._default)

    def _coerce(self, value: float) -> float | int:
        return value

    async def async_set_native_value(self, value: float) -> None:
        self.hass.config_entries.async_update_entry(
            self._entry, options={**self._entry.options, self._key: self._coerce(value)}
        )
        self.async_write_ha_state()


class Btr5StepSizeNumber(_Btr5ConfigNumber):
    _key = "step_size"
    _default = DEFAULT_STEP_SIZE
    _attr_native_min_value = MIN_STEP_SIZE
    _attr_native_max_value = MAX_STEP_SIZE
    _attr_native_step = 1
    _attr_icon = "mdi:stairs"

    def __init__(self, entry: ConfigEntry) -> None:
        super().__init__(entry, "Step Size")

    def _coerce(self, value: float) -> int:
        # number.set_value doesn't enforce the step of 1.
        return round(value)


class Btr5DebounceSecondsNumber(_Btr5ConfigNumber):
    _key = "debounce_seconds"
    _default = DEFAULT_DEBOUNCE_SECONDS
    _attr_native_min_value = MIN_DEBOUNCE_SECONDS
    _attr_native_max_value = MAX_DEBOUNCE_SECONDS
    _attr_native_step = 0.1
    _attr_native_unit_of_measurement = "s"
    _attr_icon = "mdi:timer-outline"

    def __init__(self, entry: ConfigEntry) -> None:
        super().__init__(entry, "Debounce Window")
