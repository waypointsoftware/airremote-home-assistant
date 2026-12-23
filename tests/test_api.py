"""Client contract tests, run inside the pinned Home Assistant container."""
import unittest
import aiohttp
from custom_components.airremote.api import AirRemoteClient, ApiError, InvalidAuth, argument_schema


class Response:
    def __init__(self, status=200, data=None):
        self.status, self.data = status, data

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    async def json(self):
        return self.data


class Session:
    def __init__(self, response):
        self.response, self.calls = response, []

    def request(self, *args, **kwargs):
        self.calls.append((args, kwargs))
        if isinstance(self.response, Exception):
            raise self.response
        return self.response


class ApiTests(unittest.IsolatedAsyncioTestCase):
    async def test_read_and_no_redirects(self):
        session = Session(Response(data={"ok": True, "devices": [{"identifier": "AABBCC", "actions": []}]}))
        data = await AirRemoteClient(session, "test-secret").devices()
        self.assertEqual(data["AABBCC"]["actions"], [])
        call = session.calls[0]
        self.assertEqual(call[1]["headers"]["Authorization"], "Bearer test-secret")
        self.assertFalse(call[1]["allow_redirects"])
        self.assertNotIn("test-secret", call[0][1])

    async def test_revoked_and_expired_token_requires_reauth(self):
        with self.assertRaises(InvalidAuth):
            await AirRemoteClient(Session(Response(status=401)), "secret").devices()

    async def test_errors_never_expose_token_or_raw_server_response(self):
        for response in [Response(status=403), Response(status=429),
                         aiohttp.ClientError("test-secret"), Response(data={"ok": False, "error": "test-secret"})]:
            with self.assertRaises(ApiError) as caught:
                await AirRemoteClient(Session(response), "test-secret").devices()
            self.assertNotIn("test-secret", str(caught.exception))

    async def test_one_post_per_intent_unique_keys_and_bounded_queue_lifetime(self):
        session = Session(Response(data={"ok": True, "command": {"id": "one", "status": "PENDING"}}))
        client = AirRemoteClient(session, "secret")
        await client.command("AABBCC", "open", {})
        await client.command("AABBCC", "close", {})
        self.assertEqual(len(session.calls), 2)
        self.assertNotEqual(session.calls[0][1]["headers"]["Idempotency-Key"], session.calls[1][1]["headers"]["Idempotency-Key"])
        self.assertEqual(session.calls[0][1]["json"]["expiresInSeconds"], 30)

    async def test_network_failures_do_not_retry_actuation(self):
        session = Session(aiohttp.ClientError("connection lost"))
        with self.assertRaises(ApiError):
            await AirRemoteClient(session, "secret").command("AABBCC", "open", {})
        self.assertEqual(len(session.calls), 1)

    async def test_door_queue_survives_busy_gateway_without_extending_lift_window(self):
        session = Session(Response(data={"ok": True, "command": {"id": "one", "status": "PENDING"}}))
        client = AirRemoteClient(session, "secret")
        for device_type in ["runchicken_t80", "gem_boatlift", "hightide_boatlift_continuous", None]:
            await client.command("AABBCC", "open", {}, device_type=device_type)
        self.assertEqual([call[1]["json"]["expiresInSeconds"] for call in session.calls], [120, 30, 30, 30])
        self.assertEqual(len({call[1]["headers"]["Idempotency-Key"] for call in session.calls}), 4)

    def test_only_supported_argument_schemas_generate_controls(self):
        valid = {"arguments": {"type": "object", "required": ["durationSeconds"], "properties": {"durationSeconds": {"type": "integer", "minimum": 1, "maximum": 45}}}}
        self.assertEqual(argument_schema(valid)["durationSeconds"]["maximum"], 45)
        for maximum in [0, 301, "45", True]:
            invalid = {"arguments": {"type": "object", "properties": {"durationSeconds": {"type": "integer", "minimum": 1, "maximum": maximum}}}}
            self.assertIsNone(argument_schema(invalid))
        self.assertIsNone(argument_schema({"arguments": {"type": "object", "properties": {}, "required": ["missing"]}}))
        for malformed in [None, [], {"arguments": None}, {"arguments": []}]:
            self.assertIsNone(argument_schema(malformed))


if __name__ == "__main__":
    unittest.main()
