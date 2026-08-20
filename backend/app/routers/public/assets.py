import mimetypes
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models import Material, Model

router = APIRouter(tags=["public assets"])


def _file_response(request: Request, relative_path: str) -> FileResponse:
    path = request.app.state.storage.resolve(relative_path)
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Stored file not found")
    media_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    return FileResponse(path, media_type=media_type)


@router.get("/api/assets/models/{model_id}")
def get_model_asset(
    model_id: uuid.UUID,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
):
    record = db.get(Model, model_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Model not found")
    return _file_response(request, record.file_path)


@router.get("/api/assets/materials/{material_id}")
def get_material_asset(
    material_id: uuid.UUID,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
):
    record = db.get(Material, material_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Material not found")
    return _file_response(request, record.file_path)