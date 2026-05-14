from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum

class PlanEnum(str, enum.Enum):
    basico = "basico"
    estandar = "estandar"
    premium = "premium"

class EstadoEnum(str, enum.Enum):
    activa = "activa"
    pausada = "pausada"
    cancelada = "cancelada"

class Subscription(Base):
    __tablename__ = "subscriptions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    plan = Column(Enum(PlanEnum), nullable=False)
    animal_tipo = Column(String(50), nullable=False)
    nombre_mascota = Column(String(100), nullable=False)
    precio_mensual = Column(Float, nullable=False)
    estado = Column(Enum(EstadoEnum), default=EstadoEnum.activa)
    fecha_inicio = Column(DateTime(timezone=True), server_default=func.now())
    proxima_entrega = Column(DateTime(timezone=True), nullable=True)

    user = relationship("User", back_populates="subscriptions")
