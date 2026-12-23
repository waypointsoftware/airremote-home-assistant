"""Shared entity behavior: fresh availability and current action permissions."""
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN


class AirRemoteEntity(CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, identifier):
        super().__init__(coordinator)
        self.identifier = identifier

    @property
    def device(self):
        return (self.coordinator.data or {}).get(self.identifier, {})

    @property
    def available(self):
        return super().available and bool(self.device) and self.device.get("available", False)

    @property
    def device_info(self):
        return DeviceInfo(identifiers={(DOMAIN, self.identifier)},
                          name=self.device.get("name", self.identifier),
                          manufacturer="AirRemote", model=self.device.get("deviceType"),
                          configuration_url="https://airremote.io/dashboard")

    def definition(self, action):
        return next((item for item in self.device.get("actionDefinitions", [])
                     if item.get("action") == action), None)

    def argument_value(self, action, key, schema):
        value = self.coordinator.arguments.get((self.identifier, action, key), schema["minimum"])
        return max(schema["minimum"], min(schema["maximum"], value))
