from app.entities.refresh_session import RefreshSessionEntity
from app.entities.user import UserEntity


class FakeStore:
    def __init__(self) -> None:
        self.clear_store()

    def clear_store(self) -> None:
        self.users_by_id: dict[str, UserEntity] = {}
        self.users_by_email: dict[str, str] = {}
        self.sessions_by_jti: dict[str, RefreshSessionEntity] = {}


fake_store = FakeStore()
