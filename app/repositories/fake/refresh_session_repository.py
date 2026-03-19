from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from app.db.fake_store import FakeStore
from app.entities.refresh_session import RefreshSessionEntity
from app.repositories.interfaces.refresh_session_repository import RefreshSessionRepository


class FakeRefreshSessionRepository(RefreshSessionRepository):
    def __init__(self, store: FakeStore) -> None:
        self.store = store

    async def create_session(self, entity: RefreshSessionEntity) -> RefreshSessionEntity:
        self.store.sessions_by_jti[str(entity.jti)] = entity
        return entity

    async def get_session_by_jti(self, jti: UUID) -> RefreshSessionEntity | None:
        return self.store.sessions_by_jti.get(str(jti))

    async def list_sessions_for_user(self, user_id: UUID) -> list[RefreshSessionEntity]:
        sessions = [
            session
            for session in self.store.sessions_by_jti.values()
            if session.user_id == user_id and not session.is_revoked
        ]
        return sorted(sessions, key=lambda item: item.created_at)

    async def revoke_session(self, jti: UUID) -> None:
        session = self.store.sessions_by_jti.get(str(jti))
        if session is not None:
            session.is_revoked = True
            session.last_used_at = datetime.now(UTC)

    async def revoke_all_sessions_for_user(self, user_id: UUID) -> int:
        now = datetime.now(UTC)
        revoked = 0
        for session in self.store.sessions_by_jti.values():
            if session.user_id == user_id and not session.is_revoked:
                session.is_revoked = True
                session.last_used_at = now
                revoked += 1
        return revoked
