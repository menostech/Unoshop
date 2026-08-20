from fastapi import APIRouter

from app.routers.public import assets, products

router = APIRouter()
router.include_router(assets.router)
router.include_router(products.router)