from __future__ import annotations

from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

from pydantic import BaseModel


class RefreshSessionEntity(BaseModel):
    id: UUID
    user_id: UUID
    jti: UUID
    is_revoked: bool
    expires_at: datetime
    created_at: datetime
    last_used_at: datetime

    @classmethod
    def create(
        cls,
        user_id: UUID,
        jti: UUID,
        expires_in_days: int,
    ) -> "RefreshSessionEntity":
        now = datetime.now(UTC)
        return cls(
            id=uuid4(),
            user_id=user_id,
            jti=jti,
            is_revoked=False,
            expires_at=now + timedelta(days=expires_in_days),
            created_at=now,
            last_used_at=now,
        )
