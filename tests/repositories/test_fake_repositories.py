from uuid import uuid4

from app.db.fake_store import fake_store
from app.entities.refresh_session import RefreshSessionEntity
from app.entities.user import UserEntity
from app.models.role import RoleEnum
from app.repositories.fake.refresh_session_repository import FakeRefreshSessionRepository
from app.repositories.fake.user_repository import FakeUserRepository


async def test_user_repository_crud_and_list() -> None:
    repository = FakeUserRepository(fake_store)
    user = UserEntity.create(
        email="repo@example.com",
        full_name="Repo User",
        hashed_password="hashed",
        role=RoleEnum.USER,
    )

    created = await repository.create(user)
    fetched = await repository.get_by_id(created.id)
    listed, total = await repository.list_users(page=1, page_size=10)

    assert fetched is not None
    assert fetched.email == "repo@example.com"
    assert total == 1
    assert listed[0].id == created.id


async def test_refresh_session_repository_revoke_behaviors() -> None:
    repository = FakeRefreshSessionRepository(fake_store)
    session = RefreshSessionEntity.create(
        user_id=uuid4(),
        jti=uuid4(),
        expires_in_days=7,
    )

    created = await repository.create_session(session)
    assert await repository.get_session_by_jti(created.jti) is not None

    await repository.revoke_session(created.jti)
    revoked = await repository.get_session_by_jti(created.jti)
    assert revoked is not None
    assert revoked.is_revoked is True
