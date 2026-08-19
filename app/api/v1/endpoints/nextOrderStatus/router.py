
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import SessionLocal

from app.api.v1.endpoints.nextOrderStatus.crud import get_oldest_transmitted_order
from app.api.v1.endpoints.order.schemas import OrderSchema

router = APIRouter()

ORDER_NOT_FOUND = 'No Order in Status TRANSMITTED'


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



@router.get('/oldest-transmitted', response_model=OrderSchema, tags=['nextOrder'])
def read_oldest_transmitted_order(
    db: Annotated[Session, Depends(get_db)]
):
    order = get_oldest_transmitted_order(db)

    if not order:
        raise HTTPException(status_code=404, detail=ORDER_NOT_FOUND)

    return order