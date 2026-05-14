from sqlalchemy.orm import Session
from app.models.subscription_model import Subscription, EstadoEnum

def create_subscription(db: Session, sub: Subscription):
    db.add(sub)
    db.commit()
    db.refresh(sub)
    return sub

def get_subscriptions_by_user(db: Session, user_id: int):
    return db.query(Subscription).filter(Subscription.user_id == user_id).all()

def get_subscription_by_id(db: Session, sub_id: int):
    return db.query(Subscription).filter(Subscription.id == sub_id).first()

def update_subscription_status(db: Session, sub: Subscription, estado: EstadoEnum):
    sub.estado = estado
    db.commit()
    db.refresh(sub)
    return sub
