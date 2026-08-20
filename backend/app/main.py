from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import Settings
from app.core.db import Base, build_engine, build_sessionmaker
from app.routers.admin import router as admin_router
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
    app.include_router(admin_router)
    app.include_router(public_router)
    return app


app = create_app()