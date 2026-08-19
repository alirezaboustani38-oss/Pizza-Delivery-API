import uuid
import pytest

import app.api.v1.endpoints.beverage.crud as beverage_crud
from app.api.v1.endpoints.beverage.schemas import BeverageCreateSchema
from app.api.v1.endpoints.order.stock_logic.stock_beverage_crud import (
    beverage_is_available,
    change_stock_of_beverage,
)
from app.database.connection import SessionLocal

INITIAL_STOCK = 10
REDUCE_AMOUNT = 3
INCREASE_AMOUNT = 5
EXPECTED_STOCK_AFTER_REDUCE = 7   # 10 - 3
EXPECTED_STOCK_AFTER_INCREASE = 15  # 10 + 5
EXCEEDS_STOCK = 11  # INITIAL_STOCK + 1

@pytest.fixture(scope='function')
def db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope='function')
def test_beverage(db):
    schema = BeverageCreateSchema(
        name='TestBeverage_{}'.format(uuid.uuid4()),
        price=2.50,
        description='Test',
        stock=INITIAL_STOCK,
    )
    beverage = beverage_crud.create_beverage(schema, db)
    yield beverage
    beverage_crud.delete_beverage_by_id(beverage.id, db)


def test_beverage_is_available_success(db, test_beverage):
    # Arrange + Act + Assert
    assert beverage_is_available(test_beverage.id, INCREASE_AMOUNT, db) is True


def test_beverage_is_available_exact_stock(db, test_beverage):
    assert beverage_is_available(test_beverage.id, INITIAL_STOCK, db) is True

def test_beverage_is_available_not_enough_stock(db, test_beverage):
    assert beverage_is_available(test_beverage.id, EXCEEDS_STOCK, db) is False


def test_beverage_is_available_not_found(db):
    assert beverage_is_available(uuid.uuid4(), 1, db) is False


def test_change_stock_reduce(db, test_beverage):
    # Act
    result = change_stock_of_beverage(test_beverage.id, - REDUCE_AMOUNT, db)
    # Assert
    assert result is True
    db.refresh(test_beverage)
    assert test_beverage.stock == EXPECTED_STOCK_AFTER_REDUCE


def test_change_stock_increase(db, test_beverage):
    result = change_stock_of_beverage(test_beverage.id, INCREASE_AMOUNT, db)
    assert result is True
    db.refresh(test_beverage)
    assert test_beverage.stock == EXPECTED_STOCK_AFTER_INCREASE


def test_change_stock_would_become_negative(db, test_beverage):
    result = change_stock_of_beverage(test_beverage.id, -EXCEEDS_STOCK, db)
    assert result is False
    db.refresh(test_beverage)
    assert test_beverage.stock == INITIAL_STOCK

