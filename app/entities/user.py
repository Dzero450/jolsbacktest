from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, EmailStr

from app.models.role import RoleEnum


class UserEntity(BaseModel):
    id: UUID
    email: EmailStr
    full_name: str
    role: RoleEnum
    hashed_password: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    @classmethod
    def create(
        cls,
        email: str,
        full_name: str,
        hashed_password: str,
        role: RoleEnum,
        is_active: bool = True,
    ) -> "UserEntity":
        now = datetime.now(UTC)
        return cls(
            id=uuid4(),
            email=email,
            full_name=full_name,
            role=role,
            hashed_password=hashed_password,
            is_active=is_active,
            created_at=now,
            updated_at=now,
        )
