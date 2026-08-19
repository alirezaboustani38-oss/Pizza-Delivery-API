import uuid
import logging
from sqlalchemy.orm import Session
from app.api.v1.endpoints.spice.schema import SpiceCreateSchema
from app.database.models import Spice


def get_all_spices(db: Session):
    return db.query(Spice).all()


def get_spice_by_id(spice_id: uuid.UUID, db: Session):
    return db.query(Spice).filter(Spice.id == spice_id).first()


def get_spice_by_name(name: str, db: Session):
    return db.query(Spice).filter(Spice.name == name).first()


def create_spice(schema: SpiceCreateSchema, db: Session):
    entity = Spice(**schema.model_dump())
    db.add(entity)
    db.commit()
    db.refresh(entity)
    logging.info('Created spice {}'.format(entity.id))
    return entity


def update_spice(spice: Spice, schema: SpiceCreateSchema, db: Session):
    for key, value in schema.model_dump().items():
        setattr(spice, key, value)
    db.commit()
    db.refresh(spice)
    logging.info('Updated spice {}'.format(spice.id))
    return spice


def delete_spice_by_id(spice_id: uuid.UUID, db: Session):
    entity = get_spice_by_id(spice_id, db)
    if entity:
        db.delete(entity)
        db.commit()
        logging.info('Deleted spice {}'.format(spice_id))