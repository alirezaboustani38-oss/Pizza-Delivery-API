from decimal import Decimal
import pytest

import app.api.v1.endpoints.topping.crud as topping_crud
from app.api.v1.endpoints.topping.schemas import ToppingCreateSchema
from app.database.connection import SessionLocal


@pytest.fixture(scope='function')
def db():
    db_session = SessionLocal()
    try:
        yield db_session
    finally:
        db_session.close()


def test_topping_create_read_delete(db):
    new_topping_name = 'test_topping_unique'
    number_of_toppings_before = len(topping_crud.get_all_toppings(db))

    topping = ToppingCreateSchema(
        name=new_topping_name,
        price=Decimal('1.50'),
        description='Ein leckeres Test-Topping',
        stock=100
    )

    db_topping = topping_crud.create_topping(topping, db)
    created_topping_id = db_topping.id

    toppings = topping_crud.get_all_toppings(db)
    assert len(toppings) == number_of_toppings_before + 1

    read_topping = topping_crud.get_topping_by_id(created_topping_id, db)


    assert read_topping.id == created_topping_id
    assert read_topping.name == new_topping_name


    topping_crud.delete_topping_by_id(created_topping_id, db)


    toppings = topping_crud.get_all_toppings(db)
    assert len(toppings) == number_of_toppings_before


    deleted_topping = topping_crud.get_topping_by_id(created_topping_id, db)
    assert deleted_topping is None

