from decimal import Decimal
import pytest


import app.api.v1.endpoints.beverage.crud as beverage_crud
from app.api.v1.endpoints.beverage.schemas import BeverageCreateSchema
from app.database.connection import SessionLocal


@pytest.fixture(scope='function')
def db():
    db_session = SessionLocal()
    try:
        yield db_session
    finally:
        db_session.close()


def test_beverage_create_read_update_delete(db):
    new_beverage_name = 'Test-Getraenk-Johannes'
    number_of_beverages_before = len(beverage_crud.get_all_beverages(db))

    # 1. CREATE
    beverage_schema = BeverageCreateSchema(
        name=new_beverage_name,
        price=Decimal('2.50'),
        description='Ein erfrischendes Test-Getraenk Johannes',
        stock = 50
    )

    db_beverage = beverage_crud.create_beverage(beverage_schema, db)
    created_id = db_beverage.id

    # Assert:
    assert len(beverage_crud.get_all_beverages(db)) == number_of_beverages_before + 1

    # 2. READ
    read_beverage = beverage_crud.get_beverage_by_id(created_id, db)
    assert read_beverage.name == new_beverage_name
    assert read_beverage.price == Decimal('2.50')

    # 3. UPDATE
    updated_schema = BeverageCreateSchema(
        name='Johannes',
        price=Decimal('3.00'),
        description='Aktualisierte Beschreibung Toll!',
        stock = 0
    )

    beverage_crud.update_beverage(read_beverage, updated_schema, db)

    # Assert:
    updated_beverage = beverage_crud.get_beverage_by_id(created_id, db)
    assert updated_beverage.name == 'Johannes'
    assert updated_beverage.price == Decimal('3.00')

    # 4. DELETE
    beverage_crud.delete_beverage_by_id(created_id, db)

    # Assert:
    assert beverage_crud.get_beverage_by_id(created_id, db) is None
    assert len(beverage_crud.get_all_beverages(db)) == number_of_beverages_before