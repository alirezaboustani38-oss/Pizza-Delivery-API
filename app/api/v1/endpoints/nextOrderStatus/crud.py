
from sqlalchemy import  asc


from app.database.models import Order

def get_oldest_transmitted_order(db_session):
    return (
        db_session.query(Order)
        .filter(Order.order_status == 'TRANSMITTED')
        .order_by(asc(Order.order_datetime))
        .first()
    )