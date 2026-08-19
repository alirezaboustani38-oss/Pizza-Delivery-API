import uuid
import logging

from sqlalchemy.orm import Session

from app.api.v1.endpoints.pizza_type.schemas import (
    PizzaTypeCreateSchema,
    PizzaTypeToppingQuantityCreateSchema,
)
from app.database.models import PizzaType, PizzaTypeToppingQuantity, PizzaTypeSauce


def create_pizza_type(schema: PizzaTypeCreateSchema, db: Session):
    logging.info('Creating pizza type with name {}'.format(schema.name))

    data = schema.dict()
    sauce_ids = data.pop('sauce_ids', [])

    entity = PizzaType(**data)

    for sauce_id in sauce_ids:
        entity.sauces.append(PizzaTypeSauce(sauce_id=sauce_id))

    db.add(entity)
    db.commit()
    db.refresh(entity)

    logging.info('Pizza type created with id {}'.format(entity.id))

    return entity


def get_pizza_type_by_id(pizza_type_id: uuid.UUID, db: Session):
    logging.info('Fetching pizza type with id {}'.format(pizza_type_id))

    entity = db.query(PizzaType).filter(PizzaType.id == pizza_type_id).first()

    if entity:
        logging.info('Pizza type found with id {}'.format(pizza_type_id))
    else:
        logging.warning('Pizza type not found with id {}  and description'.format(pizza_type_id))

    return entity


def get_pizza_type_by_name(pizza_type_name: str, db: Session):
    logging.info('Fetching pizza type with name {}'.format(pizza_type_name))

    entity = db.query(PizzaType).filter(PizzaType.name == pizza_type_name).first()

    if entity:
        logging.info('Pizza type found with name {}'.format(pizza_type_name))
    else:
        logging.warning('Pizza type not found with name {}'.format(pizza_type_name))

    return entity


def get_all_pizza_types(db: Session):
    logging.info('Fetching all pizza types')

    entities = db.query(PizzaType).all()

    logging.info('Fetched {} pizza types'.format(len(entities)))

    return entities


def update_pizza_type(
    pizza_type: PizzaType,
    changed_pizza_type: PizzaTypeCreateSchema,
    db: Session,
):
    logging.info('Updating pizza type with id {}'.format(pizza_type.id))

    data = changed_pizza_type.model_dump(exclude_unset=True)
    sauce_ids = data.pop('sauce_ids', None)

    for key, value in data.items():
        setattr(pizza_type, key, value)

    if sauce_ids is not None:
        pizza_type.sauces.clear()
        db.flush()

        for sauce_id in sauce_ids:
            pizza_type.sauces.append(PizzaTypeSauce(sauce_id=sauce_id))

    db.commit()
    db.refresh(pizza_type)

    logging.info('Pizza type updated with id {}'.format(pizza_type.id))
    return pizza_type


def delete_pizza_type_by_id(pizza_type_id: uuid.UUID, db: Session):
    logging.info('Deleting pizza type with id {}'.format(pizza_type_id))

    entity = get_pizza_type_by_id(pizza_type_id, db)

    if entity:
        db.delete(entity)
        db.commit()

        logging.info('Pizza type deleted with id {}'.format(pizza_type_id))
    else:
        logging.warning(
            'Pizza type not found for deletion with id {}'.format(
                pizza_type_id
            )
        )


def create_topping_quantity(
    pizza_type: PizzaType,
    schema: PizzaTypeToppingQuantityCreateSchema,
    db: Session,
):
    logging.info(
        'Adding topping {} with quantity {} to pizza_type {}'.format(
            schema.topping_id,
            schema.quantity,
            pizza_type.id,
        )
    )

    entity = PizzaTypeToppingQuantity(**schema.dict())

    pizza_type.toppings.append(entity)

    db.commit()
    db.refresh(entity)

    logging.info(
        'Topping quantity created for pizza_type {} topping {}'.format(
            pizza_type.id,
            schema.topping_id,
        )
    )

    return entity


def get_topping_quantity_by_id(
    pizza_type_id: uuid.UUID,
    topping_id: uuid.UUID,
    db: Session,
):
    logging.info(
        'Fetching topping quantity pizza_type_id {} topping_id {}'.format(
            pizza_type_id,
            topping_id,
        )
    )

    entity = (
        db.query(PizzaTypeToppingQuantity)
        .filter(
            PizzaTypeToppingQuantity.topping_id == topping_id,
            PizzaTypeToppingQuantity.pizza_type_id == pizza_type_id,
        )
        .first()
    )

    if entity:
        logging.info(
            'Topping quantity found pizza_type_id {} topping_id {}'.format(
                pizza_type_id,
                topping_id,
            )
        )
    else:
        logging.warning(
            'Topping quantity not found pizza_type_id {} topping_id {}'.format(
                pizza_type_id,
                topping_id,
            )
        )

    return entity


def get_joined_topping_quantities_by_pizza_type(
    pizza_type_id: uuid.UUID,
    db: Session,
):
    logging.info(
        'Fetching topping quantities for pizza_type_id {}'.format(
            pizza_type_id
        )
    )

    entities = (
        db.query(PizzaTypeToppingQuantity)
        .filter(PizzaTypeToppingQuantity.pizza_type_id == pizza_type_id)
    )

    results = entities.all()

    logging.info(
        'Found {} topping quantities for pizza_type_id {}'.format(
            len(results),
            pizza_type_id,
        )
    )

    return results