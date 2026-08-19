import logging
import uuid
from typing import List, Annotated

from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from starlette.responses import Response

import app.api.v1.endpoints.user.crud as user_crud
from app.api.v1.endpoints.user.schemas import UserSchema, UserCreateSchema
from app.database.connection import SessionLocal

router = APIRouter()


def get_string_item_not_found():
    return 'Item not found'


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get('', response_model=List[UserSchema], tags=['user'])
def get_all_users(
    db: Annotated[Session, Depends(get_db)],
):
    logging.info('GET /user called to fetch all users')
    users = user_crud.get_all_users(db)
    logging.info('GET /user returned {} users'.format(len(users) if users else 0))
    return users


@router.post('', response_model=UserSchema, status_code=status.HTTP_201_CREATED, tags=['user'])
def create_user(user: UserCreateSchema, db: Annotated[Session, Depends(get_db)]):
    logging.info('POST /user called with username {}'.format(user.username))
    new_user = user_crud.create_user(user, db)
    logging.info('POST /user created user with id {}'.format(new_user.id))
    return new_user


@router.put('/{user_id}', response_model=None, tags=['user'])
def update_user(
    user_id: uuid.UUID,
    changed_user: UserCreateSchema,
    db: Annotated[Session, Depends(get_db)],
):
    logging.info('PUT /user called for id {}'.format(user_id))
    user_found = user_crud.get_user_by_id(user_id, db)

    if user_found:
        logging.info('PUT /user updating existing user id {}'.format(user_id))
        user_crud.update_user(user_found, changed_user, db)
        logging.info('PUT /user updated successfully id {}'.format(user_id))
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    else:
        logging.error('User {} not found'.format(user_id))
        raise HTTPException(status_code=404, detail= get_string_item_not_found())


@router.get('/{user_id}', response_model=UserSchema, tags=['user'])
def get_user(user_id: uuid.UUID, response: Response, db: Annotated[Session, Depends(get_db)]):
    logging.info('GET /user/{} called'.format(user_id))
    user_found = user_crud.get_user_by_id(user_id, db)
    if not user_found:
        logging.warning('GET /user/{} not found'.format(user_id))
        raise HTTPException(status_code=404, detail= get_string_item_not_found())

    logging.info('GET /user/{} successful'.format(user_id))
    return user_found


@router.delete('/{user_id}', response_model=None, tags=['user'])
def delete_user(
    user_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
):
    logging.info('DELETE /user/{} called'.format(user_id))
    user_found = user_crud.get_user_by_id(user_id, db)

    if not user_found:
        logging.warning('DELETE /user/{} not found'.format(user_id))
        raise HTTPException(status_code=404, detail= get_string_item_not_found())

    user_crud.delete_user_by_id(user_id, db)
    logging.info('DELETE /user/{} deleted successfully'.format(user_id))
    return Response(status_code=status.HTTP_204_NO_CONTENT)
