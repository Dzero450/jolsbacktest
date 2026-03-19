from uuid import UUID

from app.core.security import hash_password
from app.entities.user import UserEntity
from app.exceptions import EmailAlreadyExistsError, UserNotFoundError
from app.repositories.interfaces.user_repository import UserRepository
from app.schemas.user import AdminUserCreateRequest, AdminUserUpdateRequest, PaginatedUsers, RoleUpdateRequest, UserResponse


class AdminService:
    def __init__(self, user_repository: UserRepository) -> None:
        self.user_repository = user_repository

    async def list_users(self, page: int, page_size: int) -> PaginatedUsers:
        users, total = await self.user_repository.list_users(page, page_size)
        return PaginatedUsers(
            items=[UserResponse.from_entity(user) for user in users],
            total=total,
            page=page,
            page_size=page_size,
        )

    async def get_user(self, user_id: UUID) -> UserResponse:
        user = await self.user_repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError()
        return UserResponse.from_entity(user)

    async def create_user(self, payload: AdminUserCreateRequest) -> UserResponse:
        existing = await self.user_repository.get_by_email(payload.email)
        if existing is not None:
            raise EmailAlreadyExistsError()
        user = UserEntity.create(
            email=payload.email,
            full_name=payload.full_name,
            hashed_password=hash_password(payload.password),
            role=payload.role,
        )
        created = await self.user_repository.create(user)
        return UserResponse.from_entity(created)

    async def update_user(self, user_id: UUID, payload: AdminUserUpdateRequest) -> UserResponse:
        user = await self.user_repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError()
        if payload.email and payload.email != user.email:
            existing = await self.user_repository.get_by_email(payload.email)
            if existing is not None and existing.id != user.id:
                raise EmailAlreadyExistsError()
            user.email = payload.email
        if payload.full_name is not None:
            user.full_name = payload.full_name
        updated = await self.user_repository.update(user)
        return UserResponse.from_entity(updated)

    async def change_role(self, user_id: UUID, payload: RoleUpdateRequest) -> UserResponse:
        user = await self.user_repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError()
        user.role = payload.role
        updated = await self.user_repository.update(user)
        return UserResponse.from_entity(updated)

    async def deactivate_user(self, user_id: UUID) -> UserResponse:
        user = await self.user_repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError()
        user.is_active = False
        updated = await self.user_repository.update(user)
        return UserResponse.from_entity(updated)
