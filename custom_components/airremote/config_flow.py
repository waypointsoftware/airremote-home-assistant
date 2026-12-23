"""Add AirRemote by entering a selected-device integration token."""
import hashlib
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.helpers import selector
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import AirRemoteClient, ApiError, InvalidAuth
from .const import CONF_TOKEN, DOMAIN


class AirRemoteConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            token = user_input[CONF_TOKEN].strip()
            try:
                devices = await AirRemoteClient(async_get_clientsession(self.hass), token).devices()
            except InvalidAuth:
                errors["base"] = "invalid_auth"
            except ApiError:
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(hashlib.sha256(token.encode()).hexdigest())
                self._abort_if_unique_id_configured()
                title = "AirRemote"
                if len(devices) == 1:
                    title += " — " + next(iter(devices.values())).get("name", "Device")
                return self.async_create_entry(title=title, data={CONF_TOKEN: token})
        return self.async_show_form(step_id="user", errors=errors, data_schema=vol.Schema({
            vol.Required(CONF_TOKEN): selector.TextSelector(
                selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
            ),
        }))

    async def async_step_reauth(self, entry_data):
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        errors = {}
        if user_input is not None:
            token = user_input[CONF_TOKEN].strip()
            try:
                await AirRemoteClient(async_get_clientsession(self.hass), token).devices()
            except InvalidAuth:
                errors["base"] = "invalid_auth"
            except ApiError:
                errors["base"] = "cannot_connect"
            else:
                entry = self._get_reauth_entry()
                unique_id = hashlib.sha256(token.encode()).hexdigest()
                if any(other.entry_id != entry.entry_id and other.unique_id == unique_id
                       for other in self._async_current_entries()):
                    return self.async_abort(reason="already_configured")
                return self.async_update_reload_and_abort(
                    entry, unique_id=unique_id, data_updates={CONF_TOKEN: token},
                    reason="reauth_successful",
                )
        return self.async_show_form(step_id="reauth_confirm", errors=errors, data_schema=vol.Schema({
            vol.Required(CONF_TOKEN): selector.TextSelector(
                selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
            ),
        }))

    async def async_step_reconfigure(self, user_input=None):
        errors = {}
        if user_input is not None:
            token = user_input[CONF_TOKEN].strip()
            try:
                await AirRemoteClient(async_get_clientsession(self.hass), token).devices()
            except InvalidAuth:
                errors["base"] = "invalid_auth"
            except ApiError:
                errors["base"] = "cannot_connect"
            else:
                entry = self._get_reconfigure_entry()
                unique_id = hashlib.sha256(token.encode()).hexdigest()
                if any(other.entry_id != entry.entry_id and other.unique_id == unique_id
                       for other in self._async_current_entries()):
                    return self.async_abort(reason="already_configured")
                return self.async_update_reload_and_abort(
                    entry, unique_id=unique_id, data_updates={CONF_TOKEN: token},
                    reason="reconfigure_successful",
                )
        return self.async_show_form(step_id="reconfigure", errors=errors, data_schema=vol.Schema({
            vol.Required(CONF_TOKEN): selector.TextSelector(
                selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
            ),
        }))
