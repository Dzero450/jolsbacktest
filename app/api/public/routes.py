from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Request, status

from app.core.dependencies import get_refresh_session_repository, get_user_repository
from app.core.rate_limit import limiter
from app.core.settings import Settings, get_settings
from app.schemas.auth import LoginRequest, LoginResponse, RefreshRequest, RegisterRequest
from app.schemas.common import HealthResponse, RootResponse
from app.schemas.user import UserResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/api/v1/public", tags=["auth"])
system_router = APIRouter(tags=["system"])


def get_auth_service(
    settings: Annotated[Settings, Depends(get_settings)],
    user_repository=Depends(get_user_repository),
    refresh_session_repository=Depends(get_refresh_session_repository),
) -> AuthService:
    return AuthService(
        user_repository=user_repository,
        refresh_session_repository=refresh_session_repository,
        settings=settings,
    )


@system_router.get("/", response_model=RootResponse)
async def root(settings: Annotated[Settings, Depends(get_settings)]) -> RootResponse:
    return RootResponse(name=settings.app_name, version=settings.app_version, docs="/docs")


@system_router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok", db="connected")


@router.post("/auth/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    payload: RegisterRequest,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> UserResponse:
    return await auth_service.register(payload)


@router.post("/auth/login", response_model=LoginResponse)
@limiter.limit("5/minute")
async def login(
    request: Request,
    payload: LoginRequest,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> LoginResponse:
    return await auth_service.login(payload)


@router.post("/auth/refresh", response_model=LoginResponse)
@limiter.limit("10/minute")
async def refresh(
    request: Request,
    payload: RefreshRequest,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> LoginResponse:
    return await auth_service.refresh(payload)
