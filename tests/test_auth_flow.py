import pytest


@pytest.mark.anyio
async def test_register_then_login_then_me(client):
    register = await client.post("/auth/register", json={"email": "user@example.com", "password": "strongpassword"})
    assert register.status_code == 201, register.text
    user_id = register.json()["id"]

    login = await client.post("/auth/login", json={"email": "user@example.com", "password": "strongpassword"})
    assert login.status_code == 200, login.text
    assert "access_token" in login.json()
    assert login.cookies.get("refresh_token")

    access_token = login.json()["access_token"]
    me = await client.get("/auth/me", headers={"Authorization": f"Bearer {access_token}"})
    assert me.status_code == 200, me.text
    assert me.json()["id"] == user_id


@pytest.mark.anyio
async def test_refresh_rotates_refresh_cookie(client):
    await client.post("/auth/register", json={"email": "refresh@example.com", "password": "strongpassword"})
    login = await client.post("/auth/login", json={"email": "refresh@example.com", "password": "strongpassword"})
    assert login.status_code == 200

    old_refresh = client.cookies.get("refresh_token")
    assert old_refresh

    refresh = await client.post("/auth/refresh")
    assert refresh.status_code == 200, refresh.text
    assert refresh.json()["access_token"]

    new_refresh = client.cookies.get("refresh_token")
    assert new_refresh
    assert new_refresh != old_refresh

