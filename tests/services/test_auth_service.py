from app.core.settings import get_settings
from app.db.fake_store import fake_store
from app.models.role import RoleEnum
from app.repositories.fake.refresh_session_repository import FakeRefreshSessionRepository
from app.repositories.fake.user_repository import FakeUserRepository
from app.schemas.auth import LoginRequest, RefreshRequest, RegisterRequest
from app.services.auth_service import AuthService


async def test_auth_service_register_login_refresh_and_logout_all() -> None:
    auth_service = AuthService(
        user_repository=FakeUserRepository(fake_store),
        refresh_session_repository=FakeRefreshSessionRepository(fake_store),
        settings=get_settings(),
    )

    user = await auth_service.register(
        RegisterRequest(
            email="service@example.com",
            full_name="Service User",
            password="Password1",
        )
    )
    assert user.role == RoleEnum.USER

    login = await auth_service.login(LoginRequest(email="service@example.com", password="Password1"))
    assert login.user.email == "service@example.com"

    refreshed = await auth_service.refresh(
        RefreshRequest(refresh_token=login.tokens.refresh_token)
    )
    assert refreshed.user.email == "service@example.com"

    revoked = await auth_service.logout_all(user.id)
    assert revoked >= 1
