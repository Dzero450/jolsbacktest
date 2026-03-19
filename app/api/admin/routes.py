from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from app.core.dependencies import get_user_repository, require_admin
from app.entities.user import UserEntity
from app.schemas.user import AdminUserCreateRequest, AdminUserUpdateRequest, PaginatedUsers, RoleUpdateRequest, UserResponse
from app.services.admin_service import AdminService

router = APIRouter(prefix="/api/v1/admin", tags=["users"])


def get_admin_service(user_repository=Depends(get_user_repository)) -> AdminService:
    return AdminService(user_repository)


@router.get("/users", response_model=PaginatedUsers)
async def list_users(
    current_user: Annotated[UserEntity, Depends(require_admin)],
    admin_service: Annotated[AdminService, Depends(get_admin_service)],
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
) -> PaginatedUsers:
    return await admin_service.list_users(page, page_size)


@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: UUID,
    current_user: Annotated[UserEntity, Depends(require_admin)],
    admin_service: Annotated[AdminService, Depends(get_admin_service)],
) -> UserResponse:
    return await admin_service.get_user(user_id)


@router.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    payload: AdminUserCreateRequest,
    current_user: Annotated[UserEntity, Depends(require_admin)],
    admin_service: Annotated[AdminService, Depends(get_admin_service)],
) -> UserResponse:
    return await admin_service.create_user(payload)


@router.patch("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: UUID,
    payload: AdminUserUpdateRequest,
    current_user: Annotated[UserEntity, Depends(require_admin)],
    admin_service: Annotated[AdminService, Depends(get_admin_service)],
) -> UserResponse:
    return await admin_service.update_user(user_id, payload)


@router.patch("/users/{user_id}/role", response_model=UserResponse)
async def change_role(
    user_id: UUID,
    payload: RoleUpdateRequest,
    current_user: Annotated[UserEntity, Depends(require_admin)],
    admin_service: Annotated[AdminService, Depends(get_admin_service)],
) -> UserResponse:
    return await admin_service.change_role(user_id, payload)


@router.patch("/users/{user_id}/deactivate", response_model=UserResponse)
async def deactivate_user(
    user_id: UUID,
    current_user: Annotated[UserEntity, Depends(require_admin)],
    admin_service: Annotated[AdminService, Depends(get_admin_service)],
) -> UserResponse:
    return await admin_service.deactivate_user(user_id)
