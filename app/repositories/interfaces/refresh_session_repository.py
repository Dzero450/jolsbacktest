from abc import ABC, abstractmethod
from uuid import UUID

from app.entities.refresh_session import RefreshSessionEntity


class RefreshSessionRepository(ABC):
    @abstractmethod
    async def create_session(self, entity: RefreshSessionEntity) -> RefreshSessionEntity: ...

    @abstractmethod
    async def get_session_by_jti(self, jti: UUID) -> RefreshSessionEntity | None: ...

    @abstractmethod
    async def list_sessions_for_user(self, user_id: UUID) -> list[RefreshSessionEntity]: ...

    @abstractmethod
    async def revoke_session(self, jti: UUID) -> None: ...

    @abstractmethod
    async def revoke_all_sessions_for_user(self, user_id: UUID) -> int: ...
