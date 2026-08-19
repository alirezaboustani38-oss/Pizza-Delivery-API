import uuid
import logging

from sqlalchemy.orm import Session

from app.api.v1.endpoints.dough.schemas import DoughCreateSchema
from app.database.models import Dough


def create_dough(schema: DoughCreateSchema, db: Session):
    logging.info('Creating dough with name {}'.format(schema.name))

    entity = Dough(**schema.dict())

    db.add(entity)
    db.commit()
    db.refresh(entity)

    logging.info('Dough created with id {}'.format(entity.id))

    return entity


def get_dough_by_id(dough_id: uuid.UUID, db: Session):
    logging.info('Fetching dough with id {}'.format(dough_id))

    entity = db.query(Dough).filter(Dough.id == dough_id).first()

    if entity:
        logging.info('Dough found with id {}'.format(dough_id))
    else:
        logging.warning('Dough not found with id {}'.format(dough_id))

    return entity


def get_dough_by_name(dough_name: str, db: Session):
    logging.info('Fetching dough with name {}'.format(dough_name))

    entity = db.query(Dough).filter(Dough.name == dough_name).first()

    if entity:
        logging.info('Dough found with name {}'.format(dough_name))
    else:
        logging.warning('Dough not found with name {}'.format(dough_name))

    return entity


def get_all_doughs(db: Session):
    logging.info('Fetching all doughs')

    entities = db.query(Dough).all()

    logging.info('Fetched {} doughs'.format(len(entities)))

    return entities


def update_dough(
        dough: Dough,
        changed_dough: DoughCreateSchema,
        db: Session
):
    logging.info(
        'Updating dough with id {}'.format(dough.id)
    )

    for key, value in changed_dough.dict().items():
        setattr(dough, key, value)

    db.commit()
    db.refresh(dough)

    logging.info(
        'Updated dough with id {}'.format(dough.id)
    )

    return dough


def delete_dough_by_id(
        dough_id: uuid.UUID,
        db: Session
):
    logging.info(
        'Deleting dough with id {}'.format(dough_id)
    )

    entity = get_dough_by_id(dough_id, db)

    if entity:
        db.delete(entity)
        db.commit()

        logging.info(
            'Deleted dough with id {}'.format(dough_id)
        )
    else:
        logging.warning(
            'Dough not found for deletion with id {}'.format(dough_id)
        )