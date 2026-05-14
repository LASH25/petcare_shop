from sqlalchemy.orm import Session
from app.models.subscription_model import Subscription, EstadoEnum, PlanEnum
from app.schemas.subscription_schema import SubscriptionCreate
from app.repositories import subscription_repo
from datetime import datetime, timedelta

PRECIOS_PLAN = {
    PlanEnum.basico: 199.00,
    PlanEnum.estandar: 349.00,
    PlanEnum.premium: 549.00,
}

def create_subscription(db: Session, user_id: int, data: SubscriptionCreate):
    precio = PRECIOS_PLAN[data.plan]
    sub = Subscription(
        user_id=user_id,
        plan=data.plan,
        animal_tipo=data.animal_tipo,
        nombre_mascota=data.nombre_mascota,
        precio_mensual=precio,
        proxima_entrega=datetime.utcnow() + timedelta(days=30),
    )
    return subscription_repo.create_subscription(db, sub)

def get_user_subscriptions(db: Session, user_id: int):
    return subscription_repo.get_subscriptions_by_user(db, user_id)

def cancel_subscription(db: Session, sub_id: int, user_id: int):
    sub = subscription_repo.get_subscription_by_id(db, sub_id)
    if not sub or sub.user_id != user_id:
        raise ValueError("Suscripción no encontrada")
    return subscription_repo.update_subscription_status(db, sub, EstadoEnum.cancelada)

def pause_subscription(db: Session, sub_id: int, user_id: int):
    sub = subscription_repo.get_subscription_by_id(db, sub_id)
    if not sub or sub.user_id != user_id:
        raise ValueError("Suscripción no encontrada")
    return subscription_repo.update_subscription_status(db, sub, EstadoEnum.pausada)
