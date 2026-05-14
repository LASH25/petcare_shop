from pydantic import BaseModel
from typing import Optional
from app.models.product_model import CategoriaEnum, AnimalEnum

class ProductCreate(BaseModel):
    nombre: str
    descripcion: Optional[str] = None
    precio: float
    stock: int
    categoria: CategoriaEnum
    animal: AnimalEnum
    imagen_url: Optional[str] = None

class ProductOut(BaseModel):
    id: int
    nombre: str
    descripcion: Optional[str]
    precio: float
    stock: int
    categoria: CategoriaEnum
    animal: AnimalEnum
    imagen_url: Optional[str]
    activo: bool
    model_config = {"from_attributes": True}
