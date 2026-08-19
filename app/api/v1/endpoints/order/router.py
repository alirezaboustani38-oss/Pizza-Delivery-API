import uuid
from typing import List, Optional, TypeVar, Annotated
import logging
from fastapi import APIRouter, Depends, Request, Response, status, HTTPException
from sqlalchemy.orm import Session

import app.api.v1.endpoints.beverage.crud as beverage_crud
import app.api.v1.endpoints.pizza_type.crud as pizza_type_crud
import app.api.v1.endpoints.user.crud as user_crud
import app.api.v1.endpoints.order.crud as order_crud
from app.api.v1.endpoints.order.stock_logic import stock_beverage_crud
from app.api.v1.endpoints.order.stock_logic import stock_ingredients_crud
from app.api.v1.endpoints.order.schemas \
    import OrderSchema, PizzaCreateSchema, JoinedPizzaPizzaTypeSchema, \
    PizzaWithoutPizzaTypeSchema, OrderBeverageQuantityCreateSchema, JoinedOrderBeverageQuantitySchema, \
    OrderPriceSchema, OrderBeverageQuantityBaseSchema, OrderCreateSchema , OrderStatusUpdateSchema
from app.api.v1.endpoints.user.schemas import UserSchema
from app.database.connection import SessionLocal
from app.api.v1.endpoints.order.schemas import OrderStatus



router = APIRouter()

def item_not_found():
    return 'Item not found'



def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get('', response_model=List[OrderSchema], tags=['order'])
def get_all_orders(
        db: Annotated[Session, Depends(get_db)],
):
    orders = order_crud.get_all_orders(db)
    logging.info('GET /order returnded {} orders'.format(len(orders)))
    return orders

@router.get('/status/{status}', response_model=List[OrderSchema], tags=['order'])
def get_order_by_status(
        status: OrderStatus,
        db: Annotated[Session, Depends(get_db)],
):
    orders = order_crud.get_orders_by_status(status, db)

    logging.info('GET /order/{} returned {} orders'.format(status, len(orders)))
    return orders

@router.post('', response_model=OrderSchema, status_code=status.HTTP_201_CREATED, tags=['order'])
def create_order(order: OrderCreateSchema, db: Annotated[Session, Depends(get_db)],
                 copy_order_id: Optional[uuid.UUID] = None):
    logging.info('Creating order for user {}'.format(order.user_id))
    if user_crud.get_user_by_id(order.user_id, db) is None:
        logging.warning('Order creation failed because user {} was not found'.format(order.user_id))
        raise HTTPException(status_code=404, detail=item_not_found())

    # Create Order
    new_order = order_crud.create_order(order, db)
    logging.info('Order created with id {} for user {}'.format(
        new_order.id,
        order.user_id
    ))
    # Check if Copy Order is specified
    if copy_order_id is None:
        logging.info('Order {} created without copy order'.format(new_order.id))
        return new_order

    # Check Copy Order
    copy_order = order_crud.get_order_by_id(copy_order_id, db)
    if not copy_order:
        logging.warning('Order {} could not be copied because source order {} was not found'.format(
            new_order.id,
            copy_order_id
        ))
        order_crud.delete_order_by_id(new_order.id, db)

        raise HTTPException(status_code=404, detail=item_not_found())

    # Copy Pizzas
    for pizza in copy_order.pizzas:
        pizza_type = pizza.pizza_type
        if not stock_ingredients_crud.ingredients_are_available(pizza_type):
            # Not enough Stock
            order_crud.delete_order_by_id(new_order.id, db)
            logging.warning('Order copy failed because ingredients are not available for pizza type {}'.format(
                pizza_type.id
            ))
            raise HTTPException(status_code=409, detail='Conflict')

        order_crud.add_pizza_to_order(new_order, pizza_type, db)
        logging.info('Copied pizza type {} to order {}'.format(
            pizza_type.id,
            new_order.id
        ))
        stock_ingredients_crud.reduce_stock_of_ingredients(pizza_type, db)

    # Copy Beverages
    for beverage_quantity in copy_order.beverages:
        schema = OrderBeverageQuantityCreateSchema(
            **{'quantity': beverage_quantity.quantity, 'beverage_id': beverage_quantity.beverage_id})
        if not stock_beverage_crud.change_stock_of_beverage(beverage_quantity.beverage_id,
                                                            -beverage_quantity.quantity, db):
            # Not enough Stock
            order_crud.delete_order_by_id(new_order.id, db)
            logging.warning('Order copy failed because beverage {} has insufficient stock'.format(
                beverage_quantity.beverage_id
            ))
            raise HTTPException(status_code=409, detail='Conflict')

        order_crud.create_beverage_quantity(new_order, schema, db)
        logging.info('Copied beverage {} quantity {} to order {}'.format(
            beverage_quantity.beverage_id,
            beverage_quantity.quantity,
            new_order.id
        ))
    logging.info('Finished copying order {} into order {}'.format(
        copy_order_id,
        new_order.id
    ))
    return new_order


@router.get('/{order_id}', response_model=OrderSchema, tags=['order'])
def get_order(
        order_id: uuid.UUID,
        db: Annotated[Session, Depends(get_db)]):
    logging.info('GET /order/{} called'.format(order_id))
    order = order_crud.get_order_by_id(order_id, db)
    if not order:
        logging.warning('GET /order/{} order not found'.format(order_id))
        return Response(status_code=status.HTTP_404_NOT_FOUND)
    logging.info('GET /order/{} returned order'.format(order_id))
    return order


@router.delete('/{order_id}', response_model=None, tags=['order'])
def delete_order(
        order_id: uuid.UUID,
        db: Annotated[Session, Depends(get_db)],
):
    logging.info('DELETE /order/{} called'.format(order_id))

    order = order_crud.get_order_by_id(order_id, db)

    if not order:
        logging.warning('DELETE /order/{} not found'.format(order_id))
        return Response(status_code=status.HTTP_404_NOT_FOUND)

    for pizza in order.pizzas:
        stock_ingredients_crud.increase_stock_of_ingredients(pizza.pizza_type, db)

        logging.info('DELETE /order restored pizza stock pizza_type_id {}'.format(pizza.pizza_type.id))

    order_beverages = order_crud.get_joined_beverage_quantities_by_order(order_id, db)

    for order_beverage in order_beverages:
        stock_beverage_crud.change_stock_of_beverage(
            order_beverage.beverage.id,
            order_beverage.quantity,
            db
        )

        logging.info('DELETE /order restored beverage stock beverage_id {}'.format(
            order_beverage.beverage.id
        ))

    order_crud.delete_order_by_id(order_id, db)

    logging.info('DELETE /order deleted order_id {}'.format(order_id))

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post('/{order_id}/pizzas', response_model=PizzaWithoutPizzaTypeSchema, tags=['order'])
def add_pizza_to_order(
        order_id: uuid.UUID,
        schema: PizzaCreateSchema,
        db: Annotated[Session, Depends(get_db)],
):
    logging.info('POST /order/{}/pizzas called'.format(order_id))

    order = order_crud.get_order_by_id(order_id, db)

    if not order:
        logging.warning('POST /order/{}/pizzas order not found'.format(order_id))
        return Response(status_code=status.HTTP_404_NOT_FOUND)

    pizza_type = pizza_type_crud.get_pizza_type_by_id(schema.pizza_type_id, db)

    if not pizza_type:
        logging.warning('POST /order/{}/pizzas pizza_type not found'.format(order_id))
        return Response(status_code=status.HTTP_404_NOT_FOUND)

    if not stock_ingredients_crud.ingredients_are_available(pizza_type):
        logging.warning('POST /order/{}/pizzas insufficient stock pizza_type_id {}'.format(
            order_id, pizza_type.id
        ))
        return Response(status_code=status.HTTP_409_CONFLICT)

    stock_ingredients_crud.reduce_stock_of_ingredients(pizza_type, db)

    pizza = order_crud.add_pizza_to_order(order, pizza_type, db)

    logging.info('POST /order/{}/pizzas added pizza_id {}'.format(order_id, pizza.id))

    return pizza


@router.get('/{order_id}/pizzas', response_model=List[JoinedPizzaPizzaTypeSchema], tags=['order'])
def get_pizzas_from_order(
        order_id: uuid.UUID,
        db: Annotated[Session, Depends(get_db)],
):
    logging.info('GET /order/{}/pizzas called'.format(order_id))

    order = order_crud.get_order_by_id(order_id, db)

    if not order:
        logging.warning('GET /order/{}/pizzas order not found'.format(order_id))
        return Response(status_code=status.HTTP_404_NOT_FOUND)

    pizzas = order_crud.get_all_pizzas_of_order(order, db)

    logging.info('GET /order/{}/pizzas returned {} pizzas'.format(order_id, len(pizzas)))

    return pizzas


@router.delete('/{order_id}/pizzas', response_model=None, tags=['order'])
def delete_pizza_from_order(
        order_id: uuid.UUID,
        pizza: PizzaWithoutPizzaTypeSchema,
        db: Annotated[Session, Depends(get_db)],
):
    logging.info('DELETE /order/{}/pizzas called for pizza_id {}'.format(order_id, pizza.id))

    order = order_crud.get_order_by_id(order_id, db)

    if not order:
        logging.warning('DELETE /order/{}/pizzas order not found'.format(order_id))
        return Response(status_code=status.HTTP_404_NOT_FOUND)

    pizza_entity = order_crud.get_pizza_by_id(pizza.id, db)

    if not pizza_entity:
        logging.warning('DELETE /order/{}/pizzas pizza not found pizza_id {}'.format(order_id, pizza.id))
        return Response(status_code=status.HTTP_404_NOT_FOUND)

    stock_ingredients_crud.increase_stock_of_ingredients(pizza_entity.pizza_type, db)

    success = order_crud.delete_pizza_from_order(order, pizza.id, db)

    if not success:
        logging.warning('DELETE /order/{}/pizzas delete failed pizza_id {}'.format(order_id, pizza.id))
        return Response(status_code=status.HTTP_404_NOT_FOUND)

    logging.info('DELETE /order/{}/pizzas deleted pizza_id {}'.format(order_id, pizza.id))

    return Response(status_code=status.HTTP_200_OK)


# Due to mypy error, this workaround is needed for Union
# see pull request https://github.com/python/mypy/pull/8779
# should be fixed in near future
MyPyEitherItem = TypeVar(
    'MyPyEitherItem',
    List[OrderBeverageQuantityCreateSchema],
    List[JoinedOrderBeverageQuantitySchema],
    None,
)


@router.get(
    '/{order_id}/beverages',
    response_model=MyPyEitherItem,
    tags=['order'],
)
def get_order_beverages(
        order_id: uuid.UUID,
        db: Annotated[Session, Depends(get_db)],
        join: bool = False,
):
    logging.info('GET /order/{}/beverages called'.format(order_id))
    order = order_crud.get_order_by_id(order_id, db)
    if not order:
        logging.warning('GET /order/{}/beverages order not found'.format(order_id))
        return Response(status_code=status.HTTP_404_NOT_FOUND)

    order = order_crud.get_order_by_id(order_id, db)

    beverages = order.beverages
    if join:
        logging.info('GET /order/{}/beverages returned joined beverage list'.format(order_id))
        beverages = order_crud.get_joined_beverage_quantities_by_order(order.id, db)
    logging.info('GET /order/{}/beverages returned {} beverages'.format(
        order_id,
        len(beverages)
    ))
    return beverages


@router.post(
    '/{order_id}/beverages',
    response_model=OrderBeverageQuantityBaseSchema,
    status_code=status.HTTP_201_CREATED,
    tags=['order'],
)
def create_order_beverage(
        order_id: uuid.UUID,
        beverage_quantity: OrderBeverageQuantityCreateSchema,
        request: Request,
        db: Annotated[Session, Depends(get_db)],
):
    logging.info('POST /order/{}/beverages called beverage_id {} quantity {}'.format(
        order_id,
        beverage_quantity.beverage_id,
        beverage_quantity.quantity
    ))
    order = order_crud.get_order_by_id(order_id, db)
    if not order:
        logging.warning('POST /order/{}/beverages order not found'.format(order_id))
        return Response(status_code=status.HTTP_404_NOT_FOUND)

    if beverage_quantity.quantity <= 0:
        logging.warning('POST /order/{}/beverages invalid quantity (<=0) {}'.format(
            order_id,
            beverage_quantity.quantity
        ))
        raise HTTPException(status_code=422)

    beverage = beverage_crud.get_beverage_by_id(beverage_quantity.beverage_id, db)
    if not beverage:
        logging.warning('POST /order/{}/beverages beverage {} not found'.format(
            order_id,
            beverage_quantity.beverage_id
        ))
        raise HTTPException(status_code=404, detail=item_not_found())

    beverage_quantity_found = order_crud.get_beverage_quantity_by_id(
        order_id, beverage_quantity.beverage_id, db)
    if beverage_quantity_found:
        logging.warning('POST /order/{}/beverages beverage {} already exists in order'.format(
            order_id,
            beverage_quantity.beverage_id
        ))
        raise HTTPException(status_code=status.HTTP_409_CONFLICT)

    if not stock_beverage_crud.beverage_is_available(
            beverage_quantity.beverage_id, beverage_quantity.quantity, db):
        logging.warning('POST /order/{}/beverages insufficient stock for beverage {}'.format(
            order_id,
            beverage_quantity.beverage_id
        ))
        raise HTTPException(status_code=status.HTTP_409_CONFLICT)

    stock_beverage_crud.change_stock_of_beverage(
        beverage_quantity.beverage_id, -beverage_quantity.quantity, db)

    new_beverage_quantity = order_crud.create_beverage_quantity(order, beverage_quantity, db)
    logging.info('POST /order/{}/beverages added beverage {} quantity {}'.format(
        order_id,
        beverage_quantity.beverage_id,
        beverage_quantity.quantity
    ))
    return new_beverage_quantity


@router.put(
    '/{order_id}/beverages',
    response_model=OrderBeverageQuantityBaseSchema,
    tags=['order'],
)
def update_beverage_of_order(
        order_id: uuid.UUID,
        beverage_quantity: OrderBeverageQuantityCreateSchema,
        db: Annotated[Session, Depends(get_db)],
):
    logging.info('PUT /order/{}/beverages called beverage_id {} quantity {}'.format(
        order_id,
        beverage_quantity.beverage_id,
        beverage_quantity.quantity
    ))
    order = order_crud.get_order_by_id(order_id, db)
    if not order:
        logging.warning('PUT /order/{}/beverages order not found'.format(order_id))
        return Response(status_code=status.HTTP_404_NOT_FOUND)

    # Check if new Quantity is valid
    if beverage_quantity.quantity <= 0:
        logging.warning('PUT /order/{}/beverages invalid quantity (<=0) {}'.format(
            order_id,
            beverage_quantity.quantity
        ))
        return Response(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY)

    beverage_id = beverage_quantity.beverage_id
    order_beverage_quantity = order_crud.get_beverage_quantity_by_id(order_id, beverage_id, db)
    if not order_beverage_quantity:
        logging.warning('PUT /order/{}/beverages beverage {} not found in order'.format(
            order_id,
            beverage_id
        ))
        raise HTTPException(status_code=404, detail=item_not_found())
    new_quantity = beverage_quantity.quantity
    old_quantity = order_beverage_quantity.quantity
    # Change Stock if enough is available: change Amount is Previous - New
    if not stock_beverage_crud.change_stock_of_beverage(beverage_id, old_quantity - new_quantity, db):
        logging.warning('PUT /order/{}/beverages insufficient stock for beverage {}'.format(
            order_id,
            beverage_id
        ))
        raise HTTPException(status_code=409, detail='Conflict')
    # Update
    new_order_beverage_quantity = order_crud.update_beverage_quantity_of_order(
        order_id, beverage_quantity.beverage_id, beverage_quantity.quantity, db)
    # Return updated OrderBeverageQuantity
    if new_order_beverage_quantity:
        logging.info('PUT /order/{}/beverages updated beverage {} from {} to {}'.format(
            order_id,
            beverage_id,
            old_quantity,
            new_quantity
        ))
        return new_order_beverage_quantity
    else:
        raise HTTPException(status_code=404, detail=item_not_found())


@router.delete(
    '/{order_id}/beverages', response_model=None, tags=['order'],
)
def delete_beverage_from_order(
        order_id: uuid.UUID,
        beverage_id: uuid.UUID,
        db: Annotated[Session, Depends(get_db)],
):
    logging.info('DELETE /order/{}/beverages called beverage_id {}'.format(
        order_id,
        beverage_id
    ))
    order = order_crud.get_order_by_id(order_id, db)
    if not order:
        logging.warning('DELETE /order/{}/beverages order not found'.format(order_id))
        return Response(status_code=status.HTTP_404_NOT_FOUND)

    order_beverage = order_crud.get_beverage_quantity_by_id(order_id, beverage_id, db)
    if not order_beverage:
        logging.warning('DELETE /order/{}/beverages beverage {} not found'.format(
            order_id,
            beverage_id
        ))
        raise HTTPException(status_code=404, detail=item_not_found())
    # Increase Stock by the quantity of the deleted order
    order_quantity = order_beverage.quantity
    stock_beverage_crud.change_stock_of_beverage(beverage_id, order_quantity, db)
    # Delete OrderBeverageQuantity
    order_crud.delete_beverage_from_order(order_id, beverage_id, db)
    logging.info('DELETE /order/{}/beverages deleted beverage {} quantity {}'.format(
        order_id,
        beverage_id,
        order_quantity
    ))
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    '/{order_id}/price',
    status_code=status.HTTP_200_OK,
    response_model=OrderPriceSchema,
    tags=['order'],
)
def get_price_of_order(
        order_id: uuid.UUID,
        db: Annotated[Session, Depends(get_db)],
):
    logging.info('GET /order/{}/price called'.format(order_id))

    order = order_crud.get_order_by_id(order_id, db)

    if not order:
        logging.warning('GET /order/{}/price order not found'.format(order_id))
        return Response(status_code=status.HTTP_404_NOT_FOUND)

    price = order_crud.get_price_of_order(order_id, db)

    logging.info('GET /order/{}/price calculated price {}'.format(order_id, price))

    return OrderPriceSchema(**{'price': price})


@router.get('/{order_id}/user',
            status_code=status.HTTP_200_OK,
            response_model=UserSchema,
            tags=['order'],
            )
def get_user_of_order(
        order_id: uuid.UUID,
        db: Annotated[Session, Depends(get_db)],
):
    logging.info('GET /order/{}/user called'.format(order_id))

    order = order_crud.get_order_by_id(order_id, db)

    if not order:
        logging.warning('GET /order/{}/user order not found'.format(order_id))
        return Response(status_code=status.HTTP_404_NOT_FOUND)

    logging.info('GET /order/{}/user returned user_id {}'.format(order_id, order.user_id))

    return order.user

@router.put(
    '/{order_id}',
    response_model=OrderSchema,
    tags=['order'],
)
def update_order_status(
        order_id: uuid.UUID,
        status_update: OrderStatusUpdateSchema,
        db: Annotated[Session, Depends(get_db)],
):
    order = order_crud.get_order_by_id(order_id, db)
    if not order:
        raise HTTPException(status_code=404, detail='Item not found')

    updated_order = order_crud.update_order_status(order, status_update.order_status, db)
    if not updated_order:
        raise HTTPException(
            status_code=422,
            detail='Invalid status transition. Order is currently {}'.format(order.order_status)
        )

    return updated_order
