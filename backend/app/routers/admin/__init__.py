from fastapi import APIRouter, Depends

from app.core.auth import require_admin

router = APIRouter(prefix="/api/admin", dependencies=[Depends(require_admin)])


@router.get("/ping")
def ping():
    return {"ok": True}
