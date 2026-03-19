from uuid import UUID

from app.exceptions import UserNotFoundError
from app.repositories.interfaces.user_repository import UserRepository
from app.schemas.user import UserProfileUpdateRequest, UserResponse


class UserService:
    def __init__(self, user_repository: UserRepository) -> None:
        self.user_repository = user_repository

    async def get_profile(self, user_id: UUID) -> UserResponse:
        user = await self.user_repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError()
        return UserResponse.from_entity(user)

    async def update_profile(self, user_id: UUID, payload: UserProfileUpdateRequest) -> UserResponse:
        user = await self.user_repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError()
        user.full_name = payload.full_name
        updated = await self.user_repository.update(user)
        return UserResponse.from_entity(updated)
