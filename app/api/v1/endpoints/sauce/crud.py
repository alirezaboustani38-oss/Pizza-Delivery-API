import uuid
import logging
from sqlalchemy.orm import Session

from app.api.v1.endpoints.sauce.schema import SauceListItemSchema, SauceCreateSchema
from app.database.models import Sauce


def create_sauce(schema: SauceCreateSchema, db: Session):
    logging.info(f'Creating sauce with name {schema.name}')

    entity = Sauce(**schema.dict())

    db.add(entity)
    db.commit()
    db.refresh(entity)

    logging.info(f'Sauce created with id {entity.id} and name {entity.name}')
    return entity

def get_sauce_by_id(sauce_id: uuid.UUID, db: Session):
    logging.info(f'Fetching sauce with id {sauce_id}')

    entity = db.query(Sauce).filter(Sauce.id == sauce_id).first()

    if entity:
        logging.info(f'Sauce found with id {sauce_id}')
    else:
        logging.warning(f'Sauce not found with id {sauce_id}')

    return entity


def get_all_sauces(db: Session):
    logging.info('Fetching all sauces')

    entities = db.query(Sauce).all()

    if not entities:
        logging.info('No sauces found')
        return []

    result = [
        SauceListItemSchema(
            id=e.id,
            name=e.name,
            price=e.price,
            description=e.description,
            spice_id=e.spice_id
        )
        for e in entities
    ]

    logging.info(f'Fetched {len(result)} sauces')
    return result


def update_sauce(sauce: Sauce, changed_sauce: SauceCreateSchema, db: Session):
    logging.info(f'Updating sauce with id {sauce.id}')

    for key, value in changed_sauce.dict().items():
        setattr(sauce, key, value)

    db.commit()
    db.refresh(sauce)

    logging.info(f'Updated sauce with id {sauce.id}')
    return sauce


def delete_sauce_by_id(sauce_id: uuid.UUID, db: Session):
    logging.info(f'Deleting sauce with id {sauce_id}')

    entity = get_sauce_by_id(sauce_id, db)

    if entity:
        db.delete(entity)
        db.commit()
        logging.info(f'Deleted sauce with id {sauce_id}')
    else:
        logging.warning(f'Sauce not found for deletion with id {sauce_id}')