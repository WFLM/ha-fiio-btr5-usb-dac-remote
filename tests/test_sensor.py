from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_component import async_update_entity
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.btr5 import gaia
from custom_components.btr5.const import CONF_STAY_CONNECTED, DOMAIN


async def _setup_entry(hass, options=None):
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={"mac": "00:00:5E:00:53:01"},
        options={CONF_STAY_CONNECTED: False, **(options or {})},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)
    return entry


def _entity_id(hass, entry, key="connection_status"):
    entity_id = er.async_get(hass).async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_{key}")
    assert entity_id is not None
    return entity_id


async def test_connection_status_is_one_time_when_stay_connected_is_off(hass):
    entry = await _setup_entry(hass)

    state = hass.states.get(_entity_id(hass, entry))
    assert state is not None
    assert state.state == "one_time"
    assert state.attributes["device_class"] == "enum"


async def test_connection_status_reflects_the_persistent_connections_status(hass):
    entry = await _setup_entry(hass)

    entity_id = _entity_id(hass, entry)
    persistent = gaia.PersistentConnection("00:00:5E:00:53:01")
    hass.data[DOMAIN][entry.entry_id]["persistent"] = persistent

    persistent.status = gaia.PersistentConnection.STATUS_CONNECTING
    await async_update_entity(hass, entity_id)
    assert hass.states.get(entity_id).state == "connecting"

    persistent.status = gaia.PersistentConnection.STATUS_CONNECTED
    await async_update_entity(hass, entity_id)
    assert hass.states.get(entity_id).state == "connected"


async def test_legacy_battery_entity_is_removed_from_registry(hass):
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={"mac": "00:00:5E:00:53:01"},
        options={CONF_STAY_CONNECTED: False},
    )
    entry.add_to_hass(hass)
    entity_registry = er.async_get(hass)
    legacy_entry = entity_registry.async_get_or_create(
        "sensor",
        DOMAIN,
        f"{entry.entry_id}_battery",
        suggested_object_id="btr5_battery",
        config_entry=entry,
    )

    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    assert entity_registry.async_get(legacy_entry.entity_id) is None
