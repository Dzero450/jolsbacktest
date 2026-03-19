from httpx import ASGITransport, AsyncClient

from app.main import create_app


async def test_register_login_and_me_flow() -> None:
    app = create_app()

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as client:
        register_response = await client.post(
            "/api/v1/public/auth/register",
            json={
                "email": "user@example.com",
                "full_name": "Test User",
                "password": "Password1",
            },
        )

        assert register_response.status_code == 201
        assert register_response.json()["role"] == "user"

        login_response = await client.post(
            "/api/v1/public/auth/login",
            json={"email": "user@example.com", "password": "Password1"},
        )

        assert login_response.status_code == 200
        payload = login_response.json()
        assert payload["user"]["role"] == "user"
        access_token = payload["tokens"]["access_token"]
        refresh_token = payload["tokens"]["refresh_token"]
        assert access_token
        assert refresh_token

        me_response = await client.get(
            "/api/v1/user/auth/me",
            headers={"Authorization": f"Bearer {access_token}"},
        )

        assert me_response.status_code == 200
        assert me_response.json()["email"] == "user@example.com"
