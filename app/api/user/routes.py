from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.public.routes import get_auth_service
from app.core.dependencies import get_user_repository, require_user
from app.entities.user import UserEntity
from app.schemas.auth import LogoutRequest
from app.schemas.common import MessageResponse, SessionListResponse, SessionResponse
from app.schemas.user import UserProfileUpdateRequest, UserResponse
from app.services.auth_service import AuthService
from app.services.user_service import UserService

router = APIRouter(prefix="/api/v1/user", tags=["users"])


def get_user_service(user_repository=Depends(get_user_repository)) -> UserService:
    return UserService(user_repository)


@router.get("/auth/me", response_model=UserResponse, tags=["auth"])
async def me(current_user: Annotated[UserEntity, Depends(require_user)]) -> UserResponse:
    return UserResponse.from_entity(current_user)


@router.post("/auth/logout", response_model=MessageResponse, tags=["auth"])
async def logout(
    payload: LogoutRequest,
    current_user: Annotated[UserEntity, Depends(require_user)],
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> MessageResponse:
    await auth_service.logout(current_user.id, payload)
    return MessageResponse(message="Logged out successfully.")


@router.post("/auth/logout-all", response_model=MessageResponse, tags=["auth"])
async def logout_all(
    current_user: Annotated[UserEntity, Depends(require_user)],
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> MessageResponse:
    revoked = await auth_service.logout_all(current_user.id)
    return MessageResponse(message=f"Revoked {revoked} session(s).")


@router.get("/auth/sessions", response_model=SessionListResponse, tags=["auth"])
async def list_sessions(
    current_user: Annotated[UserEntity, Depends(require_user)],
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> SessionListResponse:
    sessions = await auth_service.list_sessions(current_user.id)
    return SessionListResponse(
        items=[
            SessionResponse(
                id=str(session.id),
                jti=str(session.jti),
                is_revoked=session.is_revoked,
                expires_at=session.expires_at,
                created_at=session.created_at,
                last_used_at=session.last_used_at,
            )
            for session in sessions
        ]
    )


@router.get("/profile", response_model=UserResponse)
async def get_profile(
    current_user: Annotated[UserEntity, Depends(require_user)],
    user_service: Annotated[UserService, Depends(get_user_service)],
) -> UserResponse:
    return await user_service.get_profile(current_user.id)


@router.patch("/profile", response_model=UserResponse)
async def update_profile(
    payload: UserProfileUpdateRequest,
    current_user: Annotated[UserEntity, Depends(require_user)],
    user_service: Annotated[UserService, Depends(get_user_service)],
) -> UserResponse:
    return await user_service.update_profile(current_user.id, payload)
