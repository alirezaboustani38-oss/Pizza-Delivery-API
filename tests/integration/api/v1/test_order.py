import pytest
from pytest import approx
import uuid
from decimal import Decimal
import datetime

import app.api.v1.endpoints.order.crud as order_crud
from app.api.v1.endpoints.order.address.schemas import AddressCreateSchema
from app.api.v1.endpoints.user.schemas import UserCreateSchema
import app.api.v1.endpoints.user.crud as user_crud
from app.database.connection import SessionLocal

from app.api.v1.endpoints.order.schemas import (
    OrderCreateSchema,
    OrderBeverageQuantityCreateSchema,
    OrderStatus
)
from app.database.models import Order, PizzaType, Beverage, Dough
@pytest.fixture(scope='function')
def db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture(scope='function')
def test_order(db):
    user = user_crud.create_user(UserCreateSchema(username='testuser', password='test'), db)
    address = AddressCreateSchema(
        street='Teststraße',
        house_number=1,
        post_code='64295',
        town='Darmstadt',
        country='Germany',
        first_name='Test',
        last_name='User',
    )
    order_schema = OrderCreateSchema(user_id=user.id, address=address)
    order = order_crud.create_order(order_schema, db)
    yield order

    order_crud.delete_order_by_id(order.id, db)
    user_crud.delete_user_by_id(user.id, db)

def test_get_orders_by_status(db):
    user = UserCreateSchema(username='StatusFilterTester')
    db_user = user_crud.create_user(user, db)

    address = AddressCreateSchema(
        street='Teststr.',
        post_code='64283',
        house_number=1,
        country='DE',
        town='Darmstadt',
        first_name='A',
        last_name='B'
    )

    order_1 = order_crud.create_order(OrderCreateSchema(address=address, user_id=db_user.id), db)
    order_2 = order_crud.create_order(OrderCreateSchema(address=address, user_id=db_user.id), db)
    order_3 = order_crud.create_order(OrderCreateSchema(address=address, user_id=db_user.id), db)

    order_crud.update_order_status(order_1, OrderStatus.PREPARING, db)
    order_crud.update_order_status(order_2, OrderStatus.COMPLETED, db)
    order_crud.update_order_status(order_3, OrderStatus.PREPARING, db)

    order_1.order_datetime = datetime.datetime(2024, 1, 1, 10, 0, 0)
    order_3.order_datetime = datetime.datetime(2024, 1, 2, 10, 0, 0)
    db.commit()

    result = order_crud.get_orders_by_status(OrderStatus.PREPARING, db)

    expected_count = 2
    assert len(result) == expected_count
    assert result[0].id == order_3.id
    assert result[1].id == order_1.id


def test_order_create_read_update_delete(db):

    user_name = 'John'
    number_of_orders_before = len(order_crud.get_all_orders(db))
    #Arrange
    user = UserCreateSchema(username= user_name)
    db_user = user_crud.create_user(user, db)
    created_user_id = db_user.id
    address = AddressCreateSchema(street='Schoeferstr.',
                                     post_code='64283',
                                     house_number=13,
                                     country='Deutschland',
                                     town='Darmstadt',
                                     first_name='Ali',last_name='Bst')


    new_order = OrderCreateSchema(address=address, user_id=created_user_id)

    #Act : add
    db_order = order_crud.create_order(new_order, db)
    created_order_id = db_order.id

    #Assert : add
    assert len(order_crud.get_all_orders(db)) == number_of_orders_before + 1
    assert order_crud.get_order_by_id(created_order_id, db) == db_order

    #Act : re-Read
    read_order = order_crud.get_order_by_id(created_order_id, db)

    #Assert : read
    assert read_order.id == created_order_id
    assert read_order.user_id == created_user_id

    #Arrange : update
    order_crud.update_order_status(db_order, OrderStatus.PREPARING, db)
    order_crud.update_order_status(db_order, OrderStatus.IN_DELIVERY, db)
    order_status = order_crud.update_order_status(db_order, OrderStatus.COMPLETED, db)


    #Assert : update
    assert order_status.order_status == OrderStatus.COMPLETED

    #act : delete
    order_crud.delete_order_by_id(created_order_id, db)

    #Assert : delete
    assert len(order_crud.get_all_orders(db)) == number_of_orders_before


def test_calculate_price_edge_cases():

    assert order_crud.calculate_price(price_beverage=None, price_pizza=12.50) == approx(12.50)
    assert order_crud.calculate_price(price_beverage=4.20, price_pizza=None) == approx(4.20)
    assert order_crud.calculate_price(price_beverage=5.00, price_pizza=10.00) == approx(15.00)


def test_delete_pizza_from_order_not_found(db):
    fake_order_id = uuid.uuid4()
    fake_pizza_id = uuid.uuid4()

    mock_order = Order(id=fake_order_id)

    result = order_crud.delete_pizza_from_order(mock_order, fake_pizza_id, db)

    assert result is False


def test_pizza_and_order_flow(db):
    # 1. Arrange: User, Adresse und Order erstellen
    user = UserCreateSchema(username='PizzaTester')
    db_user = user_crud.create_user(user, db)
    address = AddressCreateSchema(street='Teststr.', post_code='12345', house_number=1,
                                 country='DE', town='Test', first_name='A', last_name='B')
    new_order = OrderCreateSchema(address=address, user_id=db_user.id)
    db_order = order_crud.create_order(new_order, db)

    test_dough = Dough(
        id=uuid.uuid4(),
        name='Standard Teig',
        price=Decimal('5.00'),
        description='Standard',
        stock=100
    )
    db.add(test_dough)
    db.commit()


    pizza_type = PizzaType(
        name='Margherita',
        price=Decimal('8.50'),
        description='Standard',
        dough_id=test_dough.id      )
    db.add(pizza_type)
    db.commit()

    pizza = order_crud.add_pizza_to_order(db_order, pizza_type, db)
    assert pizza.id is not None

    fetched_pizza = order_crud.get_pizza_by_id(pizza.id, db)
    assert fetched_pizza.id == pizza.id

    pizzas_list = order_crud.get_all_pizzas_of_order(db_order, db)
    assert len(pizzas_list) == 1
    assert pizzas_list[0].name == 'Margherita'

    delete_success = order_crud.delete_pizza_from_order(db_order, pizza.id, db)
    assert delete_success is True
    assert len(order_crud.get_all_pizzas_of_order(db_order, db)) == 0


def test_beverage_and_order_flow(db):
    # 1. Arrange: User, Adresse und Order erstellen
    user = UserCreateSchema(username='BeverageTester')
    db_user = user_crud.create_user(user, db)
    address = AddressCreateSchema(street='Musterstr.', post_code='64283', house_number=42,
                                  country='DE', town='Darmstadt', first_name='Max', last_name='Mustermann')
    new_order = OrderCreateSchema(address=address, user_id=db_user.id)
    db_order = order_crud.create_order(new_order, db)

    # 2. Arrange:  Getränk
    test_beverage = Beverage(
        id=uuid.uuid4(),
        name='Cola 0.5l',
        price=Decimal('2.50'),
        stock=50
    )
    db.add(test_beverage)
    db.commit()

    # 3. Act
    test_variable_vaulue_2 = 2
    beverage_schema = OrderBeverageQuantityCreateSchema(
        beverage_id=test_beverage.id,
        quantity=test_variable_vaulue_2
    )

    beverage_quantity = order_crud.create_beverage_quantity(
        order=db_order,
        schema=beverage_schema,
        db=db
    )

    # 4. Assert: Prüfen, ob das Hinzufügen geklappt hat
    assert beverage_quantity.order_id == db_order.id
    assert beverage_quantity.beverage_id == test_beverage.id
    assert beverage_quantity.quantity == test_variable_vaulue_2

    # 5. Act & Assert: Alle Getränke der Bestellung abrufen
    beverages_list = order_crud.get_joined_beverage_quantities_by_order(db_order.id, db)
    assert len(beverages_list) == 1
    assert beverages_list[0].quantity == test_variable_vaulue_2

    # 6. Act: Getränk-Menge updaten
    test_variable_value_5 = 5
    updated_beverage = order_crud.update_beverage_quantity_of_order(
        order_id=db_order.id,
        beverage_id=test_beverage.id,
        new_quantity=test_variable_value_5,
        db=db
    )
    assert updated_beverage.quantity == test_variable_value_5

    # 7. Act: Getränk wieder aus der Bestellung löschen
    delete_success = order_crud.delete_beverage_from_order(db_order.id, test_beverage.id, db)
    assert delete_success is True

    assert len(order_crud.get_joined_beverage_quantities_by_order(db_order.id, db)) == 0


def test_get_price_of_order_integration(db):
    # 1. Arrange: User, Adresse und Order erstellen
    user = UserCreateSchema(username='PriceTester')
    db_user = user_crud.create_user(user, db)
    address = AddressCreateSchema(street='Musterstr.', post_code='64283', house_number=1,
                                  country='DE', town='Darmstadt', first_name='A', last_name='B')
    new_order = OrderCreateSchema(address=address, user_id=db_user.id)
    db_order = order_crud.create_order(new_order, db)

    # 2. Arrange: Teig und PizzaType erstellen
    test_dough = Dough(id=uuid.uuid4(), name='Normal', price=Decimal('0.00'), description='Normal', stock=100)
    db.add(test_dough)

    pizza_type = PizzaType(id=uuid.uuid4(), name='Salami', price=Decimal('8.50'), description='Standard',
                           dough_id=test_dough.id)
    db.add(pizza_type)
    db.commit()

    # Pizza zur Order hinzufügen
    order_crud.add_pizza_to_order(db_order, pizza_type, db)

    # 3. Arrange: Getränk erstellen (Preis: 2.50) und 3-mal hinzufügen
    test_beverage = Beverage(id=uuid.uuid4(), name='Softdrink', price=Decimal('2.50'), stock=50)
    db.add(test_beverage)
    db.commit()

    beverage_schema = OrderBeverageQuantityCreateSchema(beverage_id=test_beverage.id, quantity=3)
    order_crud.create_beverage_quantity(order=db_order, schema=beverage_schema, db=db)

    # 4. Act: Gesamtpreis der Bestellung berechnen lassen
    # Erwartet: 1x Pizza (8.50) + 3x Getränk (3 * 2.50 = 7.50) = 16.00
    total_price = order_crud.get_price_of_order(db_order.id, db)

    # 5. Assert:
    assert total_price == approx(16.00)


def test_order_status_lifecycle(db):
    # Arrange
    user = UserCreateSchema(username='StatusTester')
    db_user = user_crud.create_user(user, db)
    address = AddressCreateSchema(street='Musterstr.', post_code='64283', house_number=5,
                                  country='DE', town='Darmstadt', first_name='A', last_name='B')
    new_order = OrderCreateSchema(address=address, user_id=db_user.id)
    db_order = order_crud.create_order(new_order, db)

    assert db_order.order_status == OrderStatus.TRANSMITTED

    # Act & Assert
    for status in [OrderStatus.PREPARING, OrderStatus.IN_DELIVERY, OrderStatus.COMPLETED]:
        updated_order = order_crud.update_order_status(db_order, status, db)
        assert updated_order.order_status == status

        db_check = order_crud.get_order_by_id(db_order.id, db)
        assert db_check.order_status == status


def test_update_status_transmitted_to_preparing(db, test_order):
    # Arrange
    assert test_order.order_status == OrderStatus.TRANSMITTED

    # Act
    updated = order_crud.update_order_status(test_order, OrderStatus.PREPARING, db)

    # Assert
    assert updated is not None
    assert updated.order_status == OrderStatus.PREPARING


def test_update_status_preparing_to_in_delivery(db, test_order):
    # Arrange - erst zu PREPARING
    order_crud.update_order_status(test_order, OrderStatus.PREPARING, db)

    # Act
    updated = order_crud.update_order_status(test_order, OrderStatus.IN_DELIVERY, db)

    # Assert
    assert updated is not None
    assert updated.order_status == OrderStatus.IN_DELIVERY


def test_update_status_in_delivery_to_completed(db, test_order):
    # Arrange - durch alle Status durchgehen
    order_crud.update_order_status(test_order, OrderStatus.PREPARING, db)
    order_crud.update_order_status(test_order, OrderStatus.IN_DELIVERY, db)

    # Act
    updated = order_crud.update_order_status(test_order, OrderStatus.COMPLETED, db)

    # Assert
    assert updated is not None
    assert updated.order_status == OrderStatus.COMPLETED


def test_update_status_skip_step_returns_none(db, test_order):
    # Arrange
    assert test_order.order_status == OrderStatus.TRANSMITTED

    # Act - überspringt PREPARING
    updated = order_crud.update_order_status(test_order, OrderStatus.IN_DELIVERY, db)

    # Assert
    assert updated is None
    assert test_order.order_status == OrderStatus.TRANSMITTED


def test_update_status_skip_to_completed_returns_none(db, test_order):
    # Act - überspringt direkt zu COMPLETED
    updated = order_crud.update_order_status(test_order, OrderStatus.COMPLETED, db)

    # Assert
    assert updated is None
    assert test_order.order_status == OrderStatus.TRANSMITTED


def test_update_status_backwards_returns_none(db, test_order):
    # Arrange - erst zu PREPARING
    order_crud.update_order_status(test_order, OrderStatus.PREPARING, db)

    # Act - zurück zu TRANSMITTED
    updated = order_crud.update_order_status(test_order, OrderStatus.TRANSMITTED, db)

    # Assert
    assert updated is None
    assert test_order.order_status == OrderStatus.PREPARING


def test_update_status_same_status_returns_none(db, test_order):
    # Act - gleicher Status
    updated = order_crud.update_order_status(test_order, OrderStatus.TRANSMITTED, db)

    # Assert
    assert updated is None
