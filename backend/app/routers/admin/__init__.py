from fastapi import APIRouter, Depends

from app.core.auth import require_admin
from app.routers.admin import materials, models, products

router = APIRouter(prefix="/api/admin", dependencies=[Depends(require_admin)])
router.include_router(models.router)
router.include_router(materials.router)
router.include_router(products.router)