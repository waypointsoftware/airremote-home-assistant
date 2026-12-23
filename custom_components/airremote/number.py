"""Duration controls generated from the API's per-device argument schema."""
from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.exceptions import HomeAssistantError
from .api import argument_schema
from .entity import AirRemoteEntity


async def async_setup_entry(hass, entry, async_add_entities):
    entities = []
    for identifier, device in entry.runtime_data.data.items():
        for definition in device.get("actionDefinitions", []):
            schema = argument_schema(definition)
            if schema is not None:
                entities.extend(AirRemoteDuration(entry.runtime_data, identifier, definition, key)
                                for key in schema)
    async_add_entities(entities)


class AirRemoteDuration(AirRemoteEntity, NumberEntity):
    _attr_mode = NumberMode.BOX
    _attr_native_step = 1
    _attr_native_unit_of_measurement = "s"
    _attr_icon = "mdi:timer-outline"

    def __init__(self, coordinator, identifier, definition, key):
        super().__init__(coordinator, identifier)
        self.action, self.key = definition["action"], key
        self._attr_name = definition["label"] + " duration"
        self._attr_unique_id = f"{identifier}_{self.action}_{key}"

    @property
    def schema(self):
        return (argument_schema(self.definition(self.action) or {}) or {}).get(self.key)

    @property
    def available(self):
        return super().available and self.schema is not None

    @property
    def native_min_value(self):
        return (self.schema or {}).get("minimum", 1)

    @property
    def native_max_value(self):
        return (self.schema or {}).get("maximum", 1)

    @property
    def native_value(self):
        return self.argument_value(self.action, self.key, self.schema) if self.schema else None

    async def async_set_native_value(self, value):
        if not self.available or not float(value).is_integer() or not self.native_min_value <= value <= self.native_max_value:
            raise HomeAssistantError("Duration must match this device's current limits.")
        self.coordinator.arguments[(self.identifier, self.action, self.key)] = int(value)
        self.async_write_ha_state()
