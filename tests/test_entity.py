from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.btr5.const import CONF_STAY_CONNECTED, DOMAIN


# Older Home Assistant releases name entities after their device only with
# has_entity_name; otherwise IDs like number.step_size clash with other
# integrations'.
async def test_every_entity_is_named_after_the_device(hass):
    entry = MockConfigEntry(
        domain=DOMAIN, data={"mac": "00:00:5E:00:53:01"}, options={CONF_STAY_CONNECTED: False}
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    entities = er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
    assert len(entities) == 6
    assert all(entity.has_entity_name for entity in entities)
