"""Expose command-derived state without claiming measured physical position."""
from homeassistant.components.sensor import SensorEntity
from .entity import AirRemoteEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(AirRemoteState(entry.runtime_data, identifier)
                       for identifier in entry.runtime_data.data)


class AirRemoteState(AirRemoteEntity, SensorEntity):
    _attr_name = "Last command state"
    _attr_icon = "mdi:remote"
    _attr_assumed_state = True

    def __init__(self, coordinator, identifier):
        super().__init__(coordinator, identifier)
        self._attr_unique_id = identifier + "_last_command_state"

    @property
    def native_value(self):
        return self.device.get("state", "UNKNOWN")

    @property
    def extra_state_attributes(self):
        return {"assumed_state": True, "state_source": self.device.get("stateSource"),
                "last_seen_at": self.device.get("lastSeenAt"),
                "allowed_actions": self.device.get("actions", [])}
