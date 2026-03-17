import pytest


@pytest.mark.anyio
async def test_users_list_requires_admin(client, db_session_factory):
    await client.post("/auth/register", json={"email": "normal@example.com", "password": "strongpassword"})
    login = await client.post("/auth/login", json={"email": "normal@example.com", "password": "strongpassword"})
    token = login.json()["access_token"]

    res = await client.get("/users/", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 403, res.text


@pytest.mark.anyio
async def test_users_list_allowed_for_admin(client, db_session_factory):
    await client.post("/auth/register", json={"email": "admin@example.com", "password": "strongpassword"})

    from sqlalchemy import select

    from app.models import Role, User

    async with db_session_factory() as session:
        role = (await session.execute(select(Role).where(Role.name == "admin"))).scalar_one_or_none()
        if role is None:
            role = Role(name="admin", description="Admin role")
            session.add(role)
            await session.flush()

        user = (await session.execute(select(User).where(User.email == "admin@example.com"))).scalar_one()
        user.roles.append(role)
        await session.commit()

    login = await client.post("/auth/login", json={"email": "admin@example.com", "password": "strongpassword"})
    token = login.json()["access_token"]

    res = await client.get("/users/", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200, res.text
    assert isinstance(res.json(), list)

