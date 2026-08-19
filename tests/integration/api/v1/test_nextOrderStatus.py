import pytest
import datetime

import app.api.v1.endpoints.order.crud as order_crud
from app.api.v1.endpoints.order.address.schemas import AddressCreateSchema
from app.api.v1.endpoints.nextOrderStatus.crud import get_oldest_transmitted_order
from app.api.v1.endpoints.user.schemas import UserCreateSchema
import app.api.v1.endpoints.user.crud as user_crud
from app.database.connection import SessionLocal

from app.api.v1.endpoints.order.schemas import (
    OrderCreateSchema,
    OrderStatus
)

@pytest.fixture(scope='function')
def db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def test_get_oldest_transmitted_order_success(db):
    user = UserCreateSchema(username='OldestOrderTester')
    db_user = user_crud.create_user(user, db)
    address = AddressCreateSchema(
        street='Teststr.', post_code='64283', house_number=1,
        country='DE', town='Darmstadt', first_name='A', last_name='B'
    )

    order_1 = order_crud.create_order(OrderCreateSchema(address=address, user_id=db_user.id), db)
    order_2 = order_crud.create_order(OrderCreateSchema(address=address, user_id=db_user.id), db)
    order_3 = order_crud.create_order(OrderCreateSchema(address=address, user_id=db_user.id), db)

    order_1.order_datetime = datetime.datetime(2026, 1, 1, 12, 0, 0)
    order_2.order_datetime = datetime.datetime(2026, 1, 1, 10, 0, 0)
    order_3.order_datetime = datetime.datetime(2026, 1, 1, 14, 0, 0)
    db.commit()

    result = get_oldest_transmitted_order(db)

    assert result is not None
    assert result.id == order_2.id
    assert result.order_status == OrderStatus.TRANSMITTED

    order_crud.delete_order_by_id(order_1.id, db)
    order_crud.delete_order_by_id(order_2.id, db)
    order_crud.delete_order_by_id(order_3.id, db)
    user_crud.delete_user_by_id(db_user.id, db)


def test_get_oldest_transmitted_order_ignores_other_statuses(db):
    user = UserCreateSchema(username='StatusIgnoreTester')
    db_user = user_crud.create_user(user, db)
    address = AddressCreateSchema(
        street='Teststr.', post_code='64283', house_number=2,
        country='DE', town='Darmstadt', first_name='C', last_name='D'
    )

    order_alt = order_crud.create_order(OrderCreateSchema(address=address, user_id=db_user.id), db)
    order_neu = order_crud.create_order(OrderCreateSchema(address=address, user_id=db_user.id), db)

    order_crud.update_order_status(order_alt, OrderStatus.PREPARING, db)

    order_alt.order_datetime = datetime.datetime(2026, 1, 1, 0, 0, 0)
    order_neu.order_datetime = datetime.datetime(2026, 1, 1, 23, 0, 0)
    db.commit()

    result = get_oldest_transmitted_order(db)

    assert result is not None
    assert result.id == order_neu.id
    assert result.order_status == OrderStatus.TRANSMITTED

    order_crud.delete_order_by_id(order_alt.id, db)
    order_crud.delete_order_by_id(order_neu.id, db)
    user_crud.delete_user_by_id(db_user.id, db)