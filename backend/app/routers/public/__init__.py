from fastapi import APIRouter

from app.routers.public import assets

router = APIRouter()
router.include_router(assets.router)