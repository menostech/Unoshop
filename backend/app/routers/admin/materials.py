import json
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, Response, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models import Material
from app.schemas.material import MaterialOut, MaterialUpdate
from app.services.storage import StorageError

router = APIRouter(prefix="/materials", tags=["admin materials"])


def _get_material_or_404(db: Session, material_id: uuid.UUID) -> Material:
    record = db.get(Material, material_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Material not found")
    return record


def _parse_tags(tags: str) -> list[str]:
    try:
        parsed = json.loads(tags)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="tags must be a JSON array of strings")
    if not isinstance(parsed, list) or not all(isinstance(t, str) for t in parsed):
        raise HTTPException(status_code=400, detail="tags must be a JSON array of strings")
    return parsed


@router.post("", response_model=MaterialOut, status_code=201)
async def create_material(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    file: Annotated[UploadFile, File()],
    name: Annotated[str, Form(min_length=1, max_length=255)],
    description: Annotated[str, Form()] = "",
    tags: Annotated[str, Form()] = "[]",
):
    settings = request.app.state.settings
    storage = request.app.state.storage
    content = await file.read()
    try:
        rel_path = storage.save_material(content, file.filename or "", settings.max_material_size_mb)
    except StorageError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    record = Material(
        name=name,
        description=description,
        tags=_parse_tags(tags),
        texture_map={"albedo": rel_path},
        file_path=rel_path,
        original_filename=file.filename or "",
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("", response_model=list[MaterialOut])
def list_materials(db: Annotated[Session, Depends(get_db)]):
    return db.scalars(select(Material).order_by(Material.created_at.desc())).all()


@router.get("/{material_id}", response_model=MaterialOut)
def get_material(material_id: uuid.UUID, db: Annotated[Session, Depends(get_db)]):
    return _get_material_or_404(db, material_id)


@router.patch("/{material_id}", response_model=MaterialOut)
def update_material(
    material_id: uuid.UUID,
    payload: MaterialUpdate,
    db: Annotated[Session, Depends(get_db)],
):
    record = _get_material_or_404(db, material_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(record, field, value)
    db.commit()
    db.refresh(record)
    return record


@router.delete("/{material_id}", status_code=204)
def delete_material(
    material_id: uuid.UUID,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
):
    record = _get_material_or_404(db, material_id)
    request.app.state.storage.delete(record.file_path)
    db.delete(record)
    db.commit()
    return Response(status_code=204)