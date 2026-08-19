import uuid
import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session

import app.api.v1.endpoints.sauce.crud as sauce_crud
from app.api.v1.endpoints.sauce.schema import SauceCreateSchema, SauceListItemSchema
from app.database.connection import SessionLocal

router = APIRouter()

ITEM_NOT_FOUND = 'Item not found'


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post('', response_model=SauceListItemSchema, status_code=status.HTTP_201_CREATED, tags=['sauce'])
def create_sauce(schema: SauceCreateSchema, db: Session = Depends(get_db)):
    logging.info(f'POST /sauces - creating {schema.name}')

    return sauce_crud.create_sauce(schema, db)


@router.get('', response_model=List[SauceListItemSchema], tags=['sauce'])
def get_all_sauces(db: Session = Depends(get_db)):
    logging.info('GET /sauces')

    return sauce_crud.get_all_sauces(db)


@router.get('/{sauce_id}', response_model=SauceListItemSchema, tags=['sauce'])
def get_sauce_by_id(sauce_id: uuid.UUID, db: Session = Depends(get_db)):
    logging.info(f'GET /{sauce_id}')

    entity = sauce_crud.get_sauce_by_id(sauce_id, db)

    if not entity:
        logging.warning(f'Sauce not found: {sauce_id}')
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=ITEM_NOT_FOUND
        )

    return entity


@router.put('/{sauce_id}', response_model=SauceListItemSchema, tags=['sauce'])
def update_sauce(
    sauce_id: uuid.UUID,
    schema: SauceCreateSchema,
    db: Session = Depends(get_db)
):
    logging.info(f'PUT /{sauce_id}')

    entity = sauce_crud.get_sauce_by_id(sauce_id, db)

    if not entity:
        logging.warning(f'Sauce not found: {sauce_id}')
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=ITEM_NOT_FOUND
        )

    return sauce_crud.update_sauce(entity, schema, db)


@router.delete('/{sauce_id}', status_code=status.HTTP_204_NO_CONTENT, tags=['sauce'])
def delete_sauce(sauce_id: uuid.UUID, db: Session = Depends(get_db)):
    logging.info(f'DELETE /sauce/{sauce_id}')

    entity = sauce_crud.get_sauce_by_id(sauce_id, db)

    if not entity:
        logging.warning(f'Sauce not found: {sauce_id}')
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=ITEM_NOT_FOUND
        )

    sauce_crud.delete_sauce_by_id(sauce_id, db)

    return Response(status_code=status.HTTP_204_NO_CONTENT)