import uuid
import logging
from typing import List, Annotated

from fastapi import APIRouter, Depends, Request, Response, status, HTTPException
from sqlalchemy.orm import Session

import app.api.v1.endpoints.dough.crud as dough_crud
from app.api.v1.endpoints.dough.schemas import (
    DoughSchema,
    DoughCreateSchema,
    DoughListItemSchema,
)
from app.database.connection import SessionLocal

router = APIRouter()


def item_not_found():
    return 'Item not found'


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get('', response_model=List[DoughListItemSchema], tags=['dough'])
def get_all_doughs(
    db: Annotated[Session, Depends(get_db)],
):
    logging.info('GET /dough called')

    doughs = dough_crud.get_all_doughs(db)

    logging.info('GET /dough returned {} doughs'.format(len(doughs)))

    return doughs


@router.post(
    '',
    response_model=DoughSchema,
    status_code=status.HTTP_201_CREATED,
    tags=['dough'],
)
def create_dough(
    dough: DoughCreateSchema,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
):
    logging.info(
        'POST /dough called name {}'.format(
            dough.name
        )
    )

    dough_found = dough_crud.get_dough_by_name(dough.name, db)

    if dough_found:
        logging.warning(
            'POST /dough dough already exists name {}'.format(
                dough.name
            )
        )
        raise HTTPException(status_code=status.HTTP_409_CONFLICT)

    new_dough = dough_crud.create_dough(dough, db)

    logging.info(
        'POST /dough created dough_id {}'.format(
            new_dough.id
        )
    )

    return new_dough


@router.put('/{dough_id}', response_model=None, tags=['dough'])
def update_dough(
    dough_id: uuid.UUID,
    changed_dough: DoughCreateSchema,
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
):
    logging.info(
        'PUT /dough/{} called'.format(
            dough_id
        )
    )

    dough_found = dough_crud.get_dough_by_id(dough_id, db)

    if not dough_found:
        logging.warning(
            'PUT /dough/{} dough not found'.format(
                dough_id
            )
        )
        raise HTTPException(status_code=404, detail=item_not_found())

    if dough_found.name == changed_dough.name:
        dough_crud.update_dough(dough_found, changed_dough, db)

        logging.info(
            'PUT /dough/{} updated existing dough'.format(
                dough_id
            )
        )

        return Response(status_code=status.HTTP_204_NO_CONTENT)

    dough_name_found = dough_crud.get_dough_by_name(
        changed_dough.name,
        db
    )

    if dough_name_found:
        logging.warning(
            'PUT /dough/{} conflict name {}'.format(
                dough_id,
                changed_dough.name
            )
        )
        raise HTTPException(status_code=status.HTTP_409_CONFLICT)

    updated_dough = dough_crud.create_dough(changed_dough, db)

    response.status_code = status.HTTP_201_CREATED

    logging.info(
        'PUT /dough/{} created replacement dough {}'.format(
            dough_id,
            updated_dough.id
        )
    )

    return updated_dough


@router.get('/{dough_id}', response_model=DoughSchema, tags=['dough'])
def get_dough(
    dough_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
):
    logging.info(
        'GET /dough/{} called'.format(
            dough_id
        )
    )

    dough = dough_crud.get_dough_by_id(dough_id, db)

    if not dough:
        logging.warning(
            'GET /dough/{} dough not found'.format(
                dough_id
            )
        )
        raise HTTPException(status_code=404, detail=item_not_found())

    logging.info(
        'GET /dough/{} returned dough'.format(
            dough_id
        )
    )

    return dough


@router.delete('/{dough_id}', response_model=None, tags=['dough'])
def delete_dough(
    dough_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
):
    logging.info(
        'DELETE /dough/{} called'.format(
            dough_id
        )
    )

    dough = dough_crud.get_dough_by_id(dough_id, db)

    if not dough:
        logging.warning(
            'DELETE /dough/{} dough not found'.format(
                dough_id
            )
        )
        raise HTTPException(status_code=404, detail=item_not_found())

    dough_crud.delete_dough_by_id(dough_id, db)

    logging.info(
        'DELETE /dough/{} deleted'.format(
            dough_id
        )
    )

    return Response(status_code=status.HTTP_204_NO_CONTENT)