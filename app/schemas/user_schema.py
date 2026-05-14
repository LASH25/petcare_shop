from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from app.models.user_model import RolEnum

class UserCreate(BaseModel):
    nombre: str
    email: EmailStr
    password: str
    telefono: Optional[str] = None
    direccion: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    nombre: str
    email: str
    telefono: Optional[str]
    rol: RolEnum
    activo: bool
    created_at: datetime
    model_config = {"from_attributes": True}

class Token(BaseModel):
    access_token: str
    token_type: str
    nombre: str
    direccion: str
