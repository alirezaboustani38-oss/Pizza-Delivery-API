import uuid
import logging
from sqlalchemy.orm import Session

import app.api.v1.endpoints.beverage.crud as beverage_crud
from app.database.models import Beverage

def beverage_is_available(beverage_id: uuid.UUID, amount: int, db: Session):
    beverage = beverage_crud.get_beverage_by_id(beverage_id, db)

    if not beverage:
        logging.warning(
            'Stock check failed because beverage {} was not found'.format(beverage_id)
        )
        return False

    if beverage.stock >= amount:
        logging.info(
            'Stock check successful for beverage {} requested {} available {}'.format(
                beverage_id,
                amount,
                beverage.stock
            )
        )
        return True

    logging.warning(
        'Stock check failed for beverage {} requested {} available {}'.format(
            beverage_id,
            amount,
            beverage.stock
        )
    )
    return False

def change_stock_of_beverage(beverage_id: uuid.UUID, change_amount: int, db: Session):
    # Get Beverage
    beverage = db.query(Beverage).filter(Beverage.id == beverage_id).first()
    if not beverage:
        logging.warning('Stock update failed because beverage {} was not found'.format(beverage_id))
        return False
    # Check if Beverage exists and if Stock is not getting smaller than zero
    if beverage and beverage.stock + change_amount >= 0:
        logging.info('Changing stock of beverage {} by {}'.format(
            beverage_id,
            change_amount
        ))
        old_stock = beverage.stock
        setattr(beverage, 'stock', beverage.stock + change_amount)
        db.commit()
        db.refresh(beverage)
        logging.info(
            'Stock updated for beverage {} from {} to {}'.format(
                beverage_id,
                old_stock,
                beverage.stock
            )
        )
        return True

    if (beverage.stock +
        change_amount < 0):
        logging.warning(
            'Stock update failed for beverage {} because stock would become negative.'
            ' Current stock {} change {}'.format(
                beverage_id,
                beverage.stock,
                change_amount
            ))
    return False
