from sqlalchemy import Column, Integer, Float, String, ForeignKey, DateTime, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum

class EstadoPagoEnum(str, enum.Enum):
    pendiente = "pendiente"
    completado = "completado"
    fallido = "fallido"
    reembolsado = "reembolsado"

class Pago(Base):
    __tablename__ = "pagos"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    pedido_id = Column(Integer, ForeignKey("pedidos.id"), nullable=True)
    suscripcion_id = Column(Integer, ForeignKey("subscriptions.id"), nullable=True)
    monto = Column(Float, nullable=False)
    estado = Column(Enum(EstadoPagoEnum), default=EstadoPagoEnum.pendiente)
    metodo_pago = Column(String(50), default="mercadopago")
    mp_payment_id = Column(String(255), nullable=True)
    fecha = Column(DateTime(timezone=True), server_default=func.now())
    user = relationship("User")
