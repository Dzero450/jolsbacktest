from httpx import ASGITransport, AsyncClient

from app.main import create_app


async def test_validation_errors_use_standard_envelope() -> None:
    app = create_app()

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as client:
        response = await client.post(
            "/api/v1/public/auth/register",
            json={"email": "bad", "full_name": "", "password": "weak"},
        )

    assert response.status_code == 422
    body = response.json()
    assert body["code"] == "validation_error"
    assert body["message"]
    assert body["details"]


async def test_login_rate_limit_returns_too_many_requests() -> None:
    app = create_app()

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as client:
        for _ in range(5):
            response = await client.post(
                "/api/v1/public/auth/login",
                json={"email": "missing@example.com", "password": "Password1"},
            )
            assert response.status_code == 401

        limited = await client.post(
            "/api/v1/public/auth/login",
            json={"email": "missing@example.com", "password": "Password1"},
        )

    assert limited.status_code == 429
    assert limited.json()["code"] == "rate_limited"
