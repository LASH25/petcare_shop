from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.pago_model import EstadoPagoEnum

class PagoOut(BaseModel):
    id: int
    user_id: int
    monto: float
    estado: EstadoPagoEnum
    metodo_pago: str
    mp_payment_id: Optional[str]
    fecha: datetime
    model_config = {"from_attributes": True}
