"""Home Assistant support for scoped AirRemote integration tokens."""
from datetime import timedelta
import logging

from homeassistant.const import Platform
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import AirRemoteClient, ApiError, InvalidAuth
from .const import CONF_TOKEN, DOMAIN

PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.BUTTON, Platform.NUMBER]
_LOGGER = logging.getLogger(__name__)


class AirRemoteCoordinator(DataUpdateCoordinator):
    def __init__(self, hass, entry):
        super().__init__(hass, _LOGGER, name=DOMAIN, config_entry=entry,
                         update_interval=timedelta(seconds=30))
        self.client = AirRemoteClient(async_get_clientsession(hass), entry.data[CONF_TOKEN])
        self.arguments = {}

    async def _async_update_data(self):
        try:
            return await self.client.devices()
        except InvalidAuth as error:
            raise ConfigEntryAuthFailed("Replace the expired or revoked AirRemote token.") from error
        except ApiError as error:
            raise UpdateFailed(str(error)) from error


async def async_setup_entry(hass, entry):
    coordinator = AirRemoteCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
