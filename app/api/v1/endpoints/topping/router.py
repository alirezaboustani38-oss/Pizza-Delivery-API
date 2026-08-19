import uuid
import logging
from typing import List, Annotated

from fastapi import APIRouter, Depends, Request, Response, status, HTTPException
from sqlalchemy.orm import Session

import app.api.v1.endpoints.topping.crud as topping_crud
from app.api.v1.endpoints.topping.schemas import ToppingSchema, ToppingCreateSchema, ToppingListItemSchema
from app.database.connection import SessionLocal

router = APIRouter()

ITEM_NOT_FOUND = 'Item not found'

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get('', response_model=List[ToppingListItemSchema], tags=['topping'])
def get_all_toppings(db: Annotated[Session, Depends(get_db)]):
    logging.info('GET /topping called to fetch all toppings')
    toppings = topping_crud.get_all_toppings(db)
    logging.info('GET /topping returned {} toppings'.format(len(toppings) if toppings else 0))
    return toppings


@router.post('', response_model=ToppingSchema, status_code=status.HTTP_201_CREATED, tags=['topping'])
def create_topping(
    topping: ToppingCreateSchema,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
):
    logging.info('POST /topping called with name {}'.format(topping.name))
    topping_found = topping_crud.get_topping_by_name(topping.name, db)

    if topping_found:
        logging.warning('POST /topping conflict - topping already exists with name {}'.format(topping.name))
        raise HTTPException(status_code=status.HTTP_409_CONFLICT)

    new_topping = topping_crud.create_topping(topping, db)
    logging.info('POST /topping created topping with id {}'.format(new_topping.id))
    return new_topping


@router.put('/{topping_id}', response_model=ToppingSchema, tags=['topping'])
def update_topping(
    topping_id: uuid.UUID,
    changed_topping: ToppingCreateSchema,
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
):
    logging.info('PUT /topping called for id {}'.format(topping_id))
    topping_found = topping_crud.get_topping_by_id(topping_id, db)
    updated_topping = None

    if topping_found:
        if topping_found.name == changed_topping.name:
            logging.info('PUT /topping updating existing topping with same name id {}'.format(topping_id))
            topping_crud.update_topping(topping_found, changed_topping, db)
            logging.info('PUT /topping updated successfully id {}'.format(topping_id))
            return Response(status_code=status.HTTP_204_NO_CONTENT)
        else:
            topping_name_found = topping_crud.get_topping_by_name(changed_topping.name, db)
            if topping_name_found:
                logging.warning('PUT /topping conflict - name already exists {}'.format(changed_topping.name))
                raise HTTPException(status_code=status.HTTP_409_CONFLICT)
            else:
                logging.info('PUT /topping creating new topping instead of update name={}'.format(changed_topping.name))
                updated_topping = topping_crud.create_topping(changed_topping, db)
                response.status_code = status.HTTP_201_CREATED
                logging.info('PUT /topping created new topping with id {}'.format(updated_topping.id))
    else:
        logging.error('PUT /topping topping not found id {}'.format(topping_id))
        raise HTTPException(status_code=404, detail=ITEM_NOT_FOUND)

    return updated_topping


@router.get('/{topping_id}', response_model=ToppingSchema, tags=['topping'])
def get_topping(
    topping_id: uuid.UUID,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
):
    logging.info('GET /topping/{} called'.format(topping_id))
    topping = topping_crud.get_topping_by_id(topping_id, db)

    if not topping:
        logging.warning('GET /topping/{} not found'.format(topping_id))
        raise HTTPException(status_code=404, detail=ITEM_NOT_FOUND)

    logging.info('GET /topping/{} successful'.format(topping_id))
    return topping


@router.delete('/{topping_id}', response_model=None, tags=['topping'])
def delete_topping(topping_id: uuid.UUID, db: Annotated[Session, Depends(get_db)]):
    logging.info('DELETE /topping/{} called'.format(topping_id))
    topping = topping_crud.get_topping_by_id(topping_id, db)

    if not topping:
        logging.warning('DELETE /topping/{} not found'.format(topping_id))
        raise HTTPException(status_code=404, detail=ITEM_NOT_FOUND)

    topping_crud.delete_topping_by_id(topping_id, db)
    logging.info('DELETE /topping/{} deleted successfully'.format(topping_id))
    return Response(status_code=status.HTTP_204_NO_CONTENT)