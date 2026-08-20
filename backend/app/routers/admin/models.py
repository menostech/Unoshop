import json
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, Response, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models import Model
from app.schemas.model import ModelOut, ModelUpdate
from app.services.storage import StorageError

router = APIRouter(prefix="/models", tags=["admin models"])


def _get_model_or_404(db: Session, model_id: uuid.UUID) -> Model:
    record = db.get(Model, model_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Model not found")
    return record


def _parse_tags(tags: str) -> list[str]:
    try:
        parsed = json.loads(tags)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="tags must be a JSON array of strings")
    if not isinstance(parsed, list) or not all(isinstance(t, str) for t in parsed):
        raise HTTPException(status_code=400, detail="tags must be a JSON array of strings")
    return parsed


@router.post("", response_model=ModelOut, status_code=201)
async def create_model(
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
        rel_path = storage.save_model(content, file.filename or "", settings.max_model_size_mb)
    except StorageError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    record = Model(
        name=name,
        description=description,
        tags=_parse_tags(tags),
        file_path=rel_path,
        original_filename=file.filename or "",
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("", response_model=list[ModelOut])
def list_models(db: Annotated[Session, Depends(get_db)]):
    return db.scalars(select(Model).order_by(Model.created_at.desc())).all()


@router.get("/{model_id}", response_model=ModelOut)
def get_model(model_id: uuid.UUID, db: Annotated[Session, Depends(get_db)]):
    return _get_model_or_404(db, model_id)


@router.patch("/{model_id}", response_model=ModelOut)
def update_model(
    model_id: uuid.UUID,
    payload: ModelUpdate,
    db: Annotated[Session, Depends(get_db)],
):
    record = _get_model_or_404(db, model_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(record, field, value)
    db.commit()
    db.refresh(record)
    return record


@router.delete("/{model_id}", status_code=204)
def delete_model(
    model_id: uuid.UUID,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
):
    record = _get_model_or_404(db, model_id)
    request.app.state.storage.delete(record.file_path)
    db.delete(record)
    db.commit()
    return Response(status_code=204)
