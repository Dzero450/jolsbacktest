from __future__ import annotations

from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.security import decode_token, role_from_claim
from app.core.settings import Settings, get_settings
from app.db.fake_store import fake_store
from app.entities.user import UserEntity
from app.exceptions import ForbiddenError, InvalidCredentialsError, UserNotFoundError
from app.models.role import RoleEnum
from app.repositories.fake.refresh_session_repository import FakeRefreshSessionRepository
from app.repositories.fake.user_repository import FakeUserRepository

bearer_scheme = HTTPBearer(auto_error=False)


def get_user_repository() -> FakeUserRepository:
    return FakeUserRepository(fake_store)


def get_refresh_session_repository() -> FakeRefreshSessionRepository:
    return FakeRefreshSessionRepository(fake_store)


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    settings: Annotated[Settings, Depends(get_settings)],
    user_repository: Annotated[FakeUserRepository, Depends(get_user_repository)],
) -> UserEntity:
    if credentials is None:
        raise InvalidCredentialsError(message="Missing bearer token.")
    payload = decode_token(credentials.credentials, settings.secret_key, expected_type="access")
    user = await user_repository.get_by_id(payload.sub)
    if user is None:
        raise UserNotFoundError()
    if not user.is_active:
        raise ForbiddenError(message="User is inactive.")
    return user


async def require_user(current_user: Annotated[UserEntity, Depends(get_current_user)]) -> UserEntity:
    if current_user.role not in {RoleEnum.USER, RoleEnum.ADMIN}:
        raise ForbiddenError()
    return current_user


async def require_admin(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    settings: Annotated[Settings, Depends(get_settings)],
    user_repository: Annotated[FakeUserRepository, Depends(get_user_repository)],
) -> UserEntity:
    if credentials is None:
        raise InvalidCredentialsError(message="Missing bearer token.")
    payload = decode_token(credentials.credentials, settings.secret_key, expected_type="access")
    if role_from_claim(payload.role) != RoleEnum.ADMIN:
        raise ForbiddenError()
    user = await user_repository.get_by_id(payload.sub)
    if user is None:
        raise UserNotFoundError()
    if not user.is_active:
        raise ForbiddenError(message="User is inactive.")
    return user
