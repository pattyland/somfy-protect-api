"""Async user-presence reads."""

import pytest
from aiohttp import ClientSession

from somfy_protect_api.api.model import User
from somfy_protect_api.async_client import SomfyClient

from .async_fixtures import SITE, SITE_PAYLOAD

pytestmark = pytest.mark.asyncio


async def test_get_users_returns_existing_presence_models(http, stored_token):
    """Use the same per-site user response and model as the sync client."""
    url = f"{SITE}/{SITE_PAYLOAD['site_id']}/user"
    user_payload = {
        "user_id": "fixture-user",
        "display_name": "Fixture User",
        "display_my_presence": True,
        "present": False,
        "activated": True,
        "geo_fence": {"enabled": True},
    }
    http.get(url, payload={"items": [user_payload]})

    async with ClientSession() as session:
        users = await SomfyClient(session, stored_token).get_users("fixture-site")

    assert len(users) == 1
    assert isinstance(users[0], User)
    assert users[0].id == "fixture-user"
    assert users[0].display_name == "Fixture User"
    assert users[0].present is False
    assert users[0].activated is True
    assert users[0].display_my_presence is True
    assert users[0].geoFence == {"enabled": True}
    assert [str(request_url) for method, request_url in http.requests] == [url]


async def test_get_users_returns_empty_list(http, stored_token):
    http.get(f"{SITE}/fixture-site/user", payload={"items": []})

    async with ClientSession() as session:
        users = await SomfyClient(session, stored_token).get_users("fixture-site")

    assert users == []
