from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_dummy_password,
    verify_password,
)
from app.core.settings import Settings
from app.entities.refresh_session import RefreshSessionEntity
from app.entities.user import UserEntity
from app.exceptions import EmailAlreadyExistsError, InvalidCredentialsError, SessionNotFoundError, UserNotFoundError
from app.models.role import RoleEnum
from app.repositories.interfaces.refresh_session_repository import RefreshSessionRepository
from app.repositories.interfaces.user_repository import UserRepository
from app.schemas.auth import LoginRequest, LoginResponse, LogoutRequest, RefreshRequest, RegisterRequest, TokenPairResponse
from app.schemas.user import UserResponse


class AuthService:
    def __init__(
        self,
        user_repository: UserRepository,
        refresh_session_repository: RefreshSessionRepository,
        settings: Settings,
    ) -> None:
        self.user_repository = user_repository
        self.refresh_session_repository = refresh_session_repository
        self.settings = settings

    async def register(self, payload: RegisterRequest, role: RoleEnum = RoleEnum.USER) -> UserResponse:
        existing = await self.user_repository.get_by_email(payload.email)
        if existing is not None:
            raise EmailAlreadyExistsError()
        user = UserEntity.create(
            email=payload.email,
            full_name=payload.full_name,
            hashed_password=hash_password(payload.password),
            role=role,
        )
        created = await self.user_repository.create(user)
        return UserResponse.from_entity(created)

    async def login(self, payload: LoginRequest) -> LoginResponse:
        user = await self.user_repository.get_by_email(payload.email)
        if user is None:
            verify_dummy_password(payload.password)
            raise InvalidCredentialsError()
        if not user.is_active or not verify_password(payload.password, user.hashed_password):
            raise InvalidCredentialsError()
        return await self._issue_tokens_for_user(user)

    async def refresh(self, payload: RefreshRequest) -> LoginResponse:
        token_payload = decode_token(payload.refresh_token, self.settings.secret_key, expected_type="refresh")
        if token_payload.jti is None:
            raise InvalidCredentialsError(message="Refresh token missing jti.")
        session = await self.refresh_session_repository.get_session_by_jti(token_payload.jti)
        if session is None or session.is_revoked or session.expires_at <= datetime.now(UTC):
            raise SessionNotFoundError()
        user = await self.user_repository.get_by_id(token_payload.sub)
        if user is None:
            raise UserNotFoundError()
        if not user.is_active:
            raise InvalidCredentialsError()
        await self.refresh_session_repository.revoke_session(token_payload.jti)
        return await self._issue_tokens_for_user(user)

    async def logout(self, user_id: UUID, payload: LogoutRequest) -> None:
        token_payload = decode_token(payload.refresh_token, self.settings.secret_key, expected_type="refresh")
        if token_payload.jti is None:
            raise InvalidCredentialsError(message="Refresh token missing jti.")
        session = await self.refresh_session_repository.get_session_by_jti(token_payload.jti)
        if session is None or session.user_id != user_id:
            raise SessionNotFoundError()
        await self.refresh_session_repository.revoke_session(token_payload.jti)

    async def logout_all(self, user_id: UUID) -> int:
        return await self.refresh_session_repository.revoke_all_sessions_for_user(user_id)

    async def list_sessions(self, user_id: UUID) -> list[RefreshSessionEntity]:
        return await self.refresh_session_repository.list_sessions_for_user(user_id)

    async def _issue_tokens_for_user(self, user: UserEntity) -> LoginResponse:
        access_token = create_access_token(user, self.settings.secret_key, self.settings.access_token_expire_minutes)
        refresh_token, jti = create_refresh_token(user.id, self.settings.secret_key, self.settings.refresh_token_expire_days)
        session = RefreshSessionEntity.create(
            user_id=user.id,
            jti=jti,
            expires_in_days=self.settings.refresh_token_expire_days,
        )
        await self.refresh_session_repository.create_session(session)
        return LoginResponse(
            tokens=TokenPairResponse(access_token=access_token, refresh_token=refresh_token),
            user=UserResponse.from_entity(user),
        )
