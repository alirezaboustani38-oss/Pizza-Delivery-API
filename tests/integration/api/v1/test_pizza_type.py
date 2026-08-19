import pytest

import app.api.v1.endpoints.pizza_type.crud as pizza_type_crud
import app.api.v1.endpoints.dough.crud as dough_crud
from app.api.v1.endpoints.pizza_type.schemas import PizzaTypeCreateSchema
from app.api.v1.endpoints.dough.schemas import DoughCreateSchema
from app.database.connection import SessionLocal


@pytest.fixture(scope='function')
def db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_pizza_type_create_read_delete(db):
    number_of_pizza_types_before = len(pizza_type_crud.get_all_pizza_types(db))
    # Arrange
    dough = DoughCreateSchema(name='fr1-blue_dough',
                              price=2,
                              description='kreativit�t_Joyce_bitte',
                              stock=2)
    db_dough = dough_crud.create_dough(dough, db)
    dough_id = db_dough.id
    pizza_type = PizzaTypeCreateSchema(name='salami', price=11.5,
                                       description='salami', dough_id=dough_id)

    # Act : add
    db_pizza_type = pizza_type_crud.create_pizza_type(pizza_type, db)
    pizza_type_id = db_pizza_type.id

    # Assert : add
    pizza_types = pizza_type_crud.get_all_pizza_types(db)
    assert len(pizza_types) == number_of_pizza_types_before + 1

    # Act : re_Read
    read_pizza_type = pizza_type_crud.get_pizza_type_by_id(pizza_type_id, db)

    # Assert : read
    assert read_pizza_type.id == pizza_type_id
    assert read_pizza_type.name == pizza_type.name

    # Act : delete
    pizza_type_crud.delete_pizza_type_by_id(pizza_type_id, db)
    pizza_types = pizza_type_crud.get_all_pizza_types(db)

    # Assert : delete
    assert len(pizza_types) == number_of_pizza_types_before


def test_get_pizza_type_by_name(db):
    # Arrange
    dough = DoughCreateSchema(
        name='test',
        price=2,
        description='test',
        stock=2
    )
    db_dough = dough_crud.create_dough(dough, db)

    pizza_type = PizzaTypeCreateSchema(
        name='funghi',
        price=10.5,
        description='pilze',
        dough_id=db_dough.id
    )
    created = pizza_type_crud.create_pizza_type(pizza_type, db)

    # Act : get by name
    found = pizza_type_crud.get_pizza_type_by_name('funghi', db)

    # Assert : get by name
    assert found is not None
    assert found.id == created.id
    assert found.name == 'funghi'


def test_update_pizza_type(db):
    # Arrange
    dough = DoughCreateSchema(
        name='dough_update',
        price=2,
        description='test',
        stock=2
    )
    db_dough = dough_crud.create_dough(dough, db)

    pizza_type = PizzaTypeCreateSchema(
        name='margherita',
        price=9.5,
        description='classic',
        dough_id=db_dough.id
    )
    db_pizza_type = pizza_type_crud.create_pizza_type(pizza_type, db)

    changed_pizza_type = PizzaTypeCreateSchema(
        name='tonno',
        price=12.0,
        description='updated',
        dough_id=db_dough.id
    )

    # Act : update
    updated = pizza_type_crud.update_pizza_type(db_pizza_type, changed_pizza_type, db)

    # Assert : update
    assert updated.id == db_pizza_type.id
    assert updated.name == 'tonno'
    assert updated.price == pytest.approx(12.0)
    assert updated.description == 'updated'