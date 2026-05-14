from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.pedido_model import EstadoPedidoEnum

class PedidoCreate(BaseModel):
    direccion_entrega: Optional[str] = None

class PedidoOut(BaseModel):
    id: int
    user_id: int
    total: float
    estado: EstadoPedidoEnum
    direccion_entrega: Optional[str]
    mp_preference_id: Optional[str]
    fecha: datetime
    model_config = {"from_attributes": True}
