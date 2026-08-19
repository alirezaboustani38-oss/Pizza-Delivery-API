import uuid
from typing import List, Annotated
import logging
from fastapi import APIRouter, Depends, Request, Response, status, HTTPException
from sqlalchemy.orm import Session

import app.api.v1.endpoints.beverage.crud as beverage_crud
from app.api.v1.endpoints.beverage.schemas import BeverageSchema, BeverageCreateSchema, BeverageListItemSchema
from app.database.connection import SessionLocal


def item_not_found():
    return 'Item not found'




def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


router = APIRouter()


@router.get('', response_model=List[BeverageListItemSchema], tags=['beverage'])
def get_all_beverages(db: Annotated[Session, Depends(get_db)]):
    logging.info('GET /beverage called to fetch all beverages')

    beverages = beverage_crud.get_all_beverages(db)
    logging.info('GET /beverage returned {} beverages'.format(len(beverages)))
    return beverages


@router.post('', response_model=BeverageSchema, status_code=status.HTTP_201_CREATED, tags=['beverage'])
def create_beverage(beverage: BeverageCreateSchema, request: Request, db: Annotated[Session, Depends(get_db)]):
    logging.info('POST /beverage called with name {}'.format(beverage.name))
    beverage_found = beverage_crud.get_beverage_by_name(beverage.name, db)

    if beverage_found:
        logging.warning('POST /beverage conflict - beverage already exists with name {}'.format(beverage.name))
        raise HTTPException(status_code=status.HTTP_409_CONFLICT)

    new_beverage = beverage_crud.create_beverage(beverage, db)
    logging.info('POST /beverage created beverage with id {}'.format(new_beverage.id))
    return new_beverage


@router.put('/{beverage_id}', response_model=BeverageSchema, tags=['beverage'])
def update_beverage(
    beverage_id: uuid.UUID,
    changed_beverage: BeverageCreateSchema,
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
):
    logging.info('PUT /beverage called for id {}'.format(beverage_id))
    beverage_found = beverage_crud.get_beverage_by_id(beverage_id, db)

    if beverage_found:
        if beverage_found.name == changed_beverage.name:
            logging.info('PUT /beverage updating existing beverage with same name id {}'.format(beverage_id))
            beverage_crud.update_beverage(beverage_found, changed_beverage, db)
            logging.info('PUT /beverage updated successfully id {}'.format(beverage_id))
            return Response(status_code=status.HTTP_204_NO_CONTENT)
        else:
            beverage_name_found = beverage_crud.get_beverage_by_name(changed_beverage.name, db)
            if beverage_name_found:
                logging.warning('PUT /beverage conflict - name already exists {}'.format(changed_beverage.name))
                raise HTTPException(status_code=status.HTTP_409_CONFLICT)
            else:
                logging.info(
                    'PUT /beverage creating new beverage instead of update name={}'.format(changed_beverage.name))

                updated_beverage = beverage_crud.create_beverage(changed_beverage, db)
                response.status_code = status.HTTP_201_CREATED
                logging.info('PUT /beverage created new beverage with id {}'.format(updated_beverage.id))
    else:
        logging.error('PUT /beverage beverage not found id {}'.format(beverage_id))
        raise HTTPException(status_code=404, detail=item_not_found()) #NOSONAR

    return updated_beverage


@router.get('/{beverage_id}', response_model=BeverageSchema, tags=['beverage'])
def get_beverage(
    beverage_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
):
    logging.info('GET /beverage/{} called'.format(beverage_id))
    beverage = beverage_crud.get_beverage_by_id(beverage_id, db)

    if not beverage:
        logging.warning('GET /beverage/{} not found'.format(beverage_id))
        raise HTTPException(status_code=404, detail=item_not_found()) #NOSONAR
    logging.info('GET /beverage/{} successful'.format(beverage_id))
    return beverage


@router.delete('/{beverage_id}', response_model=None, tags=['beverage'])
def delete_beverage(beverage_id: uuid.UUID, db: Annotated[Session, Depends(get_db)]):
    logging.info('DELETE /beverage/{} called'.format(beverage_id))
    beverage = beverage_crud.get_beverage_by_id(beverage_id, db)

    if not beverage:
        logging.warning('DELETE /beverage/{} not found'.format(beverage_id))
        raise HTTPException(status_code=404, detail=item_not_found()) #NOSONAR

    beverage_crud.delete_beverage_by_id(beverage_id, db)
    logging.info('DELETE /beverage/{} deleted successfully'.format(beverage_id))
    return Response(status_code=status.HTTP_204_NO_CONTENT)
