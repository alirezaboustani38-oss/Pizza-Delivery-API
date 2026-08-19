import pytest

import app.api.v1.endpoints.order.address.crud as address_crud
from app.api.v1.endpoints.order.address.schemas import  AddressCreateSchema
from app.database.connection import SessionLocal

@pytest.fixture (scope='function')
def db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def test_address_crud(db):
    number_of_addresses_before = len(address_crud.get_all_addresses(db))
    #Arrange
    address = AddressCreateSchema(street='Am Hang',post_code='64380',house_number= 65
                                  ,country='United States',town='Hang'
                                  ,first_name='David',last_name='Le')
    #Act : add
    db_address = address_crud.create_address(address,db)
    address_id = db_address.id
    #Assert : add
    assert len(address_crud.get_all_addresses(db)) == number_of_addresses_before + 1

    #Act : re-Read
    read_address = address_crud.get_address_by_id(address_id ,db)
    #Assert : Read
    assert read_address.first_name == 'David'
    assert read_address.last_name == 'Le'

    #Arrange : update
    new_address = AddressCreateSchema(street='Am Hang',post_code='64380',house_number= 65
                                      ,country='Germany',town='Rossdorf',
                                      first_name='Michael',last_name='Smith')
    #Act : update
    update = address_crud.update_address(db_address,new_address,db)
    #Assert : update
    assert update.first_name == 'Michael'
    assert update.last_name == 'Smith'
    assert update.street == 'Am Hang'
    assert update.post_code == '64380'

    #Act : delete
    address_crud.delete_address_by_id(address_id,db)

    #Assert : delete
    assert len(address_crud.get_all_addresses(db)) == number_of_addresses_before





