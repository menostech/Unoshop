from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import Settings
from app.core.db import Base, build_engine, build_sessionmaker
from app.routers.admin import router as admin_router
from app.routers.auth import router as auth_router
from app.routers.commerce_admin import router as commerce_admin_router
from app.routers.cart import router as cart_router
from app.routers.orders import router as orders_router
from app.routers.public import router as public_router
from app.services.storage import StorageService


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        Base.metadata.create_all(app.state.engine)
        app.state.storage.ensure_dirs()
        yield

    app = FastAPI(title="Unoshop API", lifespan=lifespan)
    app.state.settings = settings
    app.state.engine = build_engine(settings.database_url)
    app.state.sessionmaker = build_sessionmaker(app.state.engine)
    app.state.storage = StorageService(settings.storage_dir)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(admin_router)
    app.include_router(commerce_admin_router)
    app.include_router(auth_router)
    app.include_router(cart_router)
    app.include_router(orders_router)
    app.include_router(public_router)
    return app


app = create_app()