import pytest

import app.api.v1.endpoints.sauce.crud as sauce_crud
import app.api.v1.endpoints.spice.crud as spice_crud

from app.api.v1.endpoints.sauce.schema import SauceCreateSchema
from app.api.v1.endpoints.spice.schema import SpiceCreateSchema

from app.database.connection import SessionLocal


@pytest.fixture(scope='function')
def db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_sauce_create_read_delete(db):
    number_of_sauces_before = len(sauce_crud.get_all_sauces(db))

    # Arrange
    spice = SpiceCreateSchema(
        name='test_spice',
        price=1.50,
        stock=10,
    )
    db_spice = spice_crud.create_spice(spice, db)

    sauce = SauceCreateSchema(
        name='Tomatensauce',
        price=1.50,
        description='Klassische Tomatensauce',
        stock=10,
        spice_id=db_spice.id
    )

    # Act : create
    db_sauce = sauce_crud.create_sauce(sauce, db)
    sauce_id = db_sauce.id
    spice_id = db_spice.id

    # Assert : create
    sauces = sauce_crud.get_all_sauces(db)
    assert len(sauces) == number_of_sauces_before + 1

    # Act : read
    read_sauce = sauce_crud.get_sauce_by_id(sauce_id, db)

    # Assert : read
    assert read_sauce.id == sauce_id
    assert read_sauce.name == sauce.name

    # Act : delete
    sauce_crud.delete_sauce_by_id(sauce_id, db)
    sauces = sauce_crud.get_all_sauces(db)

    # Assert : delete
    assert len(sauces) == number_of_sauces_before

    spice_crud.delete_spice_by_id(spice_id , db)


def test_update_sauce(db):
    # Arrange
    spice = SpiceCreateSchema(
        name='spice_update',
        price=2.00,
        stock=15,
    )
    db_spice = spice_crud.create_spice(spice, db)
    spice_id = db_spice.id

    sauce = SauceCreateSchema(
        name='BBQ',
        price=2.00,
        description='Original BBQ',
        stock=10,
        spice_id=db_spice.id
    )

    db_sauce = sauce_crud.create_sauce(sauce, db)
    sauce_id = db_sauce.id

    changed_sauce = SauceCreateSchema(
        name='Hot BBQ',
        price=2.50,
        description='Extra scharf',
        stock=10,
        spice_id=db_spice.id
    )

    # Act : update
    updated = sauce_crud.update_sauce(db_sauce, changed_sauce, db)

    # Assert : update
    assert updated.id == db_sauce.id
    assert updated.name == 'Hot BBQ'
    assert updated.price == pytest.approx(2.50)
    assert updated.description == 'Extra scharf'

    sauce_crud.delete_sauce_by_id(sauce_id, db)
    spice_crud.delete_spice_by_id(spice_id, db)


def test_get_sauce_by_id(db):
    # Arrange
    spice = SpiceCreateSchema(
        name='spice_read',
        price=2.50,
        stock=20,
    )
    db_spice = spice_crud.create_spice(spice, db)
    spice_id = db_spice.id

    sauce = SauceCreateSchema(
        name='Aioli',
        price=1.80,
        description='Knoblauchsauce',
        stock=10,
        spice_id=db_spice.id
    )

    created = sauce_crud.create_sauce(sauce, db)
    sauce_id = created.id

    # Act
    found = sauce_crud.get_sauce_by_id(created.id, db)

    # Assert
    assert found is not None
    assert found.id == created.id
    assert found.name == 'Aioli'

    sauce_crud.delete_sauce_by_id(sauce_id, db)
    spice_crud.delete_spice_by_id(spice_id, db)
