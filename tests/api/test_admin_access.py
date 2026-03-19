from httpx import ASGITransport, AsyncClient

from app.main import create_app


async def test_user_token_is_forbidden_from_admin_routes() -> None:
    app = create_app()

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as client:
        await client.post(
            "/api/v1/public/auth/register",
            json={
                "email": "basic@example.com",
                "full_name": "Basic User",
                "password": "Password1",
            },
        )
        login_response = await client.post(
            "/api/v1/public/auth/login",
            json={"email": "basic@example.com", "password": "Password1"},
        )
        token = login_response.json()["tokens"]["access_token"]

        response = await client.get(
            "/api/v1/admin/users",
            headers={"Authorization": f"Bearer {token}"},
        )

    assert response.status_code == 403
    assert response.json()["code"] == "forbidden"


async def test_admin_token_can_manage_users() -> None:
    app = create_app()

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as client:
        login_response = await client.post(
            "/api/v1/public/auth/login",
            json={"email": "admin@example.com", "password": "Admin1234"},
        )
        token = login_response.json()["tokens"]["access_token"]

        list_response = await client.get(
            "/api/v1/admin/users",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert list_response.status_code == 200
        assert list_response.json()["total"] >= 1

        create_response = await client.post(
            "/api/v1/admin/users",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "email": "managed@example.com",
                "full_name": "Managed User",
                "password": "Password1",
                "role": "user",
            },
        )
        assert create_response.status_code == 201

        user_id = create_response.json()["id"]
        role_response = await client.patch(
            f"/api/v1/admin/users/{user_id}/role",
            headers={"Authorization": f"Bearer {token}"},
            json={"role": "admin"},
        )
        assert role_response.status_code == 200
        assert role_response.json()["role"] == "admin"
