from fastapi import APIRouter, Depends

from app.core.auth import require_admin
from app.routers.admin import models

router = APIRouter(prefix="/api/admin", dependencies=[Depends(require_admin)])
router.include_router(models.router)
