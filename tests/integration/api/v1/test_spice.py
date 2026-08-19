import uuid
import pytest

import app.api.v1.endpoints.spice.crud as spice_crud
from app.api.v1.endpoints.spice.schema import SpiceCreateSchema
from app.database.connection import SessionLocal

INITIAL_STOCK = 10
UPDATED_STOCK = 20
SPICE_PRICE = 1.50
UPDATED_PRICE = 2.00


@pytest.fixture(scope='function')
def db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope='function')
def test_spice(db):
    schema = SpiceCreateSchema(
        name='TestSpice_{}'.format(uuid.uuid4()),
        price=SPICE_PRICE,
        stock=INITIAL_STOCK,
    )
    spice = spice_crud.create_spice(schema, db)
    yield spice
    spice_crud.delete_spice_by_id(spice.id, db)


def test_spice_create(db):
    # Arrange
    number_before = len(spice_crud.get_all_spices(db))
    schema = SpiceCreateSchema(
        name='TestSpice_{}'.format(uuid.uuid4()),
        price=SPICE_PRICE,
        stock=INITIAL_STOCK,
    )

    # Act
    spice = spice_crud.create_spice(schema, db)

    # Assert
    assert len(spice_crud.get_all_spices(db)) == number_before + 1
    assert spice.name == schema.name
    assert spice.stock == INITIAL_STOCK

    # Cleanup
    spice_crud.delete_spice_by_id(spice.id, db)


def test_spice_read_by_id(db, test_spice):
    # Act
    result = spice_crud.get_spice_by_id(test_spice.id, db)

    # Assert
    assert result is not None
    assert result.id == test_spice.id
    assert result.name == test_spice.name


def test_spice_read_by_id_not_found(db):
    # Act
    result = spice_crud.get_spice_by_id(uuid.uuid4(), db)

    # Assert
    assert result is None


def test_spice_read_by_name(db, test_spice):
    # Act
    result = spice_crud.get_spice_by_name(test_spice.name, db)

    # Assert
    assert result is not None
    assert result.id == test_spice.id


def test_spice_read_by_name_not_found(db):
    # Act
    result = spice_crud.get_spice_by_name('NonExistentSpice', db)

    # Assert
    assert result is None


def test_spice_get_all(db, test_spice):
    # Act
    all_spices = spice_crud.get_all_spices(db)

    # Assert
    assert len(all_spices) >= 1
    assert any(s.id == test_spice.id for s in all_spices)


def test_spice_update(db, test_spice):
    # Arrange
    new_schema = SpiceCreateSchema(
        name='UpdatedSpice_{}'.format(uuid.uuid4()),
        price=UPDATED_PRICE,
        stock=UPDATED_STOCK,
    )

    # Act
    updated = spice_crud.update_spice(test_spice, new_schema, db)

    # Assert
    assert updated.name == new_schema.name
    assert updated.price == UPDATED_PRICE
    assert updated.stock == UPDATED_STOCK


def test_spice_delete(db):
    # Arrange
    schema = SpiceCreateSchema(
        name='DeleteSpice_{}'.format(uuid.uuid4()),
        price=SPICE_PRICE,
        stock=INITIAL_STOCK,
    )
    spice = spice_crud.create_spice(schema, db)
    spice_id = spice.id
    number_before = len(spice_crud.get_all_spices(db))

    # Act
    spice_crud.delete_spice_by_id(spice_id, db)

    # Assert
    assert len(spice_crud.get_all_spices(db)) == number_before - 1
    assert spice_crud.get_spice_by_id(spice_id, db) is None


def test_spice_delete_not_existing(db):
    # Act - kein Fehler bei nicht existierender ID
    spice_crud.delete_spice_by_id(uuid.uuid4(), db)

    # Assert - kein Exception geworfen
    assert True

