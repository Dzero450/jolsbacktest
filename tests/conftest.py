import os

import pytest

os.environ.setdefault("SECRET_KEY", "UnitTestSecretKeyWith32BytesMinimum!!")

from app.core.rate_limit import reset_rate_limiter_state
from app.db.fake_store import fake_store
from app.main import create_app


@pytest.fixture(autouse=True)
def reset_fake_store() -> None:
    fake_store.clear_store()
    reset_rate_limiter_state()


@pytest.fixture
def app():
    return create_app()
