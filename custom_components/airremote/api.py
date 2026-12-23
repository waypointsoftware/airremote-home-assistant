"""Async client for the scoped AirRemote public API. Never logs credentials."""
import asyncio
import uuid

import aiohttp

from .const import API_URL


class InvalidAuth(Exception):
    """The integration token is expired, revoked, or invalid."""


class ApiError(Exception):
    """A sanitized API error."""


class AirRemoteClient:
    def __init__(self, session, token):
        self._session = session
        self._token = token

    async def request(self, method, path, **kwargs):
        try:
            async with asyncio.timeout(15):
                async with self._session.request(
                    method, API_URL + path,
                    allow_redirects=False,
                    headers={"Authorization": "Bearer " + self._token,
                             **kwargs.pop("headers", {})}, **kwargs,
                ) as response:
                    if response.status == 401:
                        raise InvalidAuth("AirRemote token is invalid or expired.")
                    if response.status >= 400:
                        raise ApiError(f"AirRemote returned HTTP {response.status}.")
                    data = await response.json()
                    if not isinstance(data, dict) or data.get("ok") is not True:
                        raise ApiError("AirRemote returned an invalid response.")
                    return data
        except (aiohttp.ClientError, TimeoutError):
            # Request errors can include URLs or headers: do not expose them.
            raise ApiError("Unable to reach AirRemote.") from None

    async def devices(self):
        data = await self.request("GET", "/devices")
        devices = data.get("devices")
        if not isinstance(devices, list):
            raise ApiError("AirRemote returned an invalid device list.")
        return {item["identifier"]: item for item in devices
                if isinstance(item, dict) and isinstance(item.get("identifier"), str)}

    async def command(self, identifier, action, arguments, *, device_type=None):
        # Exactly one POST for each user intent. A network failure must never
        # automatically repeat physical movement with a new idempotency key.
        data = await self.request(
            "POST", f"/devices/{identifier}/commands",
            headers={"Idempotency-Key": str(uuid.uuid4())},
            json={"action": action, "arguments": arguments,
                  "expiresInSeconds": command_queue_seconds(device_type)},
        )
        return data["command"]

    async def command_status(self, identifier):
        return (await self.request("GET", "/commands/" + identifier))["command"]


def command_queue_seconds(device_type):
    # T80 BLE operations include a 25-second settling period. The next gateway
    # fetch can arrive after another operation finishes and a heartbeat interval.
    # Keep the shorter movement window for lifts and unknown device types.
    return 120 if device_type == "runchicken_t80" else 30


def argument_schema(definition):
    """Only expose controls for the argument contracts this client understands."""
    if not isinstance(definition, dict):
        return None
    schema = definition.get("arguments", {})
    if not isinstance(schema, dict):
        return None
    properties = schema.get("properties", {})
    required = schema.get("required", [])
    if schema.get("type") != "object" or not isinstance(properties, dict):
        return None
    if not isinstance(required, list) or any(key not in properties for key in required):
        return None
    for value in properties.values():
        if not isinstance(value, dict) or value.get("type") != "integer":
            return None
        minimum, maximum = value.get("minimum"), value.get("maximum")
        if type(minimum) is not int or type(maximum) is not int or not 1 <= minimum <= maximum <= 300:
            return None
    return properties
