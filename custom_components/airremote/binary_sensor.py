"""Gateway connection freshness as a connectivity entity."""
from homeassistant.components.binary_sensor import BinarySensorEntity, BinarySensorDeviceClass
from .entity import AirRemoteEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(AirRemoteConnection(entry.runtime_data, identifier)
                       for identifier in entry.runtime_data.data)


class AirRemoteConnection(AirRemoteEntity, BinarySensorEntity):
    _attr_name = "Gateway connection"
    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY

    def __init__(self, coordinator, identifier):
        super().__init__(coordinator, identifier)
        self._attr_unique_id = identifier + "_gateway_connection"

    @property
    def available(self):
        return self.coordinator.last_update_success and bool(self.device)

    @property
    def is_on(self):
        return self.device.get("available", False)

    @property
    def extra_state_attributes(self):
        return {"last_seen_at": self.device.get("lastSeenAt")}
