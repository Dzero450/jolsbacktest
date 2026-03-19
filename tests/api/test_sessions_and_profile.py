from httpx import ASGITransport, AsyncClient

from app.main import create_app


async def test_sessions_profile_logout_and_logout_all() -> None:
    app = create_app()

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as client:
        await client.post(
            "/api/v1/public/auth/register",
            json={
                "email": "profile@example.com",
                "full_name": "Profile User",
                "password": "Password1",
            },
        )
        login_response = await client.post(
            "/api/v1/public/auth/login",
            json={"email": "profile@example.com", "password": "Password1"},
        )
        tokens = login_response.json()["tokens"]
        headers = {"Authorization": f"Bearer {tokens['access_token']}"}

        profile_response = await client.get("/api/v1/user/profile", headers=headers)
        assert profile_response.status_code == 200
        assert profile_response.json()["full_name"] == "Profile User"

        update_response = await client.patch(
            "/api/v1/user/profile",
            headers=headers,
            json={"full_name": "Updated Name"},
        )
        assert update_response.status_code == 200
        assert update_response.json()["full_name"] == "Updated Name"

        sessions_response = await client.get("/api/v1/user/auth/sessions", headers=headers)
        assert sessions_response.status_code == 200
        assert len(sessions_response.json()["items"]) == 1

        logout_response = await client.post(
            "/api/v1/user/auth/logout",
            headers=headers,
            json={"refresh_token": tokens["refresh_token"]},
        )
        assert logout_response.status_code == 200

        refresh_after_logout = await client.post(
            "/api/v1/public/auth/refresh",
            json={"refresh_token": tokens["refresh_token"]},
        )
        assert refresh_after_logout.status_code == 401

        second_login = await client.post(
            "/api/v1/public/auth/login",
            json={"email": "profile@example.com", "password": "Password1"},
        )
        second_tokens = second_login.json()["tokens"]
        second_headers = {"Authorization": f"Bearer {second_tokens['access_token']}"}

        logout_all = await client.post(
            "/api/v1/user/auth/logout-all",
            headers=second_headers,
        )
        assert logout_all.status_code == 200

        second_refresh = await client.post(
            "/api/v1/public/auth/refresh",
            json={"refresh_token": second_tokens["refresh_token"]},
        )
        assert second_refresh.status_code == 401
