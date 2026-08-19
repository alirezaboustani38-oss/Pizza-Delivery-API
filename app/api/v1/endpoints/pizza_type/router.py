import uuid
import logging
from typing import List, TypeVar, Annotated

from fastapi import APIRouter, Depends, Request, Response, status, HTTPException
from sqlalchemy.orm import Session

import app.api.v1.endpoints.dough.crud as dough_crud
import app.api.v1.endpoints.pizza_type.crud as pizza_type_crud
import app.api.v1.endpoints.topping.crud as topping_crud
from app.api.v1.endpoints.dough.schemas import DoughSchema
import app.api.v1.endpoints.sauce.crud as sauce_crud
from app.api.v1.endpoints.pizza_type.schemas import (
    JoinedPizzaTypeQuantitySchema,
    PizzaTypeSchema,
    PizzaTypeCreateSchema,
    PizzaTypeToppingQuantityCreateSchema,
)
from app.database.connection import SessionLocal

router = APIRouter()

MAX_SAUCES_PER_PIZZA_TYPE = 3
DEFAULT_SAUCE_ID = uuid.UUID('11111111-1111-1111-1111-111111111111')


def validate_sauce_ids(sauce_ids: list[uuid.UUID], db: Session):
    if len(set(sauce_ids)) != len(sauce_ids):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Duplicate sauce ids'
        )

    if len(sauce_ids) > MAX_SAUCES_PER_PIZZA_TYPE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Too many sauces'
        )

    for sauce_id in sauce_ids:
        sauce = sauce_crud.get_sauce_by_id(sauce_id, db)

        if not sauce:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=get_string_item_not_found()
            )

def apply_default_sauce_if_empty(sauce_ids: list[uuid.UUID]) -> list[uuid.UUID]:
    return sauce_ids

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_string_item_not_found() -> str:
    return 'Item not found'


@router.get('', response_model=List[PizzaTypeSchema], tags=['pizza_type'])
def get_all_pizza_types(db: Annotated[Session, Depends(get_db)]):
    pizza_types = pizza_type_crud.get_all_pizza_types(db)

    logging.info(
        'GET /pizza_type returned {} pizza types'.format(len(pizza_types))
    )

    return pizza_types


@router.post('', response_model=PizzaTypeSchema, tags=['pizza_type'])
def create_pizza_type(
    pizza_type: PizzaTypeCreateSchema,
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
):
    logging.info(
        'POST /pizza_type called name={}'.format(pizza_type.name)
    )

    pizza_type_found = pizza_type_crud.get_pizza_type_by_name(
        pizza_type.name, db
    )

    if pizza_type_found:
        logging.warning(
            'POST /pizza_type conflict name={}'.format(pizza_type.name)
        )
        raise HTTPException(status_code=status.HTTP_409_CONFLICT)

    dough = dough_crud.get_dough_by_id(pizza_type.dough_id, db)

    if not dough:
        logging.warning(
            'POST /pizza_type dough not found dough_id={}'.format(
                pizza_type.dough_id
            )
        )
        raise HTTPException(
            status_code=404,
            detail=get_string_item_not_found()
        )

    resolved_sauce_ids = apply_default_sauce_if_empty(pizza_type.sauce_ids)

    validate_sauce_ids(resolved_sauce_ids, db)

    payload = pizza_type.model_copy(update={'sauce_ids': resolved_sauce_ids})

    new_pizza_type = pizza_type_crud.create_pizza_type(payload, db)

    logging.info(
        'POST /pizza_type created pizza_type_id={}'.format(
            new_pizza_type.id
        )
    )

    response.status_code = status.HTTP_201_CREATED
    return new_pizza_type


@router.put('/{pizza_type_id}', response_model=PizzaTypeSchema, tags=['pizza_type'])
def update_pizza_type(
    pizza_type_id: uuid.UUID,
    changed_pizza_type: PizzaTypeCreateSchema,
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
):
    logging.info(
        'PUT /pizza_type/{} called'.format(pizza_type_id)
    )

    pizza_type_found = pizza_type_crud.get_pizza_type_by_id(
        pizza_type_id, db
    )

    if pizza_type_found:
        update_data = changed_pizza_type.model_dump(exclude_unset=True)

        if 'sauce_ids' in update_data:
            resolved_sauce_ids = apply_default_sauce_if_empty(update_data['sauce_ids'])
            validate_sauce_ids(resolved_sauce_ids, db)
            changed_pizza_type = changed_pizza_type.model_copy(
                update={'sauce_ids': resolved_sauce_ids}
            )

        if pizza_type_found.name == changed_pizza_type.name:
            updated_pizza_type = pizza_type_crud.update_pizza_type(
                pizza_type_found,
                changed_pizza_type,
                db
            )

            logging.info(
                'PUT /pizza_type/{} updated existing pizza type'.format(
                    pizza_type_id
                )
            )
            response.status_code = status.HTTP_201_CREATED
            return updated_pizza_type

        pizza_type_name_found = pizza_type_crud.get_pizza_type_by_name(
            changed_pizza_type.name,
            db
        )

        if pizza_type_name_found and pizza_type_name_found.id != pizza_type_id:
            logging.warning(
                'PUT /pizza_type/{} conflict new name={}'.format(
                    pizza_type_id,
                    changed_pizza_type.name
                )
            )
            raise HTTPException(status_code=status.HTTP_409_CONFLICT)

        updated_pizza_type = pizza_type_crud.update_pizza_type(
            pizza_type_found,
            changed_pizza_type,
            db
        )

        logging.info(
            'PUT /pizza_type/{} created new pizza_type_id={}'.format(
                pizza_type_id,
                updated_pizza_type.id
            )
        )

        response.status_code = status.HTTP_201_CREATED
        return updated_pizza_type

    logging.warning(
        'PUT /pizza_type/{} not found'.format(pizza_type_id)
    )

    raise HTTPException(
        status_code=404,
        detail=get_string_item_not_found()
    )


@router.get('/{pizza_type_id}', response_model=PizzaTypeSchema, tags=['pizza_type'])
def get_pizza_type(
    pizza_type_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
):
    logging.info(
        'GET /pizza_type/{} called'.format(pizza_type_id)
    )

    pizza_type = pizza_type_crud.get_pizza_type_by_id(
        pizza_type_id,
        db
    )

    if not pizza_type:
        logging.warning(
            'GET /pizza_type/{} not found'.format(pizza_type_id)
        )

        raise HTTPException(
            status_code=404,
            detail=get_string_item_not_found()
        )

    logging.info(
        'GET /pizza_type/{} returned pizza type'.format(
            pizza_type_id
        )
    )

    return pizza_type


@router.delete('/{pizza_type_id}', response_model=None, tags=['pizza_type'])
def delete_pizza_type(
    pizza_type_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
):
    logging.info(
        'DELETE /pizza_type/{} called'.format(
            pizza_type_id
        )
    )

    pizza_type = pizza_type_crud.get_pizza_type_by_id(
        pizza_type_id,
        db
    )

    if not pizza_type:
        logging.warning(
            'DELETE /pizza_type/{} not found'.format(
                pizza_type_id
            )
        )

        raise HTTPException(
            status_code=404,
            detail=get_string_item_not_found()
        )

    pizza_type_crud.delete_pizza_type_by_id(
        pizza_type_id,
        db
    )

    logging.info(
        'DELETE /pizza_type/{} deleted'.format(
            pizza_type_id
        )
    )

    return Response(status_code=status.HTTP_204_NO_CONTENT)


MyPyEitherItem = TypeVar(
    'MyPyEitherItem',
    List[PizzaTypeToppingQuantityCreateSchema],
    List[JoinedPizzaTypeQuantitySchema],
    None,
)


@router.get(
    '/{pizza_type_id}/toppings',
    response_model=MyPyEitherItem,
    tags=['pizza_type'],
)
def get_pizza_type_toppings(
    pizza_type_id: uuid.UUID,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
    join: bool = False,
):
    logging.info(
        'GET /pizza_type/{}/toppings called'.format(
            pizza_type_id
        )
    )

    pizza_type = pizza_type_crud.get_pizza_type_by_id(
        pizza_type_id,
        db
    )

    if not pizza_type:
        logging.warning(
            'GET /pizza_type/{}/toppings pizza type not found'.format(
                pizza_type_id
            )
        )

        raise HTTPException(
            status_code=404,
            detail=get_string_item_not_found()
        )

    toppings = pizza_type.toppings

    if join:
        toppings = pizza_type_crud.get_joined_topping_quantities_by_pizza_type(
            pizza_type.id,
            db
        )

        logging.info(
            'GET /pizza_type/{}/toppings returned joined result'.format(
                pizza_type_id
            )
        )

    logging.info(
        'GET /pizza_type/{}/toppings returned {} toppings'.format(
            pizza_type_id,
            len(toppings)
        )
    )

    return toppings


@router.post(
    '/{pizza_type_id}/toppings',
    response_model=PizzaTypeToppingQuantityCreateSchema,
    status_code=status.HTTP_201_CREATED,
    tags=['pizza_type'],
)
def create_pizza_type_topping(
    pizza_type_id: uuid.UUID,
    topping_quantity: PizzaTypeToppingQuantityCreateSchema,
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
):
    logging.info(
        'POST /pizza_type/{}/toppings called topping_id={} quantity={}'.format(
            pizza_type_id,
            topping_quantity.topping_id,
            topping_quantity.quantity
        )
    )

    pizza_type = pizza_type_crud.get_pizza_type_by_id(
        pizza_type_id,
        db
    )

    if not pizza_type:
        logging.warning(
            'POST /pizza_type/{}/toppings pizza type not found'.format(
                pizza_type_id
            )
        )

        raise HTTPException(
            status_code=404,
            detail=get_string_item_not_found()
        )

    topping = topping_crud.get_topping_by_id(
        topping_quantity.topping_id,
        db
    )

    if not topping:
        logging.warning(
            'POST /pizza_type/{}/toppings topping not found {}'.format(
                pizza_type_id,
                topping_quantity.topping_id
            )
        )

        raise HTTPException(
            status_code=404,
            detail=get_string_item_not_found()
        )

    topping_quantity_found = pizza_type_crud.get_topping_quantity_by_id(
        pizza_type_id,
        topping_quantity.topping_id,
        db
    )

    if topping_quantity_found:
        logging.warning(
            'POST /pizza_type/{}/toppings topping already exists {}'.format(
                pizza_type_id,
                topping_quantity.topping_id
            )
        )

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT
        )

    new_topping_quantity = pizza_type_crud.create_topping_quantity(
        pizza_type,
        topping_quantity,
        db
    )

    quantity = getattr(topping_quantity, 'quantity', 1)

    pizza_type.price = float(pizza_type.price) + (
        float(topping.price) * quantity
    )

    db.commit()
    db.refresh(pizza_type)
    db.refresh(new_topping_quantity)

    logging.info(
        'POST /pizza_type/{}/toppings created topping {} quantity {}'.format(
            pizza_type_id,
            topping_quantity.topping_id,
            quantity
        )
    )

    return new_topping_quantity


@router.get(
    '/{pizza_type_id}/dough',
    response_model=DoughSchema,
    tags=['pizza_type'],
)
def get_pizza_type_dough(
    pizza_type_id: uuid.UUID,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
):
    logging.info(
        'GET /pizza_type/{}/dough called'.format(
            pizza_type_id
        )
    )

    pizza_type = pizza_type_crud.get_pizza_type_by_id(
        pizza_type_id,
        db
    )

    if not pizza_type:
        logging.warning(
            'GET /pizza_type/{}/dough pizza type not found'.format(
                pizza_type_id
            )
        )

        raise HTTPException(
            status_code=404,
            detail=get_string_item_not_found()
        )

    logging.info(
        'GET /pizza_type/{}/dough returned dough_id {}'.format(
            pizza_type_id,
            pizza_type.dough_id
        )
    )

    return pizza_type.dough