"""Only create buttons for actions granted by the current token and account."""
import asyncio
from homeassistant.components.button import ButtonEntity
from homeassistant.exceptions import HomeAssistantError
from .api import ApiError, InvalidAuth, argument_schema, command_queue_seconds
from .entity import AirRemoteEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(AirRemoteAction(entry.runtime_data, identifier, definition)
        for identifier, device in entry.runtime_data.data.items()
        for definition in device.get("actionDefinitions", [])
        if argument_schema(definition) is not None)


class AirRemoteAction(AirRemoteEntity, ButtonEntity):
    _attr_icon = "mdi:remote"

    def __init__(self, coordinator, identifier, definition):
        super().__init__(coordinator, identifier)
        self.action = definition["action"]
        self._attr_name = definition["label"]
        self._attr_unique_id = identifier + "_" + self.action
        self._last_command = None

    @property
    def available(self):
        return super().available and argument_schema(self.definition(self.action) or {}) is not None

    @property
    def extra_state_attributes(self):
        if not self._last_command:
            return {}
        return {"last_command_id": self._last_command["id"],
                "last_command_status": self._last_command["status"]}

    async def async_press(self):
        if not self.available:
            raise HomeAssistantError("This device or action is unavailable.")
        properties = argument_schema(self.definition(self.action))
        arguments = {key: self.argument_value(self.action, key, value)
                     for key, value in properties.items()}
        try:
            device_type = self.device.get("deviceType")
            self._last_command = await self.coordinator.client.command(
                self.identifier, self.action, arguments, device_type=device_type)
            self.async_write_ha_state()
            # Follow T80 commands through the queue window and BLE completion,
            # rather than returning while a normal door operation is still busy.
            polls = (command_queue_seconds(device_type) + 45) // 2 if device_type == "runchicken_t80" else 10
            for _ in range(polls):
                if self._last_command["status"] not in {"PENDING", "SENT"}:
                    break
                await asyncio.sleep(2)
                self._last_command = await self.coordinator.client.command_status(self._last_command["id"])
                self.async_write_ha_state()
            if self._last_command["status"] in {"FAILED", "CANCELED"}:
                raise HomeAssistantError("AirRemote did not complete this command. Check command history.")
        except (InvalidAuth, ApiError) as error:
            raise HomeAssistantError("Command outcome could not be confirmed. Check AirRemote history before retrying.") from error
        finally:
            await self.coordinator.async_request_refresh()
