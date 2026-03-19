from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.admin.routes import router as admin_router
from app.api.public.routes import router as public_router
from app.api.public.routes import system_router
from app.api.user.routes import router as user_router
from app.core.error_handlers import register_exception_handlers
from app.core.security import hash_password
from app.core.logging import request_logging_middleware
from app.core.rate_limit import limiter
from app.core.settings import get_settings
from app.db.fake_store import fake_store
from app.entities.user import UserEntity
from app.models.role import RoleEnum
from app.repositories.fake.user_repository import FakeUserRepository


def seed_data() -> None:
    settings = get_settings()
    user_repository = FakeUserRepository(fake_store)

    existing_admin = fake_store.users_by_email.get(str(settings.initial_admin_email).lower())
    if existing_admin is None:
        admin = UserEntity.create(
            email=str(settings.initial_admin_email),
            full_name="Initial Admin",
            hashed_password=hash_password(settings.initial_admin_password),
            role=RoleEnum.ADMIN,
        )
        fake_store.users_by_id[str(admin.id)] = admin
        fake_store.users_by_email[admin.email.lower()] = str(admin.id)

    demo_users = [
        ("demo1@example.com", "Demo User One", "Test1234"),
        ("demo2@example.com", "Demo User Two", "Test1234"),
        ("demo3@example.com", "Demo User Three", "Test1234"),
    ]
    for email, full_name, password in demo_users:
        if fake_store.users_by_email.get(email.lower()) is None:
            user = UserEntity.create(
                email=email,
                full_name=full_name,
                hashed_password=hash_password(password),
                role=RoleEnum.USER,
            )
            fake_store.users_by_id[str(user.id)] = user
            fake_store.users_by_email[user.email.lower()] = str(user.id)


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name, version=settings.app_version)
    app.state.limiter = limiter
    app.middleware("http")(request_logging_middleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_exception_handlers(app)
    app.include_router(system_router)
    app.include_router(public_router)
    app.include_router(user_router)
    app.include_router(admin_router)
    seed_data()
    return app


app = create_app()
