from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.subscription_model import PlanEnum, EstadoEnum

class SubscriptionCreate(BaseModel):
    plan: PlanEnum
    animal_tipo: str
    nombre_mascota: str

class SubscriptionOut(BaseModel):
    id: int
    user_id: int
    plan: PlanEnum
    animal_tipo: str
    nombre_mascota: str
    precio_mensual: float
    estado: EstadoEnum
    fecha_inicio: datetime
    proxima_entrega: Optional[datetime]
    model_config = {"from_attributes": True}
