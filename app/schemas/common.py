from datetime import datetime

from pydantic import BaseModel


class MessageResponse(BaseModel):
    message: str


class ErrorResponse(BaseModel):
    code: str
    message: str
    details: dict | list[dict] | None = None


class RootResponse(BaseModel):
    name: str
    version: str
    docs: str


class HealthResponse(BaseModel):
    status: str
    db: str


class SessionResponse(BaseModel):
    id: str
    jti: str
    is_revoked: bool
    expires_at: datetime
    created_at: datetime
    last_used_at: datetime


class SessionListResponse(BaseModel):
    items: list[SessionResponse]
