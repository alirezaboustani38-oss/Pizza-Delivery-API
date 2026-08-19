import uuid
import logging
from sqlalchemy.orm import Session

from app.api.v1.endpoints.topping.schemas import ToppingCreateSchema, ToppingListItemSchema
from app.database.models import Topping


def create_topping(schema: ToppingCreateSchema, db: Session):
    cheese_entity = get_topping_by_name('Cheese', db)

    entity = Topping(**schema.dict())

    if entity.name == 'Cheeese':
        logging.info('Topping with name ChEEEse mapped to ChEEse')
        old_stock = cheese_entity.stock
        cheese_entity.stock += entity.stock
        logging.info('Cheese stock increased from {} to {} because cheeese mapped to cheese'.format(old_stock,
                                                                                           cheese_entity.stock))
        db.commit()
        db.refresh(cheese_entity)
        return cheese_entity
    else:
        db.add(entity)
        db.commit()
        db.refresh(entity)

        logging.info('Creating topping with name {}'.format(schema.name))
        logging.info('Topping created with id {} and name {}'.format(entity.id, entity.name))
        return entity

def get_topping_by_id(topping_id: uuid.UUID, db: Session):
    logging.info('Fetching topping with id {}'.format(topping_id))
    entity = db.query(Topping).filter(Topping.id == topping_id).first()

    if entity:
        logging.info('Topping found with id {}'.format(topping_id))
    else:
        logging.warning('Topping not found with id {}'.format(topping_id))
    return entity


def get_topping_by_name(topping_name: str, db: Session):
    logging.info('Fetching topping with name {}'.format(topping_name))
    entity = db.query(Topping).filter(Topping.name == topping_name).first()

    if entity:
        logging.info('Topping found with name {}'.format(topping_name))
    else:
        logging.warning('Topping not found with name {}'.format(topping_name))
    return entity


def get_all_toppings(db: Session):
    logging.info('Fetching all toppings')
    entities = db.query(Topping).all()

    if entities:
        return_entities = []
        for entity in entities:
            list_item_entity = ToppingListItemSchema(
                **{'id': entity.id, 'name': entity.name, 'price': entity.price, 'description': entity.description}
            )
            return_entities.append(list_item_entity)
        logging.info('Fetched {} toppings'.format(len(return_entities)))
        return return_entities

    logging.info('No toppings found')
    return entities


def update_topping(topping: Topping, changed_topping: ToppingCreateSchema, db: Session):
    logging.info('Updating topping with id {}'.format(topping.id))
    for key, value in changed_topping.dict().items():
        setattr(topping, key, value)

    db.commit()
    db.refresh(topping)
    logging.info('Updated topping with id {}'.format(topping.id))
    return topping


def delete_topping_by_id(topping_id: uuid.UUID, db: Session):
    logging.info('Deleting topping with id {}'.format(topping_id))
    entity = get_topping_by_id(topping_id, db)
    if entity:
        db.delete(entity)
        db.commit()
        logging.info('Deleted topping with id {}'.format(topping_id))
    else:
        logging.warning('Topping not found for deletion with id {}'.format(topping_id))