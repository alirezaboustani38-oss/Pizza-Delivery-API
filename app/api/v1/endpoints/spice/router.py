import uuid
from typing import List, Annotated

from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session

import app.api.v1.endpoints.spice.crud as spice_crud
from app.api.v1.endpoints.spice.schema import SpiceSchema, SpiceCreateSchema, SpiceListItemSchema
from app.database.connection import SessionLocal

router = APIRouter()
ITEM_NOT_FOUND = 'Item not found'


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get('', response_model=List[SpiceListItemSchema], tags=['spice'])
def get_all_spices(db: Annotated[Session, Depends(get_db)]):
    return spice_crud.get_all_spices(db)


@router.get('/{spice_id}', response_model=SpiceSchema, tags=['spice'])
def get_spice(spice_id: uuid.UUID, db: Annotated[Session, Depends(get_db)]):
    spice = spice_crud.get_spice_by_id(spice_id, db)
    if not spice:
        raise HTTPException(status_code=404, detail=ITEM_NOT_FOUND)
    return spice


@router.post('', response_model=SpiceSchema, status_code=status.HTTP_201_CREATED, tags=['spice'])
def create_spice(schema: SpiceCreateSchema, db: Annotated[Session, Depends(get_db)]):
    if spice_crud.get_spice_by_name(schema.name, db):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT)
    return spice_crud.create_spice(schema, db)


@router.put('/{spice_id}', response_model=SpiceSchema, tags=['spice'])
def update_spice(
    spice_id: uuid.UUID,
    schema: SpiceCreateSchema,
    db: Annotated[Session, Depends(get_db)],
):
    spice = spice_crud.get_spice_by_id(spice_id, db)
    if not spice:
        raise HTTPException(status_code=404, detail=ITEM_NOT_FOUND)
    existing = spice_crud.get_spice_by_name(schema.name, db)
    if existing and existing.id != spice_id:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT)
    return spice_crud.update_spice(spice, schema, db)


@router.delete('/{spice_id}', response_model=None, tags=['spice'])
def delete_spice(spice_id: uuid.UUID, db: Annotated[Session, Depends(get_db)]):
    if not spice_crud.get_spice_by_id(spice_id, db):
        raise HTTPException(status_code=404, detail=ITEM_NOT_FOUND)
    spice_crud.delete_spice_by_id(spice_id, db)
    return Response(status_code=status.HTTP_204_NO_CONTENT)