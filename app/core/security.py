from __future__ import annotations

from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import bcrypt
import jwt

from app.entities.user import UserEntity
from app.exceptions import InvalidCredentialsError, TokenExpiredError
from app.models.role import RoleEnum
from app.schemas.auth import TokenPayload

DUMMY_HASH = bcrypt.hashpw(b"DummyPassword1", bcrypt.gensalt()).decode("utf-8")


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), hashed_password.encode("utf-8"))


def verify_dummy_password(password: str) -> None:
    bcrypt.checkpw(password.encode("utf-8"), DUMMY_HASH.encode("utf-8"))


def create_access_token(user: UserEntity, secret_key: str, expire_minutes: int) -> str:
    role = user.role.value if isinstance(user.role, RoleEnum) else str(user.role)
    payload = {
        "sub": str(user.id),
        "role": role,
        "type": "access",
        "exp": datetime.now(UTC) + timedelta(minutes=expire_minutes),
    }
    return jwt.encode(payload, secret_key, algorithm="HS256")


def create_refresh_token(user_id: UUID, secret_key: str, expire_days: int) -> tuple[str, UUID]:
    jti = uuid4()
    payload = {
        "sub": str(user_id),
        "type": "refresh",
        "jti": str(jti),
        "exp": datetime.now(UTC) + timedelta(days=expire_days),
    }
    return jwt.encode(payload, secret_key, algorithm="HS256"), jti


def decode_token(token: str, secret_key: str, expected_type: str) -> TokenPayload:
    try:
        payload = jwt.decode(token, secret_key, algorithms=["HS256"])
    except jwt.ExpiredSignatureError as exc:
        raise TokenExpiredError() from exc
    except jwt.InvalidTokenError as exc:
        raise InvalidCredentialsError(message="Invalid token.") from exc
    token_payload = TokenPayload.model_validate(payload)
    if token_payload.type != expected_type:
        raise InvalidCredentialsError(message="Invalid token type.")
    return token_payload


def role_from_claim(claim: str | None) -> RoleEnum:
    try:
        return RoleEnum(claim or RoleEnum.USER.value)
    except ValueError as exc:
        raise InvalidCredentialsError(message="Invalid token role.") from exc
