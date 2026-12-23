"""Exercise command outcomes and current access without operating hardware."""
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, PropertyMock, patch

from homeassistant.exceptions import ConfigEntryAuthFailed, HomeAssistantError

from custom_components.airremote import AirRemoteCoordinator
from custom_components.airremote.api import InvalidAuth
from custom_components.airremote.button import AirRemoteAction
from custom_components.airremote.entity import AirRemoteEntity


class ControlTests(unittest.IsolatedAsyncioTestCase):
    def action(self, status):
        client = SimpleNamespace(
            command=AsyncMock(return_value={"id": "intent-1", "status": "PENDING"}),
            command_status=AsyncMock(return_value={"id": "intent-1", "status": status}),
        )
        device = {"deviceType": "runchicken_t80", "available": True,
                  "actionDefinitions": [{"action": "open", "label": "Open",
                    "arguments": {"type": "object", "properties": {}}}]}
        coordinator = SimpleNamespace(data={"device": device}, client=client,
                                      async_request_refresh=AsyncMock())
        action = object.__new__(AirRemoteAction)
        action.coordinator = coordinator
        action.identifier, action.action = "device", "open"
        action._last_command = None
        action.async_write_ha_state = lambda: None
        return action, client, coordinator

    async def test_success_is_tracked_without_resending_movement(self):
        action, client, coordinator = self.action("SUCCEEDED")
        with patch.object(AirRemoteAction, "available", new_callable=PropertyMock, return_value=True), \
             patch("custom_components.airremote.button.asyncio.sleep", new_callable=AsyncMock):
            await action.async_press()
        client.command.assert_awaited_once_with("device", "open", {}, device_type="runchicken_t80")
        self.assertEqual(action.extra_state_attributes["last_command_status"], "SUCCEEDED")
        coordinator.async_request_refresh.assert_awaited_once()

    async def test_cancel_is_reported_and_never_retried(self):
        action, client, coordinator = self.action("CANCELED")
        with patch.object(AirRemoteAction, "available", new_callable=PropertyMock, return_value=True), \
             patch("custom_components.airremote.button.asyncio.sleep", new_callable=AsyncMock):
            with self.assertRaises(HomeAssistantError):
                await action.async_press()
        client.command.assert_awaited_once()
        self.assertEqual(action.extra_state_attributes["last_command_status"], "CANCELED")
        coordinator.async_request_refresh.assert_awaited_once()

    async def test_revoked_credentials_require_reauthentication(self):
        coordinator = object.__new__(AirRemoteCoordinator)
        coordinator.client = SimpleNamespace(devices=AsyncMock(side_effect=InvalidAuth("revoked")))
        with self.assertRaises(ConfigEntryAuthFailed):
            await coordinator._async_update_data()

    async def test_removed_permission_disables_existing_button(self):
        action, client, _ = self.action("SUCCEEDED")
        action.device["actionDefinitions"] = []
        with patch.object(AirRemoteEntity, "available", new_callable=PropertyMock, return_value=True):
            self.assertFalse(action.available)
            with self.assertRaises(HomeAssistantError):
                await action.async_press()
        client.command.assert_not_awaited()

    async def test_delayed_door_dispatch_is_followed_past_old_twenty_second_limit(self):
        action, client, _ = self.action("SUCCEEDED")
        client.command_status.side_effect = (
            [{"id": "intent-1", "status": "PENDING"}] * 26
            + [{"id": "intent-1", "status": "SENT"}] * 20
            + [{"id": "intent-1", "status": "SUCCEEDED"}]
        )
        with patch.object(AirRemoteAction, "available", new_callable=PropertyMock, return_value=True), \
             patch("custom_components.airremote.button.asyncio.sleep", new_callable=AsyncMock):
            await action.async_press()
        self.assertEqual(client.command_status.await_count, 47)
        client.command.assert_awaited_once()
        self.assertEqual(action.extra_state_attributes["last_command_status"], "SUCCEEDED")
