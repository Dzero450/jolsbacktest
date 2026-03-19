from abc import ABC, abstractmethod
from uuid import UUID

from app.entities.user import UserEntity


class UserRepository(ABC):
    @abstractmethod
    async def get_by_id(self, id: UUID) -> UserEntity | None: ...

    @abstractmethod
    async def get_by_email(self, email: str) -> UserEntity | None: ...

    @abstractmethod
    async def list_users(self, page: int, page_size: int) -> tuple[list[UserEntity], int]: ...

    @abstractmethod
    async def create(self, entity: UserEntity) -> UserEntity: ...

    @abstractmethod
    async def update(self, entity: UserEntity) -> UserEntity: ...
