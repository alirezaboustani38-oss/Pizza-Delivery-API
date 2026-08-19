import uuid
import logging
from sqlalchemy.orm import Session

from app.api.v1.endpoints.order.address.schemas import AddressCreateSchema
from app.database.models import Address


def create_address(schema: AddressCreateSchema, db: Session):
    entity = Address(**schema.dict())

    db.add(entity)
    db.commit()
    logging.info('Address created for {} {}, {} {}'.format(
        entity.first_name,
        entity.last_name,
        entity.street,
        entity.house_number
    ))
    return entity


def get_address_by_id(address_id: uuid.UUID, db: Session):
    entity = db.query(Address).filter(Address.id == address_id).first()
    if entity:
        logging.info('Address found with id {}'.format(address_id))
    else:
        logging.warning('Address {} not found'.format(address_id))
    return entity


def delete_address_by_id(address_id: uuid.UUID, db: Session):
    entity = get_address_by_id(address_id, db)
    if entity:
        db.delete(entity)
        db.commit()


def update_address(address: Address, changed_address: AddressCreateSchema, db: Session):
    logging.info('Updating address {}'.format(address.id))
    for key, value in changed_address.dict().items():
        setattr(address, key, value)

    db.commit()
    logging.info('Address {} updated'.format(address.id))
    db.refresh(address)
    return address


def get_all_addresses(db: Session):
    entities = db.query(Address).all()

    logging.info('Retrieved {} addresses'.format(len(entities)))

    return entities
