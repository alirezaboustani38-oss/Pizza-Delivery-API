import logging
import uuid

from sqlalchemy.orm import Session

from app.api.v1.endpoints.user.schemas import UserCreateSchema
from app.database.models import Order
from app.database.models import User


def create_user(schema: UserCreateSchema, db: Session):
    entity = User(**schema.model_dump())
    db.add(entity)
    db.commit()
    logging.info('User created with username {}'.format(entity.username))
    return entity


def get_user_by_username(username: str, db: Session):
    logging.info('Fetching user with name {}'.format(username))
    entity = db.query(User).filter(User.username == username).first()
    if entity:
        logging.info('User found with username {}'.format(username))
    else:
        logging.warning('User not found with username {}'.format(username))
    return entity


def get_user_by_id(user_id: uuid.UUID, db: Session):
    logging.info('Fetching user with id {}'.format(user_id))
    entity = db.query(User).filter(User.id == user_id).first()
    if entity:
        logging.info('User found with id {}'.format(user_id))
    else:
        logging.warning('User not found with id {}'.format(user_id))
    return entity


def get_all_users(db: Session):
    logging.info('Fetching all users')
    entities = db.query(User).all()
    if entities:
        logging.info('Fetched {} users'.format(len(entities)))
        return entities

    logging.info('No users found')
    return entities


def update_user(user: User, changed_user: UserCreateSchema, db: Session):
    logging.info('Updating user with id {}'.format(user.id))
    for key, value in changed_user.dict().items():
        setattr(user, key, value)

    db.commit()
    db.refresh(user)
    logging.info('Updated user with id {}'.format(user.id))
    return user


def delete_user_by_id(user_id: uuid.UUID, db: Session):
    logging.info('Deleting user with id {}'.format(user_id))
    entity = get_user_by_id(user_id, db)
    if entity:
        db.delete(entity)
        db.commit()
        logging.info('Deleted user with id {}'.format(user_id))
    else:
        logging.warning('User not found for deletion with id {}'.format(user_id))

def get_order_history_of_user(user_id: uuid.UUID, db: Session):
    logging.info('Fetching completed orders for user with id {}'.format(user_id))
    entities = db.query(Order).filter(Order.user_id == user_id).filter(Order.order_status == 'COMPLETED').all()
    if entities:
        logging.info('Fetched {} completed orders for user with id {}'.format(len(entities), user_id))
        return entities

    logging.info('No completed orders found for user with id {}'.format(user_id))
    return entities


def get_open_orders_of_user(user_id: uuid.UUID, db: Session):
    logging.info('Fetching open orders for user with id {}'.format(user_id))
    entities = db.query(Order).filter(Order.user_id == user_id).filter(Order.order_status != 'COMPLETED').all()

    if entities:
        logging.info('Fetched {} open orders for user with id {}'.format(len(entities), user_id))
        return entities

    logging.info('No open orders found for user with id {}'.format(user_id))
    return entities


def get_all_not_completed_orders(db: Session):
    logging.info('Fetching all not completed orders')
    entities = db.query(Order).filter(Order.order_status != 'COMPLETED').all()

    if entities:
        logging.info('Fetched {} not completed orders'.format(len(entities)))
        return entities

    logging.info('No not completed orders found')
    return entities
