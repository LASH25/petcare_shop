from pydantic import BaseModel
from datetime import datetime

class CarritoAdd(BaseModel):
    producto_id: int
    cantidad: int = 1

class CarritoOut(BaseModel):
    id: int
    user_id: int
    producto_id: int
    cantidad: int
    fecha_agregado: datetime
    model_config = {"from_attributes": True}
