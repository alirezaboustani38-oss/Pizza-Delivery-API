import uuid
from typing import List
import logging
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.v1.endpoints.order.address.crud import create_address
from app.api.v1.endpoints.order.schemas import \
    JoinedPizzaPizzaTypeSchema, OrderBeverageQuantityCreateSchema, OrderCreateSchema
from app.database.models import Order, Pizza, PizzaType, OrderBeverageQuantity, Beverage, OrderStatus


def create_order(schema: OrderCreateSchema, db: Session):
    logging.info('Creating order for user_id {}'.format(schema.user_id))
    address = create_address(schema.address, db)
    order = Order(user_id=schema.user_id)
    order.address = address
    order.order_status = OrderStatus.TRANSMITTED
    db.add(order)
    db.commit()
    logging.info('Order created with id {} for user_id {}'.format(order.id, schema.user_id))
    return order

#Feature Development 1 ->
def get_orders_by_status(status: OrderStatus, db: Session):
    logging.info('Fetching all orders with status {}'.format(status))

    entities = (
        db.query(Order)
        .filter(Order.order_status == status)
        .order_by(Order.order_datetime.desc())
        .all()
    )

    logging.info('Fetched {} orders with status {}'.format(len(entities), status))

    return entities


def get_order_by_id(order_id: uuid.UUID, db: Session):
    logging.info('Fetching order with id {}'.format(order_id))

    entity = db.query(Order).filter(Order.id == order_id).first()

    if entity:
        logging.info('Order found with id {}'.format(order_id))
    else:
        logging.warning('Order not found with id {}'.format(order_id))

    return entity


def get_all_orders(db: Session):
    logging.info('Fetching all orders')

    entities = db.query(Order).all()

    logging.info('Fetched {} orders'.format(len(entities)))

    return entities


def delete_order_by_id(order_id: uuid.UUID, db: Session):
    logging.info('Deleting order with id {}'.format(order_id))

    entity = get_order_by_id(order_id, db)

    if entity:
        db.delete(entity)
        db.commit()
        logging.info('Order deleted with id {}'.format(order_id))
    else:
        logging.warning('Order not found for deletion with id {}'.format(order_id))


def create_pizza(pizza_type: PizzaType,
                 db: Session):
    logging.info('Creating pizza with pizza_type_id {}'.format(pizza_type.id if pizza_type else None))

    entity = Pizza()

    if pizza_type:
        entity.pizza_type_id = pizza_type.id

    db.add(entity)
    db.commit()
    db.refresh(entity)

    logging.info('Pizza created with id {}'.format(entity.id))

    return entity


def add_pizza_to_order(order: Order, pizza_type: PizzaType,
                       db: Session):
    logging.info('Adding pizza to order_id {} with pizza_type_id {}'.format(order.id, pizza_type.id))

    pizza = create_pizza(pizza_type, db)
    order.pizzas.append(pizza)

    db.commit()
    db.refresh(order)

    logging.info('Pizza added to order_id {} pizza_id {}'.format(order.id, pizza.id))

    return pizza

def get_pizza_by_id(pizza_id: uuid.UUID, db):
    logging.info('Fetching pizza with id {}'.format(pizza_id))

    entity = db.query(Pizza).filter(Pizza.id == pizza_id).first()

    if not entity:
        logging.warning('Pizza not found with id {}'.format(pizza_id))

    return entity

def get_all_pizzas_of_order(order: Order, db: Session):
    logging.info('Fetching all pizzas for order_id {}'.format(order.id))

    pizza_types = db.query(
        Pizza.id,
        PizzaType.name,
        PizzaType.price,
        PizzaType.description,
        PizzaType.dough_id
    ) \
        .join(Pizza.pizza_type) \
        .filter(Pizza.order_id == order.id)

    returnlist: List[JoinedPizzaPizzaTypeSchema] = []

    pizzas = pizza_types.all()

    logging.info('Found {} pizzas for order_id {}'.format(len(pizzas), order.id))

    for pizza_type in pizzas:
        returnlist.append(pizza_type)

    logging.info('Returning pizza list for order_id {}'.format(order.id))

    return returnlist


def delete_pizza_from_order(order: Order, pizza_id: uuid.UUID, db: Session):
    logging.info('Deleting pizza {} from order {}'.format(pizza_id, order.id))

    entity = db.query(Pizza).filter(
        Pizza.order_id == order.id,
        Pizza.id == pizza_id
    ).first()

    if entity:
        db.delete(entity)
        db.commit()
        logging.info('Pizza {} deleted from order {}'.format(pizza_id, order.id))
        return True
    else:
        logging.warning('Pizza {} not found in order {}'.format(pizza_id, order.id))
        return False


def create_beverage_quantity(
        order: Order,
        schema: OrderBeverageQuantityCreateSchema,
        db: Session,
):
    logging.info('Adding beverage to order_id {} beverage_id {} quantity {}'.format(
        order.id, schema.beverage_id, schema.quantity
    ))

    entity = OrderBeverageQuantity(**schema.dict())
    order.beverages.append(entity)

    db.commit()
    db.refresh(order)

    logging.info('Beverage added to order_id {}'.format(order.id))

    return entity


def get_beverage_quantity_by_id(
        order_id: uuid.UUID,
        beverage_id: uuid.UUID,
        db: Session,
):
    logging.info('Fetching beverage quantity order_id {} beverage_id {}'.format(order_id, beverage_id))

    entity = db.query(OrderBeverageQuantity) \
        .filter(OrderBeverageQuantity.beverage_id == beverage_id,
                OrderBeverageQuantity.order_id == order_id) \
        .first()

    if not entity:
        logging.warning('Beverage quantity not found order_id {} beverage_id {}'.format(order_id, beverage_id))

    return entity


def get_joined_beverage_quantities_by_order(
        order_id: uuid.UUID,
        db: Session,
):
    logging.info('Fetching beverage quantities for order_id {}'.format(order_id))

    entities = db.query(OrderBeverageQuantity) \
        .filter(OrderBeverageQuantity.order_id == order_id)

    results = entities.all()

    logging.info('Found {} beverage quantities for order_id {}'.format(
        len(results), order_id
    ))

    return results


def update_beverage_quantity_of_order(order_id: uuid.UUID, beverage_id: uuid.UUID, new_quantity: int, db: Session):
    logging.info('Updating beverage quantity order_id {} beverage_id {} new_quantity {}'.format(
        order_id, beverage_id, new_quantity
    ))

    order_beverage = db.query(OrderBeverageQuantity).filter(
        order_id == OrderBeverageQuantity.order_id,
        beverage_id == OrderBeverageQuantity.beverage_id
    ).first()

    if order_beverage:
        setattr(order_beverage, 'quantity', new_quantity)
        db.commit()
        db.refresh(order_beverage)

        logging.info('Updated beverage quantity order_id {} beverage_id {}'.format(order_id, beverage_id))

    else:
        logging.warning('Beverage quantity not found for update order_id {} beverage_id {}'.format(
            order_id, beverage_id
        ))

    return order_beverage


def delete_beverage_from_order(order_id: uuid.UUID, beverage_id: uuid.UUID, db: Session):
    logging.info('Deleting beverage from order_id {} beverage_id {}'.format(order_id, beverage_id))

    entity = db.query(OrderBeverageQuantity).filter(
        order_id == OrderBeverageQuantity.order_id,
        beverage_id == OrderBeverageQuantity.beverage_id
    ).first()

    if entity:
        db.delete(entity)
        db.commit()
        logging.info('Deleted beverage from order_id {} beverage_id {}'.format(order_id, beverage_id))
        return True
    else:
        logging.warning('Beverage not found for deletion order_id {} beverage_id {}'.format(order_id, beverage_id))
        return False

def get_price_of_beverage_in_order(order_id: uuid.UUID, db: Session):
    logging.info('Calculating beverage price for order_id {}'.format(order_id))

    price_beverage: float = 0

    for row in db.query(Beverage.price, OrderBeverageQuantity.quantity) \
            .join(OrderBeverageQuantity) \
            .join(Order) \
            .filter(Order.id == order_id):
        price_beverage += (row.price * row.quantity)

    logging.info('Calculated beverage price for order_id {} = {}'.format(order_id, price_beverage))

    return price_beverage


def get_price_of_pizza_in_order(order_id: uuid.UUID, db: Session):
    logging.info('Calculating pizza price for order_id {}'.format(order_id))

    result = db.query(func.sum(PizzaType.price)) \
        .join(Pizza) \
        .join(Order) \
        .filter(Order.id == order_id).first()[0]

    logging.info('Calculated pizza price for order_id {} = {}'.format(order_id, result))

    return result

def calculate_price(price_beverage, price_pizza):

    logging.info('Calculating final price with beverage={} pizza={}'.format(
        price_beverage, price_pizza
    ))

    # BOTH None → 0 (oder None, aber Tests erwarten meist 0 oder safe handling)
    if price_beverage is None and price_pizza is None:
        logging.info('Both prices None, returning 0')
        return 0

    if price_pizza is None:
        logging.info('No pizza found, returning beverage price only: {}'.format(price_beverage))
        return price_beverage

    if price_beverage is None:
        logging.info('No beverage found, returning pizza price only: {}'.format(price_pizza))
        return price_pizza

    total = price_beverage + price_pizza

    logging.info('Calculated total price: beverage={} pizza={} total={}'.format(
        price_beverage, price_pizza, total
    ))

    return total


def get_price_of_order(
        order_id: uuid.UUID,
        db: Session,
):
    logging.info('Calculating order price for order_id {}'.format(order_id))

    price_beverage: float = get_price_of_beverage_in_order(order_id, db)
    price_pizza = get_price_of_pizza_in_order(order_id, db)

    logging.info('Intermediate prices for order_id {} beverage={} pizza={}'.format(
        order_id, price_beverage, price_pizza
    ))

    total_price = calculate_price(price_beverage, price_pizza)

    logging.info('Final price for order_id {} is {}'.format(order_id, total_price))

    return total_price

def update_order_status(order: Order, new_status: OrderStatus, db: Session):
    valid_transitions = {
        OrderStatus.TRANSMITTED: OrderStatus.PREPARING,
        OrderStatus.PREPARING: OrderStatus.IN_DELIVERY,
        OrderStatus.IN_DELIVERY: OrderStatus.COMPLETED,
    }

    if valid_transitions.get(order.order_status) != new_status:
        logging.warning('Invalid status transition from {} to {}'.format(
            order.order_status, new_status
        ))
        return None

    setattr(order, 'order_status', new_status)
    db.commit()
    db.refresh(order)
    logging.info('Updated order status to {}'.format(new_status))
    return order
