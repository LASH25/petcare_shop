from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum

class RolEnum(str, enum.Enum):
    cliente = "cliente"
    admin = "admin"
    logistica = "logistica"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    telefono = Column(String(20), nullable=True)
    direccion = Column(String(255), nullable=True)
    rol = Column(Enum(RolEnum), default=RolEnum.cliente)
    activo = Column(Boolean, default=True)
    email_verificado = Column(Boolean, default=False)
    codigo_verificacion = Column(String(6), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    subscriptions = relationship("Subscription", back_populates="user")
