import uuid

from sqlalchemy.orm import Session
import logging

from app.api.v1.endpoints.beverage.schemas import BeverageCreateSchema
from app.database.models import Beverage


def create_beverage(schema: BeverageCreateSchema, db: Session):
    logging.info('Creating beverage with name {}'.format(schema.name))
    entity = Beverage(**schema.dict())
    db.add(entity)
    db.commit()
    logging.info('Beverage created with id {} and name {}'.format(entity.id, entity.name))
    return entity


def get_beverage_by_id(beverage_id: uuid.UUID, db: Session):
    logging.info('Fetching beverage with id {}'.format(beverage_id))

    entity = db.query(Beverage).filter(Beverage.id == beverage_id).first()

    if entity:
        logging.info('Beverage found with id {}'.format(beverage_id))
    else:
        logging.warning('Beverage not found with id {}'.format(beverage_id))
    return entity


def get_beverage_by_name(beverage_name: str, db: Session):
    logging.info('Fetching beverage with name {}'.format(beverage_name))
    entity = db.query(Beverage).filter(Beverage.name == beverage_name).first()
    if entity:
        logging.info('Beverage found with name {}'.format(beverage_name))
    else:
        logging.warning('Beverage not found with name {}'.format(beverage_name))
    return entity


def get_all_beverages(db: Session):
    logging.info('Fetching all beverages')

    entities = db.query(Beverage).all()

    logging.info('Fetched {} beverages'.format(len(entities)))

    return entities


def update_beverage(beverage: Beverage, changed_beverage: BeverageCreateSchema, db: Session):
    logging.info('Updating beverage with id {}'.format(beverage.id))
    for key, value in changed_beverage.dict().items():
        setattr(beverage, key, value)

    db.commit()
    db.refresh(beverage)
    logging.info('Updated beverage with id {}'.format(beverage.id))
    return beverage


def delete_beverage_by_id(beverage_id: uuid.UUID, db: Session):
    logging.info('Deleting beverage with id {}'.format(beverage_id))
    entity = get_beverage_by_id(beverage_id, db)
    if entity:
        db.delete(entity)
        db.commit()
        logging.info('Deleted beverage with id {}'.format(beverage_id))
    else:
        logging.warning('Beverage not found for deletion with id {}'.format(beverage_id))
