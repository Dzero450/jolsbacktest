from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from app.db.fake_store import FakeStore
from app.entities.user import UserEntity
from app.repositories.interfaces.user_repository import UserRepository


class FakeUserRepository(UserRepository):
    def __init__(self, store: FakeStore) -> None:
        self.store = store

    async def get_by_id(self, id: UUID) -> UserEntity | None:
        return self.store.users_by_id.get(str(id))

    async def get_by_email(self, email: str) -> UserEntity | None:
        user_id = self.store.users_by_email.get(email.lower())
        if user_id is None:
            return None
        return self.store.users_by_id.get(user_id)

    async def list_users(self, page: int, page_size: int) -> tuple[list[UserEntity], int]:
        users = sorted(self.store.users_by_id.values(), key=lambda item: item.created_at)
        total = len(users)
        start = (page - 1) * page_size
        end = start + page_size
        return users[start:end], total

    async def create(self, entity: UserEntity) -> UserEntity:
        self.store.users_by_id[str(entity.id)] = entity
        self.store.users_by_email[entity.email.lower()] = str(entity.id)
        return entity

    async def update(self, entity: UserEntity) -> UserEntity:
        entity.updated_at = datetime.now(UTC)
        self.store.users_by_id[str(entity.id)] = entity
        self.store.users_by_email[entity.email.lower()] = str(entity.id)
        return entity
